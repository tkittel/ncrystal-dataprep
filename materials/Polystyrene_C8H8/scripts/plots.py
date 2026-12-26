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


# Plots for the README: the total cross sections measured at RPI against
# the file, and the effect of a stiffer carbon. Also the validation data
# for ncrystal-datalib.

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots

def plot_rpi():
    # Measured over file (per CH1.04 unit) at 293.15K.
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( sub, thick, mod ), mk in zip( produce.rpi, 'os^v', strict = True ):
        E, xs, err = produce.measured( sub )
        f = produce.file_xs( E )
        ax.errorbar( E, xs / f, err / f, fmt = mk, ms = 2, lw = 0.5,
                     mfc = 'none', label = compare.measured(
                         f'EXFOR {sub} ({thick}, {mod} moderator)' ) )
    ax.axhline( 1, color = '0.55', lw = 2 )
    ax.set_xscale( 'log' )
    ax.set_xlim( 3e-4, 20 )
    ax.set_ylim( 0.9, 1.15 )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Measured / Polystyrene_C8H8.ncmat' )
    ax.set_title( 'Total cross section per CH1.04 unit at 293 K', loc = 'left',
                  fontsize = 9 )
    ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'xs_rpi.svg' )

def stiff_carbon():
    # Total cross section with a Debye temperature of 800K for C, over that
    # of the file, at 293.15K.
    E = np.array( [ 1e-4, 1e-3, 5e-3, 0.0253, 0.1, 1.0, 10.0 ] )
    c = produce.composer( '' )
    c.set_dyninfo_vdosdebye( 'C', 800, fraction = 0.5 )
    wl = NC.ekin2wl( E )
    r = ( compare.total_xs( c.load( 'temp=293.15K' ), wl )
          / compare.total_xs( produce.composer( '' ).load( 'temp=293.15K' ),
                              wl ) )
    print( 'C as Debye solid at 800K over the file: ' + ', '.join(
        f'{e:g}eV {x - 1:+.2%}' for e, x in zip( E, r, strict = True ) ) )

def composition():
    # Cross section per CH1.04 unit (with n of EXFOR, per 13.019 g/mol) over
    # that per CH unit of the file.
    E = np.array( [ 1e-3, 0.0253, 1.0 ] )
    m = NC.load( str( matutils.subdir( 'results' ) / fn ) + ';temp=293.15K' )
    r = ( produce.file_xs( E ) * produce.mass_ratio
          / ( 2 * compare.total_xs( m, NC.ekin2wl( E ) ) ) )
    print( 'per CH unit (EXFOR n) of CH1.04 over CH: ' + ', '.join(
        f'{e:g}eV {x:.4f}' for e, x in zip( E, r, strict = True ) ) )
    return r

def datalib( r ):
    ref = { 'authors' : [ 'D.Fritz', 'Y.Danon', 'K.Ramic', 'C.W.Chapman',
                          'J.M.Brown', 'G.Arbanas', 'M.Rapp', 'T.H.Trumbull',
                          'M.Zerkle', 'J.Holmes', 'P.Brain', 'A.Ney',
                          'S.Singh', 'K.Cook', 'B.Wang' ],
            'title' : ( 'Total thermal neutron cross section measurements of'
                        ' hydrogen dense polymers from 0.0005-20 eV' ),
            'publication' : 'Annals of Nuclear Energy 183 (2023) 109651',
            'year' : 2023, 'doi' : '10.1016/j.anucene.2022.109651' }
    for sub, thick, mod in produce.rpi:
        E, T, cols = compare.exfor( sub )
        n = cols['THICKNESS']
        xs, err = -np.log( T ) / n, np.asarray( cols['ERR-T'] ) / T / n
        compare.export_literature(
            f'fritz2023_ps_{sub}', ref,
            'Total cross section per CH unit of a polystyrene plate of'
            f' composition CH1.04 ({thick} sample, {n} CH units per barn,'
            f' {mod} moderator) at 293 K by time of flight transmission at the'
            ' RPI linac, as -ln(T)/n from the transmission T and its total'
            f' uncertainty in EXFOR {sub} (unchanged otherwise), with n of'
            ' EXFOR (from the mass and area of the plate and the molar mass'
            ' of CH, 13.019 g/mol).',
            'total_xs', [ { 'temperature_K' : 293.0,
                            'energy_eV' : [ float( x ) for x in E ],
                            'xs_barn' : [ float( f'{x:.5g}' ) for x in xs ],
                            'xs_err_barn' : [ float( f'{x:.3g}' )
                                              for x in err ] } ],
            terms = 'CC-BY-4.0',
            stated_at = 'https://github.com/IAEA-NDS/exfor_json/blob/main/' )
    rng = produce.ranges_text( produce.ratios() )
    data = ''.join( f"""
[[plot.data]]
literature = "fritz2023_ps_{sub}"
divide_by = 2
""" for sub, *_ in produce.rpi )
    compare.export_validation( fn, f"""\
# Validation of {fn} against total cross sections measured at RPI.

[[plot]]
kind = "total_xs"
title = "total cross section"
cfg = [""]
comment = "Polystyrene plates measured at RPI (Fritz et al. 2023), two \
thicknesses and two moderators, per CH unit (shown per atom). The plates \
have the composition CH1.04, so their cross section per CH unit is expected \
{100 * ( r[2] - 1 ):.1f}% above that of pure polystyrene at 1 eV and \
{100 * ( r[1] - 1 ):.1f}% at 25 meV. Against {fn} with that composition, \
the measurements are within {rng[0]} from 10 meV to 19 eV, {rng[1]} lower \
from 2 to 10 meV, and {rng[2]} higher below 2 meV. Cross sections per atom \
do not test the density: that of {fn}, {produce.density} g/cm3, is within \
0.6% of the plates (1.0460 and 1.0435 g/cm3)."
xmin = 3e-4
xmax = 20
{data}""" )

def main():
    plot_rpi()
    stiff_carbon()
    datalib( composition() )

if __name__ == '__main__':
    main()
