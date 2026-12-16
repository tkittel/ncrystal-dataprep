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


# Writes LiF_sg225_LithiumFlouride.ncmat: rock salt structure with the
# lattice parameter of NBS Circular 539 (the earlier a=4.0173Aa is in kX
# units), VDOS curves of the earlier file. Also output/ with the
# VDOS curves of phonondb or of the shell model of Dolling et al. 1968
# (scripts/shellmodel.py) instead, for comparisons only.

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'LiF_sg225_LithiumFlouride.ncmat'
a = 4.0269

header = """
Lithium Fluoride (LiF, griceite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1121K.

Rock salt structure, with the lattice parameter (a=4.0269Aa at 25C) of:

   "Standard X-ray diffraction powder patterns"
   Swanson, H. E. and Tatge, E. [NBS Circular 539, vol. I, 1953]
   DOI: https://dx.doi.org/10.6028/NBS.CIRC.539v1

It agrees with the precision measurements of Straumanis et al. (1939) and
J. Thewlis, Acta Cryst. 8 (1955) 36, a=4.0262Aa at 25C. Crystallography
Open Database entry 9008667 (Wyckoff 1963) has a=4.0173Aa, apparently a
value in kX units (4.0254Aa).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1010990.html
   https://www.materialsproject.org/materials/mp-1138

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for LiF (mp-1138) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/adb93835-7a78-4d2b-9817-ed2efcc0bbb4
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 225 )
    comp.set_atomsites( [ ( 'Li', 0, 0, 0 ), ( 'F', 0, 0, 0.5 ) ] )
    return comp

def main():
    comp = composer( header )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the VDOS curves of phonondb '
                     '(scripts/phonons.py).' )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    for col, el in ( ( 1, 'Li' ), ( 2, 'F' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn, where = 'output' )
    comp = composer( 'As the stdlib file, with the VDOS curves of the shell '
                     'model II of G. Dolling et al., Phys. Rev. 168 (1968) '
                     '970, Table III (scripts/shellmodel.py).' )
    curves = matutils.subdir( 'output' ) / 'vdos_dolling.txt'
    for col, el in ( ( 1, 'Li' ), ( 2, 'F' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn.replace( '.ncmat', '_dolling.ncmat' ),
                          where = 'output' )

if __name__ == '__main__':
    main()
