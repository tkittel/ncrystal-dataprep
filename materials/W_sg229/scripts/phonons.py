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

# Phonons of bcc W from the force constants of the Materials Project
# (mp-91, VASP and pheasy): VDOS and msd at 293K (the site is cubic, so
# the displacements are isotropic).

import json

import numpy as np

from ncdataprep import matutils, phonons

def main():
    ph = phonons.load_mp( matutils.subdir( 'input' )
                          / 'mp-91_force_constants.json.xz' )
    # Conventional cubic cell from the primitive one of the Materials
    # Project (bcc: a1+a2, a2+a3, a1+a3 of the primitive vectors), along the
    # same cartesian axes.
    conv = np.array( [ [ 1, 1, 0 ], [ 0, 1, 1 ], [ 1, 0, 1 ] ] ) \
        @ ph.primitive.cell
    res = phonons.analyse( ph, temperature = 293.0, cell = conv,
                           length = 120.0, de = 0.00025,
                           sites = { 'W' : ( 0, 0, 0 ) } )
    res['conventional_cell'] = conv.round( 5 ).tolist()
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_mp.txt', res,
                          'bcc W from the force constants of mp-91 '
                          '(Materials Project, pheasy)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
