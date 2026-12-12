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


# Phonons of LiF in phonondb (PBEsol, with Born charges): VDOS per element,
# msd and mean phonon energies, to check the VDOS curves of the data file.
# Both sites are cubic (m-3m), so the displacements are isotropic and no
# per-axis curves are kept.

import json

from ncdataprep import matutils, phonons

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-1138_phonopy_params.yaml.xz' )
    res = phonons.analyse( ph, temperature = 293.0,
                           sites = { 'Li' : ( 0, 0, 0 ),
                                     'F' : ( 0, 0, 0.5 ) } )
    for k in [ k for k in res['curves'] if '[' in k ]:
        del res['curves'][k]
    for s in res['sites'].values():
        del s['axes']
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'LiF from phonondb mp-1138 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
