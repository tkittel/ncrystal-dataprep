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


# Writes KOH_sg4_PotassiumHydroxide.ncmat: the room temperature cell of
# Ibers et al. (1960) with the positions of mp-626716 (DFT, H ordered), VDOS
# curves of the earlier file, and shapes of the displacements (uij) from
# phonondb (scripts/phonons.py). Also output/ with the VDOS curves of
# phonondb instead, for comparisons only.

import json

import NCrystal as NC
from phonons import cell, sites

from ncdataprep import matutils, phonons

fn = 'KOH_sg4_PotassiumHydroxide.ncmat'

header = """
Potassium Hydroxide (KOH, monoclinic, SG-4 / P2_1)

Under usual conditions this phase exists from 227 to 517K. Below 227K, H
orders antiferroelectrically (P2_1/a, doubled cell), and above 517K KOH is
cubic up to the melting point at 679K.

Lattice parameters (room temperature) of:

   "Structure of Potassium Hydroxide: An X-Ray and Infrared Study"
   Ibers, J. A., Kumamoto, J. and Snyder, R. G. [J. Chem. Phys. 33, 1960]
   DOI: https://dx.doi.org/10.1063/1.1731351

with the atomic positions of the DFT calculation of the Materials Project:

   https://www.materialsproject.org/materials/mp-626716

In this structure the H atoms are ordered along the zigzag chains of O,
as proposed by Ibers et al. Later studies find them disordered at room
temperature, over two positions related by a mirror plane (P2_1/m). This
changes the Bragg cross sections by about 8% on average.

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for KOH (mp-626716) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/15bda656-6f71-49e4-9965-8a5b80497483
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The VDOS curves are of harmonic phonons of the ordered structure. They
reproduce the measured heat capacity within 8% from 50 to 140K, but are
too stiff above, as the motion of H becomes strongly anharmonic (26% less
heat capacity than measured at 298K).

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-626716 in the
later version of phonondb [2] (relative to the lattice vectors of its
cell, with beta=111.05). Only the shapes are used, the magnitudes of the
displacements follow from the VDOS curves.
"""

def uij( site ):
    return [ float( f'{u:.4g}' ) for u in site['uij'] ]

def composer( text ):
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '4:b' )
    comp.set_atomsites( [ ( el, *p, uij( ph[el] ) )
                          for el, p in sites.items() ] )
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
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'K', 'O', 'H' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
