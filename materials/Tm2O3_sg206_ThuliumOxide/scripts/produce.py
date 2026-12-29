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


# Writes Tm2O3_sg206_ThuliumOxide.ncmat: the cell of Blanusa et al. (2000,
# COD 1520870) with the positions of mp-1767 (DFT), VDOS curves of the
# earlier file, and shapes of the displacements (uij) from phonondb
# (scripts/phonons.py). Also output/Tm2O3_sg206_ThuliumOxide_phonondb.ncmat
# with the VDOS curves of the later phonondb entry instead, a candidate shown
# on the validation page.

import json
import lzma
import re

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Tm2O3_sg206_ThuliumOxide.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
phonondb_params = 'phonondb_mp-1767_phonopy_params.yaml.xz'
a, x = 10.4908, -0.0330
o = ( 0.3914, 0.1520, 0.3797 )

header = """
Thulium oxide (Tm2O3, thulia, C-type, cubic, SG-206 / Ia-3)

Under usual conditions this phase exists from 0 to 2657K.

Lattice parameter (a=10.4908Aa) of:

   "An X-ray diffraction and magnetic susceptibility study of TmxY2-xO3"
   Blanusa, J., Mitric, M., Rodic, D., Szytula, A. and Slaski, M.
   [Journal of Magnetism and Magnetic Materials 213, 2000]
   DOI: https://dx.doi.org/10.1016/S0304-8853(99)00797-0
   Crystallography Open Database entry 1520870
   https://www.crystallography.net/cod/1520870.html

with the atomic positions of the DFT calculation of the Materials Project:

   https://www.materialsproject.org/materials/mp-1767

The positions of entry 1520870 put O 0.03Aa closer to Tm on the 8b sites
than in the other C-type oxides. Positions of DFT calculations of the
Materials Project, scaled to the measured cells, agree with the refined
positions of Ho2O3, Y2O3 and Lu2O3 within 0.006Aa in the metal-oxygen
distances.

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Tm2O3 (mp-1767) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/28c01bc3-718c-42a2-ab7a-5a2e7cac943b
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-1767 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.

Paramagnetic scattering by the Tm3+ ions is not included: measured total
cross sections of Tm from a Tm2O3 sample exceed the sum of the 1/v
absorption and free scattering cross sections by about 25 barn at 25meV.
"""

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the reference to OCLIMAX):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-1767 (no Born charges) in the later version of phonondb
[2], made at its relaxed cell (a={a:.4f}Aa).
"""

def phonondb_cell():
    # The lattice parameter (Aa) of the unit cell of the phonondb
    # calculation, from the head of its phonopy file.
    with lzma.open( matutils.subdir( 'input' ) / phonondb_params, 'rt' ) as f:
        head = ''.join( next( f ) for _ in range( 200 ) )
    m = re.search( r'^unit_cell:\n  lattice:\n  - \[\s*([-\d.]+),', head,
                   re.MULTILINE )
    return float( m.group( 1 ) )

def phonondb_header( text ):
    vdos = vdos_phonondb.lstrip( '\n' ).format( a = phonondb_cell() )
    start = text.index( 'The VDOS curves were calculated' )
    refs = text.index( 'References:' )
    oclimax = text.index( ' [3]:' )
    end = text.index( '\n\n', oclimax )
    return ( text[:start] + vdos + '\n'
             + text[refs:oclimax].rstrip( '\n' ) + text[end:] )

def uij( site ):
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def composer( text ):
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 206 )
    comp.set_atomsites( [ ( 'Tm', 0.25, 0.25, 0.25, uij( ph['Tm8b'] ) ),
                          ( 'Tm', x, 0, 0.25, uij( ph['Tm24d'] ) ),
                          ( 'O', *o, uij( ph['O48e'] ) ) ] )
    return comp

def main():
    comp = composer( header )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( phonondb_header( header ) )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Tm', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
