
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


"""Fetching input files (for slow scripts), with their provenance."""

import datetime
import io
import json
import os
import re
import shutil
import time
import urllib.error
import urllib.request
import zipfile

from . import matutils

_cod = 'https://www.crystallography.net/cod/'
_mp = 'https://www.materialsproject.org/materials/'
_mp_terms = 'https://next-gen.materialsproject.org/about/terms'
_mdr = 'https://mdr.nims.go.jp/'
_exfor = 'https://raw.githubusercontent.com/IAEA-NDS/exfor_json/main/'
_exfor_browse = 'https://github.com/IAEA-NDS/exfor_json/blob/main/'

class Provenance:
    # Collects the entries of input/provenance.json while fetching. A file
    # fetched again with the same content (COD revision lines aside) keeps
    # its old bytes and its old retrieval date, so that rerunning a fetch
    # script changes nothing when the sources did not change.

    _volatile = re.compile( rb'^#\$(Date|Revision|URL):.*$', re.M )

    def __init__( self ):
        self.d = matutils.subdir( 'input', create = True )
        self.entries = {}
        f = self.d / 'provenance.json'
        self.old = json.loads( f.read_text() ) if f.is_file() else {}
        self.before = {}

    def add( self, filename, *, origin, url, terms, **kw ):
        e = dict( origin = origin, url = url, terms = terms, **kw )
        e.setdefault( 'retrieved', datetime.date.today().isoformat() )
        self.entries[filename] = e
        f = self.d / filename
        if f.is_file() and f.stat().st_size < 50_000_000:
            self.before[filename] = f.read_bytes()
        return f

    def write( self ):
        for fn, old in self.before.items():
            f, prev = self.d / fn, self.old.get( fn, {} )
            if ( f.is_file() and 'retrieved' in prev
                 and self._volatile.sub( b'', f.read_bytes() )
                 == self._volatile.sub( b'', old ) ):
                f.write_bytes( old )
                self.entries[fn]['retrieved'] = prev['retrieved']
        f = self.d / 'provenance.json'
        f.write_text( json.dumps( self.entries, indent = 1, sort_keys = True,
                                  ensure_ascii = False ) + '\n' )

def download( url, attempts = 4 ):
    # Retries after server errors (the NIMS repository often gives 504).
    req = urllib.request.Request( url,
                                  headers = { 'User-Agent' : 'ncdataprep' } )
    for i in range( attempts ):
        try:
            with urllib.request.urlopen( req, timeout = 300 ) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or i + 1 == attempts:
                raise
            time.sleep( 30 )
    return None

def cod_cif( prov, codid, note = None ):
    import NCrystal.cifutils as ncc
    fn = f'cod_{codid}.cif'
    text = ncc.CIFSource( f'codid::{codid}' ).load_data( quiet = True )
    prov.add( fn, origin = f'Crystallography Open Database entry {codid}',
              url = f'{_cod}{codid}.html', terms = 'CC0-1.0',
              licence_stated_at = 'https://www.crystallography.net/cod/',
              **( { 'note' : note } if note else {} ) ).write_text( text )

def mp_cif( prov, mpid, note = None ):
    # Needs MATERIALSPROJECT_USER_API_KEY (see docs/sources.md).
    import NCrystal.cifutils as ncc
    fn = f'mp-{mpid}.cif'
    text = ncc.CIFSource( f'mpid::{mpid}' ).load_data( quiet = True )
    prov.add( fn, origin = f'Materials Project entry mp-{mpid}',
              url = f'{_mp}mp-{mpid}', terms = 'CC-BY-4.0',
              licence_stated_at = _mp_terms,
              **( { 'note' : note } if note else {} ) ).write_text( text )

def mp_phonon_dos( prov, mpid, note = None ):
    # Phonon DOS of a Materials Project entry (needs
    # MATERIALSPROJECT_USER_API_KEY), as frequencies (THz) and densities,
    # with the cell it was calculated for, in mp-<id>_phonon_dos.json.
    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        d = m.materials.phonon.get_dos_from_material_id( f'mp-{mpid}' )
    s = d.structure
    out = { 'material_id' : f'mp-{mpid}',
            'spacegroup' : s.get_space_group_info()[0],
            'conventional_a' : s.to_conventional().lattice.a,
            'frequencies_THz' : [ float( x ) for x in d.frequencies ],
            'densities' : [ float( x ) for x in d.densities ] }
    prov.add( f'mp-{mpid}_phonon_dos.json',
              origin = f'Materials Project phonons of mp-{mpid}',
              url = f'{_mp}mp-{mpid}', terms = 'CC-BY-4.0',
              licence_stated_at = _mp_terms,
              **( { 'note' : note } if note else {} ) ).write_text(
                  json.dumps( out, indent = 1 ) + '\n' )

def mp_force_constants( prov, mpid, method = 'pheasy', note = None ):
    # Force constants (eV/Aa^2) of the phonons of a Materials Project entry
    # (needs MATERIALSPROJECT_USER_API_KEY), with the cell (rows, Aa), species,
    # positions and supercell matrix they belong to, in
    # mp-<id>_force_constants.json.xz (for phonons.load_mp). The cell is that
    # of the phonon document of the same method (an entry can also have an
    # older one, e.g. dfpt, with another cell).
    import lzma

    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        doc = next( d for d in m.materials.phonon.search(
            material_ids = [ f'mp-{mpid}' ] )
                    if str( getattr( d.phonon_method, 'value',
                                     d.phonon_method ) ) == method )
        fc = m.materials.phonon.get_forceconstants_from_material_id(
            f'mp-{mpid}', method )
    s = doc.structure
    out = { 'material_id' : f'mp-{mpid}', 'phonon_method' : method,
            'lattice' : s.lattice.matrix.tolist(),
            'species' : [ str( x ) for x in s.species ],
            'frac_coords' : s.frac_coords.tolist(),
            'supercell_matrix' : [ list( r ) for r in doc.supercell_matrix ],
            'primitive_matrix' : [ list( r ) for r in doc.primitive_matrix ],
            'force_constants' : [ [ [ [ float( x ) for x in r ] for r in b ]
                                    for b in a ] for a in fc ] }
    prov.add( f'mp-{mpid}_force_constants.json.xz',
              origin = f'Materials Project phonons of mp-{mpid}',
              url = f'{_mp}mp-{mpid}', terms = 'CC-BY-4.0',
              licence_stated_at = _mp_terms,
              **( { 'note' : note } if note else {} ) ).write_bytes(
                  lzma.compress( json.dumps( out ).encode() ) )

def mp_born( prov, mpid, method = 'pheasy' ):
    # Born effective charges and dielectric tensor of the phonons of a
    # Materials Project entry, in mp-<id>_born.json (phonons.load_mp applies
    # them when the file is next to the force constants). The dielectric
    # tensor is epsilon_static of the phonon document, the electronic one.
    # Species and positions are those of the cell of the force constants, to
    # check the order of the atoms.
    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        doc = next( d for d in m.materials.phonon.search(
            material_ids = [ f'mp-{mpid}' ] )
                    if str( getattr( d.phonon_method, 'value',
                                     d.phonon_method ) ) == method )
    if doc.born is None:
        raise RuntimeError( f'mp-{mpid}: no Born effective charges' )
    s = doc.structure
    out = { 'material_id' : f'mp-{mpid}', 'phonon_method' : method,
            'species' : [ str( x ) for x in s.species ],
            'frac_coords' : s.frac_coords.round( 8 ).tolist(),
            'born' : [ [ [ float( x ) for x in r ] for r in z ]
                       for z in doc.born ],
            'epsilon' : [ [ float( x ) for x in r ]
                          for r in doc.epsilon_static ] }
    prov.add( f'mp-{mpid}_born.json',
              origin = f'Materials Project phonons of mp-{mpid}',
              url = f'{_mp}mp-{mpid}', terms = 'CC-BY-4.0',
              licence_stated_at = _mp_terms,
              note = ( 'Born effective charges and dielectric tensor '
                       '(epsilon_static of the phonon document, the '
                       f'electronic one) of the {method} calculation' )
             ).write_text( json.dumps( out, indent = 1 ) + '\n' )

def phonondb( prov, mpid, uuid, note = None ):
    # The phonopy_params.yaml.xz of an entry of the phonondb of A. Togo
    # (uuid: the ID of the entry in the NIMS Materials Data Repository).
    fn = f'phonondb_mp-{mpid}_phonopy_params.yaml.xz'
    url = f'{_mdr}datasets/{uuid}'
    with zipfile.ZipFile( io.BytesIO( download( f'{url}.zip' ) ) ) as z:
        names = [ n for n in z.namelist()
                  if n.endswith( 'phonopy_params.yaml.xz' ) ]
        if len( names ) != 1:
            raise SystemExit( f'unexpected contents of {url}.zip: {names}' )
        data = z.read( names[0] )
    prov.add( fn, origin = ( f'phonondb (A. Togo, PBEsol), entry of '
                             f'Materials Project mp-{mpid}' ),
              url = url, terms = 'CC-BY-4.0', licence_stated_at = url,
              **( { 'note' : note } if note else {} ) ).write_bytes( data )

def upstream_ncmat( prov, filename ):
    # The data file as it is in the NCrystal sources, kept as input so that
    # reruns do not depend on NCrystal (which will get our version).
    src = matutils.upstream_ncmat( filename )
    shutil.copyfile( src, prov.add(
        filename, origin = ( 'NCrystal standard data library, before the '
                             'changes made here' ),
        url = 'https://github.com/mctools/ncrystal', terms = 'Apache-2.0',
        licence_stated_at = 'https://github.com/mctools/ncrystal' ) )

def sg15( prov, element, version = '1.2' ):
    # SG15 ONCV norm-conserving PBE pseudopotential (Schlipf and Gygi, Comput.
    # Phys. Commun. 196 (2015) 36), for own DFT calculations.
    fn = f'{element}_ONCV_PBE-{version}.upf'
    url = f'http://www.quantum-simulation.org/potentials/sg15_oncv/upf/{fn}'
    prov.add( fn, origin = 'SG15 ONCV pseudopotentials', url = url,
              terms = 'CC-BY-SA-4.0', doi = '10.1016/j.cpc.2015.05.011',
              licence_stated_at = ( 'http://www.quantum-simulation.org/'
                                    'potentials/sg15_oncv/' )
             ).write_bytes( download( url ) )
    return prov.d / fn

def janaf( prov, table, note = None ):
    # A table of NIST-JANAF Thermochemical Tables (e.g. 'Al-001'), with Cp
    # in J/(K mol) in the second column.
    fn = f'janaf_{table}.txt'
    url = f'https://janaf.nist.gov/tables/{table}.txt'
    prov.add( fn, origin = 'NIST-JANAF Thermochemical Tables (1998)',
              url = url, terms = 'publication-values',
              doi = '10.18434/T42S31',
              **( { 'note' : note } if note else {} )
             ).write_bytes( download( url ) )

def thermoml( prov, doi, fn, note ):
    # The ThermoML file (JSON version) of a publication in the ThermoML
    # archive of NIST TRC, which holds the measured values of articles of
    # several journals (in cooperation with Elsevier).
    page = f'https://trc.nist.gov/ThermoML/{doi}.html'
    url = f'https://trc.nist.gov/ThermoML/{doi}.json'
    prov.add( fn, origin = 'ThermoML archive of NIST TRC', url = url,
              terms = 'publication-values', doi = doi,
              licence_stated_at = 'https://www.nist.gov/open/license',
              note = ( f'{note} Listed at {page}, which gives the licence'
                       ' https://www.nist.gov/open/license: works of NIST'
                       ' employees are not subject to copyright in the US,'
                       ' and elsewhere NIST grants the right to publish and'
                       ' distribute them, with acknowledgement of NIST as'
                       ' the source.' ) ).write_bytes( download( url ) )

def digitised( prov, fn, *, url, origin, doi, image, figure, unit, note,
               **trace ):
    # A curve digitised (digitise.curve with the trace arguments) from the
    # image-th raster image of the PDF at url, as two columns (x in unit,
    # y in arbitrary units). The PDF itself is not kept.
    import numpy as np

    from . import digitise
    x, y = digitise.curve( digitise.pdf_images( download( url ) )[image],
                           **trace )
    f = prov.add( fn, origin = origin, url = url, doi = doi,
                  terms = 'publication-values',
                  note = f'{note}, digitised from {figure}' )
    np.savetxt( f, np.c_[x, y], fmt = '%.3f %.1f',
                header = f'{origin}, {figure}, digitised (from its PDF at '
                f'{url}).\nColumns: x ({unit}), y (arbitrary units, 0 at '
                'the first point)' )

def exfor( prov, subentries, note = None ):
    # Measured data from EXFOR (JSON version of the IAEA): the data table of
    # each subentry, with its title, authors, common data (e.g. TEMP) and
    # free texts of its conditions, in exfor_<subentry>.json.
    # Only for comparisons here: ncrystal-datalib has the validation plots.
    entries = {}
    for s in subentries:
        e = s[:5]
        if e not in entries:
            entries[e] = json.loads( download(
                f'{_exfor}json/{e[:3]}/{e}.json' ) )
        d = entries[e]
        bib = d['bib_record']
        out = { 'subentry' : s, 'title' : bib['title'],
                'authors' : [ a['name'] for a in bib['authors'] ],
                'references' : [ r.get('x4_code')
                                 for r in bib.get( 'references' ) or [] ],
                'data' : d['data_tables'][s[5:]]['data'] }
        tabs, conds = d['data_tables'], d.get( 'experimental_conditions' ) or {}
        common = [ c for c in ( ( tabs.get( '001' ) or {} ).get( 'common' ),
                                tabs[s[5:]].get( 'common' ) ) if c ]
        if common:
            out['common'] = common
        txt = {}
        for c in ( conds.get( '001' ), conds.get( s[5:] ) ):
            for k, items in ( ( c or {} ).get( '0' ) or {} ).items():
                for it in items or []:
                    t = ' '.join( x.strip() for x in it.get( 'free_txt' )
                                  or [] )
                    txt[k] = f'{txt.get( k, "" )} {t}'.strip()
        if txt:
            out['conditions'] = txt
        prov.add( f'exfor_{s}.json', origin = f'EXFOR subentry {s}',
                  url = f'{_exfor_browse}json/{e[:3]}/{e}.json',
                  terms = 'CC-BY-4.0', doi = '10.1016/j.nds.2014.07.065',
                  licence_stated_at = _exfor_browse,
                  **( { 'note' : note } if note else {} ) ).write_text(
                      json.dumps( out, indent = 1 ) + '\n' )
