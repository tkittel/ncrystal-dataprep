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



# Fetches the input files: the only COD entry of Cu2MnAl, the SG15
# pseudopotentials of Cu, Mn and Al (for the own calculation), and the
# magnetism and elasticity documents of Materials Project mp-3574 from its
# open data on AWS (no API key needed). With MATERIALSPROJECT_USER_API_KEY
# also the CIF of mp-3574, and its phonons if it has any. phonondb has no
# entry for Cu2MnAl, and EXFOR no measurement on it (see README.md).

import gzip
import json
import os

from ncdataprep import fetch

MPID = 3574
_mp_aws = 'https://materialsproject-build.s3.amazonaws.com/collections/'

def mp_open_data( p ):
    # The documents of mp-3574 in the magnetism and elasticity collections
    # of the Materials Project database release 2025-09-25 (each collection
    # is split by number of elements and space group, so only one file of
    # each is read, and only the record of mp-3574 kept).
    for coll in ( 'magnetism', 'elasticity' ):
        url = ( f'{_mp_aws}2025-09-25/{coll}/nelements=3/'
                'symmetry_number=225.jsonl.gz' )
        recs = [ json.loads( line ) for line in gzip.decompress(
            fetch.download( url ) ).decode().splitlines()
                 if f'"mp-{MPID}"' in line ]
        assert len( recs ) == 1 and recs[0]['material_id'] == f'mp-{MPID}'
        p.add( f'mp-{MPID}_{coll}.json', origin = (
            f'Materials Project, {coll} document of mp-{MPID} (database '
            'release 2025-09-25, open data on AWS), the record of mp-3574 '
            'only' ), url = url, terms = 'CC-BY-4.0',
               licence_stated_at = 'https://next-gen.materialsproject.org/'
               'about/terms' ).write_text(
                   json.dumps( recs[0], indent = 1, sort_keys = True ) + '\n' )

def mp_api( p ):
    # Needs MATERIALSPROJECT_USER_API_KEY. Phonons of mp-3574 are fetched if
    # the database has them (they were not in its open data on AWS).
    fetch.mp_cif( p, MPID, note = 'ferromagnetic PBE, compared' )
    try:
        fetch.mp_force_constants( p, MPID, note = 'VDOS candidate' )
    except StopIteration:
        print( f'mp-{MPID}: no pheasy phonons' )

def main():
    p = fetch.Provenance()
    fetch.cod_cif( p, 5910083, note = ( 'Wyckoff 1931, a=5.95, the only '
                                        'entry of Cu2MnAl, cell used' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        mp_api( p )
    else:
        for f in ( f'mp-{MPID}.cif', f'mp-{MPID}_force_constants.json.xz' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    mp_open_data( p )
    for el in ( 'Cu', 'Mn', 'Al' ):
        fetch.sg15( p, el )
    p.write()

if __name__ == '__main__':
    main()
