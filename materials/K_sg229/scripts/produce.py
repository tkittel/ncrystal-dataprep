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


# Writes results/K_sg229.ncmat: the room temperature cell of Liu (1986,
# COD 9011970) instead of the 78K one, and the VDOS curve of the file in
# NCrystal 4.4.6 (Landolt-Boernstein).

import NCrystal as NC

from ncdataprep import matutils

fn = 'K_sg229.ncmat'
a = 5.328

header = """
Potassium (K, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 337K.

Structure converted from:

   "Compression and polymorphism of potassium to 400 kbar"
   Liu, L. [Journal of Physics and Chemistry of Solids 47, 1986]
   DOI: https://dx.doi.org/10.1016/0022-3697(86)90073-9
   Crystallography Open Database entry 9011970
   https://www.crystallography.net/cod/9011970.html

That entry has a=5.328Aa at zero pressure and room temperature, in
agreement with the a=5.3298Aa at 298K adopted in [1]. NCrystal does not
model thermal expansion: at 78K the cell is 1.5% smaller (a=5.247Aa,
Barrett 1956, entry 9011007 below).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011007.html
   https://www.materialsproject.org/materials/mp-58

The VDOS curve was taken from:

   Landolt-Boernstein - Group III Condensed Matter, Volume 13A (1981)
   Metals: Phonon States of Elements. Electron States and Fermi Surfaces
   of Alloys. Editors: K.-H. Hellwege, J. L. Olsen
   DOI: https://dx.doi.org/10.1007/b19988

It reproduces the measured heat capacities and entropies of [1] at low
temperatures. Their entropies show that at room temperature the phonon
energies are about 11% lower (anharmonicity and thermal expansion), and
the mean squared displacement about 24% larger than from this curve.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

Reference:
 [1]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IA elements", J. Phys. Chem. Ref. Data 23
      (1994) 385, https://doi.org/10.1063/1.555945
"""

def main():
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *header.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'K', 0, 0, 0 ) ] )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp.set_dyninfo_vdos( 'K', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )

if __name__ == '__main__':
    main()
