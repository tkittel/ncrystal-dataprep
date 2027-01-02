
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

"""Reference cross sections: run NJOY (RECONR at 0 K and BROADR at 293.15 K)
for all nuclides considered, and keep the cross sections below EMAX in the
build/ folder. Needs the njoy command (pip package NJOY). Nuclides already
done are skipped."""

import concurrent.futures
import os
import re
import shutil
import subprocess
import tempfile

import endfres
import numpy as np

EMAX = 2000.0 # eV
EBROAD = 200.0 # eV, broadened curves are only for checks below this
# Tolerances as NJOY takes them: the second one may be used where it changes
# resonance integrals by less than the third (barn). Errors in narrow peaks are
# up to about 1% unless that is tiny. This gives files of many GB for two
# nuclides, which do not need it below 2 keV.
TOLERANCE = 3e-5 # at 0 K
STRICT = f'{TOLERANCE} 1e-12'
RELAXED = '3e-3 1e-10'
LARGE = ( ( 20, 40 ), ( 82, 208 ) )
TOLERANCE_WARM = 0.001
MTS = ( 2, *endfres.MT_ABSORPTION )

def parse( path, *, emax = EMAX ):
    # Pointwise cross sections (MF3) of an NJOY output file.
    lines = path.read_text().split( '\n' )
    res = {}
    i = 0
    def num( s ):
        s = s.replace( ' ', '' )
        return float( re.sub( r'(?<=[\d.])([+-])', r'e\1', s ) ) if s else 0.0
    while i < len( lines ):
        s = lines[i]
        if len( s ) < 75 or s[70:72] != ' 3' or int( s[72:75] ) not in MTS:
            i += 1
            continue
        mt = int( s[72:75] )
        nr, n = int( lines[i+1][44:55] ), int( lines[i+1][55:66] )
        first = i + 2 + ( nr + 2 ) // 3
        i = first + ( n + 2 ) // 3 + 1
        v = np.array( [ num( x[a:a+11] ) for x in lines[first:i-1]
                        for a in range( 0, 66, 11 ) ][:2*n] ).reshape( n, 2 )
        v = v[ v[:,0] <= emax ]
        if len( v ):
            res[f'{mt}_E'], res[f'{mt}_x'] = v.T
    return res

def run( path, temperatures, relaxed = False, *, tolerance = TOLERANCE_WARM,
         ebroad = EBROAD ):
    """Cross sections at 0 K, followed by those at each temperature (K), which
    have the given tolerance and are broadened up to the given energy (eV)."""
    with path.open() as fh:
        mat = int( fh.readlines()[1][66:70] )
    with tempfile.TemporaryDirectory( dir = endfres.workdir ) as td:
        d = endfres.pathlib.Path( td )
        shutil.copy( path, d / 'tape20' )
        ( d / 'in' ).write_text(
            f"reconr\n20 21/\n'x'/\n{mat} 0/\n{TOLERANCE} 0"
            f' {RELAXED if relaxed else STRICT}/\n0/\n'
            + ''.join( f'broadr\n20 21 {22+i}/\n{mat} 1/\n{tolerance}'
                       f' {ebroad} {tolerance} 1e-12/\n{t}/\n0/\n'
                       for i, t in enumerate( temperatures ) ) + 'stop\n' )
        subprocess.run( [ 'njoy', 'in' ], cwd = d, check = True,
                        capture_output = True, timeout = 3000 )
        return [ parse( d / f'tape{21+i}' )
                 for i in range( 1 + len( temperatures ) ) ]

def _run( item ):
    key, path = item
    out = endfres.pendfdir / f'{key[0]}_{key[1]}.npz'
    if out.exists():
        return
    cold, warm = run( path, ( 293.15, ), key in LARGE )
    res = { 'Z' + k : v for k, v in cold.items() }
    res |= { 'T' + k : v for k, v in warm.items() }
    tmp = out.with_suffix( f'.{os.getpid()}.npz' )
    np.savez_compressed( tmp, **res )
    tmp.rename( out )
    print( *key, flush = True )

def main():
    endfres.pendfdir.mkdir( parents = True, exist_ok = True )
    files = endfres.endf_files()
    todo = [ ( k, files[k] ) for k in endfres.nuclides() ]
    with concurrent.futures.ThreadPoolExecutor( os.cpu_count() ) as ex:
        list( ex.map( _run, todo ) )

if __name__ == '__main__':
    main()
