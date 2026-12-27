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

# Measurements of the coherent scattering length of Ca, and the free
# scattering cross section of Ca metal at 0.3 to 2.4 keV (from the
# transmission in exfor_23405002.csv), against the values considered.
# Writes measurements.svg next to this script.

import itertools
import pathlib

import matplotlib

matplotlib.use( 'Agg' )
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update( { 'svg.fonttype' : 'none', 'svg.hashsalt' : 'elements',
                       'axes.unicode_minus' : False, 'font.size' : 9 } )

here = pathlib.Path( __file__ ).parent
A = 40.078 / 1.00866491595
fb = ( A / ( A + 1 ) )**2
# (b fm, sigma_inc b, label, colour, line style):
candidates = [ ( 4.70, 0.05, 'Sears 1992, Koester et al. 1991: 4.70',
                 '#257de0', '-' ),
               ( 4.90, 0.025, 'Mughabghab 2018: 4.90', '#00b894', ':' ),
               ( 5.795, 0.05, 'from Rodriguez Palomino et al. 2019: 5.795',
                 '#191919', '--' ) ]

# Coherent scattering lengths (label, value fm, error fm), as listed by
# Koester et al. 1991 and Raman et al. 1989 or read in the source:
bcoh = [
    ( 'Shull et al. 1951, diffraction of CaO and CaF2', 4.90, 0.17 ),
    ( 'Atoji 1961, diffraction of CaC2', 4.84, 0.13 ),
    ( 'Loopstra and Rietveld 1969, diffraction', 4.74, 0.03 ),
    ( 'Cheetham et al. 1971, diffraction of CaF2', 4.70, 0.04 ),
    ( 'Koester and Knopf 1973, CaF2 and CaCO3', 4.80, 0.06 ),
    ( 'Koester 1977, Christiansen filter', 4.90, 0.03 ),
    ( 'Knopf et al. 1987, Christiansen filter', 4.76, 0.06 ),
    ( 'Raman et al. 1989, diffraction of calcite', 4.66, 0.05 ),
    ( 'Knopf et al. 1990, Christiansen filter', 4.70, 0.02 ),
    ( 'Rodriguez Palomino et al. 2019, from totals', 5.83, 0.03 ) ]

def free_xs( b, inc ):
    return fb * ( 4 * np.pi * b**2 / 100 + inc )

f, ( a, b ) = plt.subplots( 2, 1, figsize = ( 8.5, 7.6 ),
                            gridspec_kw = { 'height_ratios' : [ 6, 4 ] } )
y = np.arange( len( bcoh ) )[::-1]
for yi, ( _lbl, v, e ) in zip( y, bcoh, strict = True ):
    a.errorbar( v, yi, xerr = e, fmt = 'o', color = '#f47230', ms = 5,
                capsize = 3 )
a.set_yticks( y, [ d[0] for d in bcoh ] )
for v, _inc, lbl, c, ls in candidates:
    a.axvline( v, color = c, ls = ls, lw = 1.2, label = lbl )
a.set_xlim( 4.4, 6.1 )
a.set_xlabel( 'Ca coherent scattering length (fm)' )
a.grid( axis = 'x', alpha = 0.3 )
a.legend( loc = 'center right', fontsize = 8 )

en, tr, _ = np.loadtxt( here / 'exfor_23405002.csv', delimiter = ',' ).T
lbl = 'Paradela et al. 2015, Ca metal'
for lo, hi in itertools.pairwise( np.geomspace( 300, 2400, 31 ) ):
    k = ( en >= lo ) & ( en < hi )
    s = -np.log( tr[k] ) / 0.1097
    b.errorbar( np.sqrt( lo * hi ), s.mean(),
                yerr = s.std() / np.sqrt( k.sum() ), fmt = 's',
                color = '#f47230', ms = 4, label = lbl )
    lbl = None
b.errorbar( [ 1820, 2430 ], [ 2.78, 2.55 ], fmt = 'o', color = '#666666',
            ms = 5, label = 'Singh et al. 1974, Ca metal' )
b.errorbar( 1970, 2.43, yerr = 0.05, fmt = 'D', color = '#84b9f3', ms = 5,
            capsize = 3, label = 'Koester et al. 1990, from CaF2' )
for v, inc, _lbl, c, ls in candidates:
    b.axhline( free_xs( v, inc ), color = c, ls = ls, lw = 1.2 )
b.set_xscale( 'log' )
b.set_ylim( 2.2, 4.4 )
b.set_xlabel( 'neutron energy (eV)' )
b.set_ylabel( 'free cross section (b)' )
b.grid( alpha = 0.3 )
b.legend( loc = 'upper right', fontsize = 8 )
f.tight_layout()
f.savefig( here / 'measurements.svg', metadata = { 'Date' : None } )
for v, inc, lbl, _c, _ls in candidates:
    print( f'{lbl}: free {free_xs( v, inc ):.3f} b' )
