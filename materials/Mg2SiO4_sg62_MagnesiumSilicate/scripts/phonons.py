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


# Phonons of forsterite in phonondb (PBEsol, with Born charges): VDOS per
# element and per principal axis of the displacements of each site, and the
# displacements (uij) at 293K, for the uij of the data file. The sites are
# those of Fujino et al. (1981) converted from Pbnm to Pnma (x,y,z of Pnma =
# y,z,x of Pbnm). phonondb is in Pnma with another origin (found by
# phonons.match_setting).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

# Fujino et al. 1981 (Pbnm: a=4.7534, b=10.1902, c=5.9783) as Pnma:
cell = { 'a' : 10.1902, 'b' : 5.9783, 'c' : 4.7534, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
sites = { 'Mg1' : ( 0, 0, 0 ), 'Mg2' : ( 0.27739, 0.25, 0.99169 ),
          'Si' : ( 0.09403, 0.25, 0.42645 ), 'O1' : ( 0.09156, 0.25, 0.76594 ),
          'O2' : ( 0.44705, 0.25, 0.22164 ),
          'O3' : ( 0.16310, 0.03304, 0.27751 ) }
spacegroup = '62:abc'

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = spacegroup )
    c.set_atomsites( [ ( lbl.rstrip( '123' ), *p )
                       for lbl, p in sites.items() ] )
    for el in { lbl.rstrip( '123' ) for lbl in sites }:
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-2895_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info() )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    res['cell'] = ph.unitcell.cell.round( 5 ).tolist()
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'Mg2SiO4 from phonondb mp-2895 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
