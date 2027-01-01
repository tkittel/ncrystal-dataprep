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
# VDOS curves, heat capacity and entropy against NIST-JANAF, heat capacity
# below 40 K against Collocott and Collins (1983) and from 14 to 300 K
# against Pitzer, Smith and Latimer (1938), msd against diffraction, phonon
# branches against those measured by Hurrell and Minkiewicz (1970) and the
# sound velocities of the elastic constants, and total cross sections, also
# against those measured by Koester et al. (1985). Also the files for
# ncrystal-datalib, for the proposed data file (output/) as final.

import NCrystal as NC
import numpy as np
from produce import (
    CAL,
    THz_meV,
    a,
    branch_deviations,
    butt,
    collocott,
    collocott_debye,
    collocott_poly,
    cooper,
    dandekar,
    elements,
    fn,
    fn_mp,
    fn_sm,
    fractions,
    gerlich,
    hurrell,
    hurrell_table3,
    koester,
    lowtemp_ranges,
    pitzer,
    pitzer_entropy,
    results,
    rows,
    srinivasan,
)

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'phonondb 2018 without Born charges, OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-1029 (PBEsol, Born charges), phonopy' )
MP = compare.candidate( 'Materials Project mp-1029 (pheasy), phonopy' )
SM = compare.candidate( 'shell model of Hurrell and Minkiewicz 1970' )
# Molar mass of BaF2 (g/mol) and its density from the cell (g/cm3).
M = 137.327 + 2 * 18.998403
rho = 4 * M / 6.02214076e23 / ( a * 1e-8 )**3
directions = ( 'Gamma-X', 'Gamma-K-X', 'Gamma-L' )
direction_vectors = { 'Gamma-X' : [ 1, 0, 0 ], 'Gamma-K-X' : [ 1, 1, 0 ],
                      'Gamma-L' : [ 1, 1, 1 ] }
# Sound waves: direction, branch, key of the sound velocities of phonons.py
# and shellmodel.py, and the combination of c11, c44 and c12 (with its
# divisor) of the elastic constant.
sound_waves = (
    ( 'Gamma-X', 'LA', ( '[100]', '[100]' ), ( 1, 0, 0 ), 1 ),
    ( 'Gamma-X', 'TA', ( '[100]', '[010]' ), ( 0, 1, 0 ), 1 ),
    ( 'Gamma-K-X', 'LA', ( '[110]', '[110]' ), ( 1, 2, 1 ), 2 ),
    ( 'Gamma-K-X', 'TA [001]', ( '[110]', '[001]' ), ( 0, 1, 0 ), 1 ),
    ( 'Gamma-K-X', 'TA [1-10]', ( '[110]', '[1-10]' ), ( 1, 0, -1 ), 2 ),
    ( 'Gamma-L', 'LA', ( '[111]', '[111]' ), ( 1, 4, 2 ), 3 ),
    ( 'Gamma-L', 'TA', ( '[111]', '[1-10]' ), ( 1, 1, -1 ), 3 ) )
keys = ( 'phonondb', 'mp', 'shellmodel' )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ), ( SM, out( fn_sm ) ) )

def elastic():
    # c11, c44, c12 (GPa) at room temperature of Gerlich (1964), as listed in
    # Table 3 of Hurrell and Minkiewicz (1e11 dyn/cm2 = 10 GPa).
    t = hurrell_table3()
    return tuple( 10 * t[k][0] for k in ( 'C11', 'C44', 'C12' ) )

def elastic0():
    # c11, c44, c12 (GPa) of Gerlich (1964) extrapolated to 0 K.
    c11, c12, c44 = gerlich()[0]['0 K']
    return c11, c44, c12

def velocity( combo, div, c = None ):
    # Sound velocity (m/s) for the elastic constant (a*c11 + b*c44 +
    # c*c12)/div, with the density of the cell, of the elastic constants c
    # (c11, c44, c12 in GPa, default those at room temperature).
    c11, c44, c12 = c or elastic()
    x = ( combo[0] * c11 + combo[1] * c44 + combo[2] * c12 ) / div
    return float( np.sqrt( 1e9 * x / ( 1e3 * rho ) ) )

def sound_ratios( key, c = None ):
    # Sound velocities of a calculation / those of the elastic constants c
    # (default those at room temperature) - 1, in the order of sound_waves.
    s = { ( p, w ) : v for p, w, v in results( key )['sound'] }
    return [ 1e3 * s[k] / velocity( combo, div, c ) - 1
             for _, _, k, combo, div in sound_waves ]

def debye_elastic( c, n = 4000 ):
    # Debye temperature (K) of the elastic constants c (c11, c44, c12 in
    # GPa) with the density of the cell, from the sound velocities in n
    # directions.
    c11, c44, c12 = c
    v = compare.christoffel( compare.elastic_cubic( 1e9 * c11, 1e9 * c12,
                                                    1e9 * c44 ),
                             1e3 * rho, compare.sphere_directions( n ) )
    return compare.debye_from_sound( v, 12 / ( 1e-10 * a )**3 )

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 (COD 9009004)',
                           [ ( 'COD 9009004 (Wyckoff 1963)',
                               inp( 'cod_9009004.cif' ), None ),
                             ( 'mp-1029 (Materials Project, relaxed)',
                               inp( 'mp-1029.cif' ), None ) ] )
    review.print_distances( s, ( ( 'Ba', 'F', 8 ), ( 'F', 'F', 6 ) ) )
    review.plot_structures( s, 0, 'BaF2', wl = np.linspace( 0.5, 7.5, 701 ) )
    print( f'Density of the cell a={a}Aa: {rho:.4f} g/cm3 (Swanson and Tatge'
           ' 4.886 at 26C, Koester et al. single crystals 4.891(2))' )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.046 )

def plot_thermo():
    review.plot_thermo( dyn(), 'Ba-019', 3, 1200,
                        ( 100, 200, 298.15, 500, 1000, 1200 ) )
    T, cp = collocott()
    sm = 3 * compare.entropy_of_cp( T, cp )( 15.0 )
    print( f'S(15K) of Collocott and Collins {sm:.4f} J/(K mol BaF2),'
           ' NIST-JANAF (text) 0.09 cal/(K mol) = 0.377,'
           f' {0.37656 / sm - 1:+.1%} from it' )
    for lbl, f in dyn():
        s = 3 * compare.entropy_file( f, [ 15.0 ] )[0]
        print( f'{lbl}: S(15K) {s:.4f} J/(K mol BaF2), {s / sm - 1:+.1%} from'
               f' Collocott and Collins, {s / 0.37656 - 1:+.1%} from'
               ' NIST-JANAF' )

def lowtemp_numbers():
    # Against Collocott and Collins, per data file of dyn(): Cv/Cp-1 at the
    # rows of Table 1, its mean over each of lowtemp_ranges (rows lo <= T <=
    # hi), S/S-1 against the entropy of the rows at 10, 15, 20 and 40 K, and
    # the Debye temperature at 0 K (as NCrystal extends the curves, E^2
    # below their grid, from Cv/T^3 at 1 K).
    T, cp = collocott()
    sm = compare.entropy_of_cp( T, cp )
    masks = compare.in_ranges( T, lowtemp_ranges, closed = True )
    out = {}
    for lbl, f in dyn():
        d = compare.cv_file( f, T ) / cp - 1
        out[lbl] = {
            'rows' : d, 'ranges' : [ float( d[k].mean() ) for k in masks ],
            's' : { t : compare.entropy_file( f, [ t ] )[0] / sm( t ) - 1
                    for t in ( 10, 15, 20, 40 ) },
            'theta0' : float( compare.debye_from_t3(
                compare.cv_file( f, [ 1.0 ] )[0] ) ) }
    return out

def plot_lowtemp():
    # Cv of the candidates against the Cp of Collocott and Collins, Cv/Cp-1
    # at the rows of their Table 1 (band: their inaccuracy of 0.5%), and the
    # Debye temperatures of both (with the measured ones at 0 K: Collocott
    # and Collins, Dandekar et al. 1982).
    plt = plots.plt()
    T, cp = collocott()
    th = collocott_debye()
    dk = dandekar()
    Tc = np.linspace( 1, 45, 120 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    labels = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                               strict = True ):
        cv = compare.cv_file( f, Tc )
        axs[0].plot( Tc, cv, label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     marker = 'o', ms = 2.5, **st )
        axs[2].plot( Tc, compare.debye_from_cv( Tc, cv ), **st )
    meas = compare.measured( 'Collocott and Collins 1983 (smoothed)' )
    axs[0].plot( T, cp, 'ko', ms = 3, label = f'Cp, {meas}' )
    axs[1].fill_between( [ 1, 45 ], [ -0.5, -0.5 ], [ 0.5, 0.5 ],
                         color = '0.85', label = 'inaccuracy of Collocott and'
                         ' Collins (0.5%)' )
    axs[2].plot( T, compare.debye_from_cv( T, cp ), 'ko', ms = 3 )
    t0, e0 = th['calorimetric']
    axs[2].errorbar( [ 1 ], [ t0 ], [ e0 ], fmt = 'ks', ms = 4, label =
                     compare.measured( 'Collocott and Collins 1983, T^3 term'
                                       ' at 0 K' ) )
    axs[2].plot( [ 1.6 ], [ dk['Theta_D(0) from C/T^3'] ], 'kD', ms = 4,
                 mfc = 'none', label = compare.measured(
                     'Dandekar et al. 1982, at 0 K' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Debye temperature [K]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 45 )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'collocott.svg' )
    print( 'Collocott and Collins, Table 1 against the polynomial of Table'
           ' 2: ' + ', '.join(
               f'{t:g}K {100 * ( c / collocott_poly( t ) - 1 ):+.2f}%'
               for t, c in zip( T, cp, strict = True )
               if abs( c / collocott_poly( t ) - 1 ) > 0.003 )
           + ' (others within 0.3%). Debye temperatures of the rows: '
           + ' '.join( f'{t:g}K {x:.0f}' for t, x in zip(
               T, compare.debye_from_cv( T, cp ), strict = True ) ) )
    c1379 = float( collocott_poly( 13.79 ) )
    t3 = compare.debye_from_t3( 1e-3 * dk['C/T^3 below about 5 K'], 3 )
    cpz = 4.184 * dk['C at 13.79 K of Pitzer et al. 1938']
    print( f'Debye temperature at 0K: measured {t0}({e0}) K, elastic'
           f' {th["elastic"][0]} K (Gerlich as quoted by Collocott and'
           f' Collins, {dk["Theta_D(0) of Gerlich (elastic constants)"]:g} K'
           ' as quoted by Dandekar et al.), from the T^3 term of Table 2'
           f' {compare.debye_from_t3( collocott_poly( 1.0 ) ):.1f} K, Dandekar'
           f' et al. {dk["Theta_D(0) from C/T^3"]:g} K (C/T^3'
           f' {dk["C/T^3 below about 5 K"]:g} mJ/(K^4 mol BaF2) gives'
           f' {t3:.1f}'
           ' K). Pitzer et al. at 13.79 K (as quoted by Dandekar et al.)'
           f' {dk["C at 13.79 K of Pitzer et al. 1938"]:g} cal/(K mol) ='
           f' {cpz:.3f} J/(K mol), polynomial of Collocott and Collins'
           f' {3 * c1379:.3f} J/(K mol), {cpz / ( 3 * c1379 ) - 1:+.0%}' )
    for lbl, d in lowtemp_numbers().items():
        print( f'{lbl}: theta0 {d["theta0"]:.1f} K, mean Cv/Cp-1 ' + ', '.join(
            f'{lo}-{hi}K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                lowtemp_ranges, d['ranges'], strict = True ) ) + ', S/S-1 '
               + ', '.join( f'{t}K {100 * x:+.1f}%'
                            for t, x in d['s'].items() ) )
        print( '  rows: ' + ' '.join( f'{t:g}K {100 * x:+.1f}%' for t, x in
                                      zip( T, d['rows'], strict = True ) )
               + f', mean 30-40K {100 * d["rows"][T >= 30].mean():+.1f}%' )

# Ranges (K) of the comparisons with Pitzer, Smith and Latimer (lo <= T <
# hi).
pitzer_ranges = ( ( 13, 20 ), ( 20, 40 ), ( 40, 100 ), ( 100, 200 ),
                  ( 200, 301 ) )

def pitzer_numbers():
    # Against Pitzer, Smith and Latimer, per data file of dyn(): Cv/Cp-1 at
    # their points, its mean over each of pitzer_ranges, and S(298.15 K) /
    # S(298.1 K) of their Table V - 1.
    T, cp = pitzer()
    s0, _ = pitzer_entropy()
    masks = compare.in_ranges( T, pitzer_ranges )
    out = {}
    for lbl, f in dyn():
        d = compare.cv_file( f, T ) / cp - 1
        out[lbl] = { 'rows' : d,
                     'ranges' : [ float( d[k].mean() ) for k in masks ],
                     's298' : float( compare.entropy_file( f, [ 298.15 ] )[0]
                                     / s0 - 1 ) }
    return out

def collocott_at( T ):
    # Cp (J/(K mol atoms)) of Table 1 of Collocott and Collins at T (K, 2 to
    # 40), interpolated linearly in log Cp against log T.
    Tc, cc = collocott()
    return np.exp( np.interp( np.log( T ), np.log( Tc ), np.log( cc ) ) )

def plot_pitzer():
    # Cv of the candidates against the Cp of Pitzer, Smith and Latimer
    # (1938) and the smoothed values of Collocott and Collins below 40 K,
    # Cv/Cp-1 at their points, and the Debye temperatures.
    plt = plots.plt()
    T, cp = pitzer()
    Tl, cpl = collocott()
    Tc = np.linspace( 2, 310, 160 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    labels = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                               strict = True ):
        cv = compare.cv_file( f, Tc )
        axs[0].plot( Tc, cv, label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     marker = 'o', ms = 2.5, **st )
        axs[2].plot( Tc, compare.debye_from_cv( Tc, cv ), **st )
    meas = compare.measured( 'Pitzer, Smith and Latimer 1938' )
    axs[0].plot( T, cp, 'ko', ms = 3, label = f'Cp, {meas}' )
    axs[0].plot( Tl, cpl, 'ks', ms = 3, mfc = 'none', label = 'Cp, '
                 + compare.measured( 'Collocott and Collins 1983 (smoothed)' ) )
    axs[2].plot( T, compare.debye_from_cv( T, cp ), 'ko', ms = 3 )
    axs[2].plot( Tl, compare.debye_from_cv( Tl, cpl ), 'ks', ms = 3,
                 mfc = 'none' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylim( -20, 40 )
    axs[2].set_ylabel( 'Debye temperature [K]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 310 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'pitzer.svg' )
    low = T < 40
    print( 'Pitzer et al. / Collocott and Collins (Table 1, interpolated) - 1:'
           + ' '.join( f' {t:g}K {100 * ( c / collocott_at( t ) - 1 ):+.0f}%'
                       for t, c in zip( T[low], cp[low], strict = True ) ) )
    print( 'Debye temperatures of the points of Pitzer et al.: ' + ' '.join(
        f'{t:g}K {x:.0f}' for t, x in zip( T, compare.debye_from_cv( T, cp ),
                                           strict = True ) if t < 60 ) )
    s0, se = pitzer_entropy()
    sp = compare.entropy_of_cp( T, cp )
    s15 = compare.entropy_of_cp( Tl, cpl )( 15.0 )
    TJ, cJ, SJ = compare.janaf( 'Ba-019', tmin = 100, tmax = 300 )
    Ts, cs = pitzer( 'pitzer1938_table4.csv' )
    t5 = { x['contribution'] : CAL * float( x['S_cal_per_K_mol'] )
           for x in rows( 'pitzer1938_table5.csv' ) }
    s_lo = t5['0-15 K (Debye extrapolation)']
    print( f'Pitzer et al.: S(298.1K) {3 * s0:.2f}({3 * se:.2f}) J/(K mol'
           f' BaF2); from their points (pchip in ln T) S(298.1)-S(15)'
           f' {3 * ( sp( 298.1 ) - sp( 15.0 ) ):.2f} (Table V'
           f' {t5["15-298.1 K (graphical)"]:.2f}); with S(15K) of Collocott'
           f' and Collins ({3 * s15:.4f}) in place of their {s_lo:.4f}:'
           f' {3 * s0 - s_lo + 3 * s15:.2f}' )
    for t in ( 100, 200 ):
        i = list( TJ ).index( t )
        j = list( Ts ).index( t )
        print( f'  NIST-JANAF / Pitzer (Table IV) - 1 at {t}K: Cp'
               f' {cJ[i] / ( 3 * cs[j] ) - 1:+.2%}' )
    i = list( TJ ).index( 298.15 )
    print( f'  NIST-JANAF S(298.15) {SJ[i]:.2f}, / Pitzer - 1'
           f' {SJ[i] / ( 3 * s0 ) - 1:+.2%}' )
    for lbl, d in pitzer_numbers().items():
        print( f'{lbl}: mean Cv/Cp-1 ' + ', '.join(
            f'{lo}-{hi}K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                pitzer_ranges, d['ranges'], strict = True ) )
               + f', S(298.15) / Pitzer - 1 {100 * d["s298"]:+.1f}%' )
        print( '  points: ' + ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, d['rows'],
                                                       strict = True )
            if t < 70 ) )

def measured_msd():
    # (label, T, {element: msd}) of the diffraction studies.
    out = []
    for lbl, ( T, B ) in ( ( 'Srinivasan 1982, X-ray powder', srinivasan() ),
                           ( 'Cooper 1968, neutron single crystal',
                             cooper() ) ):
        for i, t in enumerate( T ):
            out.append( ( compare.measured( lbl ) if i == 0 else None, t,
                          { e : B[e][i] / ( 8 * np.pi**2 )
                            for e in elements } ) )
    b = butt()
    out.append( ( compare.measured( 'Butt 1993, recommended' ), 293.0,
                  { e : b[e][0] for e in elements } ) )
    return out

def plot_msd():
    plt = plots.plt()
    T = np.linspace( 5, 1000, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in dyn() ]
    st = compare.styles( [ lb for lb, _ in dyn() ] )
    ts, bs = srinivasan()
    tc, bc = cooper()
    b = butt()
    for k, ( ax, e ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 1
        for ( lbl, _ ), m, s in zip( dyn(), msd, st, strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if last else None,
                     **s )
        ax.plot( ts, bs[e] / ( 8 * np.pi**2 ), 'ko', ms = 4, mfc = 'none',
                 label = compare.measured( 'Srinivasan 1982, X-ray powder' )
                 if last else None )
        ax.errorbar( tc, bc[e] / ( 8 * np.pi**2 ),
                     cooper( err = True )[1][e] / ( 8 * np.pi**2 ),
                     fmt = 'ks', ms = 4, label =
                     compare.measured( 'Cooper 1968, neutron single crystal' )
                     if last else None )
        ax.errorbar( [ 293 ], [ b[e][0] ], [ b[e][1] ], fmt = 'kd', ms = 5,
                     mfc = 'none', label = compare.measured(
                         'Butt 1993, recommended at 293K' ) if last
                     else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1000 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, ( T, B ) in ( ( 'Srinivasan 1982', ( ts, bs ) ),
                           ( 'Cooper 1968', ( tc, bc ) ) ):
        for i, t in enumerate( T ):
            print( f'{lbl} {t:g}K: ' + ', '.join(
                f'{e} {B[e][i] / ( 8 * np.pi**2 ):.5f} ' + ' '.join(
                    f'{v[e] / ( B[e][i] / ( 8 * np.pi**2 ) ) - 1:+.1%}'
                    for v in ( review.msd_at( f, t ) for _, f in dyn() ) )
                for e in elements ) + ' (NCrystal 4.4.6, proposed, Materials'
                   ' Project, shell model: calculated / measured - 1)' )
    print( 'Butt 1993 (293K): ' + ', '.join(
        f'{e} {b[e][0]:.5f}({1e5 * b[e][1]:.0f}) ' + ' '.join(
            f'{v[e] / b[e][0] - 1:+.1%}' for v in
            ( review.msd_at( f, 293 ) for _, f in dyn() ) )
        for e in elements ) )

def branches( key ):
    return results( key )['bands']

def plot_dispersion():
    # Branches of phonondb (with and without its Born charges), of the
    # Materials Project and of the shell model against the energies
    # measured by Hurrell and Minkiewicz (1970) and the sound velocities of
    # the elastic constants of Gerlich (1964). Printed: deviations.
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.0 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1.41, 0.87 ] )
    for key, lbl, st in (
            ( 'phonondb_nonac', compare.old( 'phonondb without Born charges' ),
              { 'color' : '0.6', 'lw' : 1.6 } ),
            ( 'phonondb', NEW, { 'color' : 'C3', 'lw' : 1 } ),
            ( 'mp', MP, { 'color' : 'C0', 'lw' : 0.8, 'ls' : '--' } ),
            ( 'shellmodel', SM, { 'color' : 'C2', 'lw' : 0.8, 'ls' : '-.' } ) ):
        b = branches( key )
        for ax, d in zip( axs, directions, strict = True ):
            xi = np.array( b[d]['xi'] )
            for k, y in enumerate( b[d]['branches'] ):
                ax.plot( xi, THz_meV * np.array( y ), **st,
                         label = lbl if k == 0 and d == directions[0]
                         else None )
    b = branches( 'phonondb' )
    for ax, d in zip( axs, directions, strict = True ):
        xi = np.array( b[d]['xi'] )
        q = xi * 2 * np.pi / a * np.linalg.norm( direction_vectors[d] ) * 1e10
        first = True
        for dd, _, _, combo, div in sound_waves:
            if dd != d:
                continue
            sel = xi <= 0.25
            ax.plot( xi[sel], 1e3 * 6.582119569e-16 * velocity( combo, div )
                     * q[sel], 'k:', lw = 1, label = compare.measured(
                         'sound velocities, Gerlich 1964 (RT)' )
                     if d == directions[0] and first else None )
            first = False
        h = [ x for x in hurrell() if x[0] == d ]
        ax.errorbar( [ x[1] for x in h ], [ x[3] for x in h ],
                     [ x[4] for x in h ], fmt = 'ko', ms = 3, mfc = 'none',
                     elinewidth = 0.6, label = compare.measured(
                         'Hurrell and Minkiewicz 1970 (RT)' )
                     if d == directions[0] else None )
        ax.set_title( d, loc = 'left' )
        ax.set_xlim( 0, xi[-1] )
        ax.set_xlabel( 'xi [rlu]' )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 48 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for key in ( 'phonondb', 'phonondb_nonac', 'mp', 'shellmodel' ):
        dev = branch_deviations( key )
        r = np.array( [ x[3] for x in dev ] )
        print( f'{key}: calculated - measured (nearest branch) rms '
               f'{np.sqrt( np.mean( r**2 ) ):.2f} meV, mean {r.mean():+.2f},'
               f' largest {r[np.argmax( abs( r ) )]:+.2f} meV, {len( r )}'
               ' points' )
        for d in directions:
            rd = np.array( [ x[3] for x in dev if x[0] == d ] )
            print( f'  {d}: rms {np.sqrt( np.mean( rd**2 ) ):.2f} meV' )
        print( '  sound velocities / Gerlich - 1: ' + ', '.join(
            f'{dd} {br} {100 * u:+.1f}%' for ( dd, br, *_ ), u in
            zip( sound_waves, sound_ratios( key ), strict = True ) ) )
        print( '  sound velocities / Gerlich at 0K - 1: ' + ', '.join(
            f'{dd} {br} {100 * u:+.1f}%' for ( dd, br, *_ ), u in
            zip( sound_waves, sound_ratios( key, elastic0() ),
                 strict = True ) ) )
        if 'max_second_difference' in branches( key )[directions[0]]:
            print( '  largest second difference of the branches ' + ', '.join(
                f'{d} {branches( key )[d]["max_second_difference"]} THz'
                for d in directions ) )
    for d, br, _, combo, div in sound_waves:
        print( f'{d} {br}: Gerlich (RT) {velocity( combo, div ):.0f} m/s,'
               f' at 0K {velocity( combo, div, elastic0() ):.0f} m/s' )
    g0 = gerlich()[1]
    print( 'Debye temperature of the elastic constants of Gerlich (density of'
           f' the cell): at 0K {debye_elastic( elastic0() ):.1f} K (Gerlich'
           f' {g0["Debye temperature at 0 K from the elastic constants"]:g} K),'
           f' at room temperature {debye_elastic( elastic() ):.1f} K' )
    g = results( 'phonondb' )['gamma']
    print( 'phonondb at Gamma (meV): ' + ', '.join(
        f'{k} {THz_meV * v:.2f}' for k, v in g['modes'] if v > 0 )
           + f', LO [100] {THz_meV * g["lo_100"][0]:.2f}' )
    s = results( 'shellmodel' )['gamma']
    print( 'shell model at Gamma (meV): ' + ', '.join(
        f'{k} {THz_meV * v:.2f}' for k, v in s.items() ) )

def xs_ratio( f, E ):
    # Total cross section (b per BaF2) of a data file at 293.15K at the
    # energies E (eV).
    m = NC.load( f'{f};temp=293.15K' )
    return np.array( [ 3 * ( m.scatter.xsect( ekin = e )
                             + m.absorption.xsect( ekin = e ) ) for e in E ] )

def ne_term():
    # Neutron-electron scattering left out by NCrystal, relative to the
    # total cross section of BaF2 at 132eV, where the form factors are small
    # (docs/sources.md): sum of 4 pi b^2 2 Z |b_ne| / b over the atoms.
    b_ne = 1.32e-3
    m = NC.load( f'{out( fn )};temp=293.15K' )
    d = sum( n * 4 * np.pi * b**2 / 100 * 2 * Z * b_ne / b for n, b, Z in
             ( ( 1, NC.atomDB( 'Ba' ).coherentScatLenFM(), 56 ),
               ( 2, NC.atomDB( 'F' ).coherentScatLenFM(), 9 ) ) )
    return d / ( 3 * ( m.scatter.xsect( ekin = 132.0 )
                       + m.absorption.xsect( ekin = 132.0 ) ) )

def absorbed( E ):
    # Fraction of the total cross section of the proposed file at 293.15K
    # at E (eV) from absorption.
    m = NC.load( f'{out( fn )};temp=293.15K' )
    a = m.absorption.xsect( ekin = E )
    return a / ( a + m.scatter.xsect( ekin = E ) )

def plot_xs():
    review.plot_xs( [ ( 'file of NCrystal 4.4.6', inp( fn ), '-' ),
                      ( 'proposed', out( fn ), '--' ) ], ( 20, 293.15 ),
                    wl = np.linspace( 0.3, 9.0, 436 ) )
    # Against Koester et al. (1985), per BaF2, from 0.1meV to 200eV.
    plt = plots.plt()
    E = np.geomspace( 1e-4, 200, 400 )
    Ek, sk, ek = koester()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( E, xs_ratio( f, E ), label = lbl, **st )
        axs[1].plot( Ek, 100 * ( xs_ratio( f, Ek ) / sk - 1 ), marker = 'o',
                     ms = 3, **{ **st, 'ls' : 'none' } )
        print( f'{lbl}: total cross section at 293.15K / Koester - 1: '
               + ', '.join( f'{e:g}eV {100 * ( x / s - 1 ):+.2f}%'
                            for e, x, s in zip( Ek, xs_ratio( f, Ek ), sk,
                                                strict = True ) ) )
    axs[0].errorbar( Ek, sk, ek, fmt = 'ko', ms = 4, mfc = 'none',
                     label = compare.measured( 'Koester 1985 (BaF2 single '
                                               'crystals, RT)' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn/BaF2]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].errorbar( Ek, 0 * Ek, 100 * ek / sk, fmt = 'k_', ms = 6 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'calculated / measured - 1 [%]' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( E[0], E[-1] )
    plots.save( fig, 'xs_koester.svg' )
    print( f'Neutron-electron scattering at 132eV: +{100 * ne_term():.2f}% of'
           ' the total cross section. Absorbed fraction at 0.57meV: '
           f'{absorbed( 0.57e-3 ):.1%}' )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6', inp( fn ) ), *dyn() ], elements )
    review.phonopy_summary( [ 'phonondb', 'mp' ] )
    for key in ( 'phonondb', 'mp', 'phonondb_nonac', 'shellmodel' ):
        ph = results( key )
        print( f'{key}: cell {ph.get( "cell", a ):.5f} Aa, Debye temperature'
               f' at 0K {ph["debye0"]} K, Gamma {ph["gamma"]}' )
    ms = results( 'phonondb' )['msd_meshes']
    print( f'phonondb msd at 293K against the mesh: {ms}' )
    sm = results( 'shellmodel' )['msd']
    i = sm['temperatures'].index( 300 )
    print( f'shell model (mesh {results( "shellmodel" )["mesh"]}^3) msd at'
           f' 300K: Ba {sm["Ba"][i]:.5f}, F {sm["F"][i]:.5f} Aa^2' )
    for T in ( 293.15, 20 ):
        wl = np.linspace( 0.5, 9.0, 851 )
        x, y = ( compare.total_xs( NC.load( f'{f};temp={T}K;bragg=0' ), wl )
                 for f in ( inp( fn ), out( fn ) ) )
        lo = wl > 7.2
        print( f'{T:g}K, without Bragg scattering: proposed / NCrystal 4.4.6'
               f' - 1 from 0.5 to 7.2Aa {np.mean( y[~lo] / x[~lo] - 1 ):+.2%}'
               f', beyond 7.2Aa {np.mean( y[lo] / x[lo] - 1 ):+.2%}' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

janaf_ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
              ' Thermochemical Tables, Fourth Edition, table Ba-019 (barium'
              ' fluoride)', 'publication' : 'Journal of Physical and Chemical'
              ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
              'doi' : '10.18434/T42S31' }
srinivasan_ref = ref( [ 'R.Srinivasan', 'K.S.Girirajan' ], 'Temperature'
                      ' variation of the Debye-Waller factors of Ba++ and F-'
                      ' ions in BaF2 powder by x-ray diffraction', 'Pramana'
                      ' 19 (1982) 203-213', 1982, '10.1007/BF02875462' )
cooper_ref = ref( [ 'M.J.Cooper', 'K.D.Rouse', 'B.T.M.Willis' ], 'Neutron'
                  ' diffraction studies of anharmonic temperature factors in'
                  ' BaF2', 'Acta Crystallographica A24 (1968) 484-493', 1968,
                  '10.1107/S0567739468001087' )
butt_ref = ref( [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation of'
                ' temperature factors of cubic compounds', 'Acta'
                ' Crystallographica A49 (1993) 171-174', 1993,
                '10.1107/S0108767392006974' )
hurrell_ref = ref( [ 'J.P.Hurrell', 'V.J.Minkiewicz' ], 'The crystal'
                   ' dynamics of barium fluoride', 'Solid State'
                   ' Communications 8 (1970) 463-466', 1970,
                   '10.1016/0038-1098(67)90140-8' )
koester_ref = ref( [ 'L.Koester', 'K.Knopf', 'W.Waschkowski' ], 'Neutron'
                   ' scattering lengths and cross sections of the barium'
                   ' isotopes', 'Zeitschrift fuer Physik A 322 (1985)'
                   ' 105-113', 1985, '10.1007/BF01412022' )
togo_ref = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
mp_url = 'https://www.materialsproject.org/materials/mp-1029'
mp_ref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/'
                 '6b7104fb-a7cb-45e1-8654-6833b0cc6a8f' )
branch_text = (
    ' along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and (xi,xi,xi)'
    ' (Gamma-L) in units of 2 pi/a of the cubic cell, xi in steps of 0.01,'
    ' one series per branch, followed through crossings' )

def export_thermo():
    T, cp, S = compare.janaf( 'Ba-019', tmin = 100, tmax = 1200 )
    compare.export_literature(
        'janaf_ba019_baf2', janaf_ref,
        'Heat capacity Cp of crystalline BaF2 per mol of BaF2, from 100 to'
        ' 1200 K, from table Ba-019 of NIST-JANAF (an evaluation, so shown as'
        ' calculated). Below 298 K it rests on the calorimetry of Pitzer,'
        ' Smith and Latimer (1938, 14 to 300 K), above on drop calorimetry'
        ' from 757 K. The transition at 1240 K is left out.',
        'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_ba019_baf2_entropy', janaf_ref,
        'Entropy of crystalline BaF2 per mol of BaF2, from 100 to 1200 K, from'
        ' table Ba-019 of NIST-JANAF (an evaluation, so shown as calculated,'
        ' 96.40(42) J/(K mol) at 298.15 K). The transition at 1240 K is left'
        ' out.', 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

collocott_ref = ref( [ 'S.J.Collocott', 'J.G.Collins' ], 'Low-temperature'
                     ' heat capacity of alkaline-earth fluorides: SrF2, BaF2',
                     'Journal of Physics C: Solid State Physics 16 (1983)'
                     ' 6179-6184', 1983, '10.1088/0022-3719/16/32/010' )

pitzer_ref = ref( [ 'K.S.Pitzer', 'W.V.Smith', 'W.M.Latimer' ], 'The heat'
                  ' capacity and entropy of barium fluoride, cesium'
                  ' perchlorate and lead phosphate', 'Journal of the American'
                  ' Chemical Society 60 (1938) 1826-1828', 1938,
                  '10.1021/ja01275a032' )

def export_lowtemp():
    T, cp = pitzer()
    compare.export_literature(
        'pitzer1938_baf2', pitzer_ref,
        'Heat capacity Cp of BaF2 per mol of BaF2, all 60 points measured by'
        f' calorimetry from {T[0]:g} to {T[-1]:g} K (Table I of the'
        ' publication), in defined calories of 4.1833 international joules'
        ' (the unit of 4.1840 J), converted with 4.1840 J. Sample: 242.88 g'
        ' of crystalline powder made from the melt, Ba 99.7(5)% of'
        ' theoretical. No uncertainty of Cp is printed.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : ( 3 * cp ).round( 4 ).tolist() } ] )
    T, cp = collocott()
    compare.export_literature(
        'collocott1983_baf2', collocott_ref,
        'Heat capacity Cp of BaF2 per mol of BaF2, smoothed values at rounded'
        ' temperatures from 2 to 40 K (Table 1 of the publication), from a'
        ' seven-term polynomial fitted to measurements from 1.7 to 40 K'
        ' (adiabatic heat pulse calorimetry of optical quality single'
        ' crystals, rms deviation 1.27% from the polynomial, overall'
        ' inaccuracy less than 0.5%). The measured points are only shown in'
        ' figures, up to 20 K.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : ( 3 * cp ).round( 6 ).tolist() } ] )

def export_msd():
    ts, bs = srinivasan()
    tc, bc = cooper()
    _, ec = cooper( err = True )
    b = butt()
    for el in elements:
        name = { 'Ba' : 'Ba++', 'F' : 'F-' }[el]
        compare.export_literature(
            f'srinivasan1982_baf2_{el.lower()}', srinivasan_ref,
            f'Debye-Waller factor B of {name} in BaF2 from X-ray powder'
            ' diffraction (Cu Ka) at 78 to 298 K, from Table 1 of the'
            ' publication, the values corrected for thermal diffuse'
            ' scattering.', 'debye_waller_b',
            [ { 'temperatures_K' : ts.tolist(),
                'b_AA2' : bs[el].tolist() } ] )
        compare.export_literature(
            f'cooper1968_baf2_{el.lower()}', cooper_ref,
            f'Debye-Waller factor B of {name} in BaF2 from neutron diffraction'
            ' on a single crystal at 20 to 596 C (293 to 869 K), refined with'
            ' anharmonic temperature factors and corrected for thermal'
            ' diffuse scattering (B = 8 pi^2 kB T / alpha, the harmonic part),'
            ' with the estimated standard deviations, Table 8 of the'
            ' publication.', 'debye_waller_b',
            [ { 'temperatures_K' : tc.round( 2 ).tolist(),
                'b_AA2' : bc[el].tolist(),
                'b_err_AA2' : ec[el].tolist() } ] )
        compare.export_literature(
            f'butt1993_baf2_{el.lower()}', butt_ref,
            f'Recommended temperature factor B of {el} in BaF2 at room'
            ' temperature (293 K), Table 1 of the publication: a weighted mean'
            ' of neutron and X-ray diffraction studies (Cooper, Rouse and'
            ' Willis 1968, Beg et al. 1974, Srinivasan and Girirajan 1982).',
            'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ],
                'b_AA2' : [ round( 8 * np.pi**2 * b[el][0], 2 ) ],
                'b_err_AA2' : [ round( 8 * np.pi**2 * b[el][1], 2 ) ] } ] )

def export_xs():
    E, s, e = koester()
    compare.export_literature(
        'koester1985_baf2', koester_ref,
        'Total cross sections of BaF2 single crystals per BaF2 at room'
        ' temperature (taken as 293 K), from transmission: at 0.57 meV'
        ' 9.24(7) b, as given in the text (p. 109), and at 1.26, 5.19, 18.8'
        ' and 132 eV the cross sections per Ba atom of Table 4 (row 1) plus'
        ' the 7.28 b per F2 subtracted for them.', 'total_xs',
        [ { 'temperature_K' : 293.0, 'energy_eV' : E.tolist(),
            'xs_barn' : s.tolist(), 'xs_err_barn' : e.tolist() } ] )

def export_dispersion():
    h = hurrell()
    series = []
    for d in directions:
        for br in dict.fromkeys( x[2] for x in h if x[0] == d ):
            p = [ x for x in h if x[0] == d and x[2] == br ]
            s = { 'temperature_K' : 293.0, 'direction' : d }
            if br:
                s['branch'] = br
            s.update( { 'xi' : [ x[1] for x in p ],
                        'energy_meV' : [ x[3] for x in p ] } )
            if not any( np.isnan( x[4] ) for x in p ):
                s['energy_err_meV'] = [ x[4] for x in p ]
            series.append( s )
    compare.export_literature(
        'hurrell1970_baf2', hurrell_ref,
        'Phonon energies of BaF2 at room temperature (taken as 293 K) from'
        ' coherent inelastic neutron scattering on a single crystal (triple'
        ' axis spectrometer), Table 1 of the publication, along (0,0,xi),'
        ' (xi,xi,0) and (xi,xi,xi), in units of 2 pi/a, one series per'
        ' branch with the labels of the table (O for the optic branches,'
        ' printed with a glyph like a zero).', 'dispersion', series )
    c11, c44, c12 = elastic()
    compare.export_literature(
        'hurrell1970_baf2_sound', hurrell_ref,
        'Sound velocities of BaF2 at room temperature from the elastic'
        ' constants of D. Gerlich, Phys. Rev. 135 (1964) A1331, as listed in'
        f' Table 3 of the publication (c11, c44, c12 = {c11:g}, {c44:g},'
        f' {c12:g} GPa), as v = sqrt(C/rho) with the density of the cell'
        f' a = {a} Aa ({rho:.3f} g/cm^3), along [100], [110] and [111], one'
        ' series per wave, with the polarisation of the transverse waves'
        ' along [110] in its label.', 'sound_velocity',
        [ { 'temperature_K' : 293.0, 'direction' : d, 'branch' : br,
            'velocity_m_per_s' : round( velocity( combo, div ) ),
            'method' : 'elastic constants' }
          for d, br, _, combo, div in sound_waves ] )
    b = branches( 'phonondb' )
    compare.export_literature(
        'togo_phonondb_mp1029_baf2', togo_ref,
        'Phonon branches of BaF2 calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-1029, {phonondb_url}, the same'
        ' calculation as the phonon spectra of BaF2_sg225_BariumFluoride.ncmat,'
        + branch_text + ' by the overlap of the eigenvectors at neighbouring'
        ' wave vectors.', 'dispersion',
        [ { 'direction' : d, 'xi' : b[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in b[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0', stated_at = phonondb_url )
    bn = branches( 'phonondb_nonac' )
    compare.export_literature(
        'togo_phonondb_mp1029_baf2_nonac', togo_ref,
        'Phonon branches of BaF2 calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol), entry mp-1029,'
        f' {phonondb_url}, without the non-analytic term of its Born'
        ' charges (no splitting of the longitudinal and transverse optic'
        ' modes, and wrong acoustic branches near Gamma),' + branch_text
        + ' by the overlap of the eigenvectors at neighbouring wave vectors.',
        'dispersion',
        [ { 'direction' : d, 'xi' : bn[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in bn[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0', stated_at = phonondb_url )
    bm = branches( 'mp' )
    compare.export_literature(
        'materialsproject_mp1029_baf2', mp_ref,
        'Phonon branches of BaF2 calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        ' term from its Born charges),'
        f' entry mp-1029, {mp_url}, the same calculation as the phonon'
        ' spectra of BaF2_sg225_BariumFluoride_mp.ncmat,' + branch_text
        + ' by the overlap of the eigenvectors at neighbouring wave vectors.',
        'dispersion',
        [ { 'direction' : d, 'xi' : bm[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in bm[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )
    bs = branches( 'shellmodel' )
    compare.export_literature(
        'hurrell1970_baf2_shellmodel', hurrell_ref,
        'Phonon branches of BaF2 calculated with the shell model of the'
        ' publication (parameters of its Table 2, fitted to the measured'
        ' branches), the same calculation as the phonon spectra of'
        ' BaF2_sg225_BariumFluoride_shellmodel.ncmat,' + branch_text
        + ' by the best overlap of the eigenvectors at neighbouring wave'
        ' vectors.', 'dispersion',
        [ { 'direction' : d, 'xi' : bs[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in bs[d]['branches'] ],
        calculated = True )

validation = """\
# Validation of BaF2_sg225_BariumFluoride.ncmat against the heat capacity
# and entropy of NIST-JANAF, the heat capacity measured below 40 K, the
# displacements of Ba and F from
# diffraction, the phonon branches measured by inelastic neutron
# scattering, the sound velocities of the elastic constants and the total
# cross sections measured by Koester et al.

[[datafile]]
file = "BaF2_sg225_BariumFluoride_mp.ncmat"
label = "Materials Project (pheasy)"
reason = "{reason_mp}"
extra = true

[[datafile]]
file = "BaF2_sg225_BariumFluoride_shellmodel.ncmat"
label = "shell model (Hurrell and Minkiewicz 1970)"
reason = "{reason_sm}"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{c_cp}"
xmin = 5
xmax = 200

[[plot.data]]
literature = "janaf_ba019_baf2"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "pitzer1938_baf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity below 40 K"
cfg = [""]
comment = "{c_lt}"
xmin = 2
xmax = 40

[[plot.data]]
literature = "collocott1983_baf2"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "pitzer1938_baf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "{c_s}"
xmin = 100
xmax = 300

[[plot.data]]
literature = "janaf_ba019_baf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Ba"
cfg = [""]
comment = "{c_ba}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "srinivasan1982_baf2_ba"
element = "Ba"

[[plot.data]]
literature = "cooper1968_baf2_ba"
element = "Ba"

[[plot.data]]
literature = "butt1993_baf2_ba"
element = "Ba"
extra = true

[[plot]]
kind = "msd"
title = "displacements of F"
cfg = [""]
comment = "{c_f}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "srinivasan1982_baf2_f"
element = "F"

[[plot.data]]
literature = "cooper1968_baf2_f"
element = "F"

[[plot.data]]
literature = "butt1993_baf2_f"
element = "F"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of BaF2 was found."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "{c_disp}"

[[plot.data]]
literature = "hurrell1970_baf2"

[[plot.data]]
literature = "hurrell1970_baf2_sound"

[[plot.data]]
literature = "togo_phonondb_mp1029_baf2"
line = true
line_reason = "{line_reason}"
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp1029_baf2_nonac"
line = true
line_reason = "{line_reason_nonac}"
extra = true

[[plot.data]]
literature = "materialsproject_mp1029_baf2"
line = true
line_reason = "{line_reason_mp}"
vdos_of_datafile = "BaF2_sg225_BariumFluoride_mp.ncmat"

[[plot.data]]
literature = "hurrell1970_baf2_shellmodel"
line = true
line_reason = "{line_reason_sm}"
vdos_of_datafile = "BaF2_sg225_BariumFluoride_shellmodel.ncmat"

[[plot]]
kind = "total_xs"
title = "total cross section"
cfg = [""]
comment = "{c_xs}"
xmin = 1e-4
xmax = 200

[[plot.data]]
literature = "koester1985_baf2"
divide_by = 3
"""

def pc( x, digits = 0 ):
    return f'{100 * x:+.{digits}f}%'

def numbers():
    # The numbers of the comments of the validation plots, per candidate.
    T, cp, S = compare.janaf( 'Ba-019', tmin = 100, tmax = 1200 )
    ts, bs = srinivasan()
    tc, bc = cooper()
    Ek, sk, _ = koester()
    n = {}
    for key, ( _, f ) in zip( ( 'old', 'new', 'mp', 'sm' ), dyn(),
                              strict = True ):
        cv = 3 * compare.cv_file( f, T )
        s = 3 * compare.entropy_file( f, T )
        n[key] = {
            'cv' : dict( zip( T, cv / cp - 1, strict = True ) ),
            's' : dict( zip( T, s / S - 1, strict = True ) ),
            's15' : 3 * compare.entropy_file( f, [ 15.0 ] )[0] / 0.37656 - 1,
            'sri' : { e : [ review.msd_at( f, t )[e] * 8 * np.pi**2 / b - 1
                            for t, b in zip( ts, bs[e], strict = True ) ]
                      for e in elements },
            'coo' : { e : [ review.msd_at( f, t )[e] * 8 * np.pi**2 / b - 1
                            for t, b in zip( tc, bc[e], strict = True ) ]
                      for e in elements },
            'msd293' : review.msd_at( f, 293 ),
            'xs' : xs_ratio( f, Ek ) / sk - 1 }
    return n

def comments():
    n = numbers()
    p, q, w = n['new'], n['mp'], n['sm']
    ph, mp, sm = results( 'phonondb' ), results( 'mp' ), results(
        'shellmodel' )
    b = butt()
    _, bs = srinivasan()
    tc, bc = cooper()
    _, ec = cooper( err = True )
    _, sk, ek = koester()
    rms = { k : float( np.sqrt( np.mean( [ x[3]**2 for x in
                                           branch_deviations( k ) ] ) ) )
            for k in ( *keys, 'phonondb_nonac' ) }
    ds = { k : sound_ratios( k ) for k in ( *keys, 'phonondb_nonac' ) }
    lt = lowtemp_numbers()
    Tl, cpl = collocott()
    s15 = 3 * compare.entropy_of_cp( Tl, cpl )( 15.0 )
    th = collocott_debye()
    dk = dandekar()
    pn = pitzer_numbers()
    s0, se = pitzer_entropy()
    T14, _ = pitzer()
    d0 = { k : sound_ratios( k, elastic0() ) for k in keys }

    def prng( lbl ):
        return ( f'{pc( pn[lbl]["ranges"][1], 1 )} and'
                 f' {pc( pn[lbl]["ranges"][2], 1 )}' )

    def lrng( lbl ):
        return ', '.join( pc( x, 1 ) for x in lt[lbl]['ranges'] )

    def rng( x, digits = 0 ):
        return f'{pc( min( x ), digits )} to {pc( max( x ), digits )}'

    spread200 = 100 * ( max( r['cv'][200.0] for r in ( p, q, w ) )
                        - min( r['cv'][200.0] for r in ( p, q, w ) ) )

    def thermo( r ):
        return ( f'heat capacity {pc( r["cv"][100.0], 1 )} from NIST-JANAF at'
                 f' 100 K, entropy {pc( r["s"][298.15], 1 )} at 298 K' )
    reason_mp = (
        'VDOS from the force constants of the Materials Project (mp-1029,'
        f' pheasy, with its Born charges, a = {mp["cell"]:.3f} Aa): '
        + thermo( q ) + f' (BaF2_sg225_BariumFluoride.ncmat'
        f' {pc( p["cv"][100.0], 1 )} and {pc( p["s"][298.15], 1 )}),'
        ' displacements at 293 K'
        f' {pc( q["msd293"]["Ba"] / b["Ba"][0] - 1, 1 )} (Ba) and'
        f' {pc( q["msd293"]["F"] / b["F"][0] - 1, 1 )} (F) from the'
        ' recommended values of Butt et al. 1993'
        f' (BaF2_sg225_BariumFluoride.ncmat'
        f' {pc( p["msd293"]["Ba"] / b["Ba"][0] - 1, 1 )} and'
        f' {pc( p["msd293"]["F"] / b["F"][0] - 1, 1 )}). Its branches are'
        f' {rms["mp"]:.2f} meV (rms) from the measured ones'
        f' (BaF2_sg225_BariumFluoride.ncmat {rms["phonondb"]:.2f} meV), its'
        ' transverse sound velocities'
        f' {rng( [ ds["mp"][i] for i in ( 1, 3, 4, 6 ) ] )} from those of the'
        ' elastic constants.' )
    reason_sm = (
        'VDOS from the shell model fitted by Hurrell and Minkiewicz (1970) to'
        ' their measured phonon branches (parameters of their Table 2,'
        f' {sm["mesh"]}^3 mesh): ' + thermo( w )
        + ', displacements at 293 K'
        f' {pc( w["msd293"]["Ba"] / b["Ba"][0] - 1, 1 )} (Ba) and'
        f' {pc( w["msd293"]["F"] / b["F"][0] - 1, 1 )} (F) from the'
        ' recommended values of Butt et al. 1993. Its branches are'
        f' {rms["shellmodel"]:.1f} meV (rms) from the measured ones, with'
        ' the longitudinal optical branch too low near the zone centre.' )
    c_cp = (
        'Heat capacity of NIST-JANAF, below 298 K from the calorimetry of'
        f' Pitzer, Smith and Latimer (1938), whose {len( T14 )} points from'
        f' {T14[0]:g} to {T14[-1]:g} K are also shown (no uncertainty'
        ' printed). On average from 20 to 40 and from 40 to 100 K the'
        f' harmonic Cv of BaF2_sg225_BariumFluoride.ncmat is {prng( NEW )}'
        f' from their Cp, that of the Materials Project {prng( MP )} and of'
        f' the shell model {prng( SM )}: all are too soft below 40 K.'
        ' BaF2_sg225_BariumFluoride.ncmat is'
        f' {pc( p["cv"][100.0], 1 )} from NIST-JANAF at 100 K and'
        f' {pc( p["cv"][200.0], 1 )} at 200 K, the curves of the Materials'
        f' Project {pc( q["cv"][100.0], 1 )} and {pc( q["cv"][200.0], 1 )},'
        f' those of the shell model {pc( w["cv"][100.0], 1 )} and'
        f' {pc( w["cv"][200.0], 1 )}. The plot ends at 200 K: beyond, the'
        f' candidates differ by less than {spread200:.1f}%, while thermal'
        ' expansion makes the measured Cp exceed the harmonic Cv by more'
        ' (about 2.5% at 298 K, an estimate).' )
    c_s = (
        'Entropy of NIST-JANAF (an evaluation, 96.40(42) J/(K mol BaF2) at'
        ' 298.15 K). BaF2_sg225_BariumFluoride.ncmat is'
        f' {pc( p["s"][100.0], 1 )} from it at 100 K and'
        f' {pc( p["s"][298.15], 1 )} at 298 K, the curves of the Materials'
        f' Project {pc( q["s"][100.0], 1 )} and {pc( q["s"][298.15], 1 )},'
        f' those of the shell model {pc( w["s"][100.0], 1 )} and'
        f' {pc( w["s"][298.15], 1 )}. Pitzer, Smith and Latimer (1938) give'
        f' {3 * s0:.2f}({3 * se:.2f}) J/(K mol) at 298.1 K, from which'
        f' BaF2_sg225_BariumFluoride.ncmat is {pc( pn[NEW]["s298"], 1 )}.'
        ' At 15 K NIST-JANAF gives 0.09 cal/(K mol), one digit, the Debye'
        ' extrapolation of Pitzer, Smith and Latimer below 15 K,'
        f' {100 * ( 0.37656 / s15 - 1 ):.0f}% above the entropy'
        ' of the heat capacity measured by Collocott and Collins (1983) from'
        ' 1.7 K, from which BaF2_sg225_BariumFluoride.ncmat is'
        f' {pc( lt[NEW]["s"][15], 1 )}. Towards room temperature the measured'
        ' entropy also holds thermal expansion and anharmonicity, which the'
        ' harmonic curves lack, so the plot ends at 300 K.' )

    c_lt = (
        'Collocott and Collins 1983 (adiabatic heat pulse calorimetry of'
        ' single crystals from 1.7 to 40 K, smoothed values of their Table 1,'
        ' overall inaccuracy below 0.5%). Their Debye temperature at 0 K is'
        f' {th["calorimetric"][0]:.1f}({th["calorimetric"][1]:.1f}) K, and'
        ' Dandekar et al. 1982 (3 to 25 K) found'
        f' {dk["Theta_D(0) from C/T^3"]:.0f} K. The curves of'
        ' BaF2_sg225_BariumFluoride.ncmat, as NCrystal extends them below'
        f' their first point (as E^2), give {lt[NEW]["theta0"]:.1f} K, the'
        f' sound velocities of the same calculation {ph["debye0"]:.1f} K (at'
        ' 2 meV, the first point, the curves are'
        f' {100 * ( ( ph["debye0"] / lt[NEW]["theta0"] )**3 - 1 ):.0f}%'
        ' above its E^2 law), those of the'
        f' Materials Project {lt[MP]["theta0"]:.0f} K and of the shell model'
        f' {lt[SM]["theta0"]:.0f} K. On average from 2 to 5, 5 to 10, 10 to 20'
        ' and 20 to 25 K the harmonic Cv of BaF2_sg225_BariumFluoride.ncmat'
        f' is {lrng( NEW )} from Cp, that of the Materials Project'
        f' {lrng( MP )} and of the shell model {lrng( SM )}. Cp - Cv is'
        ' negligible here, so a Cv above Cp means'
        ' too many low energy modes, and a Cv below Cp too few. Beyond 25 K'
        ' the smoothed values are not smooth (their Debye temperature rises'
        ' from 270 K at 25 K to 295 K at 35 K and falls back to 287 K at 40'
        ' K), and all curves swing from +14 to +20% at 30 K to -6 to -8% at 40'
        ' K: the rows from 30 to 40 K test none of them. The points of'
        ' Pitzer, Smith and Latimer 1938 (shown) have a smoothly rising'
        ' Debye temperature there and are 6 to 12% above the smoothed values'
        ' from 27.7 to 34.7 K, and 30% above them at 13.79 K, their lowest'
        ' point. The elastic constants of Gerlich (1964) extrapolated to 0 K'
        f' give a Debye temperature of {debye_elastic( elastic0() ):.0f} K.'
        )

    def c_msd( el ):
        i = len( tc ) - 1
        return (
            'X-ray powder diffraction at 78 to 298 K (Srinivasan and'
            f' Girirajan 1982, B = {bs[el][0]:.2f} to {bs[el][-1]:.2f} Aa^2)'
            ' and neutron diffraction on a single crystal at 20 to 596 C'
            f' (Cooper, Rouse and Willis 1968, B = {bc[el][0]:.3f}'
            f'({1e3 * ec[el][0]:.0f}) to {bc[el][i]:.3f}({1e3 * ec[el][i]:.0f})'
            ' Aa^2). BaF2_sg225_BariumFluoride.ncmat is'
            f' {rng( p["sri"][el], 1 )} from the X-ray values and'
            f' {pc( p["coo"][el][0], 1 )} from the neutron value at 293 K,'
            f' {pc( p["coo"][el][i], 1 )} at {tc[i]:.0f} K, where thermal'
            ' expansion'
            ' and anharmonicity add to the measured displacements. At 293 K it'
            f' is {pc( p["msd293"][el] / b[el][0] - 1, 1 )} from the'
            ' recommended'
            f' value of Butt et al. (1993), B = {8 * np.pi**2 * b[el][0]:.2f}'
            f'({100 * 8 * np.pi**2 * b[el][1]:.0f}) Aa^2. The curves of the'
            f' Materials Project are {rng( q["sri"][el], 1 )} and'
            f' {pc( q["coo"][el][0], 1 )} from them, those of the shell model'
            f' {rng( w["sri"][el], 1 )} and {pc( w["coo"][el][0], 1 )}.' )
    c_disp = (
        'Phonon energies at room temperature from inelastic neutron'
        ' scattering on a single crystal (Hurrell and Minkiewicz 1970) and'
        ' sound velocities from the elastic constants of Gerlich (1964) at'
        ' room temperature, against the branches of phonondb (PBEsol, with'
        f' Born charges, a = {ph["cell"]:.3f} Aa), from which the phonon'
        ' spectra of BaF2_sg225_BariumFluoride.ncmat come, of the Materials'
        f' Project (a = {mp["cell"]:.3f} Aa, with Born charges) and of the'
        ' shell model fitted to the measured energies by Hurrell and'
        ' Minkiewicz.'
        ' Also shown: the branches of phonondb without its Born charges'
        ' (no splitting of the longitudinal and transverse optic modes).'
        f' With the nearest branch, phonondb is {rms["phonondb"]:.2f} meV'
        f' (rms) from the measured energies, without its Born charges'
        f' {rms["phonondb_nonac"]:.2f} meV (sound velocities'
        f' {rng( ds["phonondb_nonac"], 0 )} from those of the elastic'
        f' constants), the Materials Project {rms["mp"]:.2f} meV and the'
        f' shell model {rms["shellmodel"]:.2f} meV. The sound velocities of'
        ' phonondb are'
        f' {rng( ds["phonondb"], 1 )} from those of the elastic constants,'
        f' those of the Materials Project {rng( ds["mp"], 1 )} and those of'
        f' the shell model {rng( ds["shellmodel"], 1 )}. Against the'
        ' constants Gerlich extrapolated to 0 K (c11 and c12 10 and 12%'
        ' higher, c44 the same), the right comparison for calculations'
        ' without thermal motion of the lattice, they are'
        f' {rng( d0["phonondb"], 1 )}, {rng( d0["mp"], 1 )} and'
        f' {rng( d0["shellmodel"], 1 )}.' )
    xs = list( p['xs'] )
    c_xs = (
        'Total cross sections of BaF2 single crystals measured by Koester,'
        f' Knopf and Waschkowski (1985): {sk[0]:g}({100 * ek[0]:.0f}) b per'
        f' BaF2 at 0.57 meV, where absorption gives {absorbed( 0.57e-3 ):.0%}'
        ' of it, and'
        f' {sk[1]:g} to {sk[-1]:g} b at 1.26 to 132 eV (the values of Ba they'
        ' derived plus the 7.28 b per F2 they subtracted).'
        f' BaF2_sg225_BariumFluoride.ncmat is {pc( xs[0], 1 )} from them at'
        f' 0.57 meV and {pc( min( xs[1:] ), 1 )} to {pc( max( xs[1:] ), 1 )}'
        ' at 1.26 to 132 eV. Measured cross sections at these energies also'
        ' hold the scattering of neutrons by the electrons of the atoms,'
        f' about +{100 * ne_term():.1f}% for BaF2 where the atomic form'
        ' factors are small, which NCrystal leaves out.' )

    def line_reason( key, extra = '' ):
        dmax = max( branches( key )[d]['max_second_difference']
                    for d in directions )
        return ( 'Branches at steps of 0.01 in xi, followed through crossings'
                 f' by eigenvector overlap{extra}: the largest second'
                 f' difference along a branch is {dmax:.3f} THz, and the'
                 ' curves were checked by eye.' )
    return { 'reason_mp' : reason_mp, 'reason_sm' : reason_sm,
             'c_cp' : c_cp, 'c_s' : c_s, 'c_lt' : c_lt, 'c_ba' : c_msd( 'Ba' ),
             'c_f' : c_msd( 'F' ), 'c_disp' : c_disp, 'c_xs' : c_xs,
             'line_reason' : line_reason( 'phonondb', ' (phonopy)' ),
             'line_reason_nonac' : line_reason( 'phonondb_nonac',
                                                ' (phonopy)' ),
             'line_reason_mp' : line_reason( 'mp', ' (phonopy)' ),
             'line_reason_sm' : line_reason( 'shellmodel' ) }

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the curves of the alternatives.
    compare.export_validation( fn, validation.format( **comments() ) )
    compare.export_datafile( fn_mp )
    compare.export_datafile( fn_sm )
    export_thermo()
    export_lowtemp()
    export_msd()
    export_xs()
    export_dispersion()

def main():
    structures()
    plot_vdos()
    plot_thermo()
    plot_lowtemp()
    plot_pitzer()
    plot_msd()
    plot_dispersion()
    plot_xs()
    summary()
    datalib()

if __name__ == '__main__':
    main()
