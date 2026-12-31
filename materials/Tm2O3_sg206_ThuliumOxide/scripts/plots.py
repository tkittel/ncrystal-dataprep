#!/usr/bin/env python3


################################################################################
##                                                                            ##
##  This file is part of NCrystal (see https://mctools.github.io/ncrystal/)   ##
##                                                                            ##
##  Copyright 2015-2026 NCrystal developers                                   ##
##                                                                            ##
##  Licensed under the Apache License, Version 2.0 (the "License");           ##
##  you may not use this file except in compliance with the License.          ##
##  You may obtain a copy of the License at                                   ##
##                                                                            ##
##      http://www.apache.org/licenses/LICENSE-2.0                            ##
##                                                                            ##
##  Unless required by applicable law or agreed to in writing, software       ##
##  distributed under the License is distributed on an "AS IS" BASIS,         ##
##  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  ##
##  See the License for the specific language governing permissions and       ##
##  limitations under the License.                                            ##
##                                                                            ##
################################################################################


# Plots for the README: Bragg cross sections of the structures compared and
# with and without uij, Ln-O distances, VDOS curves (of the file, of phonondb
# and of the Materials Project), msd, heat capacity and entropy against
# measurements (and the lattice part of Cp estimated by Justice et al. 1969),
# total cross sections of the old and new file, and measured total cross
# sections of Tm against the 1/v absorption. Also a check of the uij
# orientation with independent structure factors, and the files for
# ncrystal-datalib: validation plots, the heat capacity and its lattice part
# of Justice et al. 1969 and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
from produce import fn_phonondb

from ncdataprep import compare, matutils, plots, review

fn = 'Tm2O3_sg206_ThuliumOxide.ncmat'
el = 'Tm'
mpid = 1767
old_src = 'COD 1520870 (Blanusa et al. 2000)'
cifs = ( ( 'mp-1767 (DFT)',
           'mp-1767.cif', '--' ), )
x = -0.0330
o = ( 0.3914, 0.1520, 0.3797 )
konings_s298 = 139.7
konings_cp = ( 128.4322, 5.23209e-3, 1.17891e6 )
exfor_sets = ( ( '30224013', 'Zimmerman et al. 1967' ), )

# B. H. Justice, E. F. Westrum Jr., E. Chang and R. Radebaugh, J. Phys.
# Chem. 73 (1969) 333, doi:10.1021/j100722a010, cal/(K mol) of Tm2O3: Cp
# (Table II, smoothed from the measurements, with the crystal-field part),
# and the lattice part of Cp (Table IV, interpolated linearly in Z between
# the measured Cp of Gd2O3 and Lu2O3, not a measurement of Tm2O3).
CAL = 4.184 # J, thermochemical calorie
justice_T = ( 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 80, 90, 100,
              110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230,
              240, 250, 260, 270, 273.15, 280, 290, 298.15, 300, 310, 320,
              330, 340, 350 )
justice_tm_cp = ( 0.804, 1.480, 1.976, 2.515, 3.128, 3.810, 4.514, 5.226,
                  5.942, 6.658, 7.371, 8.778, 10.153, 11.496, 12.808, 14.091,
                  15.341, 16.549, 17.704, 18.793, 19.81, 20.75, 21.62, 22.42,
                  23.16, 23.84, 24.48, 25.06, 25.60, 26.09, 26.53, 26.93,
                  27.05, 27.30, 27.64, 27.90, 27.95, 28.25, 28.52, 28.75,
                  28.96, 29.16 )
lattice_T = ( 5, 10, 25, 50, 100, 150, 200, 250, 300, 350 )
justice_lattice = ( 0.011, 0.079, 0.989, 4.461, 10.775, 16.066, 19.96,
                    22.75, 24.64, 26.02 )
cf = ' (with the crystal-field part)'
ref_cp = ( lattice_T, justice_lattice, 'lattice Cp' )
justice_cp = [
    ( justice_T, justice_tm_cp, compare.measured(
        'Cp, Justice et al. 1969 (Table II, with the crystal-field part)' ),
      'o' ),
    ( lattice_T, justice_lattice, (
        'lattice part of Cp, Justice et al. 1969 (Table IV, interpolated '
        'between Gd2O3 and Lu2O3)' ), '^' ) ]
justice_s = None


def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ) )

def dyn():
    # VDOS candidates (label, data file): the curves of the old file, kept in
    # the new one, and those of phonondb.
    return ( ( compare.old( 'VDOS of Ramic (phonondb 2018), kept' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'VDOS of phonondb (PBEsol, retrieved'
                                  ' 2026-12-13)' ),
               matutils.subdir( 'output' ) / fn_phonondb ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( f'old file, {old_src}', load( inp / fn, ';comp=bragg' ),
              '-' ) ]
    for lbl, f, ls in cifs:
        out.append( ( lbl, plots.bragg_from_cif( inp / f, new.info ), ls ) )
    return out

def distances( info ):
    # Distances (Aa) from Ln on the 8b and 24d sites to their 6 nearest O
    # (8b: the sites with 6 equal distances, any origin).
    a = info.structure_info['a']
    pos = { ai.atomData.displayLabel() : np.array( ai.positions )
            for ai in info.atominfos }
    out = {}
    for p in pos[el]:
        d = pos['O'] - p
        d -= np.round( d )
        d = np.sort( a * np.linalg.norm( d, axis = 1 ) )[:6]
        out.setdefault( '8b' if np.ptp( d ) < 1e-3 else '24d', d )
    return out

def print_distances( structs ):
    for lbl, m, _ in structs:
        d = distances( m.info )
        print( f'{lbl}: a={m.info.structure_info["a"]:.4f}, {el}(8b)-O '
               f'{d["8b"].mean():.4f}, {el}(24d)-O '
               + '/'.join( f'{x:.4f}' for x in sorted( set(
                   np.round( d['24d'], 4 ) ) ) )
               + f' (mean {d["24d"].mean():.4f}) Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[0][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the'
                   f' new file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{el}2O3 at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def without_uij():
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    c.set_atomsites( [ ( lbl, *pos ) for lbl, pos in (
        ( el, ( 0.25, 0.25, 0.25 ) ), ( el, ( x, 0, 0.25 ) ),
        ( 'O', o ) ) ] )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    xs = without_uij().scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( f'{el}2O3 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )

def check_uij():
    # Structure factors of the new file against an independent calculation
    # from the listed sites and uij (scaled to the msd as NCrystal does) and
    # the operations of Ia-3 of spglib, also with the off-diagonal uij of O
    # negated (to show that the check is sensitive to them).
    import spglib
    info = NC.createInfo( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                          ';dcutoff=0.8' )
    a = info.structure_info['a']
    ad = { ai.atomData.displayLabel() : ai for ai in info.atominfos }
    sym = spglib.get_symmetry_from_database( 502 ) # Ia-3, standard setting
    st = phonondb()['sites']
    hkl = np.array( [ v for h in info.hklObjects()
                      for v in zip( h.h, h.k, h.l, strict = True ) ] )
    f2 = np.array( [ h.f2 for h in info.hklObjects()
                     for _ in h.h ] )

    def calc( flip ):
        F = np.zeros( len( hkl ), dtype = complex )
        for lbl, pos, e in ( ( f'{el}8b', ( 0.25, 0.25, 0.25 ), el ),
                             ( f'{el}24d', ( x, 0, 0.25 ), el ),
                             ( 'O48e', o, 'O' ) ):
            u = [ float( f'{v:.4g}' ) for v in st[lbl]['uij'] ]
            if flip and e == 'O':
                u[3:] = [ -v for v in u[3:] ]
            U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                            [ u[4], u[5], u[2] ] ] )
            U *= ad[e].msd / ( np.trace( U ) / 3 )
            b = ad[e].atomData.coherentScatLenFM() / 10
            seen = []
            for R, t in zip( sym['rotations'], sym['translations'],
                             strict = True ):
                p = ( R @ np.asarray( pos ) + t ) % 1.0
                if any( np.allclose( p, s ) for s in seen ):
                    continue
                seen.append( p )
                q = hkl / a
                F += b * np.exp( 2j * np.pi * hkl @ p - 2 * np.pi**2
                                 * np.einsum( 'ni,ij,nj->n', q,
                                              R @ U @ R.T, q ) )
        return np.abs( F )**2

    for lbl, flip in ( ( 'as listed', False ),
                       ( 'off-diagonal uij of O negated', True ) ):
        dev = np.abs( calc( flip ) / f2 - 1 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev.max():.1e} '
               f'({len( hkl )} hkl, d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = 3
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.5 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    ( lo, so ), ( lc, sc ) = zip( [ d[0] for d in dyn() ],
                                  compare.styles( [ d[0] for d in dyn() ] ),
                                  strict = True )
    for ax, e, w in zip( axs, ( el, 'O' ), ( 0.4, 0.6 ), strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, label = lo, **so )
        ax.plot( 1e3 * E, ph[e] / 1e3, label = lc, **sc )
        tot_file = tot_file + w * np.interp( E, Ef, gf, right = 0.0 )
        tot_ph = tot_ph + w * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, am = compare.mp_phonon_dos( mpid )
    axs[2].plot( 1e3 * E, tot_file / 1e3, **so )
    axs[2].plot( 1e3 * E, tot_ph / 1e3, **sc )
    lm = compare.candidate( f'Materials Project (mp-{mpid}, own cell '
                            f'a={am:.3f}Aa), total only' )
    axs[2].plot( 1e3 * Em, gm / 1e3, label = lm,
                 **compare.styles( [ lc, lm ] )[1] )
    axs[2].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 85 )
    plots.save( fig, 'vdos.svg' )

def plot_msd():
    # msd of the VDOS candidates (no measured displacements known).
    ph = phonondb()['elements']
    review.plot_msd( dyn(), ( el, 'O' ), [], [ ( 'phonondb (phonopy)', 293, {
        e : v['msd'] for e, v in ph.items() } ) ], tmax = 800 )

def thermo( f, T ):
    # Harmonic Cv and S of a data file per mol of formula units.
    curves = [ ( n, compare.full_vdos( f, e ) )
               for n, e in ( ( 2, el ), ( 3, 'O' ) ) ]
    return ( np.array( [ sum( n * compare.cv( E, g, t ) for n, ( E, g )
                              in curves ) for t in T ] ),
             np.array( [ sum( n * compare.entropy( E, g, t ) for n, ( E, g )
                              in curves ) for t in T ] ) )

def plot_thermo( plt ):
    # Harmonic Cv and S of the VDOS candidates per mol of formula units,
    # against Cp (fit above 298.15K) and S(298.15K) adopted by Konings et al.
    # 2014 (Table 88) and the data of Justice et al. 1969 (justice_cp,
    # justice_s), with Cv/Cp-1 against the lattice Cp of ref_cp.
    T = np.linspace( 5, 1500, 300 )
    Tk = np.linspace( 298.15, 1500, 100 )
    c0, c1, c2 = konings_cp
    Tr = np.asarray( ref_cp[0], dtype = float )
    cr = CAL * np.asarray( ref_cp[1] )
    sel = Tr >= 20 # below, the values are too uncertain
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.4 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ d[0] for d in dyn() ] ), strict = True ):
        cv, s = thermo( f, T )
        axs[0].plot( T, cv, label = f'Cv, {lbl}', **st )
        axs[2].plot( T, s, label = f'S, {lbl}', **st )
        r = thermo( f, Tr[sel] )[0] / cr[sel] - 1
        axs[1].plot( Tr[sel], r, marker = 'o', ms = 3, **st )
        print( f'{lbl}: Cv / {ref_cp[2]} - 1 at ' + ', '.join(
            f'{t:g}K {v:+.1%}' for t, v in zip( Tr[sel], r, strict = True ) ) )
    axs[0].plot( Tk, c0 + c1 * Tk - c2 / Tk**2, 'k--', lw = 1,
                 label = compare.measured( f'Cp, Konings et al. 2014{cf}' ) )
    for Tj, cj, lbl, mk in justice_cp:
        axs[0].plot( Tj, CAL * np.asarray( cj ), mk, ms = 3, mfc = 'none',
                     color = 'k', label = lbl )
    if justice_s:
        axs[2].plot( justice_s[0], CAL * np.asarray( justice_s[1] ), 'o',
                     ms = 3, mfc = 'none', color = 'k', label = justice_s[2] )
    else:
        axs[2].plot( [ 298.15 ], [ konings_s298 ], 'ko', ms = 4,
                     label = compare.measured( 'S(298.15K), Konings et al. '
                                               f'2014{cf}' ) )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol)]' )
    axs[1].set_ylabel( f'Cv / {ref_cp[2]} - 1' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlim( 0, 360 )
    axs[2].set_ylabel( 'Entropy [J/(K mol)]' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
    for ax in ( axs[0], axs[2] ):
        ax.set_xlim( 0, 1500 )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 6 )
    axs[0].set_title( f'{el}2O3, per mol of formula units' )
    plots.save( fig, 'thermo.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def zimmerman():
    # Table 1 of Zimmerman et al. 1967 (input/): total, absorption and
    # nuclear scattering cross sections of Tm at 0.025 eV (barn per Tm,
    # O subtracted) with their errors.
    f = matutils.subdir( 'input' ) / 'zimmerman1967_table1.csv'
    lines = [ x for x in f.read_text().splitlines() if not x.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    r = next( dict( zip( keys, x.split( ',' ), strict = True ) )
              for x in lines[1:] if x.startswith( f'{el},' ) )
    return { k : ( float( r[f'{k}_b'] ), float( r[f'{k}_err'] ) )
             for k in ( 'total', 'absorption', 'scattering' ) }

def zimmerman_check():
    # Table 1 of Zimmerman et al. against the element data of NCrystal at
    # 0.025 eV, and what remains of the total (paramagnetic scattering).
    z = zimmerman()
    ad = NC.atomDB( el )
    e0 = 0.025
    sa = ad.captureXS() * np.sqrt( 0.0253 / e0 )
    sb = ad.coherentXS() + ad.incoherentXS()
    t, a, s = ( z[k][0] for k in ( 'total', 'absorption', 'scattering' ) )
    dp = np.sqrt( sum( z[k][1]**2 for k in z ) )
    print( f'Zimmerman et al. 1967, {el} at {e0} eV: total'
           f' {t:g}({z["total"][1]:g}),'
           f' absorption {a:g}({z["absorption"][1]:g}) against NCrystal'
           f' {sa:.1f} ({100 * ( sa / a - 1 ):+.1f}%), scattering'
           f' {s:g}({z["scattering"][1]:g}) against NCrystal free'
           f' {ad.freeScatteringXS():.2f}, bound {sb:.2f}; total less'
           f' absorption and scattering {t - a - s:.0f}({dp:.0f}) barn;'
           f' total less NCrystal 1/v absorption and free scattering'
           f' {t - sa - ad.freeScatteringXS():.1f} barn' )

def plot_zimmerman( ax ):
    # Table 1 of Zimmerman et al. at 0.025 eV, in the plot of plot_absorption.
    z = zimmerman()
    for k, mk in ( ( 'total', 's' ), ( 'absorption', 'v' ),
                   ( 'scattering', '^' ) ):
        ax.errorbar( [ 0.025 ], [ z[k][0] ], [ z[k][1] ], fmt = mk, ms = 5,
                     color = 'k', mfc = 'none', capsize = 2, label =
                     f'Zimmerman et al. 1967, Table 1: {k} (0.025 eV)' )

def plot_absorption( plt ):
    # Measured total cross sections of Tm (EXFOR, from Tm2O3 powders, with
    # the contribution of O subtracted) against the 1/v absorption of NCrystal
    # plus the free scattering cross section of Tm, per Tm atom.
    ad = NC.atomDB( el )
    E = np.geomspace( 1e-3, 2.0, 400 )
    sa = ad.captureXS() * np.sqrt( 0.0253 / E )
    fig, ax = plt.subplots( figsize = ( 6.4, 4.8 ), layout = 'constrained' )
    ax.plot( E, sa + ad.freeScatteringXS(), 'k-', lw = 1, label = (
        'NCrystal: 1/v absorption + free scattering' ) )
    ax.plot( E, sa, 'k:', lw = 1, label = 'NCrystal: 1/v absorption' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        e, xs, _ = compare.exfor( s )
        sel = e <= E[-1]
        ax.plot( e[sel], xs[sel], 'o', ms = 2, color = f'C{i}',
                 label = f'{lbl} (EXFOR {s})' )
        for e0 in ( 0.0253, 0.144 ):
            o = np.argsort( e )
            m = np.interp( np.log( e0 ), np.log( e[o] ), xs[o] )
            nc = ad.captureXS() * np.sqrt( 0.0253 / e0 ) \
                + ad.freeScatteringXS()
            print( f'EXFOR {s} at {e0}eV: {m:.1f} barn, NCrystal 1/v '
                   f'absorption + free scattering {nc:.1f} barn' )
    plot_zimmerman( ax )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( f'Cross section [barn/{el}]' )
    ax.set_xlim( E[0], E[-1] )
    fig.legend( *ax.get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6.5 )
    plots.save( fig, 'absorption.svg' )

# Files for ncrystal-datalib (the validation page of the data file).

formula = f'{el}2O3'
# The lattice heat capacities of Justice et al. 1969 shown (oxide,
# temperatures, values), and what the comment says of them.
lattice_sets = ( ( formula, lattice_T, justice_lattice ), )
lattice_text = (
    f'Lattice part of the heat capacity of {formula} estimated by Justice et'
    ' al. 1969, interpolated linearly in atomic number between the Cp'
    f' measured for Gd2O3 and Lu2O3, as the measured Cp of {formula} also'
    f' has the part of the crystal-field levels of {el}3+, which the phonon'
    ' spectra lack.' )
lattice_vs = 'it'
justice_ref = { 'authors' : [ 'B.H.Justice', 'E.F.Westrum', 'E.Chang',
                              'R.Radebaugh' ],
                'title' : 'Thermophysical properties of the lanthanide'
                ' oxides. IV. Heat capacities and thermodynamic properties of'
                ' thulium(III) and lutetium(III) oxides. Electronic energy'
                ' levels of several lanthanide(III) ions',
                'publication' : 'The Journal of Physical Chemistry 73 (1969)'
                ' 333', 'year' : 1969, 'doi' : '10.1021/j100722a010' }

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def cv_vs( T, cp_cal ):
    # Cv / Cp - 1 of the data file and of the phonondb variant at the
    # temperatures T, against Cp in cal/(K mol of Ln2O3).
    cp = CAL * np.asarray( cp_cal )
    return [ thermo( f, T )[0] / cp - 1 for _, f in dyn() ]

def cp_end( T, r ):
    # Where heat capacity plots end: the first temperature of the data from
    # 298.15 K on, from which on Cp exceeds the harmonic Cv of both data files
    # by more than they differ, and at least 300 K.
    ok = np.minimum( -r[0], -r[1] ) > np.abs( r[0] - r[1] )
    for i in np.flatnonzero( np.asarray( T ) >= 298.15 ):
        if ok[i:].all():
            return max( 300.0, T[i] )
    raise SystemExit( 'Cp does not exceed Cv by more than the candidates'
                      ' differ' )

def at( T, r, temps, fmt = spct ):
    # Values of r at the temperatures temps (of T), as percentages.
    v = [ fmt( r[list( T ).index( t )] ) for t in temps ]
    return ' and '.join( [ ', '.join( v[:-1] ), v[-1] ] if v[:-1] else v )

def thermo_texts():
    # Comment of the heat capacity plot, its end, and the numbers for the
    # reason of the phonondb variant.
    T = list( ref_cp[0] )
    r = cv_vs( T, ref_cp[1] )
    tend = cp_end( T, r )
    temps = ( 25, 50, 100, 300 )
    s = thermo( dyn()[0][1], [ 298.15 ] )[1][0]
    comment = (
        f'{lattice_text} The harmonic Cv of {fn} is'
        f' {at( T, r[0], temps )} from {lattice_vs} at 25, 50, 100 and 300 K,'
        f' that of phonondb {at( T, r[1], temps )}. At 10 K they are'
        f' {at( T, r[0], [ 10 ], pct )} and {at( T, r[1], [ 10 ], pct )}'
        f' below {lattice_vs}. From'
        f' {tend:g} K on, Cp exceeds the harmonic Cv of both by more than'
        ' they differ (by thermal expansion and anharmonicity), so the plot'
        ' ends there. No entropy is shown: the measured entropy of'
        f' {formula} at 298.15 K, {konings_s298:g} J/(K mol) (Konings et al.'
        ' 2014), includes that of the crystal-field levels, while the'
        f' harmonic entropy of {fn} is {s:.1f} J/(K mol).' )
    i = T.index( 25 )
    return comment, tend, ( r[1][i], r[0][i] )

def validation():
    no_vdos = ( f'No measured phonon spectrum of {formula} is among the data'
                ' used.' )
    cp_comment, tend, ( c25pd, c25 ) = thermo_texts()
    i10, i300 = justice_T.index( 10 ), justice_T.index( 300 )
    cf = justice_tm_cp[i300] / justice_lattice[lattice_T.index( 300 )] - 1
    cp_comment += (
        f' The measured Cp of {formula} (Justice et al. 1969, shown on'
        ' request) includes the crystal-field levels:'
        f' {CAL * justice_tm_cp[i10]:.2f} J/(K mol) at 10 K, and'
        f' {pct( cf )}'
        ' above the lattice part at 300 K.' )
    msd_f, msd_pd = ( review.msd_at( f, 293 ) for _, f in dyn() )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        f' phonondb (mp-{mpid}, no Born charges) from which the curves of'
        f' {fn} were made. Its harmonic Cv is {pct( c25pd )} below the'
        f' lattice part of Cp of {formula} estimated from Justice et al. 1969'
        f' at 25 K ({fn}: {pct( c25 )}). Its mean squared displacements at'
        f' 293 K are {msd_pd[el]:.5f} ({el}) and {msd_pd["O"]:.5f} Aa^2 (O),'
        f' against {msd_f[el]:.5f} and {msd_f["O"]:.5f} Aa^2 of {fn}. No'
        f' measured displacements of {formula} are among the data used.' )
    lo = formula.lower()
    cp_data = ''.join( f'''\
[[plot.data]]
literature = "justice1969_{name.lower()}_lattice"
divide_by = 5
gamma = [0, 0]
note = "lattice part of {name}, interpolated"

''' for name, _, _ in lattice_sets )
    return f'''\
# Validation of {fn} against the lattice heat capacity
# of Justice et al. 1969, and its measured heat capacity.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = {tend:g}

{cp_data}[[plot.data]]
literature = "justice1969_{lo}"
divide_by = 5
gamma = [0, 0]
note = "with the crystal-field part"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_vdos )}
'''

def export_lattice_cp( name, T, values ):
    # The lattice part of Cp of Justice et al. 1969 (Table IV) of the oxide
    # name, in J/(K mol).
    compare.export_literature(
        f'justice1969_{name.lower()}_lattice', justice_ref,
        f'Lattice part of the heat capacity of {name} per mol of {name},'
        ' from 5 to 350 K, from Table IV of the publication, converted from'
        ' cal/(K mol) with 1 cal = 4.184 J. Not a measurement of'
        f' {name}: an estimate interpolated linearly in atomic number'
        ' between the heat capacities measured for Gd2O3 and Lu2O3, which'
        ' have no crystal-field contribution, so shown as calculated. At 5'
        f' K the value, {values[0]:g} cal/(K mol), has two significant'
        ' digits.',
        'heat_capacity', [ { 'temperatures_K' : list( T ),
                             'cp_J_per_K_mol' : [ float( f'{CAL * c:.4g}' )
                                                  for c in values ] } ],
        calculated = True )

def datalib():
    # Files for ncrystal-datalib: validation plots, the lattice heat
    # capacity of Justice et al. 1969, the displacements of Maslen et al.
    # 1996, and the data file with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    for name, T, values in lattice_sets:
        export_lattice_cp( name, T, values )
    compare.export_literature(
        f'justice1969_{formula.lower()}', justice_ref, 'Heat capacity Cp of'
        f' {formula} per mol of {formula}, from 10 to 350 K, measured by'
        ' adiabatic calorimetry on a sample of purity above 99.97%, as'
        ' smoothed in Table II of the publication, converted from cal/(K mol)'
        ' with 1 cal = 4.184 J. It includes the contribution of the'
        f' crystal-field levels of {el}3+, which is not in the phonon'
        ' spectra.', 'heat_capacity',
        [ { 'temperatures_K' : list( justice_T ),
            'cp_J_per_K_mol' : [ float( f'{CAL * c:.4g}' )
                                 for c in justice_tm_cp ] } ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        cv, s = thermo( f, [ 298.15 ] )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}; harmonic Cv {cv[0]:.2f} and S {s[0]:.2f} '
               'J/(K mol) at 298.15K' )
        for e in ( el, 'O' ):
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    for e, v in phonondb()['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in phonondb()['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}' )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd()
    plot_thermo( plt )
    plot_xs( plt )
    plot_absorption( plt )
    zimmerman_check()
    datalib()
    summary()

if __name__ == '__main__':
    main()
