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


# Writes results/Al_sg225.ncmat: structure of Wyckoff (1963, COD 9008460)
# and the VDOS curve of the file in NCrystal 4.4.6 (digitised, Togo and
# Tanaka 2015), which own DFPT (scripts/dft.py) confirms. Also writes
# output/Al_sg225.ncmat with the DFPT curve instead, for comparisons.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Al_sg225.ncmat'

header = """
Aluminium (Al, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 933K.

Structure converted from:

   "Second edition. Interscience Publishers,
    New York, Cubic closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008460
   https://www.crystallography.net/cod/9008460.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012428.html
   https://www.crystallography.net/cod/9011602.html
   https://www.crystallography.net/cod/9012002.html
   https://www.materialsproject.org/materials/mp-134

{vdos}"""

vdos_digitised = """
The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 1 of:

   "First principles phonon calculations in materials science"
   A. Togo and I. Tanaka, Scripta Materialia 108 (2015) 1-5
   https://doi.org/10.1016/j.scriptamat.2015.07.021

It agrees with a DFPT calculation made for NCrystal (Quantum ESPRESSO
{qe}, PBE): the mean squared displacement at 293K differs by 3%.
"""

vdos_dft = """
The VDOS curve was calculated for NCrystal with Density Functional
Perturbation Theory (DFPT) as implemented in Quantum ESPRESSO {qe}, with
the PBE functional and an SG15 norm-conserving pseudopotential (80 Ry
cutoff), for the relaxed cell (a={arel}Aa), with a {k} k-point mesh and
force constants from a {q} q-point grid.
"""

def compose( vdos_text, egrid, dens, **kw ):
    c = NC.NCMATComposer()
    h = header.format( vdos = vdos_text.strip( '\n' ).format( **kw ) )
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( 4.04958, spacegroup = 225 )
    c.set_atomsites( [ ( 'Al', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Al', egrid, dens )
    return c

def main():
    dft = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                      .read_text() )['dft']
    kw = { 'qe' : dft['code'].split()[-1],
           'arel' : f"{dft['a_relaxed_aa']:.4f}",
           'k' : 'x'.join( map( str, dft['kgrid'] ) ),
           'q' : 'x'.join( map( str, dft['qgrid'] ) ) }
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = info.dyninfos[0]
    matutils.write_ncmat( compose( vdos_digitised, di.vdosOrigEgrid(),
                                   list( di.vdosOrigDensity() ), **kw ), fn )
    egrid, dens = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                      / 'vdos_qe.txt' )
    matutils.write_ncmat( compose( vdos_dft, egrid, dens, **kw ), fn,
                          where = 'output' )

if __name__ == '__main__':
    main()
