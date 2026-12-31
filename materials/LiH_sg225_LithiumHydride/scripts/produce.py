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


# Writes LiH_sg225_LithiumHydride.ncmat: rock salt structure with the room
# temperature lattice parameter of LiH (the earlier a=4.0735Aa is that of
# LiD), VDOS curves of the earlier file. Also in output/, candidates shown on
# the validation page: LiH_sg225_LithiumHydride_phonondb.ncmat with the VDOS
# curves of the later phonondb entry instead, and
# LiH_sg225_LithiumHydride_shellmodel.ncmat with those of the shell model IV
# of Verble 1967 (scripts/shellmodel.py).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'LiH_sg225_LithiumHydride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_shellmodel = fn.replace( '.ncmat', '_shellmodel.ncmat' )
a = 4.0834

header = """
Lithium hydride (LiH, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 962K.

Rock salt structure, with the room temperature lattice parameter
(a=4.0834Aa) quoted in:

   "Compilation of the properties of lithium hydride"
   Smith, R. L. and Miser, J. W. [NASA Technical Memorandum X-483, 1963]
   https://ntrs.nasa.gov/citations/19720066808

It agrees with a=4.085(1)Aa of Zintl and Harder (1935) and a=4.0829Aa of
7LiH at 25C (J. L. Anderson et al., J. Phys. Chem. Solids 31 (1970) 613,
https://doi.org/10.1016/0022-3697(70)90195-2). Crystallography
Open Database entry 2102764 (Wu et al. 2007) has the smaller cell of LiD
(a=4.0735Aa), and entry 9008668 (Wyckoff 1963) has a=4.0271Aa, which
matches no measurement of LiH.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1010895.html
   https://www.crystallography.net/cod/2102764.html [with D->H]
   https://www.materialsproject.org/materials/mp-23703

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for LiH (mp-23703) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/adb9283f-09c8-4d2a-b40c-1a0a5b5229f1
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the reference to OCLIMAX):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-23703 (with Born charges) in the later version of
phonondb [2], made at its relaxed cell (a={a:g}Aa).
"""

# The VDOS paragraph and references of the variant with the curves of the
# shell model (replacing those of the header):
vdos_shellmodel = """
The VDOS curves were calculated from the shell model IV of Verble[1],
fitted to the phonon frequencies of 7LiD measured by inelastic neutron
scattering at 300K, to its elastic constants C11 and C44 and to its high
frequency dielectric constant, with the same force constants and the
masses of Li and H (harmonic approximation, cell of 7LiD, a=4.0693Aa).

References:
 [1]: Verble, J. L., "Lattice dynamics of lithium hydride", Los Alamos
      Scientific Laboratory report LA-3750 (1967), Table 4,
      https://doi.org/10.2172/4506438
"""

def variant_header( vdos ):
    # The header with the VDOS paragraph (and references) vdos, from the
    # paragraph on the VDOS curves up to the end of the references.
    start = header.index( 'The VDOS curves were calculated' )
    oclimax = header.index( ' [3]:' )
    end = header.index( '\n\n', oclimax )
    return header[:start] + vdos.strip( '\n' ) + header[end:]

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
    comp.set_atomsites( [ ( 'Li', 0, 0, 0 ), ( 'H', 0, 0, 0.5 ) ] )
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
    for col, el in ( ( 1, 'H' ), ( 2, 'Li' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )
    comp = composer( variant_header( vdos_shellmodel ) )
    curves = matutils.subdir( 'output' ) / 'vdos_shellmodel.txt'
    for col, el in ( ( 2, 'H' ), ( 1, 'Li' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn_shellmodel, where = 'output' )

if __name__ == '__main__':
    main()
