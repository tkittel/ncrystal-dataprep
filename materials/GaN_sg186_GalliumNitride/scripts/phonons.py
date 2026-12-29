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


# Phonons of GaN from phonondb (mp-804, PBEsol, with Born charges) and from
# the force constants of the Materials Project (mp-804, VASP and pheasy,
# PBE, without Born charges): VDOS per element, msd and mean phonon energies,
# and the displacements (uij) at 293K, to check the VDOS curves and the
# anisotropy of the sites. Both sites are close to isotropic (see README.md),
# so no per-axis curves are kept.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 3.190, 'b' : 3.190, 'c' : 5.189, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'Ga' : ( 1 / 3, 2 / 3, 0 ), 'N' : ( 1 / 3, 2 / 3, 0.377 ) }

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 186 )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, ph, title in (
            ( 'phonondb', phonons.load(
                inp / 'phonondb_mp-804_phonopy_params.yaml.xz' ),
              'GaN from phonondb mp-804 (PBEsol)' ),
            ( 'mp', phonons.load_mp( inp / 'mp-804_force_constants.json.xz' ),
              'GaN from the force constants of mp-804 (Materials Project, '
              'pheasy)' ) ):
        rot, shift = phonons.match_setting( ph, info() )
        r = phonons.analyse( ph, temperature = 293.0, sites = sites,
                             rotation = rot, shift = shift, dos_qmax = 6e5 )
        for k in [ k for k in r['curves'] if '[' in k ]:
            del r['curves'][k]
        r['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                         'shift' : shift.round( 5 ).tolist() }
        r['cell'] = ph.unitcell.cell.round( 5 ).tolist()
        r['nac'] = ph.nac_params is not None
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        res[key] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
