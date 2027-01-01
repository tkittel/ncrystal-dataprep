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
# measurements, total cross sections of the old and new file, and measured
# total cross sections of Lu against the 1/v absorption. Also a check of the
# uij orientation with independent structure factors, the refined positions
# and Ueq of Guzik et al. 2014, and the files for ncrystal-datalib:
# validation plots, the heat capacity and entropy of Justice et al. 1969,
# the Ueq of Guzik et al. 2014 and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
from produce import fn_phonondb

from ncdataprep import compare, matutils, plots, review

fn = 'Lu2O3_sg206_LutetiumOxide.ncmat'
el = 'Lu'
mpid = 1427
old_src = 'COD 1548517 (Pavlik et al. 2017, 1123K, a=10.4786)'
cifs = ( ( 'COD 1537844 (Bommer 1939, a=10.396)',
           'cod_1537844.cif', ':' ),
         ( 'mp-1427 (DFT)',
           'mp-1427.cif', '--' ) )
x = -0.0333
o = ( 0.3916, 0.1524, 0.3798 )
konings_s298 = 109.96
konings_cp = ( 122.4593, 7.29001e-3, 2.03414e6 )
exfor_sets = ( ( '21025004', 'Brunner and Widder 1967' ),
               ( '30224021', 'Zimmerman et al. 1967' ) )

# Cp and S (cal/(K mol) of Lu2O3, smoothed from the measurements) of B. H.
# Justice, E. F. Westrum Jr., E. Chang and R. Radebaugh, J. Phys. Chem. 73
# (1969) 333, doi:10.1021/j100722a010, Table II. Lu3+ has no crystal-field
# levels: Cp is that of the lattice.
CAL = 4.184 # J, thermochemical calorie
justice_T = ( 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
              110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230,
              240, 250, 260, 270, 273.15, 280, 290, 298.15, 300, 310, 320,
              330, 340, 350 )
justice_lu_cp = ( 0.011, 0.077, 0.225, 0.489, 0.955, 1.563, 2.257, 2.980,
                  3.704, 4.416, 5.780, 7.064, 8.280, 9.444, 10.569, 11.666,
                  12.739, 13.787, 14.798, 15.761, 16.66, 17.50, 18.27, 18.99,
                  19.65, 20.29, 20.89, 21.45, 21.98, 22.47, 22.91, 23.31,
                  23.43, 23.68, 24.04, 24.32, 24.39, 24.72, 25.03, 25.30,
                  25.54, 25.76 )
justice_lu_s = ( 0.003, 0.022, 0.080, 0.176, 0.332, 0.558, 0.850, 1.199,
                 1.592, 2.019, 2.946, 3.934, 4.958, 6.001, 7.054, 8.113,
                 9.174, 10.236, 11.295, 12.349, 13.395, 14.431, 15.453,
                 16.460, 17.452, 18.426, 19.384, 20.325, 21.249, 22.156,
                 23.046, 23.918, 24.190, 24.773, 25.610, 26.281, 26.431,
                 27.236, 28.026, 28.801, 29.560, 30.303 )
cf = ''
ref_cp = ( justice_T, justice_lu_cp, 'Cp' )
justice_cp = [ ( justice_T, justice_lu_cp, compare.measured(
    'Cp, Justice et al. 1969 (Table II)' ), 'o' ) ]
justice_s = ( justice_T, justice_lu_s, compare.measured(
    'S, Justice et al. 1969 (Table II)' ) )


def rows( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

def guzik():
    # Table 2 of Guzik et al. 2014 (298 K): {crystal: {element: (Ueq, esd)}}
    # with Lu weighted 1:3 over the 8b and 24d sites, and {crystal: (x of
    # Lu2 in the setting of the file, (x, y, z) of O)}.
    ueq, pos = {}, {}
    for r in rows( 'guzik2014_table2.csv' ):
        v = float( r['Ueq'] )
        e = int( r['Ueq err'] ) * 10.0 ** -( len( r['Ueq'].split( '.' )[1] ) )
        u = ueq.setdefault( r['crystal'], {} )
        w = { 'Lu1' : 0.25, 'Lu2' : 0.75, 'O' : 1.0 }[r['atom']]
        e0 = u.get( r['atom'][:2], ( 0.0, 0.0 ) )
        u[r['atom'][:2]] = ( e0[0] + w * v, ( e0[1]**2 + ( w * e )**2 )**0.5 )
        if r['atom'] == 'Lu2':
            pos.setdefault( r['crystal'], [ None, None ] )[0] = (
                float( r['x'] ) + 0.5 )
        if r['atom'] == 'O':
            pos[r['crystal']][1] = tuple( float( r[k] ) for k in 'xyz' )
    return ueq, pos

def print_guzik():
    # Refined positions of Guzik et al. at the cell of the file: Lu-O
    # distances and Bragg cross sections against the DFT positions of the
    # file. Ueq at 298 K against the msd of the candidates.
    ueq, pos = guzik()
    ref = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    wl = np.linspace( 0.8, 7, 2000 )
    xr = ref.scatter.xsect( wl = wl )
    sel = xr > 0.05 * xr.max()
    text = ( matutils.subdir( 'results' ) / fn ).read_text()
    old = ( f'{el} .9667 0 1/4 ', 'O .3916 .1524 .3798 ' )
    assert all( t in text for t in old )
    for cr, ( xl, xo ) in pos.items():
        # (the uij of the file kept)
        t = text.replace( old[0], f'{el} {xl:.5f} 0 1/4 ' ).replace(
            old[1], 'O ' + ' '.join( f'{v:g}' for v in xo ) + ' ' )
        m = NC.directLoad( t, 'temp=293.15K;comp=bragg' )
        d = distances( m.info )
        dx = m.scatter.xsect( wl = wl )[sel] / xr[sel] - 1
        print( f'Guzik et al. 2014, positions of crystal {cr} at a=10.393:'
               f' {el}(8b)-O {d["8b"].mean():.4f}, {el}(24d)-O '
               + '/'.join( f'{v:.4f}' for v in sorted( set(
                   np.round( d['24d'], 4 ) ) ) )
               + f' Aa, Bragg cross sections against the file: mean'
               f' {100 * np.mean( np.abs( dx ) ):.2f}%, largest'
               f' {100 * np.max( np.abs( dx ) ):.2f}%' )
    for lbl, f in dyn():
        m = review.msd_at( f, 298 )
        print( f'{lbl}: msd at 298 K ' + ', '.join(
            f'{e} {m[e]:.5f} (' + ', '.join(
                f'crystal {cr} {spct( m[e] / u[e][0] - 1 )}'
                for cr, u in ueq.items() ) + ')' for e in ( el, 'O' ) ) )
    for cr, u in ueq.items():
        print( f'Guzik et al. 2014, crystal {cr}: Ueq ' + ', '.join(
            f'{e} {v:.5f}({1e5 * ve:.0f})' for e, ( v, ve ) in u.items() ) )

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
             ( compare.candidate( 'VDOS of phonondb (PBEsol, NIMS MDR)' ),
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
    # msd of the VDOS candidates against the X-ray Ueq of Guzik et al. 2014.
    ph = phonondb()['elements']
    ueq = guzik()[0]
    meas = [ ( compare.measured( f'Guzik et al. 2014, crystal {cr} (X-ray)' ),
               298, { e : v[0] for e, v in u.items() } )
             for cr, u in ueq.items() ]
    review.plot_msd( dyn(), ( el, 'O' ), meas, [ ( 'phonondb (phonopy)', 293, {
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
    # nuclear scattering cross sections of Lu at 0.025 eV (barn per Lu,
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

# The absorption of Lu with the resonance of Lu-176 (E0, Gamma of Zimmerman et
# al. 1967, input/): single level Breit-Wigner with Gamma_n much below Gamma
# (0.225 meV reduced width against 63 meV), so sigma_a(E) sqrt(E) follows the
# Lorentzian L(E) = 1/((E-E0)^2 + Gamma^2/4). With the thermal absorption of
# NCrystal (sigma_t at E_t = 0.0253 eV) and a share s of it from the
# resonance: sigma_a(E) = sigma_t sqrt(E_t/E) ((1-s) + s L(E)/L(E_t)). s is
# fitted to each EXFOR set up to 0.6 eV (the data start at 0.008 and 0.010
# eV), with the nuclear scattering of Table 1 (8 barn) added.
ET = 0.0253
fit_range = ( 0.002, 0.6 )

def lu176():
    f = matutils.subdir( 'input' ) / 'zimmerman1967_lu176_resonance.csv'
    r = { x.split( ',' )[0] : float( x.split( ',' )[1] )
          for x in f.read_text().splitlines()[1:] if not x.startswith( '#' )
          and not x.startswith( 'parameter' ) }
    return r['E0'], 1e-3 * r['Gamma']

def resonance_factor( E, s ):
    # sigma_a(E) / (1/v absorption through sigma_t at E_t).
    E0, G = lu176()
    L = lambda e: 1 / ( ( e - E0 )**2 + G**2 / 4 ) # noqa: E731
    return ( 1 - s ) + s * L( np.asarray( E ) ) / L( ET )

def resonance_total( E, s ):
    ad = NC.atomDB( el )
    return ( ad.captureXS() * np.sqrt( ET / np.asarray( E ) )
             * resonance_factor( E, s ) + zimmerman()['scattering'][0] )

def resonance_fit():
    # s fitted to each EXFOR set (least squares of data/model - 1), and the
    # mean of the fits.
    ss = np.linspace( 0.3, 0.9, 601 )
    out = {}
    for sid, _ in exfor_sets:
        e, xs, _ = compare.exfor( sid )
        k = ( e >= fit_range[0] ) & ( e <= fit_range[1] )
        chi = [ np.sum( ( xs[k] / resonance_total( e[k], x ) - 1 )**2 )
                for x in ss ]
        out[sid] = float( ss[np.argmin( chi )] )
    return out, float( np.mean( list( out.values() ) ) )

def resonance_check():
    # The fits, the shares of the thermal absorption expected from the
    # element data and from Zimmerman et al., the factor on the 1/v
    # absorption at some energies, the Westcott factor (Maxwellian density
    # at 293.6 K), and data against the model.
    ad = NC.atomDB( el )
    a5, a6 = NC.atomDB( 'Lu175' ).captureXS(), NC.atomDB( 'Lu176' ).captureXS()
    th = ( ad.captureXS() - a5 ) / ( a6 - a5 )
    fits, s = resonance_fit()
    print( 'Lu-176 resonance: s fitted ' + ', '.join(
        f'EXFOR {k} {v:.3f}' for k, v in fits.items() ) + f', mean {s:.3f};'
        f' Lu-176 share of the thermal absorption from the isotope data of'
        f' NCrystal {th * a6 / ad.captureXS():.3f} (abundance {th:.4f}),'
        ' without the 11 barn of bound states of Zimmerman et al.'
        f' {( ad.captureXS() - 11 - ( 1 - th ) * a5 ) / ad.captureXS():.3f}' )
    print( 'Absorption over 1/v: ' + ', '.join(
        f'{E:g} eV {resonance_factor( E, s ):.3f}'
        for E in ( 0.001, 0.005, 0.01, 0.0253, 0.05, 0.1, 0.145, 0.3 ) ) )
    kT = 8.617333262e-5 * 293.6
    E = np.linspace( 1e-7, 1.0, 400001 )
    n = np.sqrt( E ) * np.exp( -E / kT )
    for x in ( *fits.values(), s ):
        g = np.trapezoid( resonance_factor( E, x ) * n, E ) / np.trapezoid(
            n, E )
        print( f'Westcott factor at 293.6 K, s={x:.3f}: {g:.3f}' )
    def inv_v( E ):
        return ad.captureXS() * np.sqrt( ET / E ) + ad.freeScatteringXS()
    for sid, _ in exfor_sets:
        e, xs, _ = compare.exfor( sid )
        o = np.argsort( e )
        print( f'EXFOR {sid}: ' + ', '.join(
            f'{E:g} eV {np.interp( np.log( E ), np.log( e[o] ), xs[o] ):.0f}'
            f' (model {resonance_total( E, s ):.0f}, 1/v {inv_v( E ):.0f})'
            for E in ( 0.01, 0.015, 0.0253, 0.06, 0.1, 0.144, 0.2, 0.3,
                       0.5 ) ) )

def plot_absorption( plt ):
    # Measured total cross sections of Lu (EXFOR, from Lu2O3 powders, with
    # the contribution of O subtracted) against the 1/v absorption of NCrystal
    # plus the free scattering cross section of Lu, per Lu atom.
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
    s = resonance_fit()[1]
    ax.plot( E, resonance_total( E, s ), color = 'C3', lw = 1, label = (
        f'1/v absorption with the Lu-176 resonance (s={s:.2f}) + 8 barn' ) )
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
justice_ref = { 'authors' : [ 'B.H.Justice', 'E.F.Westrum', 'E.Chang',
                              'R.Radebaugh' ],
                'title' : 'Thermophysical properties of the lanthanide'
                ' oxides. IV. Heat capacities and thermodynamic properties of'
                ' thulium(III) and lutetium(III) oxides. Electronic energy'
                ' levels of several lanthanide(III) ions',
                'publication' : 'The Journal of Physical Chemistry 73 (1969)'
                ' 333', 'year' : 1969, 'doi' : '10.1021/j100722a010' }

guzik_ref = { 'authors' : [ 'M.Guzik', 'J.Pejchal', 'A.Yoshikawa', 'A.Ito',
                            'T.Goto', 'M.Siczek', 'T.Lis', 'G.Boulon' ],
              'title' : 'Structural investigations of Lu2O3 as single crystal'
              ' and polycrystalline transparent ceramic',
              'publication' : 'Crystal Growth & Design 14 (2014) 3327',
              'year' : 2014, 'doi' : '10.1021/cg500225v' }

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

def implied( d ):
    # How the phonon energies implied by a measured entropy compare with
    # those of the curves, from their relative change d (softening_file).
    return f'{pct( d )} {"above" if d > 0 else "below"}'

def validation():
    T = list( justice_T[1:] ) # (from 10 K, see datalib)
    s0 = CAL * np.asarray( justice_lu_s[1:] )
    r = cv_vs( T, justice_lu_cp[1:] )
    s = [ thermo( f, T )[1] for _, f in dyn() ]
    tend = cp_end( T, r )
    temps = ( 20, 25, 40, 100, 298.15 )
    cp_comment = (
        'Justice et al. 1969 (adiabatic calorimetry, smoothed values). Lu3+'
        ' has no crystal-field levels, so Cp is that of the lattice. The'
        f' harmonic Cv of {fn} is {at( T, r[0], temps )} from Cp at 20, 25,'
        ' 40, 100 and 298.15 K, that of phonondb'
        f' {at( T, r[1], temps )}. At 10 K they are'
        f' {at( T, r[0], [ 10 ], pct )} and {at( T, r[1], [ 10 ], pct )}'
        f' below it. From {tend:g} K on, Cp exceeds the harmonic Cv of both'
        ' by more than they differ (by thermal expansion and anharmonicity),'
        ' so the plot ends there.' )
    i, j = T.index( 298.15 ), T.index( 100 )
    ds = [ compare.softening_file( f, [ 298.15, 100 ],
                                   [ s0[i] / 5, s0[j] / 5 ] )
           for _, f in dyn() ]
    s_comment = (
        'Justice et al. 1969, from the measured heat capacity. At 298.15 K'
        f' the harmonic entropy of {fn} is {s[0][i]:.2f} J/(K mol), that of'
        f' phonondb {s[1][i]:.2f}, measured {s0[i]:.2f}. The measured'
        f' entropy implies phonon energies {implied( ds[0][0] )} those'
        f' of {fn} and {implied( ds[1][0] )} those of phonondb at'
        f' 298.15 K, and {implied( ds[0][1] )} and'
        f' {implied( ds[1][1] )} them at 100 K.' )
    k = T.index( 20 )
    msd_f, msd_pd = ( review.msd_at( f, 293 ) for _, f in dyn() )
    ueq = guzik()[0]
    m298 = [ review.msd_at( f, 298 ) for _, f in dyn() ]
    def msd_comment( e ):
        u2, u1 = ueq['2'][e][0], ueq['1'][e][0]
        w = ' (8b and 24d weighted 1:3)' if e == el else ''
        return (
            f'Equivalent isotropic displacements of {e}{w} from the single'
            ' crystal X-ray refinements of two crystals by Guzik et al.'
            ' 2014 (Table 2, 298 K, Mo K-alpha, absorption coefficient about'
            ' 70/mm). Crystal 2 (laser heated pedestal growth, colourless,'
            f' R1 0.035): {u2:.5f} Aa^2, crystal 1 (micro-pulling-down,'
            ' yellow, oxygen vacancies according to the authors, R1 0.042):'
            f' {u1:.5f} Aa^2. At 298 K the msd of {fn} is'
            f' {spct( m298[0][e] / u2 - 1 )} and'
            f' {spct( m298[0][e] / u1 - 1 )} from them, that of phonondb'
            f' {spct( m298[1][e] / u2 - 1 )} and'
            f' {spct( m298[1][e] / u1 - 1 )}. X-ray Ueq include static'
            ' displacements and depend on the absorption correction, which'
            ' is large here: the two crystals differ by'
            f' {pct( u1 / u2 - 1 )}.' )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        f' phonondb (mp-{mpid}, no Born charges) from which the curves of'
        f' {fn} were made. Its harmonic Cv is {pct( r[1][k] )} below the Cp'
        f' measured by Justice et al. 1969 at 20 K ({fn}: {pct( r[0][k] )}),'
        f' and its entropy at 298.15 K {pct( s[1][i] / s0[i] - 1 )} below'
        f' the measured one ({fn}: {pct( s[0][i] / s0[i] - 1 )}). Its mean'
        f' squared displacements at 293 K are {msd_pd[el]:.5f} ({el}) and'
        f' {msd_pd["O"]:.5f} Aa^2 (O), against {msd_f[el]:.5f} and'
        f' {msd_f["O"]:.5f} Aa^2 of {fn}. Both are below the X-ray Ueq of'
        ' Guzik et al. 2014 at 298 K, phonondb more so.' )
    no_vdos = ( f'No measured phonon spectrum of {formula} is among the data'
                ' used.' )
    lo = formula.lower()
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of Justice et al. 1969 and the Ueq of Guzik et al. 2014.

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

[[plot.data]]
literature = "justice1969_{lo}"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 400

[[plot.data]]
literature = "justice1969_{lo}_entropy"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_vdos )}

[[plot]]
kind = "msd"
title = "displacements of Lu"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "guzik2014_{lo}_lu_2"
element = "Lu"

[[plot.data]]
literature = "guzik2014_{lo}_lu_1"
element = "Lu"
extra = true

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = {q( msd_comment( 'O' ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "guzik2014_{lo}_o_2"
element = "O"

[[plot.data]]
literature = "guzik2014_{lo}_o_1"
element = "O"
extra = true
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the heat capacity and
    # entropy of Justice et al. 1969, and the data file with the phonon
    # spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    how = ( f' of {formula} per mol of {formula}, from 10 to 350 K, measured'
            ' by adiabatic calorimetry from 6 K on a sample of purity above'
            ' 99.97%, as smoothed in Table II of the publication (error below'
            ' 0.1% above 30 K), converted from cal/(K mol) with 1 cal = 4.184'
            ' J. Without the value at 5 K, below the lowest measurement. Lu3+'
            ' has no crystal-field levels.' )
    for ident, what, quantity, key, values in (
            ( '', 'Heat capacity Cp', 'heat_capacity', 'cp', justice_lu_cp ),
            ( '_entropy', 'Entropy', 'entropy', 's', justice_lu_s ) ):
        compare.export_literature(
            f'justice1969_{formula.lower()}{ident}', justice_ref, what + how,
            quantity, [ { 'temperatures_K' : list( justice_T[1:] ),
                          f'{key}_J_per_K_mol' : [ float( f'{CAL * c:.4g}' )
                                                   for c in values[1:] ] } ] )
    sample = {
        '1' : ' Crystal 1 of the publication (grown by micro-pulling-down,'
              ' yellow, a = 10.364(2) Aa, oxygen vacancies according to the'
              ' authors, R1 = 0.042).',
        '2' : ' Crystal 2 of the publication (laser heated pedestal growth'
              ' fibre, colourless, a = 10.403(2) Aa, R1 = 0.035).' }
    for cr, u in guzik()[0].items():
        for e, ( v, ve ) in u.items():
            how = ( ' 8b and 24d sites weighted 1:3' if e == el else
                    ' 48e site' )
            compare.export_literature(
                f'guzik2014_{formula.lower()}_{e.lower()}_{cr}', guzik_ref,
                f'Equivalent isotropic displacement Ueq of {e} in'
                f' {formula} ({how.strip()}), from single crystal X-ray'
                ' refinements at 298(2) K (Mo K-alpha, absorption coefficient'
                ' about 70/mm), Table 2 of the publication.' + sample[cr],
                'msd', [ { 'temperatures_K' : [ 298.0 ],
                           'msd_AA2' : [ round( v, 5 ) ],
                           'msd_err_AA2' : [ round( ve, 5 ) ] } ] )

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
    print_guzik()
    plot_thermo( plt )
    plot_xs( plt )
    plot_absorption( plt )
    zimmerman_check()
    resonance_check()
    datalib()
    summary()

if __name__ == '__main__':
    main()
