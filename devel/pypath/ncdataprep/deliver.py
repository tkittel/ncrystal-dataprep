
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


"""Delivery to a checkout of ncrystal-datalib (see docs/delivery.md)."""

import pathlib
import re
import shutil
import subprocess
import textwrap

from . import materials, ncsetup, paths

_refnc = 'tests/scripts/refnc4d4.py'
_refnclog = 'tests/scripts/refnc4d4.log'
_changelog = 'docs/changes_for_changelog_stdlib.txt'

def _git( *args, cwd = paths.ncsrc ):
    return subprocess.run( [ 'git', '-C', str(cwd), *args ], check = True,
                           capture_output = True, text = True ).stdout

def _diff_with( changes ):
    # Diff of the NCrystal sources with files replaced ({path:text}).
    for f, text in changes.items():
        ( paths.ncsrc / f ).write_text( text )
    try:
        return _git( 'diff', '--', *changes )
    finally:
        _git( 'checkout', '--', *changes )

def delivered():
    # Materials with a data file patch, in order of patchid.
    return sorted( ( m for m in materials.load() if m.patchid is not None ),
                   key = lambda m: m.patchid )

def _material_patch( m, key ):
    # Data files and reference log updates, from "ncdataprep nctest".
    from . import nctest
    r = nctest.stored( m )
    if not r or r['key'] != key:
        raise SystemExit( f'{m.name}: NCrystal test results missing or out of'
                          ' date (run "ncdataprep nctest")' )
    if r['failures']:
        raise SystemExit( f'{m.name}: NCrystal tests fail: '
                          + ' '.join( r['failures'] ) )
    desc = [ f'Standard data library: {m.name} (from ncrystal-dataprep)', '',
             *textwrap.wrap( m.changelog, 76 ), '',
             f'Made in the folder materials/{m.name} of ncrystal-dataprep,',
             'with the reference logs of the tests it changes. Apply after',
             'the patches with lower numbers.', '', '' ]
    return '\n'.join( desc ) + r['patch']

def tests_patch( mats ):
    # refnc4d4.py exclusions and CHANGELOG input for all delivered files.
    excl = [ m for m in mats if m.nctest_reason ]  # else physics unchanged
    t = ( paths.ncsrc / _refnc ).read_text()
    entries = ''.join( f"    '{f}':\n    '{m.nctest_reason}',\n"
                       for m in excl for f in m.stdlib )
    t, n = re.subn( r'(excluded_files = \{\n)', lambda x: x.group(1)
                    + entries, t, count = 1 )
    if n != 1:
        raise SystemExit( f'can not find excluded_files in {_refnc}' )
    log = ( paths.ncsrc / _refnclog ).read_text()
    nexcl = 0
    for m in excl:
        for f in m.stdlib:
            log, n = re.subn( rf'^{re.escape(f)}: identical.*$',
                              f'{f}: excluded ({m.nctest_reason})', log,
                              flags = re.MULTILINE )
            nexcl += n
    log, n = re.subn( r'^All (\d+) compared files identical\.$', lambda x:
                      f'All {int(x.group(1))-nexcl} compared files identical.',
                      log, flags = re.MULTILINE )
    if n != 1:
        raise SystemExit( f'unexpected contents of {_refnclog}' )
    cl = [ 'Changes to the standard data library, made in ncrystal-dataprep:',
           '' ] + [ textwrap.fill( m.changelog, 78, initial_indent = '- ',
                                   subsequent_indent = '  ' ) for m in mats ]
    desc = [ 'Standard data library: test and CHANGELOG updates for the '
             'changed files', '',
             'Made again on every delivery of ncrystal-dataprep.',
             '', '' ]
    ( paths.ncsrc / _changelog ).write_text( '\n'.join( cl ) + '\n' )
    try:
        _git( 'add', '-N', _changelog )
        return '\n'.join( desc ) + _diff_with( { _refnc : t, _refnclog : log,
                                                 _changelog : '\n'.join( cl )
                                                 + '\n' } )
    finally:
        _git( 'rm', '-q', '--cached', _changelog )
        ( paths.ncsrc / _changelog ).unlink()

def deliver( datalib ):
    # Writes our NCrystal patches (removing earlier ones), a patch per
    # material with a patchid, the files in results/datalib/ of finished
    # materials (with a patchid, or unchanged), and proposals/ (as
    # docs/dataprep_proposals/) into a
    # checkout of ncrystal-datalib.
    datalib = pathlib.Path( datalib )
    pdir = datalib / 'wasm' / 'patches'
    if not pdir.is_dir() or not ncsetup.state():
        raise SystemExit( 'need a checkout of ncrystal-datalib, and to run '
                          '"ncdataprep setup"' )
    for p in pdir.glob( '0[89]*.patch' ):
        p.unlink()
    for p in ncsetup.patch_files():
        shutil.copyfile( p, pdir / p.name )
    from . import nctest
    allmats = materials.load()
    mats = delivered()
    keys = nctest.current_keys()
    for m in mats:
        ( pdir / f'09{m.patchid:04d}-{m.name}.patch' ).write_text(
            _material_patch( m, keys[m.name] ) )
    trees = [ ( m.dir / 'results' / 'datalib', datalib ) for m in allmats
              if m.patchid is not None or m.unchanged ]  # finished ones
    trees.append( ( paths.repo / 'proposals',
                    datalib / 'docs' / 'dataprep_proposals' ) )
    for src, dstdir in trees:
        for f in ( src.rglob( '*' ) if src.is_dir() else [] ):
            if f.is_file():
                dst = dstdir / f.relative_to( src )
                dst.parent.mkdir( parents = True, exist_ok = True )
                shutil.copyfile( f, dst )
    if mats:
        ( pdir / '099900-stdlib-tests.patch' ).write_text(
            tests_patch( mats ) )
    print( f'Delivered {len(mats)} data file patch(es) to {datalib}' )
