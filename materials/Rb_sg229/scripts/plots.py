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
# VDOS curve, heat capacity against NIST-JANAF, heat capacity and entropy
# against the tables of Alcock et al. 1994 (with the phonon softening at
# higher temperatures they imply, and the msd it gives), and total cross
# sections (old and new file, and against EXFOR). Also the validation data
# for ncrystal-datalib.

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Rb_sg229.ncmat'
el = 'Rb'
janaf_table = 'Rb-002'
tmelt = 312.45
exfor_joki = '11443004'

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385, Table 5.5
# (adopted Cp and S of Rb, J/(K mol)) and Table 5.1 (adopted electronic
# heat capacity coefficient gamma).
alcock = { 'doi' : '10.1063/1.555945',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555945.pdf',
           'table' : 'Table 5.5', 'gamma' : 2.61e-3 }
alcock_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
             110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230,
             240, 250, 260, 270, 280, 290, 298.15 ]
alcock_cp = [ 1.555, 6.883, 12.258, 16.139, 18.834, 20.465, 21.563, 22.373,
              22.991, 23.477, 24.181, 24.654, 24.991, 25.261, 25.521, 25.697,
              25.904, 26.117, 26.325, 26.525, 26.716, 26.900, 27.081, 27.261,
              27.448, 27.646, 27.861, 28.100, 28.369, 28.675, 29.025, 29.385,
              29.838, 30.427, 31.031 ]
alcock_S = [ 0.5299, 3.1748, 7.0091, 11.118, 15.042, 18.630, 21.871, 24.806,
             27.478, 29.927, 34.274, 38.039, 41.354, 44.314, 46.988, 49.429,
             51.673, 53.755, 55.698, 57.521, 59.239, 60.865, 62.407, 63.876,
             65.279, 66.623, 67.914, 69.16, 70.359, 71.523, 72.655, 73.757,
             74.833, 75.890, 76.741 ]

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def entropy( E, g, T ):
    # Harmonic entropy per mol of atoms (J/(K mol)) of a VDOS.
    x = E[1:] / ( compare.KB * T )
    s = x / np.expm1( x ) - np.log( -np.expm1( -x ) )
    return 3 * compare.R * np.trapezoid( np.concatenate( ( [ 0.0 ], s ) )
                                         * g, E )

def softening( E, g ):
    # Mean change of ln(E) of the phonons at the temperatures of the table
    # of Alcock et al., from the measured entropy (electronic part removed)
    # against the harmonic entropy of the curve: S changes by -3R dln(E).
    T = np.asarray( alcock_T, dtype = float )
    sm = np.asarray( alcock_S ) - alcock['gamma'] * T
    return T, np.array( [ ( entropy( E, g, t ) - s ) / ( 3 * compare.R )
                          for t, s in zip( T, sm, strict = True ) ] )

def scaled_file( f, s ):
    # The data file with the energies of its VDOS scaled by s.
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    c = NC.NCMATComposer( str( f ) )
    e0, e1 = di.vdosOrigEgrid()
    c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), di.vdosOrigDensity() )
    return c.create_ncmat()

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file, COD 9012876 (Kelly and Pearson 1955, 297K, '
                 'a=5.700)', new, '-' ),
               ( 'old file, COD 9008550 (Wyckoff 1963, 78K, a=5.605)',
                 cif( 'cod_9008550.cif' ), '-' ),
               ( 'COD 9012879 (Kelly and Pearson 1955, 297K, a=5.697)',
                 cif( 'cod_9012879.cif' ), ':' ),
               ( 'COD 9011008 (Barrett 1956, 5K, a=5.585)',
                 cif( 'cod_9011008.cif' ), ':' ) ]
    wl = np.linspace( 0.5, 9.0, 3401 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Rb at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt, s298 ):
    E, g = compare.full_vdos( matutils.subdir( 'results' ) / fn )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    ax.plot( 1e3 * E, g / 1e3, lw = 1,
             label = 'file (Landolt-Boernstein, 120K)' )
    ax.plot( 1e3 * E * s298, g / 1e3 / s298, '--', lw = 1,
             label = f'energies x{s298:.3f} (entropy at 298.15K)' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo( plt ):
    # Cv of the curve against Cp-gamma*T of Alcock et al., and the softening
    # from the entropy. Returns the softening at the table temperatures.
    E, g = compare.full_vdos( matutils.subdir( 'results' ) / fn )
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
    Ts, d = softening( E, g )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( T, cv, lw = 1, label = 'Cv of the VDOS curve' )
    axs[0].plot( T, cpl, 'ko', ms = 3, label = 'Cp - gamma T, Alcock et al.'
                 ' 1994' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].plot( T, cv / cpl - 1, 'o-', ms = 3, lw = 1 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1' )
    axs[2].plot( Ts, 100 * d, 'o-', ms = 3, lw = 1 )
    axs[2].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 300 )
    plots.save( fig, 'thermo.svg' )
    for t, a, b, c in zip( T, cv, cpl, d, strict = True ):
        if t in ( 5, 10, 20, 30, 50, 100, 200, 298.15 ):
            print( f'T={t:g}K: Cv/(Cp-gamma T)-1 {a / b - 1:+.3f}, '
                   f'energies from entropy {100 * c:+.1f}%' )
    return Ts, d

def plot_msd( plt, Ts, d ):
    # msd of the file, and of the curve with energies scaled to match the
    # entropy at each temperature.
    f = matutils.subdir( 'results' ) / fn
    msd = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd for t in Ts ]
    est = [ NC.directMultiCreate( scaled_file( f, np.exp( x ) ),
                                  f'temp={t}K' ).info.atominfos[0].msd
            for t, x in zip( Ts, d, strict = True ) ]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    ax.plot( Ts, msd, lw = 1, label = 'file' )
    ax.plot( Ts, est, '--', lw = 1, label = 'VDOS scaled to the measured '
             'entropy at each temperature' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 300 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'msd.svg' )
    print( f'msd at {Ts[-1]:g}K: file {msd[-1]:.4f}, scaled to the '
           f'entropy {est[-1]:.4f} Aa^2 ({est[-1] / msd[-1] - 1:+.1%})' )

def plot_cv():
    _, dev = compare.plot_cv( files()[1:], janaf_table, tmelt )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 250, 298.15K:',
               ' '.join( f'{v:+.3f}' for v in x[:4] ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 12.0, 2400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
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
    # Joki et al. 1955 (no sample details or temperature in EXFOR).
    E, xs, _ = compare.exfor( exfor_joki )
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    Em = np.geomspace( 0.01, 12, 600 )
    model = m.scatter.xsect( ekin = Em ) + m.absorption.xsect( ekin = Em )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( E, xs, 'o', ms = 2, color = 'C1',
                 label = f'Joki et al. 1955 (EXFOR {exfor_joki})' )
    axs[0].plot( Em, model, lw = 1, color = 'k', label = 'new file, 293.15K' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 8 )
    r = xs / ( m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E ) )
    axs[1].plot( E, r, 'o', ms = 2, color = 'C1' )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / new file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    sel = E < 1.0
    print( f'Joki et al.: data/model below 1 eV: mean {r[sel].mean():.3f},'
           f' std {r[sel].std():.3f} ({sel.sum()} points)' )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table )
    compare._proposal_data( 'heat_capacity', f'alcock1994_{el}', {
        'id' : f'alcock1994_{el}',
        'origin' : ( 'C. B. Alcock, M. W. Chase and V. P. Itkin, '
                     '"Thermodynamic properties of the group IA elements", '
                     'J. Phys. Chem. Ref. Data 23 (1994) 385, '
                     f'{alcock["table"]} (adopted values)' ),
        'url' : alcock['url'], 'doi' : alcock['doi'],
        'terms' : 'publication-values',
        'note' : ( f'Cp of crystalline {el}, including the electronic part '
                   f'(gamma={1e3 * alcock["gamma"]:g} mJ/(K^2 mol) in the '
                   'same review)' ),
        'temperature_K' : alcock_T, 'cp_J_per_mol_K' : alcock_cp } )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K '
                   f'{a.msd:.5f} Aa^2, Debye temperature '
                   f'{a.debyeTemperature:.1f}K' )
    E, g = compare.full_vdos( files()[1][1] )
    print( f'mean phonon energy {1e3 * np.trapezoid( E * g, E ):.3f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    Ts, d = plot_thermo( plt )
    plot_vdos( plt, float( np.exp( d[-1] ) ) )
    plot_msd( plt, Ts, d )
    plot_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
