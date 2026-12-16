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
# with uij of phonondb, measured or none, Ln-O distances, VDOS curves (of the
# file, of phonondb and of the Materials Project), msd against the measured
# displacements, heat capacity and entropy against measurements (and the
# lattice part of Cp estimated by Justice et al. 1969), total cross sections of
# the old and new file, and measured total cross sections of Ho against the 1/v
# absorption. Also a check of the uij orientation with independent structure
# factors, and the validation data for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots, review

fn = 'Ho2O3_sg206_HolmiumOxide.ncmat'
el = 'Ho'
mpid = 812
uuid = 'df12e7a7-fa60-4966-bf06-1ea723de215f'
old_src = 'COD 2101512 (Maslen et al. 1996), no uij'
cifs = ( ( 'COD 2106880 (Bartos et al. 1993, a=10.58)',
           'cod_2106880.cif', ':' ),
         ( 'COD 1541744 (Fert 1962)',
           'cod_1541744.cif', ':' ),
         ( 'mp-812 (DFT)',
           'mp-812.cif', '--' ) )
x = -0.03199
o = ( 0.3908, 0.1516, 0.3798 )
konings_s298 = 156.38
konings_cp = ( 121.9340, 10.11623e-3, 0.88628e6 )
exfor_sets = ( ( '30224006', 'Zimmerman et al. 1967' ),
               ( '12123002', 'Schermer 1964' ) )

# uij (Aa^2, U11 U22 U33 U12 U13 U23) at 293K of E. N. Maslen, V. A.
# Streltsov and N. Ishizawa, Acta Cryst. B 52 (1996) 414, Table 2
# (synchrotron data, Refinement 2), sites as in the file.
maslen_uij = { '8b' : ( 0.00378, 0.00378, 0.00378, 0.00066, 0.00066,
                        0.00066 ),
               '24d' : ( 0.00300, 0.00301, 0.00308, 0.0, 0.0, -0.00035 ),
               'O' : ( 0.0061, 0.0053, 0.0049, -0.0004, -0.0011, -0.0006 ) }

# Lattice part of Cp (cal/(K mol)) of Dy2O3 and Er2O3 of B. H. Justice, E.
# F. Westrum Jr., E. Chang and R. Radebaugh, J. Phys. Chem. 73 (1969) 333,
# doi:10.1021/j100722a010, Table IV: interpolated linearly in Z between the
# measured Cp of Gd2O3 and Lu2O3. That of Ho2O3 (Z between) is their mean.
CAL = 4.184 # J, thermochemical calorie
justice_T = ( 5, 10, 25, 50, 100, 150, 200, 250, 300, 350 )
justice_dy = ( 0.011, 0.083, 1.039, 4.530, 11.084, 16.525, 20.44, 23.15,
               25.03, 26.35 )
justice_er = ( 0.011, 0.080, 1.006, 4.484, 10.878, 16.219, 20.12, 22.88,
               24.77, 26.13 )
ho_lattice = [ ( a + b ) / 2 for a, b in zip( justice_dy, justice_er,
                                              strict = True ) ]
cf = ' (with the crystal-field part)'
ref_cp = ( justice_T, ho_lattice, 'lattice Cp' )
justice_cp = [ ( justice_T, ho_lattice, (
    'lattice part of Cp, mean of Dy2O3 and Er2O3 of Justice et al. 1969 '
    '(Table IV, interpolated between Gd2O3 and Lu2O3)' ), '^' ) ]
justice_s = None


def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn ) )

def dyn():
    # VDOS candidates (label, data file): the curves of the old file, kept in
    # the new one, and those of phonondb.
    return ( ( compare.old( 'VDOS of Ramic (phonondb 2018), kept' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'VDOS of phonondb (PBEsol, current)' ),
               matutils.subdir( 'output' ) / fn ) )

def maslen_ueq():
    # Ueq per element (Aa^2) of the uij of Maslen et al. (cubic cell: mean of
    # U11 U22 U33), Dy on 8b and 24d weighted 1:3.
    u = { k : sum( v[:3] ) / 3 for k, v in maslen_uij.items() }
    return { el : ( u['8b'] + 3 * u['24d'] ) / 4, 'O' : u['O'] }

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

def with_sites( pos = None, uij = None ):
    # Bragg scattering of the new file with other positions ((x, o), default
    # those of the file) and uij ({'8b','24d','O': uij}, default none).
    px, po = pos or ( x, o )
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    c.set_atomsites( [ ( lbl, *p, *( [ uij[k] ] if uij else [] ) )
                       for lbl, p, k in (
                           ( el, ( 0.25, 0.25, 0.25 ), '8b' ),
                           ( el, ( px, 0, 0.25 ), '24d' ),
                           ( 'O', po, 'O' ) ) ] )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    for i, ( lbl, m ) in enumerate( (
            ( 'uij of Maslen et al. 1996 (measured)',
              with_sites( uij = maslen_uij ) ),
            ( 'no uij (isotropic)', with_sites() ) ) ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i + 1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i + 1}' )
        print( f'Bragg cross section with {lbl}: mean |difference| to the new'
               f' file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)'
               )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( f'{el}2O3 at 293.15 K, uij compared (shapes only)' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    st = phonondb()['sites']
    for k, s in ( ( '8b', f'{el}8b' ), ( '24d', f'{el}24d' ),
                  ( 'O', 'O48e' ) ):
        print( f'uij of {k}, Maslen et al.: {list( maslen_uij[k] )}; '
               f'phonondb: {[ round( v, 6 ) for v in st[s]["uij"] ]}' )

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
    # msd of the VDOS candidates against the Ueq of Maslen et al. at 293K.
    ph = phonondb()['elements']
    review.plot_msd( dyn(), ( el, 'O' ), [
        ( compare.measured( 'Maslen et al. 1996, X-ray, 293K (Ueq)' ), 293,
          maslen_ueq() ) ], [ ( 'phonondb (phonopy)', 293, {
              e : v['msd'] for e, v in ph.items() } ) ], tmax = 800 )
    for lbl, f in dyn():
        m = review.msd_at( f, 293 )
        print( f'{lbl}: msd at 293K / Ueq of Maslen et al. - 1: ' + ', '.join(
            f'{e} {m[e] / u - 1:+.1%}' for e, u in maslen_ueq().items() ) )
    print( 'Ueq of Maslen et al.: ' + ', '.join(
        f'{e} {u:.5f}' for e, u in maslen_ueq().items() ) )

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

def plot_absorption( plt ):
    # Measured total cross sections of Ho (EXFOR, from Ho2O3 powders, with
    # the contribution of O subtracted) against the 1/v absorption of NCrystal
    # plus the free scattering cross section of Ho, per Ho atom.
    ad = NC.atomDB( el )
    E = np.geomspace( 1e-3, 2.0, 400 )
    sa = ad.captureXS() * np.sqrt( 0.0253 / E )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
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
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( f'Total cross section [barn/{el}]' )
    ax.set_xlim( E[0], E[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'absorption.svg' )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    E, ph = read_curves()
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : e,
        'origin' : ( f'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-{mpid}, https://mdr.nims.go.jp/datasets/{uuid}, '
                     'partial DOS with phonopy in ncrystal-dataprep '
                     f'(materials/{fn.removesuffix( ".ncmat" )})' ),
        'energy_eV' : E, 'density' : ph[e] } for e in ( el, 'O' ) ] )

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
    export()
    summary()

if __name__ == '__main__':
    main()
