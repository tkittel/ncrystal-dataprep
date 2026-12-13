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

# Phonons of beta-Sn from the force constants of the Materials Project
# (mp-84, VASP and pheasy): VDOS, VDOS per principal axis of the
# displacements, and the displacements (uij) at 293K (on a denser mesh than
# by default, as the uij converge slowly, and with finer bins).

import json

import numpy as np

from ncdataprep import matutils, phonons

def main():
    ph = phonons.load_mp( matutils.subdir( 'input' )
                          / 'mp-84_force_constants.json.xz' )
    # Conventional cell (a, a, c) from the primitive one of the
    # Materials Project, along the same cartesian axes.
    conv = np.array( [ [ 0, 1, 1 ], [ 1, 0, 1 ], [ 1, 1, 0 ] ] ) \
        @ ph.unitcell.cell
    res = phonons.analyse( ph, temperature = 293.0, cell = conv,
                           length = 120.0, de = 0.00025,
                           sites = { 'Sn' : ( 0, 0, 0 ) } )
    res['conventional_cell'] = conv.round( 5 ).tolist()
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_mp.txt', res,
                          'beta-Sn from the force constants of mp-84 '
                          '(Materials Project, pheasy)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
