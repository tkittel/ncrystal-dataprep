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





# Writes results/UO2_sg225_UraniumDioxide.ncmat: the header rewritten, the
# data lines as in the file of NCrystal 4.4.6 (fluorite structure of Wyckoff
# 1963, COD 9009049, VDOS curves of Noguere et al. 2020 at 600K). Also
# output/UO2_sg225_UraniumDioxide_300K.ncmat, the same with the curves of
# that paper at 300K (as in ncrystal-extra), for comparisons.

import NCrystal as NC

from ncdataprep import matutils

fn = 'UO2_sg225_UraniumDioxide.ncmat'
fn300 = 'UO2_sg225_UraniumDioxide_300K.ncmat'
extra300 = 'UO2_sg225_UraniumOxide_vdos300K.ncmat'

header = """
Uranium dioxide (UO2, uraninite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 3138K. Below 30.4K the
magnetic moments of the U ions order antiferromagnetically [1].

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Fluorite structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9009049
   https://www.crystallography.net/cod/9009049.html

That entry (AMCSD 0011728) has a=5.4682Aa, 0.06% below the 5.47127(8)Aa
of stoichiometric UO2 at 20C (G. Leinders et al., J. Nucl. Mater. 459
(2015) 135, https://doi.org/10.1016/j.jnucmat.2015.01.029).

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-1597

The VDOS curves are those at 600K of:

   "Combining density functional theory and Monte Carlo neutron transport
    calculations to study the phonon density of states of UO2 up to 1675 K
    by inelastic neutron scattering"
   G. Noguere, J. P. Scotta, S. Xu, A. Filhol, J. Ollivier, E. Farhi,
   Y. Calzavarra, S. Rols, B. Fak, J.-M. Zanotti and Q. Berrod
   Phys. Rev. B 102 (2020) 134312
   DOI: https://dx.doi.org/10.1103/PhysRevB.102.134312

The paper gives curves at 300, 350, 420, 600, 900, 1200 and 1675K. Data
files with each of them are at:

   https://github.com/mctools/ncrystal-extra/tree/HEAD/data/validated

With the curves at 300K, the mean squared displacement (msd) of U at 293K
is 8% lower (0.00249 against 0.00272Aa^2), and cross sections at 293K
change by less than 2%. The msd measured at 293K are 0.0039(5)Aa^2 for U
and 0.0062(8)Aa^2 for O [2], and those recommended from three later
diffraction studies 0.00279(13) and 0.00545(13)Aa^2 [3] (0.00272 and
0.00605Aa^2 with the curves at 600K).

NCrystal leaves out the magnetic scattering of neutrons by the U ions
(paramagnetic, and magnetic Bragg peaks below 30.4K). The total cross
section of sintered UO2 measured at room temperature is 7% above the
calculated one below the Bragg cut-off (2.05meV), and 1% below it from
there to 82meV (C. Rodriguez et al. 1967, EXFOR 30168002).

Both sites are cubic (m-3m and -43m), so their harmonic displacements are
isotropic (no uij). Above about 600K the O atoms are displaced along <111>
(anharmonic motion [2]), which NCMAT can not describe.

References:
 [1]: J. J. Huntzicker and E. F. Westrum, J. Chem. Thermodyn. 3 (1971) 61,
      https://doi.org/10.1016/S0021-9614(71)80067-8
 [2]: B. T. M. Willis, Proc. R. Soc. A 274 (1963) 134,
      https://doi.org/10.1098/rspa.1963.0118
 [3]: N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
      https://doi.org/10.1107/S0108767392006974
"""

def composer_300K():
    # The data file with the VDOS curves of Noguere et al. at 300K.
    comp = NC.NCMATComposer( str( matutils.subdir( 'input' ) / fn ) )
    comp.clear_comments()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         f'As {fn}, with the VDOS curves of Noguere et',
                         'al. 2020 at 300K (as in ncrystal-extra).' ] )
    info = NC.createInfo( str( matutils.subdir( 'input' ) / extra300 ) )
    for di in info.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(),
                               list( di.vdosOrigDensity() ) )
    return comp

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    matutils.write_ncmat( composer_300K(), fn300, where = 'output' )

if __name__ == '__main__':
    main()
