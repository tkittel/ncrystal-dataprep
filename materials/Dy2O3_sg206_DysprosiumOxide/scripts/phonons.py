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


# Phonons of Dy2O3 in phonondb (PBEsol, no Born charges): VDOS per element
# and per principal axis of the displacements of each site, and the
# displacements (uij) at 293K, to check the VDOS curves and for the uij of
# the data file. phonondb has another origin and hand than the setting used
# here (found by phonons.match_setting).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

a, x = 10.6706, -0.0323
o = ( 0.3912, 0.1515, 0.3794 )
sites = { 'Dy8b' : ( 0.25, 0.25, 0.25 ), 'Dy24d' : ( x, 0, 0.25 ),
          'O48e' : o }

def main():
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 206 )
    c.set_atomsites( [ ( 'Dy', 0.25, 0.25, 0.25 ), ( 'Dy', x, 0, 0.25 ),
                       ( 'O', *o ) ] )
    for el in ( 'Dy', 'O' ):
        c.set_dyninfo_debyetemp( el, 300 )
    info = NC.directMultiCreate( c.create_ncmat() ).info
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-2345_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'Dy2O3 from phonondb mp-2345 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
