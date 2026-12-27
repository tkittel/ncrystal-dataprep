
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


"""Building the NCrystal used for production, into .venv/ (or into a
separate environment with the versions recorded for a material)."""

import datetime
import hashlib
import json
import platform
import re
import shutil
import subprocess
import sys
import tomllib

from . import paths

MAX_AGE_DAYS = 30 # of packages and NCrystal sources of .venv/

def _run( cmd, **kw ):
    print( '>>>', ' '.join( str(c) for c in cmd ), flush = True )
    subprocess.run( [ str(c) for c in cmd ], check = True, **kw )

def _git( src, *args, capture = False ):
    if capture:
        return subprocess.run( [ 'git', '-C', str(src), *args ],
                               check = True, capture_output = True,
                               text = True ).stdout.strip()
    return _run( [ 'git', '-C', src, *args ] )

def patch_files():
    return sorted( paths.ncrystal_patches.glob( '*.patch' ) )

def patch_material( p ):
    # The patchid of the material a patch goes with (named 09NNNx-, x not 0,
    # applied right after the data patch 09NNN0- of material NNN), or None.
    m = re.match( r'09(\d{3})[1-9]-', p.name )
    return int( m.group( 1 ) ) if m else None

def base_patches():
    return [ p for p in patch_files() if patch_material( p ) is None ]

def material_patches( m ):
    return [ p for p in patch_files() if patch_material( p ) == m.patchid ]

def _sha( data ):
    return hashlib.sha256( data ).hexdigest()

def state( f = None ):
    # What is (or was last) installed: None if nothing.
    f = f or paths.ncstate
    return json.loads( f.read_text() ) if f.exists() else None

def _today():
    return datetime.date.today().isoformat()

def age_days( date ):
    return ( datetime.date.today()
             - datetime.date.fromisoformat( date ) ).days

def check_fresh():
    # Refuses to run with an outdated .venv/ (new work uses current
    # versions). Environments made with --versions are never refused.
    st = state()
    if not st:
        raise SystemExit( 'run "ncdataprep setup" first' )
    if paths.venv_pinned:
        print( f'NOTE: using versions of {st["pinned_from"]}' )
        return
    for k, what in ( ( 'packages_installed', 'setup' ),
                     ( 'sources_fetched', 'setup --update' ) ):
        if age_days( st.get( k, '2000-01-01' ) ) > MAX_AGE_DAYS:
            raise SystemExit( f'.venv/ is more than {MAX_AGE_DAYS} days old'
                              f' ({k}): run "ncdataprep {what}"' )

def _fetch( src, repo, ref ):
    if src.exists():
        shutil.rmtree( src )
    src.mkdir( parents = True )
    _git( src, 'init', '-q' )
    _git( src, 'fetch', '--depth', '1', repo, ref )
    _git( src, 'checkout', '-q', '--detach', 'FETCH_HEAD' )

def _patch_by_hash( name, sha ):
    # A patch file of ncrystal/patches/ as it was when it had this hash
    # (looked up in the git history of this repository).
    f = paths.ncrystal_patches / name
    if f.is_file() and _sha( f.read_bytes() ) == sha:
        return f.read_bytes()
    rel = f.relative_to( paths.repo ).as_posix()
    for c in subprocess.run(
            [ 'git', '-C', str(paths.repo), 'log', '--format=%H', '--', rel ],
            check = True, capture_output = True, text = True ).stdout.split():
        data = subprocess.run( [ 'git', '-C', str(paths.repo), 'show',
                                 f'{c}:{rel}' ], check = False,
                               capture_output = True ).stdout
        if _sha( data ) == sha:
            return data
    raise SystemExit( f'patch {name} with sha256 {sha} not found' )

def _install_ncrystal( venv, src, patches ):
    # patches: list of (name, contents).
    _git( src, 'reset', '-q', '--hard' )
    _git( src, 'clean', '-q', '-fdx' )
    pdir = venv / 'ncdataprep_patches'
    if pdir.exists():
        shutil.rmtree( pdir )
    pdir.mkdir()
    for name, data in patches:
        ( pdir / name ).write_bytes( data )
        _git( src, 'apply', '--index', pdir / name )
    py = venv / 'bin' / 'python3'
    for pkg in ( 'ncrystal_core', 'ncrystal_python' ):
        _run( [ py, '-m', 'pip', 'install', '-q', '--force-reinstall',
                '--no-deps', src / pkg ] )
    return subprocess.run( [ py, '-c', 'import NCrystal;'
                             'print(NCrystal.__version__)' ], check = True,
                           capture_output = True, text = True ).stdout.strip()

def setup( *, update = False ):
    # Creates .venv with the packages of devel/reqs/requirements.txt, and
    # NCrystal from ncrystal/ncrystal.toml with ncrystal/patches/ applied.
    # The sources are only fetched again with update=True (or when missing),
    # and NCrystal is only rebuilt when sources or patches changed.
    if paths.venv_pinned:
        raise SystemExit( 'unset NCDATAPREP_VENV to set up .venv/' )
    cfg = tomllib.loads( paths.ncrystal_cfg.read_text() )
    venv, src = paths.repo / '.venv', paths.build / 'ncrystal-src'
    py = venv / 'bin' / 'python3'
    if not py.exists():
        _run( [ sys.executable, '-m', 'venv', venv ] )
    _run( [ py, '-m', 'pip', 'install', '-q', '--upgrade', 'pip' ] )
    _run( [ py, '-m', 'pip', 'install', '-q', '--upgrade', '-r',
            paths.requirements ] )
    old = state() or {}
    fh = src / '.git' / 'FETCH_HEAD'
    fetched = old.get( 'sources_fetched' ) or ( datetime.date.fromtimestamp(
        fh.stat().st_mtime ).isoformat() if fh.exists() else '2000-01-01' )
    if update or not ( src / '.git' ).is_dir():
        _fetch( src, cfg['repo'], cfg['ref'] )
        fetched = _today()
    commit = _git( src, 'rev-parse', 'HEAD', capture = True )
    patches = { p.name : _sha( p.read_bytes() ) for p in patch_files() }
    new = { 'repo' : cfg['repo'], 'ref' : cfg['ref'], 'commit' : commit,
            'patches' : patches }
    if not all( old.get(k) == v for k, v in new.items() ):
        if paths.ncstate.exists():
            paths.ncstate.unlink()
        old['version'] = _install_ncrystal(
            venv, src, [ ( p.name, p.read_bytes() ) for p in patch_files() ] )
    new.update( version = old['version'], sources_fetched = fetched,
                packages_installed = _today() )
    paths.ncstate.write_text( json.dumps( new, indent = 1 ) + '\n' )
    print( 'NCrystal', new['version'], commit, 'in', venv )

def setup_pinned( versions_file ):
    # Creates build/venv-<hash>/ with the Python packages and the NCrystal
    # patches recorded in a versions_<script>.json of a material, for
    # rerunning it with those versions. NCrystal itself is the one of
    # ncrystal/ncrystal.toml: no commit is recorded, as history may be
    # rewritten.
    vf = paths.repo / versions_file if not str( versions_file ).startswith(
        '/' ) else versions_file
    v = json.loads( vf.read_text() )
    venv = paths.build / f'venv-{_sha( vf.read_bytes() )[:12]}'
    if v['python'] != platform.python_version():
        print( f'WARNING: recorded with Python {v["python"]}, using '
               f'{platform.python_version()}' )
    if venv.exists():
        shutil.rmtree( venv )
    _run( [ sys.executable, '-m', 'venv', venv ] )
    py = venv / 'bin' / 'python3'
    _run( [ py, '-m', 'pip', 'install', '-q', '--upgrade', 'pip' ] )
    _run( [ py, '-m', 'pip', 'install', '-q',
            *( f'{k}=={x}' for k, x in v['packages'].items() ) ] )
    nc = v['ncrystal']
    src = venv / 'ncrystal-src'
    cfg = tomllib.loads( paths.ncrystal_cfg.read_text() )
    _fetch( src, cfg['repo'], cfg['ref'] )
    version = _install_ncrystal( venv, src, [
        ( n, _patch_by_hash( n, h ) ) for n, h in nc['patches'].items() ] )
    if version != nc['version']:
        print( f'WARNING: recorded with NCrystal {nc["version"]}, using'
               f' {version}' )
    st = { **nc, 'repo' : cfg['repo'], 'ref' : cfg['ref'],
           'commit' : _git( src, 'rev-parse', 'HEAD', capture = True ),
           'version' : version, 'pinned_from' : str(
        vf.relative_to( paths.repo ) if vf.is_relative_to( paths.repo )
        else vf ), 'packages_installed' : _today() }
    ( venv / 'ncdataprep_state.json' ).write_text( json.dumps( st, indent = 1 )
                                                   + '\n' )
    print( f'Installed in {venv}' )
    print( f'Use it with: export NCDATAPREP_VENV={venv}' )
