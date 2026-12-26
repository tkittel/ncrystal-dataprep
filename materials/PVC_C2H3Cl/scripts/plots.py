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
# at three temperatures (no measured cross section or spectrum of PVC was
# found, and C and Cl have no VDOS curve, which "vdos" plots need).

import produce
from produce import fn

from ncdataprep import compare

def main():
    _, cv, cp, _ = produce.text()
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
        ' calorimetry of Chang (1977, 0.1%) on largely amorphous samples:'
        ' the values at 100, 200 and 298.15 K only.',
        'heat_capacity', [ { 'temperatures_K' : [ 100.0, 200.0, 298.15 ],
                             'cp_J_per_K_mol' : [ float( x )
                                                  for x in cp ] } ] )
    r = cv / cp
    compare.export_validation( fn, f"""\
# Validation of {fn} against the heat capacity of amorphous PVC. No
# measured total cross section, inelastic spectrum or displacement of PVC
# was found (EXFOR and literature searched).

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Heat capacity of amorphous PVC recommended by Gaur, Wunderlich \
and Wunderlich 1983 from adiabatic calorimetry, at three temperatures. The \
harmonic heat capacity of {fn} is {r[0]:.2f}, {r[1]:.2f} and {r[2]:.2f} \
times these values at 100, 200 and 298 K: carbon and chlorine are Debye \
solids with a Debye temperature of 400 K, too soft. This hardly changes the \
cross section (by at most 0.45% above 1 meV for Debye temperatures of 800 \
K for carbon and 400 to 600 K for chlorine)."
xmin = 10
xmax = 300

[[plot.data]]
literature = "gaur1983_pvc"
divide_by = 6
gamma = [0, 0]
""" )

if __name__ == '__main__':
    main()
