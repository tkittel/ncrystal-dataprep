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


# Phonons of MgF2 in phonondb (PBEsol, with Born charges): VDOS per element
# and per principal axis of the displacements of each site, and the
# displacements (uij) at 293K, to check the VDOS curves and the uij of the
# data file.

import json

from ncdataprep import matutils, phonons

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-1249_phonopy_params.yaml.xz' )
    res = phonons.analyse( ph, temperature = 293.0,
                           sites = { 'Mg' : ( 0, 0, 0 ),
                                     'F' : ( 0.3028, 0.3028, 0 ) } )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'MgF2 from phonondb mp-1249 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
