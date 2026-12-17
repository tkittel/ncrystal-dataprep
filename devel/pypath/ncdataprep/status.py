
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

"""Overview of the state of all materials (ncdataprep status)."""

import pathlib

from . import materials, ncsetup, nctest

def state( d ):
    if not ( d / 'material.toml' ).is_file():
        return 'not started'
    m = materials.Material( d.name )
    for k in ( 'signed_off', 'ready_for_review', 'parked' ):
        if getattr( m, k ):
            return k.replace( '_', ' ' )
    return 'in work'

def _tested( d, keys ):
    # yes, outdated, failing or - (no data file patch).
    if d.name not in keys:
        return '-'
    r = nctest.stored( materials.Material( d.name ) )
    if not r or r['key'] != keys[d.name]:
        return 'outdated'
    return 'failing' if r['failures'] else 'yes'

def papers_txt():
    # The papers wanted by all materials, one search per line (each paper
    # once), then the open access ones (fetched by us), then the requests
    # without a known publication yet.
    found, oa, todo = set(), set(), []
    for d in materials.all_dirs():
        for p in materials.load_open( d )[0]:
            if p['search'] is None:
                todo.append( f'- {d.name}: {p["need"]}' )
            else:
                ( oa if p.get( 'open_access' ) else found ).add( p['search'] )
    out = sorted( found )
    if oa - found:
        out += [ '', 'Open access (fetched by us):', *sorted( oa - found ) ]
    if todo:
        out += [ '', 'Not yet identified (to be searched for first):',
                 *todo ]
    return '\n'.join( out ) + '\n'

def status( papers = None ):
    keys = nctest.current_keys() if ncsetup.state() else {}
    rows = [ ( 'Material', 'State', 'Tested', 'Triage', 'Papers wanted',
               'Questions' ) ]
    for d in materials.all_dirs():
        pw, qs = materials.load_open( d )
        t = materials.load_triage( d )
        rows.append( ( d.name, state( d ), _tested( d, keys ),
                       t['verdict'] if t else '-',
                       str( len( pw ) ), str( len( qs ) ) ) )
    w = [ max( len( r[i] ) for r in rows ) for i in range( len( rows[0] ) ) ]
    for r in rows:
        print( '  '.join( c.ljust( n ) for c, n in zip( r, w, strict = True )
                          ).rstrip() )
    if papers:
        pathlib.Path( papers ).write_text( papers_txt() )
        print( f'Wrote {papers}' )
