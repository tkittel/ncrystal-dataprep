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


# Phonons of Zn from the force constants of the Materials Project (mp-79,
# VASP and pheasy, at its relaxed cell): VDOS, also per principal axis of the
# displacements, the msd and the displacements (uij) at 293K, into
# output/phonons_mp.json and output/vdos_mp.txt. A candidate VDOS (stable,
# unlike own DFPT of scripts/dft.py).

import json

import numpy as np

from ncdataprep import matutils, phonons

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load_mp( inp / 'mp-79_force_constants.json.xz' )
    # The site of the data file, (1/3, 2/3, 1/4), is at (1/3, 2/3, 3/4) in
    # the cell of the Materials Project (same orbit, same uij).
    r = phonons.analyse( ph, temperature = 293.0,
                         sites = { 'Zn' : ( 1 / 3, 2 / 3, 1 / 4 ) },
                         shift = ( 0, 0, 0.5 ) )
    r['cell'] = [ round( float( x ), 5 ) for x in
                  np.linalg.norm( ph.unitcell.cell, axis = 1 ) ]
    phonons.write_curves( out / 'vdos_mp.txt', r,
                          'Zn from the force constants of mp-79 (VASP, '
                          'pheasy)' )
    del r['curves']
    ( out / 'phonons_mp.json' ).write_text( json.dumps( r, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
