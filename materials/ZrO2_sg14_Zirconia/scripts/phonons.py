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


# Phonons of monoclinic ZrO2 in phonondb (PBEsol, with Born charges): VDOS
# per element and per principal axis of the displacements of each site, and
# the displacements (uij) at 293K, for the uij of the data file. phonondb has
# the setting of Howard et al. (1988), and its sites are found near their
# positions.

import json

from ncdataprep import matutils, phonons

cell = { 'a' : 5.1505, 'b' : 5.2116, 'c' : 5.3173, 'alpha' : 90,
         'beta' : 99.23, 'gamma' : 90 }
sites = { 'Zr' : ( 0.2754, 0.0395, 0.2083 ), 'O1' : ( 0.07, 0.3317, 0.3447 ),
          'O2' : ( 0.4496, 0.7569, 0.4792 ) }

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-2858_phonopy_params.yaml.xz' )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites )
    res['cell'] = ph.unitcell.cell.round( 5 ).tolist()
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'ZrO2 from phonondb mp-2858 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
