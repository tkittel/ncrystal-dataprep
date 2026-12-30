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


# Phonons of anatase from phonondb (mp-390, PBEsol) and from the force
# constants of the Materials Project (mp-390, VASP and pheasy, with the Born
# effective charges of the same calculation, applied by phonons.load_mp): VDOS
# per element, and for phonondb also per principal axis of the
# displacements of each site and the displacements (uij) at 293K, in the
# setting of Horn et al. (1972).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 3.7842, 'b' : 3.7842, 'c' : 9.5146, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
sites = { 'Ti' : ( 0, 0, 0 ), 'O' : ( 0, 0, 0.2081 ) }
spacegroup = '141:1'

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = spacegroup )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-390_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info() )
    res = { 'phonondb' : phonons.analyse( ph, temperature = 293.0,
                                          sites = sites, rotation = rot,
                                          shift = shift ) }
    res['mp'] = phonons.analyse( phonons.load_mp(
        inp / 'mp-390_force_constants.json.xz' ), temperature = 293.0,
                                 sites = {} )
    for key, title in ( ( 'phonondb', 'TiO2 from phonondb mp-390 (PBEsol)' ),
                        ( 'mp', 'TiO2 from the force constants of mp-390 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
