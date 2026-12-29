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


# Plots for the README: Bragg cross sections of the structures compared,
# Mg-D distances, and VDOS curves (of the file, and from phonondb, also per
# principal axis of the displacements). Also the files for ncrystal-datalib:
# the validation page (no measured data of MgD2 was found) with the phonondb
# variant.

import json
import math

import NCrystal as NC
import numpy as np
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, plots

def mgd_distances( a, c, x ):
    # Rutile type, D at 4f (x,x,0): two apical and four equatorial Mg-D.
    return ( math.sqrt( 2.0 ) * x * a,
             math.sqrt( 2.0 * ( ( 0.5 - x ) * a )**2 + ( 0.5 * c )**2 ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( str( matutils.subdir( 'results' ) / fn )
                   + ';temp=293.15K;comp=bragg' )
    old = NC.load( str( inp / fn ) + ';temp=293.15K;comp=bragg' )
    hd = [ ( 'H', 'D' ) ]
    curves = [
        ( 'new file', new, '-' ),
        ( 'COD 2310994 (H->D)', plots.bragg_from_cif(
            inp / 'cod_2310994.cif', new.info, remap = hd ), ':' ),
        ( 'old file (COD 2310000)', old, '-' ),
        ( 'COD 4124639, MgH2 (H->D)', plots.bragg_from_cif(
            inp / 'cod_4124639.cif', new.info, remap = hd ), '--' ),
        ( 'mp-23710, MgH2 DFT (H->D)', plots.bragg_from_cif(
            inp / 'mp-23710.cif', new.info, remap = hd ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'MgD2 at 293.15 K, structures compared' )
    ax.set_xlim( 0.5, 7.0 )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'structures.svg' )

def plot_distances( plt ):
    # Against Kohlmann et al. 2008 (neutron powder diffraction, ambient).
    entries = [ ( 'old', 4.5618, 3.0205, 0.3051 ),
                ( 'new', 4.5025, 3.0123, 0.306 ),
                ( 'DFT', 4.469612860, 3.006221720, 0.304444780 ) ]
    kohlmann = [ ( 'apical (x2)', 1.948, 0.002 ),
                 ( 'equatorial (x4)', 1.951, 0.001 ) ]
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for i, ( ax, ( name, dk, ek ) ) in enumerate( zip( axs, kohlmann,
                                                       strict = True ) ):
        ax.axhspan( dk - ek, dk + ek, color = 'C2', alpha = 0.3,
                    label = 'Kohlmann 2008' )
        ax.axhline( dk, color = 'C2', lw = 1 )
        for j, ( _, a, c, x ) in enumerate( entries ):
            ax.plot( [ j ], [ mgd_distances( a, c, x )[i] ], 'o',
                     color = f'C{j if j < 2 else 3}' )
        ax.set_xticks( range( len( entries ) ), [ e[0] for e in entries ] )
        ax.set_xlim( -0.5, len( entries ) - 0.5 )
        ax.set_title( f'Mg-D, {name}' )
    axs[0].set_ylabel( 'Distance [Aa]' )
    axs[0].legend( frameon = False, loc = 'upper right' )
    plots.save( fig, 'mgd_distances.svg' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    lines = f.read_text().splitlines()
    keys = lines[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_vdos( plt ):
    E, ph = read_curves()
    info = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, ( 'D', 'Mg' ), strict = True ):
        di = next( d for d in info.dyninfos
                   if d.atomData.displayLabel() == el )
        eg, dens = di.vdosOrigEgrid(), np.asarray( di.vdosOrigDensity() )
        x = np.linspace( eg[0], eg[-1], len( dens ) )
        y = dens / np.trapezoid( dens, x )
        ax.plot( 1e3 * x, y / 1e3, lw = 1, label = 'file (PBE, Campi and '
                 'Bernasconi)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'H mass set to D)' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.legend( frameon = False, fontsize = 8 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 140 )
    plots.save( fig, 'vdos.svg' )

def plot_vdos_axes( plt ):
    E, ph = read_curves()
    sites = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                        .read_text() )['sites']
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, ( lbl, title ) in zip( axs, ( ( 'D', 'D at (.194,.806,1/2)' ),
                                          ( 'Mg', 'Mg at (0,0,0)' ) ),
                                   strict = True ):
        for a in sorted( sites[lbl]['axes'], key = lambda a: -a['U'] ):
            g = ph[a['name']]
            em = 1e3 * np.trapezoid( E * g, E )
            ax.plot( 1e3 * E, g / 1e3, lw = 1, label = (
                f"{a['name']}: U={a['U']:.4f} Aa^2 at 293K, mean E "
                f'{em:.1f} meV' ) )
        ax.plot( 1e3 * E, ph[lbl] / 1e3, 'k:', lw = 1,
                 label = 'average' )
        ax.set_ylabel( 'VDOS per axis [1/meV]' )
        ax.set_title( title, loc = 'left' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 140 )
    plots.save( fig, 'vdos_axes.svg' )

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def mean_energy( f, el ):
    E, g = compare.full_vdos( f, el )
    return 1e3 * np.trapezoid( E * g, E ) / np.trapezoid( g, E )

def validation():
    f = matutils.subdir( 'results' ) / fn
    fpd = matutils.subdir( 'output' ) / fn_phonondb
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    parts = [ f'{m[el]:.4f} and {mpd[el]:.4f} Aa^2 for {el}'
              f' ({rel( mpd[el], m[el] )})' for el in ( 'D', 'Mg' ) ]
    me = [ f'{mean_energy( f, el ):.1f} and {mean_energy( fpd, el ):.1f}'
           f' meV for {el}' for el in ( 'D', 'Mg' ) ]
    reason = (
        'VDOS calculated with phonopy from the PBEsol phonon calculation of'
        ' MgH2 in phonondb (mp-23710, with Born charges), with the mass of D'
        ' instead of H, at its relaxed cell, against the PBE calculation by'
        f' density functional perturbation theory of {fn}. The mean squared'
        f' displacements at 293 K of the two files are {parts[0]} and'
        f' {parts[1]}, the mean phonon energies {me[0]} and {me[1]}.' )
    no_data = (
        'No measured phonon spectrum, heat capacity, displacements or total'
        ' cross section of MgD2 was found. Zachariasen et al. 1963 refined'
        ' only an overall isotropic temperature factor, B = 2.0(5) Aa^2, at'
        ' a temperature not stated.' )
    return f'''\
# Validation of {fn}: no measured data of MgD2 was
# found, so the page compares its phonon spectra with those of a second
# calculation.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol, MgH2 with the mass of D)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_data )}
'''

def datalib():
    # Files for ncrystal-datalib: the validation page and the data file with
    # the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_distances( plt )
    plot_vdos( plt )
    plot_vdos_axes( plt )
    datalib()

if __name__ == '__main__':
    main()
