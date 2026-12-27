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

# Measurements of the thermal (2200 m/s) capture cross section of 9Be, the
# absorption of natural Be: weighted means of the modern ones, and the plot
# capture.svg next to this script. Element-specific methods (prompt gamma,
# activation) see only the capture by 9Be, the others the absorption of the
# whole sample, impurities included.

import pathlib

import matplotlib
import numpy as np

matplotlib.use( 'Agg' )
import matplotlib.pyplot as plt

plt.rcParams.update( { 'svg.fonttype' : 'none', 'svg.hashsalt' : 'elements',
                       'axes.unicode_minus' : False, 'font.size' : 9 } )

here = pathlib.Path( __file__ ).parent
n14 = 80.0 / 77.2 # Conneely et al. used 77.2 mb for the 14N standard

# (label, value mb, error mb, method, element-specific):
data = [
    ( 'Hughes et al. 1947, activation', 9.0, 3.0, 'act', True ),
    ( 'Nobles et al. 1947, diffusion length', 10.2, 0.5, 'bulk', False ),
    ( 'Palevsky et al. 1952, 1/v part of total', 10.0, 1.0, 'bulk', False ),
    ( 'Geraseva 1955, reactor diffusion', 6.0, 1.2, 'bulk', False ),
    ( 'Jarczyk et al. 1961, prompt gamma', 7.5, 1.0, 'pg', True ),
    ( 'Jurney 1963, prompt gamma', 9.2, 1.5, 'pg', True ),
    ( 'Vidal 1963, pile oscillator', 9.3, 1.6, 'bulk', False ),
    ( 'Conneely et al. 1986, prompt gamma', 8.49, 0.34, 'pg', True ),
    ( 'Conneely et al. 1986, 14N standard 80.0 mb', 8.49 * n14,
      0.34 * n14, 'pgr', True ),
    ( 'Firestone and Revay 2016, prompt gamma', 8.27, 0.13, 'pg', True ),
    ( 'Wallner et al. 2019, activation and AMS', 8.31, 0.52, 'ams', True ),
    ( 'Marin-Lambarri et al. 2020, activation and AMS', 9.7, 0.53, 'ams',
      True ) ]

def mean( idx ):
    v = np.array( [ data[i][1] for i in idx ] )
    w = np.array( [ data[i][2] for i in idx ] )**-2
    m = ( v * w ).sum() / w.sum()
    return m, w.sum()**-0.5, ( ( v - m )**2 * w ).sum(), len( v ) - 1

spec = [ i for i, d in enumerate( data ) if d[4] and d[3] != 'pgr' ]
for lbl, idx in [ ( '1986, 2016, 2019', [ 7, 9, 10 ] ),
                  ( '1986 (80.0 mb), 2016, 2019', [ 8, 9, 10 ] ),
                  ( '1986, 2016, 2019, 2020', [ 7, 9, 10, 11 ] ),
                  ( '1986 (80.0 mb), 2016, 2019, 2020', [ 8, 9, 10, 11 ] ),
                  ( 'element-specific without 2020', spec[:-1] ),
                  ( 'element-specific', spec ),
                  ( 'all', [ i for i in range( len( data ) ) if i != 8 ] ) ]:
    m, e, chi2, ndf = mean( idx )
    print( f'{lbl}: {m:.2f}({round(100*e)}) mb, chi2 {chi2:.1f} for {ndf}' )

col = { 'pg' : '#257de0', 'pgr' : '#84b9f3', 'ams' : '#f47230',
        'act' : '#00b894', 'bulk' : '#666666' }
f, a = plt.subplots( figsize = ( 8.5, 5.2 ) )
y = np.arange( len( data ) )[::-1]
for yi, ( _lbl, v, e, kind, spec ) in zip( y, data, strict = True ):
    a.errorbar( v, yi, xerr = e, fmt = 'o' if spec else 's', color = col[kind],
                ms = 6, capsize = 3, mfc = col[kind] if spec else 'white' )
a.set_yticks( y, [ d[0] for d in data ] )
a.axvspan( 6.8, 8.4, color = '#cccccc', alpha = 0.35, lw = 0 )
a.axvline( 7.6, color = '#191919', lw = 1, ls = '--' )
a.axvspan( 8.15, 8.45, color = '#257de0', alpha = 0.18, lw = 0 )
a.axvline( 8.3, color = '#257de0', lw = 1.2 )
top = len( data ) - 0.3
a.text( 7.5, top, 'Sears 1992: 7.6(8)', ha = 'right', va = 'bottom' )
a.text( 8.5, top, '8.3(2): weighted mean of Conneely 1986,\n'
        'Firestone 2016 and Wallner 2019', ha = 'left', va = 'bottom',
        color = '#1757ac' )
a.set_xlabel( '9Be thermal (2200 m/s) capture cross section (mb)' )
a.set_xlim( 4.5, 11.5 )
a.set_ylim( -0.7, len( data ) + 1.2 )
a.set_title( 'Filled: element-specific methods,'
             ' open: absorption of the whole sample' )
a.grid( axis = 'x', alpha = 0.3 )
f.tight_layout()
f.savefig( here / 'capture.svg', metadata = { 'Date' : None } )
