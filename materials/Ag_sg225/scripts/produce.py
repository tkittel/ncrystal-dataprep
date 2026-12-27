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


# Writes results/Ag_sg225.ncmat: the header rewritten, the data lines as in
# the file of NCrystal 4.4.6 (cell of Wyckoff 1963, COD 9008459, and the VDOS
# curve of Hart et al. 2017).

from ncdataprep import matutils

fn = 'Ag_sg225.ncmat'

header = """
Silver (Ag, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1235K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, Cubic closest
    packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008459
   https://www.crystallography.net/cod/9008459.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-124

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 6 of:

   "Revisiting the revised Ag-Pt phase diagram"
   G. L. W. Hart, L. J. Nelson, R. R. Vanfleet, B. J. Campbell, M. H. F.
   Sluiter, J. H. Neethling, E. J. Olivier, S. Allies, C. I. Lang, B.
   Meredig and C. Wolverton, Acta Materialia 124 (2017) 325
   DOI: https://dx.doi.org/10.1016/j.actamat.2016.10.053

It is a calculation at 0K (density functional theory, PBE functional),
at a=4.1594Aa, 1.8% above the measured cell. Its phonon energies are too
low: by the heat capacities and entropies evaluated in [1], by 4.5% at
50K and 7 to 8% from 100 to 298K, and its harmonic heat capacity exceeds
the measured one by 27 to 34% from 5 to 25K and by 11% at 50K. Its mean
squared displacement at 293K, 0.0109Aa^2, is 9% above that of the
measured Debye-Waller factor, B=0.79(2)Aa^2 [2] (0.0100(3)Aa^2). With its
energies scaled by 1.070 to fit the entropy at 298K it gives 0.0095Aa^2,
and Bragg cross sections at 293K 15%, 11% and 8% higher at 0.5, 0.8 and
1Aa wavelength. Total cross sections change by less than 0.1% (absorption
dominates).

The site is cubic (m-3m), so its displacements are isotropic (no uij).

NCrystal models absorption as proportional to 1/v: the resonance of Ag-109
at 5.19eV, which raises the measured total cross section by up to 5% at
0.1 to 0.3eV and by 10 to 20% at 0.6 to 1eV, is not included.

References:
 [1]: G. T. Furukawa, W. G. Saba and M. L. Reilly, "Critical analysis of
      the heat-capacity data of the literature and evaluation of
      thermodynamic properties of copper, silver, and gold from 0 to 300
      K", NSRDS-NBS 18 (1968), https://doi.org/10.6028/NBS.NSRDS.18
 [2]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

def main():
    # Only the header changes: the data lines stay as in the earlier file.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )

if __name__ == '__main__':
    main()
