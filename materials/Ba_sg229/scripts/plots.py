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
# VDOS of the old and new file, Debye temperatures from the measured
# entropies and from the Debye-Waller factors of Peng et al. 1996, heat
# capacity against Alcock et al. 1993, msd, total cross sections of the old
# and new file, and the only measured total cross sections in EXFOR. Also
# the validation data for ncrystal-datalib.

import NCrystal as NC
import numpy as np
from produce import debye_msd, fn, peng_B, peng_T, theta_from_msd

from ncdataprep import compare, matutils, plots

el = 'Ba'
exfor_havens = '11361007'

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1, Table 6-4
# (adopted Cp and S of Ba, J/(K mol), checked against the page image) and
# section 6.7 (adopted electronic heat capacity coefficient gamma).
alcock = { 'doi' : '10.1063/1.555935',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555935.pdf',
           'table' : 'Table 6-4', 'gamma' : 2.7e-3 }
alcock_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
             120, 140, 160, 180, 200, 220, 240, 260, 280, 298.15 ]
alcock_cp = [ 0.2460, 1.8789, 5.2932, 9.2735, 12.540, 15.017, 16.950,
              18.474, 19.674, 20.611, 21.907, 22.728, 23.410, 23.904, 24.280,
              24.861, 25.313, 25.695, 26.038, 26.364, 26.686, 27.016, 27.365,
              27.740, 28.110 ]
alcock_S = [ 0.0798, 0.6334, 1.9980, 4.0692, 6.5058, 9.0208, 11.487,
             13.854, 16.102, 18.225, 22.108, 25.550, 28.629, 31.418, 33.956,
             38.437, 42.305, 45.710, 48.757, 51.517, 54.045, 56.381, 58.557,
             60.598, 62.352 ]

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def theta_new():
    return NC.createInfo( str( files()[1][1] ) ).dyninfos[0].debyeTemperature()

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new and old file, COD 9008529 (Wyckoff 1963, 300K, '
                 'a=5.025)', new, '-' ),
               ( 'COD 9012729 (Hirst et al. 1956, 25C, a=5.013)',
                 cif( 'cod_9012729.cif' ), '--' ),
               ( 'COD 9008528 (Wyckoff 1963, 5K, a=5.000)',
                 cif( 'cod_9008528.cif' ), ':' ),
               ( 'mp-122 (DFT, Cmcm, near bcc, 2.5% larger volume)',
                 cif( 'mp-122.cif' ), '-.' ) ]
    wl = np.linspace( 0.5, 8.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
        si = m.info.structure_info
        print( f'{lbl}: volume per atom '
               f'{si["volume"] / si["n_positions"]:.2f} Aa^3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ba at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt, th_s ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        ax.plot( 1e3 * E, g / 1e3, lw = 1, label = lbl )
    E, g = compare.debye_vdos( th_s )
    ax.plot( 1e3 * E, g / 1e3, '--', lw = 1, label = f'Debye {th_s:.1f}K '
             '(entropy at 298.15K)' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'vdos.svg' )

def plot_debye( plt ):
    # Debye temperatures from the measured entropies (electronic part
    # removed), from the B factors of Peng et al. (msd = B/8pi^2), and of
    # the old file (Debye models with its entropy and its msd).
    th = theta_new()
    T = np.asarray( alcock_T[3:], dtype = float )
    ths = compare.debye_from_entropy( T, alcock_S[3:], alcock['gamma'] )
    thp = [ theta_from_msd( t, b / ( 8 * np.pi**2 ) )
            for t, b in zip( peng_T, peng_B, strict = True ) ]
    old = files()[0][1]
    E, g = compare.full_vdos( old )
    tho_s = compare.debye_from_entropy(
        T, [ compare.entropy( E, g, t ) for t in T ] )
    tho_m = [ theta_from_msd( t, NC.createInfo(
        f'{old};temp={t}K' ).atominfos[0].msd ) for t in peng_T ]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.axhline( th, color = 'k', lw = 1, label = f'new file ({th:.1f}K)' )
    ax.plot( T, ths, 'o-', ms = 3, lw = 1, label = 'from the entropy, '
             'Alcock et al. 1993' )
    ax.plot( peng_T, thp, 'k^', ms = 3, label = 'from B of Peng et al. 1996' )
    ax.plot( T, tho_s, ':', lw = 1, label = 'old file, from its entropy' )
    ax.plot( peng_T, tho_m, '--', lw = 1, label = 'old file, from its msd' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Debye temperature [K]' )
    ax.set_xlim( 0, 300 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8, loc = 'lower right' )
    plots.save( fig, 'debye.svg' )
    for t, x in zip( T, ths, strict = True ):
        if t in ( 20, 50, 100, 200, 298.15 ):
            print( f'T={t:g}K: Debye temperature from the entropy {x:.1f}K, '
                   'old file from its entropy '
                   f'{tho_s[ list( T ).index( t ) ]:.1f}K' )
    for t, x, y in zip( peng_T, thp, tho_m, strict = True ):
        if t in ( 85, 140, 210, 280 ):
            print( f'T={t}K: Debye temperature from B of Peng et al. '
                   f'{x:.2f}K, old file from its msd {y:.1f}K' )
    return float( ths[-1] )

def plot_cv( plt ):
    # Cv of the files against Cp - gamma T of Alcock et al.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for lbl, f in files():
        cv = compare.cv_file( f, T )
        axs[0].plot( T, cv, lw = 1, label = f'Cv, {lbl}' )
        axs[1].plot( T, cv / cpl - 1, 'o-', ms = 3, lw = 1, label = lbl )
        print( f'{lbl}: Cv/(Cp-gamma T)-1 at 10, 20, 50, 100, 298.15K: '
               + ' '.join( f'{a / b - 1:+.3f}' for t, a, b in zip(
                   T, cv, cpl, strict = True )
                           if t in ( 10, 20, 50, 100, 298.15 ) ) )
    axs[0].plot( T, cpl, 'ko', ms = 3, label = 'Cp - gamma T, Alcock et al. '
                 '1993' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 300 )
    axs[1].legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'heatcapacity.svg' )

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (Ba: nu_m 2.28 THz, T_m
    # 109K, f_-2 4.429, f_2 0.471), above T=0.2 T_m.
    y = np.asarray( T ) / 109
    J = 2 * 4.429 * y + 1 / ( 6 * y ) - 0.471 / ( 360 * y**3 )
    return 39.904 * J / ( 137.33 * 2.28 ) / ( 8 * np.pi**2 )

def plot_msd( plt, th_s ):
    T = np.linspace( 5, 1000, 80 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    for lbl, f in files():
        msd = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
                for t in T ]
        ax.plot( T, msd, lw = 1, label = lbl )
    ax.plot( T, [ debye_msd( th_s, t ) for t in T ], '--', lw = 1,
             label = f'Debye {th_s:.1f}K (entropy at 298.15K)' )
    ax.plot( peng_T, np.asarray( peng_B ) / ( 8 * np.pi**2 ), 'k^', ms = 3,
             label = 'B / (8 pi^2), Peng et al. 1996' )
    ts = np.array( [ 50, 100, 200, 293, 400, 600, 800, 1000 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C3', mfc = 'none',
             label = 'model of Sears and Shelley 1991' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 1000 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'msd.svg' )
    for lbl, f in files():
        m = NC.createInfo( f'{f};temp=280K' ).atominfos[0].msd
        m2 = NC.createInfo( f'{f};temp=293K' ).atominfos[0].msd
        print( f'{lbl}: msd at 280K {m:.4f} Aa^2 '
               f'({m / ( peng_B[-1] / ( 8 * np.pi**2 ) ):.2f} x Peng), at '
               f'293K {m2:.4f} ({m2 / sears_msd( 293 ):.3f} x Sears and '
               'Shelley)' )
    for t in ( 100, 293, 1000 ):
        m = sears_msd( t )
        print( f'Sears and Shelley at {t}K: B {8 * np.pi**2 * m:.3f} Aa^2, '
               f'msd {m:.5f} Aa^2' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 12.0, 2340 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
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

def plot_xs_exfor( plt ):
    # Havens 1952 (read from a curve for BNL-325, no sample details).
    E, xs, _ = compare.exfor( exfor_havens )
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    Em = np.geomspace( 0.01, 1.2, 400 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( E, xs, 'o', ms = 3, color = 'C1',
             label = f'Havens 1952 (EXFOR {exfor_havens})' )
    ax.plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), lw = 1,
             color = 'k', label = 'new file, 293.15K' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_xscale( 'log' )
    ax.set_xlim( Em[0], Em[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'xs_exfor.svg' )
    r = xs / compare.total_xs( m, NC.ekin2wl( E ) )
    print( f'Havens 1952: data/model from {r.min():.2f} to {r.max():.2f} '
           f'({len( E )} points, {E.min():g} to {E.max():g} eV)' )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_cp(
        f'alcock1993_{el}', alcock_T, alcock_cp,
        origin = ( 'C. B. Alcock, M. W. Chase and V. P. Itkin, '
                   '"Thermodynamic properties of the group IIA elements", '
                   'J. Phys. Chem. Ref. Data 22 (1993) 1, '
                   f'{alcock["table"]} (adopted values)' ),
        url = alcock['url'], doi = alcock['doi'],
        terms = 'publication-values',
        note = ( f'Cp of crystalline {el}, including the electronic part '
                 f'(gamma={1e3 * alcock["gamma"]:g} mJ/(K^2 mol) in the '
                 'same review)' ) )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K '
                   f'{a.msd:.5f} Aa^2' )
        E, g = compare.full_vdos( f )
        print( f'  mean phonon energy {1e3 * np.trapezoid( E * g, E ):.3f} '
               f'meV, highest {1e3 * E[-1]:.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    th_s = plot_debye( plt )
    plot_vdos( plt, th_s )
    plot_cv( plt )
    plot_msd( plt, th_s )
    plot_xs( plt )
    plot_xs_exfor( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
