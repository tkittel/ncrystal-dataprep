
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
"""Total errors of the curves in NCrystal against ENDF, for all natural
isotopes at 1, 20, 293.15 and 1200 K, from 1 meV to 500 eV: of the data, the
sums over the resonances, and the cubics. Lists all isotopes above the limits.

Usage: check_ncrystal.py <path to compiled prototype/ncrystal_curves>

NCrystal gets the constants at 2200 m/s of the data as input, so it changes
nothing to agree with other values.

Errors of absorption are relative to itself plus 1% of all scattering. Those of
scattering are relative to all scattering, or 0.05 barn if larger, and those of
b to the square root of that/4pi. The imaginary part of b is from absorption and
scattering above its value at 2200 m/s, so ENDF's is not used. Above the end of
the individual resonances ENDF has no b, so there only all scattering and
absorption are compared (with b from the data). At the end itself, ENDF has a
step which is smooth in NCrystal. Energies within about 25% of it are left out.
Above 500 eV, resonances start to change into averages."""

import contextlib
import itertools
import multiprocessing
import subprocess
import sys
import warnings

import collect
import endfres
import numpy as np
from endfres import abundances
from export_amplitudes import AROUND, LIMITS, Table, in_chunks
from export_amplitudes import EDGES as ALL_EDGES

EDGES = ( *ALL_EDGES[:-1], 500.0 )
TEMPERATURES = ( 1.0, 20.0, 293.15, 1200.0 )
NAMES = ( 'absorption', 'Re(b)', 'Im(b)', 'incoherent scattering',
          'all scattering' )

def reference( curves, awr, poles, temperature, extra = () ):
    """Energies, and ENDF's absorption*sqrt(E), scattering and b there"""
    e = collect.make_grid( poles, temperature, awr )
    e = np.unique( np.append( e[ ( e >= EDGES[0] ) & ( e < 1000 ) ], extra ) )
    return e, *( None if y is None else collect.broaden(
        curves[0], y, e, temperature, awr, i > 0 )
                 for i, y in enumerate( curves[1:] ) )

def errors( table, limit, temperature, ref, sca0, v ):
    """For each of NAMES and all energies, from the curves v of NCrystal"""
    e, absn, sca, b = ref
    b = np.sqrt( sca / ( 4*np.pi ) ) + 0j if b is None else b.copy()
    above = e > ( limit or np.inf )
    if above.any():
        b[above] = table.g @ in_chunks( table, e[above], temperature )[2]
    # Only the imaginary part is not ENDF's
    inc = np.maximum( 0.0, sca - 4*np.pi*np.abs( b )**2 )
    im = -endfres.OPTICAL*( absn + np.sqrt( e )
                            * ( table.awr / ( table.awr + 1 ) )**2
                            * np.maximum( 0.0, sca - sca0 ) )
    total = 4*np.pi*( b.real**2 + im**2 ) + inc
    scale = np.maximum( total, collect.SCA_FLOOR )
    root = np.sqrt( scale / ( 4*np.pi ) )
    err = np.abs( [ ( v[0] - absn ) / ( absn + 0.01*scale*np.sqrt( e ) ),
                    ( v[1] - b.real ) / root, ( v[2] - im ) / root,
                    ( v[3] - inc ) / scale,
                    ( 4*np.pi*( v[1]**2 + v[2]**2 ) + v[3] - total ) / scale ] )
    err[1:4,above] = 0
    if limit:
        err[:,np.abs( np.log( e / limit ) ) < AROUND] = 0
    return err

def check( key ):
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    table, e0 = Table( key ), np.array( [ endfres.E_THERMAL ] )
    absn, sca, b = in_chunks( table, e0, 293.15 )[:3]
    b = ( table.g @ b )[0]
    constants = ( b.real, max( 0.0, sca[0] - 4*np.pi*abs( b )**2 ),
                  absn[0] / e0[0]**0.5 )
    limit = endfres.resolved_limit( key )
    poles = endfres.other_poles( key )
    # Some have no range of individual resonances
    with contextlib.suppress( ValueError ):
        poles = np.append( poles, endfres.swave_poles( key ) )
    poles = poles[ ( poles.real > 0 ) & ( poles.real < 1100 ) ]
    curves = collect.reference_0k( key )
    r = reference( curves, table.awr, poles, 293.15, e0 )
    sca0 = r[2][ np.searchsorted( r[0], e0[0] ) ]
    refs = [ reference( curves, table.awr, poles, t ) for t in TEMPERATURES ]
    text = b''.join( np.array( [ *key, *constants, t, len( r[0] ), *r[0] ]
                               ).tobytes()
                     for t, r in zip( TEMPERATURES, refs, strict = True ) )
    p = subprocess.run( [ sys.argv[1] ], input = text, check = True,
                        capture_output = True )
    ends = np.cumsum( [ len( r[0] ) for r in refs[:-1] ] )
    found = np.split( np.frombuffer( p.stdout ).reshape( -1, 4 ).T, ends,
                      axis = 1 )
    res = {}
    for t, ref, v in zip( TEMPERATURES, refs, found, strict = True ):
        err, e = errors( table, limit, t, ref, sca0, v ), ref[0]
        for i, ( lo, hi ) in enumerate( itertools.pairwise( EDGES ) ):
            sel = np.flatnonzero( ( e >= lo ) & ( e < hi ) )
            k = sel[ err[:,sel].argmax( axis = 1 ) ]
            res[t,i] = [ ( err[j,m], e[m], t ) for j, m in enumerate( k ) ]
    return key, res, int( p.stderr )

def show( res, temperatures, title ):
    print( f'\n{title}\n{"=" * len( title )}' )
    for i, ( lo, hi ) in enumerate( itertools.pairwise( EDGES ) ):
        print( f'\n{lo:g}-{hi:g} eV, limit {LIMITS[i]*100:g}%, median / 90% of'
               ' the isotopes, and all above the limit:' )
        for j, name in enumerate( NAMES ):
            worst = { k : max( r[t,i][j] for t in temperatures )
                      for k, r, _ in res }
            q = np.quantile( [ x[0] for x in worst.values() ], ( 0.5, 0.9 ) )
            bad = sorted( ( k for k in worst if worst[k][0] > LIMITS[i] ),
                          key = lambda k, w = worst : -w[k][0] )
            print( f'- {name} {q[0]:.4%} / {q[1]:.4%}, {len( bad )} above' )
            for k in bad:
                v, e, t = worst[k]
                print( f'    {endfres.symbol( k[0] )}{k[1]} {v*100:.3g}% at'
                       f' {e:.3g} eV and {t:g} K, abundance'
                       f' {abundances( k[0] )[k[1]]*100:.3g}%' )

def main():
    keys = [ k for k in endfres.nuclides()
             if abundances( k[0] ).get( k[1] ) ]
    # The largest files first, so that all processors are used to the end
    keys.sort( key = lambda k : -( endfres.pendfdir
                                   / f'{k[0]}_{k[1]}.npz' ).stat().st_size )
    with multiprocessing.Pool( 4 ) as pool:
        res = list( pool.imap_unordered( check, keys, chunksize = 1 ) )
    print( f'Largest errors of {len( res )} isotopes. All their curves at'
           f' {len( TEMPERATURES )} temperatures have'
           f' {sum( r[2] for r in res )} points.' )
    show( res, TEMPERATURES[:3], '1, 20 and 293.15 K' )
    show( res, TEMPERATURES[3:], '1200 K' )

if __name__ == '__main__':
    main()
