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


# Writes Mg_sg194.ncmat: the header rewritten, the data lines as in the
# file of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008506, with the
# cell of Straumanis 1949 at 25C, and the VDOS curve of Landolt-Boernstein).

from ncdataprep import matutils

fn = 'Mg_sg194.ncmat'

header = """
Magnesium (Mg, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 923K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Hexagonal closest packed, hcp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008506
   https://www.crystallography.net/cod/9008506.html
   (also AMCSD entry 0011183)

Its cell is that measured at 25C by M. E. Straumanis, J. Appl. Phys. 20
(1949) 726, https://doi.org/10.1063/1.1698520 (a=3.20280kX, c=5.19983kX).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012001.html
   https://www.materialsproject.org/materials/mp-153

The VDOS curve at 290K was taken from the Mg section (H. R. Schober and
P. H. Dederichs, pp. 82-86, https://doi.org/10.1007/10201666_26) of:

   Landolt-B"ornstein - Group III Condensed Matter, Volume 13A 1981
   Metals: Phonon States. Electron States and Fermi Surfaces * Phonon
   States of Elements. Electron States and Fermi Surfaces of Alloys
   Editors: K.-H. Hellwege, J. L. Olsen
   https://doi.org/10.1007/b19988

Its mean squared displacement at 300K is 0.0159Aa^2 (B=1.25Aa^2), 2% below
the X-ray value of [1] (B=1.278Aa^2). The value recommended in [2] for 295K
(B=1.42Aa^2) is 15% above the curve. Its heat capacity is within 1% of that
of NIST-JANAF at 100K (with the electronic part removed).

The site (-6m2) allows different displacements in the basal plane and
along c. They are taken as isotropic (no uij): [1] found them equal at
300K, [2] recommends 18% larger along c, and the phonons of the Materials
Project (mp-153) give 5% smaller along c.

References:
 [1]: P. D. Pathak and R. J. Desai, "Thermal properties of some H.C.P.
      metals. II. Debye-Waller factors of zinc, cadmium and magnesium",
      phys. stat. sol. (a) 64 (1981) 741,
      https://doi.org/10.1002/pssa.2210640240
 [2]: N. Gopi Krishna and D. B. Sirdeshmukh, "Compilation of temperature
      factors of hexagonal close packed elements", Acta Cryst. A54 (1998)
      513, https://doi.org/10.1107/S0108767398004176
"""

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
