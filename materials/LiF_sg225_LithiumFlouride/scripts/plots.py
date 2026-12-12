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


# Plots for the README: Bragg cross sections of the structures compared, VDOS
# curves (of the file and of phonondb), heat capacity against NIST-JANAF,
# total cross sections of the old and new file, and against the transmission
# measurements in EXFOR. Also the validation data for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'LiF_sg225_LithiumFlouride.ncmat'
janaf_table = 'F-021'
elements = ( 'Li', 'F' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/adb93835-7a78-4d2b-9817-'
                 'ed2efcc0bbb4' )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn ) )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file (NBS 1953, a=4.0269)', new, '-' ),
               ( 'old file, COD 9008667 (a=4.0173)', cif( 'cod_9008667.cif' ),
                 '-' ),
               ( 'COD 1010990 (Ott 1926, a=4.028)', cif( 'cod_1010990.cif' ),
                 ':' ),
               ( 'mp-1138 (DFT, a=4.083)', cif( 'mp-1138.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 5.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'LiF at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'file (phonondb 2018 '
                 'and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'current version)' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.legend( frameon = False, fontsize = 8 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 90 )
    plots.save( fig, 'vdos.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[1:], janaf_table, 1121, natoms = 2 )
    for lbl, d in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15K:',
               ' '.join( f'{x:+.3f}' for x in d[:3] ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '-', '--' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, m.scatter.xsect( wl = wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Scattering cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def havens():
    # Total cross section per formula unit of LiF from the transmissions of
    # Havens and Rainwater 1946 (EXFOR 11139013, 11139015: LiF powder of
    # 4.85 and 0.862 g/cm2 in 0.418 g/cm2 of Al), with the Al container
    # taken out with the cross section of Al_sg225.ncmat at 293.15K.
    al = NC.load( 'stdlib::Al_sg225.ncmat;temp=293.15K' )
    na = 0.60221408 # Avogadro constant / 1e24 (barn per cm2)
    out = []
    for s, m in ( ( '11139013', 4.85 ), ( '11139015', 0.862 ) ):
        E, T, _ = compare.exfor( s )
        n_al = 0.418 / 26.9815 * na
        n = m / 25.939 * na
        out.append( ( s, m, E, ( -np.log( T ) - n_al * compare.total_xs(
            al, NC.ekin2wl( E ) ) ) / n ) )
    return out

def plot_xs_exfor( plt ):
    E = np.geomspace( 1e-3, 1e3, 800 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
        m = NC.load( f'{f};temp=293.15K' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), ls, lw = 1, label = f'{lbl}, 293.15K' )
    for ( s, m, e, xs ), mk in zip( havens(), ( 'o', 's' ), strict = True ):
        ax.plot( e, xs / 2, mk, ms = 3, color = 'k', mfc = 'none',
                 label = ( f'Havens and Rainwater 1946, {m} g/cm2 (from '
                           f'EXFOR {s}, see README)' ) )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn/atom]' )
    ax.set_xlim( E[0], E[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_exfor.svg' )
    m = NC.load( f'{files()[1][1]};temp=293.15K' )
    for s, _, e, xs in havens():
        model = 2 * compare.total_xs( m, NC.ekin2wl( e ) )
        print( f'Havens {s}: data/model-1 per formula unit at',
               ', '.join( f'{x:.3g} eV {d:+.2f}' for x, d
                          in zip( e, xs / model - 1, strict = True ) ) )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table, natoms = 2, formula = 'LiF' )
    E, ph = read_curves()
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : el,
        'origin' : ( 'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-1138, {phonondb_url}, partial DOS with phonopy in '
                     'ncrystal-dataprep (materials/LiF_sg225_'
                     'LithiumFlouride)' ),
        'energy_eV' : E, 'density' : ph[el] } for el in elements ] )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            msd = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                             for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {msd}' )
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['elements']
    for el in elements:
        for lbl, f in files()[1:]:
            E, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )
        print( f'{el}, phonopy: msd at 293K {ph[el]["msd"]:.5f} Aa^2, mean '
               f'energy {1e3 * ph[el]["mean_energy"]:.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
