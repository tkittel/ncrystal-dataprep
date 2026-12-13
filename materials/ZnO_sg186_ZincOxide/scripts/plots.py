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
# entropy against Robie and Hemingway (1995), msd against the measured
# displacements, and total cross sections of the old and new file and of the
# phonondb variant. Also the validation data for ncrystal-datalib.

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'ZnO_sg186_ZincOxide.ncmat'
elements = ( 'Zn', 'O' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/b6e707f8-ae4c-4315-a365-'
                 '12c1de2a7a9e' )
# R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
# (1995), p. 227, zincite: T (K), Cp and S (J/(K mol ZnO)).
rh_T = ( 298.15, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300,
         1400, 1500, 1600, 1700, 1800 )
rh_cp = ( 40.42, 40.53, 44.56, 46.74, 48.22, 49.38, 50.37, 51.28, 52.13,
          52.94, 53.74, 54.52, 55.29, 56.06, 56.82, 57.58, 58.34 )
rh_S = ( 43.20, 43.45, 55.73, 65.93, 74.59, 82.11, 88.77, 94.76, 100.20,
         105.21, 109.85, 114.18, 118.25, 122.09, 125.74, 129.20, 132.52 )
# Measured isotropic displacements (Ueq or Uiso, Aa^2) at room temperature:
# Sowa and Ahsbahs 2006 (single crystal, COD 2300112) and Schreyer et al.
# 2014 (powder, COD 2300450).
ueq = ( ( 'Sowa and Ahsbahs 2006', 293, { 'Zn' : ( 0.0065, 0.0004 ),
                                          'O' : ( 0.0075, 0.0011 ) } ),
        ( 'Schreyer et al. 2014', 298, { 'Zn' : ( 0.00623, 0.00016 ),
                                         'O' : ( 0.00582, 0.00075 ) } ) )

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
    curves = [ ( 'new file, COD 9004178 (Kihara 1985, 293K)', new, '-' ),
               ( 'old file, COD 9004179 (Kihara 1985, 473K)',
                 cif( 'cod_9004179.cif' ), '-' ),
               ( 'COD 2300112 (Sowa 2006)', cif( 'cod_2300112.cif' ), ':' ),
               ( 'COD 2300450 (Schreyer 2014)', cif( 'cod_2300450.cif' ),
                 '-.' ),
               ( 'mp-2133 (DFT)', cif( 'mp-2133.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'ZnO at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    Em, gm, _ = compare.mp_phonon_dos( 2133 )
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
                 label = 'Materials Project mp-2133 (total)' )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 80 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T = np.asarray( rh_T )
    dev = compare.plot_thermo( files()[1:], T, np.asarray( rh_cp ) / 2,
                               np.asarray( rh_S ) / 2,
                               'Robie and Hemingway 1995', 1800 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 400, 600, 1000, 1800 ) ) )
    return dev

def scaled_msd( f, s, t ):
    # msd per element of a data file at temperature t, with all phonon
    # energies scaled by s.
    c = NC.NCMATComposer( str( f ) )
    old = NC.createInfo( str( f ) )
    for di in old.dyninfos:
        e0, e1 = di.vdosOrigEgrid()
        c.set_dyninfo_vdos( di.atomData.displayLabel(), ( s * e0, s * e1 ),
                            di.vdosOrigDensity() )
    info = NC.directMultiCreate( c.create_ncmat(), f'temp={t}K' ).info
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 5, 600, 40 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.2 ), sharey = True,
                             layout = 'constrained' )
    for lbl, f in files()[1:]:
        m = [ msd_at( f, t ) for t in T ]
        for ax, el in zip( axs, elements, strict = True ):
            ax.plot( T, [ v[el] for v in m ], lw = 1, label = lbl )
    for ( lbl, t, u ), mk in zip( ueq, 'os', strict = True ):
        for ax, el in zip( axs, elements, strict = True ):
            ax.errorbar( t, u[el][0], u[el][1], fmt = mk, ms = 4, color = 'k',
                         mfc = 'none', label = lbl )
    for ax, el in zip( axs, elements, strict = True ):
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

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
    compare.export_cp(
        'robie1995_zincite', rh_T, [ round( c / 2, 3 ) for c in rh_cp ],
        origin = ( 'R. A. Robie and B. S. Hemingway, U.S. Geological Survey '
                   'Bulletin 2131 (1995), p. 227' ),
        url = 'https://pubs.usgs.gov/bul/2131/report.pdf',
        doi = '10.3133/b2131', terms = 'publication-values',
        note = ( 'Cp of zincite (ZnO, hexagonal) per mol of atoms (the '
                 'values per mol of ZnO divided by 2)' ) )
    E, ph = read_curves()
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : el,
        'origin' : ( 'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-2133, {phonondb_url}, partial DOS with phonopy in '
                     'ncrystal-dataprep (materials/ZnO_sg186_ZincOxide)' ),
        'energy_eV' : E, 'density' : ph[el] } for el in elements ] )

def summary( dev ):
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    Em, gm, _ = compare.mp_phonon_dos( 2133 )
    print( f'mp-2133 (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
    for el in elements:
        for lbl, f in files()[1:]:
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    for lbl, f in files()[1:]:
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S at 298.15K {s:.3f} J/(K mol atoms) (Robie and '
               'Hemingway 21.60)' )
        x = np.exp( dev[lbl][1][0] )
        m = scaled_msd( f, x, 293.15 )
        print( f'{lbl}: with energies scaled by {x:.3f} (entropy at '
               '298.15K), msd at 293.15K [Aa^2]: '
               + ', '.join( f'{k} {v:.5f}' for k, v in m.items() ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    dev = plot_thermo()
    plot_msd( plt )
    plot_xs( plt )
    export()
    summary( dev )

if __name__ == '__main__':
    main()
