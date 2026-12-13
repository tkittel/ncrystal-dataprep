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

# Writes results/Sn_sg141.ncmat: the cell of Straumanis (1949, 25C, COD
# 9012005), the VDOS curve and the shapes of the displacements (uij) from
# the force constants of the Materials Project (scripts/phonons.py). Also
# output/ with the VDOS curve of the file in NCrystal 4.4.6 instead, for
# comparisons only.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Sn_sg141.ncmat'
a, c = 5.83146, 3.18129

header = """
Tin (beta-Sn, white tin, tetragonal, SG-141 / I4_1/amd)

Under usual conditions this phase exists from 286 to 505K. Below 286K
alpha-Sn (grey tin) is stable, but the transformation is very slow, so
beta-Sn is also commonly found at lower temperatures.

Structure converted from:

   "The precision determination of lattice constants by the powder and
    rotation crystal methods and applications"
   Straumanis, M. E. [Journal of Applied Physics 20, 1949]
   DOI: https://dx.doi.org/10.1063/1.1698520
   Crystallography Open Database entry 9012005
   https://www.crystallography.net/cod/9012005.html

That entry has a=5.83146Aa and c=3.18129Aa at 25C (the values of the
paper, converted from kX units). COD 9008570 (Wyckoff 1963) has the same
values in kX units as if in Aa (a=5.8197, c=3.17488).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1534488.html
   https://www.crystallography.net/cod/7040217.html
   https://www.crystallography.net/cod/7222460.html
   https://www.materialsproject.org/materials/mp-84

The VDOS curve and the shapes of the anisotropic displacements (uij) were
calculated with Phonopy [1] for 293K, from the force constants of the
Materials Project [2] (VASP and pheasy, at its relaxed cell a=5.837Aa,
c=3.155Aa). Only the shapes of the uij are used, the magnitudes of the
displacements follow from the VDOS curve. The measured entropy at 298.15K
[3] implies phonon energies 4% lower than those of the curve, and mean
squared displacements about 7% larger. The uij have U33/U11=1.13, in line
with the anisotropy of the Mossbauer effect in single crystals [4].

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Materials Project, phonons of mp-84,
      https://www.materialsproject.org/materials/mp-84
 [3]: J. D. Cox, D. D. Wagman and V. A. Medvedev, "CODATA Key Values for
      Thermodynamics", Hemisphere, New York (1989)
 [4]: N. A. Opalenko and Yu. I. Kornilova, "Anisotropy of the Mossbauer
      Effect in beta-Sn under Pressure and the Lattice Dynamics", Phys.
      Status Solidi B 150 (1988) 25,
      https://doi.org/10.1002/pssb.2221500104
"""

def uij():
    # Site 4a (-4m2): U11=U22, U33, no off-diagonal parts.
    u = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                    .read_text() )['sites']['Sn']['uij']
    u11 = float( f'{( u[0] + u[1] ) / 2:.4g}' )
    return [ u11, u11, float( f'{u[2]:.4g}' ), 0, 0, 0 ]

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = '141:1' )
    comp.set_atomsites( [ ( 'Sn', 0, 0, 0, uij() ) ] )
    return comp

def main():
    comp = composer( header )
    comp.set_dyninfo_vdos( 'Sn', *phonons.ncmat_vdos(
        matutils.subdir( 'output' ) / 'vdos_mp.txt', 1 ) )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the VDOS curve of the file in '
                     'NCrystal 4.4.6 (Brovman and Kagan 1966, digitised).' )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp.set_dyninfo_vdos( 'Sn', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
