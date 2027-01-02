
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
"""Averages over log(E) of ENDF cross sections above 500 eV, in narrow bins and
for all nuclides, from NJOY (RECONR at 0 K, which also gives averages where
resonances are not resolved). Kept in the build/ folder. Needs the njoy command
(pip package NJOY). Nuclides already done are skipped. For high_energy.py."""

import concurrent.futures
import os
import shutil
import subprocess
import tempfile

import endfres
import numpy as np
import run_njoy

BINS_PER_OCTAVE = 16
EDGES = 500.0 * 2**( np.arange( 15*BINS_PER_OCTAVE + 1 ) / BINS_PER_OCTAVE )
TOLERANCE = 0.01 # of the reconstruction
FOLDER = endfres.workdir / 'averages'

def _averages( e, y ):
    x = np.unique( np.concatenate( [ e, EDGES, np.geomspace(
        EDGES[0], EDGES[-1], 20*len( EDGES ) ) ] ) )
    f = np.interp( x, e, y, left = 0, right = 0 ) / x
    s = np.append( 0, np.cumsum( 0.5*( f[1:] + f[:-1] )*np.diff( x ) ) )
    return np.diff( np.interp( EDGES, x, s ) ) / np.log( EDGES[1] / EDGES[0] )

def _run( item ):
    key, path = item
    out = FOLDER / f'{key[0]}_{key[1]}.npz'
    if out.exists():
        return
    with path.open() as fh:
        mat = int( fh.readlines()[1][66:70] )
    with tempfile.TemporaryDirectory( dir = endfres.workdir ) as td:
        d = endfres.pathlib.Path( td )
        shutil.copy( path, d / 'tape20' )
        ( d / 'in' ).write_text(
            f"reconr\n20 21/\n'x'/\n{mat} 0/\n{TOLERANCE} 0 {TOLERANCE}"
            ' 1e-12/\n0/\nstop\n' )
        subprocess.run( [ 'njoy', 'in' ], cwd = d, check = True,
                        capture_output = True, timeout = 3000 )
        xs = run_njoy.parse( d / 'tape21', emax = 1e9 )
        curves = { k : np.zeros( len( EDGES ) - 1 ) for k in ( True, False ) }
        for mt in run_njoy.MTS:
            if f'{mt}_E' in xs:
                e, x = xs[f'{mt}_E'], xs[f'{mt}_x']
                absn = mt != 2
                curves[absn] += _averages(
                    e, x*np.sqrt( e ) if absn else x )
        bound = 1 + 1/endfres.mass_ratio( key )
        tmp = d / 'res.npz'
        np.savez( tmp, absorption = curves[True],
                  scattering = curves[False] * bound**2 )
        tmp.rename( out )
    print( *key, flush = True )

def load( key ):
    """Averages in the bins of EDGES, of absorption*sqrt(E) and of scattering
    (for bound atoms), in barn and eV."""
    with np.load( FOLDER / f'{key[0]}_{key[1]}.npz' ) as z:
        return { k : z[k] for k in ( 'absorption', 'scattering' ) }

def main():
    FOLDER.mkdir( parents = True, exist_ok = True )
    files = endfres.endf_files()
    todo = [ ( k, files[k] ) for k in endfres.nuclides() ]
    # The largest files first, so that all processors are used to the end
    todo.sort( key = lambda x : -x[1].stat().st_size )
    with concurrent.futures.ProcessPoolExecutor( os.cpu_count() ) as ex:
        list( ex.map( _run, todo ) )

if __name__ == '__main__':
    main()
