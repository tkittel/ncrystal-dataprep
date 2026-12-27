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


# Writes results/Cr_sg229.ncmat: the data file of NCrystal 4.4.6 with its
# header rewritten (structure of Wyckoff 1963, COD 9008531, and the VDOS
# tabulated by Schober and Dederichs in Landolt-Boernstein III/13a).

from ncdataprep import matutils

fn = 'Cr_sg229.ncmat'

header = """
Chromium (Cr, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 2135K [1]. Below its Neel
point at 311.5K [1] chromium is antiferromagnetic (an incommensurate spin
density wave): NCrystal does not model magnetic scattering.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Body centered cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008531
   https://www.crystallography.net/cod/9008531.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/5000220.html
   https://www.materialsproject.org/materials/mp-90

The lattice parameter, a=2.8839Aa, is that of the powder pattern of H. E.
Swanson, N. T. Gilfrich and G. M. Ugrinic, NBS Circular 539 (1955),
Crystallography Open Database entry 5000220.

The VDOS curve is the phonon spectrum at 300K tabulated in Table 3 of:

   "Cr", H. R. Schober and P. H. Dederichs, in Landolt-Boernstein, Group
   III Condensed Matter, Volume 13A (1981) 39-43
   DOI: https://dx.doi.org/10.1007/10201666_13

calculated there from the fourth neighbour Born-von Karman fit of [2] to the
phonons measured by inelastic neutron scattering at 300K. It is taken from
2.5THz (10.34meV), below which NCrystal extends it as E^2. Its mean squared
displacement at 293K, 0.00337Aa^2 (B=0.266Aa^2), agrees with the measured
B=0.26(1)Aa^2 [3], and from 50 to 298K the measured entropy [1], less the
electronic part (gamma=1.42mJ/(K^2 mol) [1]), implies phonon energies within
1.2% of those of the curve. Its harmonic heat capacity exceeds the measured
Cp [1] by up to 3.7% (at 70K) from 50 to 135K, a sign that the phonons are a
few % stiffer there than at 300K.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: J. W. Arblaster, "Thermodynamic Properties of Chromium", J. Phase
      Equilib. Diffus. 46 (2025) 8,
      https://doi.org/10.1007/s11669-024-01144-5
 [2]: W. M. Shaw and L. D. Muhlestein, "Investigation of the Phonon
      Dispersion Relations of Chromium by Inelastic Neutron Scattering",
      Phys. Rev. B 4 (1971) 969, https://doi.org/10.1103/PhysRevB.4.969
 [3]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
