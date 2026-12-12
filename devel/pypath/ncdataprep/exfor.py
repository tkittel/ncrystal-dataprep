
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

"""Search of all of EXFOR (the JSON version of the IAEA, a shallow clone in
build/exfor_json), for measured cross sections of a material."""

import json
import re
import subprocess

from . import paths

_url = 'https://github.com/IAEA-NDS/exfor_json.git'
_clone = paths.build / 'exfor_json'
_index = paths.build / 'exfor_index.json'
# Processes indexed (incident neutrons):
_procs = ( 'N,TOT', 'N,EL', 'N,SCT', 'N,THS', 'N,INL', 'N,NON', 'N,ABS' )
_efac = { 'EV' : 1.0, 'MILLI-EV' : 1e-3, 'MICRO-EV' : 1e-6, 'KEV' : 1e3,
          'MEV' : 1e6, 'GEV' : 1e9 }
_wlfac = { 'ANGSTROM' : 1.0, 'NM' : 10.0 }

def _git( *a ):
    subprocess.run( [ 'git', *a ], check = True )

def update():
    # Clone or update build/exfor_json, then rebuild the index.
    if not _clone.is_dir():
        _git( 'clone', '-q', '--depth', '1', _url, str( _clone ) )
    else:
        _git( '-C', str( _clone ), 'fetch', '-q', '--depth', '1', 'origin',
              'main' )
        _git( '-C', str( _clone ), 'reset', '-q', '--hard', 'FETCH_HEAD' )
    _build_index()

def _texts( conds ):
    # All free texts of experimental conditions, per keyword.
    out = {}
    for c in ( conds or {} ).values():
        for k, items in c.items():
            for it in items or []:
                t = ' '.join( x.strip() for x in it.get( 'free_txt' ) or [] )
                if it.get( 'x4_code' ):
                    t = f'{it["x4_code"]} {t}'
                out[k] = f'{out.get( k, "" )} {t}'.strip()
    return out

def _energies( d ):
    # Energies (eV) in a data block (heads, units, data), or None.
    heads, units = d.get( 'heads' ) or [], d.get( 'units' ) or []
    for i, h in enumerate( heads ):
        u = units[i]
        v = [ x for x in d['data'][i] if isinstance( x, ( int, float ) ) ]
        if not v:
            continue
        if h in ( 'EN', 'EN-MIN', 'EN-MAX', 'EN-MEAN', 'EN-DUMMY' ) \
           and u in _efac:
            return [ x * _efac[u] for x in v ]
        if h.startswith( 'WVE-LN' ) and u in _wlfac and min( v ) > 0:
            return [ 0.0818042 / ( x * _wlfac[u] )**2 for x in v ]
        if h == 'MOM' and u in ( 'GEV/C', 'MEV/C' ):
            return [ 1e9 if u == 'GEV/C' else 1e6 ]
    return None

def _erange( table, common ):
    # Number of points and energy range (eV) of a data table, from its own
    # columns or the common data of the subentry or entry, if known.
    d = ( table or {} ).get( 'data' ) or {}
    n = len( d['data'][0] ) if d.get( 'data' ) else 0
    for blk in ( d, ( table or {} ).get( 'common' ) or {}, common or {} ):
        e = _energies( blk ) if blk.get( 'data' ) else None
        if e:
            return n, min( e ), max( e )
    return n, None, None

def _build_index():
    rev = subprocess.run( [ 'git', '-C', str( _clone ), 'log', '-1',
                            '--format=%H %cs' ], check = True,
                          capture_output = True, text = True ).stdout.split()
    recs = []
    for f in sorted( ( _clone / 'json' ).glob( '*/*.json' ) ):
        d = json.loads( f.read_text() )
        bib = d.get( 'bib_record' ) or {}
        years = [ r.get( 'publication_year' ) for r in
                  bib.get( 'references' ) or [] ]
        authors = [ a['name'] for a in bib.get( 'authors' ) or [] ]
        conds = d.get( 'experimental_conditions' ) or {}
        common = _texts( { '0' : ( conds.get( '001' ) or {} ).get( '0' )
                           or {} } )
        for sub, reacs in ( d.get( 'reactions' ) or {} ).items():
            codes, targets, procs = [], set(), set()
            for r in ( reacs or {} ).values():
                codes.append( r.get( 'x4_code' ) or '' )
                for c in r.get( 'children' ) or []:
                    targets.add( c.get( 'target' ) or '' )
                    procs.add( c.get( 'process' ) or '' )
            if not procs & set( _procs ):
                continue
            own = _texts( conds.get( sub ) )
            tabs = d.get( 'data_tables' ) or {}
            n, e0, e1 = _erange( tabs.get( sub ),
                                 ( tabs.get( '001' ) or {} ).get( 'common' ) )
            recs.append( {
                'subentry' : d['entry'] + sub, 'reaction' : ' '.join( codes ),
                'targets' : sorted( targets ), 'processes' : sorted( procs ),
                'title' : ' '.join( bib.get( 'title' ) or [] )
                if isinstance( bib.get( 'title' ), list )
                else ( bib.get( 'title' ) or '' ),
                'authors' : authors[:3],
                'year' : next( ( y for y in years if y ), '' ),
                'sample' : ' '.join( x for x in ( own.get( 'sample' ),
                                                  common.get( 'sample' ) )
                                     if x ),
                'temp' : own.get( 'temp' ) or common.get( 'temp' ) or '',
                'npts' : n, 'emin_eV' : e0, 'emax_eV' : e1 } )
    _index.write_text( json.dumps( { 'exfor_json' : rev, 'records' : recs } ) )
    print( f'Indexed {len( recs )} subentries of EXFOR ({rev[1]}, commit '
           f'{rev[0][:12]}) in {_index}' )

def search( patterns, process = 'N,TOT', emax = 100.0 ):
    # Subentries with this process, reaching below emax (eV), where every
    # pattern (regex, any case) matches the reaction code, the sample text
    # or the title, as they are or without hyphens and brackets (so 'MGF2'
    # also finds 'MG-F2').
    if not _index.is_file():
        update()
    idx = json.loads( _index.read_text() )
    rx = [ re.compile( p, re.IGNORECASE ) for p in patterns ]
    hits = []
    for r in idx['records']:
        if process and process not in r['processes']:
            continue
        if emax and r['emin_eV'] is not None and r['emin_eV'] > emax:
            continue
        text = f'{r["reaction"]} {r["sample"]} {r["title"]}'
        flat = re.sub( r'[()-]', '', text )
        if all( x.search( text ) or x.search( flat ) for x in rx ):
            hits.append( r )
    print( f'EXFOR {idx["exfor_json"][1]}: {len( hits )} subentries with '
           f'{process or "any process"} matching {patterns}'
           + ( f', reaching below {emax:g} eV' if emax else '' ) )
    for r in hits:
        er = ( f'{r["emin_eV"]:.4g}-{r["emax_eV"]:.4g} eV'
               if r['emin_eV'] is not None else '?' )
        au = r['authors'][0] if r['authors'] else '?'
        print( f'{r["subentry"]}  {r["year"]}  {au}  {r["reaction"]}  '
               f'{r["npts"]} pts {er}' )
        if r['sample']:
            print( f'    sample: {r["sample"][:200]}' )
        if r['temp']:
            print( f'    temp: {r["temp"][:100]}' )
    return hits
