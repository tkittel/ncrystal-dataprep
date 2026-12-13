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


# Writes Y2SiO5_sg15_YSO.ncmat: the cell of Maksimov et al. (1970, COD
# 1542007, converted to the setting C2/c) with the positions of the PBEsol
# relaxation of mp-3520 in phonondb, VDOS curves of the earlier file, and
# shapes of the displacements (uij) from phonondb (scripts/phonons.py).
# Also output/ with the VDOS curves of phonondb instead, for comparisons only.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Y2SiO5_sg15_YSO.ncmat'
# COD 1542007 (I2/a: a=10.41, b=6.721, c=12.49, beta=102.65) as C2/c:
cell = { 'a' : 14.402, 'b' : 6.721, 'c' : 10.410, 'alpha' : 90,
         'beta' : 122.201, 'gamma' : 90 }
labels = ( 'Y1', 'Y2', 'Si', 'O1', 'O2', 'O3', 'O4', 'O5' )

header = """
Yttrium Oxyorthosilicate (Y2SiO5, YSO, X2 form, monoclinic, SG-15 / C2/c)

Under usual conditions this phase exists from 0 to 2343K. It is the form
of crystals grown from the melt, metastable at room temperature, where the
X1 form (P2_1/c) is stable.

Lattice parameters of:

   "Crystal structure of yttrium oxyorthosilicate Y2O3 SiO2 and Y2SiO5.
    Dual function of yttrium"
   Maksimov, B. A., Ilyukhin, V. V., Kharitonov, Yu. A. and Belov, N. V.
   [Kristallografiya 15, 1970]
   Crystallography Open Database entry 1542007
   https://www.crystallography.net/cod/1542007.html

(a=10.41Aa, b=6.721Aa, c=12.49Aa, beta=102.65 in the setting I2/a of that
entry), with the atomic positions of the PBEsol calculation of mp-3520 in
the later version of phonondb [2], whose cell is 0.6% smaller in volume.
With these positions, the Bragg cross sections (without uij) agree with
those of that entry within 0.6% on average.

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-3520

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Y2SiO5 (mp-3520) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/941d3c98-49cb-4c0f-84f0-6d7b6292752b
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-3520 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.

Due to the low symmetry, we increase the dcutoff value slightly to keep the
number of hkl families more manageable: NCRYSTALMATCFG[dcutoff=0.3]
"""

def sites():
    # (element, position, uij) of the sites, from scripts/phonons.py.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl.rstrip( '12345' ),
               tuple( round( x, 4 ) for x in ph[lbl]['position_phonopy'] ),
               [ float( f'{u:.4g}' ) for u in ph[lbl]['uij'] ] )
             for lbl in labels ]

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '15:b1' )
    comp.set_atomsites( [ ( el, *p, u ) for el, p, u in sites() ] )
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
    for el in ( 'Y', 'Si', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
