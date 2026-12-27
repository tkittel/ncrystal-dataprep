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


# Writes results/Na_sg229.ncmat: the header rewritten, the data lines as in
# the file of NCrystal 4.4.6 (cell of Wyckoff 1963, COD 9008545, and the VDOS
# curve at 90K of Landolt-Boernstein). Also a candidate in output/ (not
# proposed, shown on the validation page): that curve with its energies
# scaled to the entropy at 298.15K evaluated by Alcock et al. (1994).

import NCrystal as NC

from ncdataprep import matutils

fn = 'Na_sg229.ncmat'
fn_scaled = 'Na_sg229_scaled.ncmat'
a = 4.2906

# Energy scale of the candidate: exp of the mean change of ln(E) of the
# phonons that the entropy of Alcock et al. at 298.15K implies (-6.5%, from
# plots.py), rounded.
scale = 0.937

header = """
Sodium (Na, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 35 to 371K: on cooling below
about 35K it transforms in part to a close-packed phase [1].

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008545
   https://www.crystallography.net/cod/9008545.html

That entry has a=4.2906Aa at 293K (0.4291nm at 298K is adopted in [1]).
NCrystal does not model thermal expansion: at 78K a=4.235Aa (Barrett 1956,
entry 9011002 below), 1.3% smaller.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011002.html
   https://www.materialsproject.org/materials/mp-127

{vdos}

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IA elements", J. Phys. Chem. Ref. Data 23
      (1994) 385, https://doi.org/10.1063/1.555945
 [2]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

vdos_ref = """
   H. R. Schober and P. H. Dederichs, "Na", in Landolt-Boernstein - Group
   III Condensed Matter, Volume 13A (1981), p. 92, Metals: Phonon States
   of Elements. Electron States and Fermi Surfaces of Alloys. Editors:
   K.-H. Hellwege, J. L. Olsen
   DOI: https://dx.doi.org/10.1007/10201666_28
"""

vdos_old = """
The VDOS curve at 90K was taken from:
{ref}
The entropies evaluated in [1] show that its phonon energies are right
from 50 to 100K, but 2.8% too high at 200K and 6.5% at 298K
(anharmonicity and thermal expansion). The measured Debye-Waller factor
at 293K, B=7.9(2)Aa^2 [2], gives a mean squared displacement of
0.100(3)Aa^2, this curve 0.081Aa^2 (19% less). With its energies scaled
by 0.937, the curve would fit the entropy at 298K and give 0.092Aa^2,
with Bragg cross sections at 293K 14%, 13% and 6% lower at 1, 2 and 4Aa
wavelength, but would be too soft below 200K (Bragg cross sections 11%
lower at 80K and 1Aa). Matching the measured Debye-Waller factor would
need energies 10% lower.
"""

vdos_new = """
The VDOS curve is that at 90K of:
{ref}
with its energies scaled by {scale}, to fit the entropy at 298K evaluated
in [1]. Below 200K it is too soft: at 50 to 100K the entropy implies
energies 5 to 6% higher. Its mean squared displacement at 293K,
0.092Aa^2, is 8% below that of the measured Debye-Waller factor,
B=7.9(2)Aa^2 [2] (0.100(3)Aa^2).
"""

def composer( vdos ):
    comp = NC.NCMATComposer()
    h = header.replace( '{vdos}', vdos.strip( '\n' ) )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Na', 0, 0, 0 ) ] )
    return comp

def main():
    # Only the header changes: the data lines stay as in the earlier file.
    src = matutils.subdir( 'input' ) / fn
    h = header.replace( '{vdos}', vdos_old.format(
        ref = vdos_ref.strip( '\n' ) ).strip( '\n' ) )
    matutils.write_ncmat_text( matutils.with_header( src, h ), fn )
    info = NC.createInfo( str( src ) )
    di = info.dyninfos[0]
    e0, e1 = di.vdosOrigEgrid()
    comp = composer( vdos_new.format( ref = vdos_ref.strip( '\n' ),
                                      scale = scale ) )
    comp.set_dyninfo_vdos( 'Na', ( scale * e0, scale * e1 ),
                           di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn_scaled, where = 'output' )

if __name__ == '__main__':
    main()
