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
# curves (of the file, phonondb and Materials Project), heat capacity and
# entropy against NIST-JANAF, and total cross sections of the old and new
# file and of the phonondb variant. Also the validation data for
# ncrystal-datalib.

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'PbF2-beta_sg225_BetaLeadFlouride.ncmat'
janaf_table = 'F-092'
elements = ( 'Pb', 'F' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/acc82c86-f753-41e8-8e9a-'
                 '628b2f7b91b3' )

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
    curves = [ ( 'new file, COD 9014557 (Achary 2005, a=5.9397)', new, '-' ),
               ( 'old file, COD 9015789 (Mills 2011, a=5.9306)',
                 cif( 'cod_9015789.cif' ), '-' ),
               ( 'COD 9009027 (Wyckoff 1963, a=5.92732)',
                 cif( 'cod_9009027.cif' ), ':' ),
               ( 'COD 1530196 (Koto 1980, a=6.002)', cif( 'cod_1530196.cif' ),
                 '-.' ),
               ( 'mp-315 (DFT, a=5.916)', cif( 'mp-315.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'beta-PbF2 at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    Em, gm, am = compare.mp_phonon_dos( 315 )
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
        ax.set_ylim( 0, None )
    axs[1].plot( 1e3 * Em, gm / 1e3, ':', color = 'k', lw = 1,
                 label = f'Materials Project mp-315 (total, a={am:.3f})' )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 50 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table )
    dev = compare.plot_thermo( files()[1:], T, cp / 3, S / 3, 'NIST-JANAF',
                               1100 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 400, 500, 600, 1000 ) ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file (and the phonondb
    # variant), at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ),
                                   strict = True ):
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

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table, natoms = 3, formula = 'PbF2',
                          note = ( 'beta-PbF2: metastable below 583K, '
                                   'superionic transition near 700K' ) )
    E, ph = read_curves()
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : el,
        'origin' : ( 'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-315, {phonondb_url}, partial DOS with phonopy in '
                     'ncrystal-dataprep (materials/PbF2-beta_sg225_'
                     'BetaLeadFlouride)' ),
        'energy_eV' : E, 'density' : ph[el] } for el in elements ] )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    Em, gm, _ = compare.mp_phonon_dos( 315 )
    print( f'mp-315 (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
    for el in elements:
        for lbl, f in files()[1:]:
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    for lbl, f in files()[1:]:
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S at 298.15K {s:.3f} J/(K mol atoms) (NIST-JANAF '
               '38.133)' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo()
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
