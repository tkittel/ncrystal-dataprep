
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
"""Figures of edep_note.tex.

Usage: figures.py <materials program> <data folder>

Needs the output of ../scripts/export_amplitudes.py and of
../scripts/material_costs.py with the limits 10, 100 and 1000 eV, and the file
from ../scripts/fetch.py --sr88."""

import json
import os
import pathlib
import subprocess
import sys

import matplotlib as mpl
import numpy as np

sys.path.insert( 0, str( pathlib.Path( __file__ ).parents[1] / 'scripts' ) )
import check_prototype
import collect
import endfres
import reference_values

mpl.use( 'Agg' )
import matplotlib.pyplot as plt

HERE = pathlib.Path( __file__ ).parent
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
GREY, INK = '#8c8c8c', '#191919'
EBRAGG, RELTOL, EMAX = 7.5, 2e-5, 1000

plt.rcParams.update( {
    'font.size' : 9, 'font.family' : 'serif', 'mathtext.fontset' : 'cm',
    'axes.spines.top' : False, 'axes.spines.right' : False,
    'axes.edgecolor' : GREY, 'axes.labelcolor' : INK, 'text.color' : INK,
    'xtick.color' : GREY, 'ytick.color' : GREY, 'xtick.labelcolor' : INK,
    'ytick.labelcolor' : INK, 'axes.grid' : True, 'grid.color' : '#e6e6e6',
    'grid.linewidth' : 0.6, 'axes.axisbelow' : True, 'lines.linewidth' : 1.4,
    'legend.frameon' : False, 'pdf.fonttype' : 42,
    'savefig.bbox' : 'tight', 'savefig.pad_inches' : 0.02 } )

def save( fig, name ):
    # Without the date, so that unchanged figures give unchanged files
    fig.savefig( HERE / name, metadata = { 'CreationDate' : None } )
    plt.close( fig )

def scattering_lengths():
    e = np.geomspace( 1e-3, 1, 2000 )
    fig, axes = plt.subplots( 1, 2, figsize = ( 6.3, 2.5 ) )
    labels = { 62 : ( 'Sm', BLUE ), 64 : ( 'Gd', ORANGE ),
               48 : ( 'Cd', AQUA ) }
    for z, ( name, colour ) in labels.items():
        v = check_prototype.Element( z )( e, 293.15 )
        # From sqrt(barn) to fm
        axes[0].plot( e, 10 * v['re'], color = colour, label = name )
        axes[1].plot( e, 10 * np.abs( v['im'] ), color = colour, label = name )
    for ax, what in zip( axes, ( r'$\mathrm{Re}\,b$ (fm)',
                                 r'$-\mathrm{Im}\,b$ (fm)' ), strict = True ):
        ax.set( xscale = 'log', xlabel = 'Neutron energy (eV)', ylabel = what,
                xlim = ( e[0], e[-1] ) )
        ax.axvline( 0.0253, color = GREY, lw = 0.8, ls = ':' )
    axes[0].text( 0.023, axes[0].get_ylim()[1], '2200 m/s', va = 'top',
                  ha = 'right', fontsize = 8 )
    axes[1].legend()
    fig.tight_layout()
    save( fig, 'fig_scattering_lengths.pdf' )

def strontium():
    """Scattering length of Sr88, from scattering of ENDF. It has no spin."""
    key, published = ( 38, 88 ), 7.15 # fm (Sears 1992)
    e, absn, sca = collect.endf_0k( key )
    _, flat = collect.flat_tables( key, e, absn, sca )
    older = endfres.evaluate( key, e, endfres.sr88_b80 )[1]
    latest, older, flat = ( 10*np.sqrt( s / ( 4*np.pi ) )
                            for s in ( sca, older, flat ) )
    flat += published - np.interp( endfres.E_THERMAL, e, flat )
    fig, ax = plt.subplots( figsize = ( 4.4, 2.7 ) )
    ax.plot( e, latest, color = ORANGE, label = 'ENDF/B-VIII.1' )
    ax.plot( e, older, color = GREY, ls = '--', label = 'ENDF/B-VIII.0' )
    ax.plot( e, flat, color = BLUE, label = 'used here' )
    ax.plot( endfres.E_THERMAL, published, 'o', color = INK, ms = 5,
             label = 'published', zorder = 5 )
    ax.set( xscale = 'log', xlim = ( 1e-4, 1000 ), ylim = ( 6.8, 8.5 ),
            xlabel = 'Neutron energy (eV)', ylabel = r'$b$ (fm)' )
    ax.legend( loc = 'upper right' )
    fig.tight_layout()
    save( fig, 'fig_strontium.pdf' )

def incoherent():
    """Two ways to agree with NCrystal at 2200 m/s, for Ga"""
    thermal = np.array( [ endfres.E_THERMAL ] )
    el = check_prototype.Element( 31 )
    def value( e ):
        v = el( e, 293.15 )
        return v['inc'] + v['rest']
    grids = ( np.geomspace( 5e-3, 60, 3000 ), np.linspace( 284.5, 289.5, 600 ) )
    spread = [ value( e ) for e in grids ]
    # Only the average scattering length agrees with NCrystal
    el.shift = [ 0*s for s in el.shift ]
    mean = el.raw( thermal, 293.15 )['mean'][0].real
    el.shift = [ s + el.b - mean for s in el.shift ]
    el.dinc, el.add = ( 1.0, 0.0 ), 0.0
    unmatched = [ value( e ) for e in grids ]
    factor = el.inc / value( thermal )[0]
    fig, axes = plt.subplots( 1, 2, figsize = ( 6.3, 2.6 ),
                              width_ratios = ( 1.3, 1 ) )
    for ax, e, y, s in zip( axes, grids, unmatched, spread, strict = True ):
        ax.plot( e, y, color = GREY, ls = '--', label = 'evaluation' )
        ax.plot( e, factor*y, color = ORANGE, label = 'factor' )
        ax.plot( e, s, color = BLUE, label = 'spread' )
        ax.set( xlabel = 'Neutron energy (eV)', xlim = ( e[0], e[-1] ),
                ylim = ( 0, None ) )
    axes[0].plot( thermal, el.inc, 'o', color = INK, ms = 5, zorder = 5 )
    axes[0].text( 0.0253, el.inc + 0.05, 'NCrystal', ha = 'center',
                  fontsize = 8 )
    axes[0].set( xscale = 'log', ylabel = r'$\sigma_\mathrm{inc}$ (barn)' )
    axes[0].legend( loc = 'center left', bbox_to_anchor = ( 0.02, 0.5 ) )
    fig.tight_layout()
    save( fig, 'fig_incoherent.pdf' )

def curves( program, folder, names ):
    fig, axes = plt.subplots( 1, len( names ), figsize = ( 6.3, 2.7 ) )
    for ax, ( name, label ) in zip( axes, names, strict = True ):
        dump = endfres.workdir / 'dump.txt'
        file = next( pathlib.Path( folder ).glob( f'{name}_*.ncmat' ) )
        subprocess.run( [ program, str( EMAX ), str( EBRAGG ), str( RELTOL ),
                          f'stdlib::{file.name}' ], check = True,
                        stdout = subprocess.DEVNULL,
                        env = { **os.environ, 'DUMP' : str( dump ),
                                'NOTIMING' : '1', 'ATOMDATA_EDEP_WORKDIR' :
                                str( endfres.workdir ) } )
        e, s0, s1, _, _ = np.loadtxt( dump ).T
        ax.plot( e, s1, color = BLUE, lw = 1.1, label = 'with resonances' )
        ax.plot( e, s0, color = ORANGE, lw = 1.1, label = 'without' )
        ax.set( xscale = 'log', yscale = 'log', title = label,
                xlim = ( e[0], e[-1] ), xlabel = 'Neutron energy (eV)' )
        ax.title.set_fontsize( 9 )
        ax.set_ylim( top = 100*np.max( s1 ) ) # room for the legend
    axes[0].set_ylabel( 'Total scattering (barn per atom)' )
    axes[0].legend( loc = 'upper left' )
    fig.tight_layout()
    save( fig, 'fig_materials.pdf' )

def adjustments():
    """Factors for scattering above 1 keV"""
    e = np.geomspace( 1e3, 1e6, 600 )
    left = 1 - reference_values.smooth_step( e, reference_values.FACTORS )
    fig, axes = plt.subplots( 1, 3, figsize = ( 6.3, 2.3 ) )
    for ax, z in zip( axes, ( 10, 15, 21 ), strict = True ):
        f = reference_values.factors( check_prototype.Element( z ), z, 0, e )[1]
        ax.plot( e, f, color = GREY, ls = '--', label = 'same change of $b$' )
        ax.plot( e, 0*e + f[0], color = ORANGE, label = 'constant' )
        ax.plot( e, 1 + ( f[0]-1 )*left, color = BLUE, label = 'used' )
        ax.set( xscale = 'log', xlim = ( e[0], e[-1] ),
                xlabel = 'Neutron energy (eV)', title = endfres.symbol( z ),
                ylim = ( 1, 2 ) if z == 21 else ( 0.6, 1.1 ) )
    axes[0].set_ylabel( 'Factor for scattering' )
    fig.legend( *axes[0].get_legend_handles_labels(), ncols = 3,
                loc = 'upper center', bbox_to_anchor = ( 0.53, 1.08 ) )
    fig.tight_layout()
    save( fig, 'fig_adjustments.pdf' )

def overhead():
    fig, ax = plt.subplots( figsize = ( 4.4, 2.7 ) )
    for emax, colour in ( ( 10, AQUA ), ( 100, ORANGE ), ( 1000, BLUE ) ):
        rows = json.loads( ( endfres.workdir / f'material_costs_{emax}eV_293K'
                             '.json' ).read_text() )
        x = np.sort( [ max( r['percent'], 1e-3 ) for r in rows
                       if 'Gas' not in r['name'] ] )
        ax.step( x, 100*np.arange( 1, len( x ) + 1 )/len( x ), where = 'post',
                 color = colour, label = f'{emax} eV' if emax < 1000
                 else '1 keV' )
    ax.set( xscale = 'log', xlim = ( 0.01, 10 ), ylim = ( 0, 101 ),
            xlabel = 'Extra loading time (%)',
            ylabel = 'Share of materials (%)' )
    ax.set_xticks( ( 0.01, 0.1, 1, 10 ), ( '0.01', '0.1', '1', '10' ) )
    ax.legend( title = 'Resonances up to', loc = 'lower right' )
    fig.tight_layout()
    save( fig, 'fig_overhead.pdf' )

def main():
    program, folder = sys.argv[1:]
    scattering_lengths()
    strontium()
    incoherent()
    adjustments()
    curves( program, folder, ( ( 'HfO2', r'HfO$_2$, 293 K' ),
                               ( 'Dy2O3', r'Dy$_2$O$_3$, 293 K' ) ) )
    overhead()

if __name__ == '__main__':
    main()
