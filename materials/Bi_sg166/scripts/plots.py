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

# Plots for the README: VDOS of the candidates (proposed: the curve of
# Keinert et al. 1992 with the Debye limit of the measured heat capacity
# below 2.1meV; the curve of Keinert et al. alone, a Debye model fitted to
# the displacements of Wei et al. 2019, and the force constant models of
# Smith 1967), their heat capacity against Cetas et al. 1969 and Anderson
# 1930, msd and uij against Wei et al., the phonon branches of Smith's
# models against the phonons measured by Yarnell et al. 1964 and Smith, and
# total cross sections against EXFOR. Also the validation plots and data for
# ncrystal-datalib. Prints the numbers quoted in the README and the headers.

import functools
import json

import bifc
import NCrystal as NC
import numpy as np
import produce
from produce import fn, wei_ueq, wei_uij

from ncdataprep import compare, matutils, plots, review

out = matutils.subdir( 'output' )
inp = matutils.subdir( 'input' )
OMEGA = 1e13 * 6.582119569e-16 * 1e3   # meV per 1e13 rad/s
THZ = 1e13 / ( 2 * np.pi ) / 1e12      # THz per 1e13 rad/s
# hbar^2/(2u) in eV Aa^2: msd = HB2M * I_DW/M (Keinert et al.).
HB2M = ( 1.054571817e-34**2 / ( 2 * 1.66053906660e-27 ) / 1.602176634e-19
         * 1e20 )
CAL = 4.184   # J per calorie (Anderson 1930)

# Sommerfeld coefficient of Bi (J/(K^2 mol)): range of Table VI of Cetas et
# al. (7, 21 and 51 uJ/(K^2 mol)), negligible above 2K.
gamma_range = [ 7e-6, 5.1e-5 ]
gamma = 2.9e-5
cetas_doi = '10.1103/PhysRev.182.679'

lbl_old = compare.old( 'Keinert et al. 1992' )
lbl_new = compare.proposed( 'Keinert et al. 1992 with the Debye limit of'
                            ' Cetas et al. 1969 below 2.1 meV' )
lbl_debye = compare.candidate( 'Debye model fitted to the msd of Wei et al.'
                               ' 2019 at 298 K' )
lbl_s4 = compare.candidate( 'force constants of Smith 1967, 4NN model' )
lbl_s2 = compare.candidate( 'force constants of Smith 1967, 2NN model' )

def files():
    return [ ( lbl_old, matutils.subdir( 'results' ) / fn ),
             ( lbl_new, out / fn ),
             ( lbl_debye, out / fn.replace( '.ncmat', '_debye.ncmat' ) ),
             ( lbl_s4, out / fn.replace( '.ncmat', '_smith.ncmat' ) ) ]

def curves():
    # Label, VDOS (E in eV, g), msd(T) and Cv(T) of each candidate: the data
    # files and Smith's 2NN model (no file, msd from its mesh).
    res = []
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        res.append( ( lbl, ( E, g ), lambda t, f = f: NC.createInfo(
            f'{f};temp={t}K' ).atominfos[0].msd,
            lambda t, c = ( E, g ): compare.cv( *c, t ) ) )
    E, g = compare.full_curve( *bifc.curve( '2nn' ) )
    res.append( ( lbl_s2, ( E, g ),
                  lambda t: bifc.displacements( '2nn', t ).mean(),
                  lambda t, c = ( E, g ): compare.cv( *c, t ) ) )
    return res

def styled( cs ):
    return zip( cs, compare.styles( [ c[0] for c in cs ] ), strict = True )

def rows( name ):
    return bifc.table( name )

def cetas():
    # Cp (J/(K mol)) of Tables III and IV of Cetas et al.
    res = []
    for t in ( 'cetas1969_table3.csv', 'cetas1969_table4.csv' ):
        r = rows( t )
        res.append( ( np.array( [ float( x['T_K'] ) for x in r ] ),
                      1e-3 * np.array( [ float( x['cp_mJ_per_K_mol'] )
                                         for x in r ] ) ) )
    return res

def anderson( keep_all = False ):
    # Cp (J/(K mol)) of Table II of Anderson, sorted. Without keep_all, the
    # row printed as 63.4K (out of order, probably 68.4K) is left out.
    r = [ ( float( x['T_K'] ), CAL * float( x['cp_cal_per_K_mol'] ) )
          for x in rows( 'anderson1930_table2.csv' )
          if keep_all or x['T_K'] != '63.4' ]
    T, c = np.array( sorted( r ) ).T
    return T, c

def keinert_msd():
    # msd (Aa^2) from the Debye-Waller integrals of Keinert et al.
    r = rows( 'keinert1992_table.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             HB2M * np.array( [ float( x['I_DW_over_M'] ) for x in r ] ) )

def exfor( s, col = '' ):
    # Energies (eV), values, errors and temperatures (K) of an EXFOR
    # subentry in input/ (EN in eV, meV, MeV or Aa; col: suffix of DATA for
    # subentries with several columns, e.g. '1').
    raw = json.loads( ( inp / f'exfor_{s}.json' ).read_text() )
    d = raw['data']
    cols = {}
    for h, u, x in zip( d['heads'], d['units'], d['data'], strict = True ):
        cols[''.join( h.split() )] = ( u, np.array(
            [ np.nan if v is None else v for v in x ], dtype = float ) )
    u, x = cols.get( 'EN' ) or cols['EN-DUMMY']
    if u == 'ANGSTROM':
        E = NC.wl2ekin( x )
    else:
        E = x * { 'EV' : 1.0, 'MILLI-EV' : 1e-3, 'MEV' : 1e6 }[u]
    y = cols[f'DATA{col}'][1]
    dy = cols.get( f'DATA-ERR{col}', ( None, np.full_like( y, np.nan ) ) )[1]
    T = cols['TEMP'][1] if 'TEMP' in cols else np.full_like( y, np.nan )
    for c in raw.get( 'common', [] ):
        for h, v in zip( c['heads'], c['data'], strict = True ):
            if ''.join( h.split() ) == f'TEMP{col}':
                T = np.full_like( y, v[0] )
    return E, y, dy, T

@functools.cache
def load( f, cfg ):
    return NC.load( f'{f};{cfg}' )

def xs( f, cfg, E ):
    return compare.total_xs( load( f, cfg ), NC.ekin2wl( E ) )

def cetas_all():
    T = np.concatenate( [ x[0] for x in cetas() ] )
    c = np.concatenate( [ x[1] for x in cetas() ] )
    return T, c - gamma * T

def cv_fit():
    # Heat capacity of the proposed construction for lower ends e_a of the
    # straight line from 1.0 to 2.9meV (e_b fixed), against Cetas et al.
    # (gamma T removed): rms and largest deviation, and the msd at 298K for
    # other e_b. Printed.
    T, c = cetas_all()
    e0 = produce.e_a
    res = []
    for a in np.arange( 1.0, 2.95, 0.1 ):
        produce.e_a = 1e-3 * a
        E, g = compare.full_curve( *produce.proposed() )
        r = np.array( [ compare.cv( E, g, t ) for t in T ] ) / c - 1
        res.append( ( a, np.sqrt( np.mean( r**2 ) ), np.abs( r ).max() ) )
    produce.e_a = e0
    for a, s, m in res:
        print( f'e_a {a:.1f} meV: Cv against Cetas et al. (1 to 30K) rms'
               f' {100 * s:.1f}%, largest {100 * m:.1f}%' )
    best = min( res, key = lambda x: x[1] )
    print( f'best e_a {best[0]:.1f} meV' )
    for b in ( 2.4, 3.0, 3.4 ):
        produce.e_b = 1e-3 * b
        m = produce.msd( produce.vdos( produce.proposed() ), 298 )
        print( f'e_b {b} meV: msd at 298K {m:.5f} Aa^2' )
    produce.e_b = 0.0030

def plot_vdos( plt, cs ):
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.4 ),
                             layout = 'constrained' )
    for ( lbl, ( E, g ), *_ ), st in styled( cs ):
        for ax in axs:
            ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )
    E = np.linspace( 0, 4e-3, 100 )
    axs[1].plot( 1e3 * E, produce.debye_limit( E ) / 1e3, 'k:', lw = 1,
                 label = 'Debye limit of 120 K (Cetas et al. 1969)' )
    axs[0].set_xlim( 0, 18 )
    axs[1].set_xlim( 0, 4 )
    axs[1].set_ylim( 0, 0.13 )
    axs[0].set_ylim( 0, None )
    for ax in axs:
        ax.set_xlabel( 'Energy [meV]' )
        ax.set_ylabel( 'VDOS [1/meV]' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    h, lb = axs[1].get_legend_handles_labels()
    axs[1].legend( h[-1:], lb[-1:], frameon = False, fontsize = 6.5,
                   loc = 'upper left' )
    plots.save( fig, 'vdos.svg' )

def plot_heatcapacity( plt, cs ):
    # Cv of the candidates against the measured Cp (gamma T removed), and
    # their ratio to it. Printed: the ratios at some temperatures.
    data = [ ( 'Cetas et al. 1969, Table III', *cetas()[0], 'o' ),
             ( 'Cetas et al. 1969, Table IV', *cetas()[1], 's' ),
             ( 'Anderson 1930', *anderson(), '^' ) ]
    T = np.geomspace( 1, 300, 200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, _, _, cv ), st in styled( cs ):
        axs[0].plot( T, [ cv( t ) for t in T ], label = lbl, **st )
        rr = []
        for _, t, c, _ in data:
            r = np.array( [ cv( x ) for x in t ] ) / ( c - gamma * t ) - 1
            axs[1].plot( t, 100 * r, **st )
            rr += list( zip( t, r, strict = True ) )
        print( f'{lbl}: Cv/(Cp - gamma T) - 1:', ' '.join(
            f'{t:g}K {100 * x:+.0f}%' for t, x in rr
            if t in ( 1, 2, 4, 5, 8, 10, 15, 20, 30, 60.8, 101.3, 198.9,
                      298.2 ) ) )
        ra = [ x for t, x in rr if t > 50 ]
        print( f'{lbl}: against Anderson 1930 (60 to 298K) from'
               f' {100 * min( ra ):+.1f}% to {100 * max( ra ):+.1f}%' )
    for name, t, c, m in data:
        axs[0].plot( t, c - gamma * t, m, color = 'k', mfc = 'none', ms = 3,
                     label = compare.measured( name ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 1e-3, 40 )
    axs[0].set_ylabel( 'Cv, and Cp - gamma T [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6.5, loc = 'lower right' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylim( -40, 120 )
    axs[1].set_xlim( 1, 300 )
    axs[1].set_ylabel( 'Against the measured Cp [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    plots.save( fig, 'heatcapacity.svg' )

def entropy( cs ):
    # Entropy at 298.15K and from 56.2 to 298.1K (measured by Anderson:
    # 9.31 cal/(K mol)), and at 30K against the integral of Cp/T of Cetas et
    # al. (Debye T^3 below 1K). Printed.
    T, c = cetas_all()
    T, i = np.unique( T, return_index = True )
    c = c[i]
    s30 = c[0] / 3 + np.trapezoid( c / T, T )
    print( f'Cetas et al.: S(30K) from Cp/T {s30:.3f} J/(K mol)' )
    print( f'Anderson: S(298.1) - S(56.2) = {9.31 * CAL:.2f} J/(K mol)' )
    for lbl, ( E, g ), *_ in cs:
        s = { t : compare.entropy( E, g, t ) for t in ( 30, 56.2, 298.1,
                                                        298.15 ) }
        print( f'{lbl}: S(298.15K) {s[298.15]:.2f}, S(298.1)-S(56.2)'
               f' {s[298.1] - s[56.2]:.2f}, S(30K) {s[30]:.3f} J/(K mol)' )

def uij_shape( u ):
    # U33/U11 and anisotropy of uij (hexagonal, U12 = U11/2).
    return u[2] / u[0], ( u[0] - u[2] ) / ( ( 2 * u[0] + u[2] ) / 3 )

def file_uij( f, t ):
    # U11, U22, U33 (Aa^2) of the site in a data file at temperature t.
    info = NC.createInfo( f'{f};temp={t}K' )
    u = info.atominfos[0].sites[0]['uij']
    return u[0], u[1], u[2]

def plot_msd( plt, cs ):
    # msd of the candidates against the Ueq of Wei et al. and the msd from
    # the Debye-Waller integrals of Keinert et al. (lower panel: U11 and U33
    # of the proposed file and of Smith's 4NN model against Wei et al.).
    T = np.linspace( 2, 540, 120 )
    tw = [ 100, 298 ]
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.4 ),
                             layout = 'constrained' )
    for ( lbl, _, msd, _ ), st in styled( cs ):
        axs[0].plot( T, [ msd( t ) for t in T ], label = lbl, **st )
        m = [ msd( t ) for t in tw ]
        print( f'{lbl}: msd at 100, 298K {m[0]:.5f} {m[1]:.5f} Aa^2,'
               ' against Wei et al.', ' '.join(
                   f'{x / wei_ueq[t][0] - 1:+.1%}'
                   for t, x in zip( tw, m, strict = True ) ) )
    axs[0].errorbar( tw, [ wei_ueq[t][0] for t in tw ],
                     [ wei_ueq[t][1] for t in tw ], fmt = 'ko', ms = 4,
                     label = compare.measured( 'Ueq, Wei et al. 2019'
                                               ' (X-ray)' ) )
    tk, mk = keinert_msd()
    axs[0].plot( tk, mk, 'k^', ms = 4, mfc = 'none', label = (
        'Debye-Waller integrals of Keinert et al. 1992 (calculated)' ) )
    print( 'Keinert et al.: msd from I_DW at', ' '.join(
        f'{t:g}K {m:.5f}' for t, m in zip( tk, mk, strict = True ) ) )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    for lbl, comp, ls in ( ( 'U11', 0, '-' ), ( 'U33', 2, '--' ) ):
        axs[1].plot( T, [ file_uij( out / fn, t )[comp] for t in T ], ls,
                     color = 'C3', lw = 1.4, label = f'{lbl}, proposed file'
                     ' (shape of Wei et al. at 298 K)' )
        axs[1].plot( T, [ bifc.displacements( '4nn', t )[comp] for t in T ],
                     ls, color = 'C2', lw = 1, label = f'{lbl}, Smith 1967,'
                     ' 4NN model' )
        axs[1].plot( tw, [ wei_uij[t][comp] for t in tw ],
                     'ko' if comp == 0 else 'ks', mfc = 'none', ms = 4,
                     label = compare.measured( f'{lbl}, Wei et al. 2019' ) )
    for t in tw:
        r, a = uij_shape( wei_uij[t] )
        u = file_uij( out / fn, t )
        print( f'Wei et al. at {t}K: U33/U11 {r:.3f}, anisotropy {a:.3f};'
               f' proposed file U11 {u[0]:.5f} U33 {u[2]:.5f}' )
        for model in ( '4nn', '2nn' ):
            d = bifc.displacements( model, t )
            print( f'Smith {model} at {t}K: U33/U11 {d[2] / d[0]:.3f}, msd'
                   f' {d.mean():.5f}' )
    axs[1].set_ylabel( 'U11, U33 [Aa^2]' )
    axs[1].legend( frameon = False, fontsize = 6.5 )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 540 )
        ax.set_ylim( 0, None )
    plots.save( fig, 'msd.svg' )

def measured_branches():
    # Measured phonons: (direction, representation, temperature, column,
    # z, frequency in 1e13 rad/s). Yarnell et al. along Gamma-T (75 and
    # 300K), Smith along Gamma-K-X (binary) and Gamma-X (75K).
    res = []
    for r in rows( 'yarnell1964_table1.csv' ):
        for t in ( 75, 300 ):
            for b in ( 'TA', 'TO', 'LA', 'LO' ):
                col = f'{b}001_{t}K'
                if r[col]:
                    res.append( ( 'Gamma-T', b[0], t, b, float( r['z'] ),
                                  float( r[col] ) ) )
    for tab, d in ( ( 'smith1967_table8.csv', 'Gamma-K-X' ),
                    ( 'smith1967_table9.csv', 'Gamma-X' ) ):
        for r in rows( tab ):
            for col, v in r.items():
                if col != 'z' and v:
                    lbl = ( 'Sigma' if col[0] == 'S' else 'sigma' ) + col[1]
                    res.append( ( d, lbl, 75, col, float( r['z'] ),
                                  float( v ) ) )
    return res

def classified( k, d, z ):
    # Energies (meV) of a model at z along direction d, by representation:
    # along Gamma-T longitudinal (L) or transverse (T, doubly degenerate);
    # along Gamma-K-X even (Sigma1) or odd (Sigma2) under the twofold
    # rotation about the binary axis X (which swaps the two atoms); along
    # Gamma-X even (sigma1) or odd (sigma2) under the mirror plane normal to
    # X.
    q = z * bifc.directions()[d] + 1e-9
    e, v = bifc.modes( k, q )
    e, v = 1e3 * e[0], v[0]
    swap = np.array( [ [ 0, 1 ], [ 1, 0 ] ] )
    if d == 'Gamma-T':
        op, names = np.kron( np.eye( 2 ), np.diag( [ 1, 1, -1 ] ) ), (
            'L', 'T' )
    elif d == 'Gamma-K-X':
        op, names = np.kron( swap, np.diag( [ 1, -1, -1 ] ) ), (
            'Sigma2', 'Sigma1' )
    else:
        op, names = np.kron( np.eye( 2 ), np.diag( [ -1, 1, 1 ] ) ), (
            'sigma2', 'sigma1' )
    res = {}
    for i in range( 6 ):
        even = np.vdot( v[:,i], op @ v[:,i] ).real > 0
        res.setdefault( names[int( even )], [] ).append( e[i] )
    return { n : sorted( x ) for n, x in res.items() }

def model_branches( model, d, z ):
    # Branches of a model along d at z (array): (label, index) -> energies
    # (meV), sorted within each representation (no crossings there), T
    # branches along Gamma-T once each.
    k = bifc.constants( model )
    res = {}
    for x in z:
        for n, es in classified( k, d, x ).items():
            for i, e in enumerate( es[::2] if n == 'T' else es ):
                res.setdefault( ( n, i ), [] ).append( e )
    return res

def deviations( model ):
    # Relative deviations of a model from the phonons measured at 75K
    # (matched by representation and order), per direction.
    k = bifc.constants( model )
    res = {}
    for d, lbl, t, col, z, w in measured_branches():
        if t != 75:
            continue
        c = classified( k, d, z )[lbl]
        if d == 'Gamma-T':
            c = c[::2] if lbl == 'T' else c
            i = 0 if col[1] == 'A' else 1
        elif col.endswith( ( 'TA', 'TO' ) ):
            i = 0 if col.endswith( 'TA' ) else 1
        else:
            i = 'abcd'.index( col[-1] )
        res.setdefault( d, [] ).append( c[i] / ( w * OMEGA ) - 1 )
    return res

DIRS = ( 'Gamma-T', 'Gamma-K-X', 'Gamma-X' )
DIR_TITLES = { 'Gamma-T' : 'Gamma-T (trigonal)',
               'Gamma-K-X' : 'Gamma-K-X (binary)',
               'Gamma-X' : 'Gamma-X (mirror plane)' }

def yarnell_planes():
    # The interplanar force constants of Yarnell et al. (Table 2, three sets
    # per case) against their frequencies (Table 1), with the dispersion of
    # their Fig. 4: M w^2 = 2 K_2 (1 - cos pi z) + 2 K_4 (1 - cos 2pi z) + P
    # +- |K_L1 + K_R1 e^(-i pi z) + K_L3 e^(i pi z) + K_R3 e^(-2i pi z)|,
    # P the sum of K_L1, K_R1, K_L3 and K_R3, M = 3.470e-22 g. Printed: the
    # largest difference to the measured branches and the spread of the
    # three sets.
    t1, t2 = rows( 'yarnell1964_table1.csv' ), rows( 'yarnell1964_table2.csv' )
    z = np.array( [ float( r['z'] ) for r in t1 ] )
    M = 3.470e-25
    for mode in ( 'T(001)', 'L(001)' ):
        for t in ( '75', '300' ):
            sets = [ r for r in t2 if r['mode'] == mode and r['T_K'] == t ]
            k2, k4 = float( sets[0]['K_2'] ), float( sets[0]['K_4'] )
            res = []
            for r in sets:
                kl1, kr1, kl3, kr3 = ( float( r[k] ) for k in (
                    'K_L1', 'K_R1', 'K_L3', 'K_R3' ) )
                th = np.pi * z
                d = ( 2 * k2 * ( 1 - np.cos( th ) ) + 2 * k4 * ( 1 - np.cos(
                    2 * th ) ) + kl1 + kr1 + kl3 + kr3 )
                o = abs( kl1 + kr1 * np.exp( -1j * th ) + kl3 * np.exp(
                    1j * th ) + kr3 * np.exp( -2j * th ) )
                res.append( [ np.sqrt( ( d + sg * o ) / M ) / 1e13
                              for sg in ( -1, 1 ) ] )
            res = np.array( res )
            for i, b in enumerate( ( 'A', 'O' ) ):
                col = f'{mode[0]}{b}001_{t}K'
                m = np.array( [ float( r[col] ) if r[col] else np.nan
                                for r in t1 ] )
                dev = np.nanmax( np.abs( res[:, i] / m - 1 ), axis = 1 )
                r = res[:, i, 1:]   # z > 0 (the acoustic branch is 0 at z=0)
                spread = np.max( r.max( 0 ) / r.min( 0 ) - 1 )
                print( f'Yarnell et al., {mode[0]}{b}(001) at {t} K: the three'
                       ' sets of Table 2 are within ' + ', '.join(
                           f'{100 * x:.1f}%' for x in dev ) + ' of Table 1,'
                       f' and within {100 * spread:.2f}% of each other' )

def measured_top( cs ):
    # Weight of each VDOS above the highest measured phonon frequency.
    mb = measured_branches()
    top = max( m[5] for m in mb ) * OMEGA
    for d in ( 'Gamma-T', 'Gamma-K-X' ):
        hi = max( m[5] for m in mb if m[0] == d ) * OMEGA
        print( f'Highest measured phonon along {d}: {hi:.2f} meV' )
    m = NC.atomDB( 'Bi' ).averageMassAMU()
    def msd( E, g, t ):
        k = E > 0
        return HB2M / m * np.trapezoid( g[k] / E[k] / np.tanh(
            E[k] / ( 2 * compare.KB * t ) ), E[k] )
    for lbl, ( E, g ), *_ in cs:
        k = 1e-3 * top < E
        w = np.trapezoid( g[k], E[k] )
        print( f'{lbl}: top {1e3 * E[g > 0].max():.2f} meV, weight above'
               f' {top:.2f} meV {100 * w:.1f}%' )
        if w > 0:
            # Without that part, the rest scaled to unit area.
            gt = np.where( k, 0, g ) / ( 1 - w )
            dm = [ msd( E, gt, t ) / msd( E, g, t ) - 1 for t in ( 100, 298 ) ]
            dc = [ compare.cv( E, gt, t ) / compare.cv( E, g, t ) - 1
                   for t in ( 20, 60 ) ]
            print( f'  without it: msd {100 * dm[0]:+.1f}% at 100 K,'
                   f' {100 * dm[1]:+.1f}% at 298 K, Cv {100 * dc[0]:+.1f}% at'
                   f' 20 K, {100 * dc[1]:+.1f}% at 60 K' )

def plot_dispersion( plt ):
    z = np.linspace( 0, 1, 51 )
    fig, axs = plt.subplots( 1, 3, figsize = ( 8.0, 4.0 ), sharey = True,
                             layout = 'constrained' )
    for model, lbl, i in ( ( '4nn', lbl_s4, 0 ), ( '2nn', lbl_s2, 1 ) ):
        st = compare.style( lbl, i + 1 )
        for ax, d in zip( axs, DIRS, strict = True ):
            for j, e in enumerate( model_branches( model, d, z ).values() ):
                ax.plot( z, e, **st, label = lbl if j == 0 and d == DIRS[0]
                         else None )
        dev = deviations( model )
        alld = np.concatenate( list( dev.values() ) )
        print( f'Smith {model}: rms deviation from the measured phonons'
               f' {100 * np.sqrt( np.mean( alld**2 ) ):.1f}% ({len( alld )}'
               ' energies),', ', '.join(
                   f'{d} {100 * np.sqrt( np.mean( np.square( x ) ) ):.1f}%'
                   f' (largest {100 * np.abs( x ).max():.0f}%)'
                   for d, x in dev.items() ) )
    for d, lbl, t, _, x, w in measured_branches():
        if t == 75:
            axs[DIRS.index( d )].plot(
                x, w * OMEGA, 'o' if lbl[-1] in 'T1' else 's', color = 'k',
                mfc = 'none', ms = 3 )
    axs[0].plot( [], [], 'ko', mfc = 'none', ms = 3, label = compare.measured(
        'Yarnell et al. 1964 (Gamma-T), Smith 1967, 75 K' ) )
    for ax, d in zip( axs, DIRS, strict = True ):
        ax.set_title( DIR_TITLES[d], fontsize = 8 )
        ax.set_xlabel( 'Reduced wave vector z' )
        ax.set_xlim( 0, 1 )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 14.5 )
    fig.legend( loc = 'outside lower center', frameon = False, fontsize = 7,
                ncol = 2 )
    plots.save( fig, 'dispersion.svg' )

def hughes():
    # Hughes and Palevsky: temperature -> (energies, cross sections).
    E2, y2, _, _ = exfor( '12243002' )
    E5, y5, _, T5 = exfor( '12243005' )
    return { 300 : ( E2, y2 ), 100 : ( E5[T5 == 100], y5[T5 == 100] ),
             500 : ( E5[T5 == 500], y5[T5 == 500] ) }

def below_cutoff():
    # Total cross sections below the Bragg cut-off (wavelengths above 9Aa,
    # clear of the resolution of the edge at 7.9Aa)
    # of Hughes and Palevsky at 100, 300 and 500K against the candidates, and
    # the ratio of the inelastic parts (total minus absorption). Printed.
    for t, ( E0, y0 ) in hughes().items():
        sel = NC.ekin2wl( E0 ) > 9.0
        E, y = E0[sel], y0[sel]
        wl = NC.ekin2wl( E )
        ab = load( out / fn, f'temp={t}K' ).absorption.xsect( wl = wl )
        print( f'Hughes and Palevsky at {t}K, {wl.min():.1f} to'
               f' {wl.max():.1f}Aa: {y.min():.2f} to {y.max():.2f} b'
               f' (absorption {ab.min():.3f} to {ab.max():.3f} b)' )
        for lbl, f in files():
            x = xs( f, f'temp={t}K', E )
            r = ( x - ab ) / ( y - ab )
            print( f'  {lbl}: {x.min():.2f} to {x.max():.2f} b, inelastic'
                   f' ratio {r.mean():.2f} (median {np.median( r ):.2f}, from'
                   f' {r.min():.2f} to {r.max():.2f})' )

def single_crystals():
    # Single crystals: Rustad et al. (297, 77K), Grabcev et al. (297, 80K)
    # against bragg=0 curves of the candidates. Printed.
    for s, col, t in ( ( '12675002', '', 297 ), ( '12675003', '', 77 ),
                       ( '30528008', '1', 297 ), ( '30528008', '2', 80 ) ):
        E, y, _, _ = exfor( s, col )
        sel = ( E > 2e-4 ) & ( E < 0.1 )
        E, y = E[sel], y[sel]
        print( f'EXFOR {s}{col} ({t}K), {1e3 * E.min():.2f} to'
               f' {1e3 * E.max():.1f} meV: measured over calculated'
               ' (bragg=0):' )
        for lbl, f in files():
            r = y / xs( f, f'temp={t}K;bragg=0', E )
            print( f'  {lbl}: {r.min():.2f} to {r.max():.2f},'
                   f' mean {r.mean():.2f}' )

def epithermal():
    # Free cross section against Koester et al. 1995 (EXFOR 22716006).
    E, y, _, _ = exfor( '22716006' )
    x = xs( out / fn, 'temp=293.15K', E )
    for e, v, w in zip( E, y, x, strict = True ):
        print( f'Koester et al. at {e:g} eV: {v:.3f} b, NCrystal {w:.3f} b'
               f' ({100 * ( v / w - 1 ):+.1f}%)' )

def uij_effect():
    # Change of the coherent elastic cross section at 293.15K from the uij
    # (shapes of Wei et al. at 298 and 100K, same VDOS). Printed.
    wl = np.linspace( 0.5, 7.9, 1500 )
    def bragg( u ):
        c = produce.composer( '' )
        site = ( 'Bi', 0, 0, produce.z )
        if u:
            site += ( review.symmetrised_uij( u, ( 0, 0, produce.z ),
                                              produce.cell, produce.hall ), )
        c.set_atomsites( [ site ] )
        c.set_dyninfo_vdos( 'Bi', *produce.proposed() )
        return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg'
                              ).scatter.xsect( wl = wl )
    iso = bragg( None )
    sel = iso > 0.05 * iso.max()
    for t in ( 298, 100 ):
        r = bragg( wei_uij[t] )[sel] / iso[sel] - 1
        print( f'uij shape of {t}K: coherent elastic at 293.15K against'
               f' isotropic: rms {100 * np.sqrt( np.mean( r**2 ) ):.2f}%,'
               f' largest {100 * np.abs( r ).max():.2f}%' )

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def r4( x ):
    return [ float( f'{v:.4g}' ) for v in x ]

ref_smith = ref( [ 'H.G.Smith' ], 'Lattice dynamics of bismuth', 'Los Alamos'
                 ' Scientific Laboratory report LA-3773 (1967)', 1967,
                 '10.2172/4497956',
                 'https://www.osti.gov/servlets/purl/4497956' )
ref_wei = ref( [ 'Z.Wei', 'C.Dubceac', 'M.A.Petrukhina', 'E.V.Dikarev' ],
               'From a volatile molecular precursor to twin-free single'
               ' crystals of bismuth', 'Chemical Communications 55 (2019)'
               ' 5717-5719', 2019, '10.1039/C9CC02820J' )

line_reason = ( 'Each branch is computed from the force constants at steps'
                ' of 0.02 in z, smooth by construction.' )
branch_reason = ( 'Branches are labelled by their representation, found from'
                  ' the eigenvectors of the dynamical matrix (along Gamma-T'
                  ' longitudinal L or transverse T, along Gamma-K-X even'
                  ' Sigma1 or odd Sigma2 under the twofold rotation about'
                  ' the binary axis, along Gamma-X even sigma1 or odd sigma2'
                  ' under the mirror plane), as Yarnell et al. and Smith'
                  ' label the measured ones, and followed through crossings'
                  ' by sorting within each representation (branches of one'
                  ' representation do not cross).' )

# Validation plots for ncrystal-datalib. Total cross sections: polycrystals
# with cold neutrons (Hughes and Palevsky 1953 at 100, 300 and 500K,
# Egelstaff 1953), single crystals (Rustad et al. 1965, Grabcev et al. 1979,
# Harvey and Smith 1977) and epithermal neutrons (Koester et al. 1995 and
# other transmissions). Heat capacity: Cetas et al. 1969 (1 to 30K) and
# Anderson 1930 (60 to 298K). No entropy plot: no measured entropy of Bi is
# tabulated in the publications at hand (Anderson's S298 rests on a Debye
# extrapolation below 56K, see README.md). msd and uij: Wei et al. 2019,
# and the msd from the Debye-Waller integrals of Keinert et al. 1992. VDOS:
# none measured as numbers. Dispersion: Yarnell et al. 1964 and Smith 1967,
# against the branches of Smith's 4NN model (extra).
validation = f"""\
# Validation of {fn} against measured total cross sections, heat
# capacities, displacements and phonon dispersion.

[[datafile]]
file = "Bi_sg166_debye.ncmat"
label = "Debye model"
reason = "Debye model of 105.0 K, fitted to the mean squared displacement \
measured at 298 K by Wei et al. 2019: displacements as {fn} (within 1.6% \
at 100 and 298 K), but the heat capacity is 54% above the measured one at \
1 K (Debye temperature 120 K at 0 K), 28% below it at 8 K and 22% above \
it at 30 K."
extra = true

[[datafile]]
file = "Bi_sg166_smith.ncmat"
label = "force constants of Smith 1967"
reason = "Phonons of the fourth-neighbour axially symmetric model that \
Smith 1967 fitted to the phonons measured along the trigonal axis: 12.7% \
(rms) from the phonons measured in all three directions (up to 39% too low \
for the longitudinal acoustic branch along the binary axis), mean squared \
displacements 29 to 31% above those measured at 100 and 298 K, and heat \
capacity 61% above the measured one at 4 K and 16% at 20 K."
extra = true

[[plot]]
kind = "total_xs"
title = "cold neutrons"
cfg = ["", "temp=100K"]
extra_cfg = ["temp=500K"]
comment = "Below the Bragg cut-off at 7.9 Aa only inelastic scattering and \
absorption remain. Bi scatters almost only coherently, but NCrystal treats \
inelastic scattering in the incoherent approximation, and there it gives \
2.0 times the inelastic part (total minus absorption) measured by Hughes \
and Palevsky 1953 at 300 K from 9.2 to 21.8 Aa (0.76 to 1.40 b against \
0.54 to 0.98 b), 1.6 times at 100 K and 1.8 times at 500 K. All the VDOS \
curves compared (the curve of Keinert et al. 1992 alone, a Debye model, \
the force constants of Smith 1967) give ratios within 10% of each other at \
300 K (13% at 100 K), so the excess comes from the approximation, not \
from the VDOS. The sample of Hughes and \
Palevsky did not scatter as a powder: at the edge of the 012 reflection \
(6.6 Aa), where the curve of a polycrystal rises by 7.4 b, their cross \
section rises by only 0.15 b at 300 K (0.35 b at 100 K), so it was a \
single crystal or a few large grains. Their values from 4.5 to 6.4 Aa \
(1.0 to 2.1 b) are therefore far below the curves (5 to 9.5 b), and from \
6.6 to 7.9 Aa, where only the weak 003 and 101 reflections add to the \
curves, 9 to 25% below them. Below the cut-off the grain size makes no \
difference in NCrystal, and single crystals show the same excess there \
(Rustad et al. 1965, plot of single crystals). Egelstaff 1953 measured \
powder, shot and cast blocks, which scatter as polycrystals (cast samples \
can add small angle scattering)."
xmin = 1e-4
xmax = 0.1

[[plot.data]]
exfor = "12243002"

[[plot.data]]
exfor = "12243005"
extra_temperatures = [500]

[[plot.data]]
exfor = "21278021"
note = "powder"

[[plot.data]]
exfor = "21278023"
note = "shot"
extra = true

[[plot.data]]
exfor = "21278022"
note = "cast blocks"
extra = true

[[plot]]
kind = "total_xs"
title = "single crystals"
cfg = ["bragg=0", "bragg=0;temp=77K"]
comment = "Measurements on single crystals, compared with curves without \
Bragg diffraction (bragg=0). Below 1.3 meV at 297 K Rustad et al. 1965 \
measured 0.55 to 0.70 b, against 0.71 to 0.87 b from NCrystal: the \
incoherent approximation, as for polycrystals below the Bragg cut-off. At \
higher energies Bragg reflections of the crystals add peaks. At 77 K the \
lowest measured values, 0.30 to 0.35 b from 1.2 to 2.1 meV, are 15 to 35% \
above the curve, as the smaller inelastic cross section there makes any \
such contribution relatively larger. The measurements of Grabcev et al. \
1979 at 297 and 80 K (EXFOR 30528008) are not in the plot, as both \
temperatures are in one subentry."
xmin = 5e-4
xmax = 0.1

[[plot.data]]
exfor = "12675002"
note = "single crystal"

[[plot.data]]
exfor = "12675003"
note = "single crystal"

[[plot.data]]
exfor = "13761011"
note = "single crystal"

[[plot]]
kind = "total_xs"
title = "epithermal neutrons"
cfg = [""]
comment = "Above 0.3 eV the cross section is 2.0 and 2.3% below the precise \
measurements of Waschkowski and Koester 1976 at 1.26 and 5.19 eV (9.257 \
and 9.283 b, against 9.07 b), as are those of Koester et al. 1988 and 1995 \
(EXFOR 22104004, 22716006, not in the plot as their extra columns are not \
read). NCrystal takes the free cross section from the coherent scattering \
length of Bi, measured at zero momentum transfer where it includes the \
neutron-electron scattering, which the free cross section at these energies \
lacks (Koester et al. derive the neutron-electron scattering length from this \
difference, Koester et al. 1995). Above 100 eV resonances of Bi change the \
cross section."
xmin = 0.05
xmax = 200

[[plot.data]]
exfor = "20603008"

[[plot.data]]
exfor = "30747003"

[[plot.data]]
exfor = "41382009"

[[plot.data]]
exfor = "32848002"

[[plot.data]]
exfor = "11795004"
extra = true

[[plot.data]]
exfor = "32911004"
extra = true

[[plot.data]]
exfor = "32911002"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Below 2.1 meV the VDOS of {fn} follows the E^2 law of the \
Debye temperature at 0 K from the heat capacity measured at 1 to 2 K \
(120 K). Above 3.0 meV it is the curve of Keinert et al. 1992, which near \
2 meV is twice that limit, and a straight line joins the two. The point \
2.1 meV gives the best fit to the heat capacities from 1 to 30 K: 2.2% rms, \
from -3.6 to +7.8%, against a stated accuracy of 0.5%. The largest \
deviation is at 1 K, where linear interpolation between the points of the \
0.2 meV grid of the file adds 4%. The curve of Keinert et al. alone, linear \
in E from 0.2 to 0.8 meV and about twice the E^2 limit from 1.4 to 2 meV, \
gives 87% too much at 2 K and 32% at 5 K. From 60 to 298 K {fn} is within \
4% of Anderson 1930 (whose values scatter by about 2%), and Cp - Cv is about \
1% at 298 K."
xmin = 1
xmax = 300

[[plot.data]]
literature = "cetas1969_bi"
gamma = [{gamma_range[0]:.1e}, {gamma_range[1]:.1e}]
gamma_reference = "{cetas_doi}"

[[plot.data]]
literature = "anderson1930_bi"
gamma = [{gamma_range[0]:.1e}, {gamma_range[1]:.1e}]
gamma_reference = "{cetas_doi}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "The Ueq measured by single crystal X-ray diffraction (Wei et al. \
2019) were not used to make {fn}: its mean squared displacement is 0.8% \
above them at 100 K and 1.6% below at 298 K. The curve of Keinert et al. \
1992 alone gives 20 and 18% more than measured, from the excess of its \
linear low-energy end. Keinert et al. give Debye-Waller integrals 11% \
below those of the same curve with an E^2 low-energy end. U11 and U33 are \
compared in the plot of the uij."
xmin = 1
xmax = 540

[[plot.data]]
literature = "wei2019_bi"
element = "Bi"

[[plot.data]]
literature = "keinert1992_bi"
element = "Bi"

[[plot]]
kind = "uij"
title = "anisotropic displacements"
cfg = [""]
comment = "The shape of the uij of {fn} is that measured by Wei et al. \
2019 at 298 K (U33/U11 0.845), where it agrees by construction within \
2%. At 100 K they measured 0.657, but there the displacements are three \
times smaller, so the same error from the strong absorption (transmission \
0.4 to 5%) changes the shape three times more. The shape changes the coherent \
elastic cross section at 293 K by 0.1% rms (with that of 100 K by 0.5%)."
xmin = 1
xmax = 540

[[plot.data]]
literature = "wei2019_bi_uij"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Bi is available as \
numbers: Mao et al. 2025 (inelastic neutron scattering from 2 to 480 K) \
show theirs only in figures."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-T", "Gamma-K-X", "Gamma-X"]
comment = "Phonons measured on single crystals by inelastic neutron \
scattering along the trigonal axis (Gamma-T, Yarnell et al. 1964, at 75 K \
and 300 K, about 1.5% lower), along the binary axis (Gamma-K-X) and along \
Gamma-X in a mirror plane (Smith 1967, 75 K). Also the branches of the \
fourth-neighbour axially symmetric model that Smith fitted to the trigonal \
ones: within 4.1% (rms) of these, but 15.9% and 14.7% from those along \
Gamma-K-X and Gamma-X. z is the reduced wave vector of the publications: q = z \
times half the first reciprocal lattice vector along the direction."

[[plot.data]]
literature = "yarnell1964_bi"
extra_temperatures = [300]

[[plot.data]]
literature = "smith1967_bi"

[[plot.data]]
literature = "smith1967_bi_4nn"
line = true
line_reason = "{{line_reason}}"
branch_reason = "{{branch_reason}}"
vdos_of_datafile = "Bi_sg166_smith.ncmat"
extra = true
"""

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data files of the other candidates.
    compare.export_validation( fn, validation.format(
        line_reason = line_reason, branch_reason = branch_reason ) )
    for f in ( 'Bi_sg166_debye.ncmat', 'Bi_sg166_smith.ncmat' ):
        compare.export_datafile( f )
    T3, c3 = cetas()[0]
    T4, c4 = cetas()[1]
    keep = T3[-1] < T4
    compare.export_literature(
        'cetas1969_bi', ref( [ 'T.C.Cetas', 'J.C.Holste', 'C.A.Swenson' ],
                             'Heat capacities from 1 to 30 K of Zn, Cd, Sn,'
                             ' Bi, and Y', 'Physical Review 182 (1969)'
                             ' 679-685', 1969, cetas_doi ),
        'Heat capacity of bismuth, measured by calorimetry,'
        ' from Tables III (1 to 3.8 K) and IV (4 to 30 K, its row at 3.8 K'
        ' left out) of the publication, in mJ/(K mol) there. Accuracy'
        ' stated as 0.5% in most instances.',
        'heat_capacity', [ { 'temperatures_K' : np.r_[T3, T4[keep]],
                             'cp_J_per_K_mol' : r4( np.r_[c3, c4[keep]] ) } ] )
    Ta, ca = anderson()
    compare.export_literature(
        'anderson1930_bi', ref( [ 'C.T.Anderson' ], 'The heat capacities of'
                                ' bismuth and bismuth trioxide at low'
                                ' temperatures', 'Journal of the American'
                                ' Chemical Society 52 (1930) 2720-2723', 1930,
                                '10.1021/ja01370a019' ),
        'Heat capacity of bismuth from 60 to 298 K, measured by calorimetry,'
        ' from Table II of the publication, converted from calories with'
        ' 4.184 J (as used there). The row printed as 63.4 K, 4.851'
        ' cal/(K mol) is left out: it is printed out of order between 64.7'
        ' and 71.1 K, and its heat capacity fits 68.4 K rather than 63.4 K.',
        'heat_capacity', [ { 'temperatures_K' : Ta,
                             'cp_J_per_K_mol' : r4( ca ) } ] )
    tw = [ 100.0, 298.0 ]
    compare.export_literature(
        'wei2019_bi', ref_wei,
        'Equivalent isotropic displacement Ueq of bismuth from single'
        ' crystal X-ray diffraction (Mo K alpha, absorption corrected'
        ' numerically, transmission 0.4 to 5%) at 100 and 298 K, from the'
        ' CIF files of the publication (COD 7123351 and 7123352).',
        'msd', [ { 'temperatures_K' : tw,
                   'msd_AA2' : [ wei_ueq[t][0] for t in ( 100, 298 ) ],
                   'msd_err_AA2' : [ wei_ueq[t][1] for t in ( 100, 298 ) ]
                  } ] )
    compare.export_literature(
        'wei2019_bi_uij', ref_wei,
        'Anisotropic displacements of bismuth (site 6c, U22 = U11, U12 ='
        ' U11/2, U13 = U23 = 0) from single crystal X-ray diffraction at 100'
        ' and 298 K, from the CIF files of the publication (COD 7123351 and'
        ' 7123352). With the same Ueq per Debye temperature at both'
        ' temperatures, U33/U11 is 0.657 at 100 K and 0.845 at 298 K.',
        'uij', [ { 'site' : 'Bi', 'component' : c, 'temperatures_K' : tw,
                   'uij_AA2' : [ wei_uij[t][i] for t in ( 100, 298 ) ],
                   'uij_err_AA2' : e }
                 for c, i, e in ( ( 'U11', 0, [ 0.00015, 0.00013 ] ),
                                  ( 'U33', 2, [ 0.00018, 0.00015 ] ) ) ] )
    tk, mk = keinert_msd()
    compare.export_literature(
        'keinert1992_bi', ref( [ 'J.Keinert', 'S.Kaefer', 'M.Mattes' ],
                               'Evaluation of coherent and incoherent'
                               ' thermal neutron scattering cross-sections'
                               ' for polycrystalline bismuth', 'Kerntechnik'
                               ' 57 (1992) 233-236', 1992,
                               '10.1515/kern-1992-570412' ),
        'Mean squared displacement of bismuth from the Debye-Waller'
        ' integrals I_DW/M of the table of the publication (1/(eV u)),'
        ' calculated there from their phonon spectrum, converted with'
        ' msd = hbar^2/(2 u) I_DW/M. The same spectrum, as tabulated and'
        ' with an E^2 low-energy end, gives 12 to 13% more: their integral'
        ' apparently leaves out the spectrum below about 0.4 meV.',
        'msd', [ { 'temperatures_K' : tk, 'msd_AA2' : r4( mk ) } ],
        calculated = True )
    yar = ref( [ 'J.L.Yarnell', 'J.L.Warren', 'R.G.Wenzel', 'S.H.Koenig' ],
               'Phonon dispersion curves in bismuth', 'IBM Journal of'
               ' Research and Development 8 (1964) 234-240', 1964,
               '10.1147/rd.83.0234' )
    mb = measured_branches()
    def series( d, lbl, t ):
        p = sorted( ( z, w ) for dd, ll, tt, _, z, w in mb
                    if ( dd, ll, tt ) == ( d, lbl, t ) )
        return { 'temperature_K' : float( t ), 'direction' : d,
                 'branch' : lbl, 'xi' : [ z for z, _ in p ],
                 'frequency_THz' : r4( [ THZ * w for _, w in p ] ) }
    compare.export_literature(
        'yarnell1964_bi', yar,
        'Phonon frequencies of a bismuth single crystal along the trigonal'
        ' axis (Gamma-T) at 75 and 300 K, measured by inelastic neutron'
        ' scattering (triple-axis spectrometer), from Table 1 of the'
        ' publication, converted from 1e13 rad/s. Branches T (TA and TO,'
        ' doubly degenerate) and L (LA and LO). Their longitudinal phonons'
        ' along the binary axis are left out (the polarisation was'
        ' uncertain there, Smith 1967 measured that direction again).',
        'dispersion', [ series( 'Gamma-T', b, t ) for t in ( 75, 300 )
                        for b in ( 'T', 'L' ) ] )
    compare.export_literature(
        'smith1967_bi', ref_smith,
        'Phonon frequencies of a bismuth single crystal at 75 K along the'
        ' binary axis (Gamma-K-X) and along Gamma-X in a mirror plane,'
        ' measured by inelastic neutron scattering (triple-axis'
        ' spectrometer), from Tables 8 and 9 of the publication, converted'
        ' from 1e13 rad/s, labelled by representation as there.',
        'dispersion', [ series( d, b, 75 ) for d, bs in (
            ( 'Gamma-K-X', ( 'Sigma1', 'Sigma2' ) ),
            ( 'Gamma-X', ( 'sigma1', 'sigma2' ) ) ) for b in bs ] )
    z = np.round( np.linspace( 0, 1, 51 ), 2 )
    calc = []
    for d in DIRS:
        for ( lbl, _ ), e in model_branches( '4nn', d, z ).items():
            calc.append( { 'temperature_K' : 75.0, 'direction' : d,
                           'branch' : lbl, 'xi' : [ float( x ) for x in z ],
                           'energy_meV' : r4( e ) } )
    compare.export_literature(
        'smith1967_bi_4nn', ref_smith,
        'Phonon branches of bismuth calculated from the fourth-neighbour'
        ' axially symmetric force constant model of Smith (Table 13 of the'
        ' publication), fitted there to the phonons measured along the'
        ' trigonal axis by Yarnell et al. 1964, along Gamma-T, Gamma-K-X'
        ' (binary) and Gamma-X, at steps of 0.02 in z.', 'dispersion', calc,
        calculated = True )

def main():
    plt = plots.plt()
    cs = curves()
    cv_fit()
    plot_vdos( plt, cs )
    plot_heatcapacity( plt, cs )
    entropy( cs )
    plot_msd( plt, cs )
    plot_dispersion( plt )
    yarnell_planes()
    measured_top( cs )
    below_cutoff()
    single_crystals()
    epithermal()
    uij_effect()
    datalib()

if __name__ == '__main__':
    main()
