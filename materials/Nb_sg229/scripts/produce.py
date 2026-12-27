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


# Writes results/Nb_sg229.ncmat: the data file of NCrystal 4.4.6 with its
# header rewritten (structure of Wyckoff 1963, COD 9008546, and the VDOS
# tabulated by Schober and Dederichs in Landolt-Boernstein III/13a).

from ncdataprep import matutils

fn = 'Nb_sg229.ncmat'

header = """
Niobium (Nb, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 2745K [1].

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Body centered cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008546
   https://www.crystallography.net/cod/9008546.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-75

The VDOS curve is the phonon spectrum at 296K tabulated in Table 5 of:

   "Nb", H. R. Schober and P. H. Dederichs, in Landolt-Boernstein, Group
   III Condensed Matter, Volume 13A (1981) 96-103
   DOI: https://dx.doi.org/10.1007/10201666_29

calculated there from the eighth neighbour Born-von Karman fit of [2] to the
phonons measured by inelastic neutron scattering at 296K. It is taken from
1.25THz (5.17meV), below which NCrystal extends it as E^2.

The curve is probably a few % too soft. Its mean squared displacement at
293K, 0.00664Aa^2 (B=0.524Aa^2), exceeds the measured B=0.49(2)Aa^2 by 7% [3]
(1.7 standard deviations), and its harmonic heat capacity equals the measured
Cp [1] within 0.3% from 50 to 120K, so it exceeds the lattice part by 4.7 to
7.8% from 50 to 298K once the electronic part (gamma=7.81 mJ/(K^2 mol) at low
temperatures [1]) is removed. The measured entropy [1] less the electronic
part then implies phonon energies 2% higher than those of the curve at 100K
and 7% at 298K (the latter would lower the msd at 293K by 13%). How much
depends on the electronic heat capacity over 50K, which is expected to be
lower than gamma T as the electron-phonon enhancement of gamma fades on
heating. Phonons 3.6% stiffer, which match the measured B, would raise the
Bragg cross section by 3.0% at 1Aa wavelength (5.9% at 0.6Aa), but change the
total cross section by less than 0.3%.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: J. W. Arblaster, "The Thermodynamic Properties of Niobium", J. Phase
      Equilib. Diffus. 38 (2017) 707,
      https://doi.org/10.1007/s11669-017-0557-4
 [2]: Y. Nakagawa and A. D. B. Woods, "Lattice Dynamics of Niobium", Phys.
      Rev. Lett. 11 (1963) 271, https://doi.org/10.1103/PhysRevLett.11.271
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
