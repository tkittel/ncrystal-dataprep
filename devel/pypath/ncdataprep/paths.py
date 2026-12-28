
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


"""Locations in the repository."""

import os
import pathlib

repo = pathlib.Path(__file__).resolve().parent.parent.parent.parent
materials = repo / 'materials'
build = repo / 'build'
# The Python environment with NCrystal: .venv/, or one with the versions of
# a material made by "ncdataprep setup --versions" if $NCDATAPREP_VENV:
venv_pinned = bool( os.environ.get( 'NCDATAPREP_VENV' ) )
venv = pathlib.Path( os.environ['NCDATAPREP_VENV'] ) if venv_pinned \
    else repo / '.venv'
venv_python = venv / 'bin' / 'python3'
ncsrc = venv / 'ncrystal-src' if venv_pinned else build / 'ncrystal-src'
ncstate = venv / 'ncdataprep_state.json' if venv_pinned \
    else build / 'ncrystal_state.json'
ncrystal_cfg = repo / 'ncrystal' / 'ncrystal.toml'

def rel( f ):
    # A path for messages: relative to the repository where it is inside.
    f = pathlib.Path( f )
    return f.relative_to( repo ) if f.is_relative_to( repo ) else f
ncrystal_discussed = repo / 'ncrystal' / 'discussed.toml'
ncrystal_patches = repo / 'ncrystal' / 'patches'
requirements = repo / 'devel' / 'reqs' / 'requirements.txt'
pypath = repo / 'devel' / 'pypath'
tools_spec = repo / 'devel' / 'reqs' / 'tools.yml'
tools = build / 'tools'
