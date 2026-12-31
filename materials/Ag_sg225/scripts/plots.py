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


# Plots for the README: Bragg cross sections of the structures compared,
# heat capacity and entropy against the evaluation of Furukawa et al. 1968
# (with the phonon energies the entropy implies), msd against the measured
# Debye-Waller factor, and total cross sections against EXFOR. Also the
# files for ncrystal-datalib: validation plots and data from publications.

import csv
import itertools

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import bvk, compare, matutils, plots, review

THZ = 4.135667696 # meV per THz
a = 4.0862 # Aa

el = 'Ag'
mass = 107.87

# G. T. Furukawa, W. G. Saba and M. L. Reilly, NSRDS-NBS 18 (1968), Table 4
# (selected values of Cp and S of Ag, J/(K mol), rows chosen here, checked
# against the page), and the selected electronic heat capacity coefficient
# of their Fig. 3 (0.650(5) mJ/(K^2 mol)).
furukawa = { 'doi' : '10.6028/NBS.NSRDS.18', 'gamma' : 0.650e-3,
             'gamma_err' : 0.005e-3 }
furukawa_T = [ 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 120,
               150, 200, 250, 298.15 ]
furukawa_cp = [ 0.0243, 0.183, 0.670, 1.647, 3.066, 4.774, 8.419, 11.66,
                14.27, 16.30, 17.87, 19.11, 20.10, 21.54, 22.90, 24.16,
                24.88, 25.35 ]
furukawa_S = [ 0.0103, 0.0636, 0.215, 0.530, 1.043, 1.750, 3.625, 5.862,
               8.228, 10.59, 12.87, 15.05, 17.12, 20.92, 25.88, 32.66,
               38.14, 42.56 ]

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Ag at 293K (Aa^2).
butt = ( 0.79, 0.02 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1, Ag:
# nu_m (THz), T_m (K), f_-2, f_2 of their model of the Debye-Waller factor,
# fitted to a phonon density of states from measured dispersion.
sears = ( 5.09, 244, 4.131, 0.458 )

exfor_sets = ( ( '11762003', 'Allen 1954' ), ( '11139004', 'Havens 1946' ),
               ( '31550002', 'Kim 2004' ), ( '11947002', 'Wood 1956' ),
               ( '30852002', 'Shin 2018' ) )

def stdlib():
    return matutils.subdir( 'results' ) / fn

def bvk_file():
    return matutils.subdir( 'output' ) / produce.fn_bvk

def bvk_label():
    return compare.candidate( 'Born-von Karman, 4 neighbours, Kamitakahara'
                              ' and Brockhouse 1969' )

def read_csv( name ):
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    return list( csv.DictReader( lines ) )

units = { '[001]' : np.array( [ 0, 0, 1. ] ),
          '[011]' : np.array( [ 0, 1, 1. ] ) / np.sqrt( 2 ),
          '[111]' : np.array( [ 1, 1, 1. ] ) / np.sqrt( 3 ) }

def drexel_points():
    # (branch, q in 2pi/a, nu in THz, error) of Table 1 of Drexel 1972, the
    # three misprinted rows left out.
    return [ ( r['direction'] + r['branch'], units[r['direction']]
               * float( r['q_invA'] ) * a / ( 2 * np.pi ),
               float( r['omega_1e13rad_s'] ) * 10 / ( 2 * np.pi ),
               float( r['omega_err'] ) * 10 / ( 2 * np.pi ) )
             for r in read_csv( 'drexel1972_table1.csv' )
             if r['misprint'] == '0' ]

def drexel_shells( col ):
    # Force constant matrices (N/m) of the models of Table 2 of Drexel 1972
    # (10^3 dyn/cm) with col = 'lmax1' to 'lmax4' neighbour shells.
    c = { r['l'] + r['Phi'][4:].upper() : float( r[col] )
          for r in read_csv( 'drexel1972_table2.csv' ) if r['l'] and r[col] }
    out = [ bvk.shell( ( 1, 1, 0 ), xx = c['1XX'], xy = c['1XY'],
                       zz = c['1ZZ'] ) ]
    if '2XX' in c:
        out.append( bvk.shell( ( 2, 0, 0 ), xx = c['2XX'], yy = c['2YY'] ) )
    if '3XX' in c:
        out.append( bvk.shell( ( 2, 1, 1 ), xx = c['3XX'], yy = c['3YY'],
                               xy = c['3XZ'], xz = c['3XZ'],
                               yz = c['3YZ'] ) )
    if '4XX' in c:
        out.append( bvk.shell( ( 2, 2, 0 ), xx = c['4XX'], xy = c['4XY'],
                               zz = c['4ZZ'] ) )
    return out

def model_rms( shells ):
    # rms deviation (THz) from the phonons of Drexel (nearest branch), by
    # branch and in all.
    d = {}
    for br, q, nu, _ in drexel_points():
        E = bvk.energies( shells, mass, [ q ] )[0] / THZ
        d.setdefault( br, [] ).append( float( np.min( np.abs( E - nu ) ) ) )
    rms = lambda v: float( np.sqrt( np.mean( np.square( v ) ) ) ) # noqa: E731
    every = [ x for v in d.values() for x in v ]
    return { k : rms( v ) for k, v in d.items() }, rms( every )

def bvk_numbers():
    # The models of Drexel 1972 (Table 2), of Table 5 of Dutton et al. 1972
    # and of Kamitakahara and Brockhouse 1969 (both signs of 3YZ) against
    # the phonons of Drexel, the evaluated heat capacity and
    # entropy less gamma T, and the msd of Butt et al.
    T = np.asarray( furukawa_T, dtype = float )
    g = furukawa['gamma']
    cp = np.asarray( furukawa_cp ) - g * T
    S = np.asarray( furukawa_S ) - g * T
    at = [ 5, 10, 20, 30, 50, 100, 200, 298.15 ]
    sel = [ furukawa_T.index( t ) for t in at ]
    print( 'Cv/(Cp-gamma T)-1 and S/S-1 at ' + ', '.join(
        f'{t:g}' for t in at ) + ' K' )
    th = compare.theta0( *compare.full_vdos( stdlib() ) )
    print( f'  {fn}: ' + ' '.join( f'{x:+.3f}' for x in (
        compare.cv_file( stdlib(), T ) / cp - 1 )[sel] ) + ' S ' + ' '.join(
            f'{x:+.3f}' for x in ( compare.entropy_file( stdlib(), T ) / S
                                   - 1 )[sel] ) + f', theta0 {th:.1f} K' )
    models = [ ( f'Drexel lmax={k}', drexel_shells( f'lmax{k}' ) )
               for k in range( 1, 5 ) ]
    models.append( ( 'Dutton et al. Table 5', produce.dutton_shells() ) )
    models.append( ( 'Kamitakahara and Brockhouse',
                     produce.kamitakahara_shells() ) )
    models.append( ( 'Kamitakahara and Brockhouse, 3YZ +0.005',
                     produce.kamitakahara_shells( 0.005 ) ) )
    for name, sh in models:
        Ew = bvk.mesh_energies( sh, mass, 'fcc', 64, 8, 4 )
        x, gx = bvk.vdos( Ew, 0.05 )
        dc = np.array( [ compare.cv( x, gx, t ) for t in T ] ) / cp - 1
        ds = np.array( [ compare.entropy( x, gx, t ) for t in T ] ) / S - 1
        br, tot = model_rms( sh )
        print( f'  {name}: ' + ' '.join( f'{v:+.3f}' for v in dc[sel] )
               + ' S ' + ' '.join( f'{v:+.3f}' for v in ds[sel] )
               + f', theta0 {compare.theta0( x, gx ):.1f} K, msd at 293.15 K'
               f' {bvk.msd( Ew, mass, 293.15 ):.5f} Aa^2, phonons rms'
               f' {tot:.3f} THz (' + ', '.join(
                   f'{k} {v:.3f}' for k, v in br.items() ) + ')' )

def martin():
    # T (K) and Cp (J/(K mol)) of D. L. Martin 1966 as compiled in Table 7 of
    # Smith and Fickett 1995 (3 to 30 K), and the calorimetric Debye
    # temperature there.
    r = read_csv( 'smith1995_table7.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             np.array( [ float( x['Cp_J_per_K_mol'] ) for x in r ] ),
             np.array( [ float( x['theta_cal_K'] ) for x in r ] ) )

def elastic_theta( c11, c12, c44, rho, n ):
    # Debye temperature (K) of the sound velocities of cubic elastic
    # constants (Pa) at density rho (kg/m^3), n atoms per m^3, averaged over
    # 20000 random directions (Christoffel equation), and the velocities
    # (m/s) along [001], [110] and [111].
    d = np.random.default_rng( 1 ).normal( size = ( 20000, 3 ) )
    d /= np.linalg.norm( d, axis = 1 )[:, None]
    def vel( u ):
        G = ( c12 + c44 ) * np.einsum( 'ni,nj->nij', u, u )
        G[:, range( 3 ), range( 3 )] = c11 * u**2 + c44 * ( 1 - u**2 )
        return np.sqrt( np.linalg.eigvalsh( G ) / rho )
    th = ( 2 * np.pi * bvk.HBAR / bvk.KB * ( 3 * n / ( 4 * np.pi ) )**( 1 / 3 )
           * np.mean( vel( d )**-3.0 )**( -1 / 3 ) )
    return th, vel( np.array( list( units.values() ) ) )

def model_theta( shells ):
    # The same from the slopes of a Born-von Karman model at q = 0.005
    # (2pi/a).
    d = np.random.default_rng( 1 ).normal( size = ( 20000, 3 ) )
    d /= np.linalg.norm( d, axis = 1 )[:, None]
    dq = 0.005
    def vel( u ):
        return bvk.energies( shells, mass, dq * u ) * bvk.MEV / bvk.HBAR / (
            2 * np.pi * dq / ( 1e-10 * a ) )
    n = 4 / ( 1e-10 * a )**3
    th = ( 2 * np.pi * bvk.HBAR / bvk.KB * ( 3 * n / ( 4 * np.pi ) )**( 1 / 3 )
           * np.mean( vel( d )**-3.0 )**( -1 / 3 ) )
    return th, vel( np.array( list( units.values() ) ) )

def low_t_numbers():
    # The file and the models of Dutton et al. and of Kamitakahara and
    # Brockhouse against the Cp of Martin 1966 (less gamma T of Furukawa et
    # al.), and the Debye temperatures at 0 K: calorimetric, of the elastic
    # constants at 0 and 300 K (Table 9 of Smith and Fickett, with the
    # density of the file's cell, a=4.0862 Aa), and of the models' slopes.
    T, cp, th = martin()
    cl = cp - furukawa['gamma'] * T
    at = [ 3, 5, 10, 15, 20, 25, 30 ]
    sel = [ list( T ).index( t ) for t in at ]
    df = compare.cv_file( stdlib(), T ) / cl - 1
    print( 'Cv/(Cp-gamma T)-1 against Martin 1966 at ' + ', '.join(
        f'{t:g}' for t in at ) + ' K: file ' + ' '.join(
            f'{v:+.3f}' for v in df[sel] ) )
    models = ( ( 'Dutton et al. Table 5', produce.dutton_shells() ),
               ( 'Kamitakahara and Brockhouse',
                 produce.kamitakahara_shells() ),
               ( 'Kamitakahara and Brockhouse, 3YZ +0.005',
                 produce.kamitakahara_shells( 0.005 ) ) )
    for name, sh in models:
        x, gx = bvk.vdos( bvk.mesh_energies( sh, mass, 'fcc', 64, 8, 4 ),
                          0.05 )
        dm = np.array( [ compare.cv( x, gx, t ) for t in T ] ) / cl - 1
        print( f'  {name}: ' + ' '.join( f'{v:+.3f}' for v in dm[sel] )
               + f', theta0 {compare.theta0( x, gx ):.1f} K' )
    fur = dict( zip( furukawa_T, furukawa_cp, strict = True ) )
    print( 'Cp of Martin over Furukawa et al. - 1 at ' + ', '.join(
        f'{t:g}K {cp[list( T ).index( t )] / fur[t] - 1:+.3f}'
        for t in ( 5, 10, 15, 20, 25, 30 ) ) )
    rho = 4 * mass * bvk.AMU / ( 1e-10 * a )**3
    n = 4 / ( 1e-10 * a )**3
    out = { 'cal' : th[0] }
    for r in read_csv( 'smith1995_table9.csv' ):
        if r['T_K'] in ( '0', '300' ):
            t, v = elastic_theta( *( 1e9 * float( r[k] ) for k in (
                'C11_GPa', 'C12_GPa', 'C44_GPa' ) ), rho, n )
            out[f'el{r["T_K"]}'] = t
            print( f'elastic constants at {r["T_K"]} K: Debye temperature'
                   f' {t:.1f} K, sound velocities [001], [110], [111] (m/s) '
                   + ', '.join( ' '.join( f'{w:.0f}' for w in u ) for u in v ) )
    for name, sh in models:
        t, v = model_theta( sh )
        out[name] = t
        print( f'{name}, slopes: Debye temperature {t:.1f} K, sound'
               ' velocities ' + ', '.join(
                   ' '.join( f'{w:.0f}' for w in u ) for u in v ) )
    print( f'Debye temperature at 0 K: calorimetric (Martin) {th[0]:g} K,'
           f' file {compare.theta0( *compare.full_vdos( stdlib() ) ):.1f}'
           ' K' )
    return out

def plot_dispersion( plt ):
    # Phonons of Drexel 1972 and the branches of the model of Kamitakahara
    # and Brockhouse 1969 along the three directions of the measurement.
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ), sharey = True,
                             layout = 'constrained' )
    pts = drexel_points()
    for ax, ( d, u ) in zip( axs, units.items(), strict = True ):
        qmax = max( np.linalg.norm( p[1] ) for p in pts if p[0][:5] == d )
        s = np.linspace( 0, qmax * 1.03, 101 )
        ax.plot( s * 2 * np.pi / a, bvk.energies(
            produce.kamitakahara_shells(), mass, s[:, None] * u ) / THZ, '-',
                 color = 'C0', lw = 0.8 )
        sel = [ p for p in pts if p[0][:5] == d ]
        ax.errorbar( [ np.linalg.norm( p[1] ) * 2 * np.pi / a for p in sel ],
                     [ p[2] for p in sel ], [ p[3] for p in sel ], fmt = 'o',
                     ms = 3, color = 'k', mfc = 'none' )
        ax.set_title( d, fontsize = 8 )
        ax.set_xlabel( 'q [1/Aa]' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].plot( [], [], '-', color = 'C0', label = bvk_label() )
    axs[0].plot( [], [], 'o', color = 'k', mfc = 'none',
                 label = compare.measured( 'Drexel 1972, room temperature' ) )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def sears_msd( T ):
    # Eqs. 14 and 15 of Sears and Shelley (above T=0.2 T_m), msd in Aa^2.
    nu, tm, fm2, f2 = sears
    y = np.asarray( T ) / tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( mass * nu ) / ( 8 * np.pi**2 )

def plot_structures():
    inp = matutils.subdir( 'input' )
    n = review.load( stdlib(), ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, n.info ) # noqa: E731
    review.plot_structures(
        [ ( 'Ag_sg225.ncmat (a=4.0862)', n, '-' ),
          ( 'COD 9008459 (Wyckoff 1963)', cif( 'cod_9008459.cif' ), ':' ),
          ( 'mp-124 (DFT, a=4.1044)', cif( 'mp-124.cif' ), '--' ) ], 0,
        'Ag' )

def thermo():
    # Cv and entropy of the file against the evaluation of Furukawa et al.,
    # electronic part removed, and the entropy scaled VDOS (printed).
    T = np.asarray( furukawa_T, dtype = float )
    g = furukawa['gamma']
    lbl = compare.old( 'Hart et al. 2017 (DFT, 0 K)' )
    dev = compare.plot_thermo( [ ( lbl, stdlib() ),
                                 ( bvk_label(), bvk_file() ) ],
                               T, np.asarray( furukawa_cp ) - g * T,
                               np.asarray( furukawa_S ) - g * T,
                               'Furukawa et al. 1968, less gamma T', 300 )
    dc, ds = dev[lbl]
    for t, c, s in zip( T, dc, ds, strict = True ):
        print( f'T={t:g}K: Cv/(Cp-gamma T)-1 {c:+.3f}, phonon energies from '
               f'entropy {100 * s:+.1f}%' )
    return dict( zip( T, ds, strict = True ) )

def scaled( s, t, cfg = '' ):
    f = stdlib()
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    e0, e1 = di.vdosOrigEgrid()
    c = NC.NCMATComposer( str( f ) )
    c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), di.vdosOrigDensity() )
    return NC.directMultiCreate( c.create_ncmat(), f'temp={t}K{cfg}' )

def effect( d ):
    # msd and Bragg cross sections at 293.15K with the energies scaled to the
    # entropy at some temperatures, against the file.
    wl = np.array( [ 0.5, 0.8, 1.0, 2.0 ] )
    ref = review.load( stdlib(), ';comp=bragg' ).scatter.xsect( wl = wl )
    tot = review.load( stdlib() )
    for t in ( 50, 100, 200, 298.15 ):
        s = float( np.exp( d[t] ) )
        m = scaled( s, 293.15, ';comp=bragg' )
        mt = scaled( s, 293.15 )
        wlt = np.geomspace( 0.3, 10, 50 )
        dt = np.abs( compare.total_xs( mt, wlt )
                     / compare.total_xs( tot, wlt ) - 1 ).max()
        print( f'energies x{s:.4f} (entropy at {t:g}K): msd at 293.15K '
               f'{m.info.atominfos[0].msd:.5f} Aa^2, Bragg at 0.5, 0.8, 1, '
               '2Aa ' + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%' for x, y in
                                 zip( m.scatter.xsect( wl = wl ), ref,
                                      strict = True ) )
               + f', total at most {100 * dt:.2f}% different' )

def plot_msd():
    b = 8 * np.pi**2
    review.plot_msd( [ ( compare.old( 'Hart et al. 2017 (DFT, 0 K)' ),
                         stdlib() ), ( bvk_label(), bvk_file() ) ], [ el ],
                     [ ( compare.measured( f'B={butt[0]}({butt[1]*100:.0f})'
                                           'Aa^2, Butt et al. 1988' ), 293,
                         { el : butt[0] / b } ) ],
                     [ ( 'model of Sears and Shelley 1991', 293,
                         { el : float( sears_msd( 293 ) ) } ) ],
                     tmax = 400 )
    print( f'msd at 293K: file {review.msd_at( stdlib(), 293 )[el]:.5f}, '
           f'Butt et al. {butt[0] / b:.5f}({butt[1] / b:.5f}), Sears and '
           f'Shelley {sears_msd( 293 ):.5f} Aa^2' )

def plot_exfor( plt ):
    m = review.load( stdlib() )
    Em = np.geomspace( 0.002, 10, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), 'k', lw = 1,
                 label = 'Ag_sg225.ncmat, 293.15K' )
    bands = ( 0.01, 0.03, 0.1, 0.3, 0.6, 1.0, 2.0 )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs, _ = compare.exfor( s )
        sel = ( E > 1e-3 ) & ( E < 10 ) & ( xs > 0 )
        E, xs = E[sel], xs[sel]
        r = xs / compare.total_xs( m, NC.ekin2wl( E ) )
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        parts = []
        for a, b in itertools.pairwise( bands ):
            k = ( a <= E ) & ( b > E )
            if k.sum():
                parts.append( f'{a:g}-{b:g} {np.median( r[k] ):.3f}' )
        print( f'{lbl} ({s}): data/file median per band [eV] '
               + ', '.join( parts ) )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.6 )
    axs[1].set_ylabel( 'Data / Ag_sg225.ncmat' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Ag_sg225.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["temp=77K"]
comment = "COMMENT_XS"
xmin = 1e-3
xmax = 10

[[plot.data]]
exfor = "11762003"

[[plot.data]]
exfor = "11139004"

[[plot.data]]
exfor = "31550002"

[[plot.data]]
exfor = "11947002"

[[plot.data]]
exfor = "30852002"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 2
xmax = 300

[[plot.data]]
literature = "furukawa1968_ag"
gamma = [6.45e-04, 6.55e-04]
gamma_reference = "10.6028/NBS.NSRDS.18"

[[plot.data]]
literature = "martin1966_ag"
gamma = [6.45e-04, 6.55e-04]
gamma_reference = "10.6028/NBS.NSRDS.18"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "COMMENT_S"
xmin = 5
xmax = 300

[[plot.data]]
literature = "furukawa1968_ag_entropy"
gamma = [6.45e-04, 6.55e-04]
gamma_reference = "10.6028/NBS.NSRDS.18"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "COMMENT_MSD"
xmin = 2
xmax = 1235

[[plot.data]]
literature = "butt1988_ag"
element = "Ag"
"""

comments = {
    'COMMENT_XS' : """Absorption is 85 to 95% of the total cross section
    below 0.1 eV, and the phonon spectrum changes it by less than 0.1%, so
    these data test the element data only. There Allen 1954 and Shin 2018
    agree with Ag_sg225.ncmat
    within 1 to 2% (Havens 1946 is 4 to 7% below). Above 0.1 eV the
    resonance of Ag-109 at 5.19 eV, which NCrystal does not model
    (absorption proportional to 1/v), raises the measured cross sections:
    by up to 5% at 0.1 to 0.3 eV, 10 to 20% at 0.6 to 1 eV and 30 to 40%
    at 1 to 2 eV.""",
    'COMMENT_CP' : """The values selected by Furukawa et al. 1968 from the
    calorimetry of silver, less the electronic part. The phonon spectrum
    of Ag_sg225.ncmat, a calculation at 0 K with the PBE functional at a
    lattice parameter 1.8% above the measured one, is too soft: its
    harmonic heat capacity exceeds the measured one by 27 to 34% from 5
    to 25 K, 11% at 50 K and 3% at 100 K, which a harmonic heat capacity
    can not do. Above, Cp exceeds the harmonic Cv by thermal expansion
    and anharmonicity, so the entropy plot is the better test there. The
    Born-von Karman model of Kamitakahara and Brockhouse 1969, fitted to
    the dispersion measured at 296 K, is 2, 5, 8 and 6% above the measured
    Cp at 5, 10, 20 and 30 K and 3% at 50 K. It is not proposed
    for its displacements (below). The measured Cp of Martin 1966 from 3
    to 30 K (as compiled by Smith and Fickett 1995) agrees with the
    evaluation within 0.8% and confirms the excess of Ag_sg225.ncmat
    (+54% at 3 K, +30 to 34% at 5 to 20 K). Its Debye temperature at 0
    K, 226.6 K, agrees with 227.0 K from the elastic constants at 0 K, against
    145.9 K of Ag_sg225.ncmat and 225.0 K of the model.""",
    'COMMENT_S' : """The entropy at a temperature tests the phonon
    energies there. Ag_sg225.ncmat is above the evaluated entropy at all
    temperatures: its phonon energies are too low by 4.5% at 50 K, 7.2%
    at 100 K, 7.6% at 200 K and 6.8% at 298 K. With its energies scaled
    by 1.070 (the entropy at 298 K), its Bragg cross sections at 293 K
    would be 15%, 11% and 8% higher at 0.5, 0.8 and 1 Aa wavelength.""",
    'COMMENT_MSD' : """Butt et al. 1988 recommend B = 0.79(2) Aa^2 at
    293 K from several diffraction studies, a mean squared displacement of
    0.0100(3) Aa^2. Ag_sg225.ncmat gives 0.0109 Aa^2, 9% more, as
    expected from its too soft phonon spectrum. Scaled to the evaluated
    entropy at 298 K, the spectrum gives 0.0095 Aa^2 (5% below the
    measurement), and a model fitted to the phonon density of states from
    the measured dispersion (Sears and Shelley 1991) 0.0093 Aa^2. The
    Born-von Karman model of Kamitakahara and Brockhouse 1969, fitted to
    the measured dispersion, gives 0.0090 Aa^2, 10% below the
    measurement.""",
}

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    text = validation.lstrip( '\n' )
    for k, v in comments.items():
        text = text.replace( k, ' '.join( v.split() ) )
    compare.export_validation( fn, text )
    fref = ref( [ 'G.T.Furukawa', 'W.G.Saba', 'M.L.Reilly' ], 'Critical'
                ' analysis of the heat-capacity data of the literature and'
                ' evaluation of thermodynamic properties of copper, silver,'
                ' and gold from 0 to 300 K', 'NSRDS-NBS 18 (1968)', 1968,
                furukawa['doi'] )
    origin = ( ' of silver from 5 to 298.15 K, selected values of Table 4 of'
               ' the publication (a selection of its rows), from'
               ' its critical analysis of the calorimetry in the literature,'
               ' including the electronic part (gamma = 0.650(5) mJ/(K^2'
               ' mol), Fig. 3 there). An evaluation, so shown as'
               ' calculated.' )
    compare.export_literature(
        'furukawa1968_ag', fref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : furukawa_T,
                             'cp_J_per_K_mol' : furukawa_cp } ],
        calculated = True )
    compare.export_literature(
        'furukawa1968_ag_entropy', fref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : furukawa_T, 's_J_per_K_mol' : furukawa_S } ],
        calculated = True )
    compare.export_literature(
        'butt1988_ag', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of silver at 293 K, the value recommended in'
        ' Table 1 of the publication from the diffraction measurements'
        ' listed in its Table 2.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )

def export_martin():
    T, cp, _ = martin()
    compare.export_literature(
        'martin1966_ag', ref( [ 'D.R.Smith', 'F.R.Fickett' ], 'Low-'
                              'temperature properties of silver', 'Journal of'
                              ' Research of the National Institute of'
                              ' Standards and Technology 100 (1995) 119-171',
                              1995, '10.6028/jres.100.012' ),
        'Heat capacity Cp of silver (99.999%) from 3 to 30 K, measured by'
        ' D. L. Martin, Phys. Rev. 141 (1966) 576, as compiled in Table 7 of'
        ' the publication (J/(K g-atom) column), including the electronic'
        ' part.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : cp.tolist() } ] )

def main():
    plt = plots.plt()
    plot_structures()
    d = thermo()
    effect( d )
    bvk_numbers()
    low_t_numbers()
    plot_dispersion( plt )
    plot_msd()
    plot_exfor( plt )
    datalib()
    export_martin()
    review.summary( [ ( 'Ag_sg225.ncmat', stdlib() ) ], [ el ] )

if __name__ == '__main__':
    main()
