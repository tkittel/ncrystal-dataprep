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


# Phonons of alpha-PbO from phonondb (mp-19921, PBEsol): VDOS per element
# and per principal axis of the displacements of each site, and the
# displacements (uij) at 293K, in the setting of Boher et al. (1985). The
# Materials Project has no phonons of mp-19921.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 3.9744, 'b' : 3.9744, 'c' : 5.0219, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
sites = { 'Pb' : ( 0, 0.5, 0.2356 ), 'O' : ( 0, 0, 0 ) }
spacegroup = '129:1'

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
    ph = phonons.load( inp / 'phonondb_mp-19921_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info() )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'PbO from phonondb mp-19921 (PBEsol)' )
    del res['curves']
    res['cell'] = ph.unitcell.cell.round( 5 ).tolist()
    ( out / 'phonons.json' ).write_text( json.dumps( { 'phonondb' : res },
                                                     indent = 1 ) + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
