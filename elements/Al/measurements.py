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

# Measurements of the incoherent cross section of Al, and of its free
# scattering cross section at eV energies, against the values of the element
# data, with and without the neutron-electron term. Writes measurements.svg
# next to this script.

import pathlib

import matplotlib

matplotlib.use( 'Agg' )
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update( { 'svg.fonttype' : 'none', 'svg.hashsalt' : 'elements',
                       'axes.unicode_minus' : False, 'font.size' : 9 } )

here = pathlib.Path( __file__ ).parent
A = 26.981538408 / 1.00866491595
fb = ( A / ( A + 1 ) )**2
b, inc, Z, bne = 3.449, 0.0082, 13, -1.32e-3

def spin_inc( d, e ):
    # Incoherent cross section (b) and error of b+ - b- (fm) for I = 5/2.
    k = 4 * np.pi * ( 7 / 12 ) * ( 5 / 12 ) / 100
    return k * d**2, 2 * k * d * e

# Incoherent cross sections (label, value b, error b):
incs = [
    ( 'Scherm and Schmatz 1964, upper limit', 0.010, 0.001 ),
    ( 'Koester et al. 1965, scattering', 0.0100, 0.0017 ),
    ( 'Roubeau et al. 1974, precession', *spin_inc( 0.50, 0.03 ) ),
    ( 'Glaettli et al. 1979, precession', *spin_inc( 0.52, 0.02 ) ),
    ( 'Koester et al. 1979, from the free cross section', 0.011, 0.008 ),
    ( 'Glaettli and Meriel 1984, precession', *spin_inc( 0.52, 0.03 ) ) ]

# Free scattering cross sections at eV energies (label, value b, error b):
frees = [
    ( 'Triftshaeuser 1965 (EXFOR 21272.004)', 1.4083, 0.0011 ),
    ( 'Dilg 1974 (EXFOR 20602.004)', 1.417, 0.003 ),
    ( 'Koester et al. 1979 (EXFOR 21660.027)', 1.4134, 0.0010 ) ]

free = fb * ( 4 * np.pi * b**2 / 100 + inc )
free_ne = fb * ( 4 * np.pi * ( b - Z * bne )**2 / 100 + inc )

def forest( a, data ):
    y = np.arange( len( data ) )[::-1]
    for yi, ( _lbl, v, e ) in zip( y, data, strict = True ):
        a.errorbar( v, yi, xerr = e, fmt = 'o', color = '#f47230', ms = 5,
                    capsize = 3 )
    a.set_yticks( y, [ d[0] for d in data ] )
    a.set_ylim( -0.7, len( data ) - 0.3 )
    a.grid( axis = 'x', alpha = 0.3 )

f, ( a1, a2 ) = plt.subplots( 2, 1, figsize = ( 8.5, 6 ),
                              gridspec_kw = { 'height_ratios' : [ 6, 3.6 ] } )
forest( a1, incs )
a1.axvline( inc, color = '#257de0', lw = 1.2,
            label = 'Sears 1992: 0.0082 b' )
a1.axvline( 0.0241, color = '#191919', ls = '--', lw = 1.2,
            label = 'fitting eV totals without the neutron-electron term:'
            ' 0.0241 b' )
a1.set_xlim( 0, 0.03 )
a1.set_xlabel( 'Al incoherent cross section (b)' )
a1.legend( loc = 'lower right', fontsize = 8 )
forest( a2, frees )
a2.axvline( free, color = '#257de0', lw = 1.2,
            label = f'Sears 1992 values: {free:.4f} b' )
a2.axvline( free_ne, color = '#257de0', ls = ':', lw = 1.2,
            label = 'the same with the neutron-electron term:'
            f' {free_ne:.4f} b' )
a2.set_xlim( 1.39, 1.425 )
a2.set_xlabel( 'Al free scattering cross section at eV energies (b)' )
a2.set_ylim( -0.7, len( frees ) + 0.9 )
a2.legend( loc = 'upper left', fontsize = 8 )
f.tight_layout()
f.savefig( here / 'measurements.svg', metadata = { 'Date' : None } )
print( f'free {free:.5f} b, with the neutron-electron term {free_ne:.5f} b' )
for lbl, v, e in incs:
    print( f'{lbl}: {v:.4f}({round(1e4*e)}) b' )
