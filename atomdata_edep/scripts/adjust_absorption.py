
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


"""Ways to make absorption agree with NCrystal's value at 2200 m/s, and what
they do to strong resonances.

- factor: a factor at all energies.
- limited: a factor where absorption*sqrt(E) is below its value at 2200 m/s.
  Elsewhere, at most twice the change at 2200 m/s is added or subtracted.
- shared: what is missing is shared between the levels of the nuclei which
  provide the absorption at 2200 m/s, including those below zero energy, and
  the rest, which varies like 1/v and includes what is from levels above 1 keV.
  Each is changed by a factor, and the change of the factor is in proportion to
  how much it provides. This is the least change if all have the same relative
  uncertainty.

Shown are the largest changes at the strong resonances (where absorption*sqrt(E)
is above three times its value at 2200 m/s, and most of it comes from levels)
below 1 keV, at 293.15 K, and what the absorption at 2200 m/s comes from."""

import itertools
import multiprocessing

import endfres
import NCrystal as nc
import numpy as np
from check_prototype import change, level_absorption, shared
from endfres import abundances
from export_amplitudes import Table

RANGES = ( 0.0, 1.0, 10.0, 1000.0 )
RULES = ( 'factor', 'limited', 'shared' )

def check( parts, value ):
    """For a mixture of nuclides (key and weight)."""
    e0 = endfres.E_THERMAL
    tables = [ ( w, Table( k ) ) for k, w in parts ]
    poles = np.concatenate( [ t.p.real for _, t in tables ] )
    e = np.concatenate( [ [ e0 ], np.geomspace( 1e-3, 1000, 2000 ),
                          poles[ ( poles > 0 ) & ( poles < 1000 ) ] ] )
    x = np.zeros( len( e ) )
    levels = []
    for w, t in tables:
        for i in np.array_split( np.arange( len( e ) ), 1 + len( e ) // 1000 ):
            x[i] += w * t( e[i], 293.15 )[0]
        levels.append( w * level_absorption( t, e ) )
    levels = np.hstack( levels )
    c = levels[0]
    value = value * e0**0.5
    s = shared( value, x[0], c )
    new = { 'factor' : x * value / x[0],
            'limited' : change( x, x[0], value - x[0] ),
            'shared' : x + levels @ s[:-1] + s[-1] }
    # Not where a table of cross sections without resonances rises, as for P
    strong = ( x > 3*x[0] ) & ( levels.sum( axis = 1 ) > 0.5*x )
    res = np.full( ( len( RULES ), len( RANGES ) - 1, 2 ), np.nan )
    for i, k in enumerate( RULES ):
        for j in range( len( RANGES ) - 1 ):
            q = np.flatnonzero( strong & ( e >= RANGES[j] )
                                & ( e < RANGES[j+1] ) )
            if len( q ):
                r = new[k][q] / x[q] - 1
                m = np.abs( r ).argmax()
                res[i,j] = r[m], e[q[m]]
    top = [ ( poles[i], c[i] / x[0] ) for i in np.argsort( -c )[:3]
            if c[i] > 0.05*x[0] ]
    other = 1 - np.maximum( c, 0 ).sum() / x[0]
    removed = [ poles[i] for i in np.flatnonzero( s[:-1] <= -1 ) ]
    return value / x[0], res, top, other, np.sum( new['shared'] <= 0 ), removed

def job( a ):
    name, parts, value = a
    return name, *check( parts, value )

def from_where( top, other ):
    r = [ f'{s:.0%} {e:.3g} eV' for e, s in top ]
    if other > 0.05:
        r.append( f'{other:.0%} 1/v' )
    return ', '.join( r )

def main():
    elements, isotopes, share = [], [], {}
    for z in range( 1, 93 ):
        ab = abundances( z )
        norm = sum( ab.values() )
        d = nc.atomDB( z, throwOnErrors = False )
        if ab and d and d.captureXS() > 0:
            parts = [ ( ( z, a ), w / norm ) for a, w in ab.items() ]
            elements.append( ( endfres.symbol( z ), parts, d.captureXS() ) )
        for a, w in ab.items():
            d = nc.atomDB( z, a, throwOnErrors = False )
            if d and d.captureXS() > 0:
                name = f'{endfres.symbol( z )}{a}'
                share[name] = w / norm
                isotopes.append( ( name, [ ( ( z, a ), 1.0 ) ],
                                   d.captureXS() ) )
    with multiprocessing.Pool() as pool:
        res = pool.map( job, elements, chunksize = 1 )
        iso = pool.map( job, isotopes, chunksize = 1 )
    print( f'Largest change at strong resonances of {len( res )} natural'
           ' elements: median and largest' )
    print( '\n' + ' '*10 + ''.join(
        f'{a:g}-{b:g} eV'.ljust( 42 ) for a, b in
        itertools.pairwise( RANGES ) ).rstrip() )
    for i, k in enumerate( RULES ):
        line = k.ljust( 10 )
        for j in range( len( RANGES ) - 1 ):
            v = sorted( ( ( abs( r[2][i,j,0] ), r[0] ) for r in res
                          if r[2][i,j,0] == r[2][i,j,0] ), reverse = True )
            line += ( f'{np.median( [ x for x, _ in v ] ):.2%} '
                      + ', '.join( f'{n} {x:.1%}' for x, n in v[:3] )
                      ).ljust( 42 )
        print( line.rstrip() )
    print()
    for i, k in enumerate( RULES ):
        v = np.array( [ np.nanmax( np.abs( r[2][i,:,0] ) ) for r in res
                        if np.isfinite( r[2][i,:,0] ).any() ] )
        print( f'{k:8} all of them: median {np.median( v ):.2%}, largest'
               f' {v.max():.1%}, above 5%: {np.sum( v > 0.05 )} of {len( v )}' )
    print( '\nEnergies where the last rule gives nothing or less:'
           f' {sum( r[5] for r in res )}\nLevels removed by it:'
           f' {sum( len( r[6] ) for r in res )}, and for single isotopes:'
           f' {sum( len( r[6] ) for r in iso )}' )
    print( '\nElements with a mismatch above 2%: NCrystal/ENDF at 2200 m/s,'
           ' largest change at\nstrong resonances with the last rule, and where'
           ' absorption at 2200 m/s comes from\n' )
    for r in sorted( res, key = lambda r : -abs( np.log( r[1] ) ) ):
        if abs( r[1] - 1 ) < 0.02:
            continue
        v = r[2][-1]
        v = v[ np.isfinite( v[:,0] ) ]
        m = v[np.abs( v[:,0] ).argmax()] if len( v ) else None
        print( f'{r[0]:3}{r[1]:6.3f}  '
               + ( '' if m is None else f'{m[0]:6.1%} at {m[1]:.3g} eV'
                   ).ljust( 21 ) + from_where( r[3], r[4] ) )
    print( '\nIsotopes with a mismatch above 25%: NCrystal/ENDF at 2200 m/s,'
           ' and abundance\n' )
    v = sorted( ( ( r[1], r[0] ) for r in iso ),
                key = lambda x : -abs( np.log( x[0] ) ) )
    v = [ f'{n} {f:.3g} ({share[n]:.2g})' for f, n in v
          if abs( np.log( f ) ) > np.log( 1.25 ) ]
    for i in range( 0, len( v ), 4 ):
        print( ', '.join( v[i:i+4] ) + ( ',' if i + 4 < len( v ) else '' ) )

if __name__ == '__main__':
    main()
