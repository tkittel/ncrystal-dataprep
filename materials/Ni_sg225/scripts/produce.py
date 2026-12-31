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



# Writes Ni_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008476, and the VDOS
# digitised from Fig. 4 of Kresch et al. 2007). Also, for comparisons, in
# output/: the same file with the energies of the VDOS scaled by 1.05.

from ncdataprep import matutils

fn = 'Ni_sg225.ncmat'

# For comparisons only (output/): the same file with the energies of its VDOS
# scaled by 1.05, so that its msd at 293K fits the B=0.37(1)Aa^2 of Butt et
# al. 1988.
fn_scaled = 'Ni_sg225_vdos_x1.05.ncmat'
scale = 1.05

header = """
Nickel (Ni, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1728K. It is
ferromagnetic below 631K: magnetic scattering is not included.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008476
   https://www.crystallography.net/cod/9008476.html

That entry (also AMCSD 0011153) has a=3.52387Aa. Entry 9012427 (Jette and
Foote 1935) has 3.5168kX (3.5239Aa) at 25C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012427.html
   https://www.crystallography.net/cod/9013024.html
   https://www.materialsproject.org/materials/mp-23

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 4 of:

   "Neutron scattering measurements of phonons in nickel at elevated
    temperatures"
   M. Kresch, O. Delaire, R. Stevens, J. Y. Y. Lin and B. Fultz
   Phys. Rev. B 75 (2007) 104301
   https://doi.org/10.1103/PhysRevB.75.104301

a phonon density of states measured by inelastic neutron scattering (the
figure has curves from 10 to 1275K, the one used is not known). The curve
is too soft: its mean squared displacement at 293K, 0.00515Aa^2, is 10%
above the 0.0047(1)Aa^2 measured by diffraction (B=0.37(1)Aa^2 [1]), and its
harmonic heat capacity is 20 to 32% above the measured one less the
electronic part [2] from 10 to 30K, 11% at 50K and 3.8% at 100K (Debye
temperature at 0K 401K, against 440K measured). These are lower bounds, as
the magnetic heat capacity is not removed. With its energies scaled by 1.05
to fit the measured displacement, the heat capacity is 3 to 14% above from
10 to 30K and within 2.3% from 40 to 200K, Bragg cross sections at 293K
would be 3.2% higher at 1Aa wavelength and 1.1% at 2Aa, and total cross
sections change by at most 0.3%.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [2]: R. J. Corruccini and J. J. Gniewek, "Specific heats and enthalpies
      of technical solids at low temperatures", NBS Monograph 21 (1960),
      https://doi.org/10.6028/NBS.MONO.21
"""

def scaled( src ):
    import NCrystal as NC
    info = NC.createInfo( str( src ) )
    di = info.dyninfos[0]
    c = NC.NCMATComposer( str( src ) )
    E = di.vdosOrigEgrid()
    c.set_dyninfo_vdos( 'Ni', ( scale * E[0], scale * E[-1] ),
                        di.vdosOrigDensity() )
    return c

def main():
    # Only the header changes: the data lines stay as in the file of
    # NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    matutils.write_ncmat( scaled( src ), fn_scaled, where = 'output' )

if __name__ == '__main__':
    main()
