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


# Writes results/Rb_sg229.ncmat: the room temperature cell of Kelly and
# Pearson (1955, COD 9012876) instead of the 78K one, and the VDOS curve of
# the file in NCrystal 4.4.6 (Landolt-Boernstein, 120K).

import NCrystal as NC

from ncdataprep import matutils

fn = 'Rb_sg229.ncmat'
a = 5.700

header = """
Rubidium (Rb, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 312K.

Structure converted from:

   "The rubidium transition at ~180 K"
   Kelly, F. M. and Pearson, W. B. [Canadian Journal of Physics 33, 1955]
   DOI: https://dx.doi.org/10.1139/p55-003
   Crystallography Open Database entry 9012876
   https://www.crystallography.net/cod/9012876.html

That entry has a=5.700Aa at 297K (another sample of the same paper:
5.697Aa), in agreement with the a=5.699Aa at 298K adopted in [1].
NCrystal does not model thermal expansion: at 78K the cell is 1.7% smaller
(a=5.605Aa, Barrett 1956, entry 9011009 below).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012879.html
   https://www.crystallography.net/cod/9011009.html

The VDOS curve at 120K was taken from:

   Landolt-Boernstein - Group III Condensed Matter, Volume 13A (1981)
   Metals: Phonon States of Elements. Electron States and Fermi Surfaces
   of Alloys. Editors: K.-H. Hellwege, J. L. Olsen
   DOI: https://dx.doi.org/10.1007/b19988

The measured entropies of [1] show that the phonon energies of this curve
are right near 150K, about 3% too low from 20 to 60K, and about 7% too
high at room temperature (anharmonicity and thermal expansion), where the
mean squared displacement is about 15% larger than from this curve.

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
    comp.set_atomsites( [ ( 'Rb', 0, 0, 0 ) ] )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp.set_dyninfo_vdos( 'Rb', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )

if __name__ == '__main__':
    main()
