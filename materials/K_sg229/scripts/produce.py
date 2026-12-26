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


# Writes results/K_sg229.ncmat: the room temperature cell of Liu (1986,
# COD 9011970) instead of the 78K one, and the VDOS curve of the file in
# NCrystal 4.4.6 (Landolt-Boernstein). Also a candidate in output/ (not
# proposed, shown on the validation page): that curve with its energies
# scaled by the mean shift of the phonons measured at 299K by Buyers and
# Cowley (1969).

import bvk
import NCrystal as NC
import numpy as np

from ncdataprep import matutils

fn = 'K_sg229.ncmat'
fn_scaled = 'K_sg229_scaled.ncmat'
a = 5.328
mass = 39.098

# W. J. L. Buyers and R. A. Cowley, Phys. Rev. 180 (1969) 755, Table II:
# phonon frequencies nu at 9K (THz) and their shifts at 299K (THz), for the
# 29 phonons measured at 299K (Delta5, H15, P4, F1, Lambda1, G1, N4',
# Sigma1, Sigma3, in the order of the table, with the F1 phonon printed
# as -1.02 taken as 1.02).
buyers_nu = [ 0.68, 0.99, 1.28, 1.56, 1.79, 1.98, 2.07, 2.11, 2.19, 2.20,
              2.225, 1.79, 1.255, 1.05, 1.02, 1.20, 1.475, 2.12, 2.13, 1.68,
              0.94, 0.81, 0.53, 1.695, 1.93, 2.27, 0.66, 1.10, 1.355 ]
buyers_shift = [ -0.16, -0.19, -0.20, -0.23, -0.26, -0.26, -0.23, -0.24,
                 -0.26, -0.24, -0.16, -0.23, -0.24, -0.18, -0.10, -0.17,
                 -0.20, -0.17, -0.27, -0.21, -0.19, -0.09, -0.01, -0.19,
                 -0.19, -0.18, -0.05, -0.06, -0.17 ]

# Energy scale of the proposed curve: the mean of shift/nu above (-12.4%),
# rounded.
scale = 0.88

# R. A. Cowley, A. D. B. Woods and G. Dolling, Phys. Rev. 150 (1966) 487,
# Table II: model A, axially symmetric force constants (radial, tangential,
# dyn/cm) of five neighbour shells, fitted to the phonons at 9K.
cowley = [ ( ( 1, 1, 1 ), 2576, -109 ), ( ( 2, 0, 0 ), 432, 29 ),
           ( ( 2, 2, 0 ), -95, 12 ), ( ( 3, 1, 1 ), 3, -4 ),
           ( ( 2, 2, 2 ), 15, 2 ) ]

def cowley_model():
    # Mesh energies and weights of model A.
    sh = [ bvk.axial( r, 1e-3 * f, 1e-3 * t ) for r, f, t in cowley ]
    q = np.array( [ [ 1, 0, 0 ], [ 0.5, 0.5, 0 ], [ 0.5, 0.5, 0.5 ] ] )
    print( 'Cowley et al. model A: H, N, P at', ' '.join(
        f'{v:.3f}' for v in bvk.energies( sh, mass, q ).ravel()
        / 4.135667696 ), 'THz' )
    return bvk.mesh_energies( sh, mass, 'bcc', 64, 8, 4 )

header = """
Potassium (K, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 337K.

Structure converted from:

   "Compression and polymorphism of potassium to 400 kbar"
   Liu, L. [Journal of Physics and Chemistry of Solids 47, 1986]
   DOI: https://dx.doi.org/10.1016/0022-3697(86)90073-9
   Crystallography Open Database entry 9011970
   https://www.crystallography.net/cod/9011970.html

That entry has a=5.328Aa at zero pressure: the cell of the molar volume
of K at 297K used in that paper, 45.557cm3/mol (M. S. Anderson and C. A.
Swenson, Phys. Rev. B 28 (1983) 5395, from the thermal expansion of [2]).
[2] gives a=5.3269Aa at 293.15K. NCrystal does not model thermal
expansion: from 78 to 298K a grows by 1.50% [2] (at 78K a=5.247Aa,
Barrett 1956, entry 9011007 below).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011007.html
   https://www.materialsproject.org/materials/mp-58

{vdos}

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IA elements", J. Phys. Chem. Ref. Data 23
      (1994) 385, https://doi.org/10.1063/1.555945
 [2]: D. R. Schouten and C. A. Swenson, "Linear-thermal-expansion
      measurements on potassium metal from 2 to 320 K", Phys. Rev. B 10
      (1974) 2175, https://doi.org/10.1103/PhysRevB.10.2175
 [3]: W. J. L. Buyers and R. A. Cowley, "Crystal dynamics of potassium.
      II. The anharmonic effects", Phys. Rev. 180 (1969) 755,
      https://doi.org/10.1103/PhysRev.180.755
 [4]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

vdos_old = """
The VDOS curve was taken from:

   Landolt-Boernstein - Group III Condensed Matter, Volume 13A (1981)
   Metals: Phonon States of Elements. Electron States and Fermi Surfaces
   of Alloys. Editors: K.-H. Hellwege, J. L. Olsen
   DOI: https://dx.doi.org/10.1007/b19988

It agrees with the force constant model fitted to the phonons measured at
9K by R. A. Cowley, A. D. B. Woods and G. Dolling, Phys. Rev. 150 (1966)
487, and reproduces the heat capacities and entropies evaluated in [1]
at low temperatures. At room temperature the phonons are softer
(anharmonicity and thermal expansion): their energies are about 10%
lower by the entropies of [1], and 12% lower on average when measured at
299K [3]. The measured Debye-Waller factor at 293K, B=12(2)Aa^2 [4], gives
a mean squared displacement of 0.15(3)Aa^2, this curve 0.130Aa^2. With
its energies scaled by 0.88, the curve would fit the entropy at 298K and
give 0.168Aa^2, with Bragg cross sections 26% lower at 293K (1 and 2Aa
wavelength), but would be too soft below 200K (Bragg cross sections 23%
lower at 77K and 1Aa).
"""

vdos_new = """
The VDOS curve is that of:

   Landolt-Boernstein - Group III Condensed Matter, Volume 13A (1981)
   Metals: Phonon States of Elements. Electron States and Fermi Surfaces
   of Alloys. Editors: K.-H. Hellwege, J. L. Olsen
   DOI: https://dx.doi.org/10.1007/b19988

(which agrees with the force constant model fitted to the phonons
measured at 9K by R. A. Cowley, A. D. B. Woods and G. Dolling, Phys. Rev.
150 (1966) 487), with its energies scaled by {scale}, the mean ratio of the
phonon energies measured at 299K and 9K [3]. The entropies of [1] imply
phonon energies 2% higher than this curve at 298K and up to 10% higher at
50 to 100K, where it is too soft. Its mean squared displacement at 293K,
0.168Aa^2, is within the uncertainty of the measured Debye-Waller factor,
B=12(2)Aa^2 [4] (0.15(3)Aa^2).
"""

def composer( vdos ):
    comp = NC.NCMATComposer()
    h = header.format( vdos = vdos.strip( '\n' ) )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'K', 0, 0, 0 ) ] )
    return comp

def main():
    r = np.asarray( buyers_shift ) / np.asarray( buyers_nu )
    print( f'Buyers and Cowley, 299K: shift/nu mean {r.mean():+.4f}, median'
           f' {np.median( r ):+.4f}, from {r.min():+.3f} to {r.max():+.3f}'
           f' ({len( r )} phonons)' )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp = composer( vdos_old )
    comp.set_dyninfo_vdos( 'K', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    e0, e1 = di.vdosOrigEgrid()
    comp = composer( vdos_new.format( scale = scale ) )
    comp.set_dyninfo_vdos( 'K', ( scale * e0, scale * e1 ),
                           di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn_scaled, where = 'output' )

if __name__ == '__main__':
    main()
