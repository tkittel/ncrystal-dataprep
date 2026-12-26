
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

"""PDF report of all materials, for review by the maintainer: STATUS.md,
and per material its state, standard comparisons of new and old data
files, NCrystal test log changes, its questions and papers wanted
(open.json) and its README.md (with its plots)."""

import datetime
import difflib
import html
import json
import os
import pathlib
import shutil
import subprocess

from . import materials, ncsetup, paths, status

_out = paths.build / 'report'

_css = """
body { font-family: sans-serif; font-size: 10pt; line-height: 1.35; }
h1 { page-break-before: always; border-bottom: 2px solid #444; }
h1.first { page-break-before: avoid; }
img { max-width: 100%; max-height: 22cm; }
table { border-collapse: collapse; margin: 0.5em 0; }
td, th { border: 1px solid #aaa; padding: 2px 6px; font-size: 9pt; }
pre, code { font-size: 8pt; }
pre { background: #f4f4f4; padding: 4px; white-space: pre-wrap; }
.state { background: #eef; padding: 4px 8px; }
.del { color: #a00; } .add { color: #070; }
"""

def _chrome():
    for c in ( os.environ.get( 'NCDATAPREP_CHROME' ), 'google-chrome',
               'chromium', 'chromium-browser' ):
        if c and shutil.which( c ):
            return shutil.which( c )
    raise SystemExit( 'need Chrome or Chromium to print the PDF (set '
                      'NCDATAPREP_CHROME to its executable)' )

def _md( text, base ):
    # Markdown to HTML, with relative links and images under base.
    import markdown
    h = markdown.markdown( text, extensions = [ 'tables', 'fenced_code' ] )
    for a in ( 'src="', 'href="' ):
        h = h.replace( a + 'results/', f'{a}{base.as_uri()}/results/' )
    return h

def _state( m ):
    st = status.state( m.dir ).capitalize() + '.'
    if m.parked:
        return f'{st} {m.parked}'
    if m.unchanged:
        return f'{st} Data file unchanged: {m.unchanged}'
    if m.patchid is not None:
        return f'{st} Data file patch 09{m.patchid:04d}: {m.changelog}'
    return st

def _open( m ):
    # Questions for the maintainer and papers wanted, from open.json.
    pw, qs = materials.load_open( m.dir )
    out = ''
    if qs:
        out += '<h2>Questions for the maintainer</h2><ul>' + ''.join(
            f'<li>{html.escape( q )}</li>' for q in qs ) + '</ul>'
    if pw:
        out += '<h2>Papers wanted</h2><ul>' + ''.join(
            f'<li>{html.escape( p["publication"] or "(not yet identified)" )}'
            f': {html.escape( p["need"] )}</li>' for p in pw ) + '</ul>'
    return out

def _files( m, f ):
    # (old, new, label of new) for a data file, or None.
    old = m.dir / 'input' / f
    for d, lbl in ( ( 'results', 'new' ),
                    ( 'output', 'candidate, not adopted' ) ):
        if old.exists() and ( m.dir / d / f ).exists():
            return old, m.dir / d / f, lbl
    return None

def _compare( m, f, outdir ):
    # Standard plots and numbers: stdlib file of the NCrystal sources against
    # the new one, at the temperatures of the material (m.report_temps).
    import NCrystal as NC
    import numpy as np

    from . import compare, matutils, plots
    old, new, lbl = _files( m, f )
    vold = f'NCrystal {matutils.release_version()}'
    temps = m.report_temps
    plt = plots.plt()
    infos = [ NC.createInfo( f'{p};temp={temps[0]}K' ) for p in ( old, new ) ]
    els = [ d.atomData.displayLabel() for d in infos[0].dyninfos ]
    fig, axs = plt.subplots( 1, len( els ), figsize = ( 6.4, 2.6 ),
                             layout = 'constrained', squeeze = False )
    for ax, el in zip( axs[0], els, strict = True ):
        for p, name in ( ( old, vold ), ( new, lbl ) ):
            try:
                E, g = compare.full_vdos( p, el )
                ax.plot( 1e3 * E, g / 1e3, lw = 1, label = name )
            except ( StopIteration, AttributeError, NC.NCException ):
                # No VDOS (e.g. free gas).
                pass
        ax.set_title( el, fontsize = 9 )
        ax.set_xlabel( 'Energy [meV]' )
        ax.set_ylim( 0, None )
    axs[0][0].set_ylabel( 'VDOS [1/meV]' )
    axs[0][0].legend( frameon = False, fontsize = 7 )
    fig.savefig( outdir / f'{f}_vdos.svg' )
    plt.close( fig )
    wl = np.linspace( 0.3, 10, 1000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.2 ), sharex = True,
                             layout = 'constrained' )
    xs = []
    for p, name in ( ( old, vold ), ( new, lbl ) ):
        for t, ls in zip( temps, ( '-', ':' ), strict = True ):
            x = compare.total_xs( NC.load( f'{p};temp={t}K' ), wl )
            xs.append( x )
            axs[0].plot( wl, x, ls, lw = 1, label = f'{name}, {t:g}K',
                         color = 'C0' if p == old else 'C1' )
    axs[0].set_ylabel( 'Total xs per atom [barn]' )
    axs[0].legend( frameon = False, fontsize = 7, ncols = 2 )
    axs[0].set_ylim( 0, None )
    for i, t in enumerate( temps ):
        axs[1].plot( wl, xs[2+i] / xs[i] - 1, lw = 1,
                     ls = '-' if i == 0 else ':', label = f'{t:g}K' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'new/old - 1' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].legend( frameon = False, fontsize = 7 )
    fig.savefig( outdir / f'{f}_xs.svg' )
    plt.close( fig )
    rows = [ ( 'density [g/cm3]', *( f'{i.density:.4f}' for i in infos ) ) ]
    if infos[0].hasStructureInfo() and infos[1].hasStructureInfo():
        rows.append( ( 'volume [Aa3]', *( f'{i.structure_info["volume"]:.3f}'
                                         for i in infos ) ) )
    for el in els:
        ai = [ next( ( a for a in i.atominfos
                       if a.atomData.displayLabel() == el ), None )
               for i in infos ]
        if all( ai ) and all( a.msd for a in ai ):
            rows.append( ( f'msd {el} at {temps[0]:g}K [Aa2]',
                           *( f'{a.msd:.5f}' for a in ai ) ) )
    tab = ( f'<table><tr><th></th><th>{vold}</th><th>{lbl}</th></tr>'
            + ''.join( '<tr>' + ''.join( f'<td>{html.escape(c)}</td>'
                                         for c in r ) + '</tr>'
                       for r in rows ) + '</table>' )
    hd = [ [ ln for ln in p.read_text().splitlines()
             if ln.startswith( '#' ) ] for p in ( old, new ) ]
    diff = '\n'.join( difflib.unified_diff( *hd, vold, lbl,
                                            lineterm = '', n = 2 ) )
    diff = '\n'.join(
        ( f'<span class="del">{html.escape(ln)}</span>' if ln[:1] == '-'
          else f'<span class="add">{html.escape(ln)}</span>'
          if ln[:1] == '+' else html.escape( ln ) )
        for ln in diff.splitlines() )
    if lbl == 'new':
        title = f'{f}: changes compared with {vold}'
        hdr = f'<h3>Header changes</h3><pre>{diff or "(none)"}</pre>'
    else:
        title = ( f'{f}: unchanged. {vold} file (kept) compared with'
                  ' a candidate which was not adopted' )
        hdr = ''
    return ( f'<h2>{title}</h2>{tab}'
             f'<img src="{( outdir / f"{f}_vdos.svg" ).as_uri()}">'
             f'<img src="{( outdir / f"{f}_xs.svg" ).as_uri()}">{hdr}' )

def _nctest( m ):
    f = m.dir / 'results' / 'nctest' / 'nctest.json'
    if not f.exists():
        return ''
    r = json.loads( f.read_text() )
    logs = ', '.join( r['updated_logs'] ) or 'none'
    bad = ', '.join( r['failures'] )
    return ( f'<h2>NCrystal tests</h2><p>Reference logs updated: {logs}.'
             + ( f' <b>Failing: {bad}</b>' if bad else '' ) + '</p>' )

def _chapter( m ):
    outdir = _out / m.name
    outdir.mkdir( parents = True, exist_ok = True )
    parts = [ f'<h1>{m.name}</h1>',
              f'<p class="state">{html.escape( _state( m ) )}</p>' ]
    parts += [ _compare( m, f, outdir ) for f in m.stdlib if _files( m, f ) ]
    parts.append( _nctest( m ) )
    parts.append( _open( m ) )
    readme = m.dir / 'README.md'
    if readme.exists():
        text = readme.read_text()
        parts.append( _md( text.split( '\n', 1 )[1] if text.startswith( '# ' )
                           else text, m.dir ) )
    return '\n'.join( parts )

def report():
    # Writes build/report/report.pdf (and .html), with the Python of the
    # venv (as the scripts of the materials).
    env = dict( os.environ, PYTHONPATH = str( paths.repo / 'devel' /
                                              'pypath' ) )
    subprocess.run( [ paths.venv / 'bin' / 'python3', '-m',
                      'ncdataprep.report' ], env = env, check = True )

def _build():
    _out.mkdir( parents = True, exist_ok = True )
    st = ncsetup.state() or {}
    head = ( f'<h1 class="first">ncrystal-dataprep report</h1><p>'
             f'{datetime.date.today().isoformat()}, NCrystal '
             f'{st.get("version","?")} ({st.get("ref","?")}, '
             f'{st.get("commit","?")[:12]})</p>' )
    body = [ head, _md( ( paths.repo / 'STATUS.md' ).read_text()
                        .split( '\n', 1 )[1], paths.repo ) ]
    body += [ _chapter( m ) for m in materials.load() ]
    page = ( '<!doctype html><html><head><meta charset="utf-8"><title>'
             f'ncrystal-dataprep report</title><style>{_css}</style></head>'
             f'<body>{"".join( body )}</body></html>' )
    h = _out / 'report.html'
    h.write_text( page )
    pdf = _out / 'report.pdf'
    subprocess.run( [ _chrome(), '--headless', '--no-sandbox',
                      '--disable-gpu', '--no-pdf-header-footer',
                      '--allow-file-access-from-files',
                      f'--print-to-pdf={pdf}', h.as_uri() ], check = True,
                    capture_output = True )
    print( f'Wrote {pathlib.Path( pdf )}' )

if __name__ == '__main__':
    _build()
