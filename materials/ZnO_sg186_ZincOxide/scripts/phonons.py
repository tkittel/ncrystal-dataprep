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



# Phonons of ZnO in phonondb (PBEsol, with Born charges): VDOS per element,
# msd and mean phonon energies, and the displacements (uij) at 293K, to check
# the VDOS curves and the anisotropy of the sites. Both are close to
# isotropic, so no per-axis curves are kept (the axes in the plane are
# degenerate). phonondb has the structure with c reversed and another origin
# (found by phonons.match_setting).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 3.2494, 'b' : 3.2494, 'c' : 5.2038, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'Zn' : ( 1 / 3, 2 / 3, 0 ), 'O' : ( 1 / 3, 2 / 3, 0.3821 ) }

def main():
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 186 )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    info = NC.directMultiCreate( c.create_ncmat() ).info
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-2133_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift )
    for k in [ k for k in res['curves'] if '[' in k ]:
        del res['curves'][k]
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    res['cell'] = ph.unitcell.cell.round( 5 ).tolist()
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'ZnO from phonondb mp-2133 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
