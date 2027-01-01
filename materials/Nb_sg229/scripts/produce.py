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


# Writes results/Nb_sg229.ncmat: the data file of NCrystal 4.4.6 with its
# header rewritten (structure of Wyckoff 1963, COD 9008546, and the VDOS
# tabulated by Schober and Dederichs in Landolt-Boernstein III/13a). For
# comparison (output/): the VDOS of the seventh neighbour Born-von Karman
# model of Powell, Martel and Woods 1977 (Table 9, fitted to the phonons
# measured at 296K), computed here.

import csv
import functools

from ncdataprep import bvk, matutils

fn = 'Nb_sg229.ncmat'
fn_bvk = 'Nb_sg229_bvk_powell1977.ncmat'
mass = 92.906 # amu (as in Sears and Shelley 1991)

header = """
Niobium (Nb, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 2745K [1].

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Body centered cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008546
   https://www.crystallography.net/cod/9008546.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-75

The VDOS curve is the phonon spectrum at 296K tabulated in Table 5 of:

   "Nb", H. R. Schober and P. H. Dederichs, in Landolt-Boernstein, Group
   III Condensed Matter, Volume 13A (1981) 96-103
   DOI: https://dx.doi.org/10.1007/10201666_29

calculated there from the eighth neighbour Born-von Karman fit of [2] to the
phonons measured by inelastic neutron scattering at 296K. It is taken from
1.25THz (5.17meV), below which NCrystal extends it as E^2.

The curve is probably a few % too soft. Its mean squared displacement at
293K, 0.00664Aa^2 (B=0.524Aa^2), exceeds the measured B=0.49(2)Aa^2 by 7% [3]
(1.7 standard deviations), and its harmonic heat capacity equals the measured
Cp [1] within 0.3% from 50 to 120K, so it exceeds the lattice part by 4.7 to
7.8% from 50 to 298K once the electronic part (gamma=7.81 mJ/(K^2 mol) at low
temperatures [1]) is removed. The measured entropy [1] less the electronic
part then implies phonon energies 3% higher than those of the curve at 100K
and 8% at 298K (the latter would lower the msd at 293K by 13%). How much
depends on the electronic heat capacity over 50K, which is expected to be
lower than gamma T as the electron-phonon enhancement of gamma fades on
heating. Phonons 3.6% stiffer, which match the measured B, would raise the
Bragg cross section by 3.0% at 1Aa wavelength (5.9% at 0.6Aa), but change the
total cross section by less than 0.3%. The seventh neighbour force constants
fitted to the phonons measured at 296K [4] (220 frequencies within 2.9% rms)
give nearly the same curve: same mean energy (18.0meV), msd at 293K 1.7%
lower, heat capacity 1.3% lower at 20K and within 0.5% from 30 to 298K. So
the measured phonons do not support a stiffer curve at room temperature.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: J. W. Arblaster, "The Thermodynamic Properties of Niobium", J. Phase
      Equilib. Diffus. 38 (2017) 707,
      https://doi.org/10.1007/s11669-017-0557-4
 [2]: Y. Nakagawa and A. D. B. Woods, "Lattice Dynamics of Niobium", Phys.
      Rev. Lett. 11 (1963) 271, https://doi.org/10.1103/PhysRevLett.11.271
 [3]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [4]: B. M. Powell, P. Martel and A. D. B. Woods, "Phonon properties of
      niobium, molybdenum, and their alloys", Can. J. Phys. 55 (1977) 1601,
      https://doi.org/10.1139/p77-204
"""

vdos_bvk = """
The VDOS curve was calculated for NCrystal from the force constants of the
seventh neighbour Born-von Karman model fitted to the phonons measured by
inelastic neutron scattering at 296K, Table 9 (column Nb) of:

   "Phonon properties of niobium, molybdenum, and their alloys"
   B. M. Powell, P. Martel and A. D. B. Woods
   Can. J. Phys. 55 (1977) 1601
   https://doi.org/10.1139/p77-204

The 220 phonon frequencies of their Table 1 are within 2.9% (rms) of the
model. Its mean squared displacement at 293K is 0.00653Aa^2 (B=0.516Aa^2),
against the measured B=0.49(2)Aa^2 [3].
"""

def powell_shells():
    # Force constant matrices (N/m) of the seventh neighbour model of Table 9
    # (column Nb) of Powell et al. 1977, notation of Woods et al. 1962: the
    # neighbour at a/2 (h,k,l) with the components named in the table (e.g.
    # alpha4(xx)), the others equal by symmetry or zero.
    f = matutils.subdir( 'input' ) / 'powell1977_table9.csv'
    rows = csv.DictReader( r for r in f.read_text().splitlines()
                           if not r.startswith( '#' ) )
    c = { r['force constant'].split( '(' )[0] : float( r['Nb (N/m)'] )
          for r in rows }
    return [ bvk.shell( ( 1, 1, 1 ), xx = c['alpha1'], xy = c['beta1'] ),
             bvk.shell( ( 2, 0, 0 ), xx = c['alpha2'], yy = c['beta2'] ),
             bvk.shell( ( 2, 2, 0 ), xx = c['alpha3'], zz = c['beta3'],
                        xy = c['gamma3'] ),
             bvk.shell( ( 3, 1, 1 ), xx = c['alpha4'], yy = c['beta4'],
                        yz = c['gamma4'], xy = c['delta4'] ),
             bvk.shell( ( 2, 2, 2 ), xx = c['alpha5'], xy = c['beta5'] ),
             bvk.shell( ( 4, 0, 0 ), xx = c['alpha6'], yy = c['beta6'] ),
             bvk.shell( ( 1, 3, 3 ), xx = c['alpha7'], yy = c['beta7'],
                        yz = c['gamma7'], xy = c['delta7'] ) ]

@functools.cache
def powell_model( n = 64 ):
    # Mesh energies and weights of the model on an n^3 mesh (64 for sums such
    # as the msd, 192 for the curve of the data file).
    return bvk.mesh_energies( powell_shells(), mass, 'bcc', n, n // 8, 4 )

def main():
    # results/: only the header changes, the data lines stay as in NCrystal
    # 4.4.6. output/: the curve of the force constants of Powell et al.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    import NCrystal as NC
    E, g = bvk.curve( powell_model( 192 ) )
    i = header.index( 'The VDOS curve is the phonon' )
    j = header.index( 'The site is cubic' )
    h = header[:i] + vdos_bvk.lstrip( '\n' ) + '\n' + header[j:]
    c = NC.NCMATComposer()
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( 3.3004, spacegroup = 229 )
    c.set_atomsites( [ ( 'Nb', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Nb', ( E[0], E[-1] ), g )
    matutils.write_ncmat( c, fn_bvk, where = 'output' )

if __name__ == '__main__':
    main()
