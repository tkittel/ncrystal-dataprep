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

# Writes SiC-beta_sg216_BetaSiliconCarbide.ncmat: zincblende structure with
# the room temperature lattice parameter of Sultan et al. (2022) and Taylor
# and Jones (1960), VDOS curves of the file in NCrystal 4.4.6. Also
# output/SiC-beta_sg216_BetaSiliconCarbide_phonondb.ncmat with the VDOS
# curves of the later phonondb entry instead, a candidate shown on the
# validation page.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'SiC-beta_sg216_BetaSiliconCarbide.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
a = 4.3596

header = """
Beta silicon carbide (beta-SiC, 3C-SiC, moissanite, cubic, SG-216 / F-43m)

Under usual conditions this phase exists from 0 to 1973K.

Zincblende structure, with the lattice parameter (a=4.3596Aa at 25C) of:

   "Thermal Expansion of 3C-SiC Obtained from In-Situ X-ray Diffraction at
    High Temperature and First-Principal Calculations"
   Sultan, N. M. et al. [Materials 15, 2022]
   DOI: https://dx.doi.org/10.3390/ma15186229

That paper has a=4.35962Aa at 25C (Table 2). It agrees with a=4.3596Aa at
297K of A. Taylor and R. M. Jones (1960). The entries of the
Crystallography Open Database are older and less precise measurements:
a=4.348(5) (Braekken 1930, probably in kX units, 1kX=1.00202Aa) and 4.358
(Burdick and Owen 1918).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1010995.html
   https://www.crystallography.net/cod/1011031.html
   https://www.crystallography.net/cod/9008856.html
   https://www.materialsproject.org/materials/mp-8062

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
agree with the current phonondb [2]: mean squared displacements at 293K
within 6%, mean phonon energies within 1%. Both are too soft at low
energies: their harmonic heat capacity is above the measured Cp of beta-SiC
(NIST-JANAF table C-101) by 11% (8% for the current phonondb) at 100K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for SiC (mp-8062) of its version of 2015-11-24. A later version is
      at:
    https://mdr.nims.go.jp/datasets/0c24827c-bfb1-4e50-8312-c054ec2069cb
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

Both sites are cubic (-43m), so their displacements are isotropic (no
uij).
"""

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the reference to OCLIMAX):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-8062 (with Born charges) in the later version of phonondb
[2], made at its relaxed cell (a={a}Aa). They are too soft at low
energies: their harmonic heat capacity is above the measured Cp of beta-SiC
(NIST-JANAF table C-101) by 8% at 100K.
"""

def phonondb_header():
    cell = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['cell']
    start = header.index( 'The VDOS curves were calculated' )
    refs = header.index( 'References:' )
    oclimax = header.index( ' [3]:' )
    end = header.index( '\n\n', oclimax )
    vdos = vdos_phonondb.lstrip( '\n' ).format( a = cell[0][0] )
    return ( header[:start] + vdos + '\n'
             + header[refs:oclimax].rstrip( '\n' ) + header[end:] )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 216 )
    comp.set_atomsites( [ ( 'Si', 0, 0, 0 ), ( 'C', 0.25, 0.25, 0.25 ) ] )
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
    for col, el in ( ( 1, 'C' ), ( 2, 'Si' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
