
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


"""Helpers for the scripts of the materials (run by "ncdataprep run")."""

import contextlib
import importlib.metadata
import json
import os
import pathlib
import platform
import sys

import NCrystal as NC

from . import ncsetup, paths

# Python packages whose versions are recorded, if installed:
_recorded = ( 'numpy', 'scipy', 'matplotlib', 'spglib', 'phonopy',
              'mp-api', 'pymatgen', 'euphonic', 'ase', 'gemmi' )

# Sites whose uij eigenvalues differ by less than this (relative to their
# mean) are treated as isotropic, and their uij omitted from data files.
# Provisional: to be revisited with an overview of all materials (costs of
# uij in speed and memory versus their effect on cross sections).
ANISO_THRESHOLD = 0.05

def anisotropy( uij_eigenvalues ):
    e = sorted( uij_eigenvalues )
    return ( e[-1] - e[0] ) / ( sum( e ) / len( e ) )

def material_dir():
    return paths.materials / os.environ['NCDATAPREP_MATERIAL']

def subdir( name, *, create = False ):
    # One of scripts, input, output or results of the material.
    d = material_dir() / name
    if create:
        d.mkdir( exist_ok = True )
    return d

def upstream_ncmat( filename ):
    # A data file as it is in the NCrystal sources (without our changes).
    return paths.ncsrc / 'data' / filename

def ncsrc_version():
    # Version of the NCrystal sources of upstream_ncmat (odd patch number:
    # development snapshot).
    return ( paths.ncsrc / 'VERSION' ).read_text().strip()

def release_version():
    # The NCrystal release the data files are compared with ("the file of
    # NCrystal 4.4.6"). Apart from the format, the files of ncsrc_version()
    # give the same cross sections, within 1% for CaSiO3, Lu2SiO5 and
    # Y2SiO5 (positions rounded in the conversion to @ATOMSITES).
    return '4.4.6'

def versions():
    nc = ncsetup.state() or {}
    pkgs = {}
    for p in _recorded:
        with contextlib.suppress( importlib.metadata.PackageNotFoundError ):
            pkgs[p] = importlib.metadata.version( p )
    return { 'python' : platform.python_version(),
             'system' : f'{platform.system()} {platform.machine()}',
             'ncrystal' : { k : nc.get(k) for k in ( 'version', 'repo',
                                                     'patches' ) },
             'packages' : pkgs,
             **( { 'pinned_from' : nc['pinned_from'] }
                 if nc.get( 'pinned_from' ) else {} ) }

def record_versions( outdir, extra = None, tools = False ):
    # Writes versions_<script>.json in outdir, with the versions of what was
    # used by the running script (and extra, e.g. versions of other codes),
    # and if tools, the exact packages of the tools environment in
    # tools_<script>.lock (see "ncdataprep tools --lock").
    v = versions()
    if extra:
        v.update( extra )
    script = pathlib.Path( sys.argv[0] ).stem
    if tools:
        from . import tools as t
        t.export( pathlib.Path( outdir ) / f'tools_{script}.lock' )
        v['tools_lock'] = f'tools_{script}.lock'
        if t.pinned():
            v['tools_pinned_from'] = str( t.env() )
    f = pathlib.Path( outdir ) / f'versions_{script}.json'
    f.write_text( json.dumps( v, indent = 1, sort_keys = True ) + '\n' )
    return f

def with_header( source, header ):
    # Text of the data file source with its comment lines before the first
    # data line replaced by header (as given to NCMATComposer.add_comments
    # after '<<disableautotitle>>', ''), and every other line kept as it is.
    # For files changed only in their header: NCMATComposer would rewrite
    # the numbers of the data lines (rounding, formatting).
    lines = pathlib.Path( source ).read_text().splitlines()
    i = next( i for i, ln in enumerate( lines )
              if i > 0 and ln.strip() and not ln.startswith( '#' ) )
    com = [ '#' if not ln.strip() else f'# {ln.rstrip()}'
            for ln in [ '', *header.strip( '\n' ).split( '\n' ), '' ] ]
    return '\n'.join( [ lines[0], *com, *lines[i:] ] ) + '\n'

def write_ncmat_text( text, filename, where = 'results' ):
    # As write_ncmat, for the text of a data file.
    NC.directMultiCreate( text )
    f = subdir( where, create = True ) / filename
    f.write_text( text )
    print( 'Wrote', f.relative_to( paths.repo ) )
    return f

def write_ncmat( composer, filename, where = 'results' ):
    # Writes a data file to results/ (or output/ for one only used for
    # comparisons), after checking that NCrystal loads it.
    return write_ncmat_text( composer.create_ncmat(), filename, where )
