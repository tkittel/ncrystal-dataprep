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



# Writes MgAl2O4_sg227_MAS.ncmat: structure of Ishii et al. (1982, COD
# 9005767) with its representative positions, VDOS curves of the earlier
# file, and shapes of the displacements (uij) of Al and O from phonondb
# (scripts/phonons.py). Also output/MgAl2O4_sg227_MAS_phonondb.ncmat with
# the VDOS curves of the later phonondb entry instead, a candidate shown on
# the validation page.

import json

import NCrystal as NC
from phonons import a, sites

from ncdataprep import matutils, phonons

fn = 'MgAl2O4_sg227_MAS.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )

header = """
Magnesium aluminate spinel (MgAl2O4, MAS, cubic, SG-227 / Fd-3m)

Under usual conditions this phase exists from 0 to 2408K.

Structure converted from:

   "Structure and lattice vibrations of Mg-Al spinel solid solution"
   Ishii, M., Hiraishi, J. and Yamanaka, T. [Physics and Chemistry of
   Minerals 8, 1982]
   DOI: https://dx.doi.org/10.1007/BF00309015
   Crystallography Open Database entry 9005767
   https://www.crystallography.net/cod/9005767.html

That entry is the stoichiometric sample (MgO.Al2O3) of the study, with Mg
on the tetrahedral and Al on the octahedral sites (normal spinel). Spinel
crystals usually have some Mg and Al exchanged (inversion), which is not
included here. COD 9007115 and 9001364 (inversion 0.24 and 0.32) have the
same cell and O position, but Bragg cross sections 2-3% different.

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-3536

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for MgAl2O4 (mp-3536) of its version of 2018-04-17. A later version
      is at:
    https://mdr.nims.go.jp/datasets/3ea18722-a4c2-4189-a560-cef0d58f4d0f
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shapes of the anisotropic displacements (uij) of Al and O were
calculated with Phonopy for 293K, from the PBEsol phonon calculation of
mp-3536 in the later version of phonondb [2]. Only the shapes are used,
the magnitudes of the displacements follow from the VDOS curves. The Mg
site is cubic (-43m), so its displacements are isotropic (no uij).
"""

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the reference to OCLIMAX):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-3536 (without Born charges) in the later version of
phonondb [2], made at its relaxed cell.
"""

def phonondb_header():
    start = header.index( 'The VDOS curves were calculated' )
    refs = header.index( 'References:' )
    oclimax = header.index( ' [3]:' )
    end = header.index( '\n\n', oclimax )
    return ( header[:start] + vdos_phonondb.lstrip( '\n' ) + '\n'
             + header[refs:oclimax].rstrip( '\n' ) + header[end:] )

def uij( site ):
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl, *p, *( [ uij( ph[lbl] ) ] if with_uij and lbl != 'Mg'
                           else [] ) )
             for lbl, p in sites.items() ]

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = '227:1' )
    comp.set_atomsites( site_list() )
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
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Mg', 'Al', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
