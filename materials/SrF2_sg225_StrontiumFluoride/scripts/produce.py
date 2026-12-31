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



# Writes SrF2_sg225_StrontiumFluoride.ncmat: the header rewritten, the data
# lines as in the earlier file (fluorite structure of Wyckoff 1963, COD
# 9009043, with the lattice parameter of NBS Circular 539 at 26C). Also
# output/SrF2_sg225_StrontiumFluoride_phonondb.ncmat with the VDOS curves of
# the later phonondb entry instead (scripts/phonons.py), a candidate shown on
# the validation page.

import lzma

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'SrF2_sg225_StrontiumFluoride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
a = 5.7996

header = """
Strontium fluoride (SrF2, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1750K. From about 1400K
the F ions become mobile (superionic transition, complete near 1480K), which
this file does not describe.

Structure converted from:

   "Second edition. Interscience Publishers, New York, Fluorite structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9009043
   https://www.crystallography.net/cod/9009043.html

Its lattice parameter is that of the NBS powder pattern (a=5.7996Aa at
26C, H. E. Swanson et al., NBS Circular 539, vol. V, 1955).

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-981

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.
They are too soft at low energies: their harmonic heat capacity is within
2% of that measured from 2 to 12K [4], but 4 to 14% above it from 14 to
40K. Their Debye temperature at 0K is 379K, measured 381.7K [4].

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for SrF2 (mp-981) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/6b298c45-92b2-43ae-9ed0-b9cbb3dd23ae
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: COLLOCOTT

Both sites are cubic (m-3m and -43m), so their displacements are isotropic
(no uij).
"""

collocott = """Collocott, S. J. and Collins, J. G., "Low-temperature heat
      capacity of alkaline-earth fluorides: SrF2, BaF2", J. Phys. C: Solid
      State Phys. 16 (1983) 6179,
      https://doi.org/10.1088/0022-3719/16/32/010"""
header = header.replace( 'COLLOCOTT', collocott )

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the references to OCLIMAX and Collocott and
# Collins, which becomes [3]):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-981 (with Born charges) in the later version of phonondb
[2], made at its relaxed cell (a={a:g}Aa). They are too soft at low
energies: their harmonic heat capacity is 9 to 11% above that measured
from 2 to 25K [3], and their Debye temperature at 0K is 370K, measured
381.7K [3].
"""

def cell_phonondb():
    # The lattice parameter (Aa) of the cubic cell of phonondb.
    lines = lzma.decompress( ( matutils.subdir( 'input' )
                               / 'phonondb_mp-981_phonopy_params.yaml.xz' )
                             .read_bytes() ).decode().splitlines()
    i = lines.index( 'unit_cell:' )
    return float( lines[i + 2].split( '[' )[1].split( ',' )[0] )

def phonondb_header():
    start = header.index( 'The VDOS curves were calculated' )
    refs = header.index( 'References:' )
    oclimax = header.index( ' [3]:' )
    end = header.index( '\n\n', oclimax )
    vdos = vdos_phonondb.lstrip( '\n' ).format( a = cell_phonondb() )
    return ( header[:start] + vdos + '\n'
             + header[refs:oclimax] + ' [3]: ' + collocott + header[end:] )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 225 )
    comp.set_atomsites( [ ( 'Sr', 0, 0, 0 ), ( 'F', 0.25, 0.25, 0.25 ) ] )
    return comp

def main():
    # Only the header changes: the data lines stay as in the earlier file.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    comp = composer( phonondb_header() )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Sr', 'F' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
