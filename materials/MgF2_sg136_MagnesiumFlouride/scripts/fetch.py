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


# Fetches the input files: the data file as it was, CIF files of the
# structures compared, the phonons of phonondb, the heat capacity from the
# NIST-JANAF tables, and total cross sections from EXFOR.

import io
import zipfile

from ncdataprep import fetch

_mdr = 'https://mdr.nims.go.jp/datasets/'

def phonondb( p, mpid, uuid, note = None ):
    # As fetch.phonondb, for the current addresses of the NIMS Materials
    # Data Repository (datasets/<uuid>, the old ones only redirect).
    zipurl = f'{_mdr}{uuid}.zip'
    with zipfile.ZipFile( io.BytesIO( fetch.download( zipurl ) ) ) as z:
        names = [ n for n in z.namelist()
                  if n.endswith( 'phonopy_params.yaml.xz' ) ]
        if len( names ) != 1:
            raise SystemExit( f'unexpected contents of {zipurl}: {names}' )
        data = z.read( names[0] )
    p.add( f'phonondb_mp-{mpid}_phonopy_params.yaml.xz',
           origin = ( f'phonondb (A. Togo, PBEsol), entry of Materials '
                      f'Project mp-{mpid}' ),
           url = f'{_mdr}{uuid}', terms = 'CC-BY-4.0',
           licence_stated_at = f'{_mdr}{uuid}',
           **( { 'note' : note } if note else {} ) ).write_bytes( data )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgF2_sg136_MagnesiumFlouride.ncmat' )
    fetch.cod_cif( p, 9007534, note = ( 'Baur and Khan 1971 (via AMCSD), '
                                        'used, c=3.0159 a typo of 3.0519' ) )
    fetch.cod_cif( p, 9007434, note = 'Baur 1956' )
    fetch.cod_cif( p, 9009075, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 1526229, note = 'Haines et al. 2001, high pressure '
                   'study' )
    fetch.mp_cif( p, 1249, note = 'DFT' )
    phonondb( p, 1249, '1c3552f6-be5d-42a4-a73d-ee485ca5ddc5' )
    fetch.janaf( p, 'F-072', note = ( 'Cp of crystalline MgF2, per mol of '
                                      'MgF2' ) )
    fetch.exfor( p, [ '21660023', '21660011' ], note = ( 'Koester et al. '
                                                       '1979, MgF2 powder' ) )
    p.write()

if __name__ == '__main__':
    main()
