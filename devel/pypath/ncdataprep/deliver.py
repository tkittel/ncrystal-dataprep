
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

import math
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import textwrap
import tomllib

from . import materials, ncsetup, paths

_refnc = 'tests/scripts/refnc4d4.py'
_refnclog = 'tests/scripts/refnc4d4.log'
_changelog = 'docs/changes_for_changelog_stdlib.txt'

def _git( *args, cwd = paths.ncsrc ):
    return subprocess.run( [ 'git', '-C', str(cwd), *args ], check = True,
                           capture_output = True, text = True ).stdout

def tested():
    # Materials with a data file patch, in the order of "ncdataprep nctest":
    # those signed off by the maintainer first (the delivered stages), each
    # group in order of patchid.
    return sorted( ( m for m in materials.load() if m.patchid is not None ),
                   key = lambda m: ( not m.signed_off, m.patchid ) )

def _check_discussed():
    # Our NCrystal patches are delivered only once discussed with the
    # maintainer (listed in ncrystal/discussed.toml).
    d = tomllib.loads( paths.ncrystal_discussed.read_text() )
    todo = [ p.name for p in ncsetup.patch_files() if p.name not in d ]
    if todo:
        raise SystemExit( 'NCrystal patches not yet discussed with the '
                          'maintainer: ' + ' '.join( todo ) )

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

def exclude_refnc( src, m ):
    # Excludes the data files of a material whose physics changes from the
    # refnc4d4 test of the NCrystal sources at src: the files changed. Files
    # already excluded there get our reason instead.
    if not m.nctest_reason:
        return []
    py, log = src / _refnc, src / _refnclog
    t, lg, nexcl = py.read_text(), log.read_text(), 0
    for f in m.stdlib:
        entry = f"    '{f}':\n    '{m.nctest_reason}',\n"
        t, n = re.subn( rf"^    '{re.escape(f)}':\n    '.*',\n",
                        lambda _, e = entry: e, t, flags = re.MULTILINE )
        if not n:
            t, n = re.subn( r'(excluded_files = \{\n)',
                            lambda x, e = entry: x.group(1) + e, t, count = 1 )
            if n != 1:
                raise SystemExit( f'can not find excluded_files in {_refnc}' )
        lg, n = re.subn( rf'^{re.escape(f)}: identical.*$',
                         f'{f}: excluded ({m.nctest_reason})', lg,
                         flags = re.MULTILINE )
        nexcl += n
        lg = re.sub( rf'^{re.escape(f)}: excluded \(.*\)$',
                     f'{f}: excluded ({m.nctest_reason})', lg,
                     flags = re.MULTILINE )
    lg, n = re.subn( r'^All (\d+) compared files identical\.$', lambda x:
                     f'All {int(x.group(1))-nexcl} compared files identical.',
                     lg, flags = re.MULTILINE )
    if n != 1:
        raise SystemExit( f'unexpected contents of {_refnclog}' )
    py.write_text( t )
    log.write_text( lg )
    return [ _refnc, _refnclog ]

def changelog_patch( mats ):
    # CHANGELOG input for all delivered files.
    cl = [ 'Changes to the standard data library, made in ncrystal-dataprep:',
           '' ] + [ textwrap.fill( m.changelog, 78, initial_indent = '- ',
                                   subsequent_indent = '  ' ) for m in mats ]
    desc = [ 'Standard data library: CHANGELOG entries for the changed files',
             '', 'Made again on every delivery of ncrystal-dataprep.', '', '' ]
    ( paths.ncsrc / _changelog ).write_text( '\n'.join( cl ) + '\n' )
    try:
        _git( 'add', '-N', _changelog )
        return '\n'.join( desc ) + _git( 'diff', '--', _changelog )
    finally:
        _git( 'rm', '-q', '--cached', _changelog )
        ( paths.ncsrc / _changelog ).unlink()

BRANCH = 'tk_dataprep_incoming' # the delivery branch, named only here
DATALIB_REPO = 'https://github.com/tkittel/ncrystal-datalib'
_website = '.github/workflows/website.yml'
_sizes = 'devel/pypath/ncdatalib/repochecks.py'
_tmpmsg = """TEMPORARY, never adopt: no website CI on this branch

Drop this commit when adopting the branch."""

def _dl( datalib, *args ):
    return _git( *args, cwd = datalib )

def _copytree( src, dst, done ):
    # Copies the files of src into dst, returning their paths relative to
    # dst. A file already written (in done) must be identical.
    out = []
    for f in ( sorted( src.rglob( '*' ) ) if src.is_dir() else [] ):
        if not f.is_file():
            continue
        rel = f.relative_to( src )
        d = dst / rel
        if d in done:
            if d.read_bytes() != f.read_bytes():
                raise SystemExit( f'{d}: different in two materials' )
            continue
        d.parent.mkdir( parents = True, exist_ok = True )
        shutil.copyfile( f, d )
        done.add( d )
        out.append( d )
    return out

def _allow_size( datalib, f ):
    # Raises the size limit of datalib for a large file f (relative path) in
    # its repochecks.py, if needed: returns that file if changed.
    kb = ( datalib / f ).stat().st_size / 1024
    if kb <= 100:
        return []
    py = datalib / _sizes
    t = py.read_text()
    head = '    # (patches from ncrystal-dataprep with long reference logs)\n'
    entry = f"    '{f}': {10 * math.ceil( kb * 1.1 / 10 )},\n"
    if head not in t:
        entry = head + entry
    t, n = re.subn( r'(max_size_kb_of = \{\n(?:    .*\n)*?)(\})',
                    lambda x: x.group(1) + entry + x.group(2), t, count = 1 )
    if n != 1:
        raise SystemExit( f'can not find max_size_kb_of in {_sizes}' )
    py.write_text( t )
    return [ py ]

def _fetched( datalib ):
    # Downloads the data sets (e.g. EXFOR) of new validation definitions into
    # 3rdparty/ of ncrystal-datalib: returns the new files.
    subprocess.run( [ datalib / 'devel' / 'bin' / 'ncdatalibtool', 'fetch' ],
                    check = True, cwd = datalib, stdout = subprocess.DEVNULL )
    st = _dl( datalib, 'status', '--porcelain', '-uall', '--', '3rdparty' )
    return [ datalib / ln[3:] for ln in st.splitlines() ]

_unused_code = '''
import sys
sys.path.insert( 0, sys.argv[1] )
from ncdatalib import defs
m = [ defs.load_file( f ) for f in defs.files() ]
for k, s in defs.sources.items():
    for i in sorted( set( s.cached_ids() ) - set( defs.data_ids( m, k ) ) ):
        print( s.cache_path( i ) )
'''

def _removed_unused( datalib ):
    # Removes the data sets in 3rdparty/ of ncrystal-datalib which no
    # validation definition refers to any more (e.g. a material no longer
    # shows them): returns their paths.
    out = subprocess.run( [ 'python3', '-c', _unused_code,
                            str( datalib / 'devel' / 'pypath' ) ],
                          check = True, cwd = datalib, capture_output = True,
                          text = True ).stdout.split()
    for f in out:
        pathlib.Path( f ).unlink()
    return [ pathlib.Path( f ) for f in out ]

def _commit( datalib, files, msg, trailer ):
    if trailer:
        msg += f'\n\nAssisted-by: {trailer}'
    _dl( datalib, 'add', '-A', '--', *( str( f ) for f in files ) )
    _dl( datalib, 'commit', '-q', '-m', msg )

def _verify( datalib, commit, stage ):
    # The patches on the branch, applied to the NCrystal sources, must give
    # exactly the tree tested by "ncdataprep nctest" up to the stage (name of
    # the last delivered material, or 'base'), and the checks of
    # ncrystal-datalib must pass.
    from . import nctest
    # Next to the nctest worktree, for its ruff config (not ours):
    with tempfile.TemporaryDirectory( dir = nctest._wt.parent ) as tmp:
        wt = pathlib.Path( tmp ) / 'nc'
        _git( 'worktree', 'add', '-q', '--detach', str( wt ), commit )
        try:
            for p in sorted( ( datalib / 'wasm' / 'patches' ).glob(
                    '*.patch' ) ):
                _git( 'apply', '--index', str( p ), cwd = wt )
            tree = _git( 'write-tree', cwd = wt ).strip()
            v = nctest._venv
            env = dict( os.environ, VIRTUAL_ENV = str( v ),
                        PATH = f'{v}/bin:{os.environ["PATH"]}' )
            subprocess.run( [ wt / 'devel' / 'bin' / 'ncdevtool', 'check',
                              '-n', 'fix' + 'me' ], check = True, cwd = wt,
                            env = env )
        finally:
            _git( 'worktree', 'remove', '--force', str( wt ) )
    log = _git( 'log', '--format=%T %s', cwd = nctest._wt ).splitlines()
    tested = [ t for t, s in ( ln.split( ' ', 1 ) for ln in log )
               if s == stage ]
    if tree not in tested[:1]:
        raise SystemExit( 'the patches on the branch do not give the tree '
                          'tested by "ncdataprep nctest"' )
    subprocess.run( [ datalib / 'devel' / 'bin' / 'ncdatalibtool', 'check' ],
                    check = True, cwd = datalib )

def deliver( datalib, push = False, trailer = None ):
    # Rebuilds the delivery branch of a checkout of ncrystal-datalib from its
    # main (see docs/delivery.md): a temporary commit removing the website
    # workflow, our NCrystal patches (one commit each, delivered once
    # discussed, without waiting for materials), the proposals, one commit
    # per material signed off by the maintainer (data file patch in order
    # of patchid, then validation data), and the CHANGELOG patch. Verified,
    # and pushed only with push=True.
    from . import nctest
    datalib = pathlib.Path( datalib ).resolve()
    pdir = datalib / 'wasm' / 'patches'
    if not pdir.is_dir() or not ncsetup.state():
        raise SystemExit( 'need a checkout of ncrystal-datalib, and to run '
                          '"ncdataprep setup"' )
    if _dl( datalib, 'status', '--porcelain' ).strip():
        raise SystemExit( f'{datalib} has uncommitted changes' )
    _dl( datalib, 'fetch', '-q', 'origin', '+main:refs/remotes/origin/main',
         f'+{BRANCH}:refs/remotes/origin/{BRANCH}' )
    old = _dl( datalib, 'rev-parse', f'origin/{BRANCH}' ).strip()
    mats = [ m for m in tested() if m.signed_off ]
    unch = sorted( ( m for m in materials.load()
                     if m.patchid is None and m.unchanged and m.signed_off ),
                   key = lambda m: m.name )
    if not mats and not unch and not ncsetup.base_patches():
        raise SystemExit( 'No NCrystal patch and no material signed off by'
                          ' the maintainer: nothing to deliver' )
    _check_discussed()
    keys = nctest.current_keys( fetch = True )
    patches = { m.name : _material_patch( m, keys[m.name] ) for m in mats }
    _dl( datalib, 'checkout', '-q', '-B', BRANCH, 'origin/main' )
    _dl( datalib, 'rm', '-q', _website )
    _dl( datalib, 'commit', '-q', '-m', _tmpmsg + (
        f'\n\nAssisted-by: {trailer}' if trailer else '' ) )
    if list( pdir.glob( '0[89]*.patch' ) ):
        raise SystemExit( 'ncrystal-datalib main already has our patches' )
    def ourpatch( p ):
        # One commit per patch, with the description at its top:
        shutil.copyfile( p, pdir / p.name )
        descr = p.read_text().split( '\ndiff --git ', 1 )[0].strip()
        _commit( datalib, [ pdir / p.name ], f'{p.name}: {descr}\n\n'
                 'NCrystal patch from ncrystal-dataprep (ncrystal/patches/).',
                 trailer )
    for p in ncsetup.base_patches():
        ourpatch( p )
    done = set()
    prop = _copytree( paths.repo / 'proposals',
                      datalib / 'docs' / 'dataprep_proposals', done )
    if prop:
        _commit( datalib, prop, 'Proposals from ncrystal-dataprep\n\n'
                 'Plots for the website proposed by ncrystal-dataprep (in\n'
                 'docs/dataprep_proposals/, data from the materials).',
                 trailer )
    for m in mats + unch:
        files = []
        if m.patchid is not None:
            f = pdir / f'09{m.patchid:03d}0-{m.name}.patch'
            f.write_text( patches[m.name] )
            files += [ f, *_allow_size( datalib, f.relative_to( datalib ) ) ]
            msg = [ f'{m.name}: data file from ncrystal-dataprep', '',
                    *textwrap.wrap( m.changelog, 72 ) ]
        else:
            msg = [ f'{m.name}: validation data from ncrystal-dataprep', '',
                    'The data file is unchanged.' ]
        files += _copytree( m.dir / 'results' / 'datalib', datalib, done )
        files += _removed_unused( datalib )
        files += _fetched( datalib )
        if files:
            msg += [ '', f'Details: materials/{m.name}/README.md in '
                     'ncrystal-dataprep.' ]
            _commit( datalib, files, '\n'.join( msg ), trailer )
        if m.patchid is not None:
            for p in ncsetup.material_patches( m ):
                ourpatch( p )
    if mats:
        f = pdir / '099900-stdlib-changelog.patch'
        f.write_text( changelog_patch( mats ) )
        _commit( datalib, [ f ], 'Standard data library: CHANGELOG entries '
                 'from ncrystal-dataprep', trailer )
    _verify( datalib, ncsetup.state()['commit'],
             mats[-1].name if mats else 'base' )
    print( _dl( datalib, 'log', '--format=%h %s', 'origin/main..HEAD' ) )
    print( _dl( datalib, 'diff', '--stat', old, 'HEAD' ) or
           'Same files as on the remote branch.' )
    if push:
        _dl( datalib, 'push', '-q', f'--force-with-lease={BRANCH}:{old}',
             'origin', BRANCH )
        print( f'Pushed {BRANCH}.' )
    else:
        print( f'Not pushed (use --push to force-push {BRANCH}).' )
