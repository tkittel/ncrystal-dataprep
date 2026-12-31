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


# Writes Y_sg194.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Spedding et al. 1956, COD 9010984, and the
# VDOS curve of Landolt-Boernstein).

from ncdataprep import matutils

fn = 'Y_sg194.ncmat'

header = """
Yttrium (Y, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 1751K.

Structure converted from:

   "The crystal structures and lattice parameters of high-purity
    scandium, yttrium and the rare earth metals"
   F. H. Spedding, A. H. Daane and K. W. Herrmann
   Acta Crystallographica 9 (1956) 559
   DOI: https://dx.doi.org/10.1107/S0365110X5600156X
   Crystallography Open Database entry 9010984
   https://www.crystallography.net/cod/9010984.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008521.html
   https://www.materialsproject.org/materials/mp-112

The VDOS curve at 295K was taken from the Y section (H. R. Schober and
P. H. Dederichs, pp. 167-169, https://doi.org/10.1007/10201666_50) of:

   Landolt-B"ornstein - Group III Condensed Matter, Volume 13A 1981
   Metals: Phonon States. Electron States and Fermi Surfaces * Phonon
   States of Elements. Electron States and Fermi Surfaces of Alloys
   Editors: K.-H. Hellwege, J. L. Olsen
   https://doi.org/10.1007/b19988

Its mean squared displacement at 295K is 0.0112Aa^2 (B=0.88Aa^2), 8% above
the value recommended in [1] (B=0.82(2)Aa^2).

The curve has somewhat too many low energy phonons: from 15 to 30K its
heat capacity is 9 to 14% above that measured in [2] less the electronic
part of [3], 3.8% from 30 to 60K and 2.6% from 60 to 100K (still 5.3, 2.1
and 1.1% if the enhancement of the electronic part measured at low
temperatures were gone), which a harmonic heat capacity can not exceed.
Its Debye temperature at 0K is 232K, against 244.4(5)K measured in [3].

The site (-6m2) allows different displacements in the basal plane and
along c. They are taken as isotropic (no uij): [1] recommends values 4%
smaller along c.

References:
 [1]: N. Gopi Krishna and D. B. Sirdeshmukh, "Compilation of temperature
      factors of hexagonal close packed elements", Acta Cryst. A54 (1998)
      513, https://doi.org/10.1107/S0108767398004176
 [2]: L. D. Jennings, R. E. Miller and F. H. Spedding, "Lattice heat
      capacity of the rare earths. Heat capacities of yttrium and lutetium
      from 15-350 K", J. Chem. Phys. 33 (1960) 1849,
      https://doi.org/10.1063/1.1731516
 [3]: T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome,
      "Low-temperature heat capacity of electrotransport-purified
      scandium, yttrium, gadolinium, and lutetium", Phys. Rev. B 31 (1985)
      235, https://doi.org/10.1103/PhysRevB.31.235
"""

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
