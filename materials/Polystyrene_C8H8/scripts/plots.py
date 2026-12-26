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
# for ncrystal-datalib: the RPI cross sections, with the file of their
# composition, and the heat capacity of Gaur and Wunderlich 1982.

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

def heat_capacity():
    # Harmonic Cv of the file over the Cp of Gaur and Wunderlich 1982 at
    # some temperatures, per C8H8 unit.
    T, cp = produce.gaur()
    t = np.array( [ 5.0, 10.0, 20.0, 30.0, 50.0, 100.0, 200.0, 298.15, 373.0 ] )
    c = np.interp( t, T, cp )
    assert np.all( np.isin( t, T ) )
    q = 16 * compare.cv_file( matutils.subdir( 'results' ) / fn, t ) / c
    print( 'Cv of the file over Cp of Gaur and Wunderlich: ' + ', '.join(
        f'{a:g}K {b:.3f}' for a, b in zip( t, q, strict = True ) ) )
    return dict( zip( t.tolist(), q.tolist(), strict = True ) )

def datalib( r, q ):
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
            ' EXFOR, from the mass and area of the plate and the molar mass'
            ' of CH, 13.019 g/mol (per CH1.04 unit, 13.059 g/mol, n is 0.31%'
            ' lower).',
            'total_xs', [ { 'temperature_K' : 293.0,
                            'energy_eV' : [ float( x ) for x in E ],
                            'xs_barn' : [ float( f'{x:.5g}' ) for x in xs ],
                            'xs_err_barn' : [ float( f'{x:.3g}' )
                                              for x in err ] } ],
            terms = 'CC-BY-4.0',
            stated_at = 'https://github.com/IAEA-NDS/exfor_json/blob/main/' )
    gw = { 'authors' : [ 'U.Gaur', 'B.Wunderlich' ],
           'title' : ( 'Heat Capacity and Other Thermodynamic Properties of'
                       ' Linear Macromolecules. V. Polystyrene' ),
           'publication' : ( 'Journal of Physical and Chemical Reference'
                             ' Data 11 (1982) 313-325' ),
           'year' : 1982, 'doi' : '10.1063/1.555663' }
    T, cp = produce.gaur()
    sel = T >= 2
    compare.export_literature(
        'gaur1982_ps', gw, 'Heat capacity of amorphous (atactic) polystyrene'
        ' per mol of C8H8 units, recommended in Table 3 of the publication:'
        ' averages of the measurements on several samples, smoothed by'
        ' fitted equations (eq. 3 to 5K, eq. 4 from 10 to 220 K, eq. 5 from'
        ' 230 K to the glass transition at 373 K), from 2 K to 373 K (the'
        ' rows of the glass).', 'heat_capacity',
        [ { 'temperatures_K' : [ float( x ) for x in T[sel] ],
            'cp_J_per_K_mol' : [ float( x ) for x in cp[sel] ] } ] )
    compare.export_datafile( produce.fn_rpi )
    rng = produce.ranges_text( produce.ratios() )
    per_atom = round( ( 1 + produce.h_per_c ) * produce.mass_ratio, 4 )
    data = ''.join( f"""
[[plot.data]]
literature = "fritz2023_ps_{sub}"
divide_by = {per_atom}
note = "per atom of CH1.04"
""" for sub, *_ in produce.rpi )
    compare.export_validation( fn, f"""\
[[datafile]]
file = "{produce.fn_rpi}"
label = "composition of the RPI plates, CH1.04"
reason = "{fn} with the composition of the polystyrene plates measured at \
RPI (CH1.04 instead of CH): the curve to compare with their cross sections. \
Per atom its cross section is {100 * ( r[2] * 2 / per_atom - 1 ):.1f}% \
above that of {fn} at 1 eV."

[[plot]]
kind = "total_xs"
title = "total cross section"
cfg = [""]
comment = "Polystyrene plates measured at RPI (Fritz et al. 2023), two \
thicknesses and two moderators. The plates have the composition CH1.04, so \
their cross sections are shown per atom of CH1.04 (EXFOR gives them per CH \
unit, from the molar mass of CH: divided by {per_atom}), with the curve of \
{fn} for that composition. Against that curve the measurements are within \
{rng[0]} from 10 meV to 19 eV, {rng[1]} lower from 2 to 10 meV, and \
{rng[2]} higher below 2 meV, perhaps because the file has too few low \
energy modes (see the heat capacity). The evaluation of polystyrene in \
ENDF/B-VIII.1 (Nobre et al. 2025: H and C, phonons from DFT fitted to \
inelastic spectra measured on VISION and to these RPI data) is reported to \
agree with them very well, so they do not test it independently. Cross \
sections per atom do not test the density: that of {fn}, \
{produce.density} g/cm3, is within 0.6% of the plates (1.0460 and 1.0435 \
g/cm3)."
xmin = 3e-4
xmax = 20
{data}
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Heat capacity of amorphous polystyrene recommended by Gaur and \
Wunderlich 1982 (averages of several calorimetric studies). The harmonic \
heat capacity of {fn} is {q[100.0]:.1f} times it at 100 K, \
{q[200.0]:.1f} at 200 K and {q[298.15]:.1f} at 298 K: carbon has a Debye \
temperature of 400 K, far too soft for the bonds of the chains, while it \
changes the cross section by less than 1% above 1 meV. Below 30 K the \
file has too few low energy modes: its heat capacity is {q[5.0]:.2f} of the \
measured one at 5 K, {q[10.0]:.2f} at 10 K and {q[20.0]:.2f} at 20 K."
xmin = 2
xmax = 373

[[plot.data]]
literature = "gaur1982_ps"
divide_by = 16
gamma = [0, 0]
""" )

def main():
    plot_rpi()
    stiff_carbon()
    datalib( composition(), heat_capacity() )

if __name__ == '__main__':
    main()
