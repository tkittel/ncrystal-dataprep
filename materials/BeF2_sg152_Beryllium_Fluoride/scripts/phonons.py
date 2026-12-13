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



# Phonons of BeF2 in phonondb (PBEsol, with Born charges): VDOS per element
# and per principal axis of the displacements of each site, and the
# displacements (uij) at 293K, for the uij of the data file. phonondb has
# its structure rotated by 180 degrees about c, with another origin (found
# by phonons.match_setting).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 4.739, 'b' : 4.739, 'c' : 5.1875, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'Be' : ( 0.47, 0, 1 / 3 ), 'F' : ( 0.4164, 0.2671, 0.21312 ) }

def main():
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 152 )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    info = NC.directMultiCreate( c.create_ncmat() ).info
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-15951_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'BeF2 from phonondb mp-15951 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
