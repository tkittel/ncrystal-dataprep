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
# curves (of the file, of phonondb and of the shell model of Buyers 1967),
# msd against the Uiso of a CIF file, heat capacity and entropy against
# NIST-JANAF, and total cross sections of the old and new file. Also phonon
# frequencies against the measured ones, and the validation data for
# ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'NaF_sg225_SodiumFlouride.ncmat'
janaf_table = 'F-033'
elements = ( 'Na', 'F' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-'
                 '260039764f96' )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn ),
             ( 'new file, VDOS of shell model VI', matutils.subdir( 'output' )
               / fn.replace( '.ncmat', '_buyers.ncmat' ) ) )

def vdos_files():
    # The VDOS candidates, with the structure of the new file.
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ),
               files()[1][1] ),
             ( compare.candidate( 'phonondb (PBEsol, current)' ),
               files()[2][1] ),
             ( compare.proposed( 'shell model VI, Buyers 1967' ),
               files()[3][1] ) )

# Phonon frequencies (THz) of NaF at room temperature measured by W. J. L.
# Buyers, Phys. Rev. 153 (1967) 923: text (p. 925, keys of shellmodel.py,
# X for (0,0,1)), Table II (optical modes extrapolated to q=0) and Table V
# (wave vectors as in shellmodel.py).
measured = { 'Gamma (LO)' : ( ( 'LO', 12.65, 0.35 ), ( 'TO', 7.51, 0.08 ) ),
             'X' : ( ( 'TA', 4.39, 0.04 ), ),
             '(0,0,0.984)' : ( ( 'LO', 8.52, 0.15 ), ),
             '(0,0,0.972)' : ( ( 'LA', 7.94, 0.18 ), ),
             '(0.488,0.488,0.488)' : ( ( 'TO', 6.19, 0.07 ), ),
             '(0.988,0.988,0)' : ( ( 'LA', 7.65, 0.08 ), ) }
table5 = ( 6.02, 5.20, 4.53, 3.80, 9.14, 3.87, 5.29, 3.72, 5.16, 5.41, 8.09,
           8.98, 6.55 )
table5_model = ( 6.02, 5.15, 4.41, 3.77, 9.28, 3.74, 5.34, 3.68, 5.28, 5.22,
                 8.68, 9.03, 6.26 )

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
    curves = [ ( 'new file, COD 9007457 (Deshpande 1961, a=4.634)', new, '-' ),
               ( 'old file, COD 9008679 (Wyckoff 1963, a=4.62)',
                 cif( 'cod_9008679.cif' ), '-' ),
               ( 'COD 1562978 (Shirako et al. 2012, a=4.6391)',
                 cif( 'cod_1562978.cif' ), ':' ),
               ( 'COD 1011141 (Barth and Lunde 1927, a=4.614)',
                 cif( 'cod_1011141.cif' ), ':' ),
               ( 'mp-682 (DFT, a=4.572)', cif( 'mp-682.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'NaF at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    vf = vdos_files()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _
                                                         in vf ] ),
                                   strict = True ):
            E, g = compare.full_vdos( f, el )
            ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 60 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_msd( plt ):
    # msd against the Uiso at 300K of COD 1562978 (Shirako et al. 2012,
    # synchrotron powder diffraction, with their uncertainties).
    shirako = { 'Na' : ( 0.005, 0.003 ), 'F' : ( 0.012, 0.005 ) }
    T = np.linspace( 10, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained', sharey = True )
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 1
        for ( lbl, _ ), m, st in zip( vf, msd, compare.styles(
                [ lb for lb, _ in vf ] ), strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if last else None,
                     **st )
        ax.errorbar( [ 300 ], [ shirako[el][0] ], shirako[el][1], fmt = 'o',
                     ms = 3, color = 'k', label = compare.measured(
                         'COD 1562978 (Uiso, Shirako et al. 2012)' )
                     if last else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 50 )
    sel = T <= 1200
    dev = compare.plot_thermo( vdos_files(), T[sel], cp[sel] / 2, S[sel] / 2,
                               'NIST-JANAF', 1200, name = 'heatcapacity.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

def frequencies():
    # Measured phonon frequencies against shell model VI (as recalculated)
    # and phonondb (same branch as the model frequency closest to the
    # measured one).
    d = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                    .read_text() )['frequencies_THz']
    mo, ph = d['model'], d['phonondb']
    rows = [ ( k, b, f, e ) for k, v in measured.items() for b, f, e in v ]
    keys = [ k for k in mo if k.startswith( '(' ) ][:len( table5 )]
    rows += [ ( k, 'Table V', f, None ) for k, f in zip( keys, table5,
                                                        strict = True ) ]
    dev = { 'model' : [], 'phonondb' : [] }
    for k, b, f, e in rows:
        i = int( np.argmin( np.abs( np.asarray( mo[k] ) - f ) ) )
        dev['model'].append( mo[k][i] / f - 1 )
        dev['phonondb'].append( ph[k][i] / f - 1 )
        print( f'{k} {b}: measured {f:.2f}'
               + ( f'({1e2 * e:.0f})' if e else '' ) + f' THz '
               f'({4.135667696 * f:.1f} meV), model {mo[k][i]:.2f}, '
               f'phonondb {ph[k][i]:.2f}' )
    for k, v in dev.items():
        print( f'{k}: mean deviation {np.mean( v ):+.3f}, rms '
               f'{np.sqrt( np.mean( np.square( v ) ) ):.3f}, max '
               f'{max( v, key = abs ):+.3f}' )
    near = [ min( mo[k], key = lambda x, m = m : abs( x - m ) ) - m
             for k, m in zip( keys, table5_model, strict = True ) ]
    print( 'Table V: model of Buyers against ours: max difference '
           f'{max( map( abs, near ) ):.3f} THz' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '-', '--' ), strict = True ):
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
    compare.export_janaf( janaf_table, natoms = 2, formula = 'NaF' )
    E, ph = read_curves()
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : el,
        'origin' : ( 'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-682, {phonondb_url}, partial DOS with phonopy in '
                     'ncrystal-dataprep (materials/NaF_sg225_'
                     'SodiumFlouride)' ),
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
    plot_msd( plt )
    plot_thermo()
    frequencies()
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
