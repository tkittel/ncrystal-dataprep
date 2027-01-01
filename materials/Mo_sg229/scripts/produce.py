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


# Writes results/Mo_sg229.ncmat: the data file of NCrystal 4.4.6 with its
# header rewritten (structure of Wyckoff 1963, COD 9008543, and the VDOS
# shown by Schober and Dederichs in Landolt-Boernstein III/13a).

from ncdataprep import matutils

fn = 'Mo_sg229.ncmat'

header = """
Molybdenum (Mo, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 2896K [1].

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Body centered cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008543
   https://www.crystallography.net/cod/9008543.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-129

The lattice parameter, a=3.1473Aa, agrees with the room temperature value of
E. R. Jette and F. Foote, J. Chem. Phys. 3 (1935) 605, 3.1410kX (3.1473Aa,
Crystallography Open Database entry 9012432).

The VDOS curve is the phonon spectrum at 296K shown in Fig. 4 of:

   "Mo", H. R. Schober and P. H. Dederichs, in Landolt-Boernstein, Group
   III Condensed Matter, Volume 13A (1981) 86-92
   DOI: https://dx.doi.org/10.1007/10201666_27

calculated there from the Born-von Karman fit of [2] to the phonons measured
by inelastic neutron scattering at 296K. It was read off that figure (no
table is given) from 2.5THz (10.34meV), below which NCrystal extends it as
E^2. Its mean squared displacement at 293K, 0.00278Aa^2 (B=0.220Aa^2), is 12%
below the measured B=0.25(2)Aa^2 [3] (1.5 standard deviations). Phonons 6.5%
softer, which match it, would lower the Bragg cross section by 2.8% at 1Aa
wavelength (6.6% at 0.6Aa), but change the total cross section by less than
0.2%. Its harmonic heat capacity is within 0.8% of the recommended Cp of [4]
less the electronic part (gamma=1.85mJ/(K^2 mol) [4]) and Cp - Cv from 60 to
298K, and the entropy of [4] implies phonon energies within 0.3% of those of
the curve from 50 to 298K.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: NIST-JANAF Thermochemical Tables, table Mo-002,
      https://janaf.nist.gov/tables/Mo-002.html
 [2]: B. M. Powell, P. Martel and A. D. B. Woods, "Phonon properties of
      niobium, molybdenum, and their alloys", Can. J. Phys. 55 (1977)
      1601, https://doi.org/10.1139/p77-204
 [3]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [4]: P. D. Desai, "Thermodynamic properties of manganese and
      molybdenum", J. Phys. Chem. Ref. Data 16 (1987) 91,
      https://doi.org/10.1063/1.555794
"""

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
