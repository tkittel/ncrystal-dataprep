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



# Plots for the README: Bragg cross sections of the structures compared and
# with and without uij, VDOS curves (of the file, of phonondb and of the
# Materials Project), msd against the measured displacements, and total
# cross sections of the old and new file. Also a check of the uij
# orientation with independent structure factors, and the validation data
# for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
from phonons import a
from produce import fn, site_list

from ncdataprep import compare, matutils, plots

mpid = 23145
uuid = 'c191b6f9-8353-48db-9ec5-ba9d31d89159'
elements = ( 'Na', 'Al', 'Si', 'O', 'Cl' )
fractions = { 'Na' : 4 / 23, 'Al' : 3 / 23, 'Si' : 3 / 23, 'O' : 12 / 23,
              'Cl' : 1 / 23 }
# Uiso (Aa^2) of Antao et al. 2008 (COD 9013320, synchrotron powder, room
# temperature) and Hassan et al. 2004 (COD 9003318, 301K):
measured = { 'COD 9013320' : { 'Na' : 0.0181, 'Al' : 0.0049, 'Si' : 0.0048,
                               'O' : 0.0106, 'Cl' : 0.0247 },
             'COD 9003318' : { 'Na' : 0.0177, 'Al' : 0.0051, 'Si' : 0.0051,
                               'O' : 0.0024, 'Cl' : 0.0240 } }

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of the old file', matutils.subdir( 'output' )
               / fn ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def without_uij():
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 218 )
    c.set_atomsites( site_list( uij_of = () ) )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'new file', new, '-' ),
                ( 'old file', load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 9013320 (Antao et al. 2008)',
                  cif( 'cod_9013320.cif' ), ':' ),
                ( 'COD 2101556 (McMullan et al. 1996, neutron)',
                  cif( 'cod_2101556.cif' ), '--' ),
                ( 'COD 1000028 (Hassan and Grundy 1984)',
                  cif( 'cod_1000028.cif' ), '--' ),
                ( 'COD 9003318 (Hassan et al. 2004, 301K)',
                  cif( 'cod_9003318.cif' ), '--' ),
                ( 'COD 9003323 (Hassan et al. 2004, 543K)',
                  cif( 'cod_9003323.cif' ), '-.' ),
                ( 'COD 1011185 (Pauling 1930)', cif( 'cod_1011185.cif' ),
                  '-.' ),
                ( 'mp-23145 (DFT)', cif( 'mp-23145.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[2][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != 2:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to COD '
                   f'9013320 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Sodalite at 293.15 K, structures compared '
                      '(dynamics of the new file)' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 9013320 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    xs = without_uij().scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'Sodalite at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of P-43n of spglib, hall number 514),
    # also with the off-diagonal uij of O negated (to show that the check is
    # sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, tuple( p[:3] ), p[3] if len( p ) > 3 else [ 1, 1, 1, 0, 0, 0 ] )
          for el, *p in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 514, dcutoff = 0.6 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.6Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'input' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'old file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'new file (phonondb, '
                 'PBEsol, phonopy)' )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, am = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, lw = 1, label = 'old file' )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, lw = 1, label = 'new file' )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        f'Materials Project (mp-{mpid}, pheasy, a={am:.4f}Aa)' ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 140 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 5, figsize = ( 8.0, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        for ( lbl, d ), mk in zip( measured.items(), ( 'C2o', 'C3^' ),
                                   strict = True ):
            ax.plot( [ 293 ], [ d[e] ], mk, ms = 4, label = f'{lbl} (Ueq)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[1].legend( frameon = False, fontsize = 6, loc = 'upper right' )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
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

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    E, ph = read_curves()
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : e,
        'origin' : ( f'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-{mpid}, https://mdr.nims.go.jp/datasets/{uuid}, '
                     'partial DOS with phonopy in ncrystal-dataprep '
                     f'(materials/{fn.removesuffix( ".ncmat" )})' ),
        'energy_eV' : E, 'density' : ph[e] } for e in elements ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
    for e, v in d['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd( plt )
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
