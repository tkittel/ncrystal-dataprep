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


# Plots for the README: VDOS curves (old file, own DFPT), heat capacity
# against NIST-JANAF, and total cross sections below the Bragg cut-off
# against EXFOR data.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Al_sg225.ncmat'

def files():
    return ( ( 'stdlib file (digitised, Togo and Tanaka 2015)',
               matutils.subdir( 'input' ) / fn ),
             ( 'own DFPT', matutils.subdir( 'output' ) / fn ) )

def plot_vdos( plt ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        ax.plot( 1e3 * E, g / 1e3, lw = 1, label = lbl )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 45 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'vdos.svg' )

def plot_xs_cold( plt ):
    # Below the Bragg cut-off: inelastic, incoherent and absorption only.
    E, xs, cols = compare.exfor( '11782004' )
    temps = np.asarray( cols['TEMP'] )
    wl = np.linspace( 4.0, 12.0, 400 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for i, t in enumerate( sorted( set( temps ) ) ):
        sel = temps == t
        ax.plot( NC.ekin2wl( E[sel] ), xs[sel], 'o', ms = 3,
                 color = f'C{i}', label = f'Palevsky et al. 1955, {t:g}K' )
        for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
            m = NC.load( f'{f};temp={t}K' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                     lw = 1, label = lbl if i == 0 else None )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7, ncols = 2 )
    plots.save( fig, 'xs_cold.svg' )

def plot_xs( plt ):
    # Polycrystal (thermal), single crystal (Bragg off) and ultracold.
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ),
                             layout = 'constrained' )
    sets = ( ( axs[0], '', ( ( '11468002', 'Brown and Bollinger 1958' ),
                             ( '11361003', 'Havens 1952' ) ),
               np.linspace( 0.3, 7, 700 ) ),
             ( axs[1], ';bragg=0', ( ( '30528002', 'Grabcev et al. 1979,'
                                       ' single crystal' ), ),
               np.linspace( 0.3, 7, 700 ) ),
             ( axs[2], '', ( ( '21017004', 'Steyerl and Vonach 1972' ), ),
               np.geomspace( 50, 700, 200 ) ) )
    for ax, cfg, data, wl in sets:
        for i, ( s, lbl ) in enumerate( data ):
            E, xs, _ = compare.exfor( s )
            ax.plot( NC.ekin2wl( E ), xs, 'o', ms = 3, color = f'C{i+2}',
                     label = lbl )
        for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
            m = NC.load( f'{f};temp=293.15K{cfg}' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, lw = 1, label = lbl )
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[0].set_xlim( 0.3, 7 )
    axs[1].set_xlim( 0.3, 7 )
    axs[2].set_xscale( 'log' )
    axs[2].set_yscale( 'log' )
    plots.save( fig, 'xs.svg' )

def main():
    plt = plots.plt()
    plot_vdos( plt )
    compare.plot_cv( files(), 'Al-001', 933 )
    plot_xs_cold( plt )
    plot_xs( plt )
    compare.export_janaf( 'Al-001' )
    E, g = np.loadtxt( matutils.subdir( 'output' ) / 'vdos_qe.txt',
                       usecols = ( 0, 1 ), unpack = True )
    dft = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                      .read_text() )['dft']
    q = 'x'.join( map( str, dft['qgrid'] ) )
    compare.export_vdos( fn, [ {
        'label' : 'DFPT (PBE), ncrystal-dataprep', 'element' : 'Al',
        'origin' : 'Calculated in ncrystal-dataprep (materials/Al_sg225):'
        f' {dft["code"]}, PBE, SG15 pseudopotential, {q} q-grid, phonopy',
        'energy_eV' : E, 'density' : g } ] )
    for lbl, f in files():
        m = NC.createInfo( f'{f};temp=293.15K' ).atominfos[0]
        print( f'{lbl}: msd at 293.15K = {m.msd:.5f} Aa^2,'
               f' Debye temperature {m.debyeTemperature:.1f}K' )

if __name__ == '__main__':
    main()
