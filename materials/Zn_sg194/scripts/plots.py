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


# Plots for the README: VDOS curves (old file, own DFPT, also per principal
# axis of the displacements), heat capacity against NIST-JANAF, and total
# cross sections against EXFOR data.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Zn_sg194.ncmat'

def files():
    return ( ( 'old file (digitised, Landolt-Boernstein)',
               matutils.subdir( 'input' ) / fn ),
             ( 'new file (own DFPT)', matutils.subdir( 'results' ) / fn ) )

def plot_vdos( plt ):
    out = matutils.subdir( 'output' )
    lines = ( out / 'vdos_qe.txt' ).read_text().splitlines()
    keys = lines[2].split()[3:]
    data = np.loadtxt( out / 'vdos_qe.txt' )
    axes = json.loads( ( out / 'phonons.json' ).read_text()
                       )['sites']['Zn']['axes']
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        axs[0].plot( 1e3 * E, g / 1e3, lw = 1, label = lbl )
    E = data[:, 0]
    for a in sorted( axes, key = lambda a: -a['U'] ):
        g = data[:, 1 + keys.index( a['name'] )]
        em = 1e3 * np.trapezoid( E * g, E )
        axs[1].plot( 1e3 * E, g / 1e3, lw = 1, label = (
            f"{a['name']}: U={a['U']:.4f} Aa^2 at 293K, mean E {em:.1f} meV" ) )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_title( 'own DFPT, per principal axis', loc = 'left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 35 )
    plots.save( fig, 'vdos.svg' )

def plot_xs( plt ):
    sets = ( ( '30547002', 'Kropff et al.' ), ( '11732005', 'Havens' ),
             ( '30217002', 'Abu El-Ela et al.' ) )
    E = np.geomspace( 5e-4, 1.0, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ),
                             layout = 'constrained' )
    for i, ( s, lbl ) in enumerate( sets ):
        e, x, _ = compare.exfor( s )
        axs[0].plot( e, x, 'o', ms = 2, color = f'C{i+2}',
                     label = f'{lbl} (EXFOR {s})' )
    e, x, _ = compare.exfor( '30528005' )
    axs[1].plot( e, x, 'o', ms = 3, color = 'C2',
                 label = 'Grabcev et al., single crystal (EXFOR 30528005)' )
    for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
        m = NC.load( f'{f};temp=293.15K' )
        axs[0].plot( E, compare.total_xs( m, NC.ekin2wl( E ) ), ls,
                     color = 'k', lw = 1, label = lbl )
        m = NC.load( f'{f};temp=293.15K;bragg=0' )
        axs[1].plot( E, compare.total_xs( m, NC.ekin2wl( E ) ), ls,
                     color = 'k', lw = 1, label = f'{lbl}, no Bragg' )
    for ax in axs:
        ax.set_xscale( 'log' )
        ax.set_xlim( E[0], E[-1] )
        ax.set_ylabel( 'Total cross section [barn]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlim( 2e-3, 0.2 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    plots.save( fig, 'xs.svg' )

def main():
    plt = plots.plt()
    plot_vdos( plt )
    compare.plot_cv( files(), 'Zn-001', 692 )
    plot_xs( plt )
    for lbl, f in files():
        m = NC.createInfo( f'{f};temp=293.15K' ).atominfos[0]
        print( f'{lbl}: msd at 293.15K = {m.msd:.5f} Aa^2,'
               f' Debye temperature {m.debyeTemperature:.1f}K' )

if __name__ == '__main__':
    main()
