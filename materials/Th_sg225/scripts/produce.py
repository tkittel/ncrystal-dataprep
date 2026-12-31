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
# curve of Korshunov 1985). Proposed for the maintainer (output/): the same
# structure with the VDOS of the seventh neighbour Born-von Karman model of
# Reese, Sinha and Peterson 1973 (Table III, fitted to the phonons they
# measured at room temperature), computed here.

import csv
import functools

from ncdataprep import bvk, matutils

fn = 'Th_sg225.ncmat'
mass = 232.04 # amu (1973 atomic weight 232.038)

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
Its phonon energies are too low below room temperature: by the heat
capacities and entropies measured in [2], less the electronic part
(gamma=4.69mJ/(K^2 mol) [3]), by 4.9 to 6.2% at 50 to 100K, and its
harmonic heat capacity exceeds the measured one by 19.9% at 20K, 8.3% at
30K and 4.6% at 50K. Its Debye temperature at 0K is 139K, against 163.3K
from calorimetry (Gordon et al., as quoted in [3]). Its mean squared
displacement at 293K, 0.0103Aa^2, is 12% above that of the force
constants fitted to the dispersion measured at room temperature [3]
(0.0092Aa^2), which give Bragg cross sections at 293K 12%, 9% and 7%
higher at 0.5, 0.8 and 1Aa wavelength. Total cross sections change by
less than 0.2%.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: J. K. Fink, M. G. Chasanov and L. Leibowitz, "Thermophysical
      properties of thorium and uranium systems for use in reactor
      safety analysis", report ANL-CEN-RSD-77-1 (1977),
      https://doi.org/10.2172/5291605
 [2]: R. E. Skochdopole, "Low temperature heat capacities of thorium,
      gadolinium and erbium", thesis, Iowa State College (1954),
      https://doi.org/10.31274/rtd-180813-14191
 [3]: R. A. Reese, S. K. Sinha and D. T. Peterson, "Phonon spectrum of
      thorium", Phys. Rev. B 8 (1973) 1332,
      https://doi.org/10.1103/PhysRevB.8.1332
"""

vdos_reese = """
The VDOS curve was calculated for NCrystal from the force constants of the
seventh neighbour Born-von Karman model fitted to the phonons measured by
inelastic neutron scattering at room temperature, Table III of:

   "Phonon spectrum of thorium"
   R. A. Reese, S. K. Sinha and D. T. Peterson
   Phys. Rev. B 8 (1973) 1332
   https://doi.org/10.1103/PhysRevB.8.1332

The 89 phonon frequencies of their Table I are within 3.3% (rms) of the
model. Its Debye temperature at 0K is 158K, against 163.3K from
calorimetry (Gordon et al., as quoted in [3]): phonons measured at room
temperature are softer than at low temperatures, so its harmonic heat
capacity exceeds the measured one [2], less the electronic part
(gamma=4.69mJ/(K^2 mol) [3]), by 13.8% at 20K and 3.7% at 50K. By the
measured entropy its phonon energies are 4.3% too low at 100K and 1.7%
at 298K. Its mean squared displacement at 293K is 0.0092Aa^2. No
measured Debye-Waller factor of Th was found.
"""

def reese_shells():
    # Force constant matrices (N/m, from 1e4 dyn/cm) of the seventh neighbour
    # model of Table III of Reese et al. 1973, in the notation of Squires
    # (alpha_i: xx, yy, zz, beta_i: yz, xz, xy of the neighbour at a/2
    # (l,m,n)), components not printed equal by symmetry or zero.
    f = matutils.subdir( 'input' ) / 'reese1973_tableIII.csv'
    rows = csv.DictReader( r for r in f.read_text().splitlines()
                           if not r.startswith( '#' ) )
    c = { ( r['parameter'][0] + r['subscript'], r['neighbour (lmn)'] ) :
          10 * float( r['value (10^4 dyn/cm)'] ) for r in rows }
    def k( n, **comp ):
        return bvk.shell( tuple( int( x ) for x in n ),
                          **{ x : c[ y, n ] for x, y in comp.items() } )
    return [ k( '110', xx = 'a1', zz = 'a3', xy = 'b3' ),
             k( '200', xx = 'a1', yy = 'a3' ),
             k( '211', xx = 'a1', yy = 'a2', yz = 'b1', xz = 'b2',
                xy = 'b2' ),
             k( '220', xx = 'a1', zz = 'a3', xy = 'b3' ),
             k( '310', xx = 'a1', yy = 'a2', zz = 'a3', xy = 'b3' ),
             k( '222', xx = 'a1', yz = 'b1', xz = 'b1', xy = 'b1' ),
             k( '321', xx = 'a1', yy = 'a2', zz = 'a3', yz = 'b1',
                xz = 'b2', xy = 'b3' ) ]

@functools.cache
def reese_model( n = 64 ):
    # Mesh energies and weights of the model on an n^3 mesh (64 for sums such
    # as the msd, 192 for the curve of the data file).
    return bvk.mesh_energies( reese_shells(), mass, 'fcc', n, n // 8, 4 )

def main():
    # results/: only the header changes, the data lines stay as in the file
    # of NCrystal 4.4.6. output/: the proposed file.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    import NCrystal as NC
    E, g = bvk.curve( reese_model( 192 ) )
    i = header.index( 'The VDOS curve was extracted' )
    j = header.index( 'The site is cubic' )
    h = header[:i] + vdos_reese.lstrip( '\n' ) + '\n' + header[j:]
    c = NC.NCMATComposer()
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( 5.0843, spacegroup = 225 )
    c.set_atomsites( [ ( 'Th', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Th', ( E[0], E[-1] ), g )
    matutils.write_ncmat( c, fn, where = 'output' )

if __name__ == '__main__':
    main()
