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
# curves (of the file and of phonondb), heat capacity and entropy against
# NIST-JANAF, msd of H against measurements, and total cross sections of the
# old and new file and of the phonondb variant. Also the validation data for
# ncrystal-datalib.

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'LiH_sg225_LithiumHydride.ncmat'
janaf_table = 'H-014'
elements = ( 'H', 'Li' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/adb9283f-09c8-4d2a-b40c-'
                 '1a0a5b5229f1' )
# Measured msd of H (Aa^2, per direction: the values of the paper are 3D,
# divided by 3), as given by Boronat et al., Phys. Rev. B 69 (2004) 174302
# (arXiv:cond-mat/0403322): their INS at 20K, the neutron diffraction of
# Vidal and Vidal-Valat (Acta Cryst. B 42 (1986) 131) at 293K and as they
# extrapolated it to 20K, and Calder et al. (J. Phys. Chem. Solids 23 (1962)
# 621) at room temperature.
msd_h = ( ( 'INS, Boronat et al. 2004', 20.1, 0.062 / 3 ),
          ( 'Vidal and Vidal-Valat 1986', 20, 0.0557 / 3 ),
          ( 'Vidal and Vidal-Valat 1986', 293, 0.0650 / 3 ),
          ( 'Calder et al. 1962', 293, 0.068 / 3 ) )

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
    cif = lambda n, **kw: plots.bragg_from_cif( inp / n, new.info, # noqa: E731
                                               **kw )
    curves = [ ( 'new file (a=4.0834)', new, '-' ),
               ( 'old file, COD 2102764 (LiD, a=4.0735)',
                 cif( 'cod_2102764.cif', remap = [ ( 'D', 'H' ) ] ), '-' ),
               ( 'COD 1010895 (Zintl 1935, a=4.085)', cif( 'cod_1010895.cif' ),
                 ':' ),
               ( 'COD 9008668 (Wyckoff 1963, a=4.0271)',
                 cif( 'cod_9008668.cif' ), '-.' ),
               ( 'mp-23703 (DFT, a=4.017)', cif( 'mp-23703.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 5.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'LiH at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    Em, gm, am = compare.mp_phonon_dos( 23703 )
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
                 label = f'Materials Project mp-23703 (total, a={am:.3f})' )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 150 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table )
    sel = ( T >= 100 ) & ( T <= 900 )
    dev = compare.plot_thermo( files()[1:], T[sel], cp[sel] / 2, S[sel] / 2,
                               'NIST-JANAF', 900 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 800 ) ) )

def msd( f, T ):
    return np.array( [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
                       for t in T ] )

def plot_msd( plt ):
    T = np.linspace( 5, 900, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, f in files()[1:]:
        ax.plot( T, msd( f, T ), lw = 1, label = lbl )
    for ( lbl, t, u ), mk in zip( msd_h, 'osDv', strict = True ):
        ax.plot( t, u, mk, ms = 4, color = 'k', mfc = 'none', label = lbl )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd of H [Aa^2]' )
    ax.set_xlim( 0, T[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def h_moments( E, g, t ):
    # Mean kinetic energy (meV, 3D) and Einstein energy (meV) of a VDOS at
    # temperature t, as defined by Boronat et al. 2004 (eq. 3).
    x = E[1:] / ( 2 * compare.KB * t )
    ec = np.concatenate( ( [ 2 * compare.KB * t ], E[1:] / np.tanh( x ) ) )
    return ( 750 * np.trapezoid( g * ec, E ),
             1e3 * np.sqrt( np.trapezoid( g * E**2, E ) ) )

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
    compare.export_janaf( janaf_table, natoms = 2, formula = 'LiH' )
    E, ph = read_curves()
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : el,
        'origin' : ( 'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-23703, {phonondb_url}, partial DOS with phonopy in '
                     'ncrystal-dataprep (materials/LiH_sg225_'
                     'LithiumHydride)' ),
        'energy_eV' : E, 'density' : ph[el] } for el in elements ] )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 20 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    E, ph = read_curves()
    curves = [ ( lbl, compare.full_vdos( f, 'H' ) ) for lbl, f in files()[1:] ]
    curves.append( ( 'phonopy', ( E, ph['H'] / np.trapezoid( ph['H'], E ) ) ) )
    for lbl, ( e, g ) in curves:
        k, w = h_moments( e, g, 20.1 )
        print( f'H, {lbl}: at 20.1K mean kinetic energy {k:.1f} meV, '
               f'Einstein energy {w:.1f} meV (measured 80(1) and 109.2(9))' )
    for el in elements:
        for lbl, f in files()[1:]:
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    for lbl, f in files()[1:]:
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S at 298.15K {s:.3f} J/(K mol atoms) (NIST-JANAF '
               '10.019)' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo()
    plot_msd( plt )
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
