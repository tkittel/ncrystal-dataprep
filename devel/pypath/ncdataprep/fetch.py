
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


"""Fetching input files (for slow scripts), with their provenance."""

import datetime
import io
import json
import shutil
import urllib.request
import zipfile

from . import matutils

_cod = 'https://www.crystallography.net/cod/'
_mp = 'https://www.materialsproject.org/materials/'
_mdr = 'https://mdr.nims.go.jp/'

class Provenance:
    # Collects the entries of input/provenance.json while fetching.

    def __init__( self ):
        self.d = matutils.subdir( 'input', create = True )
        self.entries = {}

    def add( self, filename, *, origin, url, terms, **kw ):
        e = dict( origin = origin, url = url, terms = terms, **kw )
        e.setdefault( 'retrieved', datetime.date.today().isoformat() )
        self.entries[filename] = e
        return self.d / filename

    def write( self ):
        f = self.d / 'provenance.json'
        f.write_text( json.dumps( self.entries, indent = 1, sort_keys = True,
                                  ensure_ascii = False ) + '\n' )

def download( url ):
    req = urllib.request.Request( url,
                                  headers = { 'User-Agent' : 'ncdataprep' } )
    with urllib.request.urlopen( req, timeout = 300 ) as r:
        return r.read()

def cod_cif( prov, codid, note = None ):
    import NCrystal.cifutils as ncc
    fn = f'cod_{codid}.cif'
    text = ncc.CIFSource( f'codid::{codid}' ).load_data( quiet = True )
    prov.add( fn, origin = f'Crystallography Open Database entry {codid}',
              url = f'{_cod}{codid}.html', terms = 'CC0-1.0',
              licence_stated_at = 'https://www.crystallography.net/cod/',
              **( { 'note' : note } if note else {} ) ).write_text( text )

def mp_cif( prov, mpid, note = None ):
    # Needs MATERIALSPROJECT_USER_API_KEY (see docs/sources.md).
    import NCrystal.cifutils as ncc
    fn = f'mp-{mpid}.cif'
    text = ncc.CIFSource( f'mpid::{mpid}' ).load_data( quiet = True )
    prov.add( fn, origin = f'Materials Project entry mp-{mpid}',
              url = f'{_mp}mp-{mpid}', terms = 'CC-BY-4.0',
              licence_stated_at = ( 'https://next-gen.materialsproject.org/'
                                    'about/terms' ),
              **( { 'note' : note } if note else {} ) ).write_text( text )

def phonondb( prov, mpid, dataset, note = None ):
    # The phonopy_params.yaml.xz of an entry of the phonondb of A. Togo
    # (dataset: the ID of the entry in the NIMS Materials Data Repository).
    fn = f'phonondb_mp-{mpid}_phonopy_params.yaml.xz'
    zipurl = f'{_mdr}download_all/{dataset}.zip'
    with zipfile.ZipFile( io.BytesIO( download( zipurl ) ) ) as z:
        names = [ n for n in z.namelist()
                  if n.endswith( 'phonopy_params.yaml.xz' ) ]
        if len( names ) != 1:
            raise SystemExit( f'unexpected contents of {zipurl}: {names}' )
        data = z.read( names[0] )
    prov.add( fn, origin = ( f'phonondb (A. Togo, PBEsol), entry of '
                             f'Materials Project mp-{mpid}' ),
              url = f'{_mdr}concern/datasets/{dataset}', terms = 'CC-BY-4.0',
              licence_stated_at = f'{_mdr}concern/datasets/{dataset}',
              **( { 'note' : note } if note else {} ) ).write_bytes( data )

def upstream_ncmat( prov, filename ):
    # The data file as it is in the NCrystal sources, kept as input so that
    # reruns do not depend on NCrystal (which will get our version).
    src = matutils.upstream_ncmat( filename )
    shutil.copyfile( src, prov.add(
        filename, origin = ( 'NCrystal standard data library, before the '
                             'changes made here' ),
        url = 'https://github.com/mctools/ncrystal', terms = 'Apache-2.0',
        licence_stated_at = 'https://github.com/mctools/ncrystal' ) )
