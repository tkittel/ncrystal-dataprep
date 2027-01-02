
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

"""Write the curves of all nuclides (background plus resonances) to text files
in the build/ folder, for the C++ test programs. All resonances are kept, as in
the most precise description of collect.py.

One file per nuclide, with energies in eV, cross sections in barn and scattering
lengths in sqrt(barn):

- mass in units of the neutron mass, number of resonances, number of energies,
- one line per resonance: energy, half the width, and the numbers before the
  real and imaginary part of the shape, for absorption times sqrt(E),
  scattering, and the real part of b,
- one line per energy: energy and the background of the same three curves."""

import multiprocessing
import sys
import time
import warnings

import collect
import endfres
import numpy as np
from endfres import abundances

outdir = endfres.workdir / 'poles'

class Curves( collect.Nuclide ):
    def b_fit_range( self ):
        # Everywhere. Above the end of the resolved resonances, b is what the
        # resonance parameters give there (a smooth curve).
        return 1e9
    def contributions( self, *_ ): # only needed to judge errors
        return None

def background_energies( limit ):
    e = np.geomspace( 1e-5, collect.EFIT, 250 )
    if collect.EMIN < limit < collect.EFIT: # soft step there
        e = np.append( e, limit * np.exp( np.linspace( -0.4, 0.4, 65 ) ) )
    return np.unique( e[ e <= collect.EFIT ] )

def job( key ):
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    out = outdir / f'{key[0]}_{key[1]}.txt'
    if out.exists():
        return
    t = time.time()
    n = Curves( key )
    e = background_energies( n.limit )
    smooth = collect.smooth_terms( e, n.limit )[0]
    coef = np.zeros( ( 6, len( n.poles ) ) )
    back = np.zeros( ( 3, len( e ) ) )
    for i in range( min( 3, len( n.coef ) ) ): # not the imaginary part of b
        c, idx = n.coef[i]
        k = len( idx ) // 2
        coef[2*i,idx[:k]] = c[:k]
        coef[2*i+1,idx[k:]] = c[k:2*k]
        back[i] = smooth @ n.smooth_coef[i]
    if len( n.coef ) < 3: # no resonance parameters: b of constant phase
        back[2] = np.sqrt( np.maximum( back[1], 0 ) / ( 4*np.pi ) )
    tmp = out.with_suffix( '.tmp' )
    with tmp.open( 'w' ) as f:
        print( float( n.awr ), len( n.poles ), len( e ), file = f )
        for p, c in zip( n.poles, coef.T, strict = True ):
            print( *map( float, ( p.real, -p.imag, *c ) ), file = f )
        for x, b in zip( e, back.T, strict = True ):
            print( *map( float, ( x, *b ) ), file = f )
    tmp.rename( out )
    print( *key, len( n.poles ), f'{time.time()-t:.1f}s', flush = True )

def main():
    outdir.mkdir( parents = True, exist_ok = True )
    keys = [ k for k in endfres.nuclides()
             if abundances( k[0] ).get( k[1] ) or '--all' in sys.argv ]
    with multiprocessing.Pool( 4, maxtasksperchild = 20 ) as pool:
        for _ in pool.imap_unordered( job, keys, chunksize = 1 ):
            pass

if __name__ == '__main__':
    main()
