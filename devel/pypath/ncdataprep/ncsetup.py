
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


"""Building the NCrystal used for production, into .venv/."""

import hashlib
import json
import shutil
import subprocess
import sys
import tomllib

from . import paths

_state_file = paths.build / 'ncrystal_state.json'

def _run( cmd, **kw ):
    print( '>>>', ' '.join( str(c) for c in cmd ), flush = True )
    subprocess.run( [ str(c) for c in cmd ], check = True, **kw )

def _git( *args, capture = False ):
    if capture:
        return subprocess.run( [ 'git', '-C', str(paths.ncsrc), *args ],
                               check = True, capture_output = True,
                               text = True ).stdout.strip()
    return _run( [ 'git', '-C', paths.ncsrc, *args ] )

def patch_files():
    return sorted( paths.ncrystal_patches.glob( '*.patch' ) )

def state():
    # What is (or was last) installed: None if nothing.
    if not _state_file.exists():
        return None
    return json.loads( _state_file.read_text() )

def setup( *, update = False ):
    # Creates .venv with the packages of devel/reqs/requirements.txt, and
    # NCrystal from ncrystal/ncrystal.toml with ncrystal/patches/ applied.
    # The sources are only fetched again with update=True (or when missing),
    # and NCrystal is only rebuilt when sources or patches changed.
    cfg = tomllib.loads( paths.ncrystal_cfg.read_text() )
    if not paths.venv_python.exists():
        _run( [ sys.executable, '-m', 'venv', paths.venv ] )
    _run( [ paths.venv_python, '-m', 'pip', 'install', '-q', '--upgrade',
            'pip' ] )
    _run( [ paths.venv_python, '-m', 'pip', 'install', '-q', '-r',
            paths.requirements ] )
    if update or not ( paths.ncsrc / '.git' ).is_dir():
        if paths.ncsrc.exists():
            shutil.rmtree( paths.ncsrc )
        paths.ncsrc.mkdir( parents = True )
        _git( 'init', '-q' )
        _git( 'fetch', '--depth', '1', cfg['repo'], cfg['ref'] )
        _git( 'checkout', '-q', '--detach', 'FETCH_HEAD' )
    commit = _git( 'rev-parse', 'HEAD', capture = True )
    patches = { p.name : hashlib.sha256( p.read_bytes() ).hexdigest()
                for p in patch_files() }
    new_state = { 'repo' : cfg['repo'], 'ref' : cfg['ref'],
                  'commit' : commit, 'patches' : patches }
    old = state()
    if old and all( old.get(k) == v for k, v in new_state.items() ):
        print( 'NCrystal is up to date:', old['version'], commit )
        return
    _git( 'reset', '-q', '--hard' )
    _git( 'clean', '-q', '-fdx' )
    for p in patch_files():
        _git( 'apply', '--index', p )
    if _state_file.exists():
        _state_file.unlink()
    for pkg in ( 'ncrystal_core', 'ncrystal_python' ):
        _run( [ paths.venv_python, '-m', 'pip', 'install', '-q',
                '--force-reinstall', '--no-deps', paths.ncsrc / pkg ] )
    new_state['version'] = subprocess.run(
        [ paths.venv_python, '-c',
          'import NCrystal; print(NCrystal.__version__)' ],
        check = True, capture_output = True, text = True ).stdout.strip()
    _state_file.write_text( json.dumps( new_state, indent = 1 ) + '\n' )
    print( 'Installed NCrystal', new_state['version'], commit )
