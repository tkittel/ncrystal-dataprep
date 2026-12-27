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

# Total cross section of He_Gas_STP with the scattering lengths of He of
# Sears 1992 and of Haun et al. 2020, against measured totals of He gas
# (EXFOR, in the csv files of this folder). Writes totals.svg next to this
# script.

import pathlib

import matplotlib
import NCrystal as NC
import numpy as np

matplotlib.use( 'Agg' )
import matplotlib.pyplot as plt

plt.rcParams.update( { 'svg.fonttype' : 'none', 'svg.hashsalt' : 'elements',
                       'axes.unicode_minus' : False, 'font.size' : 9 } )

here = pathlib.Path( __file__ ).parent
mass, absxs = 4.0026018729265, 0.00747
curves = [ ( 'b 3.26548 fm (Sears 1992, from Kaiser 1979)', 3.26548, 'C0-' ),
           ( 'b 3.0982 fm (Haun et al. 2020)', 3.0982, 'C3-' ) ]
sets = [ ( 'exfor_21227002.csv', 'Genin et al. 1963', 'o' ),
         ( 'exfor_10017002.csv', 'Rorer et al. 1969', 's' ) ]

def total( b, ekin ):
    m = NC.load( 'stdlib::He_Gas_STP.ncmat;atomdb='
                 f'He:{mass}u:{b}fm:0b:{absxs}b' )
    return np.array( [ m.scatter.xsect( ekin = e )
                       + m.absorption.xsect( ekin = e ) for e in ekin ] )

E = np.geomspace( 1e-3, 10, 400 )
ref = total( curves[0][1], E )
f, ( a, r ) = plt.subplots( 2, 1, figsize = ( 8, 6.5 ), sharex = True,
                            gridspec_kw = { 'height_ratios' : [ 3, 1.6 ] } )
for lbl, b, st in curves:
    y = total( b, E )
    a.plot( E, y, st, label = lbl )
    r.plot( E, y / ref, st )
for fn, lbl, mk in sets:
    x, s, ds = np.loadtxt( here / fn, delimiter = ',' ).T
    ds = np.nan_to_num( ds )
    a.errorbar( x, s, yerr = ds, fmt = mk, ms = 4, label = lbl )
    t = total( curves[0][1], x )
    r.errorbar( x, s / t, yerr = ds / t, fmt = mk, ms = 4 )
a.set_xscale( 'log' )
a.set_ylim( 0.6, 1.6 )
a.set_ylabel( 'total cross section (barn/atom)' )
a.set_title( 'He_Gas_STP (293 K)' )
a.legend( fontsize = 8 )
r.axhline( 1, color = 'k', lw = 0.5 )
r.set_ylim( 0.8, 1.1 )
r.set_ylabel( 'over b 3.26548 fm' )
r.set_xlabel( 'neutron energy (eV)' )
for ax in ( a, r ):
    ax.grid( alpha = 0.3, which = 'both' )
f.tight_layout()
f.savefig( here / 'totals.svg', metadata = { 'Date' : None } )
