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


# Phonons of Y2SiO5 in phonondb (PBEsol, no Born charges): VDOS per element
# and per principal axis of the displacements of each site, the
# displacements (uij) at 293K, and the relaxed positions of the sites (used
# in the data file, in the same setting). Sites are found near the positions
# of the old data file (an earlier PBE relaxation of mp-3520).

import json

from ncdataprep import matutils, phonons

old_sites = { 'Y1' : ( .036959, .255706, .467598 ),
              'Y2' : ( .1426405, .3819525, .837488 ),
              'Si' : ( .181775, .090107, .305678 ),
              'O1' : ( .016665, .406207, .895776 ),
              'O2' : ( .090702, .009143, .137565 ),
              'O3' : ( .120599, .283547, .324225 ),
              'O4' : ( .201181, .072992, .931958 ),
              'O5' : ( .202969, .351974, .676306 ) }

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-3520_phonopy_params.yaml.xz' )
    res = phonons.analyse( ph, temperature = 293.0, sites = old_sites )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'Y2SiO5 from phonondb mp-3520 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
