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
# VDOS of the candidates (NCrystal 4.4.6, from ENDF/B-VIII.0, proposed with
# the measured uij; the Materials Project phonons of mp-87), heat capacity
# against the fits of Ahlers (1966) and Alcock et al. (1993) and NIST-JANAF,
# entropy and Debye temperatures from NIST-JANAF, msd and uij against the
# neutron and X-ray values of Larsen et al., phonon frequencies of mp-87,
# and total cross sections against EXFOR. Also the validation plots and
# data for ncrystal-datalib. Prints the numbers quoted in the README, the
# summary and the headers.

import csv
import functools
import itertools
import json

import NCrystal as NC
import numpy as np
from produce import fn, fn_mp, fn_nouij

from ncdataprep import compare, matutils, phonons, plots

out = matutils.subdir( 'output' )
inp = matutils.subdir( 'input' )
THZ = 4.135667696 # meV per THz

# Electronic heat capacity coefficient of Be, gamma = 0.1714(8) mJ/(K^2
# mol) (Ahlers 1966, as given by Alcock et al. 1993, Eq. 2-1), and the range
# used for the validation plots.
gamma = 0.1714e-3
gamma_range = [ 0.1706e-3, 0.1722e-3 ]
alcock_doi = '10.1063/1.555935'

# Room temperature of the displacements of Larsen et al. (K).
t_larsen = 295.0

# Approximate isothermal bulk modulus of Be (GPa), for the estimate of Cp -
# Cv: 110 GPa (Silversmith and Averbach 1970, Phys. Rev. B 1, 567, as quoted
# in Table 3 of Shi et al. 2020, Comput. Mater. Sci. 177, 109540, open
# manuscript at https://www.osti.gov/biblio/1851895).
bulk_modulus = 110.0

lbl_old = compare.old( 'ENDF/B-VIII.0 (DFT), isotropic' )
lbl_prop = compare.proposed( 'ENDF/B-VIII.0 (DFT), measured uij shape' )
lbl_mp = compare.candidate( 'Materials Project mp-87 (DFT, pheasy)' )

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    with ( inp / name ).open() as f:
        return list( csv.DictReader( r for r in f
                                     if not r.startswith( '#' ) ) )

def larsen():
    # {method: (U11, dU11, U33, dU33)} at 295K (Aa^2).
    return { r['method'] : tuple( float( r[k] ) for k in (
        'U11', 'U11_err', 'U33', 'U33_err' ) )
             for r in table( 'larsen1984_uij.csv' ) }

def ueq( u ):
    # Ueq and its error of (U11, dU11, U33, dU33) of a hexagonal site.
    u11, d11, u33, d33 = u
    return ( 2 * u11 + u33 ) / 3, np.hypot( 2 * d11, d33 ) / 3

def alcock_cp( T ):
    # Cp (J/(K mol)) of Eqs. 2-1 to 2-4 of Alcock et al. at T (in their
    # ranges, the lower equation at a boundary).
    T = np.atleast_1d( np.asarray( T, dtype = float ) )
    res = np.full( T.shape, np.nan )
    for r in reversed( table( 'alcock1993_cp_equations.csv' ) ):
        c = { k : float( v ) for k, v in r.items() if k != 'eq' }
        k = ( c['tmin_K'] <= T ) & ( c['tmax_K'] >= T )
        t = T[k]
        res[k] = ( c['c0'] + c['c1'] * t + c['c2'] * t**2 + c['c3'] * t**3
                   + c['c5'] * t**5 + c['cm2'] / t**2 )
    return res

def janaf( tmax = 1500 ):
    # NIST-JANAF Be-001: T, Cp, S from 100K (alpha-Be up to 1527K there).
    return compare.janaf( 'Be-001', 100, tmax )

def files():
    # Label and path of each candidate data file.
    return [ ( lbl_old, inp / fn ), ( lbl_prop, out / fn ),
             ( lbl_mp, out / fn_mp ) ]

def vdos_files():
    # The two VDOS curves (the proposed file has that of NCrystal 4.4.6).
    return [ ( lbl_old, inp / fn ), ( lbl_mp, out / fn_mp ) ]

@functools.cache
def curve( f ):
    return compare.full_vdos( f )

def msd( f, t ):
    return NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd

def styled( fl ):
    return zip( fl, compare.styles( [ x[0] for x in fl ] ), strict = True )

def plot_structures():
    plt = plots.plt()
    new = NC.load( f'{out / fn};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    cs = [ ( 'data file, COD 9008488 (Wyckoff 1963, a=2.2866, c=3.5833)',
             new, '-' ),
           ( 'COD 9012007 (Gordon 1949, 24C, a=2.2858, c=3.5842)',
             cif( 'cod_9012007.cif' ), '--' ),
           ( 'COD 9017314 (Larsen and Hansen 1984, a=2.2853, c=3.5842)',
             cif( 'cod_9017314.cif' ), ':' ),
           ( 'mp-87 (DFT, a=2.2648, c=3.5741)', cif( 'mp-87.cif' ), '-.' ) ]
    wl = np.linspace( 0.5, 4.2, 3001 )
    ref = cs[0][1].scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in cs:
        xs = m.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        si = m.info.structure_info
        print( f'{lbl}: V={si["volume"]:.3f} Aa^3, density'
               f' {m.info.density:.4f} g/cm3, Bragg cut-off'
               f' {2 * max( h.dspacing for h in m.info.hklObjects() ):.4f} Aa,'
               f' mean |difference| to the data file'
               f' {np.abs( xs - ref ).mean() / ref.mean():.2%}' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Be at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def expansion():
    # Thermal expansion near room temperature from the cells of Gordon 1949
    # (COD 9012007 at 24C, 9012010, 9012011 at 74 and 95C), fitted as lines,
    # and Cp - Cv = T V beta^2 K_T at 298K (V per mol from the data file).
    rows = []
    for cod in ( 9012007, 9012010, 9012011 ):
        t = ( inp / f'cod_{cod}.cif' ).read_text()
        get = lambda k, t = t: float( next( # noqa: E731
            ln.split()[1] for ln in t.splitlines() if ln.startswith( k ) ) )
        rows.append( ( get( '_diffrn_ambient_temperature' ),
                       get( '_cell_length_a' ), get( '_cell_length_c' ) ) )
    T, a, c = np.array( rows ).T
    aa = np.polyfit( T, a, 1 )[0] / a[0]
    ac = np.polyfit( T, c, 1 )[0] / c[0]
    beta = 2 * aa + ac
    info = NC.createInfo( str( out / fn ) )
    V = info.structure_info['volume'] * 1e-30 * 6.02214076e23 / 2
    d = 298.15 * V * beta**2 * bulk_modulus * 1e9
    print( f'Gordon 1949, {T[0]:g} to {T[-1]:g}K: alpha_a {aa * 1e6:.1f}e-6,'
           f' alpha_c {ac * 1e6:.1f}e-6, beta {beta * 1e6:.1f}e-6 1/K; with'
           f' K_T {bulk_modulus:g} GPa, Cp - Cv at 298.15K {d:.3f} J/(K mol)'
           f' ({100 * d / 16.38:.1f}% of Cp)' )
    return d

def plot_vdos():
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, f ), st in styled( vdos_files() ):
        E, g = curve( f )
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        k = E > 0
        m = [ np.trapezoid( E[k]**p * g[k], E[k] )**( 1 / p )
              for p in ( -2, -1, 1 ) ]
        print( f'{lbl}: largest energy {1e3 * E[g > 1e-4 * g.max()].max():.1f}'
               ' meV, <E^-2>^-1/2, <E^-1>^-1, <E>: '
               + ' '.join( f'{1e3 * x:.2f}' for x in m ) + ' meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 95 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'vdos.svg' )

def cv_ref( T ):
    # Lattice part (gamma T removed) of Cp of Alcock et al. up to 298.15K,
    # of NIST-JANAF above.
    T = np.asarray( T, dtype = float )
    Tj, cpj, _ = janaf()
    cp = np.where( T <= 298.15, alcock_cp( np.minimum( T, 298.15 ) ),
                   np.interp( T, Tj, cpj ) ) - gamma * T
    return cp if T.ndim else float( cp[0] )

def plot_heatcapacity( dcpcv ):
    # Cv of the candidates against Cp - gamma T of Alcock et al. (Ahlers
    # below 30K, Hill and Smith above 40K) and NIST-JANAF, and their ratio.
    plt = plots.plt()
    T = np.geomspace( 2, 1500, 300 )
    Tp = np.array( [ 3, 5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200,
                     298.15, 500, 1000, 1500 ] )
    Tj, cpj, _ = janaf()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in styled( vdos_files() ):
        E, g = curve( f )
        c = np.array( [ compare.cv( E, g, t ) for t in T ] )
        axs[0].plot( T, c, label = lbl, **st )
        axs[1].plot( T, 100 * ( c / cv_ref( T ) - 1 ), **st )
        r = [ compare.cv( E, g, t ) / cv_ref( t ) - 1 for t in Tp ]
        print( f'{lbl}: Cv/(Cp_ref - gamma T)-1 at', ' '.join(
            f'{t:g}K {100 * x:+.1f}%'
            for t, x in zip( Tp, r, strict = True ) ) )
        th = [ ( 12 * np.pi**4 * compare.R / 5
                 / ( compare.cv( E, g, t ) / t**3 ) )**( 1 / 3 )
               for t in ( 3, 5 ) ]
        print( f'{lbl}: Debye temperature of Cv at 3 and 5K {th[0]:.0f}'
               f' {th[1]:.0f}K' )
        c298 = compare.cv( E, g, 298.15 )
        ref = cpj[ Tj == 298.15 ][0] - gamma * 298.15 - dcpcv
        print( f'{lbl}: Cv at 298.15K {c298:.3f}, against Cp_JANAF - gamma T'
               f' - (Cp - Cv) {100 * ( c298 / ref - 1 ):+.1f}%' )
    Ta = np.array( [ 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30 ] )
    axs[0].plot( Ta, alcock_cp( Ta ) - gamma * Ta, 'ko', ms = 3,
                 mfc = 'none', label = compare.measured(
                     'Ahlers 1966 (fit to measurements, 1.4-30 K)' ) )
    Th = np.array( [ 40, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200, 250,
                     298.15 ] )
    axs[0].plot( Th, alcock_cp( Th ) - gamma * Th, 'ks', ms = 3,
                 mfc = 'none', label = 'Alcock et al. 1993 (evaluation of'
                 ' Hill and Smith 1953)' )
    axs[0].plot( Tj, cpj - gamma * Tj, 'k^', ms = 3, mfc = 'none',
                 label = 'NIST-JANAF Be-001 (evaluation)' )
    for x, mk in ( ( Ta, 'o' ), ( Th, 's' ), ( Tj, '^' ) ):
        y = alcock_cp( x ) if mk != '^' else cpj
        axs[1].plot( x, 100 * ( ( y - gamma * x ) / cv_ref( x ) - 1 ),
                     'k' + mk, ms = 3, mfc = 'none' )
    for t in ( 5, 20 ):
        e = 100 * np.hypot( 0.02e-6 * t**3, 0.04e-9 * t**5 ) / (
            alcock_cp( t )[0] - gamma * t )
        axs[1].errorbar( [ t ], [ 0 ], [ e ], fmt = 'none', ecolor = 'k',
                         capsize = 3 )
        print( f'Ahlers: uncertainty of the lattice part at {t}K {e:.1f}%' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 1e-5, 40 )
    axs[0].set_ylabel( 'Cv, and Cp - gamma T [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6.5, loc = 'lower right' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylim( -45, 45 )
    axs[1].set_xlim( 2, 1500 )
    axs[1].set_ylabel( 'Against Cp - gamma T of Ahlers,\nAlcock et al.'
                       ' (to 298 K), NIST-JANAF [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    plots.save( fig, 'heatcapacity.svg' )
    print( 'Ahlers/Alcock at 30K', alcock_cp( 30 ), 'at 40K', alcock_cp(
        40 ), 'Eq. 2-1 at 40K', 1.714e-4 * 40 + 0.598e-6 * 40**3
           + 0.185e-9 * 40**5 )

def plot_debye():
    # Debye temperatures from the entropy of NIST-JANAF (electronic part
    # removed) and of the candidates, and the softening implied.
    plt = plots.plt()
    Tj, _, Sj = janaf()
    thj = compare.debye_from_entropy( Tj, Sj, gamma )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, f ), st in styled( vdos_files() ):
        E, g = curve( f )
        S = [ compare.entropy( E, g, t ) for t in Tj ]
        th = compare.debye_from_entropy( Tj, S )
        ax.plot( Tj, th, label = lbl, **st )
        soft = compare.softening( E, g, Tj, Sj, gamma )
        print( f'{lbl}: S/(S_JANAF-gamma T)-1 at', ' '.join(
            f'{t:g}K {100 * ( s / ( sj - gamma * t ) - 1 ):+.1f}%'
            for t, s, sj in zip( Tj, S, Sj, strict = True )
            if t in ( 100, 200, 298.15, 500, 1000, 1500 ) ),
               '; phonon energies implied by the entropy at', ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( Tj, soft,
                                                       strict = True )
            if t in ( 100, 200, 298.15, 500, 1000, 1500 ) ) )
        if f == inp / fn:
            k = np.isin( Tj, ( 298.15, 600, 1000 ) )
            sm = compare.scaled_msd( f, Tj[k], 1 + soft[k] )
            print( f'{lbl}: msd with the phonon energies scaled to the'
                   ' entropy at 298.15, 600, 1000K', ' '.join(
                       f'{x:.5f}' for x in sm ), 'Aa^2 (harmonic', ' '.join(
                           f'{msd( f, t ):.5f}' for t in Tj[k] ), ')' )
    ax.plot( Tj, thj, 'ko', ms = 3, label = compare.measured(
        'from the entropy of NIST-JANAF Be-001' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Debye temperature from the entropy [K]' )
    ax.set_xlim( 0, 1500 )
    ax.legend( frameon = False, fontsize = 7, loc = 'lower right' )
    plots.save( fig, 'debye.svg' )
    print( 'NIST-JANAF: Debye temperature from the entropy at', ' '.join(
        f'{t:g}K {x:.0f}K' for t, x in zip( Tj, thj, strict = True )
        if t in ( 100, 200, 298.15, 500, 1000, 1500 ) ) )

def mp_results():
    return json.loads( ( out / 'phonons.json' ).read_text() )

def proposed_uij( t ):
    # U11 and U33 (Aa^2) of the proposed file at t: the measured shape
    # scaled to the msd of its VDOS.
    u11, _, u33, _ = larsen()['neutron']
    m = msd( out / fn, t )
    s = 3 * m / ( 2 * u11 + u33 )
    return s * u11, s * u33

def plot_msd():
    # msd of the candidates against Ueq of Larsen et al. and Manninen and
    # Suortti, and U11, U33 of the proposed file and of phonopy (mp-87).
    plt = plots.plt()
    T = np.linspace( 2, 1500, 120 )
    meas = { k : ueq( v ) for k, v in larsen().items() }
    fig, axs = plt.subplots( 1, 2, figsize = ( 7.2, 3.8 ),
                             layout = 'constrained' )
    fl = [ x for x in files() if x[0] != lbl_prop ]
    for ( lbl, f ), st in styled( fl ):
        axs[0].plot( T, [ msd( f, t ) for t in T ], label = lbl, **st )
        m = msd( f, t_larsen )
        print( f'{lbl}: msd at 20, 100, 295, 600, 1000K', ' '.join(
            f'{msd( f, t ):.5f}' for t in ( 20, 100, 295, 600, 1000 ) ),
               'Aa^2; at 295K against Ueq', ', '.join(
                   f'{k} {100 * ( m / u - 1 ):+.1f}%'
                   for k, ( u, _ ) in meas.items() ) )
    for ( k, ( u, du ) ), mk, name in zip(
            meas.items(), 'oD', ( 'neutron, Larsen et al. 1980',
                                  'X-ray, Larsen and Hansen 1984' ),
            strict = True ):
        axs[0].errorbar( [ t_larsen ], [ u ], [ du ], fmt = 'k' + mk,
                         ms = 4, mfc = 'none',
                         label = compare.measured( f'Ueq, {name}' ) )
        print( f'Larsen et al. ({k}): Ueq {u:.5f}({du:.5f}) Aa^2,'
               f' U33/U11 {larsen()[k][2] / larsen()[k][0]:.3f}' )
    axs[0].set_xlabel( 'Temperature [K]' )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_xlim( 0, 1500 )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    Tu = np.linspace( 2, 600, 60 )
    up = np.array( [ proposed_uij( t ) for t in Tu ] )
    st = compare.style( lbl_prop )
    axs[1].plot( Tu, up[:, 0], label = f'{lbl_prop}, U11', **st )
    axs[1].plot( Tu, up[:, 1], label = 'U33', **{ **st, 'ls' : ':' } )
    res = mp_results()['temperatures']
    tm = np.array( [ float( t ) for t in res ] )
    k = tm <= 600
    st = compare.style( lbl_mp )
    axs[1].plot( tm[k], [ res[t]['U_plane'] for t in res if float( t ) <= 600 ],
                 marker = 'o', ms = 3, label = 'phonopy, mp-87, U11',
                 **{ **st, 'ls' : '--' } )
    axs[1].plot( tm[k], [ res[t]['U_c'] for t in res if float( t ) <= 600 ],
                 marker = 's', ms = 3, label = 'U33', **{ **st, 'ls' : ':' } )
    for name, u in larsen().items():
        axs[1].errorbar( [ t_larsen, t_larsen ], [ u[0], u[2] ],
                         [ u[1], u[3] ], fmt = 'ko' if name == 'neutron'
                         else 'kD', ms = 4, mfc = 'none' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylabel( 'U11 and U33 [Aa^2]' )
    axs[1].set_xlim( 0, 600 )
    axs[1].set_ylim( 0, None )
    axs[1].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    u11, u33 = proposed_uij( t_larsen )
    print( f'proposed at 295K: U11 {u11:.5f} U33 {u33:.5f} Aa^2' )
    for t, v in res.items():
        print( f'phonopy mp-87 at {t}K: U11 {v["U_plane"]:.5f} U33'
               f' {v["U_c"]:.5f} Aa^2, U33/U11 {v["U_c"] / v["U_plane"]:.3f}'
               f', anisotropy {v["anisotropy"]:.3f}' )

# Symmetry points of the hexagonal Brillouin zone (reduced coordinates of
# the reciprocal cell, gamma = 120 degrees between a and b), and the path
# of the dispersion plot. For ncrystal-datalib, the directions from Gamma
# and from A, with the reduced wave vector xi of the vector given.
points = { 'Gamma' : ( 0, 0, 0 ), 'M' : ( 0.5, 0, 0 ),
           'K' : ( 1 / 3, 1 / 3, 0 ), 'A' : ( 0, 0, 0.5 ),
           'L' : ( 0.5, 0, 0.5 ), 'H' : ( 1 / 3, 1 / 3, 0.5 ) }
directions = { 'Gamma-M' : ( 'Gamma', ( 1, 0, 0 ), 0.5 ),
               'Gamma-K' : ( 'Gamma', ( 1, 1, 0 ), 1 / 3 ),
               'Gamma-A' : ( 'Gamma', ( 0, 0, 1 ), 0.5 ),
               'A-L' : ( 'A', ( 1, 0, 0 ), 0.5 ),
               'A-H' : ( 'A', ( 1, 1, 0 ), 1 / 3 ) }

@functools.cache
def mp_phonopy():
    return phonons.load_mp( inp / 'mp-87_force_constants.json.xz' )

def mp_bands( name, n = 50 ):
    # xi and branches (THz) of mp-87 along a direction (n steps), followed
    # through crossings by phonopy's band connection, and the largest
    # second difference along a branch.
    start, v, xmax = directions[name]
    xi = np.linspace( 0, xmax, n + 1 )
    q = np.asarray( points[start] ) + np.outer( xi, v )
    ph = mp_phonopy()
    ph.run_band_structure( [ q ], is_band_connection = True )
    f = np.array( ph.band_structure.frequencies[0] )
    return xi, f, float( np.abs( np.diff( f, 2, axis = 0 ) ).max() )

def mp_points():
    # Frequencies (THz) of mp-87 at the symmetry points, distinct values
    # (degenerate ones once).
    ph = mp_phonopy()
    ph.run_qpoints( list( points.values() ) )
    res = {}
    for k, f in zip( points, ph.qpoints.frequencies, strict = True ):
        v = []
        for x in sorted( f ):
            if x > 0.5 and not ( v and abs( x - v[-1] ) < 0.02 ):
                v.append( float( x ) )
        res[k] = v
    return res

# Degeneracy of the levels of Table 1 of Stedman et al. by label (hcp,
# standard dimensions of the irreducible representations).
degeneracy = { 'Gamma3+' : 1, 'Gamma5+' : 2, 'K1' : 1, 'K3' : 1, 'K5' : 2,
               'K6' : 2, 'A1' : 2, 'A3' : 4 }

def stedman():
    # {point: [(label, nu, error, degeneracy)]} of Table 1 of Stedman et al.
    # (80K, THz), labels as printed.
    res = {}
    for r in table( 'stedman1976_table1.csv' ):
        lbl = r['label']
        pt = next( p for p in points if lbl.startswith( p ) )
        d = degeneracy.get( lbl, 1 if pt == 'M' else 2 )
        res.setdefault( pt, [] ).append( ( lbl, float( r['freq_THz'] ),
                                           float( r['err_THz'] ), d ) )
    return res

def mp_levels( freqs, sizes ):
    # The sorted frequencies of the optical (or all) modes at a point split
    # into consecutive groups whose sizes are an ordering of sizes (the
    # degeneracies measured), with the least spread within the groups (the
    # force constants of mp-87 split degenerate modes by up to 0.18 THz).
    # Returns [(size, mean frequency)].
    f = sorted( freqs )
    best = None
    for order in set( itertools.permutations( sizes ) ):
        i, groups = 0, []
        for n in order:
            groups.append( f[i:i + n] )
            i += n
        spread = sum( g[-1] - g[0] for g in groups )
        if best is None or spread < best[0]:
            best = ( spread, [ ( len( g ), float( np.mean( g ) ) )
                               for g in groups ] )
    return best[1]

def mp_vs_stedman():
    # mp-87 against Table 1 of Stedman et al.: at each point, the measured
    # levels and the levels of mp-87 of the same degeneracy, matched in
    # order of frequency (by value, not by label: the labels H1 and H3+ of
    # the table appear swapped). Returns [(point, label, measured, mp-87)].
    ph = mp_phonopy()
    ph.run_qpoints( list( points.values() ) )
    out = []
    for pt, freqs in zip( points, ph.qpoints.frequencies, strict = True ):
        meas = stedman()[pt]
        f = sorted( freqs )[3:] if pt == 'Gamma' else sorted( freqs )
        lv = mp_levels( f, [ m[3] for m in meas ] )
        for d in sorted( { m[3] for m in meas } ):
            ms = sorted( ( m for m in meas if m[3] == d ),
                         key = lambda m: m[1] )
            cs = sorted( x for n, x in lv if n == d )
            out.extend( ( pt, m[0], m[1], c )
                        for m, c in zip( ms, cs, strict = True ) )
    return out

def mp_velocities():
    # Sound velocities (m/s) of mp-87 along [100] and [001] (from the
    # frequencies at xi = 0.005), and its Debye temperature at 0K from the
    # sound velocities in 4000 random directions.
    ph = mp_phonopy()
    cell = ph.primitive.cell
    rec = 2 * np.pi * np.linalg.inv( cell ).T # rows, 1/Aa
    res = {}
    for name, h in ( ( 'Gamma-M', ( 0.005, 0, 0 ) ),
                     ( 'Gamma-A', ( 0, 0, 0.005 ) ) ):
        ph.run_qpoints( [ h ] )
        f = ph.qpoints.frequencies[0][:3]
        k = np.linalg.norm( np.asarray( h ) @ rec ) * 1e10
        res[name] = 2 * np.pi * f * 1e12 / k
    u = np.random.default_rng( 2 ).normal( size = ( 4000, 3 ) )
    u /= np.linalg.norm( u, axis = 1 )[:, None]
    qc = 0.01 * u
    ph.run_qpoints( qc @ np.linalg.inv( rec ) )
    hv = ph.qpoints.frequencies[:, :3] * THZ / 0.01 # meV Aa
    V = abs( np.linalg.det( cell ) ) / 2
    ed3 = 18 * np.pi**2 / ( V * ( hv**-3.0 ).sum( axis = 1 ).mean() )
    return res, ed3**( 1 / 3 ) * 1e-3 / compare.KB

def plot_dispersion():
    # Branches of mp-87 along the path. Printed: its frequencies at the
    # symmetry points, sound velocities and Debye temperature at 0K.
    plt = plots.plt()
    names = list( directions )
    fig, axs = plt.subplots( 1, len( names ), figsize = ( 7.2, 4.0 ),
                             sharey = True, layout = 'constrained',
                             width_ratios = [ directions[n][2]
                                              for n in names ] )
    st = compare.style( lbl_mp )
    for ax, name in zip( axs, names, strict = True ):
        xi, f, d2 = mp_bands( name )
        for i, b in enumerate( f.T ):
            ax.plot( xi, b, label = lbl_mp if ( i == 0 and ax is axs[0] )
                     else None, **{ **st, 'lw' : 1 } )
        print( f'mp-87 along {name}: largest second difference'
               f' {d2:.3f} THz' )
        start, _, xmax = directions[name]
        end = name.split( '-' )[1]
        for pt, x in ( ( start, 0.0 ), ( end, xmax ) ):
            for _, nu, err, _ in stedman()[pt]:
                ax.errorbar( [ x ], [ nu ], [ err ], fmt = 'ko', ms = 3,
                             mfc = 'none', label = compare.measured(
                                 'Stedman et al. 1976, 80 K' ) if (
                                     ax is axs[0] and pt == 'M'
                                     and nu == 17.79 ) else None )
        ax.set_title( name, loc = 'left', fontsize = 8 )
        ax.set_xlim( 0, directions[name][2] )
        ax.set_xlabel( 'xi' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 22.5 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for k, v in mp_points().items():
        print( f'mp-87 at {k}:', ' '.join( f'{x:.2f}' for x in v ), 'THz' )
    rows = mp_vs_stedman()
    r = np.array( [ c / m - 1 for _, _, m, c in rows ] )
    for pt, lbl, m, c in rows:
        print( f'mp-87 against Stedman et al. at {pt}, {lbl}: {m:.2f} and'
               f' {c:.2f} THz, {100 * ( c / m - 1 ):+.1f}%' )
    nk = np.array( [ row[0] != 'K' for row in rows ] )
    print( f'mp-87 against Stedman et al.: {len( r )} levels, mean'
           f' {100 * r.mean():+.1f}%, from {100 * r.min():+.1f} to'
           f' {100 * r.max():+.1f}%, without K {100 * r[nk].min():+.1f}'
           f' to {100 * r[nk].max():+.1f}%' )
    vel, th = mp_velocities()
    print( 'mp-87 sound velocities:', '; '.join(
        f'{k} ' + ' '.join( f'{x:.0f}' for x in v ) for k, v in vel.items() ),
           f'm/s; Debye temperature at 0K {th:.0f}K' )

def bragg():
    # Printed: Bragg cross sections with the measured uij shape against the
    # isotropic file, and of mp-87 against the proposal.
    wl = np.linspace( 0.5, 3.9, 681 )
    for t in ( 20, 293.15, 600 ):
        ref = NC.load( f'{inp / fn};temp={t}K;comp=bragg' ).scatter.xsect(
            wl = wl )
        p = NC.load( f'{out / fn};temp={t}K;comp=bragg' ).scatter.xsect(
            wl = wl )
        m = NC.load( f'{out / fn_mp};temp={t}K;comp=bragg' ).scatter.xsect(
            wl = wl )
        r, rm = p / ref - 1, m / p - 1
        print( f'Bragg at {t}K, 0.5-3.9Aa: proposed against NCrystal 4.4.6'
               f' rms {100 * np.sqrt( np.mean( r**2 ) ):.2f}%, max'
               f' {100 * np.abs( r ).max():.2f}%; mp-87 against proposed rms'
               f' {100 * np.sqrt( np.mean( rm**2 ) ):.2f}%, max'
               f' {100 * np.abs( rm ).max():.2f}%' )
    hk = [ ( h.hkl_label, h.dspacing ) for h in NC.createInfo(
        f'{out / fn}' ).hklObjects() ][:6]
    print( 'first reflections:', hk )

def exfor_points( sub ):
    # Energies (eV), cross sections (barn) and temperature (K) of an EXFOR
    # subentry in input/. The Rainwater and Havens sets give wavelengths
    # (Aa) in their EN column.
    raw = json.loads( ( inp / f'exfor_{sub}.json' ).read_text() )['data']
    if dict( zip( raw['heads'], raw['units'], strict = True ) ).get(
            'EN' ) == 'ANGSTROM':
        c = dict( zip( raw['heads'], raw['data'], strict = True ) )
        E = NC.wl2ekin( np.asarray( c['EN'], dtype = float ) )
        x = np.asarray( c['DATA'], dtype = float )
    else:
        E, x, _ = compare.exfor( sub )
    k = ( E > 0 ) & ( x > 0 )
    return E[k], x[k], compare.exfor_temperature( sub )

# EXFOR data sets of the validation plots (and those left out), with notes
# from their sample descriptions.
exfor_room = { '13733002' : 'Harvey et al. 1982, sintered',
               '40207005' : 'Gerasimov et al. 1972, hot pressed, 60 um grains',
               '32767002' : 'Liu et al. 2017',
               '11204003' : 'Palevsky and Smith 1952',
               '11258002' : 'Rainwater and Havens 1944, 4.15 g/cm2',
               '22620002' : 'Koester and Waschkowski 1973' }
exfor_room_extra = {
    '40207004' : 'Gerasimov et al. 1972, hot pressed, 200-300 um grains',
    '40207002' : 'Gerasimov et al. 1972, pressed, 600 um grains, cut normal'
                 ' to axis',
    '40207003' : 'Gerasimov et al. 1972, pressed, 600 um grains, cut along'
                 ' axis',
    '30776002' : 'Adib et al. 1979, powder' }
exfor_temps = { '11204005' : 'Palevsky and Smith 1952',
                '21657002' : 'Kanda et al. 1980',
                '11204004' : 'Palevsky and Smith 1952',
                '21657003' : 'Kanda et al. 1980',
                '21657004' : 'Kanda et al. 1980',
                '21657005' : 'Kanda et al. 1980',
                '30776014' : 'Adib et al. 1979, powder' }
exfor_left_out = ( '13874002', '11258003', '11258004', '31178002' )

def xs_ratios( f, sub ):
    # ln(calculated/measured) of a data file against an EXFOR set, by energy
    # range: below the Bragg cut-off (5.2 meV), to 0.1 eV and above.
    E, x, T = exfor_points( sub )
    m = NC.load( f'{f};temp={T}K' )
    r = np.log( ( m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E ) )
                / x )
    out = {}
    for name, lo, hi in ( ( 'below 5.2 meV', 0, 0.0052 ),
                          ( '5.2 meV-0.1 eV', 0.0052, 0.1 ),
                          ( 'above 0.1 eV', 0.1, 1e9 ) ):
        s = ( lo <= E ) & ( hi > E )
        if s.any():
            out[name] = ( float( np.median( r[s] ) ),
                          float( np.sqrt( np.mean( r[s]**2 ) ) ),
                          int( s.sum() ) )
    return T, out

def print_xs():
    for sub in ( *exfor_room, *exfor_room_extra, *exfor_temps,
                 *exfor_left_out ):
        for lbl, f in ( ( 'NCrystal 4.4.6', inp / fn ),
                        ( 'proposed', out / fn ), ( 'mp-87', out / fn_mp ) ):
            T, r = xs_ratios( f, sub )
            print( f'EXFOR {sub} ({T:g}K) against {lbl}: median and rms of'
                   ' ln(calc/meas)', '; '.join(
                       f'{k} {a:+.3f} {b:.3f} ({n})'
                       for k, ( a, b, n ) in r.items() ) )

def plot_xs():
    # Total cross sections at 293.15K against the EXFOR sets at room
    # temperature, and at 100 to 973K below 30 meV.
    plt = plots.plt()
    E = np.geomspace( 1e-4, 10.0, 700 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 7.0 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in styled( files() ):
        m = NC.load( f'{f};temp=293.15K' )
        axs[0].plot( E, m.scatter.xsect( ekin = E )
                     + m.absorption.xsect( ekin = E ), label = lbl, **st )
    for ( sub, note ), mk in zip( exfor_room.items(), 'osDv^<',
                                  strict = True ):
        Ex, x, _ = exfor_points( sub )
        axs[0].plot( Ex, x, 'k' + mk, ms = 2.5, mfc = 'none', mew = 0.5,
                     label = compare.measured( f'{note} (EXFOR {sub})' ) )
    axs[0].set_title( 'At 293.15 K (Palevsky and Smith: 300 K)', loc = 'left',
                      fontsize = 9 )
    E2 = np.geomspace( 5e-4, 0.03, 300 )
    temps = sorted( { exfor_points( s )[2] for s in exfor_temps } )
    for i, t in enumerate( temps ):
        for ( lbl, f ), st in styled( files()[1:] ):
            m = NC.load( f'{f};temp={t}K' )
            axs[1].plot( E2, m.scatter.xsect( ekin = E2 )
                         + m.absorption.xsect( ekin = E2 ),
                         label = f'{t:g} K' if lbl == lbl_prop else None,
                         **{ **st, 'color' : f'C{i}' } )
    for sub in exfor_temps:
        Ex, x, t = exfor_points( sub )
        k = Ex < 0.03
        axs[1].plot( Ex[k], x[k], 'o', ms = 2.5, mfc = 'none', mew = 0.5,
                     color = f'C{temps.index( t )}' )
    axs[1].set_title( 'Proposed (solid) and mp-87 (dashed) against Palevsky'
                      ' and Smith,\nKanda et al. and Adib et al. (circles)',
                      loc = 'left', fontsize = 8 )
    for ax, ( lo, hi ) in zip( axs, ( ( E[0], E[-1] ), ( E2[0], E2[-1] ) ),
                               strict = True ):
        ax.set_xscale( 'log' )
        ax.set_yscale( 'log' )
        ax.set_xlim( lo, hi )
        ax.set_xlabel( 'Neutron energy [eV]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.legend( frameon = False, fontsize = 6 )
    axs[1].set_ylim( 0.03, 10 )
    plots.save( fig, 'xs.svg' )
    m = NC.load( f'{out / fn};temp=293.15K' )
    for e in ( 0.0025, 0.0253, 1.0 ):
        parts = { c : NC.load( f'{out / fn};temp=293.15K;comp={c}'
                               ).scatter.xsect( ekin = e )
                  for c in ( 'inelas', 'bragg', 'elas' ) }
        print( f'proposal at 293.15K and {1e3 * e:g} meV: inelastic'
               f' {parts["inelas"]:.4f}, Bragg {parts["bragg"]:.4f},'
               f' incoherent elastic {parts["elas"] - parts["bragg"]:.4f},'
               f' absorption {m.absorption.xsect( ekin = e ):.4f} barn' )
    for t in ( 20, 77, 100, 293.15 ):
        for lbl, f in ( ( 'NCrystal 4.4.6', inp / fn ),
                        ( 'mp-87', out / fn_mp ) ):
            m = NC.load( f'{f};temp={t}K' )
            print( f'{lbl} at {t}K and 2 meV: inelastic'
                   f' {m.scatter.xsect( ekin = 0.002 ):.4f}, absorption'
                   f' {m.absorption.xsect( ekin = 0.002 ):.4f} barn' )

def main():
    plt = plots.plt() # noqa: F841
    plot_structures()
    d = expansion()
    plot_vdos()
    plot_heatcapacity( d )
    plot_debye()
    plot_msd()
    plot_dispersion()
    bragg()
    plot_xs()
    print_xs()
    print( 'header-only variant:', fn_nouij )
    datalib()

def r4( y ):
    return [ float( f'{v:.4g}' ) for v in y ]

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

alcock_ref = ref( [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ],
                  'Thermodynamic Properties of the Group IIA Elements',
                  'Journal of Physical and Chemical Reference Data 22 (1993)'
                  ' 1-85', 1993, alcock_doi )
larsen_ref = ref( [ 'F.K.Larsen', 'N.K.Hansen' ], 'Diffraction study of the'
                  ' electron density distribution in beryllium metal',
                  'Acta Crystallographica B40 (1984) 169-179', 1984,
                  '10.1107/S0108768184001932' )
janaf_ref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                 ' Edition, table Be-001 (beryllium, crystal and liquid)',
                 'Journal of Physical and Chemical Reference Data, Monograph'
                 ' 9 (1998)', 1998, '10.18434/T42S31' )
mp_ref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )

def gamma_toml():
    return ( f'gamma = [{gamma_range[0]:.4e}, {gamma_range[1]:.4e}]\n'
             f'gamma_reference = "{alcock_doi}"' )

def exfor_toml( subs, extra = () ):
    return '\n'.join( f'[[plot.data]]\nexfor = "{s}"\n'
                      + ( 'extra = true\n' if s in extra else '' )
                      for s in subs )

def validation():
    # The validation file of ncrystal-datalib (numbers from the printouts
    # of this script).
    gt = gamma_toml()
    # On request: Liu et al. 2017 (the same texture effects as Harvey et al.
    # 1982 and Gerasimov et al. 1972, noisier and 3.6% low above 0.1 eV), and
    # at 100 to 440 K Kanda et al. 1980 at 300 K (Palevsky and Smith 1952
    # give all three temperatures).
    room = exfor_toml( [ *exfor_room, *exfor_room_extra ],
                       ( '32767002', '11258002', *exfor_room_extra ) )
    cold = exfor_toml( [ '11204005', '11204003', '11204004', '21657002',
                         '30776014' ], ( '21657002', '30776014' ) )
    hot = exfor_toml( [ '21657003', '21657004', '21657005' ] )
    return f"""\
# Validation of {fn} against measured total cross sections, the heat
# capacity measured by Ahlers, the evaluated heat capacity and entropy of
# NIST-JANAF, the displacements measured by neutron and X-ray diffraction
# on single crystals, and the phonon frequencies measured at 80 K.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project mp-87"
reason = "Phonons from DFT (Materials Project, VASP and pheasy, at a relaxed \
cell with a and c 1.2 and 0.7% smaller than those of {fn}), stiffer \
than those of {fn}: \
mean squared displacement at 295 K 6.9% below the neutron value of Larsen \
et al. 1980 ({fn}: 5.2%), heat capacity 32% above the measurements of \
Ahlers 1966 at 5 K (19%) and 5.5% below Cp of NIST-JANAF at 298.15 K \
(4.0%), with an elastic Debye temperature of 1359 K against 1481(16) K \
from the heat capacity. Its phonon frequencies at the symmetry points are \
4.5% above those measured at 80 K by Stedman et al. 1976 on average. Its \
Bragg cross sections differ from those of {fn} by 0.5% rms at 293 K."
extra = true

[[plot]]
kind = "total_xs"
title = "room temperature"
cfg = [""]
extra_cfg = ["bragg=0", "temp=20K"]
comment = "Above 0.1 eV the cross section is that of the free atoms with \
their thermal motion, and the measurements of Harvey et al. 1982 agree \
within 0.3% (median, rms 0.7%), those of Koester and Waschkowski 1973 at \
1.25 and 5.2 eV within 0.3%: a test of the scattering length of Be. Between \
the Bragg cut-off at 5.2 meV (3.96 Aa) and 0.1 eV the measured values \
scatter by 12 to 18% (rms) around the curve, from texture and extinction in \
the pressed and sintered samples, and the coarse grained samples of \
Gerasimov et al. 1972 (on request) by 21 to 60%. Below the cut-off only \
absorption, incoherent and inelastic scattering remain in the model: there \
the samples of Harvey et al. 1982, Gerasimov et al. 1972 (60 um grains) and \
Adib et al. 1979 (powder, on request) have 1.9 to 2.5 times the calculated \
cross section, from small angle scattering by pores and grain boundaries and \
from impurities, which a data file of the pure crystal does not contain. \
Palevsky and Smith 1952 at 300 K are 1% below the curve there (median), 6% \
below that of 300 K. On request: Liu et al. 2017, with the same texture \
effects, more scatter and 3.6% below the curve above 0.1 eV. The phonon \
spectrum of the Materials Project (on request) gives 3% less below the \
cut-off at 293 K. Not shown: Harvey et al. 1982 (EXFOR 13874002, a thin \
sample, 48% above the curve above 0.1 eV), Rainwater and Havens 1944 (EXFOR \
11258003 and 11258004, thick samples, 23 and 46% below their thin sample), \
Duggal 1962 (EXFOR 31178002, imperfect single crystals behind a \
monochromator)."
xmin = 1e-4
xmax = 10

{room}
[[plot]]
kind = "total_xs"
title = "100 to 440 K, below the Bragg cut-off"
cfg = ["temp=100K", "temp=300K", "temp=440K"]
comment = "Below the Bragg cut-off (5.2 meV) the cross section of Be is \
mostly inelastic scattering, which rises steeply with temperature: at 2 meV \
0.017 barn at 100 K and 0.52 barn at 293 K, against 0.027 barn of \
absorption. Palevsky and Smith 1952 measured at 100, 300 and 440 K: 40% \
above the curve at 100 K, 6% below at 300 K and 12% below at 440 K. Kanda et \
al. 1980 at 300 K (5 cm thick sample, on request) are 9% above. At 100 K \
impurities and small angle scattering, independent of temperature, add most \
to the measured values. Adib et al. 1979 (powder, 103 K, on request) are 4 \
to 14 times higher below the cut-off (median 8)."
xmin = 5e-4
xmax = 0.03

{cold}
[[plot]]
kind = "total_xs"
title = "573 to 973 K"
cfg = ["temp=573K", "temp=773K", "temp=973K"]
comment = "Kanda et al. 1980 (5 cm thick sample): below the Bragg cut-off \
12, 10 and 5% above the curve at 573, 773 and 973 K (medians), between the \
cut-off and 0.1 eV 9 to 13% below it, and above 0.1 eV within 3.5%. One \
harmonic phonon spectrum is used at all temperatures, while the entropy of \
NIST-JANAF implies phonon energies 3 to 8% lower than those of the curve \
from 500 to 1000 K."
xmin = 5e-4
xmax = 1

{hot}
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Ahlers 1966 measured zone refined Be from 1.4 to 30 K, shown is \
his fit (uncertainty of the lattice part 3 to 4%). The Debye temperature of \
its T^3 term is 1481(16) K, that of the curve 1393 K and that of the \
Materials Project (on request) 1348 K (at 5 K): the curve is 19% above at \
5 K, 9% at 10 K, 5% at 20 K and 3% below at 30 K. From 100 to 298.15 K it \
is 2 to 4% \
below Cp of NIST-JANAF, 3% at 298.15 K after removing Cp - Cv (0.15 \
J/(K mol), from the thermal expansion of Gordon 1949). From 40 to 300 K the \
only measurements are those of Hill and Smith 1953 on a commercial sample \
with 0.15% chlorine, as fitted by Alcock et al. 1993 (on request): the \
curve is 35 to 37% below them at 40 and 50 K. Their own fit below 20 K \
(Debye temperature 1160 K) is about twice as high as the measurements of \
Ahlers, and Alcock et al. consider their values above 20 K too high as \
well. Above 500 K Cp rises far above any harmonic Cv (the curve is 22% \
below it at 1500 K)."
xmin = 2
xmax = 1500

[[plot.data]]
literature = "ahlers1966_be"
{gt}

[[plot.data]]
literature = "janaf_be001_be"
{gt}

[[plot.data]]
literature = "alcock1993_be_hillsmith"
{gt}
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy of NIST-JANAF (S(298.15 K) = 9.44 J/(K mol)) implies \
phonon energies 1.2% lower than those of the curve at 100 K, 1.5% at \
298.15 K, 3.1% at 500 K and 7.5% at 1000 K: a slight stiffness at room \
temperature, and the softening of the phonons on heating. The Materials \
Project (on request) is 3.3% too stiff at 298.15 K."
xmin = 100
xmax = 1500

[[plot.data]]
literature = "janaf_be001_be_entropy"
{gt}

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Ueq at 295 K from neutron diffraction on a single crystal \
(Larsen, Lehmann and Merisalo 1980: 0.00578(2) Aa^2) and from X-ray \
diffraction (Larsen and Hansen 1984: 0.00594(2) Aa^2), both corrected for \
thermal diffuse scattering. The curve is 5.2% below the neutron value and \
7.7% below the X-ray value, the Materials Project (on request) 6.9% and \
9.4%. With its phonon energies lowered by the 1.5% that the entropy of \
NIST-JANAF implies at 298.15 K the curve would be 2.4% higher."
xmin = 2
xmax = 1500

[[plot.data]]
literature = "larsen1984_be_neutron"
element = "Be"

[[plot.data]]
literature = "larsen1984_be_xray"
element = "Be"

[[plot]]
kind = "uij"
title = "anisotropic displacements"
cfg = [""]
comment = "The shape of the uij of {fn} is that measured by neutron \
diffraction at 295 K (Larsen, Lehmann and Merisalo 1980, U33/U11 = 0.905), \
where it agrees by construction. X-ray diffraction gives 0.877 (Larsen and \
Hansen 1984, on request), phonopy with the force constants of the Materials \
Project 0.885 at 293 K, 0.925 at 20 K and 0.863 at 600 K. The magnitudes are \
those of the phonon spectrum: 5.2% below the neutron values at 295 K. The \
shape changes the Bragg cross sections at 293 K by only 0.07% rms."
xmin = 2
xmax = 600

[[plot.data]]
literature = "larsen1984_be_uij"

[[plot.data]]
literature = "larsen1984_be_uij_xray"
extra = true

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-K", "Gamma-A", "A-L", "A-H"]
comment = "Phonon frequencies at the symmetry points measured at 80 K by \
Stedman et al. 1976 (inelastic neutron scattering on a single crystal, \
errors 0.03 to 0.05 THz), against the branches of the Materials Project \
mp-87 (on request, with its data file). Matched by value among the levels \
of the same degeneracy at each point, mp-87 is 4.5% higher on average: 1.4 \
to 7.3% at Gamma, M, A, L and H, and from 3.2% lower to 13.0% higher at K. \
From 80 to 300 K the measured frequencies fall by 0.06 to 0.13 THz (Gamma5+ \
13.64(3) THz at 300 K). The force constants behind the phonon spectrum of \
{fn} are not published, so it has no branches in this plot. xi is along \
(xi,0,0), (xi,xi,0) and (0,0,xi) from Gamma and along (xi,0,1/2) and \
(xi,xi,1/2) from A, in reciprocal lattice units (M, K, A, L and H at the \
ends)."

[[plot.data]]
literature = "stedman1976_be"

[[plot.data]]
literature = "materialsproject_mp87_be"
line = true
line_reason = "Branches at 50 steps per direction, followed through \
crossings by the band connection of phonopy: the largest second difference \
along a branch is 0.155 THz (along Gamma-K, at most 0.039 THz elsewhere), \
and the curves were checked by eye."
vdos_of_datafile = "{fn_mp}"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Be is available as \
numbers in open sources."
"""

def mp_branches():
    # Series of the branches of mp-87 along the directions, for
    # ncrystal-datalib (no labels).
    series = []
    for name in directions:
        xi, f, _ = mp_bands( name )
        series.extend( { 'direction' : name, 'xi' : r4( xi ),
                         'frequency_THz' : r4( b ) } for b in f.T )
    return series

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data file of the other candidate.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    where = { 'Gamma' : ( 'Gamma', 0.0 ), 'M' : ( 'Gamma-M', 0.5 ),
              'K' : ( 'Gamma-K', 1 / 3 ), 'A' : ( 'Gamma-A', 0.5 ),
              'L' : ( 'A-L', 0.5 ), 'H' : ( 'A-H', 1 / 3 ) }
    series = []
    for pt, rows in stedman().items():
        d, x = where[pt]
        s = { 'temperature_K' : 80.0, 'direction' : d,
              'xi' : r4( [ x ] * len( rows ) ),
              'frequency_THz' : [ r[1] for r in rows ],
              'frequency_err_THz' : [ r[2] for r in rows ] }
        if pt == 'Gamma':
            s['method'] = 'neutron'
        series.append( s )
    compare.export_literature(
        'stedman1976_be', ref( [ 'R.Stedman', 'Z.Amilius', 'R.Pauli',
                                 'O.Sundin' ], 'Phonon spectrum of beryllium'
                               ' at 80 K', 'Journal of Physics F: Metal'
                               ' Physics 6 (1976) 157-166', 1976,
                               '10.1088/0305-4608/6/2/012' ),
        'Phonon frequencies of beryllium at the symmetry points Gamma, M, K,'
        ' A, L and H of the hexagonal Brillouin zone, measured at 80 K by'
        ' inelastic neutron scattering on a single crystal (Table 1 of the'
        ' publication, with errors). M, K and A are at the ends of'
        ' (xi,0,0), (xi,xi,0) and (0,0,xi) from Gamma, L and H at the ends'
        ' of (xi,0,1/2) and (xi,xi,1/2) from A, in reciprocal lattice units.'
        ' One series per point, without the labels of the table, whose H1'
        ' and H3+ appear swapped against the figures of the publication.',
        'dispersion', series )
    compare.export_literature(
        'materialsproject_mp87_be', mp_ref,
        'Phonon branches of beryllium calculated with phonopy from the force'
        ' constants of the Materials Project (VASP and pheasy, relaxed'
        ' cell a = 2.2590, c = 3.5597 Aa), entry mp-87,'
        ' https://www.materialsproject.org/materials/mp-87, along (xi,0,0),'
        ' (xi,xi,0) and (0,0,xi) from Gamma and (xi,0,1/2) and (xi,xi,1/2)'
        ' from A, in reciprocal lattice units, at 50 steps per direction.',
        'dispersion', mp_branches(), calculated = True, terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )
    Ta = np.array( [ 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30 ] )
    err = np.sqrt( ( 0.0008e-3 * Ta )**2 + ( 0.02e-6 * Ta**3 )**2
                   + ( 0.04e-9 * Ta**5 )**2 )
    compare.export_literature(
        'ahlers1966_be', alcock_ref,
        'Heat capacity Cp of beryllium from 1.5 to 30 K, from the fit of'
        ' G. Ahlers (Physical Review 145 (1966) 419) to his measurements'
        ' from 1.4 to 30 K on zone refined Be (residual resistance ratio'
        ' 1100), as given by Alcock et al. (Eq. 2-1 of the publication):'
        ' Cp = 1.714e-4 T + 0.598e-6 T^3 + 0.185e-9 T^5 J/(K mol), with'
        ' uncertainties of the coefficients of 0.0008e-4, 0.02e-6 and'
        ' 0.04e-9 (combined here as independent). Ahlers did not list his'
        ' measured values.', 'heat_capacity',
        [ { 'temperatures_K' : Ta, 'cp_J_per_K_mol' : r4( alcock_cp( Ta ) ),
            'cp_err_J_per_K_mol' : r4( err ) } ] )
    Th = np.array( [ 40, 50, 60, 70, 80, 90, 100, 125, 150, 175, 200, 250,
                     298.15 ] )
    compare.export_literature(
        'alcock1993_be_hillsmith', alcock_ref,
        'Heat capacity Cp of beryllium from 40 to 298.15 K from Eqs. 2-3 and'
        ' 2-4 of the publication, fitted by the evaluators to the smoothed'
        ' values of R. W. Hill and P. L. Smith (Philosophical Magazine 44'
        ' (1953) 636), measured on a commercial sample with 0.15 wt. %'
        ' chlorine and 0.1 wt. % oxygen and read from a line through their'
        ' points in a small graph. The evaluators consider these values'
        ' probably too high, as those of Hill and Smith below 20 K are well'
        ' above the more accurate measurements of Ahlers 1966.',
        'heat_capacity', [ { 'temperatures_K' : Th,
                             'cp_J_per_K_mol' : r4( alcock_cp( Th ) ) } ],
        calculated = True )
    T, cp, S = janaf()
    compare.export_literature(
        'janaf_be001_be', janaf_ref,
        'Heat capacity Cp of alpha-beryllium (hcp) from 100 to 1500 K, from'
        ' table Be-001 of NIST-JANAF (transition to the bcc phase at 1527 K'
        ' there). An evaluation of calorimetry, so shown as calculated.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ],
        calculated = True )
    compare.export_literature(
        'janaf_be001_be_entropy', janaf_ref,
        'Entropy of alpha-beryllium (hcp) from 100 to 1500 K, from table'
        ' Be-001 of NIST-JANAF (S(298.15 K) = 9.440 J/(K mol)). An'
        ' evaluation of calorimetry, so shown as calculated.',
        'entropy', [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ],
        calculated = True )
    lars = larsen()
    origin = {
        'neutron' : ( 'neutron diffraction on a single crystal by F. K.'
                      ' Larsen, M. S. Lehmann and M. Merisalo (Acta'
                      ' Crystallographica A36 (1980) 159), as given in the'
                      ' abstract of the publication' ),
        'xray' : ( 'the joint high-order refinement of the X-ray'
                   ' diffraction data of the publication (Mo and Ag'
                   ' K-alpha, single crystal), as given in its abstract' ) }
    for k, o in origin.items():
        u, du = ueq( lars[k] )
        compare.export_literature(
            f'larsen1984_be_{k}', larsen_ref,
            f'Ueq = (2 U11 + U33)/3 of beryllium at 295 K from {o}, corrected'
            ' for thermal diffuse scattering. U11 and U33 and their errors'
            f' ({lars[k][0]}({lars[k][1]}) and {lars[k][2]}({lars[k][3]})'
            ' Aa^2) combined as independent.', 'msd',
            [ { 'temperatures_K' : [ t_larsen ], 'msd_AA2' : r4( [ u ] ),
                'msd_err_AA2' : r4( [ du ] ) } ] )
    for k, ident in ( ( 'neutron', 'larsen1984_be_uij' ),
                      ( 'xray', 'larsen1984_be_uij_xray' ) ):
        u11, d11, u33, d33 = lars[k]
        compare.export_literature(
            ident, larsen_ref,
            'Anisotropic displacements of beryllium (site 2c, U22 = U11, U12'
            f' = U11/2, U13 = U23 = 0) at 295 K from {origin[k]}, corrected'
            ' for thermal diffuse scattering.', 'uij',
            [ { 'site' : 'Be', 'component' : c, 'temperatures_K' : [ t_larsen ],
                'uij_AA2' : [ v ], 'uij_err_AA2' : [ dv ] }
              for c, v, dv in ( ( 'U11', u11, d11 ), ( 'U33', u33, d33 ) ) ] )

if __name__ == '__main__':
    main()
