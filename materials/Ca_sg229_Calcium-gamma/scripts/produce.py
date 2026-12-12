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



# Writes results/Ca_sg229_Calcium-gamma.ncmat: the cell of Bernstein and
# Smith (1959, COD 9011034) at 740K, and the Debye temperature of the file
# in NCrystal 4.4.6 (from Peng et al. 1996).

import NCrystal as NC

from ncdataprep import matutils

fn = 'Ca_sg229_Calcium-gamma.ncmat'
a = 4.480

header = """
Calcium (beta-Ca, called gamma-Ca in older literature, bcc, cubic,
SG-229 / Im-3m)

Under usual conditions this phase exists from 716 to 1115K. Use it at
these temperatures (e.g. temp=800K), not at the default of 293.15K.

Structure converted from:

   "Coefficients of thermal expansion for face-centered cubic and
    body-centered cubic calcium"
   Bernstein, B. T. and Smith, J. F. [Acta Crystallographica 12, 1959]
   DOI: https://dx.doi.org/10.1107/S0365110X59001268
   Crystallography Open Database entry 9011034
   https://www.crystallography.net/cod/9011034.html

That entry has a=4.480Aa at 467C (740K). NCrystal does not model thermal
expansion: at 888K the cell is 0.2% larger (entry 9012732 below).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012732.html
   https://www.materialsproject.org/materials/mp-21

The Debye temperature of 180.7K is derived from the Debye-Waller factor
of bcc Ca at 293K tabulated in the supplement of [1] (the values in the
paper up to 280K give the same), calculated there from a phonon density
of states of bcc Ca compiled in [2]. The measured entropies of beta-Ca
[3] correspond to Debye temperatures of 183K at 716K, 180K at 800K and
169K at 1100K (where the mean squared displacement is then about 15%
larger than with 180.7K).

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, "Debye-Waller
      factors and absorptive scattering factors of elemental crystals",
      Acta Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X
 [2]: V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
      crystals", Acta Cryst. A47 (1991) 441,
      https://doi.org/10.1107/S0108767391002970
 [3]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IIA elements", J. Phys. Chem. Ref. Data 22
      (1993) 1, https://doi.org/10.1063/1.555935
"""

def main():
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *header.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Ca', 0, 0, 0 ) ] )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    comp.set_dyninfo_debyetemp( 'Ca', old.dyninfos[0].debyeTemperature() )
    matutils.write_ncmat( comp, fn )

if __name__ == '__main__':
    main()
