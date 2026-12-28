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


# Writes results/Fe_sg225_Iron-gamma.ncmat: the header rewritten, the data
# lines as in the file of NCrystal 4.4.6 (cell from the formula of Seki and
# Nagata 2005 at 1300K, and the VDOS curve of Zarestky and Stassis 1987).

from ncdataprep import matutils

fn = 'Fe_sg225_Iron-gamma.ncmat'

header = """
Gamma iron (gamma-Fe, austenite, fcc, cubic, SG-225 / Fm-3m)

In pure iron at atmospheric pressure this phase exists only from 1184 to
1665K [1]. It can exist at lower temperatures in alloys (e.g. austenitic
steels). The cell and the VDOS curve below are those of pure gamma-iron at
high temperature, while NCrystal uses 293.15K unless a temperature is
given: at 293.15K the mean squared displacement is 0.0071Aa^2, at 1300K
0.0304Aa^2. Use e.g. temp=1300K for pure gamma-iron.

The crystal structure (fcc, Fe at (0,0,0)) is well known. The lattice
parameter, a=3.658Aa, is that at 1300K by the formula of:

   "Lattice Constant of Iron and Austenite Including Its Supersaturation
    Phase of Carbon"
   I. Seki and K. Nagata, ISIJ International 45 (2005) 1789
   DOI: https://dx.doi.org/10.2355/isijinternational.45.1789

a=3.5519Aa+8.1593e-5Aa/K*T, fitted from 1183 to 1550K. NCrystal does not
model thermal expansion: the formula gives 3.649Aa at 1184K and 3.688Aa at
1665K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012706.html
   https://www.crystallography.net/cod/9012714.html
   https://www.materialsproject.org/materials/mp-150

(the two COD entries, at 1189 and 1661K, have cells 0.2 to 0.3% smaller,
probably in kX units).

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 2 of:

   "Lattice dynamics of gamma-Fe"
   J. Zarestky and C. Stassis, Physical Review B 35 (1987) 4500
   DOI: https://dx.doi.org/10.1103/PhysRevB.35.4500

It is calculated from force constants fitted to the phonons measured by
inelastic neutron scattering at 1428K (some were also measured at 1227
and 1640K, with no anomaly in their temperature dependence). NCrystal
does not include magnetic scattering by the Fe moments.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: NIST-JANAF Thermochemical Tables, table Fe-005, M. W. Chase, J.
      Phys. Chem. Ref. Data Monograph 9 (1998),
      https://janaf.nist.gov/tables/Fe-005.html
"""

def main():
    # Only the header changes: the data lines stay as in the earlier file.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
