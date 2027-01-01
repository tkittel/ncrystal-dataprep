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
# curve at 90K of Landolt-Boernstein). Also two candidates in output/ (not
# applied, shown on the validation page): the VDOS of the Born-von Karman
# force constants measured at 296K by Millington and Squires (1971), and
# the curve of the file with its energies scaled to the entropy at 298.15K
# evaluated by Alcock et al. (1994).

import csv
import functools

import NCrystal as NC

from ncdataprep import bvk, matutils

fn = 'Na_sg229.ncmat'
fn_scaled = 'Na_sg229_scaled.ncmat'
fn_bvk = 'Na_sg229_bvk296.ncmat'
a = 4.2906
mass = 22.98977

# Energy scale of the candidate: the factor by which the energies of the
# curve must be scaled for its entropy to equal that of Alcock et al. at
# 298.15K (0.936, from plots.py), rounded (the scaled curve is within 0.1%
# in energy).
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
from 50 to 100K, but 2.9% too high at 200K and 6.4% at 298K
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
energies 6.6 to 7.5% higher. Its mean squared displacement at 293K,
0.092Aa^2, is 8% below that of the measured Debye-Waller factor,
B=7.9(2)Aa^2 [2] (0.100(3)Aa^2).
"""

vdos_bvk = """
The VDOS curve was calculated (on a 192^3 mesh) from the Born-von Karman
force constants to fifth neighbours of:

   A. J. Millington and G. L. Squires, "Measurements of the frequencies of
   the normal modes in sodium", J. Phys. F 1 (1971) 244 (Table 1),
   https://doi.org/10.1088/0305-4608/1/3/306

fitted to phonons measured by neutron scattering at 296K, with the
elastic constants as constraint (fourth neighbour yy taken as -58 dyn/cm,
printed without sign). It fits the entropy evaluated in [1] at 298K
within 0.8% in phonon energy (the uncertainty of that entropy, 0.3J/(K
mol), is 1.2% in energy, and the 90K curve of Na_sg229.ncmat of NCrystal
4.4.6 is 6.4% too high), but is too soft at lower temperatures: energies
4.6% too low at 200K and 8 to 13% from 30 to 100K by the entropy, heat
capacity 63% above that of [1] at 10K and 13% at 30K, Debye temperature
at 0K 126K against 157(2)K adopted in [1] (the phonons stiffen on
cooling). Its mean squared displacement at 293K, {msd:.3f}Aa^2, is
{dev:.0f}% above that of the measured Debye-Waller factor, B=7.9(2)Aa^2 [2]
(0.100(3)Aa^2, from two X-ray studies).
"""

def millington_shells( col = 'T296K_constrained' ):
    # Force constant matrices (N/m) of Table 1 of Millington and Squires
    # 1971 (dyn/cm), with the two misprints of the table corrected: the
    # second element of neighbour 2 is yy, and neighbour 4 yy at 296K with
    # constraints is -58 (printed 58).
    f = matutils.subdir( 'input' ) / 'millington1971_table1.csv'
    rows = csv.DictReader( r for r in f.read_text().splitlines()
                           if not r.startswith( '#' ) )
    c = {}
    for r in rows:
        v = float( r[col] )
        if ( r['neighbour'], r['element'] ) == ( '4', 'yy' ) and \
                col == 'T296K_constrained':
            v = -abs( v )
        el = 'yy' if ( r['neighbour'], r['element'] ) == ( '2', 'xy' ) \
            else r['element']
        c[r['neighbour'] + el] = 1e-3 * v
    return [ bvk.shell( ( 1, 1, 1 ), xx = c['1xx'], xy = c['1xy'] ),
             bvk.shell( ( 2, 0, 0 ), xx = c['2xx'], yy = c['2yy'] ),
             bvk.shell( ( 2, 2, 0 ), xx = c['3xx'], zz = c['3zz'],
                        xy = c['3xy'] ),
             bvk.shell( ( 3, 1, 1 ), xx = c['4xx'], yy = c['4yy'],
                        yz = c['4yz'], xz = c['4xz'] ),
             bvk.shell( ( 2, 2, 2 ), xx = c['5xx'], xy = c['5xy'] ) ]

@functools.cache
def millington_model( n = 64, col = 'T296K_constrained' ):
    # Mesh energies and weights on an n^3 mesh (64 for sums such as the msd,
    # 192 for the curve of the data file).
    return bvk.mesh_energies( millington_shells( col ), mass, 'bcc', n,
                              n // 8, 4 )

def composer( vdos ):
    comp = NC.NCMATComposer()
    h = header.replace( '{vdos}', vdos.strip( '\n' ) )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Na', 0, 0, 0 ) ] )
    return comp

def main():
    # results/: only the header changes, the data lines are those of the
    # file of NCrystal 4.4.6.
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
    msd = bvk.msd( millington_model(), mass, 293.0 )
    E, g = bvk.curve( millington_model( 192 ) )
    comp = composer( vdos_bvk.format( msd = msd, dev = 100 * (
        msd / ( 7.9 / ( 8 * 3.141592653589793**2 ) ) - 1 ) ) )
    comp.set_dyninfo_vdos( 'Na', ( E[0], E[-1] ), g )
    matutils.write_ncmat( comp, fn_bvk, where = 'output' )

if __name__ == '__main__':
    main()
