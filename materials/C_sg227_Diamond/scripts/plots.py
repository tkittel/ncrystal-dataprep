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





# Plots for the README: Bragg cross sections of the structures compared, the
# VDOS curves of the file and of the Materials Project (also against the
# measured phonon energies of Warren et al. 1967), msd, heat capacity
# and entropy against NBS Monograph 21 and DeSorbo 1953, and total cross
# sections of carbon above 1 eV against EXFOR. Also the files for
# ncrystal-datalib: validation plots, data from publications and the data
# file with the VDOS of the Materials Project.

import csv
import json

import NCrystal as NC
import numpy as np
from produce import fn, fn_mp, mpid

from ncdataprep import compare, matutils, plots, review

CAL = 4.184

# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (input/corruccini1960_diamond.csv): smoothed Cp of Burk and Friedberg
# 1958, Desnoyers and Morrison 1958 and DeSorbo 1953, per gram (atomic
# weight 12.011). Its H-H0 column is not used (values in cal/mol, see the
# file). Table 3 gives the Debye temperature at 0K as 2200K. The row at 10K
# is 18% above that T^3 law, which the rows from 15 to 40K follow within 3%.
MONO21 = 'NBS Monograph 21'
MASS = 12.011
theta0_mono21 = 2200.0
# Ranges (K) of the rows compared, and temperatures of the entropy.
cp_ranges = ( ( 10, 10 ), ( 15, 40 ), ( 50, 60 ), ( 70, 70 ), ( 80, 100 ),
              ( 120, 140 ), ( 160, 300 ) )
s_at = ( 100, 200, 300 )
# Cp - Cv = T V beta^2 K_T (printed): linear expansion of diamond from R. J.
# Corruccini and J. J. Gniewek, NBS Monograph 29 (1961), Table 2.1 (p. 4,
# data of Thewlis and Davey 1956 from 100K, values below 120K are Grueneisen
# estimates), 1e-6/K, and the bulk modulus (C11+2C12)/3 from the elastic
# constants at room temperature of Migliori et al. 2008 as quoted by
# Tanigaki et al., Nat. Commun. 4 (2013) 2343 (p. 3): C11=1078.6, C12=126.6
# GPa. Adiabatic, which differs from the isothermal by Cp/Cv, negligible
# for diamond. Cp - Cv stays below 0.1% of Cp up to 300K, so Cv is compared with
# Cp directly.
alpha_mono29 = ( ( 100, 120, 140, 160, 180, 200, 220, 240, 260, 273, 280,
                   293, 300 ),
                 ( 0.04, 0.08, 0.14, 0.21, 0.30, 0.40, 0.52, 0.65, 0.78,
                   0.87, 0.92, 1.0, 1.1 ) )
bulk_diamond = ( 1078.6 + 2 * 126.6 ) / 3 * 1e9

# W. DeSorbo, J. Chem. Phys. 21 (1953) 876, Table II: smoothed Cp and S
# (cal/(g-atom K)) of his calorimetry, checked against the page. Rows below
# 40 K left out: the paper calls its data below about 30 K of heuristic
# value only (p. 876), and prints the 25 and 30 K rows in parentheses. It
# states an inaccuracy of perhaps 5% at 70 K and about 30% at 40 K, and the
# entropy at 298.16 K as 0.568(5) cal/(g-atom K) (abstract).
desorbo_T = [ 40, 50, 60, 70, 75, 80, 90, 100, 110, 120, 125, 130, 140, 150,
              160, 170, 175, 180, 190, 200, 210, 220, 225, 230, 240, 250, 260,
              270, 275, 280, 290, 298.16, 300 ]
desorbo_cp = [ 0.0034, 0.0054, 0.0089, 0.0154, 0.0203, 0.0262, 0.0418,
               0.0590, 0.0820, 0.1120, 0.1295, 0.1481, 0.1899, 0.2391,
               0.2941, 0.3516, 0.3829, 0.4156, 0.4842, 0.5584, 0.6382,
               0.7223, 0.7653, 0.8078, 0.8953, 0.9884, 1.0859, 1.1829,
               1.2319, 1.2810, 1.3790, 1.4615, 1.4805 ]
desorbo_TS = [ 50, 75, 100, 125, 150, 175, 200, 225, 250, 275, 298.16, 300 ]
desorbo_S = [ 0.0032, 0.0083, 0.0192, 0.0393, 0.0722, 0.1202, 0.1828, 0.2601,
              0.3524, 0.4596, 0.5684, 0.5775 ]

# COD 2300702 (Houben et al., J. Appl. Cryst. 56 (2023) 633): Uiso of C
# from neutron powder diffraction (time of flight, Rietveld) at 293K. COD
# 2300703 (the same sample, other data) has 0.00050(3) Aa^2.
houben = ( 293.0, 0.001710, 0.000004 )

EXFOR = ( ( '11026005', 'Rayburn and Wollan 1965, diamond dust' ),
          ( '11361002', 'Havens 1952, carbon' ),
          ( '11020003', 'Simpson et al. 1964, carbon' ),
          ( '21144002', 'Egelstaff 1952, natural carbon' ) )
# Shown on the validation page: all but Egelstaff 1952 (3.4% below the
# others on average, with a scatter of 4%).

def files():
    inp, out = matutils.subdir( 'input' ), matutils.subdir( 'output' )
    return ( ( compare.old( 'Xie et al. 1999 (kept)' ), inp / fn ),
             ( compare.candidate( f'Materials Project mp-{mpid}' ),
               out / fn_mp ) )

def plot_structures():
    inp = matutils.subdir( 'input' )
    s = review.structures(
        matutils.subdir( 'results' ) / fn, inp / fn,
        'NCrystal 4.4.6 (COD 9008564, Wyckoff 1963)',
        [ ( 'COD 9012290 (Straumanis and Aka 1951, 293K)',
            inp / 'cod_9012290.cif', None ),
          ( 'COD 9011997 (Hom et al. 1975, 298K)', inp / 'cod_9011997.cif',
            None ),
          ( 'COD 2300702 (Houben et al. 2023, 293K)', inp / 'cod_2300702.cif',
            None ),
          ( f'mp-{mpid} (DFT)', inp / f'mp-{mpid}.cif', None ) ] )
    review.print_distances( s, [ ( 'C', 'C', 4 ) ] )
    review.plot_structures( s, 0, 'Diamond', wl = np.linspace( 0.3, 4.5,
                                                               841 ) )

def plot_vdos():
    E, g, a = compare.mp_phonon_dos( mpid )
    curves = [ ( files()[0][0], { 'C' : compare.full_vdos( files()[0][1] ) } ),
               ( compare.candidate( f'Materials Project mp-{mpid} (pheasy, '
                                    f'a={a:.4f}Aa)' ), { 'C' : ( E, g ) } ) ]
    review.plot_vdos( curves, { 'C' : 1.0 }, 0.18 )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        print( f'{lbl}: mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f}'
               f' meV, weight below 40.5 meV '
               f'{np.trapezoid( g[E <= 0.0405], E[E <= 0.0405] ):.4f}' )

# Warren et al., Phys. Rev. 158 (1967) 805, Tables I and II
# (input/warren1967_table1.csv and ..._table2.csv): phonon frequencies
# along Sigma and Z at 296 K, 1e14 rad/s. HBAR in meV per 1e14 rad/s.
HBAR = 65.82119569

def warren( n ):
    # Rows of Table n (1 or 2) as dicts of floats (None where blank).
    lines = [ ln for ln in ( matutils.subdir( 'input' )
                             / f'warren1967_table{n}.csv' ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    return [ { k : float( v ) if v else None for k, v in r.items() }
             for r in csv.DictReader( lines ) ]

def warren_x():
    # The three distinct energies (meV, with errors) at the zone boundary
    # point X (q/qmax = 1 of Table I), and the highest measured energy (all
    # columns of Tables I and II).
    r = warren( 1 )[-1]
    assert r['q_over_qmax'] == 1.0
    x = sorted( { ( r[k], r[f'err_{k}'] ) for k in ( 'Sigma4', 'Sigma1_A',
                                                      'Sigma3_O' ) } )
    top = max( ( v, r[f'err_{k}'] ) for n in ( 1, 2 ) for r in warren( n )
               for k, v in r.items() if k.startswith( ( 'Sigma', 'Z_' ) )
               and v is not None )
    return [ ( HBAR * v, HBAR * e ) for v, e in x ], ( HBAR * top[0],
                                                       HBAR * top[1] )

def vdos_peaks( E, g ):
    # Energies (meV) of the peaks of a VDOS curve above 50 meV, with a
    # prominence of at least 2% of its maximum (not the wiggles of the
    # digitised curve).
    from scipy.signal import find_peaks
    i = find_peaks( g, prominence = 0.02 * g.max() )[0]
    return 1e3 * E[i][E[i] > 0.05]

def plot_dispersion( plt ):
    # The VDOS curves against the measured energies at X and the highest
    # measured energy (Warren et al. 1967), and the VDOS peaks nearest to
    # the energies at X. The curves have no branches, so only their
    # critical points can be compared.
    x, top = warren_x()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    labels = [ lbl for lbl, _ in files() ]
    for ( lbl, f ), st in zip( files(), compare.styles( labels ),
                               strict = True ):
        E, g = compare.full_vdos( f )
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        pk = vdos_peaks( E, g )
        near = [ pk[np.argmin( abs( pk - v ) )] for v, _ in x ]
        print( f'{lbl}: VDOS peaks [meV] ' + ' '.join(
            f'{v:.1f}' for v in pk ) + '. Nearest to the energies at X of'
            ' Warren et al. 1967: ' + ', '.join(
                f'{p:.1f} ({spct( p / v - 1 )}, {abs( p - v ) / e:.1f}'
                ' sigma)' for p, ( v, e ) in zip( near, x, strict = True ) )
               + f'. Highest energy of the curve {1e3 * E[-1]:.1f} meV.' )
    meas = compare.measured( 'Warren et al. 1967, at X (296K)' )
    for k, ( v, e ) in enumerate( x ):
        ax.axvspan( v - e, v + e, color = '0.85',
                    label = meas if k == 0 else None )
        ax.axvline( v, color = 'k', lw = 0.8 )
    ax.axvline( top[0], color = 'k', lw = 0.8, ls = ':', label = (
        'highest measured energy (Sigma, q/qmax = 0.2)' ) )
    print( 'Warren et al. 1967: energies at X ' + ', '.join(
        f'{v:.1f}({e:.1f})' for v, e in x ) + f' meV, highest measured'
        f' {top[0]:.1f}({top[1]:.1f}) meV' )
    ax.set_xlim( 60, 180 )
    ax.set_ylim( 0, None )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'dispersion.svg' )

def plot_msd():
    review.plot_msd( files(), [ 'C' ], [ ( compare.measured(
        'Houben et al. 2023 (COD 2300702)' ), houben[0],
        { 'C' : houben[1] } ) ], tmax = 1000 )
    for lbl, f in files():
        print( f'{lbl}: msd at 20, 293.15, 600K', ' '.join(
            f'{review.msd_at( f, t )["C"]:.6f}' for t in ( 20, 293.15, 600 ) ),
               'Aa^2' )

def mono21():
    # T (K) and Cp (J/(K mol)) of NBS Monograph 21.
    return compare.mono21( 'corruccini1960_diamond.csv', MASS )[:2]

def mono21_entropy( at ):
    # Entropy (J/(K mol)) at temperatures at from the Cp of NBS Monograph 21:
    # T^3 law below its first row, then the integral of Cp/T, with Cp
    # interpolated linearly in log-log.
    T, cp = mono21()
    Tf = np.geomspace( T[0], T[-1], 4000 )
    y = np.exp( np.interp( np.log( Tf ), np.log( T ), np.log( cp ) ) ) / Tf
    S = cp[0] / 3 + np.concatenate( ( [ 0.0 ], np.cumsum(
        0.5 * ( y[1:] + y[:-1] ) * np.diff( Tf ) ) ) )
    return np.interp( at, Tf, S )

def numbers():
    # Per data file: Cv/Cp-1 at the rows of NBS Monograph 21 (and the
    # smallest and largest in each of cp_ranges), at the rows of DeSorbo
    # 1953, the entropy against NBS Monograph 21 (integrated) and DeSorbo
    # 1953 at s_at (S/S-1, and the change of the phonon energies it implies,
    # positive where the measured entropy is lower), and the Debye
    # temperature at 0K.
    tm, cp = mono21()
    dT = np.asarray( desorbo_T, dtype = float )
    dS = dict( zip( desorbo_TS, CAL * np.asarray( desorbo_S ), strict = True ) )
    at = np.asarray( s_at, dtype = float )
    sm = mono21_entropy( at )
    sd = np.array( [ dS[x] for x in s_at ] )
    out = {}
    for lbl, f in files():
        r = compare.cv_file( f, tm ) / cp - 1
        sc = compare.entropy_file( f, at )
        out[lbl] = {
            'mono21' : r,
            'ranges' : [ ( r[k].min(), r[k].max() ) for k in
                          compare.in_ranges( tm, cp_ranges, closed = True ) ],
            'desorbo' : compare.cv_file( f, dT ) / ( CAL * np.asarray(
                desorbo_cp ) ) - 1,
            's_mono21' : sc / sm - 1,
            'dE_mono21' : compare.softening_file( f, at, sm ),
            's_desorbo' : sc / sd - 1,
            'dE_desorbo' : compare.softening_file( f, at, sd ),
            # The same at 50 K, the lowest row of the entropy of DeSorbo.
            's50' : compare.entropy_file( f, [ 50.0 ] )[0] / dS[50] - 1,
            'dE50' : compare.softening_file( f, [ 50.0 ], [ dS[50] ] )[0],
            'cv50' : compare.cv_file( f, [ 50.0 ] )[0] / ( CAL * desorbo_cp[
                desorbo_T.index( 50 ) ] ) - 1,
            'theta0' : compare.theta0_e2( f ) }
    return out

def plot_thermo( plt ):
    # Cv of the data files against the Cp of NBS Monograph 21 and DeSorbo
    # 1953: Cv/T^3 (with the T^3 law of NBS Monograph 21), Cv/Cp-1, and the
    # phonon energies implied by the entropy (that of DeSorbo 1953, and that
    # integrated from the Cp of NBS Monograph 21).
    T, cp = mono21()
    dT = np.asarray( desorbo_T, dtype = float )
    dcp = CAL * np.asarray( desorbo_cp )
    dTS = np.asarray( desorbo_TS, dtype = float )
    dS = CAL * np.asarray( desorbo_S )
    TS = T[T >= 50]
    SM = mono21_entropy( TS )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.geomspace( 8, 320, 200 )
    sts = compare.styles( [ lb for lb, _ in files() ] )
    for ( lbl, f ), st in zip( files(), sts, strict = True ):
        axs[0].plot( Tc, 1e6 * compare.cv_file( f, Tc ) / Tc**3,
                     label = f'{lbl}, Debye temperature at 0K '
                     f'{compare.theta0_e2( f ):.0f}K', **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ), 'o',
                     ms = 3, mfc = 'none', color = st['color'] )
        axs[1].plot( dT, 100 * ( compare.cv_file( f, dT ) / dcp - 1 ), 'x',
                     ms = 3, color = st['color'] )
        axs[2].plot( TS, 100 * compare.softening_file( f, TS, SM ), 'o',
                     ms = 3, mfc = 'none', color = st['color'] )
        axs[2].plot( dTS, 100 * compare.softening_file( f, dTS, dS ), 'x',
                     ms = 3, color = st['color'] )
    axs[0].axhline( 1e6 * compare.debye_t3( theta0_mono21 ),
                    color = 'k', ls = ':', lw = 1, label = f'T^3 law of '
                    f'{MONO21}, Debye temperature at 0K '
                    f'{theta0_mono21:.0f}K' )
    axs[0].plot( T, 1e6 * cp / T**3, 'ko', ms = 3, mfc = 'none',
                 label = compare.measured( f'{MONO21} (Cp, o)' ) )
    axs[0].plot( dT, 1e6 * dcp / dT**3, 'kx', ms = 3,
                 label = compare.measured( 'DeSorbo 1953 (Cp, x)' ) )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Cv / T^3 [uJ/(K^4 mol)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_ylim( -40, 40 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_ylim( -20, 5 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( Tc[0], Tc[-1] )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[2].set_title( f'o: {MONO21} (S from Cp), x: DeSorbo 1953 (S)',
                      loc = 'left', fontsize = 7 )
    plots.save( fig, 'thermo.svg' )

def print_thermo( n ):
    T, cp = mono21()
    print( f'{MONO21}: S at 298.16K from Cp {mono21_entropy( 298.16 ):.4f}, '
           f'DeSorbo 1953 {CAL * 0.5684:.4f} J/(K mol)' )
    print( f'{MONO21} against DeSorbo 1953, Cp/Cp-1 at', ', '.join(
        f'{t:g}K {spct( c / ( CAL * d ) - 1 )}' for t, c in zip(
            T, cp, strict = True ) for t2, d in zip(
                desorbo_T, desorbo_cp, strict = True ) if t2 == t ) )
    for lbl, d in n.items():
        print( f'{lbl}: Debye temperature at 0K {d["theta0"]:.0f}K '
               f'(NBS Monograph 21: {theta0_mono21:.0f}K)' )
        print( f'  Cv/Cp-1 ({MONO21}) at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( T, d['mono21'],
                                                    strict = True ) ) )
        print( '  ranges:', ', '.join(
            f'{lo}-{hi}K {spct( a )} to {spct( b )}' for ( lo, hi ), ( a, b )
            in zip( cp_ranges, d['ranges'], strict = True ) ) )
        print( '  Cv/Cp-1 (DeSorbo 1953) at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( desorbo_T, d['desorbo'],
                                                    strict = True ) ) )
        for k in ( 'mono21', 'desorbo' ):
            print( f'  S/S-1 and phonon energies from it ({k}):', ', '.join(
                f'{t:g}K {spct( s )} {100 * x:+.2f}%' for t, s, x in zip(
                    s_at, d[f's_{k}'], d[f'dE_{k}'], strict = True ) ) )
    ta, al = ( np.asarray( x, dtype = float ) for x in alpha_mono29 )
    d = compare.cp_minus_cv( files()[0][1], ta, 3e-6 * al, bulk_diamond )
    cpa = np.interp( ta, T, cp )
    print( f'Cp - Cv (NBS Monograph 29, K={bulk_diamond / 1e9:.1f}GPa) at',
           ', '.join( f'{t:g}K {x:.2e} J/(K mol) {100 * x / c:.3f}%'
                      for t, x, c in zip( ta, d, cpa, strict = True )
                      if t in ( 100, 200, 260, 300 ) ) )
    T = [ 20, 30, 50, 100, 200 ]
    c = { lbl : compare.cv_file( f, T ) for lbl, f in files() }
    a, b = c.values()
    print( 'Cv of the file over that of the Materials Project at',
           ', '.join( f'{t}K {x / y - 1:+.3f}' for t, x, y in zip(
               T, a, b, strict = True ) ) )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def plot_xs_exfor( plt ):
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    Em = np.geomspace( 0.05, 1000, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), lw = 1,
                 color = 'k', label = f'{fn}, 293.15K' )
    for i, ( s, lbl ) in enumerate( EXFOR ):
        E, xs, _ = compare.exfor( s )
        r = xs / compare.total_xs( m, NC.ekin2wl( E ) )
        axs[0].plot( E, xs, 'o', ms = 3, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        axs[1].plot( E, r, 'o', ms = 3, color = f'C{i}' )
        sel = ( E >= 1 ) & ( E <= 100 )
        if sel.any():
            print( f'EXFOR {s} ({lbl}): data/file from 1 to 100 eV mean '
                   f'{r[sel].mean():.4f}, std {r[sel].std():.4f} '
                   f'({sel.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, 8 )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.9, 1.1 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    print( f'{fn}: total cross section at 1, 10 eV', ' '.join(
        f'{x:.4f}' for x in compare.total_xs( m, NC.ekin2wl(
            np.array( [ 1.0, 10.0 ] ) ) ) ), 'b' )

def validation():
    n = numbers()
    f, m = ( n[lbl] for lbl, _ in files() )
    rg = lambda d, k: ( abs( d['ranges'][k][0] ), # noqa: E731
                        abs( d['ranges'][k][1] ) )
    span = lambda d, k: '{} to {}'.format( # noqa: E731
        *( pct( x ) for x in sorted( rg( d, k ) ) ) )
    T = mono21()[0]
    low = ( T >= 15 ) & ( T <= 60 )
    lo60 = ( f'{pct( f["mono21"][low].min() )} to'
             f' {pct( f["mono21"][low].max() )}' )
    i300 = s_at.index( 300 )
    sm = mono21_entropy( 300.0 )
    reason = (
        f'The phonon spectrum of the Materials Project (mp-{mpid}, pheasy,'
        f' DFT): the same mean squared displacement at 293 K as {fn}'
        ' (0.00181 Aa^2), but its heat capacity is'
        f' {span( m, 6 )} above the Cp of {MONO21} from 160 to 300 K, which'
        ' a harmonic heat capacity can not exceed, and its entropy at 300 K'
        f' {pct( m["s_mono21"][i300] )} above. At 15 to 40 K it is'
        f' {span( m, 1 )} below (Debye temperature at 0 K'
        f' {m["theta0"]:.0f} K against {theta0_mono21:.0f} K).' )
    cp_comment = (
        f'{MONO21} (Corruccini and Gniewek 1960): smoothed Cp from the'
        ' calorimetry of Burk and Friedberg 1958, Desnoyers and Morrison 1958'
        ' and DeSorbo 1953, from 15 K (stated accuracy at best 1% up to 20 K'
        f' and 0.2% above 40 K). The harmonic heat capacity of {fn} is'
        f' {span( f, 6 )} below from 160 to 300 K (Cp - Cv of diamond is'
        ' below 0.1% there), so its phonons are slightly too stiff at room'
        f' temperature, and within {pct( max( rg( f, 5 ) ) )} at 120 to 140'
        f' K. At 15 to 60 K it is {lo60} above, which a harmonic'
        ' heat capacity can not be: there it comes from the modes below'
        ' 40.5 meV, where NCrystal extends the curve as E^2, with a Debye'
        f' temperature at 0 K of {f["theta0"]:.0f} K against'
        f' {theta0_mono21:.0f} K of the T^3 law of the publication. These'
        ' modes carry little of the mean squared displacement (within 1.4%'
        ' of that of the Materials Project at all temperatures). The'
        f' Materials Project spectrum is {span( m, 6 )} above from 160 to'
        f' 300 K and {span( m, 1 )} below from 15 to 40 K (Debye temperature'
        f' at 0 K {m["theta0"]:.0f} K). The smoothed values of DeSorbo 1953'
        f' alone (on request) differ from those of {MONO21} by up to 21% at'
        ' 40 to 90 K, where his stated inaccuracy is 5 to 30%.' )
    s_comment = (
        'DeSorbo 1953, from his measured heat capacity, 50 to 300 K:'
        f' {fn} is {pct( f["s_desorbo"][i300] )} below it at 300 K, which'
        f' corresponds to phonon energies'
        f' {100 * abs( f["dE_desorbo"][i300] ):.1f}% too high on average.'
        f' The entropy integrated from the Cp of {MONO21} is'
        f' {pct( sm / ( CAL * desorbo_S[-1] ) - 1 )} lower at 300 K: {fn} is'
        f' {pct( f["s_mono21"][i300] )} below that, the Materials Project'
        f' spectrum {pct( m["s_mono21"][i300] )} above. Below 150 K the'
        ' entropy is less than 0.3 J/(K mol) and tests little: at 50 K'
        f' {fn} is {pct( f["s50"] )} below that of DeSorbo, which would mean'
        f' phonon energies {100 * abs( f["dE50"] ):.1f}% too high, while its'
        f' Cv is {pct( f["cv50"] )} above his Cp there, which would mean them'
        ' too low.' )
    return f"""\
# Validation of {fn} against measured total cross sections,
# displacements, heat capacity and entropy.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project mp-{mpid}"
reason = {q( reason )}
extra = true

[[plot]]
kind = "total_xs"
title = "epithermal neutrons"
cfg = [""]
comment = "Bulk diamond has no measured total cross sections in EXFOR at \
thermal energies (those of nanodiamond powders are dominated by small \
angle scattering and hydrogen). Above 1 eV the phonons no longer matter, \
and the cross sections of other forms of carbon test the scattering \
length: the diamond dust of Rayburn and Wollan 1965 is 0.4% above \
C_sg227_Diamond.ncmat at 1.44 eV, Havens 1952 0.2% above and Simpson et al. \
1964 0.6% below on average from 1 to 100 eV. Neutron-electron scattering, \
which NCrystal leaves out, adds about 0.2% at these energies."
xmin = 0.5
xmax = 1000

[[plot.data]]
exfor = "11026005"
note = "diamond dust"

[[plot.data]]
exfor = "11361002"

[[plot.data]]
exfor = "11020003"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "The only measured value found: Houben et al. 2023 refined \
0.00171 Aa^2 at 293 K from neutron powder diffraction, 5% below \
C_sg227_Diamond.ncmat (0.00181 Aa^2). A second refinement of the same \
sample (other detector data, COD 2300703) gave 0.00050(3) Aa^2, so the \
uncertainty is far larger than the 0.000004 Aa^2 stated."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "houben2023_diamond"
element = "C"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = 300

[[plot.data]]
literature = "corruccini1960_diamond"
gamma = [0, 0]

[[plot.data]]
literature = "desorbo1953_diamond"
extra = true
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "desorbo1953_diamond_entropy"
gamma = [0, 0]

[[plot.data]]
literature = "corruccini1960_diamond_entropy"
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of diamond in numbers was \
found: the phonon dispersion was measured by Warren et al. 1967, and the \
spectra derived from it are only in figures."
"""

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title, 'publication' :
             publication, 'year' : year, 'doi' : doi }

def datalib():
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    cref = ref( [ 'R.J.Corruccini', 'J.J.Gniewek' ], 'Specific heats and'
                ' enthalpies of technical solids at low temperatures: a'
                ' compilation from the literature', 'NBS Monograph 21 (1960)',
                1960, '10.6028/NBS.MONO.21' )
    T, cp = mono21()
    k = T >= 15
    r4 = lambda v: [ float( f'{x:.4g}' ) for x in v ] # noqa: E731
    compare.export_literature(
        'corruccini1960_diamond', cref,
        'Heat capacity of diamond from 15 to 300 K, smoothed values of Table'
        ' 4 of the publication (J/(g K), multiplied by 12.011 g/mol) from the'
        ' measurements of Burk and Friedberg 1958, Desnoyers and Morrison'
        ' 1958 and DeSorbo 1953. Stated accuracy at best about 1% up to 20 K'
        ' and 0.2% above 40 K. The row at 10 K is left out: it is 18% above'
        ' the T^3 law of Table 3 of the publication (Debye temperature 2200 K,'
        ' up to 50 K), which the rows from 15 to 40 K follow within 3%.'
        ' The enthalpy of Table 4 is not used: it is 2.87 times the integral'
        ' of its heat capacity (12.011/4.184, values in cal/mol).',
        'heat_capacity', [ { 'temperatures_K' : T[k],
                             'cp_J_per_K_mol' : r4( cp[k] ) } ] )
    k = T >= 50
    compare.export_literature(
        'corruccini1960_diamond_entropy', cref,
        'Entropy of diamond from 50 to 300 K, integrated from the heat'
        ' capacities of Table 4 of the publication (Cp/T, with Cp'
        ' interpolated linearly in log-log, and as T^3 below 10 K).'
        f' S(298.16 K) = {mono21_entropy( 298.16 ):.3f} J/(K mol), against'
        f' {CAL * 0.5684:.3f} J/(K mol) of DeSorbo 1953.',
        'entropy', [ { 'temperatures_K' : T[k],
                       's_J_per_K_mol' : r4( mono21_entropy( T[k] ) ) } ],
        calculated = True )
    dref = ref( [ 'W.DeSorbo' ], 'Specific heat of diamond at low '
                'temperatures', 'The Journal of Chemical Physics 21 (1953) '
                '876-880', 1953, '10.1063/1.1699050' )
    origin = ( ' of diamond (about 80 g of fragmented boart), from adiabatic'
               ' calorimetry from 20 to 300 K, as smoothed in Table II of the'
               ' publication, converted from cal/(g-atom K) with 1 cal ='
               ' 4.184 J. The rows at 25 and 30 K are left out: the'
               ' publication calls its data below about 30 K of heuristic'
               ' value only, and states an inaccuracy of perhaps 5% at 70 K'
               ' and about 30% at 40 K.' )
    j = lambda v: [ float( f'{CAL * x:.5g}' ) for x in v ] # noqa: E731
    compare.export_literature(
        'desorbo1953_diamond', dref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : desorbo_T,
                             'cp_J_per_K_mol' : j( desorbo_cp ) } ] )
    compare.export_literature(
        'desorbo1953_diamond_entropy', dref, 'Entropy' + origin + ' The'
        ' abstract gives 0.568(5) cal/(g-atom K) at 298.16 K.', 'entropy',
        [ { 'temperatures_K' : desorbo_TS, 's_J_per_K_mol' : j( desorbo_S ) }
          ] )
    compare.export_literature(
        'houben2023_diamond', ref( [ 'A.Houben', 'Y.Meinerzhagen',
                                     'N.Nachtigall', 'P.Jacobs',
                                     'R.Dronskowski' ], 'POWTEX visits '
                                   'POWGEN', 'Journal of Applied '
                                   'Crystallography 56 (2023) 633-642', 2023,
                                   '10.1107/S1600576723002819' ),
        'Isotropic displacement Uiso of C in diamond powder at 293 K, from a '
        'Rietveld refinement of neutron time-of-flight data (POWTEX detector '
        'at POWGEN), as in Crystallography Open Database entry 2300702. The '
        'refinement of other data of the same sample (entry 2300703, '
        'Uiso 0.00050(3) Aa^2, and a cell 0.14% larger than all other '
        'measurements) is left out.', 'msd',
        [ { 'temperatures_K' : [ houben[0] ], 'msd_AA2' : [ houben[1] ],
            'msd_err_AA2' : [ houben[2] ] } ], terms = 'CC0-1.0',
        stated_at = 'https://www.crystallography.net/cod/' )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos()
    plot_dispersion( plt )
    plot_msd()
    plot_thermo( plt )
    print_thermo( numbers() )
    plot_xs_exfor( plt )
    datalib()

if __name__ == '__main__':
    main()
