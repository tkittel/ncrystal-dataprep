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


# Writes PbF2-beta_sg225_BetaLeadFlouride.ncmat: fluorite structure with the
# lattice parameter of synthetic beta-PbF2 of Achary and Tyagi (2005, COD
# 9014557) instead of that of the natural fluorocronite of Mills et al.
# (2011, COD 9015789), VDOS curves of the earlier file. Also
# output/PbF2-beta_sg225_BetaLeadFlouride_phonondb.ncmat with the VDOS curves
# of the later phonondb entry instead (scripts/phonons.py), a candidate shown
# on the validation page.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'PbF2-beta_sg225_BetaLeadFlouride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
a = 5.9397

header = """
Beta lead fluoride (beta-PbF2, cubic, SG-225 / Fm-3m)

Under usual conditions this phase is stable from 583K to the melting point
at 1103K. Below, it is metastable: it is formed by heating the orthorhombic
alpha-PbF2 above 583K, and persists on cooling. Above about 700K, the
fluoride ions become mobile (superionic phase), which the VDOS curves do
not describe.

Structure converted from:

   "Synthesis and characterization of mixed fluorides with PbF2 and ScF3"
   Achary, S. N. and Tyagi, A. K. [Powder Diffraction 20, 2005]
   DOI: https://dx.doi.org/10.1154/1.1948391
   Crystallography Open Database entry 9014557
   https://www.crystallography.net/cod/9014557.html

That entry is synthetic beta-PbF2 (a=5.9397Aa). The natural fluorocronite
of Mills et al. (2011, COD 9015789) has a=5.9306Aa. COD 9009027 (Wyckoff
1963) has a=5.92732Aa, apparently a value in kX units (5.9393Aa), and COD
1530196 (Koto et al. 1980) has a=6.002Aa, apparently at high temperature.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9015789.html
   https://www.materialsproject.org/materials/mp-315

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for PbF2 (mp-315) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/acc82c86-f753-41e8-8e9a-628b2f7b91b3
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

Both sites are cubic (Pb m-3m, F -43m), so their displacements are
isotropic (no uij).
"""

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the reference to OCLIMAX):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-315 (with Born charges) in the later version of phonondb
[2], made at its relaxed cell (a={a}Aa).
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
    comp.set_cellsg_cubic( a, spacegroup = 225 )
    comp.set_atomsites( [ ( 'Pb', 0, 0, 0 ), ( 'F', 0.25, 0.25, 0.25 ) ] )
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
    for col, el in ( ( 1, 'F' ), ( 2, 'Pb' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
