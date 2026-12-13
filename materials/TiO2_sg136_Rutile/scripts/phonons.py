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


# Phonons of rutile from phonondb (mp-2657, PBEsol) and from the force
# constants of the Materials Project (mp-2657, VASP and pheasy, PBE): VDOS
# per element, and for phonondb also per principal axis of the
# displacements of each site and the displacements (uij) at 293K, in the
# setting of Meagher and Lager (1979). Also the lowest (TA) energies of
# phonondb at points of the zone boundary, to compare with measurements.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 4.593, 'b' : 4.593, 'c' : 2.959, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
sites = { 'Ti' : ( 0, 0, 0 ), 'O' : ( 0.3051, 0.3051, 0 ) }
spacegroup = 136

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = spacegroup )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

points = { 'X' : ( 0.5, 0, 0 ), 'Z' : ( 0, 0, 0.5 ), 'M' : ( 0.5, 0.5, 0 ),
           'R' : ( 0.5, 0, 0.5 ), 'A' : ( 0.5, 0.5, 0.5 ) }

def zone_boundary( ph ):
    # Lowest two energies (meV) at the points (the cell of phonondb is the
    # tetragonal one, with c along z).
    ph.run_qpoints( list( points.values() ) )
    f = ph.qpoints.frequencies
    return { k : [ round( float( x ) * phonons.THZ2EV * 1e3, 3 )
                   for x in sorted( v )[:2] ]
             for k, v in zip( points, f, strict = True ) }

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-2657_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info() )
    res = { 'phonondb' : phonons.analyse( ph, temperature = 293.0,
                                          sites = sites, rotation = rot,
                                          shift = shift ) }
    res['phonondb']['zone_boundary_meV'] = zone_boundary( ph )
    # The cell of the force constants of the Materials Project is not the
    # tetragonal one: element curves only.
    res['mp'] = phonons.analyse( phonons.load_mp(
        inp / 'mp-2657_force_constants.json.xz' ), temperature = 293.0,
                                 sites = {} )
    for key, title in ( ( 'phonondb', 'TiO2 from phonondb mp-2657 (PBEsol)' ),
                        ( 'mp', 'TiO2 from the force constants of mp-2657 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
