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


# Writes results/Rb_sg229.ncmat: the room temperature cell of Kelly and
# Pearson (1955, COD 9012876) instead of the 78K one, and the VDOS curve of
# the file in NCrystal 4.4.6 (Landolt-Boernstein, 120K). Also a candidate
# in output/ (not proposed, shown on the validation page): the VDOS from the
# force constants of Copley and Brockhouse (1973) at 205K instead.

import functools

import bvk
import NCrystal as NC
import numpy as np

from ncdataprep import matutils

fn = 'Rb_sg229.ncmat'
fn_205 = 'Rb_sg229_205K.ncmat'
a = 5.700
mass = 85.468

# J. R. D. Copley and B. N. Brockhouse, Can. J. Phys. 51 (1973) 657, Table 2:
# atomic force constants (dyn/cm) of four-neighbour fits to the phonons
# measured at 12, 85, 120 and 205K, in the order 1XX 1XY 2XX 2YY 3XX 3ZZ
# 3XY 4XX 4YY 4YZ 4XZ (neighbours (111), (200), (220), (311) in units a/2).
copley = { 12 : [ 669, 788, 397, 22, -37, -9, 43, 18, -4, -10, -9 ],
           85 : [ 657, 746, 400, 7, -13, -25, -11, -13, -3, -27, -2 ],
           120 : [ 618, 740, 456, 12, -34, -3, -61, -3, 0, 4, 3 ],
           205 : [ 591, 680, 438, -35, -14, 10, -75, -16, -11, 0, 7 ] }

def shells( t ):
    c = [ 1e-3 * v for v in copley[t] ] # N/m
    return [ bvk.shell( ( 1, 1, 1 ), xx = c[0], xy = c[1] ),
             bvk.shell( ( 2, 0, 0 ), xx = c[2], yy = c[3] ),
             bvk.shell( ( 2, 2, 0 ), xx = c[4], zz = c[5], xy = c[6] ),
             bvk.shell( ( 3, 1, 1 ), xx = c[7], yy = c[8], yz = c[9],
                        xz = c[10] ) ]

@functools.cache
def model( t ):
    # Mesh energies and weights of the model at t (K).
    return bvk.mesh_energies( shells( t ), mass, 'bcc', 64, 8, 4 )

def zone_boundary( t ):
    # Energies (THz) at H, N and P.
    q = np.array( [ [ 1, 0, 0 ], [ 0.5, 0.5, 0 ], [ 0.5, 0.5, 0.5 ] ] )
    return bvk.energies( shells( t ), mass, q ) / 4.135667696

header = """
Rubidium (Rb, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 312K.

Structure converted from:

   "The rubidium transition at ~180 K"
   Kelly, F. M. and Pearson, W. B. [Canadian Journal of Physics 33, 1955]
   DOI: https://dx.doi.org/10.1139/p55-003
   Crystallography Open Database entry 9012876
   https://www.crystallography.net/cod/9012876.html

That entry has a=5.700Aa, measured at 297K (another sample of the same
paper: 5.697Aa, and 5.710Aa at 291K in earlier work quoted there).
NCrystal does not model thermal expansion: at 78K the cell is 1.7% smaller
(a=5.605Aa, Barrett 1956, entry 9011009 below).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012879.html
   https://www.crystallography.net/cod/9011009.html

The Materials Project entry of bcc Rb is relaxed to an 8-atom cell
slightly distorted from bcc (space group Im-3m only at a tolerance of
0.1Aa, P1 at 0.01Aa, a=5.738Aa from its volume):

   https://www.materialsproject.org/materials/mp-70

{vdos}

{check}

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IA elements", J. Phys. Chem. Ref. Data 23
      (1994) 385, https://doi.org/10.1063/1.555945
 [2]: J. R. D. Copley and B. N. Brockhouse, "Crystal dynamics of
      rubidium. I. Measurements and harmonic analysis", Can. J. Phys. 51
      (1973) 657, https://doi.org/10.1139/p73-087
"""

vdos_old = """
The VDOS curve at 120K was taken from:

   Landolt-Boernstein - Group III Condensed Matter, Volume 13A (1981)
   Metals: Phonon States of Elements. Electron States and Fermi Surfaces
   of Alloys. Editors: K.-H. Hellwege, J. L. Olsen
   DOI: https://dx.doi.org/10.1007/b19988

It is the distribution calculated in [2] from force constants fitted to
the phonons measured at 120K.
"""

check_old = """
The entropies evaluated in [1] show that the phonon energies of this
curve are right near 150K, about 3% too low from 20 to 60K, and about 7%
too high at room temperature (anharmonicity and thermal expansion), where
the mean squared displacement is about 15% larger than from this curve.
The curve of the force constants at 205K of [2] fits the entropy at 298K
and gives Bragg cross sections 20% lower at 293K (1 and 2Aa wavelength),
but is too soft below 250K (Bragg cross sections 18% lower at 80K and
1Aa). The phonons measured at 205K in [2] are on average 6.9% below the
branches of the force constants behind this curve, more than the
entropies of [1] imply at 200K (about 2%).
"""

vdos_new = """
The VDOS curve was calculated for NCrystal from the force constants fitted
in [2] to the phonons measured at 205K (Table 2 there).
"""

check_new = """
The entropies evaluated in [1] imply phonon energies within 1.5% of those
of this curve from 280 to 298K, but 4% higher at 200K and 7 to 8% higher
from 30 to 120K, where the curve is too soft.
"""

def composer( vdos, check ):
    comp = NC.NCMATComposer()
    h = header.format( vdos = vdos.strip( '\n' ), check = check.strip( '\n' ) )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Rb', 0, 0, 0 ) ] )
    return comp

def main():
    comp = composer( vdos_old, check_old )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp.set_dyninfo_vdos( 'Rb', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    for t in copley:
        print( f'Copley and Brockhouse {t}K: H, N, P at', ' '.join(
            f'{v:.3f}' for v in zone_boundary( t ).ravel() ), 'THz' )
    comp = composer( vdos_new, check_new )
    comp.set_dyninfo_vdos( 'Rb', *bvk.curve( model( 205 ) ) )
    matutils.write_ncmat( comp, fn_205, where = 'output' )

if __name__ == '__main__':
    main()
