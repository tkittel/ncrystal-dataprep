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



# Writes Pt_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008480, and the VDOS
# taken from Fig. 3 of the chapter Pt of Landolt-Boernstein III/13a).

from ncdataprep import matutils

fn = 'Pt_sg225.ncmat'

header = """
Platinum (Pt, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 2041K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008480
   https://www.crystallography.net/cod/9008480.html

That entry (also AMCSD 0011157) has a=3.9231Aa. Entry 9012957 (Owen and
Yates 1933) has 3.9158kX (3.9237Aa) at 18C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012957.html
   https://www.materialsproject.org/materials/mp-126

The VDOS curve is that of Fig. 3 (0.85 to 5.92THz) of:

   "Pt", H. R. Schober and P. H. Dederichs, Landolt-Boernstein - Group III
   Condensed Matter, Volume 13A (1981) 117
   DOI: https://dx.doi.org/10.1007/10201666_33

calculated from the force constants (sixth neighbour model) fitted to the
phonons measured at 90K by D. H. Dutton, B. N. Brockhouse and A. P.
Miiller, Can. J. Phys. 50 (1972) 2915. The phonons soften by about 2% from
90 to 473K. NCrystal extends the curve below 0.85THz as E^2. Its mean
squared displacement at 293K, 0.0044Aa^2, is 8% above the 0.0041(3)Aa^2
measured by X-ray diffraction (B=0.32(2)Aa^2 [1], 1.4 standard deviations).

The site is cubic (m-3m), so its displacements are isotropic (no uij).

Scattering lengths are taken as constant, so the interference with the
resonance of Pt-195 at 11.9eV is missing: measured total cross sections are
3 to 7% lower at 4.8 to 6.3eV and rise above them from 8eV.

References:
 [1]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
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
