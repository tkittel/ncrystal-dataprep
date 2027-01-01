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


# Writes Zn_sg194.ncmat: structure of Wyckoff (1963, COD 9008522), the VDOS
# curve of the file in NCrystal 4.4.6, and the shape of the displacements
# (uij) measured at 300K by Nuss et al. (2010). Also output/ with the VDOS
# and uij of own DFPT calculation (scripts/dft.py) instead, for comparisons
# only (unstable, not proposed), and Zn_sg194_mp.ncmat with the VDOS of the
# Materials Project phonons of mp-79 (scripts/phonons.py) and the uij shape
# of Nuss et al., a candidate.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Zn_sg194.ncmat'
fn_mp = 'Zn_sg194_mp.ncmat'
cell = { 'a' : 2.6648, 'b' : 2.6648, 'c' : 4.9467, 'alpha' : 90,
         'beta' : 90, 'gamma' : 120 }
# U11 and U33 (Aa^2) at 300K of Nuss et al. 2010 (Table 2, first series),
# with U22=U11, U12=U11/2, U13=U23=0.
U11, U33 = 0.0110, 0.0269

header = """
Zinc (Zn, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 692K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Hexagonal closest packed, hcp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008522
   https://www.crystallography.net/cod/9008522.html
   (also AMCSD entry 0011200)

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012435.html
   https://www.crystallography.net/cod/9011599.html
   https://www.materialsproject.org/materials/mp-79

Its cell is within 0.05% of the one measured at 300K in [1].

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from the Born-von Karman curve in Figure 7 (Zn section) of:

   Landolt-B"ornstein - Group III Condensed Matter, Volume 13A 1981
   Metals: Phonon States. Electron States and Fermi Surfaces * Phonon
   States of Elements. Electron States and Fermi Surfaces of Alloys
   Editors: K.-H. Hellwege, J. L. Olsen
   ISBN: 978-3-540-09774-7 (Print) 978-3-540-38957-6 (Online)
   DOI: 10.1007/b19988

Its mean squared displacement (msd) at 293K (0.0150Aa^2) is about 6% below
the one measured in [1], but its rise from 100 to 300K matches the
measured one within 1% (an offset of about 0.0009Aa^2 remains). Its heat
capacity is within 2% of the measured one from 30 to 140K, less the
electronic part and Cp - Cv [2].

Known problem: from 1 to 25K the heat capacity is 6 to 186% above the
measured one less the electronic part [3] (11% at 20K, 40% at 10K, 141% at
4K), which a harmonic heat capacity can not be. The curve starts at
5.55meV, and NCrystal extends it below as E^2 (2.3% of the modes, but 23%
of the msd at 293K), with a Debye temperature at 0K of 228K against
325.4(3.5)K [3] (328K from elastic constants, H. M. Ledbetter, J. Phys.
Chem. Ref. Data 6 (1977) 1181).

The shape of the anisotropic displacements (uij) is that measured at 300K
in [1] (U33/U11=2.45). Only the shape is used, the magnitude of the
displacements follows from the VDOS curve.

References:
 [1]: J. Nuss, U. Wedig, A. Kirfel and M. Jansen, "The Structural Anomaly
      of Zinc: Evolution of Lattice Constants and Parameters of Thermal
      Motion in the Temperature Range of 40 to 500 K", Z. Anorg. Allg.
      Chem. 636 (2010) 309, https://doi.org/10.1002/zaac.200900460
 [2]: R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Tables 3
      and 4, https://doi.org/10.6028/NBS.MONO.21
 [3]: T. C. Cetas, J. C. Holste and C. A. Swenson, "Heat capacities from 1
      to 30 K of Zn, Cd, Sn, Bi, and Y", Phys. Rev. 182 (1969) 679,
      https://doi.org/10.1103/PhysRev.182.679
"""

dfpt_header = """
As the stdlib file, with the VDOS curve and the shape of the displacements
(uij, for 293K) of own DFPT calculation (Quantum ESPRESSO {qe}, PBE, SG15
pseudopotential at 80 Ry, measured cell, {k} k-points, {q} q-point
grid, Phonopy). Unstable at qz=c*/2: for comparisons only.
"""

mp_header = """
As the stdlib file, with the VDOS curve of the phonons of the Materials
Project (mp-79, VASP and pheasy, DFT, at its relaxed cell a={a:.4f}Aa,
c={c:.4f}Aa, no imaginary modes, Phonopy). The shape of the displacements
(uij) is that measured at 300K by J. Nuss et al., Z. Anorg. Allg. Chem. 636
(2010) 309, https://doi.org/10.1002/zaac.200900460, as in Zn_sg194.ncmat.
A candidate, for comparisons.
"""

def composer( text, uij ):
    c = NC.NCMATComposer()
    c.add_comments( [ '<<disableautotitle>>', '',
                      *text.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg( **cell, spacegroup = 194 )
    c.set_atomsites( [ ( 'Zn', 1 / 3, 2 / 3, 1 / 4, uij ) ] )
    return c

def main():
    c = composer( header, [ U11, U11, U33, U11 / 2, 0.0, 0.0 ] )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    c.set_dyninfo_vdos( 'Zn', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( c, fn )
    out = matutils.subdir( 'output' )
    ph = json.loads( ( out / 'phonons.json' ).read_text() )
    dft = ph['dft']
    h = dfpt_header.format( qe = dft['code'].split()[-1],
                            k = 'x'.join( map( str, dft['kgrid'] ) ),
                            q = 'x'.join( map( str, dft['qgrid'] ) ) )
    c = composer( h, [ float( f'{x:.4g}' ) + 0.0
                       for x in ph['sites']['Zn']['uij'] ] )
    c.set_dyninfo_vdos( 'Zn', *phonons.ncmat_vdos( out / 'vdos_qe.txt' ) )
    matutils.write_ncmat( c, fn, where = 'output' )
    mp = json.loads( ( out / 'phonons_mp.json' ).read_text() )
    c = composer( mp_header.format( a = mp['cell'][0], c = mp['cell'][2] ),
                  [ U11, U11, U33, U11 / 2, 0.0, 0.0 ] )
    c.set_dyninfo_vdos( 'Zn', *phonons.ncmat_vdos( out / 'vdos_mp.txt' ) )
    matutils.write_ncmat( c, fn_mp, where = 'output' )

if __name__ == '__main__':
    main()
