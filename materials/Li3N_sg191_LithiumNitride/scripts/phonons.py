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


# Phonons of Li3N from phonondb (mp-2251, PBEsol) and from the force
# constants of the Materials Project (mp-2251, VASP and pheasy, PBE): VDOS
# per element and per principal axis of the displacements of each site, and
# the displacements (uij) at 293K. Both calculations have imaginary modes
# (see README.md).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 3.652, 'b' : 3.652, 'c' : 3.866, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'Li1' : ( 0, 0, 0.5 ), 'Li2' : ( 1 / 3, 2 / 3, 0 ),
          'N' : ( 0, 0, 0 ) }
spacegroup = 191

def element( lbl ):
    return lbl.rstrip( '12' )

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = spacegroup )
    c.set_atomsites( [ ( element( lbl ), *p ) for lbl, p in sites.items() ] )
    for el in ( 'Li', 'N' ):
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, ph, title in (
            ( 'phonondb', phonons.load(
                inp / 'phonondb_mp-2251_phonopy_params.yaml.xz' ),
              'Li3N from phonondb mp-2251 (PBEsol)' ),
            ( 'mp', phonons.load_mp( inp / 'mp-2251_force_constants.json.xz' ),
              'Li3N from the force constants of mp-2251 (Materials Project, '
              'pheasy)' ) ):
        rot, shift = phonons.match_setting( ph, info() )
        r = phonons.analyse( ph, temperature = 293.0, sites = sites,
                             rotation = rot, shift = shift )
        r['cell'] = ph.unitcell.cell.round( 5 ).tolist()
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        res[key] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
