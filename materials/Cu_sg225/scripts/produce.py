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



# Writes Cu_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008468, and the VDOS
# digitised from Fig. 4 of Nicklow et al. 1967).

from ncdataprep import matutils

fn = 'Cu_sg225.ncmat'

header = """
Copper (Cu, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1358K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008468
   https://www.crystallography.net/cod/9008468.html

That entry (also AMCSD 0011145) has a=3.61496Aa. Entry 9013014 (Suh et al.
1988) has 3.613Aa at 293K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/5000216.html
   https://www.crystallography.net/cod/9013014.html
   https://www.materialsproject.org/materials/mp-30

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 4 (the 298K curve) of:

   "Phonon Frequencies in Copper at 49 and 298K"
   R. M. Nicklow, G. Gilat, H. G. Smith, L. J. Raubenheimer and M. K.
   Wilkinson, Phys. Rev. 164 (1967) 922
   https://doi.org/10.1103/PhysRev.164.922

a calculation with the force constants (sixth neighbour axially symmetric
model) fitted to the phonons measured at 298K. Its mean squared
displacement at 293K, 0.0069Aa^2, is 5% below the 0.0072(1)Aa^2 measured by
diffraction (B=0.57(1)Aa^2 [1]). The entropy of NIST-JANAF at 298K (table
Cu-001, less the electronic part) implies phonon energies within 0.2% of it.
The phonons are about 1% too soft when cold: from 2 to 60K the harmonic
heat capacity of the curve is 2.6 to 4.3% above the measured one [2] and
the copper reference equation [3] (less the electronic part). The entropy
measured at 298K [2] implies phonon energies within 0.1% of it.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [2]: R. Stevens and J. Boerio-Goates, "Heat capacity of copper on the
      ITS-90 temperature scale using adiabatic calorimetry", J. Chem.
      Thermodyn. 36 (2004) 857, https://doi.org/10.1016/j.jct.2004.06.008
 [3]: G. K. White and S. J. Collocott, "Heat capacity of reference
      materials: Cu and W", J. Phys. Chem. Ref. Data 13 (1984) 1251,
      https://doi.org/10.1063/1.555728
"""

def main():
    # Only the header changes: the data lines stay as in the file of
    # NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
