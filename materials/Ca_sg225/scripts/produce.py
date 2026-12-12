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



# Writes results/Ca_sg225.ncmat: the room temperature cell of Bernstein and
# Smith (1959, COD 9011033), and the VDOS curve of the file in NCrystal
# 4.4.6 (Stassis et al. 1983).

import NCrystal as NC

from ncdataprep import matutils

fn = 'Ca_sg225.ncmat'
a = 5.5884

header = """
Calcium (alpha-Ca, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 716K.

Structure converted from:

   "Coefficients of thermal expansion for face-centered cubic and
    body-centered cubic calcium"
   Bernstein, B. T. and Smith, J. F. [Acta Crystallographica 12, 1959]
   DOI: https://dx.doi.org/10.1107/S0365110X59001268
   Crystallography Open Database entry 9011033
   https://www.crystallography.net/cod/9011033.html

That entry has a=5.5884Aa at 26C, the value at 298K adopted in [1].

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008464.html
   https://www.crystallography.net/cod/9012731.html
   https://www.materialsproject.org/materials/mp-45

The VDOS curve at 295K was taken from:

   "Lattice dynamics of fcc Ca"
   Stassis, C., Zaretsky, J., Misemer, D. K., Skriver, H. L., Harmon,
   B. N. and Nicklow, R. M. [Physical Review B 27, 1983]
   DOI: https://dx.doi.org/10.1103/PhysRevB.27.3303

Its mean squared displacement at 280K is within 1% of the value
tabulated in [2]. Up to 500K the measured entropies [1] imply phonon
energies within 3% of those of the curve. At 716K they are about 8% lower
(anharmonicity and thermal expansion), and the mean squared displacement
about 17% larger than from this curve. The curve starts at 7.3meV, below
which NCrystal extends it as E^2.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IIA elements", J. Phys. Chem. Ref. Data 22
      (1993) 1, https://doi.org/10.1063/1.555935
 [2]: L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, "Debye-Waller
      factors and absorptive scattering factors of elemental crystals",
      Acta Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X
"""

def main():
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *header.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 225 )
    comp.set_atomsites( [ ( 'Ca', 0, 0, 0 ) ] )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp.set_dyninfo_vdos( 'Ca', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )

if __name__ == '__main__':
    main()
