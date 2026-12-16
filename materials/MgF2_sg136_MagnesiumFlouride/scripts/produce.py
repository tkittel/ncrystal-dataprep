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


# Writes MgF2_sg136_MagnesiumFlouride.ncmat: structure of Baur and Khan
# (1971, COD 9007534) with c=3.0519 instead of its 3.0159 (a misprint),
# VDOS curves of the earlier file, and shapes of the displacements (uij)
# from phonondb (scripts/phonons.py). Also output/ with the VDOS curves of
# phonondb instead, for comparisons only.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'MgF2_sg136_MagnesiumFlouride.ncmat'
a, c = 4.6213, 3.0519

header = """
Magnesium Fluoride (MgF2, sellaite, tetragonal, SG-136 / P4_2/mnm)

Under usual conditions this phase exists from 0 to 1536K.

Structure converted from:

   "Rutile-type compounds. IV. SiO2, GeO2 and a comparison with other
    rutile-type structures"
   Baur, W. H. and Khan, A. A. [Acta Crystallographica B 27, 1971]
   DOI: https://dx.doi.org/10.1107/S0567740871005466
   Crystallography Open Database entry 9007534
   https://www.crystallography.net/cod/9007534.html

The paper (Table 1) and that entry have c=3.0159Aa, a misprint: c=3.0519Aa
is used, as in Table 5 of the paper and in W. H. Baur, Acta Cryst. B 32
(1976) 2200. COD 9007434 and 9009075 (c=3.052Aa) and the NBS powder pattern
(a=4.623Aa, c=3.052Aa at 27C, H. E. Swanson et al., NBS Circular 539, vol.
IV, 1955) agree with it.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9007434.html
   https://www.crystallography.net/cod/9009075.html
   https://www.crystallography.net/cod/1526229.html
   https://www.materialsproject.org/materials/mp-1249

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for MgF2 (mp-1249) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/1c3552f6-be5d-42a4-a73d-ee485ca5ddc5
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-1249 in the
later version of phonondb [2]. They agree with the shapes measured by
neutron diffraction (G. Vidal-Valat et al., Acta Cryst. B 35 (1979) 1584,
as quoted in J. P. Vidal et al., Acta Cryst. A 37 (1981) 826). Only the
shapes are used, the magnitudes of the displacements follow from the VDOS
curves.
"""

def uij( site ):
    return [ float( f'{x:.4g}' ) + 0.0 for x in site['uij'] ]

def composer( text ):
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 136 )
    comp.set_atomsites( [ ( 'Mg', 0, 0, 0, uij( ph['Mg'] ) ),
                          ( 'F', 0.3028, 0.3028, 0, uij( ph['F'] ) ) ] )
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
    for col, el in ( ( 1, 'F' ), ( 2, 'Mg' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
