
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

"""NCrystal tests of the delivered data files, and the patches of the
materials with their reference log updates (see docs/delivery.md)."""

import hashlib
import json
import os
import re
import shutil
import subprocess

from . import deliver, ncsetup, paths

_wt = paths.build / 'nctest' / 'ncrystal'
_venv = paths.build / 'nctest' / 'venv'
_res = ( 'devel/simplebuild/simplebuild_cache/cache_cfg_reldbg/bld_reldbg/'
         'testresults' )
_ref = 'devel/simplebuild/simplebuild_cache/cache_cfg_reldbg/install_reldbg/'\
       'tests/testref'

def _git( *args, cwd = _wt ):
    return subprocess.run( [ 'git', '-C', str( cwd ), *args ], check = True,
                           capture_output = True, text = True ).stdout

_dlgit = paths.build / 'datalib.git'

def datalib_patches( fetch = False ):
    # The NCrystal patches on main of ncrystal-datalib which are not ours
    # (applied before ours there, so also here), as (name, text), from a
    # copy of main updated with fetch=True (by nctest and deliver).
    if fetch:
        if not _dlgit.is_dir():
            subprocess.run( [ 'git', 'init', '-q', '--bare', str( _dlgit ) ],
                            check = True )
        _git( 'fetch', '-q', deliver.DATALIB_REPO, '+main:refs/heads/main',
              cwd = _dlgit )
    if not _dlgit.is_dir():
        raise SystemExit( 'run "ncdataprep nctest" first' )
    d = 'wasm/patches/'
    names = _git( 'ls-tree', '--name-only', 'main', d, cwd = _dlgit ).split()
    return [ ( n[len(d):], _git( 'show', f'main:{n}', cwd = _dlgit ) )
             for n in names if n.endswith( '.patch' )
             and not n[len(d):].startswith( ( '08', '09' ) ) ]

def _apply( text ):
    subprocess.run( [ 'git', '-C', str( _wt ), 'apply', '--index', '-' ],
                    input = text, text = True, check = True )

def _commit( msg ):
    # Local commits in the worktree only, as baselines for the next diff.
    _git( '-c', 'user.name=ncdataprep', '-c', 'user.email=none', 'commit',
          '-q', '--allow-empty', '-m', msg )

def _setup_worktree( commit ):
    # A clean checkout of the commit of .venv/, and a venv for its tests.
    sb = 'devel/simplebuild'
    old = _wt.with_name( _wt.name + '.old' )
    if _wt.is_dir() and subprocess.run( [ 'git', '-C', str( _wt ),
                                          'rev-parse' ], check = False,
                                        capture_output = True ).returncode:
        # "setup --update" made a new clone: new worktree, same build cache.
        shutil.rmtree( old, ignore_errors = True )
        _wt.rename( old )
    if not _wt.is_dir():
        _wt.parent.mkdir( parents = True, exist_ok = True )
        subprocess.run( [ 'git', '-C', str( paths.ncsrc ), 'worktree', 'add',
                          '--detach', str( _wt ), commit ], check = True )
        if ( old / sb ).is_dir():
            shutil.rmtree( _wt / sb )
            ( old / sb ).rename( _wt / sb )
        shutil.rmtree( old, ignore_errors = True )
    _git( 'checkout', '-q', '--detach', '-f', commit )
    _git( 'reset', '-q', '--hard' )
    _git( 'clean', '-q', '-fdx', '-e', 'devel/simplebuild/' )
    # NCrystal has no ruff config, so stop ruff from finding ours above,
    # with its own minimum Python version:
    pyv = re.search( r'requires-python *= *">= *3\.(\d+)',
                     ( _wt / 'pyproject.toml' ).read_text() ).group( 1 )
    ( _wt.parent / 'ruff.toml' ).write_text( f'target-version = "py3{pyv}"\n' )
    reqs = _wt / 'devel' / 'reqs' / 'requirements_all_and_devel.txt'
    mark = _venv / 'ncdataprep_reqs.sha256'
    sha = hashlib.sha256( reqs.read_bytes() ).hexdigest()
    if not mark.exists() or mark.read_text() != sha:
        subprocess.run( [ paths.venv / 'bin' / 'python3', '-m', 'venv',
                          '--clear', _venv ], check = True )
        subprocess.run( [ _venv / 'bin' / 'python3', '-m', 'pip', 'install',
                          '-q', '-r', reqs ], check = True )
        mark.write_text( sha )

def _run_tests():
    # Builds and runs all tests: returns (tests whose reference log differs,
    # tests which fail otherwise).
    env = dict( os.environ, VIRTUAL_ENV = str( _venv ),
                PATH = f'{_venv}/bin:{os.environ["PATH"]}' )
    shutil.rmtree( _wt / _res, ignore_errors = True ) # no stale results
    subprocess.run( [ _wt / 'devel' / 'bin' / 'ncdevtool', 'sb', '-t' ],
                    env = env, check = False )
    if not any( ( _wt / _res ).glob( '*/ec.txt' ) ):
        raise SystemExit( 'ERROR: NCrystal build failed (see above)' )
    logs, bad = [], []
    for d in sorted( ( _wt / _res ).iterdir() ):
        if not ( d / 'ec.txt' ).exists():
            continue
        if ( d / 'ec.txt' ).read_text().strip() != '0':
            bad.append( d.name )
        elif ( d / 'refdiff.log' ).exists() and \
             ( d / 'refdiff.log' ).read_text().strip():
            logs.append( d.name )
    return logs, bad

def _key( commit, dlpatches, upto ):
    # What the results of a material depend on: NCrystal, the patches of
    # ncrystal-datalib and ours, the data files of the materials up to and
    # including it.
    h = hashlib.sha256( commit.encode() )
    for n, t in dlpatches:
        h.update( n.encode() + t.encode() )
    for p in ncsetup.patch_files():
        h.update( p.read_bytes() )
    for m in upto:
        for f in m.stdlib:
            h.update( f.encode() + ( m.dir / 'results' / f ).read_bytes() )
        h.update( ( m.nctest_reason or '' ).encode() )
    return h.hexdigest()

def result_dir( m ):
    return m.dir / 'results' / 'nctest'

def stored( m ):
    # The stored results of a material: dict with key, patch, logs, failures.
    f = result_dir( m ) / 'nctest.json'
    if not f.exists():
        return None
    d = json.loads( f.read_text() )
    d['patch'] = ( result_dir( m ) / 'ncrystal.patch' ).read_text()
    return d

def current_keys( fetch = False ):
    commit = ncsetup.state()['commit']
    dlp = datalib_patches( fetch ) if fetch or _dlgit.is_dir() else []
    mats = deliver.tested()
    return { m.name : _key( commit, dlp, mats[:i+1] )
             for i, m in enumerate( mats ) }

def run( force = False ):
    # Tests the data files of all materials with a patchid, in the order of
    # deliver.tested(), each on top of the earlier ones, updating the
    # reference logs which differ. Writes results/nctest/ of each material
    # (skipped if its key is unchanged, unless force).
    commit = ncsetup.state()['commit']
    mats = deliver.tested()
    keys = current_keys( fetch = True )
    todo = [ m for m in mats if force or ( stored( m ) or {} ).get( 'key' )
             != keys[m.name] ]
    if not todo:
        print( 'All NCrystal test results are up to date' )
        return
    _setup_worktree( commit )
    for _n, t in datalib_patches():
        _apply( t )
    for p in ncsetup.base_patches():
        _apply( p.read_text() )
    signed = [ m for m in mats if m.signed_off ]
    if signed:
        _apply( deliver.changelog_patch( signed ) )
    _commit( 'base' )
    redo = False
    for m in mats:
        # Our patches going with the material (applied after its data patch
        # when delivered, the same tree in the end):
        for p in ncsetup.material_patches( m ):
            _apply( p.read_text() )
        _commit( f'{m.name} patches' )
        if not redo and m not in todo:
            _apply( stored( m )['patch'] )
            _commit( m.name )
            continue
        redo = True
        for f in m.stdlib:
            shutil.copyfile( m.dir / 'results' / f, _wt / 'data' / f )
        files = deliver.exclude_refnc( _wt, m )
        logs, bad = _run_tests()
        for t in logs:
            src = ( _wt / _ref / f'{t}.log' ).resolve()
            shutil.copyfile( _wt / _res / t / 'output.log', src )
            files.append( str( src.relative_to( _wt ) ) )
        _git( 'add', '-A', 'data', *files )
        patch = _git( 'diff', '--cached', '--', 'data', *files )
        d = result_dir( m )
        d.mkdir( parents = True, exist_ok = True )
        ( d / 'ncrystal.patch' ).write_text( patch )
        ( d / 'nctest.json' ).write_text( json.dumps(
            { 'key' : keys[m.name], 'updated_logs' : files,
              'failures' : bad }, indent = 1 ) + '\n' )
        _commit( m.name )
        print( f'{m.name}: {len(files)} reference log(s) updated'
               + ( f', FAILURES: {" ".join(bad)}' if bad else '' ) )
