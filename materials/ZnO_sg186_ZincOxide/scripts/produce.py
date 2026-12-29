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


# Writes ZnO_sg186_ZincOxide.ncmat: structure of Kihara and Donnay (1985) at
# 293K (COD 9004178) instead of the one at 473K of the same paper (COD
# 9004179), VDOS curves of the earlier file, no uij (both sites nearly
# isotropic in phonondb, scripts/phonons.py). Also
# output/ZnO_sg186_ZincOxide_phonondb.ncmat with the VDOS curves of the later
# phonondb entry instead, a candidate shown on the validation page.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'ZnO_sg186_ZincOxide.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
a, c = 3.2494, 5.2038

header = """
Zinc oxide (ZnO, zincite, hexagonal, SG-186 / P6_3mc)

Under usual conditions this phase exists from 0 to 2242K.

Structure converted from:

   "Anharmonic thermal vibrations in ZnO"
   Kihara, K. and Donnay, G. [Canadian Mineralogist 23, 1985]
   Crystallography Open Database entry 9004178
   https://www.crystallography.net/cod/9004178.html

That entry is the structure at 293K (model 2-c), entry 9004179 that at
473K of the same paper.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/2300112.html
   https://www.crystallography.net/cod/2300450.html
   https://www.crystallography.net/cod/9004179.html
   https://www.materialsproject.org/materials/mp-2133

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for ZnO (mp-2133) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/b6e707f8-ae4c-4315-a365-12c1de2a7a9e
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The displacements of both sites are nearly isotropic (largest and smallest
msd differ by 2% for Zn and 1% for O in the later version of phonondb
[2]), so they have no uij.
"""

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the reference to OCLIMAX):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-2133 (with Born charges) in the later version of
phonondb [2], made at its relaxed cell (a={a}, c={c}Aa).
"""

def phonondb_header():
    cell = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['cell']
    start = header.index( 'The VDOS curves were calculated' )
    refs = header.index( 'References:' )
    oclimax = header.index( ' [3]:' )
    end = header.index( '\n\n', oclimax )
    vdos = vdos_phonondb.lstrip( '\n' ).format( a = cell[0][0],
                                                c = cell[2][2] )
    return ( header[:start] + vdos + '\n'
             + header[refs:oclimax].rstrip( '\n' ) + header[end:] )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 120,
                     spacegroup = 186 )
    comp.set_atomsites( [ ( 'Zn', 1 / 3, 2 / 3, 0 ),
                          ( 'O', 1 / 3, 2 / 3, 0.3821 ) ] )
    return comp

def main():
    comp = composer( header )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( phonondb_header() )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    for col, el in ( ( 1, 'O' ), ( 2, 'Zn' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
