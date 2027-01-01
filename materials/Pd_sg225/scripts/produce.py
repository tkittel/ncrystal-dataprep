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



# Writes Pd_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008478, and the VDOS
# taken from Fig. 4 of the chapter Pd of Landolt-Boernstein III/13a). Also
# two candidates in output/, shown on the validation page: the VDOS of the
# force constants of Miiller and Brockhouse 1971 at 120K (Pd_sg225_mp1.ncmat)
# and at 296K (Pd_sg225_mp2.ncmat).

import csv
import functools
import textwrap

import NCrystal as NC

from ncdataprep import bvk, matutils

fn = 'Pd_sg225.ncmat'
fn_mp1 = 'Pd_sg225_mp1.ncmat'
fn_mp2 = 'Pd_sg225_mp2.ncmat'
a = 3.8898
mass = NC.atomDB( 'Pd' ).averageMassAMU()

# Neighbours n of Table 6 of Miiller and Brockhouse 1971 (units a/2), and
# the column of each model.
neighbour = { '1' : ( 1, 1, 0 ), '2' : ( 2, 0, 0 ), '3' : ( 2, 1, 1 ),
              '4' : ( 2, 2, 0 ), '5' : ( 3, 1, 0 ), '6' : ( 2, 2, 2 ),
              '7' : ( 3, 2, 1 ), '8' : ( 4, 0, 0 ) }
models = { 'MP1' : 'MP1_120K', 'MP2' : 'MP2_296K', 'MP2*' : 'MP2star_296K',
           'MP3' : 'MP3_673K', 'MP4' : 'MP4_853K' }

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def shells( key ):
    # Force constant matrices (N/m) of model key (MP1 to MP4) of Table 6
    # (dyn/cm), as springs (the sign of the table, checked by the branches
    # against the measured phonons).
    c = {}
    for r in table( 'miiller1971_table6.csv' ):
        n, comp = r['AFC'][0], r['AFC'][1:].lower()
        c.setdefault( n, {} )[comp] = 1e-3 * float( r[models[key]] )
    return [ bvk.shell( neighbour[n], **v ) for n, v in c.items() ]

@functools.cache
def model( key, n = 64 ):
    # Mesh energies and weights of a model on an n^3 mesh (64 for sums, 128
    # for the curves of the data files).
    return bvk.mesh_energies( shells( key ), mass, 'fcc', n, n // 8, 4 )

header = """
Palladium (Pd, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1828K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008478
   https://www.crystallography.net/cod/9008478.html

That entry (also AMCSD 0011155) has a=3.8898Aa. Entry 9012962 (Owen and
Yates 1933) has 3.8824kX (3.8902Aa) at 18C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9009820.html
   https://www.crystallography.net/cod/9012962.html
   https://www.materialsproject.org/materials/mp-2

The VDOS curve is the 296K curve of Fig. 4 (2.73 to 6.96THz) of:

   "Pd", H. R. Schober and P. H. Dederichs, Landolt-Boernstein - Group III
   Condensed Matter, Volume 13A (1981) 112
   DOI: https://dx.doi.org/10.1007/10201666_32

labelled there as calculated from the force constants fitted to the phonons
measured at 296K in [4]. The same chapter has curves at 120 and 853K. NCrystal
extends it below 2.73THz as E^2 (11% of the modes), as the values of Table 4
of the chapter also follow. Its mean squared displacement at 293K, 0.0055Aa^2,
is 3% below the 0.0057(8)Aa^2 measured by diffraction (B=0.45(6)Aa^2 [1]). Its
Debye temperature at 0K, 272K, matches the 274.5(2.5)K selected from heat
capacities [2]. Its entropy equals that of the spectrum of the force constants
fitted to the phonons at 120K in [4] within 0.03% at 120 and 296K, and is 0.9%
below that of their spectrum at 296K (Table 9 of [4]): its phonon energies are
1.3% above those measured at 296K, close to those at 120K. Against the
evaluated heat capacity of [3] less the electronic part (gamma=9.40mJ/(K^2
mol) [2]) its heat capacity is 2 to 6% below from 5 to 20K, within 2.3% from
20 to 60K and 1.5 to 3.4% above from 60 to 298K, where the electronic part
need not be gamma T, and where Cp - Cv (0.3% of Cv at 60K, 2.9% at 300K [4])
adds to the difference.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

Scattering lengths are taken as constant and absorption as 1/v, so the
resonance near 2.9eV is missing (measured total cross sections up to 2.8
times higher there).

References:
 [1]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [2]: G. T. Furukawa, M. L. Reilly and J. S. Gallagher, J. Phys. Chem.
      Ref. Data 3 (1974) 163, https://doi.org/10.1063/1.3253137
 [3]: J. W. Arblaster, Johnson Matthey Technol. Rev. 62 (2018) 48,
      https://doi.org/10.1595/205651318X696648
 [4]: A. P. Miiller and B. N. Brockhouse, "Crystal dynamics and electronic
      specific heats of palladium and copper", Can. J. Phys. 49 (1971) 704,
      https://doi.org/10.1139/p71-087
"""

intro_fc = """
Palladium (Pd, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1828K.

The structure is that of Pd_sg225.ncmat (Wyckoff 1963, COD 9008478,
a=3.8898Aa).

The VDOS curve was calculated for NCrystal from the force constants (eighth
neighbour Born-von Karman model {key}, Table 6) fitted to the phonons of
palladium measured at {T} in [1].
"""

note_fc = """
Its branches are within {rms} (rms) of the phonons measured at {T} in [1].
Its mean squared displacement at 293K is {msd}Aa^2, {dmsd} the 0.0057(8)Aa^2
measured by diffraction (B=0.45(6)Aa^2 [2]). Its Debye temperature at 0K is
{th0}K (274.5(2.5)K selected from heat capacities [3]). Against the evaluated
heat capacity of [4] less the electronic part (gamma=9.40mJ/(K^2 mol) [3]),
its heat capacity is {c520} from 5 to 20K and {c2060} from 20 to 60K.
"""

refs_fc = """
The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: A. P. Miiller and B. N. Brockhouse, "Crystal dynamics and electronic
      specific heats of palladium and copper", Can. J. Phys. 49 (1971) 704,
      https://doi.org/10.1139/p71-087
 [2]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [3]: G. T. Furukawa, M. L. Reilly and J. S. Gallagher, J. Phys. Chem.
      Ref. Data 3 (1974) 163, https://doi.org/10.1063/1.3253137
 [4]: J. W. Arblaster, Johnson Matthey Technol. Rev. 62 (2018) 48,
      https://doi.org/10.1595/205651318X696648
"""

# Numbers quoted in the headers (printed by scripts/plots.py), for each
# model: the rms of the branches against the phonons at its temperature,
# the msd at 293K against the measured one, the Debye temperature at 0K,
# the heat capacity against Arblaster less gamma T (range of the rows).
quoted = { 'MP1' : { 'T' : '120K', 'rms' : '1.5%', 'msd' : '0.00556',
                     'dmsd' : '2.4% below', 'th0' : '278',
                     'c520' : '4.2% below to 0.5% above',
                     'c2060' : '0.5 to 2.5% above' },
           'MP2' : { 'T' : '296K', 'rms' : '1.6%', 'msd' : '0.00568',
                     'dmsd' : '0.3% below', 'th0' : '273',
                     'c520' : '0.2% below to 2.1% above',
                     'c2060' : '2.1 to 5.3% above' } }

def fill( text ):
    # Paragraphs refilled to 78 columns (80 in the data file).
    return '\n\n'.join( textwrap.fill( p, 78 )
                         for p in text.strip( '\n' ).split( '\n\n' ) )

def main():
    # Only the header changes: the data lines stay as in the file of
    # NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header(
        src, header ), fn )
    for key, f in ( ( 'MP1', fn_mp1 ), ( 'MP2', fn_mp2 ) ):
        q = dict( quoted[key], key = key )
        text = '\n'.join( x.strip( '\n' ) + '\n' for x in (
            intro_fc.format( **q ), fill( note_fc.format( **q ) ), refs_fc ) )
        comp = NC.NCMATComposer()
        comp.add_comments( [ '<<disableautotitle>>', '',
                             *text.strip( '\n' ).split( '\n' ) ] )
        comp.set_cellsg_cubic( a, spacegroup = 225 )
        comp.set_atomsites( [ ( 'Pd', 0, 0, 0 ) ] )
        E, g = bvk.curve( model( key, 128 ) )
        comp.set_dyninfo_vdos( 'Pd', ( E[0], E[-1] ), g )
        matutils.write_ncmat( comp, f, where = 'output' )

if __name__ == '__main__':
    main()
