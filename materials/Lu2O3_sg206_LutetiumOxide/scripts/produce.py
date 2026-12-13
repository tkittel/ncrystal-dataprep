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


# Writes Lu2O3_sg206_LutetiumOxide.ncmat: the cell of Zeler et al. (2014,
# 298K) with the positions of mp-1427 (DFT), VDOS curves of the earlier
# file, and shapes of the displacements (uij) from phonondb
# (scripts/phonons.py). Also output/ with the VDOS curves of phonondb
# instead, for comparisons only.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Lu2O3_sg206_LutetiumOxide.ncmat'
a, x = 10.393, -0.0333
o = ( 0.3916, 0.1524, 0.3798 )

header = """
Lutetium Oxide (Lu2O3, lutetia, C-type, cubic, SG-206 / Ia-3)

Under usual conditions this phase exists from 0 to 2762K.

Lattice parameter (a=10.393Aa at 298K) of:

   "Flux-Aided Synthesis of Lu2O3 and Lu2O3:Eu - Single Crystal Structure,
    Morphology Control and Radioluminescence Efficiency"
   Zeler, J., Jerzykiewicz, L. and Zych, E. [Materials 7, 2014]
   DOI: https://dx.doi.org/10.3390/ma7107059

with the atomic positions of the DFT calculation of the Materials Project:

   https://www.materialsproject.org/materials/mp-1427

These reproduce the Lu-O distances of that study within 0.006Aa.
Crystallography Open Database entry 1548517 (Pavlik et al. 2017) has
a=10.4786Aa at 1123K.

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Lu2O3 (mp-1427) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/11b3d71d-b553-461d-89de-b3c05486374d
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-1427 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.

NCrystal models absorption as 1/v, which fails for Lu above about 0.02eV:
the resonance of Lu-176 at 0.14eV raises the measured total cross section
of Lu from about 80 barn at 0.03eV to 355 barn at 0.144eV, where the 1/v
absorption is 31 barn.
"""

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
    comp.set_atomsites( [ ( 'Lu', 0.25, 0.25, 0.25, uij( ph['Lu8b'] ) ),
                          ( 'Lu', x, 0, 0.25, uij( ph['Lu24d'] ) ),
                          ( 'O', *o, uij( ph['O48e'] ) ) ] )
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
    for el in ( 'Lu', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
