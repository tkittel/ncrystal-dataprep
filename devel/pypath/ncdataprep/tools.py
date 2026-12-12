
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

import io
import os
import shutil
import subprocess
import tarfile
import urllib.request

from . import paths

_micromamba = ( 'https://conda.anaconda.org/conda-forge/linux-64/'
                'micromamba-2.9.0-0.tar.bz2' )

def install():
    mm = paths.tools / 'bin' / 'micromamba'
    if not mm.is_file():
        mm.parent.mkdir( parents = True, exist_ok = True )
        with urllib.request.urlopen( _micromamba, timeout = 300 ) as r:
            data = r.read()
        with tarfile.open( fileobj = io.BytesIO( data ), mode = 'r:bz2' ) as t:
            mm.write_bytes( t.extractfile( 'bin/micromamba' ).read() )
        mm.chmod( 0o755 )
    env = paths.tools / 'env'
    if env.exists():
        shutil.rmtree( env )
    subprocess.run( [ str( mm ), 'create', '-y', '-q', '-p', str( env ),
                      '-f', str( paths.tools_spec ) ], check = True,
                    env = dict( os.environ, MAMBA_ROOT_PREFIX = str(
                        paths.tools / 'root' ) ) )
    print( f'Installed tools in {env}' )
