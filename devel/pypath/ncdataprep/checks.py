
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


"""Checks of the repository contents (no network or NCrystal needed)."""

import json
import re
import subprocess

from . import materials, ncsetup, paths, tools

# Terms under which files from others are kept in input/ (as in the
# ncrystal-datalib repository), of which the licences need a
# licence_stated_at. Adding to these is a deliberate decision.
LICENCES = { 'CC0-1.0', 'CC-BY-4.0', 'CC-BY-SA-4.0', 'MIT', 'Apache-2.0' }
TERMS = LICENCES | { 'publication-values', 'personal-communication' }
_prov_fields = { 'origin', 'url', 'terms' }
_prov_optional = { 'doi', 'licence_stated_at', 'retrieved', 'note' }
_max_material_bytes = 10_000_000
_banner = ( paths.repo / 'devel' / 'bin' / 'ncdataprep' ).read_text(
).split('\n\n')[1]

def _tracked():
    out = subprocess.run( [ 'git', '-C', str(paths.repo), 'ls-files', '-co',
                            '--exclude-standard' ], check = True,
                          capture_output = True, text = True ).stdout
    return [ paths.repo / f for f in out.splitlines()
             if ( paths.repo / f ).is_file() ]

def _check_banners( files, errors ):
    for f in files:
        if ( f.suffix == '.py' or f.parent.name == 'bin' ) \
           and _banner not in f.read_text():
            errors.append( f'missing licence banner: {f}' )

def _check_marker( files, errors ):
    word = re.compile( 'fix' + 'me', re.IGNORECASE )
    for f in files:
        if f.suffix in ( '.py', '.md', '.toml', '.txt', '.ncmat', '' ) \
           and word.search( f.read_text( errors = 'replace' ) ):
            errors.append( f'marker word in {f}' )

def _check_provenance( mdir, errors ):
    d = mdir / 'input'
    if not d.is_dir():
        return
    pf = d / 'provenance.json'
    prov = json.loads( pf.read_text() ) if pf.exists() else {}
    files = sorted( f.name for f in d.iterdir() if f.name != pf.name )
    for f in files:
        if f not in prov:
            errors.append( f'{pf}: no entry for {f}' )
    for f, e in prov.items():
        if f not in files:
            errors.append( f'{pf}: entry for missing file {f}' )
        missing = _prov_fields - set(e)
        unknown = set(e) - _prov_fields - _prov_optional
        if missing or unknown:
            errors.append( f'{pf}: {f}: missing fields {sorted(missing)}, '
                           f'unknown fields {sorted(unknown)}' )
        if e.get('terms') not in TERMS:
            errors.append( f'{pf}: {f}: unknown terms {e.get("terms")}' )

def _check_material( m, errors ):
    allowed = set( materials.SUBDIRS ) | { 'material.toml', 'README.md',
                                           'open.json', 'triage.json' }
    for f in m.dir.iterdir():
        if f.name not in allowed:
            errors.append( f'unexpected in {m.dir}: {f.name}' )
    for s in m.slow + m.quick:
        if not ( m.dir / 'scripts' / s ).is_file():
            errors.append( f'{m.dir}: missing script {s}' )
    for f in ( [] if m.parked or m.unchanged else m.stdlib ):
        if not ( m.dir / 'results' / f ).is_file():
            errors.append( f'{m.dir}: missing results/{f}' )
    if not m.quick and not m.parked:
        errors.append( f'{m.dir}: no quick scripts' )
    for f in sorted( ( m.dir / 'output' ).glob( 'versions_*.json' ) ):
        v = json.loads( f.read_text() )
        old = v.get( 'pinned_from' ) or v.get( 'tools_pinned_from' )
        if old and not m.old_versions:
            errors.append( f'{f}: made with older versions ({old}), but'
                           ' material.toml has no old_versions reason' )
    for k in ( 'parked', 'unchanged' ):
        if getattr( m, k ) and m.patchid is not None:
            errors.append( f'{m.dir}: {k}, but has a patchid' )
    if m.unchanged and any( ( m.dir / 'results' / f ).exists()
                            for f in m.stdlib ):
        errors.append( f'{m.dir}: unchanged, but has a data file in results/' )
    if m.patchid is not None and not m.changelog:
        errors.append( f'{m.dir}: patchid needs changelog' )
    for k in ( 'ready_for_review', 'signed_off' ):
        v = getattr( m, k )
        if v is not None and not re.fullmatch( r'\d{4}-\d\d-\d\d', str(v) ):
            errors.append( f'{m.dir}: {k} needs a date (YYYY-MM-DD)' )
    neither = m.patchid is None and not m.unchanged
    if m.signed_off is not None and ( m.ready_for_review is None or neither ):
        errors.append( f'{m.dir}: signed_off needs ready_for_review, and a'
                       ' patchid or unchanged' )
    if m.ready_for_review is not None and materials.load_open( m.dir )[0]:
        errors.append( f'{m.dir}: ready_for_review, but papers are wanted' )
    _check_provenance( m.dir, errors )
    _check_open( m.dir, errors )
    _check_triage( m.dir, errors )
    size = sum( f.stat().st_size for f in m.dir.rglob('*') if f.is_file() )
    if size > _max_material_bytes:
        errors.append( f'{m.dir}: {size/1e6:.1f} MB (rough limit: '
                       f'{_max_material_bytes/1e6:.0f} MB)' )

def _check_open( d, errors ):
    # Syntax and fields of the open.json of a material folder d.
    f = d / 'open.json'
    if not f.exists():
        return
    try:
        o = json.loads( f.read_text() )
    except json.JSONDecodeError as e:
        errors.append( f'{f}: {e}' )
        return
    if not isinstance( o, dict ) or set( o ) - { 'papers_wanted',
                                                 'questions' }:
        errors.append( f'{f}: only papers_wanted and questions allowed' )
        return
    for p in o.get( 'papers_wanted', [] ):
        if not isinstance( p, dict ) or \
           set( p ) - { 'open_access' } != set( materials.OPEN_PAPER_KEYS ) or \
           not isinstance( p.get( 'open_access', False ), bool ) or \
           not isinstance( p['need'], str ) or not p['need'] or \
           ( p['search'] is None ) != ( p['publication'] is None ):
            errors.append( f'{f}: papers_wanted entries need search,'
                           ' publication (both null if not yet known),'
                           f' need, and optionally open_access: {p}' )
    for q in o.get( 'questions', [] ):
        if not isinstance( q, str ) or not q:
            errors.append( f'{f}: questions must be texts: {q}' )

def _texts( x, keys ):
    # Is x a dict with exactly these keys, all non-empty texts?
    return isinstance( x, dict ) and set( x ) == set( keys ) and all(
        isinstance( x[k], str ) and x[k] for k in keys )

def _check_triage( d, errors ):
    # Syntax and fields of the triage.json of a material folder d.
    f = d / 'triage.json'
    if not f.exists():
        return
    try:
        t = json.loads( f.read_text() )
    except json.JSONDecodeError as e:
        errors.append( f'{f}: {e}' )
        return
    keys = { 'date', 'verdict', 'reasons', 'problems', 'anisotropy',
             'dynamics', 'validation' }
    if not isinstance( t, dict ) or set( t ) - { 'oclimax' } != keys:
        errors.append( f'{f}: needs exactly the fields {sorted(keys)}'
                       ' (and optionally oclimax)' )
        return
    def bad( what ):
        errors.append( f'{f}: {what}' )
    if not re.fullmatch( r'\d{4}-\d\d-\d\d', str( t['date'] ) ):
        bad( 'date needs YYYY-MM-DD' )
    if t['verdict'] not in materials.TRIAGE_VERDICTS:
        bad( f'verdict must be one of {materials.TRIAGE_VERDICTS}' )
    r = t['reasons']
    if not isinstance( r, list ) or not r or \
       not all( isinstance( x, str ) and x for x in r ):
        bad( 'reasons must be a non-empty list of texts' )
    if not isinstance( t['dynamics'], str ) or not t['dynamics']:
        bad( 'dynamics must be a text' )
    for k, sub in ( ( 'problems', ( 'what', 'evidence' ) ),
                    ( 'validation', ( 'data', 'source', 'access' ) ) ):
        if not isinstance( t[k], list ) or \
           not all( _texts( x, sub ) for x in t[k] ):
            bad( f'{k} must be a list of {sub}' )
    if any( isinstance( x, dict ) and x.get( 'access' ) not in
            ( 'open', 'paper' ) for x in t['validation'] or [] ):
        bad( 'validation access must be "open" or "paper"' )
    if 'oclimax' in t:
        _check_oclimax( t['oclimax'], bad )
    a = t['anisotropy']
    if a is None:
        return
    ok = isinstance( a, dict ) and set( a ) == { 'summary', 'uij' } \
        and isinstance( a['summary'], str ) and a['summary'] \
        and isinstance( a['uij'], list )
    for x in ( a['uij'] if ok else [] ):
        ok = ok and isinstance( x, dict ) \
            and set( x ) == { 'source', 'site', 'anisotropy' } \
            and _texts( { k: x[k] for k in ( 'source', 'site' ) },
                        ( 'source', 'site' ) ) \
            and isinstance( x['anisotropy'], ( int, float ) )
    if not ok:
        bad( 'anisotropy must be null or {summary, uij: [{source, site,'
             ' anisotropy}]}' )

def _check_oclimax( o, bad ):
    # The oclimax entry of a triage.json (format in AGENTS.md).
    ok = isinstance( o, dict ) and set( o ) == { 'same_force_constants',
                                                 'checks', 'decision',
                                                 'summary' } \
        and _texts( { k: o[k] for k in ( 'same_force_constants',
                                         'summary' ) },
                    ( 'same_force_constants', 'summary' ) ) \
        and o['decision'] in ( 'phonondb', 'file', 'open' ) \
        and isinstance( o['checks'], list ) \
        and all( _texts( x, ( 'data', 'source', 'file', 'phonondb',
                              'uncertainty' ) ) for x in o['checks'] )
    if not ok:
        bad( 'oclimax must be {same_force_constants, checks: [{data,'
             ' source, file, phonondb, uncertainty}], decision (phonondb,'
             ' file or open), summary}' )

def _ruff( errors ):
    ruff = paths.venv / 'bin' / 'ruff'
    if not ruff.exists():
        errors.append( 'ruff not found (run "ncdataprep setup")' )
        return
    r = subprocess.run( [ str(ruff), 'check', '--quiet' ], check = False,
                        cwd = paths.repo )
    if r.returncode:
        errors.append( 'ruff found problems' )

def check():
    errors = []
    files = _tracked()
    _check_banners( files, errors )
    _check_marker( files, errors )
    for d in sorted( paths.materials.iterdir() ):
        # Folders not yet started by a worker hold only input for it:
        if d.is_dir() and not ( d / 'material.toml' ).exists():
            if any( f.name not in ( 'input', 'open.json', 'triage.json' )
                    for f in d.iterdir() ):
                errors.append( f'{d}: no material.toml, so only input/,'
                               ' open.json and triage.json allowed' )
            _check_provenance( d, errors )
            _check_open( d, errors )
            _check_triage( d, errors )
    ids = {}
    for m in materials.load():
        _check_material( m, errors )
        if m.patchid is not None:
            if m.patchid in ids:
                errors.append( f'patchid {m.patchid} of both {m.name} '
                               f'and {ids[m.patchid]}' )
            ids[m.patchid] = m.name
            if not 1 <= m.patchid <= 989:
                # Data patches are 09NNN0- (099900- is the CHANGELOG):
                errors.append( f'{m.name}: patchid must be 1 to 989' )
    for p in ncsetup.patch_files():
        n = ncsetup.patch_material( p )
        if n is None and not p.name.startswith( '08' ):
            errors.append( f'{p}: our NCrystal patches are named 08NN00- or,'
                           ' going with a material, 09NNNx- (x not 0)' )
        elif n is not None and n not in ids:
            errors.append( f'{p}: no material with patchid {n}' )
    _ruff( errors )
    days = ncsetup.age_days( tools.reviewed() )
    if days > tools.MAX_REVIEW_AGE_DAYS:
        errors.append( f'devel/reqs/tools.yml: versions reviewed {days} days'
                       ' ago: update them (or keep them) and the date' )
    for e in errors:
        print( 'ERROR:', e )
    if errors:
        raise SystemExit( f'{len(errors)} problem(s) found' )
    print( 'All checks passed' )
