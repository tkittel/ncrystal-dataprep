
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

"""Materials Project entries matching data files of NCrystal, as notes in
input/materialsproject.md of their materials (a search across materials)."""

import datetime
import json
import os
import subprocess
import sys

from . import paths

_mp = 'https://www.materialsproject.org/materials/'
_mp_terms = 'https://next-gen.materialsproject.org/about/terms'
_note = 'materialsproject.md'

def run( files ):
    # Runs main() with the .venv/ Python (needs NCrystal and mp-api).
    env = dict( os.environ, PYTHONPATH = str( paths.pypath ) )
    subprocess.run( [ str( paths.venv_python ), '-B', '-m',
                      'ncdataprep.mpsearch', *files ], env = env,
                    check = True )

def _pattern( info ):
    # Powder pattern of the planes with d > 0.5Aa: (d, sum of mult*|F|^2).
    out = []
    for e in sorted( info.hklObjects(), key = lambda e: -e.d ):
        if e.d < 0.5:
            continue
        if out and abs( out[-1][0] - e.d ) < 1e-6 * e.d:
            out[-1] = ( out[-1][0], out[-1][1] + e.mult * e.f2 )
        else:
            out.append( ( e.d, e.mult * e.f2 ) )
    return out

def _compare( info, mpid ):
    # The atoms of an entry in the cell of the data file: relative mismatch
    # of the d-spacings and of the intensities (to the strongest), or None if
    # the planes differ. Also gives the lattice of the entry.
    import NCrystal as NC
    import NCrystal.cifutils as ncc
    si = info.structure_info
    ld = ncc.CIFLoader( ncc.CIFSource( f'mpid::{mpid}' ), quiet = True )
    comp = ld.create_ncmat_composer()
    comp.transfer_dyninfo_objects( info.dyninfos, strict = True )
    ms = NC.directMultiCreate( comp.create_ncmat(),
                               cfg_params = 'dcutoff=0.5' ).info.structure_info
    lat = { k : ms[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta', 'gamma' ) }
    lat['setting'] = ms['spacegroup_setting']
    if ms['spacegroup_setting'] != si['spacegroup_setting']:
        return lat, None
    comp.set_cellsg( **{ k : si[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta',
                                               'gamma' ) },
                     spacegroup = ms['spacegroup_setting'] )
    pm = _pattern( NC.directMultiCreate( comp.create_ncmat(),
                                         cfg_params = 'dcutoff=0.5' ).info )
    pf = _pattern( info )
    if len( pf ) != len( pm ):
        return lat, None
    top = max( x[1] for x in pf )
    pairs = list( zip( pf, pm, strict = True ) )
    return lat, ( max( abs( a[0] - b[0] ) / a[0] for a, b in pairs ),
                  max( abs( a[1] - b[1] ) for a, b in pairs ) / top )

def search( filename ):
    # All entries with the elements and space group of a data file of
    # NCrystal, each compared with it (see _compare).
    import NCrystal as NC
    from mp_api.client import MPRester
    info = NC.createInfo( f'stdlib::{filename};dcutoff=0.5' )
    si = info.structure_info
    els = sorted( { di.atomData.elementName() for di in info.dyninfos } )
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'],
                   mute_progress_bars = True ) as m:
        docs = m.materials.summary.search(
            chemsys = '-'.join( els ), spacegroup_number = si['spacegroup'],
            fields = [ 'material_id', 'formula_pretty', 'energy_above_hull',
                       'theoretical' ] )
    out = []
    for d in sorted( docs, key = lambda d: d.energy_above_hull ):
        mpid = int( str( d.material_id ).removeprefix( 'mp-' ) )
        c = { 'mpid' : mpid, 'formula' : d.formula_pretty,
              'ehull' : d.energy_above_hull, 'theoretical' : d.theoretical }
        try:
            c['lattice'], c['match'] = _compare( info, mpid )
        except Exception as e:
            c['error'] = str( e ).splitlines()[0][:200]
        out.append( c )
    return si, els, out

def _ratios( si, c ):
    return [ c['lattice'][k] / si[k] for k in 'abc' ]

def _text( filename, si, els, cands ):
    # The note for the worker of the material.
    good = [ c for c in cands if c.get( 'match' )
             and c['match'][0] < 1e-9 and c['match'][1] < 0.02 ]
    lines = [ f'# Materials Project entries for {filename}', '',
              f'Search across materials (`ncdataprep mpsearch`, '
              f'{datetime.date.today().isoformat()}): all entries with the '
              f'elements {"-".join( els )} and space group '
              f'{si["spacegroup"]}. The atoms of each entry were put in the '
              'cell of the file, and its powder pattern (planes with d above '
              '0.5Aa) compared with that of the file.', '' ]
    head = [ '| Entry | Formula | E above hull (eV/atom) | Theoretical '
             '| a, b, c of entry / file | Pattern |',
             '|---|---|---|---|---|---|' ]
    def row( c ):
        if 'error' in c:
            return ( f'| [mp-{c["mpid"]}]({_mp}mp-{c["mpid"]}) | '
                     f'{c["formula"]} | {c["ehull"]:.4f} | | | not loaded: '
                     f'{c["error"]} |' )
        rat = ', '.join( f'{r:.3f}' for r in _ratios( si, c ) )
        pat = ( 'other planes or setting' if not c['match'] else
                f'd {c["match"][0]:.1g}, intensities {c["match"][1]:.3f}' )
        th = 'yes' if c['theoretical'] else 'no'
        return ( f'| [mp-{c["mpid"]}]({_mp}mp-{c["mpid"]}) | '
                 f'{c["formula"]} | {c["ehull"]:.4f} | {th} | {rat} | '
                 f'{pat} |' )
    rest = [ c for c in cands if c not in good ]
    lines += ( [ 'Matching (same planes, intensities within 2% of the '
                 'strongest):', '', *head, *map( row, good ) ] if good else
               [ 'No entry matches. Check why before citing any.' ] )
    if rest:
        lines += [ '', 'Not matching:', '', *head, *map( row, rest ) ]
    far = [ c for c in good if max( abs( r - 1 ) for r in _ratios( si, c ) )
            > 0.05 ]
    for c in far:
        lines += [ '', f'mp-{c["mpid"]}: a lattice parameter differs by more '
                   'than 5% from the file. Judge whether to cite it.' ]
    return '\n'.join( lines ) + '\n', good

def write_note( filename ):
    # Writes input/materialsproject.md of the material of a data file, with
    # its provenance entry.
    si, els, cands = search( filename )
    text, good = _text( filename, si, els, cands )
    d = paths.materials / filename.removesuffix( '.ncmat' ) / 'input'
    d.mkdir( parents = True, exist_ok = True )
    ( d / _note ).write_text( text )
    pf = d / 'provenance.json'
    prov = json.loads( pf.read_text() ) if pf.exists() else {}
    prov[_note] = {
        'origin' : ( 'Materials Project entries with the elements and space '
                     f'group of {filename}' ),
        'url' : ( f'{_mp}mp-{good[0]["mpid"]}' if good else
                  'https://next-gen.materialsproject.org/materials' ),
        'terms' : 'CC-BY-4.0', 'licence_stated_at' : _mp_terms,
        'retrieved' : datetime.date.today().isoformat(),
        'note' : 'made by ncdataprep mpsearch (search across materials)' }
    pf.write_text( json.dumps( prov, indent = 1, sort_keys = True,
                               ensure_ascii = False ) + '\n' )
    print( f'{filename}: ' + ( ', '.join( f'mp-{c["mpid"]}' for c in good )
                               or 'no match' ) )

if __name__ == '__main__':
    for f in sys.argv[1:]:
        write_note( f )
