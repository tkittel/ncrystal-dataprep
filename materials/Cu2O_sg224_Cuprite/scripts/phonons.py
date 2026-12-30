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

# Phonons of Cu2O from phonondb (mp-361, PBEsol, a=4.213Aa) and from the force
# constants of the Materials Project (mp-361, VASP and pheasy, with Born
# charges, a=4.231Aa): VDOS per element and per principal axis of the
# displacements, and the displacements (uij) at 293K, in the setting of the data
# file.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    info = NC.createInfo( str( inp / 'Cu2O_sg224_Cuprite.ncmat' ) )
    res = {}
    for key, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-361_phonopy_params.yaml.xz' ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-361_force_constants.json.xz' ) ) ):
        rot, shift = phonons.match_setting( ph, info )
        r = phonons.analyse( ph, temperature = 293.0, rotation = rot,
                             shift = shift, length = 120.0,
                             sites = { 'Cu' : ( .25, .25, .25 ),
                                       'O' : ( 0, 0, 0 ) } )
        r['a'] = float( ph.unitcell.cell[0][0] )
        phonons.write_curves( out / f'vdos_{key}.txt', r, {
            'phonondb' : 'Cu2O from phonondb mp-361 (PBEsol)',
            'mp' : ( 'Cu2O from the force constants of mp-361 (Materials '
                     'Project, pheasy)' ) }[key] )
        del r['curves']
        res[key] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
