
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


"""The materials in materials/, and running their scripts."""

import json
import os
import subprocess
import tomllib

from . import ncsetup, paths

SUBDIRS = ( 'scripts', 'input', 'output', 'results' )

class Material:

    def __init__( self, name ):
        self.name = name
        self.dir = paths.materials / name
        cfg = tomllib.loads( ( self.dir / 'material.toml' ).read_text() )
        unknown = set(cfg) - { 'stdlib', 'slow', 'quick', 'patchid',
                               'changelog', 'nctest_reason', 'parked',
                               'old_versions', 'unchanged',
                               'report_temps', 'ready_for_review',
                               'signed_off' }
        if unknown:
            raise SystemExit( f'{self.dir}/material.toml: unknown keys '
                              + ', '.join( sorted(unknown) ) )
        self.stdlib = cfg.get( 'stdlib', [] )
        self.slow = cfg.get( 'slow', [] )
        self.quick = cfg.get( 'quick', [] )
        self.patchid = cfg.get( 'patchid' )
        self.changelog = cfg.get( 'changelog' )
        self.nctest_reason = cfg.get( 'nctest_reason' )
        # Why work on the material waits (it then needs no results yet):
        self.parked = cfg.get( 'parked' )
        # Why output/ was made with older versions on purpose:
        self.old_versions = cfg.get( 'old_versions' )
        # Why the data file stays as it is (validation data is still made):
        self.unchanged = cfg.get( 'unchanged' )
        # Date the material was ready for review by the maintainer (papers
        # in, checked again against docs/process.md, questions in open.json):
        self.ready_for_review = cfg.get( 'ready_for_review' )
        # Date the maintainer signed off on the material (only then is it
        # delivered):
        self.signed_off = cfg.get( 'signed_off' )
        # Temperatures (K) of the comparisons in the report (solid, dotted):
        self.report_temps = cfg.get( 'report_temps', [ 293.15, 20 ] )

    def run( self, *, full = False, scripts = None ):
        # Runs the quick scripts (and before them the slow ones if full), or
        # the given scripts, with the .venv/ Python in the material folder.
        ncsetup.check_fresh()
        env = dict( os.environ )
        env['PYTHONPATH'] = os.pathsep.join(
            [ str(paths.pypath) ]
            + ( [ env['PYTHONPATH'] ] if env.get('PYTHONPATH') else [] ) )
        env['NCDATAPREP_MATERIAL'] = self.name
        for s in scripts or ( self.slow if full else [] ) + self.quick:
            print( f'>>> {self.name}: {s}', flush = True )
            subprocess.run( [ str(paths.venv_python), '-B', f'scripts/{s}' ],
                            cwd = self.dir, env = env, check = True )

OPEN_PAPER_KEYS = ( 'search', 'publication', 'need' )
TRIAGE_VERDICTS = ( '5.0.0', 'later' )

def load_open( d ):
    # Papers wanted and questions for the maintainer of the material folder
    # d, from its open.json (empty if none).
    f = d / 'open.json'
    o = json.loads( f.read_text() ) if f.exists() else {}
    return o.get( 'papers_wanted', [] ), o.get( 'questions', [] )

def load_triage( d ):
    # The triage of the material folder d (None if not triaged yet).
    f = d / 'triage.json'
    return json.loads( f.read_text() ) if f.exists() else None

def all_dirs():
    # All material folders, with or without a worker started.
    return sorted( d for d in paths.materials.iterdir() if d.is_dir() )

def names():
    return sorted( d.name for d in paths.materials.iterdir()
                   if ( d / 'material.toml' ).is_file() )

def load( selection = None ):
    sel = selection or names()
    for n in sel:
        if not ( paths.materials / n / 'material.toml' ).is_file():
            raise SystemExit( f'unknown material: {n}' )
    return [ Material( n ) for n in sel ]
