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



# Writes Au_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008463, and the VDOS of
# Table 4 of the chapter Au of Landolt-Boernstein III/13a).

from ncdataprep import matutils

fn = 'Au_sg225.ncmat'

header = """
Gold (Au, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1337K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008463
   https://www.crystallography.net/cod/9008463.html

That entry (also AMCSD 0011140) has a=4.07825Aa. Entry 9012430 (Jette and
Foote 1935) has 4.0704kX (4.0786Aa) at 25C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012430.html
   https://www.crystallography.net/cod/9013035.html
   https://www.materialsproject.org/materials/mp-81

The VDOS curve is Table 4 (0.75 to 4.65THz) of:

   "Au", H. R. Schober and P. H. Dederichs, Landolt-Boernstein - Group III
   Condensed Matter, Volume 13A (1981) 18
   DOI: https://dx.doi.org/10.1007/10201666_5

calculated from the force constants (fourth neighbour general model) fitted
to the phonons measured at 296K by J. W. Lynn, H. G. Smith and R. M.
Nicklow, Phys. Rev. B 8 (1973) 3493. NCrystal extends it below 0.75THz as
E^2. Above, it is the spectrum of those force constants (Table III there,
entropy within 0.2% from 50 to 298K), whose branches are within 3.0% (rms)
of the measured phonons (Table I there). Its harmonic heat capacity is
within 1.8% of the assessed calorimetric one less the electronic part from
10 to 100K, and the entropy implies phonon energies within 0.8% of it up to
298K [1]. Its mean squared displacement at 293K, 0.0078Aa^2, is 8% above the
0.0072(5)Aa^2 measured by X-ray diffraction (B=0.57(4)Aa^2 [2], 1.2 standard
deviations).

The site is cubic (m-3m), so its displacements are isotropic (no uij).

Absorption is taken as 1/v, which misses the resonance of Au-197 at 4.9eV:
measured total cross sections are 6 to 33% higher at 0.3 to 1eV, and 1.3
to 3.4 times higher at 1 to 3eV.

References:
 [1]: J. W. Arblaster, "Thermodynamic Properties of Gold", J. Phase
      Equilib. Diffus. 37 (2016) 229,
      https://doi.org/10.1007/s11669-016-0449-z
 [2]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

def main():
    # Only the header changes: the data lines stay as in the file of
    # NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
