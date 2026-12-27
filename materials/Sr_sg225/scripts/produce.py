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


# Writes results/Sr_sg225.ncmat: the header rewritten, the data lines as in
# the file of NCrystal 4.4.6 (cell of Wyckoff 1963, COD 9008484, and the VDOS
# curve of Buchenau et al. 1984).

from ncdataprep import matutils

fn = 'Sr_sg225.ncmat'

header = """
Strontium (Sr, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 820K (then bcc) [1].

Structure converted from:

   "Second edition. Interscience Publishers, New York, Cubic closest
    packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008484
   https://www.crystallography.net/cod/9008484.html

The site is listed at (0,0,1/2), the entry has (0,0,0): the same structure
shifted by half a lattice vector, with the same cross sections.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012726.html
   https://www.materialsproject.org/materials/mp-76

The VDOS curve at room temperature (293K) was taken from Figure 4 of:

   "Lattice dynamics of strontium and barium"
   U. Buchenau, M. Heiroth, H. R. Schober, J. Evers and G. Oehlinger
   Physical Review B 30 (1984) 3502
   DOI: https://dx.doi.org/10.1103/PhysRevB.30.3502

It is calculated from force constants fitted to time-of-flight inelastic
neutron scattering spectra of polycrystalline fcc Sr. Against the
tables of [1] (less the electronic part, gamma=3.64mJ/(K^2 mol)), its
harmonic heat capacity is 1.3%, 2.6% and 4.0% below at 100, 200 and 298K,
as thermal expansion and anharmonicity allow, and its entropy implies
phonon energies 1.7%, 3.0% and 4.3% lower than those of the curve. The
curve starts at 4.2meV: below, NCrystal assumes a VDOS proportional to
E^2, which holds 5% of the modes but carries 35% of the mean squared
displacement at 293K (0.0282Aa^2). No measured Debye-Waller factor of
fcc Sr is known to test it.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: NIST-JANAF Thermochemical Tables, table Sr-002, M. W. Chase, J.
      Phys. Chem. Ref. Data Monograph 9 (1998),
      https://janaf.nist.gov/tables/Sr-002.html
"""

def main():
    # Only the header changes: the data lines stay as in the earlier file.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
