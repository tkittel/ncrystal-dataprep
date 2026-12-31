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


# Writes Ti_sg194.ncmat: the header rewritten, the data lines as in the
# file of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008517, and the
# VDOS curve digitised from Stassis et al. 1979).

from ncdataprep import matutils

fn = 'Ti_sg194.ncmat'

header = """
Titanium (alpha-Ti, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 1166K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Hexagonal closest packed, hcp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008517
   https://www.crystallography.net/cod/9008517.html
   (also AMCSD entry 0011195)

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9016190.html
   https://www.crystallography.net/cod/9017383.html
   https://www.materialsproject.org/materials/mp-46

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 5 of:

   "Lattice dynamics of hcp Ti"
   C. Stassis, D. Arch, B. N. Harmon and N. Wakabayashi
   Phys. Rev. B 19 (1979) 181
   https://doi.org/10.1103/PhysRevB.19.181

It is the frequency distribution of the force constants fitted there to
the phonon dispersion measured by neutron scattering at 295K. The phonons
of Ti stiffen on cooling, so the curve is somewhat soft at low
temperatures: against the heat capacity of R. J. Corruccini and J. J.
Gniewek, NBS Monograph 21 (1960), less gamma T, its Cv is 2 to 6% above
from 25 to 90K. Below 20K it is 5 to 19% below, from the part below 5meV,
where the curve is extended as E^2 (Debye temperature at 0K 445K, against
420K measured). Its mean squared displacement at 293K is 0.00668Aa^2
(B=0.527Aa^2).

The site (-6m2) allows different displacements in the basal plane and
along c. No measured values were found, and they are taken as isotropic
(no uij).
"""

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
