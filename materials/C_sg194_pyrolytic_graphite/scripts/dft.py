#!/usr/bin/env python3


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



# Own phonon calculation for graphite with Quantum ESPRESSO (DFPT), see the
# section "Own calculation" of the README for the choices and checks.
# Pseudopotential: PAW, made with ld1.x for the functional of the calculation
# from the published generation input of pslibrary 1.0.0 (A. Dal Corso,
# Comput. Mater. Sci. 95 (2014) 337), as embedded in the file
# C.pbe-n-kjpaw_psl.1.0.0.UPF of SSSP 1.3.0 (Materials Cloud Archive
# 2023.65). That file is downloaded into a temporary folder when this runs
# and checked by its sha256: nothing of it is kept in this repository, and
# the pseudopotential made from it stays in build/. Tested with ld1.x
# (transferability, against the all-electron atom), and the same recipe for
# LDA and PBE on diamond (lattice constant against all-electron results of
# Csonka et al., Phys. Rev. B 79 (2009) 155107). Functional LDA: of those
# tried, the one whose DFPT converges and binds the layers (README). Then:
# cell relaxed, DFPT on a q-grid, force constants for phonopy.
# Writes output/dfpt_fc.tar.xz (real space force constants of q2r and the
# SCF input with the relaxed cell), which phonons.py reads with phonopy,
# and output/dft.json (settings, relaxed cell, tests).

import hashlib
import html
import json
import pathlib
import re
import subprocess
import tarfile
import tempfile

import numpy as np

from ncdataprep import fetch, matutils, paths, qe, tools

SSSP = ( 'https://archive.materialscloud.org/api/records/rcyfm-68h65/files/'
         'SSSP_1.3.0_PBE_efficiency.tar.gz/content' )
UPF = 'C.pbe-n-kjpaw_psl.1.0.0.UPF'
UPF_SHA256 = ( '9900d1efd50b9848e31849f39094b333'
               '48486b400ee51e0f3922f716137cf3d7' )
DFT = 'PZ'   # LDA (Perdew-Zunger), for ld1.x and pw.x
KGRID, QGRID = ( 12, 12, 4 ), ( 12, 12, 2 )
SYSTEM = { 'ecutwfc' : 60.0, 'ecutrho' : 480.0, 'occupations' : 'smearing',
           'smearing' : 'mv', 'degauss' : 0.04 }
# Diamond for the test of the recipe: ld1.x name and pw.x input_dft.
RECIPE = { 'LDA' : ( 'PZ', None ), 'PBE' : ( 'PBE', None ) }
# Start of the relaxation: the measured cell (Trucano and Chen 1975).
A, C = 2.464, 6.711
# Test configurations of the atom (ld1.x): ground state, s-p promotion and
# ions (the anion is unbound in a free atom, so not tested).
CONFIGS = ( '2s2 2p2', '2s1 2p3', '2s2 2p1', '2s1 2p2' )

def published_input():
    # The ld1.x input embedded in the published UPF, kept in build/qe/ so
    # that the archive is downloaded once.
    cache = paths.build / 'qe' / 'C_ld1_published.in'
    if cache.exists():
        return cache.read_text()
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path( d ) / 'sssp.tar.gz'
        f.write_bytes( fetch.download( SSSP ) )
        with tarfile.open( f ) as t:
            m = next( x for x in t.getmembers() if x.name.endswith( UPF ) )
            data = t.extractfile( m ).read()
    if hashlib.sha256( data ).hexdigest() != UPF_SHA256:
        raise SystemExit( f'{UPF}: unexpected sha256' )
    m = re.search( r'<PP_INPUTFILE>\n(.*?)</PP_INPUTFILE>',
                   data.decode(), re.S )
    cache.parent.mkdir( parents = True, exist_ok = True )
    cache.write_text( html.unescape( m.group( 1 ) ) )
    return cache.read_text()

def ld1( d, inp, name ):
    # Runs ld1.x with input inp in directory d (name.in, name.out).
    ( d / f'{name}.in' ).write_text( inp )
    with ( d / f'{name}.in' ).open() as fin, \
         ( d / f'{name}.out' ).open( 'w' ) as fout:
        subprocess.run( [ str( tools.env() / 'bin' / 'ld1.x' ) ], cwd = d,
                        stdin = fin, stdout = fout, check = True,
                        stderr = subprocess.STDOUT )
    return ( d / f'{name}.out' ).read_text()

def pseudopotential( dft = DFT ):
    # The pseudopotential of C for functional dft (ld1.x name), made from
    # the published input with only the functional and the file name
    # changed, in build/qe/C_ld1_<dft>/ (made again only when that input
    # changes). Returns its path and the ld1.x tests.
    d = paths.build / 'qe' / f'C_ld1_{dft}'
    d.mkdir( parents = True, exist_ok = True )
    inp = published_input()
    assert "dft='PBE'" in inp and f"file_pseudopw='{UPF}'" in inp
    inp = inp.replace( "dft='PBE'", f"dft='{dft}'" ).replace(
        f"file_pseudopw='{UPF}'", "file_pseudopw='C.upf'" )
    if not ( ( d / 'C.upf' ).is_file() and ( d / 'gen.in' ).is_file()
             and ( d / 'gen.in' ).read_text() == inp ):
        ld1( d, inp, 'gen' )
    configs = ', '.join( f"configts({i + 1})='{c}'"
                         for i, c in enumerate( CONFIGS ) )
    out = ld1( d, f" &input\n   title='C', zed=6., rel=1,"
               f" config='[He] 2s2 2p2', iswitch=2, dft='{dft}'\n /\n"
               f" &test\n   file_pseudo='C.upf', nconf={len( CONFIGS )},"
               f" {configs}\n /\n", 'test' )
    de = [ float( x ) for x in re.findall( r'Delta E=\s*(\S+) Ry', out ) ]
    ev = [ float( line.split()[-1] ) for block in re.findall(
        r'De AE-PS \(Ry\) *\n((?:.*\d\n)+)', out )
           for line in block.splitlines() ]
    return d / 'C.upf', {
        'configurations' : list( CONFIGS ),
        'max_abs_delta_energy_ry' : max( abs( x ) for x in de ),
        'max_abs_delta_eigenvalue_ry' : max( abs( x ) for x in ev ) }

def diamond( dft, idft ):
    # Lattice constant of diamond (Aa) relaxed with the pseudopotential made
    # for dft (ld1.x name) and pw.x functional idft (None: that of the
    # pseudopotential), cut-offs of the graphite calculation, 12x12x12 k.
    upf, _ = pseudopotential( dft )
    a = 3.567 / 2
    sy = { k : SYSTEM[k] for k in ( 'ecutwfc', 'ecutrho' ) }
    if idft:
        sy['input_dft'] = idft
    r = qe.Run( f'C_diamond_{dft}', cell = [ [ 0, a, a ], [ a, 0, a ],
                                            [ a, a, 0 ] ],
                pseudos = { 'C' : ( 12.011, upf ) },
                atoms = [ ( 'C', 0.0, 0.0, 0.0 ), ( 'C', 0.25, 0.25, 0.25 ) ],
                kpts = ( 12, 12, 12 ), system = sy )
    cell = r.relax()
    return float( np.linalg.norm( cell[0] ) * 2**0.5 )

def run( upf ):
    # The finished Run (relaxed, DFPT done).
    cell = [ [ A, 0, 0 ], [ -0.5 * A, 0.5 * 3**0.5 * A, 0 ], [ 0, 0, C ] ]
    r = qe.Run( 'C_sg194_pyrolytic_graphite', cell = cell,
                pseudos = { 'C' : ( 12.011, upf ) },
                atoms = [ ( 'C', 0.0, 0.0, 0.25 ), ( 'C', 0.0, 0.0, 0.75 ),
                          ( 'C', 1 / 3, 2 / 3, 0.25 ),
                          ( 'C', 2 / 3, 1 / 3, 0.75 ) ], kpts = KGRID,
                system = SYSTEM )
    r.relax()
    r.dfpt( QGRID )
    return r

def main():
    upf, tests = pseudopotential()
    tests['diamond_a_aa'] = { k : round( diamond( *v ), 4 )
                              for k, v in RECIPE.items() }
    r = run( upf )
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / 'dfpt_fc.tar.xz', 'w:xz' ) as t:
        for f in ( 'x.fc', 'scf.in' ):
            t.add( r.dir / f, arcname = f )
    a, _, c = ( float( x ) for x in np.linalg.norm( r.cell, axis = 1 ) )
    res = { 'code' : f'Quantum ESPRESSO {r.version}',
            'functional' : 'LDA (Perdew-Zunger)',
            'pseudopotential' : ( f'PAW, made with ld1.x ({DFT}) from the'
                                  f' generation input in {UPF} (pslibrary'
                                  ' 1.0.0, SSSP 1.3.0)' ),
            'pseudopotential_tests' : tests,
            'ecutwfc_ry' : SYSTEM['ecutwfc'], 'ecutrho_ry' : SYSTEM['ecutrho'],
            'smearing' : f'Marzari-Vanderbilt {SYSTEM["degauss"]} Ry',
            'kgrid' : list( KGRID ), 'qgrid' : list( QGRID ),
            'relaxed_cell_aa' : [ round( a, 5 ), round( c, 5 ) ] }
    ( out / 'dft.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
