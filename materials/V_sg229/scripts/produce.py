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


# Writes results/V_sg229.ncmat: the data file of NCrystal 4.4.6 with its
# header rewritten (structure of Wyckoff 1963, COD 9008557, and the VDOS
# digitised from Munoz et al. 2011, with its inconsistency with the
# measured heat capacity and entropy stated).

from ncdataprep import matutils

fn = 'V_sg229.ncmat'

header = """
Vanadium (V, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 2201K [1]. Vanadium
scatters almost only incoherently, so it is used to normalise neutron
instruments.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Body centered cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008557
   https://www.crystallography.net/cod/9008557.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012770.html
   https://www.materialsproject.org/materials/mp-146

The lattice parameter, a=3.024Aa, agrees with a=3.0241Aa at 298K of entry
9012770 (W. J. James and M. E. Straumanis 1960).

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from the bottom panel of Figure 1 of:

   "Positive Vibrational Entropy of Chemical Ordering in FeV"
   J. A. Munoz, M. S. Lucas, O. Delaire, M. L. Winterrose, L. Mauger,
   C. W. Li, A. O. Sheets, M. B. Stone, D. L. Abernathy, Y. Xiao, P. Chow
   and B. Fultz, Phys. Rev. Lett. 107 (2011) 115501
   https://doi.org/10.1103/PhysRevLett.107.115501

the phonon spectrum of pure vanadium measured there by inelastic neutron
scattering (incident energy 80meV, temperature not stated). Its tail from
33.5 to 49meV (2.5% of the modes) lies beyond the highest phonon energy of
vanadium (8.10THz, 33.5meV [2]).

The curve is not consistent with the measured heat capacity: its harmonic
heat capacity exceeds the measured Cp [1] from about 35 to 145K (by 14.5% at
50K and 5.9% at 100K), though Cp also has an electronic part (gamma=9.67
mJ/(K^2 mol) at low temperatures [1], 0.97J/(K mol) at 100K), and its entropy
exceeds the measured one [1] from 60 to 298K. So the curve has too many modes
at low energies: the measured entropy implies phonon energies 1.6% (no
electronic part) to 5.5% (less gamma T) higher than those of the curve at
100K, and 0.3% to 12% higher at 298K.

Yet the mean squared displacement of the curve at 293K, 0.00696Aa^2
(B=0.550Aa^2), equals the measured B=0.55(3)Aa^2 [3], and it is 5% below that
of the model of [2], fitted to the spectrum of D. I. Page (Proc. Phys. Soc.
91 (1967) 76). Phonon energies 12% higher would lower the msd at 293K by 19%,
but change the total cross section by less than 0.15% from 0.5 to 12Aa.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: J. W. Arblaster, "Thermodynamic Properties of Vanadium", J. Phase
      Equilib. Diffus. 38 (2017) 51,
      https://doi.org/10.1007/s11669-016-0514-7
 [2]: V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
      crystals", Acta Cryst. A47 (1991) 441,
      https://doi.org/10.1107/S0108767391002970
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
