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



# Writes Cu_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008468, and the VDOS
# digitised from Fig. 4 of Nicklow et al. 1967), and the candidate
# output/Cu_sg225_nicklow49K.ncmat: the VDOS of the force constants that
# Nicklow et al. fitted to the phonons measured at 49K (Table II), with
# ncdataprep.bvk.

import csv
import functools
import textwrap

import NCrystal as NC

from ncdataprep import bvk, matutils

fn = 'Cu_sg225.ncmat'
fn_n49 = 'Cu_sg225_nicklow49K.ncmat'
a = 3.61496
mass = NC.atomDB( 'Cu' ).averageMassAMU()

# Table II of Nicklow et al. 1967: neighbour n (units a/2), and the
# component of each constant in the matrix ((alpha1, beta3, beta2), (beta3,
# alpha2, beta1), (beta2, beta1, alpha3)) as printed there. The others
# follow by symmetry (bvk.shell). The printed constants satisfy the
# restrictions of the axially symmetric model within their rounding.
neighbour = { 1 : ( 1, 1, 0 ), 2 : ( 2, 0, 0 ), 3 : ( 2, 1, 1 ),
              4 : ( 2, 2, 0 ), 5 : ( 3, 1, 0 ), 6 : ( 2, 2, 2 ) }
component = { 'alpha1' : 'xx', 'alpha2' : 'yy', 'alpha3' : 'zz',
              'beta1' : 'yz', 'beta2' : 'xz', 'beta3' : 'xy' }

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def shells( T ):
    # Force constant matrices (N/m) of the model fitted at T (49 or 298K) of
    # Table II (dyn/cm), as springs (the sign of the table, checked by the
    # branches against the measured phonons). All printed constants are
    # used, those fixed by the restrictions included.
    c = {}
    for r in table( 'nicklow1967_table2.csv' ):
        n = int( r['neighbor'] )
        c.setdefault( n, {} )[component[r['constant'].split( '^' )[0]]] = (
            1e-3 * float( r[f'fc_{T}K'] ) )
    return [ bvk.shell( neighbour[n], **v ) for n, v in c.items() ]

@functools.cache
def model( T, n = 64 ):
    # Mesh energies and weights of a model on an n^3 mesh (64 for sums, 128
    # for the curve of the data file).
    return bvk.mesh_energies( shells( T ), mass, 'fcc', n, n // 8, 4 )

header = """
Copper (Cu, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1358K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008468
   https://www.crystallography.net/cod/9008468.html

That entry (also AMCSD 0011145) has a=3.61496Aa. Entry 9013014 (Suh et al.
1988) has 3.613Aa at 293K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/5000216.html
   https://www.crystallography.net/cod/9013014.html
   https://www.materialsproject.org/materials/mp-30

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 4 (the 298K curve) of:

   "Phonon Frequencies in Copper at 49 and 298K"
   R. M. Nicklow, G. Gilat, H. G. Smith, L. J. Raubenheimer and M. K.
   Wilkinson, Phys. Rev. 164 (1967) 922
   https://doi.org/10.1103/PhysRev.164.922

a calculation with the force constants (sixth neighbour axially symmetric
model) fitted to the phonons measured at 298K. Its mean squared
displacement at 293K, 0.0069Aa^2, is 5% below the 0.0072(1)Aa^2 measured by
diffraction (B=0.57(1)Aa^2 [1]). The entropy of NIST-JANAF at 298K (table
Cu-001, less the electronic part) implies phonon energies within 0.2% of it.
The phonons are about 1% too soft when cold: from 2 to 60K the harmonic
heat capacity of the curve is 2.6 to 4.3% above the measured one [2] and
the copper reference equation [3] (less the electronic part). The entropy
measured at 298K [2] implies phonon energies within 0.1% of it. The force
constants fitted in the same publication to the phonons measured at 49K give
a heat capacity within 0.6% of the measured one from 30 to 100K, and 0.8 to
2.7% below the reference equation from 2 to 25K, but phonon energies 1.2%
too high at 298K by the entropy.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [2]: R. Stevens and J. Boerio-Goates, "Heat capacity of copper on the
      ITS-90 temperature scale using adiabatic calorimetry", J. Chem.
      Thermodyn. 36 (2004) 857, https://doi.org/10.1016/j.jct.2004.06.008
 [3]: G. K. White and S. J. Collocott, "Heat capacity of reference
      materials: Cu and W", J. Phys. Chem. Ref. Data 13 (1984) 1251,
      https://doi.org/10.1063/1.555728
"""

intro_n49 = """
Copper (Cu, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1358K.

The structure is that of Cu_sg225.ncmat (Wyckoff 1963, COD 9008468,
a=3.61496Aa).

The VDOS curve was calculated for NCrystal from the force constants (sixth
neighbour axially symmetric Born-von Karman model, Table II) fitted to the
phonons of copper measured at 49K in [1].
"""

note_n49 = """
Its branches are within {rms} (rms) of the phonons measured at 49K in [1]. Its
Debye temperature at 0K is {th0}K ({th_ref}K from the copper reference
equation [2]). Against the heat capacity measured by adiabatic calorimetry
[3], less the electronic part (gamma=0.69434mJ/(K^2 mol) [2]) and Cp - Cv,
its heat capacity is {c1630} at 16 to 30K, {c3060} at 30 to 60K and {c60100}
at 60 to 100K, and {cref} the reference equation from 4 to 25K ({cref2} at
2K). The phonons
are stiffer than at room temperature: its mean squared displacement at 293K
is {msd}Aa^2, {dmsd} below the 0.0072(1)Aa^2 measured by diffraction
(B=0.57(1)Aa^2 [4]), and the entropy measured at 298K [3] implies phonon
energies {ds298} lower.
"""

refs_n49 = """
The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: R. M. Nicklow, G. Gilat, H. G. Smith, L. J. Raubenheimer and M. K.
      Wilkinson, "Phonon frequencies in copper at 49 and 298K", Phys. Rev.
      164 (1967) 922, https://doi.org/10.1103/PhysRev.164.922
 [2]: G. K. White and S. J. Collocott, "Heat capacity of reference
      materials: Cu and W", J. Phys. Chem. Ref. Data 13 (1984) 1251,
      https://doi.org/10.1063/1.555728
 [3]: R. Stevens and J. Boerio-Goates, "Heat capacity of copper on the
      ITS-90 temperature scale using adiabatic calorimetry", J. Chem.
      Thermodyn. 36 (2004) 857, https://doi.org/10.1016/j.jct.2004.06.008
 [4]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

# Numbers quoted in the header of the candidate (printed by
# scripts/plots.py): the rms of its branches against the phonons at 49K,
# its Debye temperature at 0K and that of the reference equation, its heat
# capacity against Stevens and Boerio-Goates by range and against the
# reference equation, its msd at 293K, and the phonon energies implied by
# the measured entropy at 298K.
quoted_n49 = { 'rms' : '1.2%', 'th0' : '346', 'th_ref' : '344.5',
               'c1630' : '1.6% below', 'c3060' : '0.5% above',
               'c60100' : '0.6% above', 'cref' : '0.6 to 2.7% below',
               'cref2' : '0.5% above',
               'msd' : '0.00668', 'dmsd' : '7.5%', 'ds298' : '1.2%' }

def fill( text ):
    # Paragraphs refilled to 78 columns (80 in the data file).
    return '\n\n'.join( textwrap.fill( p, 78 )
                         for p in text.strip( '\n' ).split( '\n\n' ) )

def main():
    # The data lines of Cu_sg225.ncmat stay as in the file of NCrystal
    # 4.4.6, only the header changes. The candidate goes to output/.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    text = '\n'.join( x.strip( '\n' ) + '\n' for x in (
        intro_n49, fill( note_n49.format( **quoted_n49 ) ), refs_n49 ) )
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 225 )
    comp.set_atomsites( [ ( 'Cu', 0, 0, 0 ) ] )
    E, g = bvk.curve( model( 49, 128 ) )
    comp.set_dyninfo_vdos( 'Cu', ( E[0], E[-1] ), g )
    matutils.write_ncmat( comp, fn_n49, where = 'output' )

if __name__ == '__main__':
    main()
