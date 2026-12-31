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


# Writes Sc_sg194.ncmat: the header rewritten, the data lines as in the
# file of NCrystal 4.4.6 (structure of Spedding et al. 1956, COD 9010985,
# and the VDOS curve of Landolt-Boernstein). Also, for comparison only,
# output/Sc_sg194_bvk_wakabayashi1971.ncmat: the same structure with the
# VDOS calculated from the force constants of Wakabayashi et al. 1971
# (scripts/bvkmodel.py), not adopted (see README.md).

import NCrystal as NC
import numpy as np
from bvkmodel import cell

from ncdataprep import compare, matutils

fn = 'Sc_sg194.ncmat'
fn_bvk = 'Sc_sg194_bvk_wakabayashi1971.ncmat'

header = """
Scandium (Sc, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 1610K.

Structure converted from:

   "The crystal structures and lattice parameters of high-purity
    scandium, yttrium and the rare earth metals"
   F. H. Spedding, A. H. Daane and K. W. Herrmann
   Acta Crystallographica 9 (1956) 559
   DOI: https://dx.doi.org/10.1107/S0365110X5600156X
   Crystallography Open Database entry 9010985
   https://www.crystallography.net/cod/9010985.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008514.html
   https://www.crystallography.net/cod/9011704.html
   https://www.materialsproject.org/materials/mp-67

The VDOS curve at 295K was taken from the Sc section (H. R. Schober and
P. H. Dederichs, pp. 132-135, https://doi.org/10.1007/10201666_38) of:

   Landolt-B"ornstein - Group III Condensed Matter, Volume 13A 1981
   Metals: Phonon States. Electron States and Fermi Surfaces * Phonon
   States of Elements. Electron States and Fermi Surfaces of Alloys
   Editors: K.-H. Hellwege, J. L. Olsen
   https://doi.org/10.1007/b19988

Its mean squared displacement at 300K is 0.0094Aa^2 (B=0.75Aa^2), 10%
above the value measured by neutron diffraction on a single crystal in [1]
(B=0.68(2)Aa^2) and 2% above the value recommended for 295K in [2]
(B=0.72(1)Aa^2).

Its heat capacity is 7% above that measured in [3] (less the electronic
part of [4]) from 20 to 30K, and agrees with it from 30 to 350K within the
uncertainty of the electronic part. Its Debye temperature at 0K, 386K
(from the E^2 law below the first point of the curve), is above the
345.3(1.0)K measured in [4]: below 10K its heat capacity is up to 28% too
low.

The site (-6m2) allows different displacements in the basal plane and
along c. They are taken as isotropic (no uij): [1] measured them 13% larger
along c, [2] recommends 1% larger.

References:
 [1]: C. K. Saw, B. J. Beaudry and C. Stassis, "Location of deuterium in
      alpha-scandium", Phys. Rev. B 27 (1983) 7013,
      https://doi.org/10.1103/PhysRevB.27.7013
 [2]: N. Gopi Krishna and D. B. Sirdeshmukh, "Compilation of temperature
      factors of hexagonal close packed elements", Acta Cryst. A54 (1998)
      513, https://doi.org/10.1107/S0108767398004176
 [3]: B. C. Gerstein, W. A. Taylor, W. D. Schickell and F. H. Spedding,
      "Heat capacity of scandium from 6 to 350 K", J. Chem. Phys. 54
      (1971) 4723, https://doi.org/10.1063/1.1674747
 [4]: T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome,
      "Low-temperature heat capacity of electrotransport-purified
      scandium, yttrium, gadolinium, and lutetium", Phys. Rev. B 31 (1985)
      235, https://doi.org/10.1103/PhysRevB.31.235
"""

header_bvk = """
Scandium (Sc, hcp, hexagonal, SG-194 / P6_3/mmc), for comparison only:
the structure of Sc_sg194.ncmat with the VDOS curve calculated for
NCrystal from the force constants of the sixth-neighbour modified axially
symmetric Born-von Karman model fitted to the phonon dispersion measured
by neutron scattering at 295K, Table III of:

   "Phonon spectrum of scandium metal by inelastic scattering of neutrons"
   N. Wakabayashi, S. K. Sinha and F. H. Spedding
   Phys. Rev. B 4 (1971) 2398
   https://doi.org/10.1103/PhysRevB.4.2398

The model reproduces the 132 frequencies measured (Table II there) with a
root mean square deviation of 3.6%. Its Debye temperature at 0K is
{theta0:.0f}K (345.3(1.0)K measured by T.-W. E. Tsang et al., Phys. Rev. B
31 (1985) 235), but its heat capacity is 5 to 14% above the measured one
less the electronic part from 10 to 30K, and its mean squared displacement
at 300K is {msd:.5f}Aa^2 (B={b:.3f}Aa^2), {db:.0f}% above the neutron value
of Saw et al. 1983 (B=0.68(2)Aa^2).
"""

def bvk_curve():
    # The VDOS curve of output/vdos_wakabayashi1971.txt (scripts/bvkmodel.py).
    return np.loadtxt( matutils.subdir( 'output' ) / 'vdos_wakabayashi1971.txt',
                       unpack = True )

def bvk_file( E, g ):
    # Composer of the comparison file with the VDOS curve (E, g).
    def comp( text ):
        c = NC.NCMATComposer()
        c.add_comments( [ '<<disableautotitle>>', '',
                          *text.strip( '\n' ).split( '\n' ) ] )
        c.set_cellsg( a = cell[0], b = cell[0], c = cell[1], alpha = 90,
                      beta = 90, gamma = 120, spacegroup = 194 )
        c.set_atomsites( [ ( 'Sc', 1 / 3, 2 / 3, 1 / 4 ) ] )
        c.set_dyninfo_vdos( 'Sc', ( E[0], E[-1] ), g )
        return c
    msd = NC.directMultiCreate( comp( 'x' ).create_ncmat(), 'temp=300K'
                                ).info.atominfos[0].msd
    b = 8 * np.pi**2 * msd
    th = compare.theta0( *compare.full_curve( ( E[0], E[-1] ), g ) )
    return comp( header_bvk.format( msd = msd, b = b, theta0 = th,
                                    db = 100 * ( b / 0.68 - 1 ) ) )

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    matutils.write_ncmat( bvk_file( *bvk_curve() ), fn_bvk, where = 'output' )

if __name__ == '__main__':
    main()
