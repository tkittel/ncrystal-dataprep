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



# Phonons of sodalite in phonondb (PBEsol, cell of 46 atoms as supercell,
# no Born charges): VDOS per element and per principal axis of the
# displacements of each site, and the displacements (uij) at 293K, for the
# uij of the data file. Also the same from the force constants of the
# Materials Project (mp-23145, VASP and pheasy, 2x2x2 supercell, with the
# Born effective charges of the same calculation, applied by
# phonons.load_mp), a VDOS candidate, in vdos_mp.txt and phonons_mp.json.
# Both have another origin than the setting used here (found by
# phonons.match_setting).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

a = 8.880679
sites = { 'Na' : ( 0.17772, 0.17772, 0.17772 ), 'Al' : ( 0.25, 0, 0.5 ),
          'Si' : ( 0.25, 0.5, 0 ), 'O' : ( 0.1378, 0.14915, 0.4391 ),
          'Cl' : ( 0, 0, 0 ) }

def main():
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 218 )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    info = NC.directMultiCreate( c.create_ncmat() ).info
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    for ph, key, title in (
            ( phonons.load( inp / 'phonondb_mp-23145_phonopy_params.yaml.xz' ),
              'phonondb', 'Sodalite from phonondb mp-23145 (PBEsol)' ),
            ( phonons.load_mp( inp / 'mp-23145_force_constants.json.xz' ),
              'mp', 'Sodalite from the force constants of mp-23145 '
              '(Materials Project, pheasy)' ) ):
        rot, shift = phonons.match_setting( ph, info )
        res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                               rotation = rot, shift = shift )
        res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                           'shift' : shift.round( 5 ).tolist() }
        res['a'] = round( float( ph.unitcell.cell[0][0] ), 5 )
        phonons.write_curves( out / f'vdos_{key}.txt', res, title )
        del res['curves']
        name = 'phonons.json' if key == 'phonondb' else f'phonons_{key}.json'
        ( out / name ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
