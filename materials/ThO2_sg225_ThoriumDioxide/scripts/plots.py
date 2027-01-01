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
# VDOS curves, heat capacity and entropy against Osborne and Westrum (1953),
# msd against Willis (1963), phonon branches of the candidates with force
# constants or a model, and total cross sections against EXFOR. Also the
# files for ncrystal-datalib.

import textwrap

import NCrystal as NC
import numpy as np
from produce import (
    PROPOSED,
    a,
    cal,
    elements,
    fn,
    fn_of,
    fractions,
    osborne,
    phonopy,
    rows,
    shellmodel,
    willis,
)

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'phonondb 2018 and OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-643 (PBEsol), phonopy' )
SM = compare.candidate( 'shell model of Clausen et al. 1987, rebuilt from'
                        ' Table 1' )
MP = compare.candidate( 'Materials Project mp-643 (pheasy), phonopy' )
THz_meV = 4.135667696
MOLAR_MASS = 264.04 # g/mol of ThO2 (NCrystal masses: 232.0377 + 2 x 15.999)
NA = 6.02214076e23
cifs = ( ( 'COD 1537721 (Chiotti and White 1967)', 'cod_1537721.cif' ),
         ( 'COD 1541590 (Hund and Duerrwaechter 1951)', 'cod_1541590.cif' ),
         ( 'mp-643 (Materials Project, DFT)', 'mp-643.cif' ) )
directions = ( 'Gamma-X', 'Gamma-K-X', 'Gamma-L' )
# Osborne and Westrum: temperatures of Table I at which ratios are printed.
SEL = ( 10.19, 15.15, 21.18, 30.52, 50.49, 99.61, 148.37, 205.69, 296.52 )
# Linear thermal expansion of Hoch and Momin (as given by Fink et al. 1977,
# Eq. 10): 100 (L_T - L_25)/L_T = c1 T + c2 T^2 + c0, T in C.
HOCH_C1, HOCH_C2 = 8.383e-4, 0.995e-7
# Raman (T2g) energy of ThO2 at room temperature: "approximately 465 cm-1"
# (Bryan et al. 2020, caption of Fig. S1 of their Supplementary
# Information).
RAMAN_INVCM = 465.0
# EXFOR subentries of total cross sections: Hu et al. 2022 (per Th, with
# 2 x the O-16 total of ENDF/B-VII.1 subtracted) and Beshai 1966 (per ThO2).
HU = ( '32865002', '32865003' )
BESHAI = ( '20161002', '20161005' )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( SM, out( fn_of( 'clausen' ) ) ), ( MP, out( fn_of( 'mp' ) ) ) )

def osborne_table2():
    # {T (K): (Cp, S) (J/(K mol ThO2))} of Table II of Osborne and Westrum
    # (smoothed), and the uncertainty of S at 298.16 K.
    r = rows( 'osborne1953_table2.csv' )
    return { float( x['T_K'] ) : ( cal * float( x['Cp'] ),
                                   cal * float( x['S'] ) if x['S'] else None )
             for x in r }

S298_ERR = 0.02 * cal # Osborne and Westrum: 15.593(20) cal/(K mol) at 298.16K

def structures():
    s = review.structures( out( fn ), inp( fn ),
                           'NCrystal 4.4.6 (COD 9009046)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Th', 'O', 8 ), ( 'O', 'O', 6 ) ) )
    review.plot_structures( s, 1, 'ThO2', wl = np.linspace( 0.5, 7.0, 651 ) )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.1 )

def bulk_modulus():
    # Bulk modulus (GPa) of phonondb, (c11 + 2 c12)/3 from its sound
    # velocities along [100] and [110], with its density.
    ph = phonopy()
    s = { ( p, w ) : 1e3 * v for p, w, v in ph['sound'] }
    rho = MOLAR_MASS / NA / ( ph['cell']**3 / 4 * 1e-24 ) * 1e3
    c11 = rho * s['[100]', '[100]']**2
    c44 = rho * s['[100]', '[010]']**2
    c12 = 2 * rho * s['[110]', '[110]']**2 - c11 - 2 * c44
    return ( c11 + 2 * c12 ) / 3 / 1e9, c11 / 1e9, c12 / 1e9, c44 / 1e9

def macedo():
    # Elastic constants (GPa) of Macedo et al. 1964 at 25 C and their sound
    # velocities (m/s) along [110]: L, T polarised [001], T polarised
    # [1-10].
    r = { x['quantity'] : float( x['value'] )
          for x in rows( 'macedo1964_text.csv' ) }
    return ( { k : 100 * r[k] for k in ( 'c11', 'c12', 'c44' ) },
             [ r['v_L_110'], r['v_T_110_pol_001'], r['v_T_110_pol_1-10'] ] )

def table1_elastic():
    # Elastic constants (GPa) printed in Table 1 of Clausen et al. 1987 for
    # their shell model.
    d = shellmodel()['derived']
    return { k : 10 * d[k][1] for k in ( 'c11', 'c12', 'c44' ) }

def debye_elastic( c, cell, n = 2000 ):
    # Limiting Debye temperature (K) of cubic elastic constants c (GPa),
    # from the sound velocities in n directions, at the cubic cell (Aa) of
    # ThO2.
    rho = MOLAR_MASS / NA / ( cell**3 / 4 * 1e-24 ) * 1e3
    v = compare.christoffel( compare.elastic_cubic(
        *( 1e9 * c[k] for k in ( 'c11', 'c12', 'c44' ) ) ), rho,
                             compare.sphere_directions( n ) )
    return compare.debye_from_sound( v, 12 / ( cell**3 * 1e-30 ) )

def sound_110( snd ):
    # Sound velocities (m/s) along [110] in the order of macedo().
    s = { ( p, w ) : 1e3 * v for p, w, v in snd }
    return [ s['[110]', '[110]'], s['[110]', '[001]'], s['[110]', '[1-10]'] ]

def elastic_check():
    c, v = macedo()
    print( f'Macedo et al. 1964: c11, c12, c44 {c} GPa, Debye temperature'
           f' {debye_elastic( c, a ):.1f} K at a={a} Aa, [110] velocities'
           f' {v} m/s' )
    t1 = table1_elastic()
    print( f'Clausen et al. 1987, Table 1: c11, c12, c44 {t1} GPa, Debye'
           f' temperature {debye_elastic( t1, a ):.1f} K at a={a} Aa' )
    for lbl, snd in ( ( 'phonondb', phonopy()['sound'] ),
                      ( 'Materials Project', phonopy( 'mp' )['sound'] ),
                      ( 'shell model', shellmodel()['sound'] ) ):
        print( f'{lbl}: [110] velocities / Macedo et al. - 1: ' + ', '.join(
            f'{x / y - 1:+.1%}' for x, y in zip( sound_110( snd ), v,
                                                 strict = True ) ) )

def cp_minus_cv( T ):
    # (Cp-Cv) (J/(K mol ThO2)) at T: T V beta^2 K, with the volume
    # expansion beta at 298 K from the linear expansion of Hoch and Momin
    # (as given by Fink et al. 1977), scaled to lower temperatures with the
    # harmonic Cv of the proposed file (Grueneisen), and K the bulk modulus
    # of phonondb.
    T = np.asarray( T, dtype = float )
    b298 = 3 * ( HOCH_C1 + 2 * HOCH_C2 * 25.0 ) / 100
    cv = 3 * compare.cv_file( out( fn ), T )
    cv298 = 3 * compare.cv_file( out( fn ), [ 298.15 ] )[0]
    beta = b298 * cv / cv298
    V = NA * ( a * 1e-10 )**3 / 4
    return T * V * beta**2 * bulk_modulus()[0] * 1e9

def cv_excess( f, tmin = 20.0, tmax = 150.0 ):
    # Harmonic Cv of data file f against the measured Cp of Table I of
    # Osborne and Westrum from tmin to tmax: the smallest and largest Cv/Cp
    # - 1, and the same against the expected Cv (Cp less the estimated Cp -
    # Cv), which a harmonic Cv can not exceed.
    T, cp = osborne()
    sel = ( tmin <= T ) & ( tmax >= T )
    T, cp = T[sel], cp[sel]
    cv = 3 * compare.cv_file( f, T )
    r, rx = cv / cp - 1, cv / ( cp - cp_minus_cv( T ) ) - 1
    return r.min(), r.max(), rx.min(), rx.max()

def energy_scale( f, T = ( 100.0, 150.0, 200.0, 250.0, 298.16 ) ):
    # Relative change of all phonon energies of data file f that gives its
    # harmonic entropy equal to that of Table II of Osborne and Westrum less
    # the entropy of thermal expansion, at T.
    t2 = osborne_table2()
    S = np.array( [ t2[t][1] for t in T ] )
    return compare.softening_file( f, T, ( S - s_expansion( T ) ) / 3 )

def sm_elastic( table1 = False ):
    # c11, c12 and c44 of the shell model as calculated here (or as printed
    # in Table 1 of Clausen et al.), as text.
    c = table1_elastic() if table1 else shellmodel()['elastic_GPa']
    return f'{c["c11"]:.0f}, {c["c12"]:.0f} and {c["c44"]:.0f} GPa'

def s_expansion( T ):
    # Entropy (J/(K mol ThO2)) from thermal expansion at T: the integral of
    # (Cp - Cv)/T (cp_minus_cv) from 5 K, which the harmonic entropy lacks.
    out = []
    for t in np.atleast_1d( T ):
        x = np.linspace( 5.0, t, 400 )
        out.append( np.trapezoid( cp_minus_cv( x ) / x, x ) )
    return np.array( out )

def plot_heatcapacity():
    # Cv of the candidates against Cp of Osborne and Westrum (10 to 305 K),
    # per mol of ThO2, with Cv/Cp-1 against log(T). Printed: Cv/Cp-1 at
    # some measured temperatures, (Cp-Cv)/Cp and the differences between
    # candidates.
    plt = plots.plt()
    T, cp = osborne()
    Tc = np.geomspace( 8, 320, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, 3 * compare.cv_file( f, Tc ), label = lbl, **st )
        r = 3 * compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2,
                     **{ **st, 'ls' : 'none' } )
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if np.isclose( t, SEL, atol = 0.001 ).any() ) )
    axs[0].plot( T, cp, 'ko', ms = 2.5, mfc = 'none', label =
                 compare.measured( 'Osborne and Westrum 1953' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 0.1, 100 )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol ThO2)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    d = cp_minus_cv( Tc ) / np.interp( Tc, T, cp )
    axs[1].plot( Tc, -100 * d, 'k:', lw = 1,
                 label = '-(Cp-Cv)/Cp (estimated, thermal expansion)' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 8, 320 )
    axs[1].set_ylim( -25, 25 )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )
    K, c11, c12, c44 = bulk_modulus()
    print( f'phonondb elastic constants c11 {c11:.1f}, c12 {c12:.1f}, c44 '
           f'{c44:.1f} GPa, bulk modulus {K:.1f} GPa' )
    elastic_check()
    for lbl, f in dyn():
        r0, r1, x0, x1 = cv_excess( f )
        print( f'{lbl}: from 20 to 150 K Cv/Cp-1 {100 * r0:+.2f} to'
               f' {100 * r1:+.2f}%, Cv/(Cp-(Cp-Cv))-1 {100 * x0:+.2f} to'
               f' {100 * x1:+.2f}%' )
    tt = np.array( [ 50, 100, 150, 200, 250, 298.15 ] )
    print( '(Cp-Cv)/Cp (estimated): ' + ', '.join(
        f'{t:g}K {100 * x:.2f}%' for t, x in zip(
            tt, cp_minus_cv( tt ) / np.interp( tt, T, cp ), strict = True ) ) )
    for t in ( 100, 150, 200 ):
        c = { lbl : 3 * compare.cv_file( f, [ t ] )[0] for lbl, f in dyn() }
        print( f'Cv at {t}K / that of {NEW} - 1: ' + ', '.join(
            f'{lbl} {c[lbl] / c[NEW] - 1:+.2%}' for lbl in c if lbl != NEW ) )

def plot_entropy():
    # Entropy of the candidates against Table II of Osborne and Westrum.
    plt = plots.plt()
    t2 = osborne_table2()
    T = np.array( sorted( t for t, v in t2.items() if v[1] and t >= 50 ) )
    S = np.array( [ t2[t][1] for t in T ] )
    Tc = np.linspace( 20, 320, 151 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, 3 * compare.entropy_file( f, Tc ), label = lbl,
                     **st )
        r = 3 * compare.entropy_file( f, T ) / S - 1
        axs[1].plot( T, 100 * r, marker = 'o', ms = 3,
                     **{ **st, 'ls' : 'none' } )
        print( f'{lbl}: S/S(Osborne and Westrum)-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.2f}%' for t, x in zip( T, r, strict = True ) ) )
    # Phonon energies implied by the measured entropy less that of thermal
    # expansion: the relative change of all energies of each candidate that
    # gives its harmonic entropy.
    sx = S - s_expansion( T )
    print( 'Entropy of thermal expansion / S: ' + ', '.join(
        f'{t:g}K {100 * x:.2f}%' for t, x in zip( T, sx / S - 1,
                                                 strict = True ) ) )
    for lbl, f in dyn():
        x = compare.softening_file( f, T, sx / 3 )
        print( f'{lbl}: S/(S-S_expansion)-1 ' + ', '.join(
            f'{t:g}K {100 * y:+.2f}%' for t, y in zip(
                T, 3 * compare.entropy_file( f, T ) / sx - 1,
                strict = True ) ) + '; energy scale for it ' + ', '.join(
                    f'{t:g}K {100 * y:+.2f}%' for t, y in zip(
                        T, x, strict = True ) ) )
    axs[0].plot( T, S, 'ko', ms = 3, mfc = 'none', label = compare.measured(
        'Osborne and Westrum 1953 (Table II)' ) )
    axs[0].set_ylabel( 'Entropy [J/(K mol ThO2)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'S / S(measured) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 20, 320 )
    plots.save( fig, 'entropy.svg' )

def plot_msd():
    # msd of the candidates against Table 5 of Willis (1963): the value at
    # 20 C of part I (triangle), crystals I (circles) and J (squares) above,
    # with their standard deviations.
    plt = plots.plt()
    w = willis()
    T = np.linspace( 5, 1400, 80 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    files = dyn()
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in files ]
    for k, ( ax, e ) in enumerate( zip( axs, elements, strict = True ) ):
        for ( lbl, _ ), m, st in zip( files, msd, compare.styles(
                [ lb for lb, _ in files ] ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if k else None,
                     **st )
        for cr, mk in ( ( 'part I', '^' ), ( 'I', 'o' ), ( 'J', 's' ) ):
            pts = [ ( t, u[e] ) for t, c, u in w if c == cr ]
            ax.errorbar( [ t for t, _ in pts ], [ v for _, ( v, _ ) in pts ],
                         [ s for _, ( _, s ) in pts ], fmt = mk, ms = 4,
                         mfc = 'none', color = 'k', capsize = 2, label =
                         compare.measured( 'Willis 1963, ' + (
                             '20 C of part I' if cr == 'part I'
                             else f'crystal {cr}' ) ) if k else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1400 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for t, cr, u in w:
        print( f'Willis 1963 ({cr}), {t:g}K: ' + ', '.join(
            f'{e} {u[e][0]:.5f}({1e5 * u[e][1]:.0f}) ' + ' '.join(
                f'{v[e] / u[e][0] - 1:+.1%}' for v in
                ( review.msd_at( f, t ) for _, f in files ) )
            for e in elements ) + ' (NCrystal 4.4.6, proposed, shell model,'
               ' Materials Project: calculated / measured - 1)' )

def branches( key ):
    # Branches of phonondb or the Materials Project (scripts/phonons.py) or
    # of the shell model (key 'clausen').
    if key == 'clausen':
        return shellmodel()['bands']
    return phonopy( key )['bands']

def gamma_energies( key ):
    # Energies (meV) at Gamma: TO, Raman (T2g) and LO (along [100]).
    if key == 'clausen':
        f = shellmodel()['frequencies_THz']
        g = sorted( f['Gamma'] )
        return { 'TO' : THz_meV * g[3], 'Raman' : THz_meV * g[6],
                 'LO' : THz_meV * max( f['Gamma (LO, [100])'] ) }
    ph = phonopy( key )
    m = { k : v for k, v in ph['gamma']['modes'] if v > 0 }
    return { 'TO' : THz_meV * m['T1u'], 'Raman' : THz_meV * m['T2g'],
             'LO' : THz_meV * ( ph['gamma']['lo_100'] or [ m['T1u'] ] )[0] }

def zone_boundary( key ):
    # Energies (meV) at X (end of Gamma-X) and L (end of Gamma-L), sorted.
    b = branches( key )
    return { p : sorted( THz_meV * y[-1] for y in b[d]['branches'] )
             for p, d in ( ( 'X', 'Gamma-X' ), ( 'L', 'Gamma-L' ) ) }

KEYS = ( ( 'phonondb', NEW, { 'color' : 'C3', 'lw' : 1 } ),
         ( 'clausen', SM, { 'color' : 'k', 'lw' : 0.8, 'ls' : '--' } ),
         ( 'mp', MP, { 'color' : 'C0', 'lw' : 0.8, 'ls' : ':' } ) )

def plot_dispersion():
    # Branches of phonondb, the shell model and the Materials Project, with
    # the Raman energy measured at room temperature.
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 3.8 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1.41, 0.87 ] )
    for key, lbl, st in KEYS:
        b = branches( key )
        for ax, d in zip( axs, directions, strict = True ):
            xi = np.array( b[d]['xi'] )
            for k, y in enumerate( b[d]['branches'] ):
                ax.plot( xi, THz_meV * np.array( y ), **st,
                         label = lbl if k == 0 and d == directions[0]
                         else None )
    for ax, d in zip( axs, directions, strict = True ):
        ax.set_title( d, loc = 'left' )
        ax.set_xlim( 0, branches( 'phonondb' )[d]['xi'][-1] )
        ax.set_xlabel( 'xi [rlu]' )
    axs[0].plot( [ 0 ], [ RAMAN_INVCM * 0.1239842 ], 'ko', ms = 4,
                 mfc = 'none', clip_on = False, label = compare.measured(
                     'Raman (T2g), Bryan et al. 2020' ) )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 95 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for key, _, _ in KEYS:
        g, zb = gamma_energies( key ), zone_boundary( key )
        dr = g['Raman'] / ( RAMAN_INVCM * 0.1239842 ) - 1
        print( f'{key}: Gamma ' + ', '.join( f'{k} {v:.2f}' for k, v in
                                             g.items() )
               + f' meV (Raman {dr:+.1%} from Bryan et al.), X '
               + ' '.join( f'{x:.1f}' for x in zb['X'] ) + ', L '
               + ' '.join( f'{x:.1f}' for x in zb['L'] ) + ' meV' )
        print( '  largest second differences: ' + ', '.join(
            f'{d} {branches( key )[d]["max_second_difference"]} THz'
            for d in directions ) )
    sm = shellmodel()
    print( 'shell model derived quantities (model, Table 1): '
           + ', '.join( f'{k} {v[0]} {v[1]}'
                        for k, v in sm['derived'].items() ) )

def hu():
    # [(subentry, E (eV), total (b per ThO2), error (b))] of Hu et al. 2022:
    # their cross section of Th plus twice the O-16 total of ENDF/B-VII.1.
    Eo, so = np.loadtxt( inp( 'endf71_o16_total.txt' ), unpack = True )
    res = []
    for s in HU:
        E, y, cols = compare.exfor( s )
        res.append( ( s, E, np.asarray( y, float ) + 2 * np.interp(
            E, Eo, so ), np.asarray( cols['DATA-ERR'], float ) ) )
    return res

BANDS = ( ( 0.002, 0.01 ), ( 0.01, 0.03 ), ( 0.03, 0.1 ), ( 0.1, 0.3 ),
          ( 0.3, 1.0 ), ( 1.0, 4.0 ) )

def xs_ratios( en, y, T, f = None, cfg = '' ):
    # Medians of data / file (per ThO2) in BANDS (None where no data).
    m = NC.load( f'{f or out( fn )};temp={T}K{cfg}' )
    r = y / ( 3 * compare.total_xs( m, NC.ekin2wl( en ) ) )
    sel = [ ( en >= lo ) & ( en < hi ) for lo, hi in BANDS ]
    return [ float( np.median( r[k] ) ) if k.any() else None for k in sel ]

def waschkowski():
    # Total cross section of Th (b) at 1.26 eV of Waschkowski et al. 1989,
    # its error, and that of NCrystal for a free Th atom (free scattering
    # plus capture, 1/v from 2200 m/s).
    E, y, cols = compare.exfor( '22138002' )
    i = int( np.argmin( abs( np.asarray( E ) - 1.26 ) ) )
    info = NC.createInfo( f'{inp( fn )}' )
    th = next( x.atomData for x in info.atominfos
               if x.atomData.displayLabel() == 'Th' )
    free = th.freeScatteringXS() + th.captureXS() * np.sqrt( 0.0253 / 1.26 )
    return ( float( y[i] ), float( cols['DATA-ERR'][i] ), free )

def beshai():
    # [(subentry, T (K), E (eV), total (b per ThO2))] of Beshai 1966.
    out_ = []
    for s in BESHAI:
        E, y, _ = compare.exfor( s )
        out_.append( ( s, compare.exfor_temperature( s ), E,
                       np.asarray( y, float ) ) )
    return out_

def plot_xs():
    # Total cross sections per ThO2 against EXFOR, with data/file.
    plt = plots.plt()
    E = np.geomspace( 1e-3, 5, 400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for T, c in ( ( 293.15, 'C3' ), ( 1023.15, 'C1' ) ):
        for f, ls, lbl in ( ( out( fn ), '-', 'ThO2_sg225_ThoriumDioxide.ncmat'
                              ' (proposed)' ),
                            ( inp( fn ), ':', 'NCrystal 4.4.6' ) ):
            m = NC.load( f'{f};temp={T}K' )
            axs[0].plot( E, 3 * compare.total_xs( m, NC.ekin2wl( E ) ), ls,
                         color = c, lw = 1, label = f'{lbl}, {T:g}K' )
        m = NC.load( f'{out( fn )};temp={T}K;bragg=0' )
        axs[0].plot( E, 3 * compare.total_xs( m, NC.ekin2wl( E ) ), '--',
                     color = c, lw = 0.6,
                     label = f'proposed, no Bragg, {T:g}K' )
    for ( s, e, y, dy ), mk in zip( hu(), 'os', strict = True ):
        axs[0].errorbar( e, y, dy, fmt = mk, ms = 2, mfc = 'none', lw = 0.5,
                         color = 'k', label = compare.measured(
                             f'Hu et al. 2022 (EXFOR {s}) + 2 O-16' ) )
        m = NC.load( f'{out( fn )};temp=293.15K' )
        axs[1].plot( e, y / ( 3 * compare.total_xs( m, NC.ekin2wl( e ) ) ),
                     mk, ms = 2, mfc = 'none', color = 'k' )
    for ( s, T, e, y ), mk in zip( beshai(), '^v', strict = True ):
        c = 'C3' if T < 400 else 'C1'
        axs[0].plot( e, y, mk, ms = 3, color = c, label = compare.measured(
            f'Beshai 1966 (EXFOR {s}), {T:g}K' ) )
        m = NC.load( f'{out( fn )};temp={T}K' )
        axs[1].plot( e, y / ( 3 * compare.total_xs( m, NC.ekin2wl( e ) ) ),
                     mk, ms = 3, color = c )
    axs[0].set_xscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn/ThO2]' )
    axs[0].set_ylim( 15, 75 )
    axs[0].legend( frameon = False, fontsize = 6, ncols = 2 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'data / proposed file' )
    axs[1].set_ylim( 0.75, 1.15 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( 1e-3, 5 )
    plots.save( fig, 'xs_exfor.svg' )
    for s, e, y, _ in hu():
        for lbl, f in ( ( 'proposed', out( fn ) ),
                        ( 'NCrystal 4.4.6', inp( fn ) ) ):
            print( f'Hu et al. EXFOR {s} / {lbl}: ' + ', '.join(
                f'{lo:g}-{hi:g} eV {r:.3f}' for ( lo, hi ), r in zip(
                    BANDS, xs_ratios( e, y, 293.15, f ), strict = True )
                if r is not None ) )
    for s, T, e, y in beshai():
        for lbl, f in ( ( 'proposed', out( fn ) ),
                        ( 'NCrystal 4.4.6', inp( fn ) ) ):
            print( f'Beshai EXFOR {s} ({T:g}K) / {lbl}: ' + ', '.join(
                f'{lo:g}-{hi:g} eV {r:.3f}' for ( lo, hi ), r in zip(
                    BANDS, xs_ratios( e, y, T, f ), strict = True )
                if r is not None ) )
    for T in ( 293.15, ):
        wl = NC.ekin2wl( np.array( [ 0.003, 0.005, 0.025 ] ) )
        m = NC.load( f'{out( fn )};temp={T}K' )
        b = NC.load( f'{out( fn )};temp={T}K;comp=bragg' )
        print( 'Bragg share of the total at 3, 5 and 25 meV: ' + ', '.join(
            f'{x:.2f}' for x in b.scatter.xsect( wl = wl )
            / compare.total_xs( m, wl ) ) )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6', inp( fn ) ), *dyn() ], elements )
    review.phonopy_summary( [ 'phonondb', 'mp' ] )
    for key in ( 'phonondb', 'mp' ):
        ph = phonopy( key )
        print( f'{key}: cell {ph["cell"]:.5f} Aa, Debye temperature at 0K '
               f'{ph["debye0"]} K, Gamma {ph["gamma"]}' )
    sm = shellmodel()
    i = sm['msd']['temperatures'].index( 293.15 )
    print( f'shell model (own mesh {sm["mesh"]}^3): msd at 293.15K Th '
           f'{sm["msd"]["Th"][i]:.5f}, O {sm["msd"]["O"][i]:.5f} Aa^2, Debye'
           f' temperature at 0K {sm["debye0"]} K, elastic constants '
           f'{sm["elastic_GPa"]} GPa' )
    for T in ( 293.15, 20 ):
        wl = np.linspace( 0.5, 8.0, 751 )
        x = { lbl : compare.total_xs( NC.load( f'{f};temp={T}K;bragg=0' ), wl )
              for lbl, f in dyn() }
        lo = wl > 6.4
        for lbl, v in x.items():
            if lbl == OLD:
                continue
            r = v / x[OLD] - 1
            print( f'{T:g}K, without Bragg scattering: {lbl} / NCrystal 4.4.6'
                   f' - 1 from 0.5 to 6.4Aa {np.mean( r[~lo] ):+.2%}, beyond'
                   f' 6.4Aa {np.mean( r[lo] ):+.2%}' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

osborne_ref = ref( [ 'D.W.Osborne', 'E.F.Westrum' ], 'The heat capacity of'
                   ' thorium dioxide from 10 to 305 K. The heat capacity'
                   ' anomalies in uranium dioxide and neptunium dioxide',
                   'Report ANL-5085, Argonne National Laboratory (1953), also'
                   ' Journal of Chemical Physics 21 (1953) 1884', 1953,
                   '10.2172/4428729' )
willis_ref = ref( [ 'B.T.M.Willis' ], 'Neutron diffraction studies of the'
                  ' actinide oxides II. Thermal motions of the atoms in'
                  ' uranium dioxide and thorium dioxide between room'
                  ' temperature and 1100 C', 'Proceedings of the Royal Society'
                  ' of London A 274 (1963) 134-144', 1963,
                  '10.1098/rspa.1963.0118' )
clausen_ref = ref( [ 'K.Clausen', 'W.Hayes', 'J.E.Macdonald', 'R.Osborn',
                     'P.G.Schnabel', 'M.T.Hutchings', 'A.Magerl' ],
                   'Inelastic neutron scattering investigation of the lattice'
                   ' dynamics of ThO2 and CeO2', 'Journal of the Chemical'
                   ' Society, Faraday Transactions 2 83 (1987) 1109-1112',
                   1987, '10.1039/F29878301109' )
bryan_ref = ref( [ 'M.S.Bryan', 'L.Fu', 'K.Rickert', 'D.Turner',
                   'T.A.Prusnick', 'J.M.Mann', 'D.L.Abernathy',
                   'C.A.Marianetti', 'M.E.Manley' ], 'Nonlinear propagating'
                 ' modes beyond the phonons in fluorite-structured crystals',
                 'Communications Physics 3 (2020) 217', 2020,
                 '10.1038/s42005-020-00483-2' )
hu_ref = ref( [ 'Hu Jifeng', 'Wang Xiaohe', 'Jiang Bing', 'Han Jianlong',
                'Chen Jingen', 'Cai Xiangzhou' ], 'Measurement of neutron'
              ' total cross section of Th in 0.008-0.1 eV at TMSR-PNS',
              'Atomic Energy Science and Technology 56 (2022) 61', 2022,
              '10.7538/yzk.2021.youxian.0434' )
togo_ref = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
mp_url = 'https://www.materialsproject.org/materials/mp-643'
mp_ref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/'
                 'c8f67770-6b6e-414f-b41a-8b1ae1236295' )

def export_thermo():
    T, cp = osborne()
    compare.export_literature(
        'osborne1953_tho2', osborne_ref,
        'Heat capacity Cp of ThO2 (185.504 g of electrically fused ThO2,'
        ' ground and sieved to 200 mesh and ignited at 800 C) from 10 to 305'
        ' K, per mol of ThO2, from adiabatic calorimetry, all measured points'
        ' of Table I of the report, converted from cal/(deg mol) with the'
        ' thermochemical calorie of 4.184 J. Probable error of the smoothed'
        ' values (Table II) 0.1% above 25 K, 1% at 14 K and 3% at 10 K.',
        'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : [ float( f'{x:.4g}' ) for x in cp ] } ] )
    t2 = osborne_table2()
    Ts = sorted( t for t, v in t2.items() if v[1] and t >= 50 )
    compare.export_literature(
        'osborne1953_tho2_entropy', osborne_ref,
        'Entropy of ThO2 per mol of ThO2 from 50 to 300 K, Table II of the'
        ' report (from the measured heat capacity, extrapolated below 10 K'
        ' with a Debye function), converted from cal/(K mol) with the'
        ' thermochemical calorie of 4.184 J. Estimated probable error 0.2%'
        ' at 50 K and 0.1% above, 15.593(20) cal/(K mol) at 298.16 K.',
        'entropy',
        [ { 'temperatures_K' : Ts, 's_J_per_K_mol' : [
            round( t2[t][1], 3 ) for t in Ts ],
            's_err_J_per_K_mol' : [ round( ( 0.002 if t <= 50 else 0.001 )
                                           * t2[t][1], 3 )
                                    if t != 298.16 else round( S298_ERR, 3 )
                                    for t in Ts ] } ] )

def export_msd():
    w = willis()
    for el, name in ( ( 'Th', 'Th' ), ( 'O', 'O' ) ):
        series = []
        for cr in ( 'part I', 'I', 'J' ):
            pts = [ ( t, u[el] ) for t, c, u in w if c == cr ]
            series.append( {
                'temperatures_K' : [ round( t, 2 ) for t, _ in pts ],
                'b_AA2' : [ round( 8 * np.pi**2 * v, 2 )
                            for _, ( v, _ ) in pts ],
                'b_err_AA2' : [ round( 8 * np.pi**2 * s, 2 )
                                for _, ( _, s ) in pts ] } )
        compare.export_literature(
            f'willis1963_tho2_{el.lower()}', willis_ref,
            f'Isotropic temperature factor B of {name} in ThO2 (Table 5 of the'
            ' publication, refined for the fluorite structure without'
            ' relaxation of the O atoms), from neutron diffraction on two'
            ' single crystals of fused ThO2. Three series: the value at 20 C,'
            ' then crystal I (298 to 1020 C) and crystal J (137 to 890 C).'
            ' Extinction affected all reflexions with contributions of O and'
            ' was corrected, with the correction adjusted to give the values'
            ' at 20 C of part I of the study (B.T.M.Willis, Proceedings of the'
            ' Royal Society of London A 274 (1963) 122-133,'
            ' doi:10.1098/rspa.1963.0117), which Table 5 repeats for both'
            ' crystals: so they are one value, shown once, with the error of'
            ' crystal I. No correction for thermal diffuse scattering. Above'
            ' room temperature the O atoms are also displaced along <111>,'
            ' which this refinement takes up in B of O.', 'debye_waller_b',
            series )

def export_xs():
    series = []
    for _, e, y, dy in hu():
        sel = e <= 4.0
        series.append( { 'temperature_K' : 293.0,
                         'energy_eV' : [ float( f'{x:.5g}' ) for x in e[sel] ],
                         'xs_barn' : [ round( float( x ), 3 ) for x in y[sel] ],
                         'xs_err_barn' : [ round( float( x ), 3 )
                                           for x in dy[sel] ] } )
    compare.export_literature(
        'hu2022_tho2', hu_ref,
        'Total cross section of ThO2 per formula unit, from transmissions of'
        ' two sintered ThO2 discs (purity above 99.99%, 0.900 and 0.608 cm,'
        ' 9.94 and 9.93 g/cm^3, one series each) measured by time of flight'
        ' at the photoneutron source TMSR-PNS (5.899 m), as given in EXFOR'
        ' 32865002 and 32865003 per Th, after subtracting twice the O-16'
        ' total cross section of ENDF/B-VII.1. Here that is added back (3.852'
        ' barn per O at these energies). Room temperature taken as 293 K'
        ' (not stated in EXFOR).', 'total_xs', series )

def export_dispersion():
    compare.export_literature(
        'bryan2020_tho2_raman', bryan_ref,
        'Energy of the Raman active (T2g) mode of ThO2 at the zone centre,'
        ' from Raman spectra (532 and 633 nm excitation), as "approximately'
        ' 465 cm-1" in the caption of Fig. S1 of the Supplementary'
        ' Information of the publication. Temperature not stated, taken as'
        ' 293 K.',
        'dispersion',
        [ { 'temperature_K' : 293.0, 'direction' : 'Gamma', 'branch' : 'T2g',
            'xi' : [ 0.0 ], 'wavenumber_invcm' : [ RAMAN_INVCM ] } ] )
    common = ( ' along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
               ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell, xi'
               ' in steps of 0.01, one series per branch, followed through'
               ' crossings by the overlap of the eigenvectors at neighbouring'
               ' wave vectors.' )
    for ident, reference, key, text, extra in (
            ( 'togo_phonondb_mp643_tho2', togo_ref, 'phonondb',
              'Phonon branches of ThO2 calculated with phonopy from the force'
              ' constants of phonondb (A. Togo, PBEsol, with the non-analytic'
              f' term from Born charges), entry mp-643, {phonondb_url}, the'
              ' same calculation as the phonon spectra of'
              f' {fn_of( "phonondb" )},',
              { 'terms' : 'CC-BY-4.0', 'stated_at' : phonondb_url } ),
            ( 'materialsproject_mp643_tho2', mp_ref, 'mp',
              'Phonon branches of ThO2 calculated with phonopy from the force'
              ' constants of the Materials Project (pheasy, with the'
              ' non-analytic term from its Born charges),'
              f' entry mp-643, {mp_url}, the same calculation as the phonon'
              f' spectra of {fn_of( "mp" )},',
              { 'terms' : 'CC-BY-4.0', 'stated_at' :
                'https://next-gen.materialsproject.org/about/terms' } ),
            ( 'clausen1987_tho2_model', clausen_ref, 'clausen',
              'Phonon branches of ThO2 calculated from the shell model of the'
              ' publication (parameters of its Table 1, fitted to the'
              ' dispersion measured at 293 K by inelastic neutron scattering,'
              ' where the LO modes were too weak to observe, and to optical'
              ' zone centre energies), with the cell of room temperature'
              f' (a = {a} Aa) and the masses of NCrystal, the same calculation'
              f' as the phonon spectra of {fn_of( "clausen" )}. Its elastic'
              f' constants c11, c12 and c44 ({sm_elastic()}) are above those'
              ' of Table 1'
              f' ({sm_elastic( True )}), so its acoustic branches are steeper'
              ' than those of the published model. Branches', {} ) ):
        b = branches( key )
        compare.export_literature(
            ident, reference, text + common, 'dispersion',
            [ { 'direction' : d, 'xi' : b[d]['xi'], 'frequency_THz' : y }
              for d in directions for y in b[d]['branches'] ],
            calculated = True, **extra )

def q( s ):
    # A TOML basic string.
    return '"' + s.replace( '\\', '\\\\' ).replace( '"', '\\"' ) + '"'

def pc( x, digits = 0 ):
    return f'{100 * x:+.{digits}f}%'

def numbers():
    # The numbers of the comments of the validation plots, per candidate.
    T, cp = osborne()
    t2 = osborne_table2()
    w = willis()
    n = {}
    for key, ( _, f ) in zip( ( 'old', 'new', 'sm', 'mp' ), dyn(),
                              strict = True ):
        def r( t, f = f ):
            i = int( np.argmin( abs( T - t ) ) )
            return 3 * compare.cv_file( f, [ T[i] ] )[0] / cp[i] - 1
        n[key] = { f'cv{t:g}' : r( t ) for t in SEL }
        n[key]['s298'] = 3 * compare.entropy_file( f, [ 298.16 ] )[0] / \
            t2[298.16][1] - 1
        n[key]['s100'] = 3 * compare.entropy_file( f, [ 100.0 ] )[0] / \
            t2[100.0][1] - 1
        n[key]['msd'] = { ( t, c ) : review.msd_at( f, t ) for t, c, _ in w }
    return n

def comments():
    n = numbers()
    p, s, m = n['new'], n['sm'], n['mp']
    t0, c0 = w0 = willis()[0][:2]

    def dm( key, el ):
        # msd at 293 K of a candidate / that of the proposed file - 1.
        return n[key]['msd'][w0][el] / n['new']['msd'][t0, c0][el] - 1
    T, cp = osborne()
    w = willis()
    sm = shellmodel()
    ph = phonopy()
    K, c11, c12, c44 = bulk_modulus()
    cm, _ = macedo()
    t150 = np.array( [ 150.0, 298.15 ] )
    d150, d298 = cp_minus_cv( t150 ) / np.interp( t150, T, cp )
    g = { key : gamma_energies( key ) for key in ( 'phonondb', 'clausen',
                                                   'mp' ) }
    zb = { key : zone_boundary( key ) for key in ( 'phonondb', 'clausen',
                                                   'mp' ) }
    raman = RAMAN_INVCM * 0.1239842
    ex = { key : cv_excess( f ) for key, ( _, f ) in zip(
        ( 'old', 'new', 'sm', 'mp' ), dyn(), strict = True ) }
    es = { key : energy_scale( f ) for key, f in zip(
        ( 'new', 'mp' ), ( out( fn ), out( fn_of( 'mp' ) ) ), strict = True ) }
    t1 = table1_elastic()
    th_sm, th_t1 = sm['debye0'], debye_elastic( t1, a )
    t2 = osborne_table2()
    Ts = np.array( [ 100.0, 150.0, 200.0, 250.0, 298.16 ] )
    S2 = np.array( [ t2[t][1] for t in Ts ] )
    sx = s_expansion( Ts ) / S2
    sxr = { key : 3 * compare.entropy_file( f, Ts ) / ( S2 * ( 1 - sx ) ) - 1
            for key, f in ( ( 'new', out( fn ) ),
                            ( 'mp', out( fn_of( 'mp' ) ) ) ) }

    def cvs( x ):
        return ( f'{pc( x["cv10.19"] )} at 10 K, {pc( x["cv15.15"] )} at 15 K,'
                 f' {pc( x["cv21.18"], 1 )} at 21 K,'
                 f' {pc( x["cv50.49"], 1 )} at 50 K and {pc( x["cv99.61"], 1 )}'
                 ' at 100 K' )
    i10 = int( np.argmin( abs( T - 10.19 ) ) )
    th10 = T[i10] * ( 3 * 12 * np.pi**4 / 5 * 8.314462618 / cp[i10] )**( 1 / 3 )
    c_cp = (
        'Heat capacity of ThO2 powder from 10 to 305 K (Osborne and Westrum'
        f' 1953, probable error of their smoothed values 0.1% above 25 K and'
        f' 3% at 10 K). {fn} is'
        f' {cvs( p )} from it. From 20 to 150 K it is'
        f' {100 * ex["new"][0]:.1f} to {100 * ex["new"][1]:.1f}% above every'
        f' measured point, and {100 * ex["new"][2]:.1f} to'
        f' {100 * ex["new"][3]:.1f}% above the Cv expected from them (Cp less'
        ' Cp - Cv), which a harmonic heat capacity can not exceed: more than'
        ' the uncertainty, so its phonon energies are somewhat too low (by'
        f' {100 * es["new"].min():.1f} to {100 * es["new"].max():.1f}% on'
        ' average, from the entropy). No calculation shown agrees with the'
        ' measurements within their uncertainty from 20 to 150 K. At 10 and'
        ' 15 K the measured values are above all calculations'
        f' shown: at 10 K they give a Debye temperature of {th10:.0f} K,'
        f' while the phonons of {fn} give {ph["debye0"]:.0f} K at low'
        ' temperatures and the elastic constants measured at 25 C by Macedo'
        f' et al. 1964 (c11, c12 and c44 of {cm["c11"]:.0f}, {cm["c12"]:.0f}'
        f' and {cm["c44"]:.1f} GPa) {debye_elastic( cm, a ):.0f} K, so the'
        ' acoustic phonons of the calculation agree with the measured ones'
        ' and the heat capacity measured below 15 K is the doubtful side.'
        ' The shell model of Clausen et al. 1987 as calculated here from'
        f' their Table 1 is {cvs( s )}. This calculation is stiffer than the'
        ' published model: elastic constants c11, c12 and c44 of'
        f' {sm_elastic()} against'
        f' {sm_elastic( True )} in Table 1 (Debye temperatures at 0 K'
        f' {th_sm:.0f} and {th_t1:.0f} K), so the published model would be'
        ' less far below at low temperatures, and its heat capacity is not'
        ' known here. The elastic constants of both are above the measured'
        ' ones, most in c12 and c44, while those of the phonons of'
        f' {fn} are {c11:.0f}, {c12:.0f} and {c44:.0f} GPa. The Materials'
        f' Project is {cvs( m )}, {100 * ex["mp"][2]:.1f} to'
        f' {100 * ex["mp"][3]:.1f}% above the expected Cv from 20 to 150 K.'
        ' Cp - Cv,'
        ' estimated as T V beta^2 K with the thermal expansion of Hoch and'
        ' Momin (as given by Fink et al. 1977) and the bulk modulus from the'
        f' phonons of {fn} ({K:.0f} GPa), is {100 * d150:.1f}% of Cp at 150 K'
        f' and {100 * d298:.1f}% at 298 K, as large as the differences'
        ' between the curves there, so the plot ends at 150 K.' )
    c_s = (
        'Entropy from the measured heat capacity (Osborne and Westrum 1953,'
        ' Table II, probable error 0.2% at 50 K and 0.1% above). A harmonic'
        ' entropy above the measured one means phonon energies too low. The'
        ' measured entropy also holds that of thermal expansion, which a'
        f' harmonic entropy lacks: {100 * sx[0]:.1f}% of it at 100 K and'
        f' {100 * sx[-1]:.1f}% at 298 K (from the Cp - Cv of the heat'
        f' capacity plot). {fn} is {pc( p["s100"], 1 )} from it at 100 K and'
        f' {pc( p["s298"], 1 )} at 298 K, {pc( sxr["new"].min(), 1 )} to'
        f' {pc( sxr["new"].max(), 1 )} from 100 to 298 K without the part of'
        ' thermal expansion, as if its phonon energies were'
        f' {100 * es["new"].min():.1f} to {100 * es["new"].max():.1f}% too'
        ' low. The Materials Project is'
        f' {pc( m["s100"], 1 )} and {pc( m["s298"], 1 )}'
        f' ({pc( sxr["mp"].min(), 1 )} to {pc( sxr["mp"].max(), 1 )}), the'
        ' shell model of Clausen et al. as calculated here from their Table 1'
        f' (stiffer than the published model) {pc( s["s100"], 1 )} and'
        f' {pc( s["s298"], 1 )}.' )

    rt = [ ( t, cr, u ) for t, cr, u in w if t < 300 ]
    hot = max( w, key = lambda x: x[0] )

    def rat( key, el ):
        return ' and '.join( sorted( {
            pc( n[key]['msd'][t, cr][el] / u[el][0] - 1 )
            for t, cr, u in rt } ) )

    def vals( el ):
        return ' and '.join( sorted( { f'{u[el][0]:.4f}({1e4 * u[el][1]:.0f})'
                                       for _, _, u in rt } ) )
    th, ch, uh = hot
    c_msd = (
        'Neutron diffraction on two single crystals of fused ThO2 (Willis'
        ' 1963, Table 5), corrected for extinction but not for thermal'
        ' diffuse scattering, which lowers the B refined. The extinction'
        ' correction was adjusted to give the values at 20 C of part I of the'
        ' study, which Table 5 repeats for both crystals, so they are shown'
        f' once: {vals( "Th" )} Aa^2 for Th and'
        f' {vals( "O" )} Aa^2 for O. {fn} is {rat( "new", "Th" )} (Th) and'
        f' {rat( "new", "O" )} (O) from these, the shell model of Clausen'
        f' et al. 1987 as calculated here {rat( "sm", "Th" )} and'
        f' {rat( "sm", "O" )}, the'
        f' Materials Project {rat( "mp", "Th" )} and {rat( "mp", "O" )}. At'
        f' {th - 273.15:.0f} C the measured values are'
        f' {100 * ( uh["Th"][0] / n["new"]["msd"][th, ch]["Th"] - 1 ):.0f}%'
        ' (Th) and'
        f' {100 * ( uh["O"][0] / n["new"]["msd"][th, ch]["O"] - 1 ):.0f}% (O)'
        f' above {fn}, which has the phonons of room temperature at all'
        ' temperatures, while thermal expansion softens them. Above room'
        ' temperature the O atoms are also displaced along <111> (Willis'
        ' 1963), which raises B of O in this isotropic refinement.' )
    def below( x, y ):
        # x relative to y, in words.
        r = x / y - 1
        return f'{100 * abs( r ):.1f}% {"below" if r < 0 else "above"}'
    c_disp = (
        'No measured branches are shown: those of Clausen et al. 1987 (293 K,'
        ' triple axis spectrometers, the LO modes too weak to observe) and'
        ' Bryan et al. 2020 (ARCS) are given in figures only. The shell model'
        ' of Clausen et al. was fitted to their measurements and to the'
        ' optical zone centre energies (Raman, TO and LO). The lowest modes'
        f' at X and L of phonondb (PBEsol, a = {ph["cell"]:.4f} Aa), from'
        f' which the phonon spectra of {fn} come, are'
        f' {below( zb["phonondb"]["X"][0], zb["clausen"]["X"][0] )} and'
        f' {below( zb["phonondb"]["L"][0], zb["clausen"]["L"][0] )} those of'
        ' the shell model as calculated here from Table 1 of Clausen et al.'
        ' (stiffer than the published model near the zone centre), its TO,'
        ' Raman and LO energies at the zone centre'
        f' {g["phonondb"]["TO"]:.1f}, {g["phonondb"]["Raman"]:.1f} and'
        f' {g["phonondb"]["LO"]:.1f} meV against'
        f' {g["clausen"]["TO"]:.1f}, {g["clausen"]["Raman"]:.1f} and'
        f' {g["clausen"]["LO"]:.1f} meV. Its Raman energy is'
        f' {below( g["phonondb"]["Raman"], raman )} the one measured by Bryan'
        f' et al. ({RAMAN_INVCM:.0f} cm-1, {raman:.1f} meV). The LO branch of'
        f' the shell model rises to {zb["clausen"]["X"][-1]:.0f} meV at X (as'
        ' in Fig. 1 of Clausen et al., where no measured point constrains'
        f' it), that of phonondb to {zb["phonondb"]["X"][-1]:.0f} meV.' )

    def line_reason( key ):
        dmax = max( branches( key )[d]['max_second_difference']
                    for d in directions )
        return ( 'Branches at steps of 0.01 in xi, followed through crossings'
                 ' by eigenvector overlap: the largest second difference along'
                 f' a branch is {dmax:.2f} THz, and the curves were checked by'
                 ' eye.' )
    hu_r = [ xs_ratios( e, y, 293.15 ) for _, e, y, _ in hu() ]
    wa = waschkowski()
    bs = beshai()
    be_r = [ xs_ratios( e, y, T ) for _, T, e, y in bs ]

    def band( rs, k ):
        v = [ r[k] for r in rs if r[k] is not None ]
        return ' and '.join( f'{x:.2f}' for x in v )
    e_g = np.geomspace( 0.002, 4.0, 300 )
    xs_all = { lbl : compare.total_xs( NC.load( f'{f};temp=293.15K' ),
                                      NC.ekin2wl( e_g ) )
               for lbl, f in dyn() }
    xs_new = xs_all[NEW]
    xs_br = NC.load( f'{out( fn )};temp=293.15K;comp=bragg' ).scatter.xsect(
        wl = NC.ekin2wl( e_g ) )
    sel = e_g < 0.01
    share = xs_br[sel] / xs_new[sel]
    dold = max( np.abs( v / xs_new - 1 ).max() for v in xs_all.values() )
    c_xs = (
        'Total cross sections of sintered ThO2 discs (Hu et al. 2022, given'
        ' per Th in EXFOR with twice the O-16 cross section of ENDF/B-VII.1'
        ' subtracted, which is added back here) and of ceramic discs (Beshai'
        ' 1966, 22.5 mm thick, 8.71 g/cm^3, digitised from a figure by the'
        ' EXFOR compilers, at 20 C, and at 750 C on request). Medians of'
        f' data / {fn}: from 2 to 10 meV {band( hu_r, 0 )} (Hu et al., two'
        f' samples) and {band( be_r, 0 )} (Beshai, 20 and 750 C), where Bragg'
        f' scattering makes up {100 * share.min():.0f} to'
        f' {100 * share.max():.0f}% of the cross section of the file and'
        ' depends on the grain size and texture of the samples, from 10 to'
        f' 30 meV {band( hu_r, 1 )} (Hu et al.) and {band( be_r, 1 )}'
        f' (Beshai), from 0.1 to 0.3 eV {band( hu_r, 3 )} and from 1 to 3.6'
        f' eV {band( hu_r, 5 )}. There the total cross section of Th measured'
        f' at 1.26 eV, {wa[0]:.2f}({100 * wa[1]:.0f}) barn (Waschkowski et al.'
        f' 1989, EXFOR 22138002), is {100 * ( 1 - wa[0] / wa[2] ):.1f}% below'
        f' that of NCrystal for a free Th atom ({wa[2]:.2f} barn: scattering'
        ' from its bound coherent scattering length of 10.31 fm, plus'
        ' capture). The phonon spectra of the other candidates change the'
        f' cross section by at most {100 * dold:.1f}% from 2 meV to 4 eV.' )
    reason_sm = (
        'VDOS of the shell model of Clausen et al. 1987, fitted to the phonon'
        ' dispersion measured at 293 K and to optical zone centre energies,'
        ' as calculated here from the parameters of their Table 1. This'
        ' calculation is stiffer near the zone centre than the published'
        ' model: elastic constants c11, c12 and c44 of'
        f' {sm_elastic()} against'
        f' {sm_elastic( True )} in Table 1 (Debye temperatures at 0 K'
        f' {th_sm:.0f} and {th_t1:.0f} K). So its heat capacity,'
        f' {cvs( s )} from the measured one ({fn} {cvs( p )}), is that of'
        ' this calculation, not of the published model, which would be less'
        ' far below at low temperatures. The elastic constants of Table 1'
        f' are also above those measured by Macedo et al. 1964'
        f' ({cm["c11"]:.0f}, {cm["c12"]:.0f} and {cm["c44"]:.1f} GPa), most'
        ' in c12 and c44. Its LO branch rises to'
        f' {zb["clausen"]["X"][-1]:.0f} meV at X, which no measurement'
        ' constrains. Mean squared displacements at 293 K'
        f' {pc( dm( "sm", "Th" ) )} (Th) and {pc( dm( "sm", "O" ) )}'
        f' (O) from those of {fn}.' )
    reason_mp = (
        'VDOS from the force constants and Born charges of the Materials'
        ' Project (mp-643, pheasy, a ='
        f' {phonopy( "mp" )["cell"]:.3f} Aa). Heat capacity'
        f' {cvs( m )} from the measured one, entropy at'
        f' 298 K {pc( m["s298"], 1 )} ({fn} {pc( p["s298"], 1 )}),'
        ' displacements at 293 K'
        f' {pc( dm( "mp", "Th" ), 1 )} (Th) and {pc( dm( "mp", "O" ), 1 )}'
        f' (O) from those of {fn}.' )
    return { 'c_cp' : c_cp, 'c_s' : c_s, 'c_msd' : c_msd,
             'c_disp' : c_disp, 'c_xs' : c_xs, 'reason_sm' : reason_sm,
             'reason_mp' : reason_mp,
             'line_reason' : line_reason( 'phonondb' ),
             'line_reason_sm' : line_reason( 'clausen' ),
             'line_reason_mp' : line_reason( 'mp' ) }

NO_DATA = ( 'No measured phonon spectrum of ThO2 powder was found. The'
            ' measured phonon branches (Clausen et al. 1987, Bryan et al.'
            ' 2020) are given in figures only.' )

def validation_text():
    c = comments()
    return f"""\
# Validation of {fn} against the measured heat
# capacity and entropy, the displacements of Th and O from neutron
# diffraction, phonon branches and total cross sections.

[[datafile]]
file = "{fn_of( 'clausen' )}"
label = "shell model of Clausen et al. 1987, rebuilt from Table 1"
reason = {q( c['reason_sm'] )}
extra = true

[[datafile]]
file = "{fn_of( 'mp' )}"
label = "Materials Project (pheasy)"
reason = {q( c['reason_mp'] )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( c['c_cp'] )}
xmin = 8
xmax = 150

[[plot.data]]
literature = "osborne1953_tho2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( c['c_s'] )}
xmin = 40
xmax = 310

[[plot.data]]
literature = "osborne1953_tho2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = {q( c['c_msd'] )}
xmin = 5
xmax = 1400

[[plot.data]]
literature = "willis1963_tho2_th"
element = "Th"

[[plot.data]]
literature = "willis1963_tho2_o"
element = "O"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = {q( c['c_disp'] )}

[[plot.data]]
literature = "bryan2020_tho2_raman"

[[plot.data]]
literature = "togo_phonondb_mp643_tho2"
line = true
line_reason = {q( c['line_reason'] )}
vdos_of_cfg = ""

[[plot.data]]
literature = "clausen1987_tho2_model"
line = true
line_reason = {q( c['line_reason_sm'] )}
vdos_of_datafile = "{fn_of( 'clausen' )}"

[[plot.data]]
literature = "materialsproject_mp643_tho2"
line = true
line_reason = {q( c['line_reason_mp'] )}
vdos_of_datafile = "{fn_of( 'mp' )}"

[[plot]]
kind = "total_xs"
title = "total cross section"
cfg = [""]
extra_cfg = ["temp=750C"]
comment = {q( c['c_xs'] )}
xmin = 0.001
xmax = 5

[[plot.data]]
literature = "hu2022_tho2"
divide_by = 3

[[plot.data]]
exfor = "{BESHAI[0]}"
divide_by = 3

[[plot.data]]
exfor = "{BESHAI[1]}"
divide_by = 3
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( NO_DATA )}
"""

def write_summary():
    # results/summary.md: the text at the top of the validation page.
    n = numbers()
    p, sm = n['new'], n['sm']
    assert sm['cv21.18'] < 0 and sm['cv50.49'] < 0
    t0, c0, u = willis()[0]
    m = p['msd'][t0, c0]
    T2 = [ 100.0, 150.0, 200.0, 250.0 ]
    s = [ 3 * compare.entropy_file( out( fn ), [ t ] )[0]
          / osborne_table2()[t][1] - 1 for t in T2 ]
    ex = cv_excess( out( fn ) )
    es = energy_scale( out( fn ) )
    exm = cv_excess( out( fn_of( 'mp' ) ) )
    assert ex[0] > 0.001 and min( s ) > 0.001
    hu_r = [ xs_ratios( e, y, 293.15 ) for _, e, y, _ in hu() ]
    lo = min( r[1] for r in hu_r )
    hi = max( r[1] for r in hu_r )
    ep = [ r[5] for r in hu_r ]
    wa = waschkowski()
    paras = (
        f'Thoria (ThO2, fluorite structure), a = {a} Aa as at room'
        ' temperature. The phonon spectra are from phonondb (PBEsol, mp-643,'
        ' with Born charges). Their harmonic heat capacity is'
        f' {100 * ex[0]:.1f} to {100 * ex[1]:.1f}% above the measured one'
        ' from 20 to 150 K (Osborne and Westrum 1953, probable error'
        ' 0.1%), where it should be slightly below,'
        f' and their entropy up to {100 * max( s ):.1f}%'
        f' above: the phonon energies are about {100 * es.min():.1f} to'
        f' {100 * es.max():.1f}% too low. The Materials Project phonons are'
        f' {100 * exm[0]:.1f} to {100 * exm[1]:.1f}% above.'
        ' The shell model of Clausen et al.'
        ' (1987), rebuilt from its Table 1, stiffer than published, is'
        f' {-100 * sm["cv21.18"]:.0f}% below at 21 K. The msd at 293 K, Th'
        f' {m["Th"]:.4f} and O {m["O"]:.4f} Aa^2, are'
        f' {pc( m["Th"] / u["Th"][0] - 1 )} and'
        f' {pc( m["O"] / u["O"][0] - 1 )} from single crystal neutron'
        ' diffraction (Willis 1963, no correction for thermal diffuse'
        ' scattering).',
        'Below 20 K the measured heat capacity is above the calculation.'
        ' Total cross sections of sintered ThO2 (Hu et al. 2022) are'
        f' {100 * ( 1 - hi ):.0f} to {100 * ( 1 - lo ):.0f}% below the file'
        ' from 10 to 30 meV and'
        f' {100 * ( 1 - max( ep ) ):.0f} to {100 * ( 1 - min( ep ) ):.0f}%'
        ' below from 1 to 3.6 eV, where that of Th is'
        f' {100 * ( 1 - wa[0] / wa[2] ):.0f}% below the free atom value of'
        ' NCrystal.' )
    text = '\n\n'.join( textwrap.fill( q_, 76 ) for q_ in paras ) + '\n'
    f = matutils.subdir( 'results' ) / 'summary.md'
    f.write_text( text )
    print( f'Wrote {f} ({len( " ".join( text.split() ) )} characters)' )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the curves of the other candidates.
    assert PROPOSED == 'phonondb'
    write_summary()
    compare.export_validation( fn, validation_text() )
    for key in ( 'clausen', 'mp' ):
        compare.export_datafile( fn_of( key ) )
    export_thermo()
    export_msd()
    export_xs()
    export_dispersion()

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    plot_entropy()
    plot_msd()
    plot_dispersion()
    plot_xs()
    summary()
    datalib()

if __name__ == '__main__':
    main()
