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

# Validation plots for ncrystal-datalib: those it had, with Zhitarev 1981,
# Malik 1970 and the ultracold data at 33 and 95.5K added (Bally 1962 is
# left out: 25% above the other data beyond the Bragg cut-off).
validation = f"""\
# Validation of {fn} against measured total cross sections.

[[plot]]
kind = "total_xs"
cfg = ["temp=100K", "temp=300K", "temp=800K"]

[[plot.data]]
exfor = "11782004"

[[plot.data]]
exfor = "41323002"

[[plot]]
kind = "total_xs"
cfg = ["", "bragg=0"]
xmin = 1e-07
xmax = 10
ymin = 0.3
ymax = 100

[[plot.data]]
exfor = "21017004"

[[plot.data]]
exfor = "11468002"

[[plot.data]]
exfor = "30528002"
note = "single crystal"

[[plot.data]]
exfor = "11361003"

[[plot.data]]
exfor = "10501003"
extra = true

[[plot]]
kind = "total_xs"
cfg = ["temp=33K", "temp=95.5K", "temp=298K"]
comment = "Ultracold neutrons at three temperatures."
extra = true
xmin = 1e-07
xmax = 1e-04

[[plot.data]]
exfor = "21017002"

[[plot.data]]
exfor = "21017003"

[[plot.data]]
exfor = "21017004"
"""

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
    Ez, xsz, _ = compare.exfor( '41323002' )
    wl = np.linspace( 4.0, 21.0, 500 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for i, t in enumerate( sorted( set( temps ) ) ):
        sel = temps == t
        ax.plot( NC.ekin2wl( E[sel] ), xs[sel], 'o', ms = 3,
                 color = f'C{i}', label = f'Palevsky et al. 1955, {t:g}K' )
        if t == 300:
            ax.plot( NC.ekin2wl( Ez ), xsz, 's', ms = 3, color = f'C{i}',
                     label = 'Zhitarev 1981, 295K' )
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
                             ( '11361003', 'Havens 1952' ),
                             ( '30206002', 'Bally 1962' ),
                             ( '10501003', 'Malik 1970' ) ) ),
             ( axs[1], ';bragg=0', ( ( '30528002', 'Grabcev et al. 1979,'
                                       ' single crystal' ), ) ) )
    wl = np.linspace( 0.3, 7, 700 )
    for ax, cfg, data in sets:
        for i, ( s, lbl ) in enumerate( data ):
            E, xs, _ = compare.exfor( s )
            ax.plot( NC.ekin2wl( E ), xs, 'o', ms = 3, color = f'C{i+2}',
                     label = lbl )
        for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
            m = NC.load( f'{f};temp=293.15K{cfg}' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, lw = 1, color = 'k',
                     label = lbl )
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.legend( frameon = False, fontsize = 7 )
    # Ultracold neutrons, Steyerl and Vonach 1972 at three temperatures:
    ax = axs[2]
    wl = np.geomspace( 50, 700, 200 )
    for i, s in enumerate( ( '21017002', '21017003', '21017004' ) ):
        E, xs, cols = compare.exfor( s )
        t = cols['TEMP']
        ax.plot( NC.ekin2wl( E ), xs, 'o', ms = 3, color = f'C{i}',
                 label = f'Steyerl and Vonach 1972, {t:g}K' )
        for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
            m = NC.load( f'{f};temp={t}K' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, lw = 1,
                     color = f'C{i}', label = lbl if i == 0 else None )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.legend( frameon = False, fontsize = 7, ncols = 2 )
    plots.save( fig, 'xs.svg' )

def main():
    plt = plots.plt()
    plot_vdos( plt )
    compare.plot_cv( files(), 'Al-001', 933 )
    plot_xs_cold( plt )
    plot_xs( plt )
    compare.export_janaf( 'Al-001' )
    d = matutils.subdir( 'results' ) / 'datalib' / 'validation'
    d.mkdir( parents = True, exist_ok = True )
    ( d / fn.replace( '.ncmat', '.toml' ) ).write_text( validation )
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
