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


# Validation file for ncrystal-datalib: the heat capacity of amorphous PVC
# recommended by Gaur et al. 1983 (no measured cross section or spectrum of
# PVC was found, and C and Cl have no VDOS curve, which "vdos" plots need).

import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils

def heat_capacity():
    # Harmonic Cv of the file over the Cp of Gaur et al. 1983 at some
    # temperatures, per C2H3Cl unit.
    T, cp = produce.gaur()
    t = np.array( [ 5.0, 10.0, 20.0, 30.0, 50.0, 100.0, 150.0, 200.0, 298.15,
                    354.0 ] )
    assert np.all( np.isin( t, T ) )
    q = 6 * compare.cv_file( matutils.subdir( 'results' ) / fn, t ) / np.interp(
        t, T, cp )
    print( 'Cv of the file over Cp of Gaur et al.: ' + ', '.join(
        f'{a:g}K {b:.3f}' for a, b in zip( t, q, strict = True ) ) )
    return dict( zip( t.tolist(), q.tolist(), strict = True ) )

def main():
    q = heat_capacity()
    _, d = produce.stiffer()
    dmax = max( np.abs( v ).max() for v in d.values() )
    T, cp = produce.gaur()
    compare.export_literature(
        'gaur1983_pvc', { 'authors' : [ 'U.Gaur', 'B.B.Wunderlich',
                                        'B.Wunderlich' ],
                          'title' : ( 'Heat Capacity and Other Thermodynamic'
                                      ' Properties of Linear Macromolecules.'
                                      ' VII. Other Carbon Backbone Polymers' ),
                          'publication' : ( 'Journal of Physical and Chemical'
                                            ' Reference Data 12 (1983) 29-63' ),
                          'year' : 1983, 'doi' : '10.1063/1.555677' },
        'Heat capacity of amorphous poly(vinyl chloride) per mol of C2H3Cl,'
        ' recommended in Table 31 of the publication from the adiabatic'
        ' calorimetry of Chang (1977) on an annealed sample (sample 119),'
        ' extrapolated from 340 K to the glass transition at 354 K: the rows'
        ' of the glass, 5 to 354 K (the row at 310 K is printed with a line'
        ' through it, its value is consistent with the rows around it).',
        'heat_capacity', [ { 'temperatures_K' : [ float( x ) for x in T ],
                             'cp_J_per_K_mol' : [ float( x )
                                                  for x in cp ] } ] )
    compare.export_validation( fn, f"""\
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Heat capacity of amorphous PVC recommended by Gaur, Wunderlich \
and Wunderlich 1983 from adiabatic calorimetry (Chang 1977), up to the \
glass transition at 354 K. The harmonic heat capacity of {fn} is \
{q[100.0]:.2f}, {q[200.0]:.2f} and {q[298.15]:.2f} times it at 100, 200 and \
298 K: carbon and chlorine have a Debye temperature of 400 K, too soft. \
This hardly changes the cross section (by at most {100 * dmax:.2f}% above 1 \
meV for Debye temperatures of 800 K for carbon and 400 to 600 K for \
chlorine). Below 50 K the file has too few low energy modes: its heat \
capacity is {q[5.0]:.2f} of the measured one at 5 K, {q[10.0]:.2f} at 10 K \
and {q[20.0]:.2f} at 20 K. No measured total cross section, inelastic \
spectrum or displacement of PVC was found (EXFOR and literature searched)."
xmin = 5
xmax = 354

[[plot.data]]
literature = "gaur1983_pvc"
divide_by = 6
gamma = [0, 0]
""" )

if __name__ == '__main__':
    main()
