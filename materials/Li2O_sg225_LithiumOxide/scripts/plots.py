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
# VDOS curves, heat capacity against Johnston and Bauer (1951), heat
# capacity and entropy against NIST-JANAF, msd against neutron diffraction
# (Farley et al. 1991), phonon branches against the measured zone centre
# energies (Osaka and Shindo 1984) and sound velocities (Hull et al. 1988),
# and total cross sections. Also the files for ncrystal-datalib.

import NCrystal as NC
import numpy as np
from produce import (
    alpha293_grueneisen,
    cp_minus_cv_factor,
    cv_measured,
    elements,
    farley_msd,
    fn,
    fn_farley,
    fn_mp,
    fractions,
    gamma_ratios,
    hull_elastic,
    johnston,
    johnston_s298,
    johnston_s298_printed,
    johnston_smoothed,
    osaka,
    phonondb,
    shellmodel,
    text_value,
    velocity,
)

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'phonondb 2018 and OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-1960 (PBEsol), phonopy' )
MP = compare.candidate( 'Materials Project mp-1960 (pheasy), phonopy' )
SM = compare.candidate( 'shell model, Farley et al. 1988' )
THz_meV = 4.135667696
# Below this temperature (K) the empty calorimeter of Johnston and Bauer took
# almost 90% of the heat (p. 1119 of the publication).
T_CALORIMETER = 30.0
cifs = ( ( 'COD 1011372 (Zintl et al. 1934)', 'cod_1011372.cif' ),
         ( 'COD 1514086 (Farley et al. 1991, 293K)', 'cod_1514086.cif' ),
         ( 'COD 4121515 (David et al. 2007)', 'cod_4121515.cif' ),
         ( 'COD 4311895 (Cabana et al. 2004)', 'cod_4311895.cif' ),
         ( 'mp-1960 (PBE)', 'mp-1960.cif' ) )
directions = ( 'Gamma-X', 'Gamma-K-X', 'Gamma-L' )
direction_vectors = { 'Gamma-X' : [ 1, 0, 0 ], 'Gamma-K-X' : [ 1, 1, 0 ],
                      'Gamma-L' : [ 1, 1, 1 ] }
# Sound waves along the directions: (direction, branch, key of SOUND).
sound_waves = (
    ( 'Gamma-X', 'LA', ( '[100]', '[100]' ) ),
    ( 'Gamma-X', 'TA', ( '[100]', '[010]' ) ),
    ( 'Gamma-K-X', 'LA', ( '[110]', '[110]' ) ),
    ( 'Gamma-K-X', 'TA [001]', ( '[110]', '[001]' ) ),
    ( 'Gamma-K-X', 'TA [1-10]', ( '[110]', '[1-10]' ) ),
    ( 'Gamma-L', 'LA', ( '[111]', '[111]' ) ),
    ( 'Gamma-L', 'TA', ( '[111]', '[1-10]' ) ) )
gamma_modes = ( ( 'TO', 'T1u TO', 'IR' ), ( 'Raman', 'T2g', 'Raman' ),
                ( 'LO', 'T1u LO', 'IR' ) )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ), ( SM, out( fn_farley ) ) )

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 (COD 9009059)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Li', 'O', 4 ), ( 'O', 'Li', 8 ),
                                 ( 'Li', 'Li', 6 ) ) )
    review.plot_structures( s, 0, 'Li2O', wl = np.linspace( 0.5, 6.0, 551 ) )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.11 )

def debye_from_cv( c, t ):
    # Debye temperature (K) of the Debye model with heat capacity c
    # (J/(K mol Li2O)) at t (K), in its T^3 range.
    return float( np.cbrt( 12 * np.pi**4 / 5 * 3 * 8.314462618 * t**3 / c ) )

def debye0_elastic( T = 293.0 ):
    # Debye temperature (K) at 0K of the elastic constants of Hull et al.
    # at T (natural Li2O, density scaled as in produce.velocity), from the
    # sound velocities in 2000 directions.
    _, rho, c11, c12, c44 = hull_elastic()[T]
    M = 2 * 6.941 + 15.999
    rho *= M / ( 2 * 7.016 + 15.999 )
    v = compare.christoffel( compare.elastic_cubic( 1e9 * c11, 1e9 * c12,
                                                    1e9 * c44 ),
                             1e3 * rho, compare.sphere_directions( 2000 ) )
    return compare.debye_from_sound( v, 3 * 6.02214076e23 * 1e6 * rho / M )

def debye_low( f, t = 2.0 ):
    # Debye temperature (K) of the Debye model with the Cv of a data file at
    # t (K).
    c = compare.cv_file( f, [ t ] )[0]
    return float( np.cbrt( 12 * np.pi**4 / 5 * 8.314462618 * t**3 / c ) )

def cv_ratios( f, scale = 1.0 ):
    # (T, Cv of a data file / Cv from the measured Cp - 1) at the points of
    # Johnston and Bauer (Cp - Cv times scale).
    T, cp = johnston()
    return T, 3 * compare.cv_file( f, T ) / cv_measured( T, cp, scale ) - 1

def cpcv_scale():
    # Factor on Cp - Cv with the expansion at 293K of alpha293_grueneisen
    # (with the curves of the proposed file) instead of eq. (5) of Hull et al.
    return ( alpha293_grueneisen( out( fn ) ) / text_value( 'alpha293' ) )**2

def cv_range( f, lo, hi, raw = False ):
    # Smallest and largest Cv / (Cp - (Cp-Cv)) - 1 (Cv / Cp - 1 if raw) of a
    # data file at the measured points from lo to hi (K).
    t, r = cv_ratios( f, 0.0 if raw else 1.0 )
    sel = ( t > lo ) & ( t < hi )
    return float( r[sel].min() ), float( r[sel].max() )

def plot_heatcapacity():
    # Cv of the candidates against Cp of Johnston and Bauer (17 to 299K),
    # per mol of Li2O, with Cv / (Cp - (Cp-Cv)) - 1 against log(T).
    # Printed: ratios at some measured temperatures, Debye temperatures.
    plt = plots.plt()
    T, cp = johnston()
    ts, cs, _ = johnston_smoothed()
    Tc = np.geomspace( 10, 320, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    sel = ( 17.06, 25.01, 32.81, 41.04, 52.12, 64.51, 74.26, 97.03, 127.38,
            155.73, 204.23, 248.71, 298.89 )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, 3 * compare.cv_file( f, Tc ), label = lbl, **st )
        _, r = cv_ratios( f )
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2,
                     **{ **st, 'ls' : 'none' } )
        print( f'{lbl}: Cv/(Cp-(Cp-Cv))-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if np.isclose( t, sel, atol = 0.01 ).any() ) )
        print( f'{lbl}: Debye temperature at 0K from the VDOS at 2K '
               f'{debye_low( f ):.0f}K' )
    axs[0].plot( T, cp, 'ko', ms = 2.5, mfc = 'none', label =
                 compare.measured( 'Johnston and Bauer 1951, measured' ) )
    axs[0].plot( ts, cs, 'k+', ms = 4, label = compare.measured(
        'Johnston and Bauer 1951, smoothed' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 1e-2, 100 )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol Li2O)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    A = cp_minus_cv_factor()
    axs[1].plot( T, -100 * A * cp * T, 'k:', lw = 1,
                 label = '(Cp-Cv)/Cp (thermal expansion), added back' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / (Cp - (Cp-Cv)) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 10, 320 )
    axs[1].set_ylim( -60, 40 )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )
    print( '(Cp-Cv)/Cp: ' + ', '.join(
        f'{t:g}K {100 * A * c * t:.2f}%'
        for t, c in zip( T, cp, strict = True )
        if np.isclose( t, sel, atol = 0.01 ).any() ) )
    k = cpcv_scale()
    print( 'alpha(293K) with alpha proportional to Cv, matched at 773K:'
           + ', '.join( f' {lbl} {alpha293_grueneisen( f ):.3e}'
                        for lbl, f in dyn() )
           + f' (eq. (5) {text_value( "alpha293" ):.3e}); Cp - Cv times'
           f' {k:.3f} with the proposed file' )
    for lbl, f in dyn():
        _, r0 = cv_ratios( f )
        _, r1 = cv_ratios( f, k )
        print( f'{lbl}: Cv/(Cp-(Cp-Cv))-1 with eq. (5) and with the smaller'
               ' Cp - Cv ' + ', '.join(
                   f'{t:g}K {100 * x:+.1f}%/{100 * y:+.1f}%'
                   for t, x, y in zip( T, r0, r1, strict = True )
                   if np.isclose( t, sel, atol = 0.01 ).any() and t > 90 )
               + '; 46 to 58K {:+.1f}% to {:+.1f}%'.format(
                   *( 100 * x for x in cv_range( f, 45, 60 ) ) )
               + '; 74 to 156K {:+.1f}% to {:+.1f}%'.format(
                   *( 100 * x for x in cv_range( f, 70, 160 ) ) )
               + ' (Cv/Cp-1 {:+.1f}% to {:+.1f}%)'.format(
                   *( 100 * x for x in cv_range( f, 70, 160, True ) ) )
               + '; 204 to 299K {:+.1f}% to {:+.1f}%'.format(
                   *( 100 * x for x in cv_range( f, 200, 300 ) ) ) )
    print( f'Debye temperature at 0K of the elastic constants of Hull et al. '
           f'at 293K: {debye0_elastic():.0f}K, of phonondb (sound velocities)'
           f' {phonondb()["debye0"]:.0f}K, Materials Project '
           f'{phonondb( "mp" )["debye0"]:.0f}K' )
    print( 'Debye temperatures of the measured Cp (T^3 law): ' + ', '.join(
        f'{t:g}K {debye_from_cv( c, t ):.0f}K' for t, c in
        zip( T[:6], cp[:6], strict = True ) ) + '; smoothed: ' + ', '.join(
            f'{t:g}K {debye_from_cv( c, t ):.0f}K' for t, c in
            zip( ts[:2], cs[:2], strict = True ) ) )

def plot_thermo():
    review.plot_thermo( dyn(), 'Li-014', 3, 1200,
                        ( 100, 200, 298.15, 500, 1000, 1200 ) )
    S, dS = johnston_s298()
    for lbl, f in dyn():
        s = 3 * compare.entropy_file( f, [ 298.16 ] )[0]
        print( f'{lbl}: S(298.16K) {s:.2f} J/(K mol Li2O), from the Cp of'
               f' Johnston and Bauer {S:.2f}({100 * dS:.0f}),'
               f' {s / S - 1:+.2%} (printed'
               f' {johnston_s298_printed():.2f})' )
    T, cp = johnston()
    A = cp_minus_cv_factor()
    sel = T <= 298.89
    ds = np.trapezoid( A * cp[sel]**2, T[sel] )
    k = cpcv_scale()
    print( f'Entropy of thermal expansion to 298.16K, integral of (Cp-Cv)/T:'
           f' {ds:.2f} J/(K mol Li2O) ({ds / S:.1%} of S), with the smaller'
           f' Cp - Cv {k * ds:.2f} ({k * ds / S:.1%})' )

def measured_msd():
    # (label, T, {element: msd}) of Farley et al. at 293 and 873K.
    f = farley_msd()
    return [ ( compare.measured( f'Farley 1991, neutron single crystal, '
                                 f'{t:g}K' ), t,
               { e : v[0] for e, v in f[t].items() } ) for t in ( 293.0,
                                                                 873.0 ) ]

def plot_msd():
    meas = measured_msd()
    review.plot_msd( dyn(), elements, meas, tmax = 1000 )
    f = farley_msd()
    for t in ( 293.0, 873.0 ):
        for lbl, fl in dyn():
            m = review.msd_at( fl, t )
            print( f'{lbl} at {t:g}K: ' + ', '.join(
                f'{e} {m[e]:.5f} ({m[e] / f[t][e][0] - 1:+.1%}, '
                f'{( m[e] - f[t][e][0] ) / f[t][e][1]:+.1f} sigma)'
                for e in elements ) )
        print( f'Farley et al. at {t:g}K: ' + ', '.join(
            f'{e} {v[0]:.5f}({1e5 * v[1]:.0f})' for e, v in f[t].items() ) )

def branches( key = 'phonondb' ):
    if key == 'farley':
        return shellmodel()['bands']
    return phonondb( key )['bands']

def sound_ratios( key ):
    # Sound velocities of phonondb or the Materials Project / those of the
    # elastic constants of Hull et al. at 293K - 1, in the order of
    # sound_waves.
    s = { ( p, w ) : v for p, w, v in phonondb( key )['sound'] }
    return [ 1e3 * s[k] / velocity( *k ) - 1 for _, _, k in sound_waves ]

def plot_dispersion():
    # Branches of phonondb, the Materials Project and the shell model
    # against the zone centre energies of Osaka and Shindo and the sound
    # velocities of Hull et al. at 293K. Printed: ratios.
    plt = plots.plt()
    a = 4.611
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 3.8 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1.41, 0.87 ] )
    for key, lbl, st in ( ( 'phonondb', NEW, { 'color' : 'C3', 'lw' : 1 } ),
                          ( 'mp', MP, { 'color' : 'C0', 'lw' : 0.8,
                                        'ls' : '--' } ),
                          ( 'farley', SM, { 'color' : 'C2', 'lw' : 0.8,
                                            'ls' : '-.' } ) ):
        b = branches( key )
        for ax, d in zip( axs, directions, strict = True ):
            xi = np.array( b[d]['xi'] )
            for k, y in enumerate( b[d]['branches'] ):
                ax.plot( xi, THz_meV * np.array( y ), **st,
                         label = lbl if k == 0 and d == directions[0]
                         else None )
    b = branches()
    for ax, d in zip( axs, directions, strict = True ):
        xi = np.array( b[d]['xi'] )
        h = np.array( direction_vectors[d], dtype = float )
        q = xi * 2 * np.pi / a * np.linalg.norm( h ) * 1e10
        first = True
        for dd, _, k in sound_waves:
            if dd != d:
                continue
            sel = xi <= 0.2
            ax.plot( xi[sel], 1e3 * 6.582119569e-16 * velocity( *k )
                     * q[sel], 'k', lw = 0.8, label = (
                         compare.measured( 'sound velocities, Hull et al. '
                                           '1988, 293K' )
                         if d == directions[0] and first else None ) )
            first = False
        ax.set_title( d, loc = 'left' )
        ax.set_xlim( 0, xi[-1] )
        ax.set_xlabel( 'xi [rlu]' )
    g = osaka()
    axs[0].plot( [ 0 ] * len( g ), list( g.values() ), 'ko', ms = 4,
                 mfc = 'none', clip_on = False, label = compare.measured(
                     'Osaka and Shindo 1984, room temperature' ) )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 110 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for key in ( 'phonondb', 'mp', 'farley' ):
        r = gamma_ratios( key )
        print( f'{key}: ' + ', '.join(
            f'{k} {( 1 + r[k] ) * g[k]:.2f} meV (measured {g[k]:.2f}, '
            f'{r[k]:+.1%})' for k in g ) )
        x = [ THz_meV * y[-1] for y in branches( key )['Gamma-X']['branches'] ]
        lp = [ THz_meV * y[-1] for y in branches( key )['Gamma-L']['branches'] ]
        print( f'  X: {sorted( round( v, 1 ) for v in x )} meV, L: '
               f'{sorted( round( v, 1 ) for v in lp )} meV' )
        if key != 'farley':
            for ( d, br, _ ), u in zip( sound_waves, sound_ratios( key ),
                                        strict = True ):
                print( f'  {d} {br}: {key} / Hull et al. - 1: {u:+.1%}' )
        for d in directions:
            print( f'  {d}: largest second difference of the branches '
                   f'{branches( key )[d]["max_second_difference"]} THz' )
    sm = shellmodel()
    g7 = { k : round( THz_meV * v, 2 ) for k, v in
           sm['gamma_THz_7Li'].items() }
    print( f'shell model: elastic constants {sm["elastic_GPa"]} GPa (B2 as '
           f'printed: {sm["elastic_GPa_B2_as_printed"]}), Farley et al. '
           f'state 205, 27, 58 GPa; zone centre with 7Li '
           f'{g7} meV'
           f'; printed signs of d stable: {sm["printed_d_stable"]}' )
    for d, br, k in sound_waves:
        print( f'{d} {br}: Hull et al. {velocity( *k ):.0f} m/s' )

def plot_xs():
    review.plot_xs( [ ( 'file of NCrystal 4.4.6', inp( fn ), '-' ),
                      ( 'proposed', out( fn ), '--' ) ], ( 20, 293.15 ) )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6', inp( fn ) ), *dyn() ], elements )
    review.phonopy_summary( [ 'phonondb', 'mp' ] )
    for key in ( 'phonondb', 'mp' ):
        ph = phonondb( key )
        print( f'{key}: cell {ph["cell"]:.5f} Aa, Debye temperature at 0K '
               f'{ph["debye0"]} K, Gamma {ph["gamma"]}' )
    for T in ( 293.15, 20 ):
        wl = np.linspace( 0.5, 8.0, 751 )
        a, b = ( compare.total_xs( NC.load( f'{f};temp={T}K;bragg=0' ), wl )
                 for f in ( inp( fn ), out( fn ) ) )
        lo = wl > 6.4
        print( f'{T:g}K, without Bragg scattering: proposed / NCrystal 4.4.6'
               f' - 1 from 0.5 to 6.4Aa {np.mean( b[~lo] / a[~lo] - 1 ):+.2%}'
               f', beyond 6.4Aa {np.mean( b[lo] / a[lo] - 1 ):+.2%}' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

johnston_ref = ref( [ 'H.L.Johnston', 'T.W.Bauer' ], 'Low temperature heat'
                    ' capacities of inorganic solids. VII. Heat capacity and'
                    ' thermodynamic functions of Li2O. Thermodynamics of the'
                    ' Li2O-H2O system', 'Journal of the American Chemical'
                    ' Society 73 (1951) 1119-1122', 1951,
                    '10.1021/ja01147a070' )
janaf_ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
              ' Thermochemical Tables, Fourth Edition, table Li-014 (lithium'
              ' oxide)', 'publication' : 'Journal of Physical and Chemical'
              ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
              'doi' : '10.18434/T42S31' }
farley91_ref = ref( [ 'T.W.D.Farley', 'W.Hayes', 'S.Hull', 'M.T.Hutchings',
                      'M.Vrtis' ], 'Investigation of thermally induced Li+'
                    ' ion disorder in Li2O using neutron diffraction',
                    'Journal of Physics: Condensed Matter 3 (1991)'
                    ' 4761-4781', 1991, '10.1088/0953-8984/3/26/001' )
farley88_ref = ref( [ 'T.W.D.Farley', 'W.Hayes', 'S.Hull', 'R.Ward',
                      'M.T.Hutchings', 'M.Alba' ], 'The dynamic properties of'
                    ' lithium oxide investigated by neutron scattering'
                    ' techniques', 'Solid State Ionics 28-30 (1988) 189-193',
                    1988, '10.1016/S0167-2738(88)80031-6' )
hull_ref = ref( [ 'S.Hull', 'T.W.D.Farley', 'W.Hayes', 'M.T.Hutchings' ],
                'The elastic properties of lithium oxide and their variation'
                ' with temperature', 'Journal of Nuclear Materials 160 (1988)'
                ' 125-134', 1988, '10.1016/0022-3115(88)90039-6' )
osaka_ref = ref( [ 'T.Osaka', 'I.Shindo' ], 'Infrared reflectivity and Raman'
                 ' scattering of lithium oxide single crystals',
                 'Solid State Communications'
                 ' 51 (1984) 421-424', 1984,
                 '10.1016/0038-1098(84)90126-1' )
togo_ref = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
mp_url = 'https://www.materialsproject.org/materials/mp-1960'
mp_ref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/'
                 '48e44fc4-465b-471f-af63-83589cfc2e7a' )
branch_text = (
    ' along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and (xi,xi,xi)'
    ' (Gamma-L) in units of 2 pi/a of the cubic cell, xi in steps of 0.01,'
    ' one series per branch, followed through crossings by the overlap of'
    ' the eigenvectors at neighbouring wave vectors.' )

def export_thermo():
    T, cp = johnston()
    ts, cs, _ = johnston_smoothed()
    low = T < T_CALORIMETER
    th = [ debye_from_cv( c, t ) for t, c in zip( T[low], cp[low],
                                                   strict = True ) ]
    i25 = int( np.argmin( abs( T - 25 ) ) )
    j25 = int( np.argmin( abs( ts - 25 ) ) )
    what = ( 'Heat capacity Cp of Li2O (99.90% Li2O, 1.442 mol, corrected'
             ' for CaO), per mol of Li2O, from adiabatic calorimetry,'
             ' converted from cal/(K mol) with the thermochemical calorie of'
             ' 4.184 J. The publication gives its smoothed values as accurate'
             ' within 0.2% above 45 K and to 2% at 20 K.' )
    for name, sel, text in (
            ( 'johnston1951_li2o', ~low,
              f' The measured points of Table I of the publication from'
              f' {T_CALORIMETER:g} to 299 K (those below are a separate data'
              ' set, as the empty calorimeter took almost 90% of the heat'
              ' there).' ),
            ( 'johnston1951_li2o_below30k', low,
              f' The measured points of Table I of the publication below'
              f' {T_CALORIMETER:g} K, where the empty calorimeter took almost'
              ' 90% of the heat: they lie well above the smoothed values'
              f' of the same publication ({cp[i25] / 4.184:.4f} against'
              f' {cs[j25] / 4.184:.3f} cal/(K mol) at 25 K) and imply T^3'
              f' Debye temperatures of {min( th ):.0f} to {max( th ):.0f} K,'
              f' below the {debye0_elastic():.0f} K of the elastic constants'
              ' measured at 293 K (Hull et al. 1988).' ) ):
        compare.export_literature(
            name, johnston_ref, what + text, 'heat_capacity',
            [ { 'temperatures_K' : T[sel].tolist(),
                'cp_J_per_K_mol' : [ float( f'{x:.4g}' )
                                     for x in cp[sel] ] } ] )
    S, dS = johnston_s298()
    compare.export_literature(
        'johnston1951_li2o_entropy', johnston_ref,
        'Entropy of Li2O at 298.16 K, per mol of Li2O, integrated from the'
        ' measured heat capacity of Table I of the publication (Cp/T from'
        ' 16 K, with the smoothed Cp at 16 K of its Table II, plus the 0.003'
        ' cal/(K mol) it gives below 16 K), converted with the thermochemical'
        f' calorie of 4.184 J: {S / 4.184:.3f} cal/(K mol). The publication'
        ' prints 9.056 cal/(K mol) (Table II, 9.06(3) in the text), which'
        ' does not follow from its heat capacity: its entropy steps from 100'
        ' to 175 K differ from the integral of its Cp/T. The uncertainty is'
        ' the one it gives.',
        'entropy',
        [ { 'temperatures_K' : [ 298.16 ], 's_J_per_K_mol' : [ round( S, 2 ) ],
            's_err_J_per_K_mol' : [ round( dS, 2 ) ] } ] )
    T, _, S = compare.janaf( 'Li-014', tmin = 100, tmax = 1200 )
    compare.export_literature(
        'janaf_li014_li2o_entropy', janaf_ref,
        'Entropy of crystalline Li2O per mol of Li2O, from 100 to 1200 K,'
        ' from table Li-014 of NIST-JANAF (an evaluation of calorimetry,'
        ' below 298 K that of Johnston and Bauer 1951, so shown as'
        ' calculated).', 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

def export_msd():
    f = farley_msd()
    for el in elements:
        b = { t : ( 8 * np.pi**2 * f[t][el][0], 8 * np.pi**2 * f[t][el][1] )
              for t in ( 293.0, 873.0 ) }
        compare.export_literature(
            f'farley1991_li2o_{el.lower()}', farley91_ref,
            f'Isotropic temperature factor B of {el} in Li2O from neutron'
            ' diffraction on a single crystal of 7Li2O (D15, ILL, 0.854 Aa),'
            ' corrected for extinction and thermal diffuse scattering, at'
            ' 293 and 873 K: model Ia of Table 4 of the publication (with an'
            ' anharmonic term for Li, no Li off its site), at 873 K the first'
            ' of its two data sets.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0, 873.0 ],
                'b_AA2' : [ round( b[t][0], 2 ) for t in b ],
                'b_err_AA2' : [ round( b[t][1], 2 ) for t in b ] } ] )

def export_dispersion():
    g = osaka()
    compare.export_literature(
        'osaka1984_li2o_gamma', osaka_ref,
        'Energies of the modes at the zone centre of Li2O at room'
        ' temperature, from infrared reflectivity (TO and LO) and Raman'
        ' scattering of single crystals, given in cm-1 in the abstract of'
        ' the publication (425, 737 and 523 cm-1), converted to meV.',
        'dispersion',
        [ { 'temperature_K' : 293.0, 'direction' : 'Gamma', 'branch' : br,
            'xi' : [ 0.0 ], 'energy_meV' : [ round( g[k], 2 ) ],
            'method' : m } for k, br, m in gamma_modes ] )
    _, rho, c11, c12, c44 = hull_elastic()[293.0]
    compare.export_literature(
        'hull1988_li2o_sound', hull_ref,
        'Sound velocities of natural Li2O at 293 K from the elastic'
        ' constants that Table 3 of the publication gives from the slopes of'
        ' the acoustic branches of a single crystal of 7Li2O measured by'
        f' inelastic neutron scattering (C11, C12, C44 = {c11:g}, {c12:g},'
        f' {c44:g} GPa), as v = sqrt(C/rho) with its density ({rho:g}'
        ' g/cm^3) scaled to natural Li, along [100], [110] and [111], one'
        ' series per wave, with the polarisation of the transverse waves'
        ' along [110] in its label.', 'sound_velocity',
        [ { 'temperature_K' : 293.0, 'direction' : d, 'branch' : br,
            'velocity_m_per_s' : round( velocity( *k ) ),
            'method' : 'elastic constants' } for d, br, k in sound_waves ] )
    bm = branches( 'mp' )
    compare.export_literature(
        'materialsproject_mp1960_li2o', mp_ref,
        'Phonon branches of Li2O calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        f' term from its Born charges), entry mp-1960, {mp_url}, the same'
        ' calculation as the phonon'
        ' spectra of Li2O_sg225_LithiumOxide_mp.ncmat,' + branch_text,
        'dispersion',
        [ { 'direction' : d, 'xi' : bm[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in bm[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )
    b = branches()
    compare.export_literature(
        'togo_phonondb_mp1960_li2o', togo_ref,
        'Phonon branches of Li2O calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-1960, {phonondb_url}, the same'
        ' calculation as the phonon spectra of'
        ' Li2O_sg225_LithiumOxide.ncmat,' + branch_text, 'dispersion',
        [ { 'direction' : d, 'xi' : b[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in b[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0', stated_at = phonondb_url )
    bs = branches( 'farley' )
    compare.export_literature(
        'farley1988_li2o_shellmodel', farley88_ref,
        'Phonon branches of Li2O at 293 K from the shell model that the'
        ' publication fitted to 55 points of the phonon dispersion of 7Li2O'
        ' measured by inelastic neutron scattering and to the zone centre'
        ' modes of Osaka and Shindo (1984), with the parameters of its Table'
        ' 1 except three signs: d(O) = +0.76 and d(Li) = -0.02 e (printed'
        ' -0.76 and 0.02, with which the model is unstable) and B2 = +0.09'
        ' e^2/v (printed -0.09), with which the model gives the elastic'
        ' constants stated in the publication. At a = 4.611 Aa and with the'
        ' mass of natural Li,'
        ' the same calculation as the phonon spectra of'
        ' Li2O_sg225_LithiumOxide_farley.ncmat,' + branch_text,
        'dispersion',
        [ { 'direction' : d, 'xi' : bs[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in bs[d]['branches'] ],
        calculated = True )

validation = """\
# Validation of Li2O_sg225_LithiumOxide.ncmat against the measured heat
# capacity and entropy, the displacements of Li and O from neutron
# diffraction, and the measured zone centre modes and sound velocities.

[[datafile]]
file = "Li2O_sg225_LithiumOxide_mp.ncmat"
label = "Materials Project (pheasy)"
reason = "{reason_mp}"
extra = true

[[datafile]]
file = "Li2O_sg225_LithiumOxide_farley.ncmat"
label = "shell model (Farley et al. 1988)"
reason = "{reason_sm}"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{c_cp}"
xmin = 15
xmax = 300

[[plot.data]]
literature = "johnston1951_li2o"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "johnston1951_li2o_below30k"
divide_by = 3
gamma = [0, 0]
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "{c_s}"
xmin = 100
xmax = 1200

[[plot.data]]
literature = "johnston1951_li2o_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "janaf_li014_li2o_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Li"
cfg = [""]
comment = "{c_li}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "farley1991_li2o_li"
element = "Li"

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = "{c_o}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "farley1991_li2o_o"
element = "O"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "{c_vdos}"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "{c_disp}"

[[plot.data]]
literature = "osaka1984_li2o_gamma"

[[plot.data]]
literature = "hull1988_li2o_sound"

[[plot.data]]
literature = "togo_phonondb_mp1960_li2o"
line = true
line_reason = "{line_reason}"
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp1960_li2o"
line = true
line_reason = "{line_reason_mp}"
vdos_of_datafile = "Li2O_sg225_LithiumOxide_mp.ncmat"

[[plot.data]]
literature = "farley1988_li2o_shellmodel"
line = true
line_reason = "{line_reason_sm}"
vdos_of_datafile = "Li2O_sg225_LithiumOxide_farley.ncmat"
"""

def pc( x, digits = 0 ):
    return f'{100 * x:+.{digits}f}%'

def numbers():
    # The numbers of the comments of the validation plots, per candidate.
    T, _ = johnston()
    S, _ = johnston_s298()
    n = {}
    for key, ( _, f ) in zip( ( 'old', 'new', 'mp', 'sm' ), dyn(),
                              strict = True ):
        _, r = cv_ratios( f )

        def at( t, r = r ):
            return r[int( np.argmin( abs( T - t ) ) )]
        n[key] = { 'cv41' : at( 41 ), 'cv52' : at( 52 ), 'cv74' : at( 74 ),
                   'cv97' : at( 97 ), 'cv156' : at( 156 ),
                   'cv299' : at( 299 ),
                   's298' : 3 * compare.entropy_file( f, [ 298.16 ] )[0] / S
                   - 1,
                   'msd' : { t : review.msd_at( f, t ) for t in ( 293.0,
                                                                  873.0 ) } }
    return n

def comments():
    n = numbers()
    p, q, s = n['new'], n['mp'], n['sm']
    ph, mp = phonondb(), phonondb( 'mp' )
    T, cp = johnston()
    A = cp_minus_cv_factor()
    f = farley_msd()
    ts, cs, _ = johnston_smoothed()
    dg = { key : gamma_ratios( key ) for key in ( 'phonondb', 'mp',
                                                 'farley' ) }
    ds = { key : sound_ratios( key ) for key in ( 'phonondb', 'mp' ) }
    li7 = shellmodel()['msd_Li_293.15K_7Li_over_natural']

    def rng( x ):
        return f'{pc( min( x ), 1 )} to {pc( max( x ), 1 )}'

    def cvs( c ):
        return ( f'{pc( c["cv52"] )} at 52 K, {pc( c["cv97"] )} at 97 K,'
                 f' {pc( c["cv156"] )} at 156 K and {pc( c["cv299"] )} at'
                 ' 299 K' )

    def msds( key, el ):
        return ', '.join( f'{pc( n[key]["msd"][t][el] / f[t][el][0] - 1 )}'
                          f' at {t:g} K' for t in ( 293.0, 873.0 ) )
    ds298 = np.trapezoid( A * cp[T <= 300]**2, T[T <= 300] )
    i299 = int( np.argmin( abs( T - 299 ) ) )
    i156 = int( np.argmin( abs( T - 156 ) ) )
    i25 = int( np.argmin( abs( T - 25 ) ) )
    j25 = int( np.argmin( abs( ts - 25 ) ) )
    _, rp = cv_ratios( out( fn ) )
    _, rq = cv_ratios( out( fn_mp ) )
    sel = ( T > 70 ) & ( T < 160 )
    gain = rq[sel] - rp[sel]
    dmsd = max( abs( n['mp']['msd'][293.0][el] - n['new']['msd'][293.0][el] )
                / f[293.0][el][1] for el in elements )
    reason_mp = (
        'VDOS from the force constants and Born charges of the Materials'
        f' Project (mp-1960, pheasy, a = {mp["cell"]:.3f} Aa). Heat'
        f' capacity {cvs( q )} from the measured one (thermal expansion'
        f' removed), entropy at 298 K {pc( q["s298"], 1 )} from the measured'
        f' one, displacements of Li {msds( "mp", "Li" )} and of O'
        f' {msds( "mp", "O" )} from neutron diffraction. TO, Raman and LO'
        f' modes {pc( dg["mp"]["TO"], 1 )}, {pc( dg["mp"]["Raman"], 1 )} and'
        f' {pc( dg["mp"]["LO"], 1 )} from the measured ones. Against'
        ' Li2O_sg225_LithiumOxide.ncmat it is closer to the measured heat'
        f' capacity by {100 * gain.min():.1f} to {100 * gain.max():.1f}'
        ' points from 74 to 156 K, where the measurements are given as'
        ' accurate within 0.2%, and by'
        f' {100 * ( q["s298"] - p["s298"] ):.1f} points in entropy, as close'
        ' to the measured displacements (the two differ by at most'
        f' {dmsd:.1f} standard deviations of the measurement), and further'
        ' from the measured Raman and LO modes.' )
    sm_hi = cv_range( out( fn_farley ), 70, 160, True )[1]
    reason_sm = (
        'VDOS from the shell model fitted to the phonon dispersion measured'
        ' by inelastic neutron scattering on 7Li2O at 293 K and to the'
        ' measured zone centre modes (Farley et al. 1988). Heat capacity'
        f' {cvs( s )} from the measured one (thermal expansion removed),'
        f' entropy at 298 K {pc( s["s298"], 1 )} from the measured one,'
        f' displacements of Li {msds( "sm", "Li" )} and of O'
        f' {msds( "sm", "O" )} from neutron diffraction. Its heat capacity'
        f' is above the measured Cp by up to {100 * sm_hi:.1f}% from 74 to'
        ' 156 K, which a harmonic heat capacity can not be.' )
    k = cpcv_scale()
    _, rp1 = cv_ratios( out( fn ), k )

    def lowr( fl ):
        return '{} to {}'.format( *( pc( x, 1 ) for x in cv_range( fl, 45,
                                                                  60 ) ) )
    c_cp = (
        'Heat capacity Cp from adiabatic calorimetry (Johnston and Bauer'
        ' 1951), given as accurate within 0.2% above 45 K and to 2% at 20 K.'
        f' Below {T_CALORIMETER:g} K the empty calorimeter took almost 90% of'
        ' the heat, and the measured points lie well above the smoothed'
        f' values of the same paper ({cp[i25] / 4.184:.4f} against'
        f' {cs[j25] / 4.184:.3f} cal/(K mol) at 25 K): those points are shown'
        ' on request. Cp exceeds the harmonic Cv by thermal expansion,'
        f' {100 * A * cp[i156] * T[i156]:.1f}% at 156 K and'
        f' {100 * A * cp[i299] * T[i299]:.1f}% at 299 K from the expansion'
        ' and elastic constants of Hull et al. (1988). Their expansion at'
        ' 293 K comes from a fit whose form makes its slope zero there: with'
        ' the expansion proportional to the harmonic Cv, Cp - Cv would be'
        f' {100 * ( 1 - k ):.0f}% smaller, and the ratios below'
        f' {100 * ( rp[i299] - rp1[i299] ):.1f} points lower at 299 K and'
        f' {100 * ( rp[i156] - rp1[i156] ):.1f} lower at 156 K. With Cp - Cv'
        f' removed, Li2O_sg225_LithiumOxide.ncmat is {cvs( p )} from the'
        f' measurements, the curves of the Materials Project {cvs( q )},'
        f' those of the shell model {cvs( s )}. From 46 to 58 K, where the'
        ' measurements are given as accurate within 0.2%, no phonon'
        f' calculation agrees: Li2O_sg225_LithiumOxide.ncmat is'
        f' {lowr( out( fn ) )} from them, the Materials Project'
        f' {lowr( out( fn_mp ) )} and the shell model, fitted to the'
        f' measured dispersion, {lowr( out( fn_farley ) )}. The Debye'
        ' temperature at 0 K of Li2O_sg225_LithiumOxide.ncmat is'
        f' {ph["debye0"]:.0f} K (from its sound velocities), that of the'
        f' elastic constants measured at 293 K {debye0_elastic():.0f} K.' )
    c_s = (
        'Entropy at 298.16 K integrated from the measured heat capacity of'
        f' Johnston and Bauer (1951), {johnston_s298()[0]:.2f} J/(K mol) (they'
        f' print {johnston_s298_printed():.2f}, which does not follow from'
        ' their heat capacity), and NIST-JANAF (an evaluation, below 298 K of'
        ' the printed values of Johnston and Bauer).'
        ' Li2O_sg225_LithiumOxide.ncmat is'
        f' {pc( p["s298"], 1 )} from the measured value, the curves of the'
        f' Materials Project {pc( q["s298"], 1 )} and those of the shell'
        f' model {pc( s["s298"], 1 )}. Thermal expansion adds about'
        f' {100 * ds298 / johnston_s298()[0]:.1f}% to the measured entropy'
        f' at 298 K ({100 * k * ds298 / johnston_s298()[0]:.1f}% with the'
        ' smaller Cp - Cv of the heat capacity plot), which the harmonic'
        ' curves lack.'
        ' From about 1200 K the Li ions leave their sites (Frenkel defects),'
        ' which adds to the measured entropy.' )

    def c_msd( el ):
        return (
            'Neutron diffraction on a single crystal of 7Li2O at 293 and'
            ' 873 K, corrected for extinction and thermal diffuse scattering'
            f' (Farley et al. 1991, {f[293.0][el][0]:.5f} and'
            f' {f[873.0][el][0]:.4f} Aa^2). Li2O_sg225_LithiumOxide.ncmat'
            f' is {msds( "new", el )} from them, the curves of the Materials'
            f' Project {msds( "mp", el )}, those of the shell model'
            f' {msds( "sm", el )}.' + ( ' The mass of 7Li changes the msd'
                                         ' of Li at 293 K by'
                                         f' {pc( li7 - 1, 1 )} (shell model).'
                                         if el == 'Li' else '' ) )
    c_vdos = (
        'Inelastic neutron scattering spectra of Li2O have been published'
        ' in figures only.' )
    c_disp = (
        'Energies at the zone centre at room temperature from infrared'
        ' reflectivity and Raman scattering (Osaka and Shindo 1984) and'
        ' sound velocities from the elastic constants of Hull et al. (1988,'
        ' inelastic neutron scattering at 293 K), against the branches of'
        f' phonondb (PBEsol, a = {ph["cell"]:.3f} Aa, 0.7% below the'
        ' measured one at 293 K), from which the phonon spectra of'
        ' Li2O_sg225_LithiumOxide.ncmat come, of the Materials Project'
        f' (a = {mp["cell"]:.3f} Aa) and of the shell model of Farley et al.'
        ' (1988), fitted to the dispersion measured at 293 K. phonondb gives'
        f' the TO, Raman and LO energies {pc( dg["phonondb"]["TO"], 1 )},'
        f' {pc( dg["phonondb"]["Raman"], 1 )} and'
        f' {pc( dg["phonondb"]["LO"], 1 )} from the measured ones and its'
        f' sound velocities are {rng( ds["phonondb"] )} from the measured'
        f' ones. The Materials Project gives {pc( dg["mp"]["TO"], 1 )},'
        f' {pc( dg["mp"]["Raman"], 1 )} and {pc( dg["mp"]["LO"], 1 )} and'
        ' sound velocities'
        f' {rng( ds["mp"] )}, the shell model'
        f' {pc( dg["farley"]["TO"], 1 )}, {pc( dg["farley"]["Raman"], 1 )}'
        f' and {pc( dg["farley"]["LO"], 1 )}. The measured branches are'
        ' shown in figures of the publications only.' )

    def line_reason( key ):
        dmax = max( branches( key )[d]['max_second_difference']
                    for d in directions )
        return ( 'Branches at steps of 0.01 in xi, followed through crossings'
                 ' by eigenvector overlap: the largest second difference'
                 f' along a branch is {dmax:.2f} THz, and the curves were'
                 ' checked by eye.' )
    return { 'reason_mp' : reason_mp, 'reason_sm' : reason_sm,
             'c_cp' : c_cp, 'c_s' : c_s, 'c_li' : c_msd( 'Li' ),
             'c_o' : c_msd( 'O' ), 'c_vdos' : c_vdos, 'c_disp' : c_disp,
             'line_reason' : line_reason( 'phonondb' ),
             'line_reason_mp' : line_reason( 'mp' ),
             'line_reason_sm' : line_reason( 'farley' ) }

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the curves of the Materials
    # Project and of the shell model.
    compare.export_validation( fn, validation.format( **comments() ) )
    compare.export_datafile( fn_mp )
    compare.export_datafile( fn_farley )
    export_thermo()
    export_msd()
    export_dispersion()

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_msd()
    plot_dispersion()
    plot_xs()
    summary()
    datalib()

if __name__ == '__main__':
    main()
