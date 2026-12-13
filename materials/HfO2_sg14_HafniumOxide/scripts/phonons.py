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


# Phonons of monoclinic HfO2 in phonondb (PBEsol, with Born charges): VDOS
# per element and per principal axis of the displacements of each site, the
# displacements (uij) at 293K, and the relaxed positions of the sites (for
# comparisons). Sites are found near the positions of Ruh and Corfield
# (1970), in the same setting.

import json

from ncdataprep import matutils, phonons

cell = { 'a' : 5.1156, 'b' : 5.1722, 'c' : 5.2948, 'alpha' : 90,
         'beta' : 99.18, 'gamma' : 90 }
sites = { 'Hf' : ( 0.2759, 0.0412, 0.2078 ), 'O1' : ( 0.073, 0.346, 0.332 ),
          'O2' : ( 0.446, 0.748, 0.488 ) }

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-352_phonopy_params.yaml.xz' )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites )
    res['cell'] = ph.unitcell.cell.round( 5 ).tolist()
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'HfO2 from phonondb mp-352 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
