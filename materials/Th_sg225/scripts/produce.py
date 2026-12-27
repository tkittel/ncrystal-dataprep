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


# Writes results/Th_sg225.ncmat: the header rewritten, the data lines as in
# the file of NCrystal 4.4.6 (cell of Wyckoff 1963, COD 9008485, and the VDOS
# curve of Korshunov 1985).

from ncdataprep import matutils

fn = 'Th_sg225.ncmat'

header = """
Thorium (Th, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1633K (then bcc up to
the melting point, 2023K) [1].

Structure converted from:

   "Second edition. Interscience Publishers, New York, Cubic closest
    packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008485
   https://www.crystallography.net/cod/9008485.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-37

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 4 (dashed curve) of:

   "Phonon density of states in aluminium, calcium, lead and thorium"
   V. A. Korshunov, Izvestiya Akademii Nauk SSSR, Metally (1985), no. 3,
   p. 205

How that curve was obtained, and for which temperature, is not known.
Its phonon energies are too low below room temperature: by the
heat capacities and entropies measured in [2], by 4.0 to 4.3% at 50 to
100K, and its harmonic heat capacity exceeds the measured one by 17.5%
at 20K, 6.7% at 30K and 3.1% at 50K (the electronic part, not removed,
would widen these gaps). Its mean squared displacement at 293K,
0.0103Aa^2, is 12% above that of a model fitted to the phonon density of
states from the measured dispersion (0.0092Aa^2, V. F. Sears and S. A.
Shelley, Acta Cryst. A47 (1991) 441). With its energies scaled by 1.044
to fit the entropy at 100K it gives 0.0094Aa^2, and Bragg cross sections
at 293K 9%, 7% and 5% higher at 0.5, 0.8 and 1Aa wavelength. Total cross
sections change by less than 0.2%.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: J. K. Fink, M. G. Chasanov and L. Leibowitz, "Thermophysical
      properties of thorium and uranium systems for use in reactor
      safety analysis", report ANL-CEN-RSD-77-1 (1977),
      https://doi.org/10.2172/5291605
 [2]: R. E. Skochdopole, "Low temperature heat capacities of thorium,
      gadolinium and erbium", thesis, Iowa State College (1954),
      https://doi.org/10.31274/rtd-180813-14191
"""

def main():
    # Only the header changes: the data lines stay as in the earlier file.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
