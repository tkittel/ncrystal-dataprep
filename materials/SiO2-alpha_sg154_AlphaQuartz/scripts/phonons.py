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


# Phonons of alpha-quartz from phonondb (mp-7000, PBEsol, the other hand
# P3_121) and from the force constants of the Materials Project (mp-6930,
# VASP and pheasy, PBE): VDOS per element, and per principal axis of the
# displacements of each site and the displacements (uij) at 293K, in the
# setting of Antao et al. (2008).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 4.913437, 'b' : 4.913437, 'c' : 5.405118, 'alpha' : 90,
         'beta' : 90, 'gamma' : 120 }
sites = { 'Si' : ( 0.47, 0, 2/3 ), 'O' : ( 0.4146, 0.2678, 0.78543 ) }
spacegroup = 154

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
    res = {}
    for key, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-7000_phonopy_params.yaml.xz' ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-6930_force_constants.json.xz' ) ) ):
        rot, shift = phonons.match_setting( ph, info(), tol = 0.05 )
        res[key] = phonons.analyse( ph, temperature = 293.0, sites = sites,
                                    rotation = rot, shift = shift )
    for key, title in ( ( 'phonondb', 'SiO2 from phonondb mp-7000 (PBEsol)' ),
                        ( 'mp', 'SiO2 from the force constants of mp-6930 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
