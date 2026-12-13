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


# Writes Zn_sg194.ncmat: structure of Wyckoff (1963, COD 9008522), and the
# VDOS and the shape of the displacements (uij) of own DFPT calculation
# (scripts/dft.py).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Zn_sg194.ncmat'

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

The VDOS curve and the shape of the anisotropic displacements (uij, for
293K) were calculated for NCrystal with Density Functional Perturbation
Theory (DFPT) as implemented in Quantum ESPRESSO {qe}, with the PBE
functional and an SG15 norm-conserving pseudopotential (80 Ry cutoff),
for the measured cell (PBE does not reproduce c/a of Zn), with a {k}
k-point mesh and force constants from a {q} q-point grid, and analysed with
Phonopy. Only the shape of the displacements is used, their magnitude
follows from the VDOS curve.
"""

def main():
    out = matutils.subdir( 'output' )
    ph = json.loads( ( out / 'phonons.json' ).read_text() )
    dft = ph['dft']
    c = NC.NCMATComposer()
    h = header.format( qe = dft['code'].split()[-1],
                       k = 'x'.join( map( str, dft['kgrid'] ) ),
                       q = 'x'.join( map( str, dft['qgrid'] ) ) )
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg( a = 2.6648, b = 2.6648, c = 4.9467, alpha = 90,
                  beta = 90, gamma = 120, spacegroup = 194 )
    uij = [ float( f'{x:.4g}' ) + 0.0 for x in ph['sites']['Zn']['uij'] ]
    c.set_atomsites( [ ( 'Zn', 1 / 3, 2 / 3, 1 / 4, uij ) ] )
    egrid, dens = phonons.ncmat_vdos( out / 'vdos_qe.txt' )
    c.set_dyninfo_vdos( 'Zn', egrid, dens )
    matutils.write_ncmat( c, fn )

if __name__ == '__main__':
    main()
