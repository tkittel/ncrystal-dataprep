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

# Measurements of the bound scattering cross section and of the coherent
# scattering length of Xe, against the values of the element data. Writes
# measurements.svg next to this script.

import pathlib

import matplotlib

matplotlib.use( 'Agg' )
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update( { 'svg.fonttype' : 'none', 'svg.hashsalt' : 'elements',
                       'axes.unicode_minus' : False, 'font.size' : 9 } )

here = pathlib.Path( __file__ ).parent
fb = ( 130.165 / 131.165 )**2 # free over bound, A = 130.165
neref = 2.6279 * ( 20.0 / 21.0 )**2 # free Ne of the element data, b

# Bound scattering cross sections (label, value b, error b):
sigs = [
    ( 'Harris 1950, gas', 4.3 / fb, 0.43 / fb ),
    ( 'Genin et al. 1963, from totals of gas', 4.6, 0.5 ),
    ( 'Krohn and Ringo 1966, ratio to Ne', 4.30 / 2.415 * neref / fb,
      0.02 / 2.415 * neref / fb ),
    ( 'Haddock et al. 2019, ratio to Ne', 4.344, 0.017 ) ]

# Coherent scattering lengths, Koester et al. 1991 (label, value fm, error):
bcoh = [
    ( 'Crouch et al. 1956, transmission', 5.10, 0.17 ),
    ( 'Burns 1963, diffraction of XeF4', 4.87, 0.10 ),
    ( 'Krohn et al. 1973, diffraction', 4.85, 0.13 ),
    ( 'Petersen et al. 1973, diffraction', 4.80, 0.07 ),
    ( 'Kaiser et al. 1979, interferometry', 4.69, 0.04 ),
    ( 'Meier 1985, Christiansen filter', 4.92, 0.03 ) ]

def forest( a, data, color ):
    y = np.arange( len( data ) )[::-1]
    for yi, ( _lbl, v, e ) in zip( y, data, strict = True ):
        a.errorbar( v, yi, xerr = e, fmt = 'o', color = color, ms = 5,
                    capsize = 3 )
    a.set_yticks( y, [ d[0] for d in data ] )
    a.set_ylim( -0.7, len( data ) + 0.9 )
    a.grid( axis = 'x', alpha = 0.3 )

scoh = 4 * np.pi * 4.92**2 / 100
f, ( a, b ) = plt.subplots( 2, 1, figsize = ( 8.5, 6.2 ),
                            gridspec_kw = { 'height_ratios' : [ 4, 6 ] } )
forest( a, sigs, '#257de0' )
top = len( sigs ) - 0.2
for x, lbl, st, ha in [
        ( scoh + 1.16133, '4.92 fm and 1.16133 b (misread column): 4.203',
          { 'color' : '#191919', 'ls' : '--' }, 'right' ),
        ( scoh + 1.30, '4.92 fm and 1.30 b: 4.344', { 'color' : '#257de0' },
          'left' ) ]:
    a.axvline( x, lw = 1.2, **st )
    a.text( x + ( 0.02 if ha == 'left' else -0.02 ), top, lbl, ha = ha,
            va = 'bottom', color = st['color'] )
a.set_xlim( 3.7, 5.3 )
a.set_xlabel( 'Xe bound scattering cross section (b)' )
forest( b, bcoh, '#f47230' )
b.axvline( 4.92, color = '#191919', lw = 1.2 )
b.text( 4.94, len( bcoh ) - 0.2, 'Sears 1992 and Koester et al. 1991: 4.92',
        ha = 'left', va = 'bottom' )
b.set_xlim( 4.4, 5.4 )
b.set_xlabel( 'Xe coherent scattering length (fm)' )
f.tight_layout()
f.savefig( here / 'measurements.svg', metadata = { 'Date' : None } )
for lbl, v, e in sigs:
    print( f'{lbl}: {v:.3f}({round(1000*e)}) b' )
