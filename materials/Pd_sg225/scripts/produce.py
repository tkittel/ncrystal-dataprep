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



# Writes Pd_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008478, and the VDOS
# taken from Fig. 4 of the chapter Pd of Landolt-Boernstein III/13a).

from ncdataprep import matutils

fn = 'Pd_sg225.ncmat'

header = """
Palladium (Pd, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1828K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008478
   https://www.crystallography.net/cod/9008478.html

That entry (also AMCSD 0011155) has a=3.8898Aa. Entry 9012962 (Owen and
Yates 1933) has 3.8824kX (3.8902Aa) at 18C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9009820.html
   https://www.crystallography.net/cod/9012962.html
   https://www.materialsproject.org/materials/mp-2

The VDOS curve is the 296K curve of Fig. 4 (2.73 to 6.96THz) of:

   "Pd", H. R. Schober and P. H. Dederichs, Landolt-Boernstein - Group III
   Condensed Matter, Volume 13A (1981) 112
   DOI: https://dx.doi.org/10.1007/10201666_32

calculated from the force constants fitted to the phonons measured at 296K
by A. P. Miiller and B. N. Brockhouse, Can. J. Phys. 49 (1971) 704. The
same chapter has curves at 120 and 853K. NCrystal extends it below 2.73THz
as E^2 (11% of the modes), as the values of Table 4 of the chapter also
follow. Its mean squared displacement at 293K, 0.0055Aa^2, is 3% below the
0.0057(8)Aa^2 measured by diffraction (B=0.45(6)Aa^2 [1]). Its Debye
temperature at 0K, 272K, matches the 274.5(2.5)K selected from heat
capacities [2]. Against the evaluated heat capacity of [3] less the
electronic part (gamma=9.40mJ/(K^2 mol) [2]) its heat capacity is 2 to 6%
below from 5 to 20K, within 2.3% from 20 to 60K and 1.5 to 3.4% above from
60 to 298K, where the electronic part need not be gamma T.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

Scattering lengths are taken as constant and absorption as 1/v, so the
resonance near 2.9eV is missing (measured total cross sections up to 2.8
times higher there).

References:
 [1]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [2]: G. T. Furukawa, M. L. Reilly and J. S. Gallagher, J. Phys. Chem.
      Ref. Data 3 (1974) 163, https://doi.org/10.1063/1.3253137
 [3]: J. W. Arblaster, Johnson Matthey Technol. Rev. 62 (2018) 48,
      https://doi.org/10.1595/205651318X696648
"""

def main():
    # Only the header changes: the data lines stay as in the file of
    # NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
