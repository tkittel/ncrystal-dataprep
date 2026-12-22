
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


"""Command line interface of ncdataprep."""

import argparse
import subprocess

from . import (
    checks,
    deliver,
    exfor,
    materials,
    mpsearch,
    ncsetup,
    nctest,
    paths,
    report,
    status,
    tools,
)

def _sizes( mats ):
    # Size on disk of all git objects ever under each material folder.
    for m in mats:
        objs = subprocess.run(
            [ 'git', '-C', str(paths.repo), 'rev-list', '--objects', '--all',
              '--', f'materials/{m.name}' ], check = True,
            capture_output = True, text = True ).stdout
        ids = '\n'.join( e.split()[0] for e in objs.splitlines()
                         if len( e.split() ) > 1 )
        out = subprocess.run(
            [ 'git', '-C', str(paths.repo), 'cat-file',
              '--batch-check=%(objectsize:disk)' ], input = ids + '\n',
            check = True, capture_output = True, text = True ).stdout
        n = sum( int(x) for x in out.split() if x.isdigit() )
        print( f'{n/1e6:8.2f} MB  {m.name}' )

def main():
    p = argparse.ArgumentParser( prog = 'ncdataprep' )
    sub = p.add_subparsers( dest = 'mode', required = True )
    s = sub.add_parser( 'setup', help = ( 'create .venv/ with the Python '
                                          'packages and NCrystal' ) )
    s.add_argument( '--update', action = 'store_true',
                    help = 'fetch the NCrystal sources again' )
    s.add_argument( '--versions', help = (
        'instead create build/venv-<hash>/ with the versions recorded in this'
        ' versions_<script>.json of a material (NCrystal from'
        ' ncrystal/ncrystal.toml, with the recorded patches)' ) )
    s = sub.add_parser( 'tools', help = ( 'install external tools (e.g. '
                                          'Quantum ESPRESSO) from '
                                          'conda-forge' ) )
    s.add_argument( '--lock', help = ( 'install exactly the tools recorded '
                                       'in this lock file of a material' ) )
    s = sub.add_parser( 'run', help = ( 'run the quick scripts of materials '
                                        '(all if none given)' ) )
    s.add_argument( 'materials', nargs = '*' )
    s.add_argument( '--full', action = 'store_true',
                    help = 'run the slow scripts first' )
    s.add_argument( '--script', action = 'append',
                    help = 'run only this script (can be repeated)' )
    sub.add_parser( 'check', help = 'check the repository contents' )
    s = sub.add_parser( 'nctest', help = ( 'run the NCrystal tests with the '
                                           'delivered data files, updating '
                                           'reference logs' ) )
    s.add_argument( '--force', action = 'store_true',
                    help = 'also rerun those with unchanged inputs' )
    sub.add_parser( 'report', help = ( 'PDF report of all materials, for '
                                       'review (build/report/report.pdf)' ) )
    s = sub.add_parser( 'deliver', help = ( 'rebuild the delivery branch of '
                                            'ncrystal-datalib' ) )
    s.add_argument( 'datalib', help = 'checkout of ncrystal-datalib' )
    s.add_argument( '--push', action = 'store_true',
                    help = 'force-push the rebuilt delivery branch' )
    s.add_argument( '--assisted-by', metavar = 'AGENT',
                    help = 'add an Assisted-by trailer to the commits' )
    s = sub.add_parser( 'exfor', help = ( 'search all of EXFOR for measured '
                                          'cross sections' ) )
    s.add_argument( 'patterns', nargs = '*', help = (
        'regular expressions (any case), all of which must match the '
        'reaction code (e.g. "9-F-CMP", "3-LI-0"), sample text (e.g. "LIF") '
        'or title' ) )
    s.add_argument( '--process', default = 'N,TOT',
                    help = 'process (default N,TOT, empty for any)' )
    s.add_argument( '--emax', type = float, default = 100.0,
                    help = 'only data reaching below this energy (eV, 0 for '
                    'any)' )
    s.add_argument( '--update', action = 'store_true',
                    help = 'update build/exfor_json and the index first' )
    s = sub.add_parser( 'mpsearch', help = ( 'Materials Project entries '
                                             'matching data files, as notes '
                                             'for their materials' ) )
    s.add_argument( 'files', nargs = '+', help = 'data files of NCrystal' )
    s = sub.add_parser( 'status', help = ( 'state of all materials, papers'
                                           ' wanted and questions' ) )
    s.add_argument( '--papers', metavar = 'FILE', help = (
        'write the papers wanted by all materials, one search per line' ) )
    s = sub.add_parser( 'sizes', help = ( 'git history size of materials '
                                          '(all if none given)' ) )
    s.add_argument( 'materials', nargs = '*' )
    args = p.parse_args()
    if args.mode == 'setup':
        if args.versions:
            ncsetup.setup_pinned( args.versions )
        else:
            ncsetup.setup( update = args.update )
    elif args.mode == 'tools':
        tools.install( lock = args.lock )
    elif args.mode == 'run':
        for m in materials.load( args.materials ):
            m.run( full = args.full, scripts = args.script )
    elif args.mode == 'check':
        checks.check()
    elif args.mode == 'nctest':
        nctest.run( force = args.force )
    elif args.mode == 'report':
        report.report()
    elif args.mode == 'deliver':
        deliver.deliver( args.datalib, push = args.push,
                         trailer = args.assisted_by )
    elif args.mode == 'exfor':
        if args.update:
            exfor.update()
        if args.patterns:
            exfor.search( args.patterns, process = args.process,
                          emax = args.emax )
    elif args.mode == 'status':
        status.status( papers = args.papers )
    elif args.mode == 'mpsearch':
        mpsearch.run( args.files )
    elif args.mode == 'sizes':
        _sizes( materials.load( args.materials ) )
