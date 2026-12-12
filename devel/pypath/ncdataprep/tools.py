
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


"""External tools (devel/reqs/tools.yml) from conda-forge, installed with
micromamba into build/tools/."""

import hashlib
import io
import os
import pathlib
import shutil
import subprocess
import tarfile
import urllib.request

from . import paths

_micromamba = ( 'https://conda.anaconda.org/conda-forge/linux-64/'
                'micromamba-2.9.0-0.tar.bz2' )

MAX_AGE_DAYS = 30 # of build/tools/env
MAX_REVIEW_AGE_DAYS = 90 # of the versions in devel/reqs/tools.yml

def pinned():
    return bool( os.environ.get( 'NCDATAPREP_TOOLS' ) )

def env():
    # The tools environment in use: $NCDATAPREP_TOOLS if set (e.g. one made
    # by install(lock)), else build/tools/env.
    if pinned():
        return pathlib.Path( os.environ['NCDATAPREP_TOOLS'] )
    return paths.tools / 'env'

def reviewed():
    # Date of the "# reviewed: YYYY-MM-DD" line of devel/reqs/tools.yml.
    for line in paths.tools_spec.read_text().splitlines():
        if line.startswith( '# reviewed:' ):
            return line.split( ':', 1 )[1].strip()
    raise SystemExit( f'no "# reviewed:" line in {paths.tools_spec}' )

def check_fresh():
    # Refuses to use an outdated build/tools/env (new work uses current
    # versions). Environments of lock files are never refused.
    from .ncsetup import age_days
    if pinned():
        print( f'NOTE: using tools of {env()}' )
        return
    f = env() / 'ncdataprep_installed'
    if not f.is_file():
        raise SystemExit( 'run "ncdataprep tools" first' )
    inst = f.read_text().split()
    if age_days( inst[0] ) > MAX_AGE_DAYS or inst[1:] != [ _spec_hash() ]:
        raise SystemExit( f'{env()} is more than {MAX_AGE_DAYS} days old or'
                          ' not of devel/reqs/tools.yml: run "ncdataprep'
                          ' tools"' )

def _spec_hash():
    return hashlib.sha256( paths.tools_spec.read_bytes() ).hexdigest()[:12]

def _mm( *args ):
    mm = paths.tools / 'bin' / 'micromamba'
    if not mm.is_file():
        mm.parent.mkdir( parents = True, exist_ok = True )
        with urllib.request.urlopen( _micromamba, timeout = 300 ) as r:
            data = r.read()
        with tarfile.open( fileobj = io.BytesIO( data ), mode = 'r:bz2' ) as t:
            mm.write_bytes( t.extractfile( 'bin/micromamba' ).read() )
        mm.chmod( 0o755 )
    return subprocess.run(
        [ str( mm ), *args ], check = True, capture_output = True, text = True,
        env = dict( os.environ, MAMBA_ROOT_PREFIX = str( paths.tools
                                                         / 'root' ) ) ).stdout

def install( lock = None ):
    # Installs devel/reqs/tools.yml into build/tools/env, or exactly the
    # packages of a lock file (see export) into build/tools/lock-<hash>.
    if lock:
        h = hashlib.sha256( pathlib.Path( lock ).read_bytes() ).hexdigest()
        d = paths.tools / f'lock-{h[:12]}'
        spec = [ '--file', str( lock ) ]
    else:
        d, spec = paths.tools / 'env', [ '-f', str( paths.tools_spec ) ]
    if d.exists():
        shutil.rmtree( d )
    _mm( 'create', '-y', '-q', '-p', str( d ), *spec )
    if not lock:
        import datetime
        ( d / 'ncdataprep_installed' ).write_text(
            f'{datetime.date.today().isoformat()} {_spec_hash()}\n' )
    print( f'Installed tools in {d}' )
    if lock:
        print( f'Use them with: export NCDATAPREP_TOOLS={d}' )

def export( path ):
    # Writes the exact packages (URLs and md5 sums) of the tools environment
    # in use to a lock file.
    e = env()
    if not ( e / 'conda-meta' ).is_dir():
        raise SystemExit( f'{e} is not a conda environment' )
    text = _mm( 'env', 'export', '-p', str( e ), '--explicit', '--md5' )
    pathlib.Path( path ).write_text( text )
