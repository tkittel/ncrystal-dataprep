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


# Writes results/Cr_sg229.ncmat: the data file of NCrystal 4.4.6 with its
# header rewritten (structure of Wyckoff 1963, COD 9008531, and the VDOS
# tabulated by Schober and Dederichs in Landolt-Boernstein III/13a). Also,
# as a check of that curve, output/Cr_sg229_bvk_shaw1971.ncmat: the same
# structure with the VDOS recomputed from the force constants of Shaw and
# Muhlestein 1971 (scripts/bvkmodel.py), not adopted (see README.md).

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils

fn = 'Cr_sg229.ncmat'
fn_bvk = 'Cr_sg229_bvk_shaw1971.ncmat'
a = 2.8839

header = """
Chromium (Cr, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 2135K [1]. Below its Neel
point at 311.5K [1] chromium is antiferromagnetic (an incommensurate spin
density wave): NCrystal does not model magnetic scattering.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Body centered cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008531
   https://www.crystallography.net/cod/9008531.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/5000220.html
   https://www.materialsproject.org/materials/mp-90

The lattice parameter, a=2.8839Aa, is that of the powder pattern of H. E.
Swanson, N. T. Gilfrich and G. M. Ugrinic, NBS Circular 539 (1955),
Crystallography Open Database entry 5000220.

The VDOS curve is the phonon spectrum at 300K tabulated in Table 3 of:

   "Cr", H. R. Schober and P. H. Dederichs, in Landolt-Boernstein, Group
   III Condensed Matter, Volume 13A (1981) 39-43
   DOI: https://dx.doi.org/10.1007/10201666_13

calculated there from the fourth neighbour Born-von Karman fit of [2] to the
phonons measured by inelastic neutron scattering at 300K. It is taken from
2.5THz (10.34meV), below which NCrystal extends it as E^2. Its mean squared
displacement at 293K, 0.00337Aa^2 (B=0.266Aa^2), agrees with the measured
B=0.26(1)Aa^2 [3], and from 50 to 298K the measured entropy [1], less the
electronic part (gamma=1.42mJ/(K^2 mol) [1]), implies phonon energies within
2.0% of those of the curve. Its harmonic heat capacity exceeds the measured
Cp [1] by up to 3.7% (at 70K) from 50 to 135K, a sign that the phonons are a
few % stiffer there than at 300K.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: J. W. Arblaster, "Thermodynamic Properties of Chromium", J. Phase
      Equilib. Diffus. 46 (2025) 8,
      https://doi.org/10.1007/s11669-024-01144-5
 [2]: W. M. Shaw and L. D. Muhlestein, "Investigation of the Phonon
      Dispersion Relations of Chromium by Inelastic Neutron Scattering",
      Phys. Rev. B 4 (1971) 969, https://doi.org/10.1103/PhysRevB.4.969
 [3]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

header_bvk = """
Chromium (Cr, bcc, cubic, SG-229 / Im-3m), for comparison only: the
structure of Cr_sg229.ncmat with the VDOS curve recomputed for NCrystal
from the force constants of the fourth neighbour Born-von Karman model
fitted to the phonons measured by inelastic neutron scattering at room
temperature, Table I of:

   "Investigation of the Phonon Dispersion Relations of Chromium by
    Inelastic Neutron Scattering"
   W. M. Shaw and L. D. Muhlestein
   Phys. Rev. B 4 (1971) 969
   https://doi.org/10.1103/PhysRevB.4.969

the model whose spectrum, tabulated in Landolt-Boernstein III/13A,
Cr_sg229.ncmat holds from 2.5THz. Its Debye temperature at 0K is
{theta0:.0f}K and its mean squared displacement at 293K {msd:.5f}Aa^2
(B={b:.3f}Aa^2), against B=0.26(1)Aa^2 measured (N. M. Butt et al., Acta
Cryst. A44 (1988) 396).
"""

def bvk_curve():
    # The VDOS curve of output/vdos_shaw1971.txt (scripts/bvkmodel.py).
    return np.loadtxt( matutils.subdir( 'output' ) / 'vdos_shaw1971.txt',
                       unpack = True )

def bvk_file( E, g ):
    # Composer of the comparison file with the VDOS curve (E, g).
    def comp( text ):
        c = NC.NCMATComposer()
        c.add_comments( [ '<<disableautotitle>>', '',
                          *text.strip( '\n' ).split( '\n' ) ] )
        c.set_cellsg_cubic( a, spacegroup = 229 )
        c.set_atomsites( [ ( 'Cr', 0, 0, 0 ) ] )
        c.set_dyninfo_vdos( 'Cr', ( E[0], E[-1] ), g )
        return c
    msd = NC.directMultiCreate( comp( 'x' ).create_ncmat(), 'temp=293K'
                                ).info.atominfos[0].msd
    th = compare.theta0( *compare.full_curve( ( E[0], E[-1] ), g ) )
    return comp( header_bvk.format( msd = msd, b = 8 * np.pi**2 * msd,
                                    theta0 = th ) )

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    matutils.write_ncmat( bvk_file( *bvk_curve() ), fn_bvk, where = 'output' )

if __name__ == '__main__':
    main()
