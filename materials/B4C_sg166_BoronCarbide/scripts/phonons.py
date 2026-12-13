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

# Phonons of boron carbide: phonondb (mp-696746, PBEsol, B12 icosahedra and
# C-C-C chains as in the data file): VDOS per element and per principal axis
# of the displacements of each site, the displacements (uij) at 293K and the
# relaxed positions (same setting as the data file). Also the VDOS per
# element of the force constants of the Materials Project (VASP, pheasy) for
# the same model and for the B11C(CBC) model of mp-1238815, for comparison.

import json

from ncdataprep import matutils, phonons

# Sites in the setting of the data file, (x,-x,z) for 18h.
sites = { 'B_eq' : ( .50107, .49893, .3072 ),
          'B_pol' : ( .1079, .8921, .88617 ),
          'C_end' : ( 0, 0, .38958 ),
          'C_mid' : ( 0, 0, .5 ) }

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-696746_phonopy_params.yaml.xz' )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'B4C (B12 C-C-C) from phonondb mp-696746 '
                          '(PBEsol)' )
    del res['curves']
    for mpid in ( 696746, 1238815 ):
        ph = phonons.load_mp( inp / f'mp-{mpid}_force_constants.json.xz' )
        r = phonons.analyse( ph, temperature = 293.0, sites = {} )
        phonons.write_curves( out / f'vdos_mp-{mpid}.txt', r,
                              f'B4C from the force constants of mp-{mpid} '
                              '(Materials Project, pheasy)' )
        res[f'mp-{mpid}'] = { k : r[k] for k in ( 'mesh', 'n_imaginary',
                                                  'min_frequency_THz',
                                                  'elements' ) }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
