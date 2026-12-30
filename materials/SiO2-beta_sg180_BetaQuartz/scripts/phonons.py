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


# Phonons of beta-quartz from phonondb (mp-6922, PBEsol) and from the force
# constants of the Materials Project (mp-6922, VASP and pheasy), both
# unstable at 0K, and of alpha-quartz from phonondb (mp-7000, PBEsol): VDOS
# per element, and for phonondb of beta-quartz also per principal axis of the
# displacements of each site and the displacements (uij) at 848K, in the
# setting of Kihara (1990). Imaginary modes are left out.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

cell = { 'a' : 4.9965, 'b' : 4.9965, 'c' : 5.4570, 'alpha' : 90,
         'beta' : 90, 'gamma' : 120 }
sites = { 'Si' : ( 0.5, 0, 0 ), 'O' : ( 0.4152, 0.2076, 1/6 ) }
spacegroup = 180
temperature = 848.0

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
    ph = phonons.load( inp / 'phonondb_mp-6922_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info(), tol = 0.05 )
    res = { 'phonondb' : phonons.analyse( ph, temperature = temperature,
                                          sites = sites, rotation = rot,
                                          shift = shift ) }
    # freq_min 0.1 THz: with the non-analytic term, the thermal displacements
    # of phonopy fail for this unstable calculation with the default 0.05.
    res['mp'] = phonons.analyse( phonons.load_mp(
        inp / 'mp-6922_force_constants.json.xz' ),
                                 temperature = temperature, sites = {},
                                 freq_min = 0.1 )
    res['alpha'] = phonons.analyse( phonons.load(
        inp / 'phonondb_mp-7000_phonopy_params.yaml.xz' ),
                                    temperature = temperature, sites = {} )
    for key, title in ( ( 'phonondb', 'SiO2 from phonondb mp-6922 (PBEsol)' ),
                        ( 'mp', 'SiO2 from the force constants of mp-6922 '
                          '(Materials Project, pheasy)' ),
                        ( 'alpha', 'alpha-SiO2 from phonondb mp-7000 '
                          '(PBEsol)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
