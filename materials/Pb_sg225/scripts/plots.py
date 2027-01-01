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
# VDOS of the candidates (proposed: force constants fitted to the
# frequencies of Stedman et al. 1967 at 80K, scaled to the measured entropy
# at 298.15K; the same unscaled and scaled to the msd of Butt et al. 1988,
# the force constants of Gilat 1965, and the curve of NCrystal 4.4.6),
# heat capacity against the measured values compiled by Stedman et al. and
# NIST-JANAF, the softening of the phonons from the entropy and from the
# measured frequency shifts, msd against Lisher 1976, Butt et al. and the
# model of Sears and Shelley 1991 (and the anharmonic terms of Day, Mullen
# and Shukla 1995), phonon branches against the frequencies of Stedman et
# al., total cross sections, and measured ones from EXFOR. Also the
# validation plots and data for ncrystal-datalib. Prints the numbers quoted
# in the README and the headers.

import NCrystal as NC
import numpy as np
import produce
from produce import butt_B, butt_dB, electronic_entropy, fn, mass, table
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

from ncdataprep import bvk, compare, matutils, plots

out = matutils.subdir( 'output' )
inp = matutils.subdir( 'input' )
THZ = 4.135667696 # meV per THz
RADS = 1e10 * bvk.HBAR / bvk.MEV # meV per 10^10 rad/s

# Stedman et al. 1967 (Phys. Rev. 162, 549), p. 557: the constant a of the
# frequency shifts at constant pressure measured from 80 to 300K (relative
# shift -a times the thermal energy of the lattice), 4.8e-6 mol/J.
stedman_a = 4.8e-6

# Directions of the measurements of Stedman et al., as named in
# ncrystal-datalib: q = xi times the vector (units 2pi/a, the order of the
# components as in their Table I, which lists q1 <= q2 <= q3), the largest
# xi of the table, the polarisations of the branches (eigenvectors by
# symmetry along each direction, T doubly degenerate) and the rows of
# Table I on the line. Along [0,xi,xi] (through K at xi=0.75 to X at xi=1)
# T1 is polarised along [1,0,0] (slope from c44), T2 along [0,1,-1] (slope
# from c' = (c11-c12)/2).
directions = {
    'Gamma-X' : ( ( 0, 0, 1 ), 1.0,
                  ( ( 'L', ( 0, 0, 1 ) ), ( 'T', ( 1, 0, 0 ) ) ),
                  lambda k : ( 0, 0, k ) ),
    'Gamma-K-X' : ( ( 0, 1, 1 ), 1.0,
                    ( ( 'L', ( 0, 1, 1 ) ), ( 'T1', ( 1, 0, 0 ) ),
                      ( 'T2', ( 0, 1, -1 ) ) ),
                    lambda k : ( 0, k, k ) ),
    'Gamma-L' : ( ( 1, 1, 1 ), 0.5,
                  ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ),
                  lambda k : ( k, k, k ) ) }

def floats( name ):
    # Columns of a CSV table in input/ as float arrays (nan where empty).
    rows = table( name )
    return { k : np.array( [ float( r[k] or 'nan' ) for r in rows ] )
             for k in rows[0] }

def table3():
    return floats( 'stedman1967_table3.csv' )

def ce( T ):
    # Electronic heat capacity of Table III of Stedman et al. (linear
    # between its rows).
    t = table3()
    ok = ~np.isnan( t['Ce'] )
    return np.interp( T, np.concatenate( ( [ 0.0 ], t['T'][ok] ) ),
                      np.concatenate( ( [ 0.0 ], t['Ce'][ok] ) ) )

def measured_cp():
    # Measured Cp - Ce compiled in Table III of Stedman et al. (4 to 500K):
    # T, Cp - Ce, and Cp - Cv (from their measured Cv - Ce).
    t = table3()
    ok = ~np.isnan( t['Cp-Ce_expt'] )
    return ( t['T'][ok], t['Cp-Ce_expt'][ok],
             ( t['Cp-Ce_expt'] - t['Cv-Ce_expt'] )[ok] )

def janaf():
    # T, Cp and S of NIST-JANAF Pb-002 up to the melting point.
    return compare.janaf( 'Pb-002' )

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (Pb: nu_m 2.22 THz, T_m
    # 107K, f_-2 4.439, f_2 0.456), above T=0.2 T_m, from the frequency
    # distribution of Stedman et al. 1967 at 80K.
    y = np.asarray( T ) / 107
    J = 2 * 4.439 * y + 1 / ( 6 * y ) - 0.456 / ( 360 * y**3 )
    return 39.904 * J / ( 207.2 * 2.22 ) / ( 8 * np.pi**2 )

def day_msd( T, theta = 83.0, m2 = 61e-9, m3 = 3.8e-11 ):
    # msd (Aa^2) of Eq. 2 of J. T. Day, J. G. Mullen and R. C. Shukla, Phys.
    # Rev. B 52 (1995) 168, with the parameters of Pb of their Table I
    # (input/day1995_table1.csv). Their data are changes relative to room
    # temperature, so only differences of this function are measured.
    hb2 = 3 * 1.054571817e-34**2 / ( mass * 1.66053907e-27 * 1.380649e-23 )
    T = np.asarray( T, dtype = float )
    return 1e20 * hb2 * T / theta**2 + m2 * T**2 + m3 * T**3

def stedman_points():
    # Measured (italic) frequencies of Table I on the symmetry lines:
    # {direction: (xi, [sorted energies (meV), decreasing, nan where
    # interpolated])}.
    rows = table( 'stedman1967_table1.csv' )
    res = {}
    for name, ( *_, qk ) in directions.items():
        xs, es = [], []
        for r in rows:
            q = tuple( int( r[k] ) for k in ( 'q1', 'q2', 'q3' ) )
            for k in range( 1, 11 ):
                if q == qk( k ):
                    xs.append( k / 10 )
                    es.append( [ float( r[f'w{i}'] ) * RADS
                                 if r[f'w{i}_flag'] == 'm' else np.nan
                                 for i in ( 1, 2, 3 ) ] )
        res[name] = ( np.array( xs ), np.array( es ) )
    return res

def stedman_all():
    # All wave vectors, frequencies (meV) and measured flags of Table I.
    rows = table( 'stedman1967_table1.csv' )
    q = np.array( [ [ int( r[k] ) for k in ( 'q1', 'q2', 'q3' ) ]
                    for r in rows ] ) / 10
    w = np.array( [ [ float( r[f'w{i}'] ) for i in ( 1, 2, 3 ) ]
                    for r in rows ] ) * RADS
    m = np.array( [ [ r[f'w{i}_flag'] == 'm' for i in ( 1, 2, 3 ) ]
                    for r in rows ] )
    return q, w, m

lbl_old = compare.old( 'Gilat 1965 (calculated, digitised)' )
lbl_prop = compare.proposed( 'fit to Stedman et al. 1967 (80K), scaled'
                             ' to the entropy at 298K' )
lbl_80k = compare.candidate( 'fit to Stedman et al. 1967 (80K)' )
lbl_butt = compare.candidate( 'fit to Stedman et al. 1967 (80K), scaled to'
                              ' the msd of Butt et al. 1988' )
lbl_gilat = compare.candidate( 'force constants of Gilat 1965 (100K)' )

def files():
    # Label and path of each candidate data file.
    return [ ( lbl_old, inp / fn ), ( lbl_prop, out / fn ),
             ( lbl_80k, out / fn.replace( '.ncmat', '_80k.ncmat' ) ),
             ( lbl_butt, out / fn.replace( '.ncmat', '_butt.ncmat' ) ),
             ( lbl_gilat, out / fn.replace( '.ncmat', '_gilat.ncmat' ) ) ]

def msd_of( f, t ):
    return NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd

def curves():
    # Label, VDOS (E in eV, g), msd(T), Cv(T) and S(T) of each candidate.
    res = []
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        res.append( ( lbl, ( E, g ), lambda t, f = f: msd_of( f, t ),
                      lambda t, c = ( E, g ): compare.cv( *c, t ),
                      lambda t, c = ( E, g ): compare.entropy( *c, t ) ) )
    return res

def styled( cs ):
    return zip( cs, compare.styles( [ c[0] for c in cs ] ), strict = True )

def plot_structures( plt ):
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    cs = [ ( 'data file, COD 9008477 (Wyckoff 1963, a=4.9505)', new, '-' ),
           ( 'COD 9012004 (Straumanis 1949, 25C, a=4.95004)',
             cif( 'cod_9012004.cif' ), '--' ),
           ( 'mp-20483 (DFT, a=4.9895)', cif( 'mp-20483.cif' ), ':' ) ]
    wl = np.linspace( 0.5, 6.5, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in cs:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
        si = m.info.structure_info
        print( f'{lbl}: volume per atom '
               f'{si["volume"] / si["n_positions"]:.3f} Aa^3, density'
               f' {m.info.density:.4f} g/cm3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Pb at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, ( E, g ), *_ ), st in styled( cs ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.3f} meV, highest'
               f' {1e3 * E[g > 0].max():.2f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 10.5 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'vdos.svg' )

def plot_heatcapacity( plt, cs ):
    # Cv of the candidates against the measured Cp - Ce compiled by Stedman
    # et al. (and NIST-JANAF Cp minus their Ce), and the ratio. Printed:
    # Cv/(Cp - Ce) - 1, and Cv/(Cv - Ce) - 1 with their Cv from expansion
    # data.
    Ts, cps, dcv = measured_cp()
    Tj, cpj, _ = janaf()
    Tj, cpj = Tj[Tj > 0], cpj[Tj > 0]
    T = np.geomspace( 2, 500, 200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, _, _, cv, _ ), st in styled( cs ):
        axs[0].plot( T, [ cv( t ) for t in T ], label = lbl, **st )
        c = np.array( [ cv( t ) for t in Ts ] )
        axs[1].plot( Ts, 100 * ( c / cps - 1 ), **st )
        print( f'{lbl}: Cv/(Cp-Ce)-1 (Stedman et al., measured) at',
               ' '.join( f'{t:g}K {100 * ( x / y - 1 ):+.1f}%' for t, x, y in
                         zip( Ts, c, cps, strict = True )
                         if t in ( 4, 10, 15, 20, 30, 50, 100, 200, 300 ) ),
               '; Cv/(Cv-Ce)-1 at', ' '.join(
                   f'{t:g}K {100 * ( x / ( y - d ) - 1 ):+.1f}%'
                   for t, x, y, d in zip( Ts, c, cps, dcv, strict = True )
                   if t in ( 100, 200, 300 ) ) )
    lm = compare.measured( 'Cp - Ce, as compiled by Stedman et al. 1967' )
    axs[0].plot( Ts, cps, 'ko', mfc = 'none', ms = 3, label = lm )
    axs[1].plot( Ts, np.zeros_like( Ts ), 'ko', mfc = 'none', ms = 3 )
    lj = 'Cp - Ce, NIST-JANAF Pb-002 (evaluation)'
    axs[0].plot( Tj, cpj - ce( Tj ), 'k^', mfc = 'none', ms = 3, label = lj )
    axs[1].plot( Tj, 100 * ( ( cpj - ce( Tj ) ) / np.interp(
        Tj, Ts, cps ) - 1 ), 'k^', mfc = 'none', ms = 3 )
    axs[1].plot( Ts, 100 * ( ( cps - dcv ) / cps - 1 ), 'kx', ms = 3,
                 label = 'Cv - Ce from the measured Cp (Stedman et al.)' )
    print( 'Cp-Cv of Stedman et al. at 100, 200, 300K:', ' '.join(
        f'{d:.2f}' for t, d in zip( Ts, dcv, strict = True )
        if t in ( 100, 200, 300 ) ), 'J/(K mol)' )
    cpt = np.interp( Tj, Ts, cps ) + ce( Tj )
    print( 'NIST-JANAF Cp against Stedman et al. (Cp-Ce + Ce) at 100, 200,'
           ' 300K:', ' '.join( f'{100 * ( c / d - 1 ):+.1f}%'
                               for t, c, d in zip( Tj, cpj, cpt,
                                                   strict = True )
                               if t in ( 100, 200, 300 ) ) )
    t = np.linspace( Ts[0], 298.15, 30001 )
    sm = cps[0] / 3 + np.trapezoid( PchipInterpolator( Ts, cps )( t ) / t, t )
    sj = janaf()[2][janaf()[0] == 298.15][0] - electronic_entropy( 298.15 )
    print( f'entropy at 298.15K from Cp - Ce of Stedman et al. (T^3 below'
           f' {Ts[0]:g}K, pchip above): {sm:.2f} J/(K mol), NIST-JANAF minus'
           f' Ce {sj:.2f}, {100 * ( sm / sj - 1 ):+.1f}%' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 3e-2, 40 )
    axs[0].set_ylabel( 'Cv, and Cp - Ce [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6.5, loc = 'lower right' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylim( -25, 25 )
    axs[1].set_xlim( 2, 500 )
    axs[1].set_ylabel( 'Against Cp - Ce\nof Stedman et al. [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].legend( frameon = False, fontsize = 6.5, loc = 'lower left' )
    plots.save( fig, 'heatcapacity.svg' )

def thermal_energy( E, g, T ):
    # Thermal energy of the lattice (J/mol, without zero point motion).
    x = E[1:] / ( compare.KB * T )
    return 3 * compare.R * T * np.trapezoid(
        np.concatenate( ( [ 1.0 ], x / np.expm1( x ) ) ) * g, E )

def plot_softening( plt, cs ):
    # Mean change of the phonon energies against the curve fitted at 80K:
    # from the measured entropy (NIST-JANAF, electronic entropy from Ce of
    # Stedman et al., or from gamma T with the gamma of 3.0e-3 measured
    # at low temperatures), and from the frequency shifts measured by
    # Stedman et al. (-a times the change of the thermal energy from 80K).
    E, g = next( c[1] for c in cs if c[0] == lbl_80k )
    Tj, _, Sj = janaf()
    keep = ( Tj >= 50 )
    Tj, Sj = Tj[keep], Sj[keep]
    se = np.array( [ electronic_entropy( t ) for t in Tj ] )
    d1 = compare.softening( E, g, Tj, Sj - se )
    d2 = compare.softening( E, g, Tj, Sj, 3.0e-3 )
    T = np.linspace( 80, 600, 100 )
    e80 = thermal_energy( E, g, 80 )
    ds = -stedman_a * ( np.array( [ thermal_energy( E, g, t ) for t in T ] )
                        - e80 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    ax.plot( Tj, 100 * d1, 'ko', ms = 3, label = compare.measured(
        'entropy, NIST-JANAF, Ce of Stedman et al. removed' ) )
    ax.plot( Tj, 100 * d2, 'ks', mfc = 'none', ms = 3, label = compare.measured(
        'entropy, NIST-JANAF, gamma T removed (gamma 3.0e-3)' ) )
    ax.plot( T, 100 * ds, 'k-', lw = 1, label = compare.measured(
        'frequency shifts from 80 K, Stedman et al. 1967' ) )
    for ( lbl, ( Ec, gc ), *_ ), st in styled( cs ):
        if lbl in ( lbl_prop, lbl_butt, lbl_gilat ):
            d = compare.softening( E, g, [ 298.15 ], [ compare.entropy(
                Ec, gc, 298.15 ) ] )[0]
            ax.axhline( 100 * d, label = lbl, **st )
    ax.axhline( 0, label = lbl_80k, **compare.style( lbl_80k ) )
    sm = Sj[Tj == 298.15][0] - electronic_entropy( 298.15 )
    for lbl, ( Ec, gc ), *_ in cs:
        sc = compare.entropy( Ec, gc, 298.15 )
        print( f'{lbl}: entropy at 298.15K {sc:.2f} J/(K mol),'
               f' {100 * ( sc / sm - 1 ):+.1f}% against the measured'
               f' {sm:.2f} (NIST-JANAF, Ce of Stedman et al. removed)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Phonon energies against\nthe fit at 80K [%]' )
    ax.set_xlim( 0, 620 )
    ax.legend( frameon = False, fontsize = 6.5, loc = 'lower left' )
    plots.save( fig, 'softening.svg' )
    for t, x, y in zip( Tj, d1, d2, strict = True ):
        if t in ( 100, 200, 298.15, 400, 500, 600 ):
            print( f'softening against the fit at 80K at {t:g}K: entropy'
                   f' {100 * x:+.2f}% (Ce of Stedman et al.), {100 * y:+.2f}%'
                   ' (gamma 3.0e-3), frequency shifts'
                   f' {100 * np.interp( t, T, ds ):+.2f}%' )
    print( f'electronic entropy at 298.15K: {electronic_entropy( 298.15 ):.3f}'
           ' J/(K mol) from Ce of Stedman et al.,'
           f' {3.0e-3 * 298.15:.3f} with gamma 3.0e-3' )

def plot_msd( plt, cs ):
    T = np.linspace( 2, 600, 120 )
    mb = butt_B / ( 8 * np.pi**2 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _, msd, _, _ ), st in styled( cs ):
        ax.plot( T, [ msd( t ) for t in T ], label = lbl, **st )
        print( f'{lbl}: msd at 20, 80, 293.15K', ' '.join(
            f'{msd( t ):.5f}' for t in ( 20, 80, 293.15 ) ), 'Aa^2, at 293K'
            f' {100 * ( msd( 293 ) / mb - 1 ):+.1f}% against Butt et al.'
            f' ({( msd( 293 ) - mb ) / ( butt_dB / ( 8 * np.pi**2 ) ):+.1f}'
            f' sd), {100 * ( msd( 293 ) / sears_msd( 293 ) - 1 ):+.1f}%'
            ' against Sears and Shelley' )
    ax.errorbar( [ 293 ], [ mb ], [ butt_dB / ( 8 * np.pi**2 ) ], fmt = 'ko',
                 ms = 4, label = compare.measured( 'B / (8 pi^2), Butt et al.'
                                                   ' 1988' ) )
    TL, BL = produce.lisher()
    ml = BL / ( 8 * np.pi**2 )
    dml = produce.lisher_dB / ( 8 * np.pi**2 )
    ax.errorbar( TL, ml, dml, fmt = 'kD', ms = 3.5,
                 mfc = 'none', label = compare.measured(
                     'B / (8 pi^2), Lisher 1976 (neutrons, TDS corrected)' ) )
    ts = np.array( [ 50, 100, 200, 293, 400, 500 ] )
    ax.plot( ts, sears_msd( ts ), 'ks', ms = 4, mfc = 'none',
             label = 'model of Sears and Shelley 1991 (calculated)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 600 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    print( f'Butt et al.: msd {mb:.5f}({butt_dB / ( 8 * np.pi**2 ):.5f}) Aa^2;'
           f' Sears and Shelley at 293K: msd {sears_msd( 293 ):.5f} Aa^2' )
    print( 'Lisher 1976: msd', ' '.join(
        f'{t:g}K {m:.5f}' for t, m in zip( TL, ml, strict = True ) ),
           f'(+-{dml:.5f}) Aa^2; Butt et al. at 293K'
           f' {100 * ( mb / ml[0] - 1 ):+.1f}% against Lisher at 296K;'
           ' Sears and Shelley at 296K'
           f' {100 * ( sears_msd( 296 ) / ml[0] - 1 ):+.1f}%' )
    for ( lbl, _, msd, _, _ ) in cs:
        print( f'{lbl}: msd against Lisher 1976 at', ' '.join(
            f'{t:g}K {100 * ( msd( t ) / m - 1 ):+.1f}%'
            for t, m in zip( TL, ml, strict = True ) ),
               '; Lisher above the curve at', ' '.join(
                   f'{t:g}K {100 * ( m / msd( t ) - 1 ):+.0f}%'
                   for t, m in zip( TL, ml, strict = True ) ),
               f'; at 296K {msd( 296 ):.5f} Aa^2' )
    for t in ( 396, 507, 550 ):
        dp = cs[1][2]( t ) - cs[1][2]( 296 )
        print( f'msd rise from 296 to {t}K: Lisher'
               f' {np.interp( t, TL, ml ) - ml[0]:.4f}, Day et al. (Table I)'
               f' {day_msd( t ) - day_msd( 296 ):.4f}, proposal {dp:.4f} Aa^2' )
    rows = table( 'peng1996_table1_pb.csv' )
    mp = next( float( r['B'] ) for r in rows if float( r['T'] ) == 293 ) / (
        8 * np.pi**2 )
    print( f'Peng et al. 1996 at 293K: msd {mp:.5f} Aa^2,', ', '.join(
        f'{100 * ( mp / msd( 293 ) - 1 ):+.1f}% against {lbl}'
        for ( lbl, _, msd, _, _ ) in cs[1:3] ) )
    print( f'Day et al. (Table I) at 296K: {day_msd( 296 ):.4f} Aa^2, harmonic'
           ' term alone', ' '.join( f'{day_msd( 296, th, 0, 0 ):.4f}'
                                    for th in ( 73, 83, 93 ) ),
           '(Theta 73, 83, 93K)' )

def branches( shells, name, xi, s = 1.0 ):
    # Energies (meV) of the branches of a force constant model along a
    # direction at xi, scaled by s: {label: array}. Each polarisation of
    # directions is an eigenvector of the dynamical matrix there (checked),
    # so its energy is hbar sqrt(e.D.e).
    v, _, pol, _ = directions[name]
    rs, phis = bvk.neighbours( shells )
    q = np.outer( xi, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    res = {}
    for lbl, p in pol:
        e = np.array( p, dtype = float ) / np.linalg.norm( p )
        De = D @ e
        lam = De @ e
        assert np.allclose( De, np.outer( lam, e ), atol = 1e-9 * D.max() )
        res[lbl] = s * bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV
    return res

def dispersion_models():
    # Label and function (direction, xi) -> branches (meV) of each candidate
    # with force constants.
    se = produce.scale_entropy()
    return [ ( lbl_prop, lambda n, x: branches( produce.shells( 'stedman' ),
                                                n, x, se ) ),
             ( lbl_80k, lambda n, x: branches( produce.shells( 'stedman' ),
                                               n, x ) ),
             ( lbl_gilat, lambda n, x: branches( produce.shells( 'gilat' ),
                                                 n, x ) ) ]

def labelled_points():
    # Measured frequencies of Stedman et al. on the symmetry lines, with
    # branch labels from the polarisations of the fit at 80K (the k-th
    # largest measured value takes the label of the k-th largest branch
    # there; a doubly degenerate T once): {(direction, branch): (xi, E)}.
    res = {}
    for name, ( x, es ) in stedman_points().items():
        br = branches( produce.shells( 'stedman' ), name, x )
        for i, xi in enumerate( x ):
            order = sorted( br, key = lambda b: -br[b][i] )
            if len( order ) == 2:
                order = [ order[0], order[1], None ]
            for lbl, e in zip( order, es[i], strict = True ):
                if lbl and not np.isnan( e ):
                    res.setdefault( ( name, lbl ), [] ).append( ( xi, e ) )
    return { k : tuple( np.array( v ).T ) for k, v in res.items() }

def plot_dispersion( plt ):
    # Branches of the candidates with force constants against the measured
    # frequencies of Stedman et al. at 80K on the symmetry lines. Printed:
    # rms and mean of calculated/measured - 1 over all measured values of
    # Table I (sorted frequencies at each wave vector).
    meas = labelled_points()
    models = dispersion_models()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.2 ), sharey = True,
                             layout = 'constrained', width_ratios = (
                                 1.0, 1.0, 0.7 ) )
    for ax, ( name, ( _, xmax, _, _ ) ) in zip( axs, directions.items(),
                                                strict = True ):
        xi = np.linspace( 0, xmax, 201 )
        for ( lbl, f ), st in zip( models, compare.styles(
                [ m[0] for m in models ] ), strict = True ):
            for i, y in enumerate( f( name, xi ).values() ):
                ax.plot( xi, y, label = lbl if i == 0 else None,
                         **{ **st, 'lw' : min( st.get( 'lw', 1 ), 1.2 ) } )
        first = True
        for ( n, _ ), ( x, y ) in meas.items():
            if n == name:
                ax.plot( x, y, 'o', ms = 2.5, color = 'k', mfc = 'none',
                         mew = 0.7, label = compare.measured(
                             'Stedman et al. 1967, 80K' ) if first else None )
                first = False
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi (cubic cell)' )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 10 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    q, w, m = stedman_all()
    se = produce.scale_entropy()
    for lbl, key, s in ( ( lbl_prop, 'stedman', se ),
                         ( lbl_80k, 'stedman', 1.0 ),
                         ( lbl_gilat, 'gilat', 1.0 ) ):
        E = s * np.sort( bvk.energies( produce.shells( key ), mass, q ),
                         axis = 1 )[:, ::-1]
        r = E / w - 1
        print( f'{lbl}: against Table I of Stedman et al., rms'
               f' {100 * np.sqrt( ( r**2 ).mean() ):.1f}% (measured values'
               f' {100 * np.sqrt( ( r[m]**2 ).mean() ):.1f}%), mean'
               f' {100 * r.mean():+.1f}%, largest'
               f' {100 * r.ravel()[np.argmax( abs( r ) )]:+.1f}% at'
               f' {q[np.argmax( abs( r ) ) // 3]}' )
    print( f'Table I: {m.sum()} measured and {( ~m ).sum()} interpolated'
           ' values' )

def elastic( shells ):
    # Elastic constants c11, c44, c' (GPa) of a model, from the slopes of
    # its branches at small q (rho v^2).
    rho = 4 * mass * bvk.AMU / ( produce.a * 1e-10 )**3
    xi = 1e-4
    def c( name, b ):
        k = ( 2 * np.pi * xi * np.linalg.norm( directions[name][0] )
              / ( produce.a * 1e-10 ) )
        E = branches( shells, name, [ xi ] )[b][0] * bvk.MEV
        return rho * ( E / bvk.HBAR / k )**2 / 1e9
    return c( 'Gamma-X', 'L' ), c( 'Gamma-X', 'T' ), c( 'Gamma-K-X', 'T2' )

def elastic_constants():
    # Printed: elastic constants of the force constant models, and the
    # Debye temperature of their sound velocities.
    for key in ( 'stedman', 'gilat' ):
        sh = produce.shells( key )
        c11, c44, cp = elastic( sh )
        u = np.random.default_rng( 2 ).normal( size = ( 20000, 3 ) )
        u /= np.linalg.norm( u, axis = 1 )[:, None]
        hv = bvk.energies( sh, mass, 1e-4 * u ) / ( 2e-4 * np.pi
                                                    / produce.a )
        ed3 = 18 * np.pi**2 / ( produce.a**3 / 4
                                * ( hv**-3.0 ).sum( axis = 1 ).mean() )
        print( f'{key}: c11 {c11:.1f} c44 {c44:.1f} c\' {cp:.2f} GPa, bulk'
               f' modulus {c11 - 4 * cp / 3:.1f} GPa, Debye temperature at'
               f' 0K from the sound velocities'
               f' {ed3**( 1 / 3 ) * 1e-3 / compare.KB:.1f}K' )

def bragg():
    # Printed: Bragg cross sections of the candidates against the proposal
    # at 293.15 and 20K, at 1, 2, 4 and 5.5Aa.
    wl = np.array( [ 1.0, 2.0, 4.0, 5.5 ] )
    for t in ( 293.15, 20 ):
        ref = NC.load( f'{out / fn};temp={t}K;comp=bragg' )
        r0 = ref.scatter.xsect( wl = wl )
        for lbl, f in files():
            m = NC.load( f'{f};temp={t}K;comp=bragg' )
            print( f'{lbl}: Bragg at {t}K and 1, 2, 4, 5.5Aa against the'
                   ' proposal', ' '.join(
                       f'{100 * ( x / y - 1 ):+.1f}%' for x, y in zip(
                           m.scatter.xsect( wl = wl ), r0, strict = True ) ) )

def plot_xs( plt ):
    # Total cross sections of the candidates at 293.15K, of polycrystals and
    # without Bragg scattering, and their ratio to the proposal.
    wl = np.linspace( 0.3, 12.0, 1171 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.6 ), sharex = True,
                             layout = 'constrained', height_ratios = (
                                 1.0, 1.0, 0.8 ) )
    ref = compare.total_xs( NC.load( f'{out / fn};temp=293.15K;bragg=0' ),
                            wl )
    fl = files()
    for ( lbl, f ), st in zip( fl, compare.styles( [ x[0] for x in fl ] ),
                               strict = True ):
        for ax, cfg in zip( axs[:2], ( '', ';bragg=0' ), strict = True ):
            xs = compare.total_xs( NC.load( f'{f};temp=293.15K{cfg}' ), wl )
            ax.plot( wl, xs, label = lbl, **st )
        axs[2].plot( wl, 100 * ( xs / ref - 1 ), **st )
        r = xs / ref - 1
        print( f'{lbl}: total without Bragg at 293.15K against the proposal'
               f' from {100 * r.min():+.1f}% to {100 * r.max():+.1f}%,'
               f' at 4, 6, 10Aa', ' '.join(
                   f'{100 * np.interp( w, wl, r ):+.1f}%'
                   for w in ( 4.0, 6.0, 10.0 ) ) )
    axs[0].set_title( 'Polycrystal at 293.15K', loc = 'left', fontsize = 9 )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left', fontsize = 9 )
    axs[2].set_title( 'Without Bragg scattering, against the proposal',
                      loc = 'left', fontsize = 9 )
    for ax in axs[:2]:
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[2].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Difference [%]' )
    axs[2].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[2].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'xs.svg' )
    for w in ( 1.0, 4.0, 8.0 ):
        parts = { c : NC.load( f'{out / fn};temp=293.15K;comp={c}'
                               ).scatter.xsect( wl = w )
                  for c in ( 'inelas', 'bragg' ) }
        m = NC.load( f'{out / fn};temp=293.15K' )
        print( f'proposal at 293.15K and {w}Aa: inelastic'
               f' {parts["inelas"]:.3f}, Bragg {parts["bragg"]:.3f},'
               f' absorption {m.absorption.xsect( wl = w ):.3f} barn' )

def ratio( f, sub, cfg = '', temp = None ):
    # Measured total cross sections of an EXFOR subentry against a data file
    # (at temp, or at the temperature of the data, or 293.15K): E, ratio.
    E, xs, cols = compare.exfor( sub )
    temps = np.broadcast_to( np.asarray( cols.get( 'TEMP', temp or 293.15 ),
                                         dtype = float ), E.shape )
    r = np.empty_like( E )
    for t in np.unique( temps ):
        sel = temps == t
        m = NC.load( f'{f};temp={t}K{cfg}' )
        r[sel] = xs[sel] / compare.total_xs( m, NC.ekin2wl( E[sel] ) )
    return E, r, temps

def plot_xs_cold( plt ):
    # Below the Bragg cut-off: Palevsky 1955 at 109, 296 and 573K and
    # Zhitarev 1981 (single crystal, 295K), Muhrer 2007 (blocks, room
    # temperature), against the files of NCrystal 4.4.6 and the proposal.
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.4 ), sharex = True,
                             layout = 'constrained' )
    E, xs, cols = compare.exfor( '11782007' )
    Em = np.geomspace( 1.5e-4, 6e-3, 200 )
    mk = { 109.0 : 'o', 296.0 : 's', 573.0 : '^' }
    for t in ( 109.0, 296.0, 573.0 ):
        sel = np.asarray( cols['TEMP'] ) == t
        axs[0].plot( E[sel], xs[sel], mk[t], color = 'k', mfc = 'none',
                     ms = 3, label = compare.measured(
                         f'Palevsky 1955 (EXFOR 11782007), {t:g} K' ) )
        for lbl, f in ( files()[0], files()[1] ):
            m = NC.load( f'{f};temp={t}K' )
            axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ),
                         label = f'{lbl}, {t:g} K' if t == 296 else None,
                         **compare.style( lbl ) )
    for lbl, f in ( files()[0], files()[1] ):
        for sub, cfg, t, mark in ( ( '11782007', '', None, 'o' ),
                                   ( '41323008', '', 295.0, 'D' ),
                                   ( '14141002', '', 293.15, '.' ) ):
            Ed, r, temps = ratio( f, sub, cfg, t )
            sel = Ed < 2.5e-3
            axs[1].plot( Ed[sel], r[sel], mark, ms = 3, mfc = 'none',
                         color = compare.style( lbl )['color'] )
            print( f'{sub} against {lbl} below 2.5meV:', ' '.join(
                f'{tt:g}K {r[sel & ( temps == tt )].min():.2f} to'
                f' {r[sel & ( temps == tt )].max():.2f}'
                for tt in np.unique( temps[sel] ) ) )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_xscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Measured / data file\n(o Palevsky, D Zhitarev,'
                       ' . Muhrer)' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_cold.svg' )

def plot_xs_exfor( plt ):
    # Measured total cross sections from 2 meV to 100 eV against the
    # proposal at 293.15K (single crystals against bragg=0).
    sets = ( ( '14141002', '', 'Muhrer 2007, blocks' ),
             ( '20756002', '', 'Kanda 1976, block' ),
             ( '20756006', '', 'Kanda 1976, granular' ),
             ( '11361009', '', 'Havens 1952' ),
             ( '14692003', '', 'Havens 1947' ),
             ( '13761010', ';bragg=0', 'Harvey 1977, single crystal' ),
             ( '30528007', ';bragg=0', 'Grabcev 1979, single crystal' ),
             ( '22716005', '', 'Koester 1995' ),
             ( '22104002', '', 'Koester 1988' ),
             ( '20603006', '', 'Waschkowski 1976' ),
             ( '11947005', '', 'Wood 1956' ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 4.2 ), layout = 'constrained' )
    for i, ( sub, cfg, name ) in enumerate( sets ):
        en, r, _ = ratio( out / fn, sub, cfg )
        sel = ( en > 2e-3 ) & ( en < 100 )
        ax.plot( en[sel], r[sel], 'o.^sDv<>pPX'[i], ms = 2.5, mfc = 'none',
                 lw = 0, label = f'{name} (EXFOR {sub})' )
        for lo, hi in ( ( 2e-3, 0.1 ), ( 0.1, 10 ), ( 10, 100 ) ):
            s2 = ( en >= lo ) & ( en < hi )
            if s2.any():
                print( f'{sub} {name} against the proposal at {lo:g} to'
                       f' {hi:g} eV: {r[s2].min():.3f} to {r[s2].max():.3f}'
                       f' (median {np.median( r[s2] ):.3f}, {s2.sum()}'
                       ' points)' )
    ax.axhline( 1, color = 'k', lw = 0.5 )
    ax.set_xscale( 'log' )
    ax.set_xlim( 2e-3, 100 )
    ax.set_ylim( 0.6, 1.3 )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Measured / proposal (293.15 K)' )
    ax.legend( frameon = False, fontsize = 6, ncols = 2 )
    plots.save( fig, 'xs_exfor.svg' )

REF_STEDMAN = { 'authors' : [ 'R.Stedman', 'L.Almqvist', 'G.Nilsson' ],
                'title' : 'Phonon-frequency distributions and heat capacities'
                ' of aluminum and lead', 'publication' : 'Physical Review 162'
                ' (1967) 549-557', 'year' : 1967,
                'doi' : '10.1103/PhysRev.162.549' }
REF_GILAT = { 'authors' : [ 'G.Gilat' ], 'title' : 'Phonon density states'
              ' in lead', 'publication' : 'Solid State Communications 3'
              ' (1965) 101-103', 'year' : 1965,
              'doi' : '10.1016/0038-1098(65)90232-2' }
REF_BUTT = { 'authors' : [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                           'G.Heger' ],
             'title' : 'Compilation of temperature factors of cubic'
             ' elements', 'publication' : 'Acta Crystallographica A44 (1988)'
             ' 396-399', 'year' : 1988, 'doi' : '10.1107/S0108767387011929' }
REF_LISHER = { 'authors' : [ 'E.J.Lisher' ],
               'title' : 'The Debye-Waller factor of lead from 296 to 550 K',
               'publication' : 'Acta Crystallographica A32 (1976) 506-509',
               'year' : 1976, 'doi' : '10.1107/S0567739476001101' }
REF_JANAF = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
              ' Thermochemical Tables, Fourth Edition, table Pb-002 (lead,'
              ' crystal)', 'publication' : 'Journal of Physical and Chemical'
              ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
              'doi' : '10.18434/T42S31' }
OWN = { 'authors' : [ 'NCrystal developers' ], 'title' : 'Phonons of lead,'
        f' force constants fitted for {fn}', 'publication' : 'ncrystal-dataprep'
        ' (materials/Pb_sg225)', 'year' : 2026,
        'url' : 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
        'materials/Pb_sg225/README.md#own-calculation' }

BRANCH_REASON = ( 'Branches are labelled by their polarisation, fixed by'
                  ' symmetry along each direction (checked as eigenvectors of'
                  ' the dynamical matrix): L along the wave vector, T (two'
                  ' equal branches) across it, and along [0,xi,xi] T1 along'
                  ' [1,0,0] and T2 along [0,1,-1] (T2 the lower one up to'
                  ' K).' )
LINE_REASON = ( 'Each branch is computed from the force constants at steps'
                ' of 0.01 in xi, smooth by construction.' )
DIRS_TEXT = ( 'xi is along [0,0,xi], [0,xi,xi] and [xi,xi,xi] in reciprocal'
              ' units of the cubic cell (X at xi=1, K at 0.75, L at 0.5)' )

def branch_series( shells, s = 1.0 ):
    series = []
    for name, ( _, xmax, _, _ ) in directions.items():
        xi = np.round( np.linspace( 0, xmax, round( 100 * xmax ) + 1 ), 2 )
        for b, e in branches( shells, name, xi, s ).items():
            series.append( { 'direction' : name, 'branch' : b,
                             'xi' : xi.tolist(),
                             'energy_meV' : np.round( e, 4 ).tolist() } )
    return series

def export_literature():
    # Data sets for the validation plots of ncrystal-datalib.
    T, cps, _ = measured_cp()
    compare.export_literature(
        'stedman1967_pb_cp', REF_STEDMAN, 'Heat capacity of lead at constant'
        ' pressure with the electronic part removed (Cp - Ce), as compiled in'
        ' Table III (experimental column) from measurements of van der Hoeven'
        ' and Keesom 1965 (4 K), the tables of the National Bureau of'
        ' Standards (10 K), Meads et al. 1941 (15 to 300 K) and Douglas and'
        ' Dever 1954 (400 and 500 K). Ce, from the same table, is 0.01 to'
        ' 0.75 J/(K mol): 1.5e-3 T above 50 K (free electrons), more at low'
        ' temperatures.', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cps } ] )
    Tj, _, Sj = janaf()
    keep = Tj >= 100
    compare.export_literature(
        'janaf_pb002_entropy', REF_JANAF, 'Entropy of crystalline lead from'
        ' 100 K to 600 K (melting point 600.6 K), from table Pb-002 of'
        ' NIST-JANAF, an evaluation of calorimetry, so shown as calculated.',
        'entropy', [ { 'temperatures_K' : Tj[keep],
                       's_J_per_K_mol' : Sj[keep] } ], calculated = True )
    compare.export_literature(
        'butt1988_pb', REF_BUTT, 'Debye-Waller factor B of lead at 293 K,'
        ' the value recommended in Table 1, the average of the four studies'
        ' of lead listed in Table 2: X-ray diffraction by Chipman and Paskin'
        ' 1959, Chipman 1960 and Alexopoulos et al. 1965, and the neutron'
        ' diffraction of Lisher (Acta Cryst. A32 (1976) 506, dated 1978'
        ' there).',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt_B ],
                              'b_err_AA2' : [ butt_dB ] } ] )
    TL, BL = produce.lisher()
    compare.export_literature(
        'lisher1976_pb', REF_LISHER, 'Debye-Waller factor B of lead from 296'
        ' to 550 K, measured by neutron powder diffraction (Wilson plots of'
        ' ten reflexions), Table 1, the column corrected for thermal diffuse'
        ' scattering by the anisotropic method of Walker and Chipman (1972),'
        ' which the author uses for his analysis. The isotropic corrections'
        ' give B 0.01 to 0.03 Aa^2 lower, the approximate anisotropic one'
        ' 0.01 higher, and B before the correction is 6% lower. Accurate to'
        ' 0.05 Aa^2 as stated there. The can had a gradient of 10 K at'
        ' 550 K.', 'debye_waller_b',
        [ { 'temperatures_K' : TL.tolist(), 'b_AA2' : BL.tolist(),
            'b_err_AA2' : [ produce.lisher_dB ] * len( TL ) } ] )
    q, w, m = stedman_all()
    series = []
    for name, ( _, _, _, qk ) in directions.items():
        xs, es = [], []
        for i, qq in enumerate( q ):
            for k in range( 1, 11 ):
                if np.allclose( qq, np.array( qk( k ) ) / 10 ):
                    for j in range( 3 ):
                        if m[i, j]:
                            xs.append( k / 10 )
                            es.append( round( float( w[i, j] ), 4 ) )
        series.append( { 'direction' : name, 'xi' : xs, 'energy_meV' : es } )
    compare.export_literature(
        'stedman1967_pb_80k', REF_STEDMAN, 'Phonon energies of lead at 80 K'
        ' measured by inelastic neutron scattering on single crystals'
        ' (Stedman, Almqvist and Nilsson, Phys. Rev. 162 (1967) 545): the'
        ' values printed in italics (measured) in Table I, at the wave'
        ' vectors on the symmetry lines. Frequencies in 10^10 rad/s'
        ' converted to meV (1e10 rad/s = 6.582 meV/1000). The table gives'
        ' the three frequencies of each wave vector by size, without'
        ' branches. ' + DIRS_TEXT + '.', 'dispersion', series )
    se = produce.scale_entropy()
    fit = produce.fc()['fit']
    compare.export_literature(
        'ncrystal_dataprep_bvk_pb', OWN, 'Phonon branches of lead from a'
        ' Born-von Karman model with 12 neighbour shells (41 force'
        ' constants) fitted to all 435 frequencies at 80 K of Table I of'
        f' Stedman et al. 1967 ({100 * fit["rms"]:.1f}% rms), with the'
        f' energies scaled by {se} to the entropy of NIST-JANAF at 298.15 K,'
        f' the phonons behind {fn}. How it was done: the section Own'
        ' calculation of the reference. ' + DIRS_TEXT + ', xi in steps of'
        ' 0.01.', 'dispersion', branch_series( produce.shells( 'stedman' ),
                                               se ),
        calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )
    compare.export_literature(
        'ncrystal_dataprep_bvk_pb_80k', OWN, 'As ncrystal_dataprep_bvk_pb,'
        ' without the scaling: the branches of the force constants fitted'
        ' to the frequencies at 80 K of Stedman et al. 1967. ' + DIRS_TEXT
        + ', xi in steps of 0.01.', 'dispersion',
        branch_series( produce.shells( 'stedman' ) ), calculated = True,
        terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )
    compare.export_literature(
        'gilat1965_pb_bvk', REF_GILAT, 'Phonon branches of lead computed'
        ' from the force constants of the Born-von Karman model with eight'
        ' neighbour shells of Table 1, fitted to the dispersion measured at'
        ' 100 K by Brockhouse et al. (Phys. Rev. 128 (1962) 1099). '
        + DIRS_TEXT + ', xi in steps of 0.01.', 'dispersion',
        branch_series( produce.shells( 'gilat' ) ), calculated = True )

VALIDATION = """\
# Validation of Pb_sg225.ncmat against measured total cross sections, heat
# capacities, Debye-Waller factors and phonon dispersion, and entropies of
# an evaluation.

[[datafile]]
file = "Pb_sg225_butt.ncmat"
label = "scaled to Butt et al."
reason = "The phonon energies of Pb_sg225.ncmat scaled by {sb_rel} to the \
mean squared displacement recommended at 293 K by Butt et al. 1988 (0.0306 \
Aa^2): Bragg cross section 11% lower at 1 Aa wavelength, but a displacement \
10% above the one measured by Lisher 1976 at 296 K, an entropy 2.3% above \
NIST-JANAF at 298 K and a heat capacity 35% too high at 10 K."

[[datafile]]
file = "Pb_sg225_80k.ncmat"
label = "fit at 80 K, unscaled"
reason = "Phonons of the force constants fitted to the phonon frequencies \
measured at 80 K (Stedman et al. 1967), without the scaling to room \
temperature: heat capacity within 1% of the measured one from 15 to 50 K, but \
entropy 1.3% below NIST-JANAF at 298 K and a mean squared displacement at 296 \
K 8% below the one measured by Lisher 1976."
extra = true

[[datafile]]
file = "Pb_sg225_digitised.ncmat"
label = "Gilat 1965, digitised"
reason = "A curve digitised from Fig. 1 of Gilat 1965, a calculation with \
force constants fitted to the phonon dispersion at 100 K: mean phonon energy \
4% above that of the force constants fitted to the frequencies measured at 80 \
K, entropy 3% below NIST-JANAF at 298 K, and a mean squared displacement at \
296 K 15% below the one measured by Lisher 1976 (Bragg cross section 14% \
higher at 1 Aa wavelength than Pb_sg225.ncmat)."
extra = true

[[plot]]
kind = "total_xs"
title = "polycrystals"
cfg = [""]
comment = "Muhrer et al. 2007 (cast blocks of 3.8 and 7.6 cm) are 12 to 26% \
below Pb_sg225.ncmat from 1 to 2.5 meV, below the Bragg cut-off, where \
extinction plays no part, 20% below from 2.5 to 5 meV and 2% below from 5 to \
30 meV (medians). Above the cut-off the large grains of cast lead weaken \
Bragg scattering (extinction, not in the data file), which explains only part \
of the deficit. At 0.3 to 0.5 meV Muhrer et al. are 16 to 20% below the \
curve, the single crystal of Zhitarev et al. 1981 (plot of single crystals) \
6 to 10% above it. The total cross section of a polycrystal hardly depends on \
the phonons: Bragg and inelastic scattering change in opposite ways (all the \
curves within 0.1% of each other against Muhrer et al. from 30 to 100 meV). \
Above 0.1 eV Muhrer et al., Xue et al. 2024 and Waschkowski and Koester 1976 \
(liquid) are 2 to 3% above Pb_sg225.ncmat. On request, samples with stronger \
extinction, which depends on the grain size: below 0.1 eV Havens 1947 and \
1952 (both read from figures) are 44% below Pb_sg225.ncmat (median), Kanda \
et al. 1976 (block and pellets) 27%. Above 0.1 eV Havens 1952 is 2% below, \
Kanda et al. 6 to 11% below, and Wood 1956 2.5% above."
xmin = 1e-3
xmax = 100

[[plot.data]]
exfor = "14141002"
note = "blocks"

[[plot.data]]
exfor = "32912002"

[[plot.data]]
exfor = "20603006"
note = "liquid"

[[plot.data]]
exfor = "11361009"
note = "read from a BNL-325 curve"
extra = true

[[plot.data]]
exfor = "14692003"
note = "disk"
extra = true

[[plot.data]]
exfor = "20756002"
note = "block"
extra = true

[[plot.data]]
exfor = "20756006"
note = "pellets"
extra = true


[[plot.data]]
exfor = "11947005"
extra = true

[[plot]]
kind = "total_xs"
title = "single crystals"
cfg = ["bragg=0"]
comment = "Single crystals away from Bragg peaks test the inelastic \
scattering and so the phonons, within the limits of the incoherent \
approximation (lead scatters almost only coherently). Below the Bragg cut-off \
(2.5 meV) Zhitarev et al. 1981 are 4 to 16% above Pb_sg225.ncmat (2 to 14% \
above the curve scaled to Butt et al.). From 2 to 4 meV Grabcev et al. 1979 \
are 8 to 11% below Pb_sg225.ncmat, from 5 to 25 meV 0 to 8% above (28% at \
19.8 meV, a Bragg peak of the crystal), and from 33 to 84 meV 9 to 13% below: \
on average 1% below Pb_sg225.ncmat, 8% below the curve scaled to Butt et \
al. and 8% above the digitised curve of Gilat 1965. On request: Harvey et al. \
1977 (a crystal 8 cm thick, orientation not given), with the Bragg peaks of \
the crystal, 12 to 28% above all curves below 0.1 eV (medians)."
xmin = 1e-4
xmax = 1

[[plot.data]]
exfor = "30528007"
note = "single crystal, 297 K"

[[plot.data]]
exfor = "41323008"
note = "single crystal, 295 K"

[[plot.data]]
exfor = "13761010"
note = "single crystal, orientation not given"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The phonons of lead stiffen on cooling, so a phonon spectrum of \
room temperature gives too high a heat capacity at low temperatures: \
Pb_sg225.ncmat is 5% above the measured values at 15 and 20 K and 17% at 10 K \
(the unscaled fit to the phonons at 80 K, on request, 1% from 15 to 50 K). \
The plot ends at 100 K: above, Cp exceeds Cv by thermal expansion by more \
than the curves differ (Cp - Cv is 0.49 J/(K mol) at 100 K and 1.71 J/(K mol) \
at 300 K, from expansion and compressibility data in the source, against at \
most 0.25 J/(K mol) between the curves at 100 K). Cv of Pb_sg225.ncmat is \
within 0.8% of Cv derived so from the measured values from 100 to 300 K. \
Integrated from 4 to 298 K, the measured values give the entropy of NIST-JANAF \
within 0.2%."
xmin = 2
xmax = 100

[[plot.data]]
literature = "stedman1967_pb_cp"
gamma_reason = "The values are Cp - Ce as compiled by Stedman et al. 1967, \
the electronic part already removed."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy of a phonon spectrum at a temperature tests the phonon \
energies at that temperature. The phonon energies of Pb_sg225.ncmat are \
scaled to match the entropy of NIST-JANAF (an evaluation of calorimetry) at \
298 K, which the heat capacities measured from 4 to 298 K give within 0.2%. \
It is 2.3% above NIST-JANAF at 100 K and 2.1% below at 600 K, as the phonons \
of lead soften on heating. The \
electronic entropy (0.5 J/(K mol) at 298 K from the electronic heat capacity \
of Stedman et al. 1967) is within the range of gamma."
xmin = 100
xmax = 600

[[plot.data]]
literature = "janaf_pb002_entropy"
gamma = [1.5e-03, 3.0e-03]
gamma_reason = "From 1.5e-3 (free electrons, the electronic heat capacity \
adopted by Stedman et al. 1967 above 50 K) to 3.0e-3 (the low temperature \
value, Ce of Stedman et al. at 10 K, raised by the electron-phonon \
interaction, which fades above the Debye temperature)."

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Lisher 1976 measured lead powder by neutron diffraction from 296 \
to 550 K (shown with the correction for thermal diffuse scattering by the \
anisotropic method he uses, the other methods within 1%). At 296 K \
Pb_sg225.ncmat is 1.9% below it, within the stated accuracy of 2.3%, and the \
curve scaled to Butt et al. 10% above. The 0.0306(9) Aa^2 at 293 K \
recommended by Butt et al. 1988 is the average of Lisher and three X-ray \
studies. Above room temperature the measured values rise much faster than a \
phonon spectrum allows, as lead is strongly anharmonic: 14% above \
Pb_sg225.ncmat at 396 K and 44% at 550 K (reflections with d = 1 Aa 23% and \
a factor 2.4 too strong). Gamma-ray diffraction on a single \
crystal (Day, Mullen and Shukla 1995, changes from room temperature only, in \
figures) shows the same: their fitted parameters give a rise of 0.036 Aa^2 \
from 296 to 507 K, Lisher 0.037, Pb_sg225.ncmat 0.020. No measurement below \
room temperature gives absolute values. Not shown: Peng et al. 1996, \
calculated with the model of Sears and Shelley 1991 for the frequency \
distribution of Stedman et al. at 80 K. At 293 K they are 5.9% above the \
unscaled force constants fitted to the same frequencies, as the moment f_-2 \
that Sears and Shelley give for Pb (4.439) is 6% above that of the force \
constants (4.19)."
xmin = 2
xmax = 600

[[plot.data]]
literature = "lisher1976_pb"
element = "Pb"

[[plot.data]]
literature = "butt1988_pb"
element = "Pb"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No phonon spectrum of lead has been measured as such: the \
frequency distributions of Stedman et al. 1967, calculated from their \
measured dispersion at 80 K, are given only as figures. By the formula they \
give for the low-frequency part, 3.0% of the modes lie below 2.6 meV: 3.5% in \
Pb_sg225.ncmat, scaled to room temperature, and 3.1% in the unscaled fit."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = "Measured on single crystals at 80 K by Stedman et al. 1967, \
against the branches of Pb_sg225.ncmat: force constants fitted to these \
frequencies ({rms80}% rms, unscaled branches on request), with the energies \
scaled by {se} to the entropy at 298 K ({rmsp}% rms, {meanp}% on average). \
Measured frequencies at 300 K are given only as figures, on average about \
2.6% lower. On request the force constants of Gilat 1965, behind his \
digitised curve ({rmsg}% rms). {dirs}."
max_shown = 10
max_shown_reason = "The three directions of measured data and the seven \
branches of Pb_sg225.ncmat."

[[plot.data]]
literature = "stedman1967_pb_80k"

[[plot.data]]
literature = "ncrystal_dataprep_bvk_pb"
line = true
line_reason = "{line}"
branch_reason = "{branch}"
vdos_of_cfg = ""

[[plot.data]]
literature = "ncrystal_dataprep_bvk_pb_80k"
line = true
line_reason = "{line}"
branch_reason = "{branch}"
vdos_of_datafile = "Pb_sg225_80k.ncmat"
extra = true

[[plot.data]]
literature = "gilat1965_pb_bvk"
line = true
line_reason = "{line}"
branch_reason = "{branch}"
extra = true

# EXFOR data which is not used:
# - 11782007 (Palevsky et al. 1955, cold neutrons at 109, 296 and 573 K):
#   unpublished, at 296 K 1.98 b at 0.18 meV, no more than the
#   absorption cross section of lead alone (2.0 b), and no Bragg edge.
# - 22104002 (Koester et al. 1988) and 22716005 (Koester et al. 1995),
#   within 2% of 20603006 at 1.26 and 5.19 eV: columns which ncdatalibtool
#   does not read (EN-RSL-FW, ASSUM1 to ASSUM4).
# - 20756003, 20756004, 20756005: liquid lead.
"""

def rms_against_table( key, s = 1.0 ):
    q, w, _ = stedman_all()
    E = s * np.sort( bvk.energies( produce.shells( key ), mass, q ),
                     axis = 1 )[:, ::-1]
    r = E / w - 1
    return 100 * np.sqrt( ( r**2 ).mean() ), 100 * r.mean()

def more_numbers( cs ):
    # Printed: further numbers quoted in the README and the validation
    # comments.
    Tj, _, Sj = janaf()
    for lbl, ( E, g ), *_ in cs:
        ds = [ compare.entropy( E, g, t ) / ( Sj[Tj == t][0]
                                             - electronic_entropy( t ) ) - 1
               for t in ( 100, 600 ) ]
        print( f'{lbl}: entropy against NIST-JANAF (Ce of Stedman et al.'
               f' removed) at 100K {100 * ds[0]:+.1f}%, 600K'
               f' {100 * ds[1]:+.1f}%' )
    print( 'Cv at 100K:', ' '.join( f'{c[3]( 100 ):.3f}' for c in cs ),
           'J/(K mol)' )
    E, g = cs[2][1]
    t3 = table3()
    print( 'fit at 80K: Cv against C_calc of Stedman et al. at', ' '.join(
        f'{t:g}K {100 * ( compare.cv( E, g, t ) / c - 1 ):+.1f}%'
        for t, c in zip( t3['T'], t3['C_calc'], strict = True )
        if t in ( 10, 20, 30, 100, 300 ) ) )
    em = 2.22 * THZ * 1e-3
    pos = E > 0
    mom = [ np.trapezoid( f * g[pos], E[pos] ) / np.trapezoid( g, E )
            for f in ( ( em / E[pos] )**2, em / E[pos], ( E[pos] / em )**2 ) ]
    print( 'fit at 80K: <(nu_m/nu)^2> <nu_m/nu> <(nu/nu_m)^2> (nu_m 2.22'
           ' THz):', ' '.join( f'{m:.3f}' for m in mom ) )
    # Low-frequency formula of Stedman et al. (p. 552), g = 1.33 w^2 +
    # 39.6 w^7 with w in 1e13 rad/s, integrated to 2.6 meV.
    w = 2.6 / ( 1e3 * RADS )
    f0 = 1.33 * w**3 / 3 + 39.6 * w**8 / 8
    print( 'low-frequency formula of Stedman et al.: modes below 2.6 meV'
           f' {100 * f0:.2f}%' )
    for lbl, ( E, g ), *_ in cs[:3]:
        low = np.append( E[E < 2.6e-3], 2.6e-3 )
        frac = np.trapezoid( np.interp( low, E, g ), low ) / np.trapezoid(
            g, E )
        print( f'{lbl}: modes below 2.6 meV {100 * frac:.2f}%,'
               f' {100 * ( frac / f0 - 1 ):+.1f}% against the formula' )
    q, w, m = stedman_all()
    r = np.sort( bvk.energies( produce.shells( 'stedman' ), mass, q ),
                 axis = 1 )[:, ::-1] / w - 1
    print( 'fit at 80K against Table I: rms of the interpolated values'
           f' {100 * np.sqrt( ( r[~m]**2 ).mean() ):.1f}%' )
    TL, BL = produce.lisher()
    ml = BL / ( 8 * np.pi**2 )
    for t, mt in zip( TL, ml, strict = True ):
        dm = mt - cs[1][2]( t )
        print( f'Bragg too strong at {t:g}K with the msd of the proposal'
               ' against Lisher 1976, at d = 1, 2 Aa:', ' '.join(
                   f'{np.exp( ( 2 * np.pi / d )**2 * dm ):.3f}'
                   for d in ( 1, 2 ) ) )
    E, g = produce.curve( 'stedman' )
    se = produce.scale_entropy()
    x = brentq( lambda x: produce.msd( x * se * E, g, TL[-1] ) - ml[-1],
                0.5, 1.0 )
    print( f'energies of the proposal times {x:.3f} give the msd of Lisher at'
           f' {TL[-1]:g}K' )
    rise = day_msd( 507, m2 = 6.1e-9 ) - day_msd( 296, m2 = 6.1e-9 )
    print( f'msd rise from 296 to 507K with m2/10 of Day et al.: {rise:.4f}'
           ' Aa^2' )
    en, xs, cols = compare.exfor( '11782007' )
    sel = np.asarray( cols['TEMP'] ) == 296
    m = NC.load( f'{out / fn};temp=296K' )
    print( '11782007 at 296K, measured and absorption cross section:',
           ', '.join( f'{1e3 * e:.2f} meV {x:.2f} and'
                      f' {m.absorption.xsect( wl = NC.ekin2wl( e ) ):.2f} b'
                      for e, x in zip( en[sel][:2], xs[sel][:2],
                                       strict = True ) ) )
    for lbl, f in files():
        for sub in ( '30528007', '41323008', '13761010' ):
            en, r, _ = ratio( f, sub, ';bragg=0' )
            r = r[en < 0.1]
            print( f'{sub} against {lbl} (bragg=0) below 0.1 eV: mean'
                   f' {r.mean():.3f}, median {np.median( r ):.3f},'
                   f' {r.min():.3f} to {r.max():.3f}' )
        en, r, _ = ratio( f, '14141002' )
        bands = ( ( 1.5e-4, 5e-4 ), ( 5e-4, 1e-3 ), ( 1e-3, 2.5e-3 ),
                  ( 5e-3, 3e-2 ), ( 3e-2, 0.1 ) )
        print( f'14141002 against {lbl}: median', ', '.join(
            f'{np.median( r[( en >= lo ) & ( en < hi )] ):.4f} at'
            f' {lo * 1e3:g} to {hi * 1e3:g} meV' for lo, hi in bands ) )

def export_validation():
    se = produce.scale_entropy()
    sb = produce.scale_butt()
    rms80, _ = rms_against_table( 'stedman' )
    rmsp, meanp = rms_against_table( 'stedman', se )
    rmsg, _ = rms_against_table( 'gilat' )
    compare.export_validation( fn, VALIDATION.format(
        sb_rel = f'{sb / se:.3f}', rms80 = f'{rms80:.1f}', se = se,
        rmsp = f'{rmsp:.1f}', meanp = f'{meanp:+.1f}', rmsg = f'{rmsg:.1f}',
        dirs = DIRS_TEXT, line = LINE_REASON, branch = BRANCH_REASON ) )
    for f in ( '_butt', '_80k', '_digitised' ):
        compare.export_datafile( fn.replace( '.ncmat', f'{f}.ncmat' ) )

def main():
    plt = plots.plt()
    cs = curves()
    plot_structures( plt )
    plot_vdos( plt, cs )
    plot_heatcapacity( plt, cs )
    plot_softening( plt, cs )
    plot_msd( plt, cs )
    plot_dispersion( plt )
    elastic_constants()
    bragg()
    plot_xs( plt )
    plot_xs_cold( plt )
    plot_xs_exfor( plt )
    more_numbers( cs )
    export_literature()
    export_validation()

if __name__ == '__main__':
    main()
