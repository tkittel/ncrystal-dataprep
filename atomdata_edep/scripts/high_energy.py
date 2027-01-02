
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
"""How to describe absorption and scattering above 1 keV, where resonances are
not included one by one: smooth curves through a few points, fitted to averages
of ENDF there, compared with simpler choices. Uses the output of
high_energy_averages.py. The curves are also written to text files in the build/
folder, for the C++ test programs.

The curves start at 707 eV, since they gradually replace the resonances from
there to 1 keV.

What is fitted: the average cross section (absorption times sqrt(E)) in windows
of energy, evenly in log(E), so resonances count with their area. The curve is
averaged over the same windows, and the logarithms are compared. Windows are a
factor of 2 wide, and also a factor of 1.19 to get the shape right.

Each curve is a cubic spline of the logarithm as function of log(E), with zero
curvature at both ends. Its second derivative is a sum of tents, one for each
inner point. Adding a point is thus adding a column to a linear least squares
problem, and the best place is found by trying all. After each new point, the
least useful one is moved if that helps. This gives points for all numbers of
points in one go, and a curve gets as many as are worth it (MIN_GAIN)."""

import concurrent.futures
import itertools
import os

import collect
import endfres
import high_energy_averages as averages
import numpy as np
from endfres import abundances

WIDTH = averages.BINS_PER_OCTAVE
FIRST = WIDTH//2 # bin where the curves start
KEV = WIDTH - FIRST # the bin at 1 keV, from there
EDGES = np.log2( averages.EDGES/averages.EDGES[FIRST] ) # octaves from there
NARROW = WIDTH//4
RANGES = ( 1e3, 1e4, 1e5, 1e6, averages.EDGES[-1] ) # eV
FIXED = ( 5, 8, 10, 12, 15, 20, 30, 50 ) # points per curve
NPOINTS = ( *range( 3, 31 ), 35, 40, 45, 50 )
MIN_GAIN = 0.02 # of the cost function, per point
GAINS = ( 0.3, 0.1, 0.05, MIN_GAIN, 0.01, 0.005, 0.001 )
STIFFNESS = ( 0.01, 0.01 ) # penalty of bends, and more for dense resonances
SOFT = 0.3 # errors (of logarithms) above this count less

def means( y, shift, step, width = WIDTH ):
    """Averages over windows"""
    s = np.append( 0, np.cumsum( y ) )
    i = np.arange( shift, len( y ) - width + 1, step )
    return ( s[i+width] - s[i] ) / width

def soft( d ):
    return np.sign( d )*SOFT*np.sqrt( 2*( np.sqrt( 1 + ( d/SOFT )**2 ) - 1 ) )

class Fitter:
    """Curves with different numbers of points"""

    def __init__( self ):
        self.x = 0.5*( EDGES[1:] + EDGES[:-1] )[FIRST:]
        self.nodes = EDGES[FIRST::NARROW]
        last, g = self.nodes[-1], self.nodes[1:-1] # g: possible inner points
        t = self.nodes[:,None]
        # The second derivatives are integrated twice at all bins and nodes. A
        # straight line is taken out, so that the columns are not all similar.
        x = np.append( self.x, self.nodes )[:,None]
        f = np.where( x <= g, x**3/( 6*g ), ( last - x )**3/( 6*( last - g ) )
                      + last*( x - g )/2 + ( g**2 - ( last - g )**2 )/6 )
        line = np.column_stack( [ np.ones( len( x ) ), x - last/2 ] )
        f -= line @ np.linalg.lstsq( line, f )[0]
        scale = np.abs( f ).max( axis = 0 )
        f = np.column_stack( [ line, f/scale ] )
        self.columns, self.at_nodes = np.split( f, [ len( self.x ) ] )
        self.bends = np.column_stack( [
            np.zeros( ( len( t ), 2 ) ),
            np.minimum( t/g, ( last - t )/( last - g ) )/scale ] )
        self.bends *= np.sqrt( self.nodes[1] )
        eye = np.eye( len( self.x ) )
        self.average = np.concatenate( [
            np.array( [ means( r, 0, NARROW ) for r in eye ] ).T,
            np.array( [ means( r, 0, NARROW//2, NARROW ) for r in eye ] ).T ] )
        self.weights = np.full( len( self.average ), 0.35 )
        self.weights[:len( means( self.x, 0, NARROW ) )] = 0.5

    def run( self, y ):
        """{ number of points : ( positions, values, curve, cost ) }"""
        self.goal = np.log( self.average @ y )
        # Density of resonances from changes of slope between bins, 0 to 1
        d = np.minimum( np.abs( np.diff( np.log( y ), 2 ) ), 2 )
        d = np.pad( d, WIDTH//2 + 1, mode = 'edge' )
        d = np.convolve( d, np.ones( WIDTH + 1 )/( WIDTH + 1 ), 'valid' )/0.15
        d = np.interp( self.nodes, self.x, d**2/( 1 + d**2 ) )
        self.penalty = np.concatenate( [
            self.bends*( STIFFNESS[0] + STIFFNESS[1]*d )[:,None],
            1e-6*np.eye( self.columns.shape[1] ) ] ) # for stability
        used, self.v = [ 0, 1 ], None
        self.linearise( np.full( len( self.x ), self.goal.mean() ) )
        self.solve( used, 4 )
        res = {}
        while len( used ) < NPOINTS[-1]:
            used = self.improve( used )
            self.solve( used, 2 )
            if len( used ) in NPOINTS:
                self.solve( used, 4 )
                curve = np.exp( self.columns @ self.v )
                values = np.exp( self.at_nodes @ self.v )
                d = np.log( self.average @ curve ) - self.goal
                cost = ( np.sum( ( self.weights*soft( d ) )**2 )
                         + np.sum( ( self.penalty @ self.v )**2 ) )
                i = [ 0, *sorted( i - 1 for i in used[2:] ), -1 ]
                res[len( used )] = ( self.nodes[i], values[i], curve, cost )
        return res

    def linearise( self, logcurve ):
        # Averages of the curve depend on v like m @ v + constant
        e = np.exp( logcurve - logcurve.max() )
        a = self.average @ e
        d = np.log( a ) + logcurve.max() - self.goal
        m = ( ( self.average*e ) @ self.columns )/a[:,None]
        w = self.weights/( 1 + ( d/SOFT )**2 )**0.25
        now = 0 if self.v is None else m @ self.v
        if self.v is None:
            d = d - logcurve.mean()
        self.m = np.concatenate( [ m*w[:,None], self.penalty ] )
        self.t = np.append( ( now - d )*w, np.zeros( len( self.penalty ) ) )

    def solve( self, used, steps ):
        for _ in range( steps ):
            v = np.zeros( self.columns.shape[1] )
            q, r = np.linalg.qr( self.m[:,used] )
            v[used] = np.linalg.solve( r, q.T @ self.t )
            if self.v is not None:
                change = np.abs( self.columns @ ( v - self.v ) ).max()
                v = self.v + ( v - self.v )/max( change, 1 )
            self.v = v
            self.linearise( self.columns @ v )

    def gains( self, used ):
        # Reduction of the cost by each possible new point
        q, _ = np.linalg.qr( self.m[:,used] )
        rest = self.m - q @ ( q.T @ self.m )
        d = self.t - q @ ( q.T @ self.t )
        norm = np.sum( rest**2, axis = 0 )
        ok = norm > 1e-20*np.sum( self.m**2, axis = 0 )
        ok[used] = False
        if len( used ) < 20: # keep points apart, as long as there is space
            ok[[ 2, -1 ]] = False
            for i in used[2:]:
                ok[max( 2, i - 1 ):i+2] = False
        return np.where( ok, ( rest.T @ d )**2/np.where( ok, norm, 1 ), -1 )

    def improve( self, used ):
        used = [ *used, int( np.argmax( self.gains( used ) ) ) ]
        for _ in range( 3 ):
            q, r = np.linalg.qr( self.m[:,used] )
            inverse = np.linalg.inv( r )
            loss = ( inverse @ ( q.T @ self.t ) )**2
            loss /= np.sum( inverse**2, axis = 1 )
            i = 2 + int( np.argmin( loss[2:] ) )
            others = used[:i] + used[i+1:]
            gains = self.gains( others )
            best = int( np.argmax( gains ) )
            if best == used[i] or gains[best] <= 1.02*loss[i]:
                break
            used = [ *others, best ]
        return used

def choose( fits, gain = MIN_GAIN ):
    """Number of points which are worth it"""
    return min( fits, key = lambda n : fits[n][3] + gain*n )

def fit_all( key ):
    fitter = Fitter()
    return key, { k : fitter.run( y[FIRST:] )
                  for k, y in averages.load( key ).items()
                  if np.all( y[FIRST:] > 0 ) } # He4, H3: no absorption

def write( key, fits ):
    """Energies (eV) and values at the points, absorption first"""
    out = endfres.workdir / 'high' / f'{key[0]}_{key[1]}.txt'
    out.parent.mkdir( exist_ok = True )
    with out.open( 'w' ) as f:
        for k in ( 'absorption', 'scattering' ):
            fit = fits[k][choose( fits[k] )] if k in fits else ( (), (), 0 )
            print( len( fit[0] ), file = f )
            for x, v in zip( fit[0], fit[1], strict = True ):
                print( f'{averages.EDGES[FIRST]*2**x:.8g} {v:.6g}', file = f )

def thermal( key ):
    e, absn, sca, _ = collect.reference_0k( key )
    return { k : np.interp( endfres.E_THERMAL, e, y )
             for k, y in ( ( 'absorption', absn ), ( 'scattering', sca ) ) }

def table( quantity, fits ):
    """Errors for natural elements, where curves of nuclides are added"""
    nuclides = [ k for k in fits if quantity in fits[k] ]
    data = { k : averages.load( k )[quantity] for k in nuclides }
    elements = [ { ( z, a ) : w for a, w in abundances( z ).items()
                   if ( z, a ) in data }
                 for z in sorted( { k[0] for k in nuclides } ) ]
    elements = [ e for e in elements if e ]
    e = np.arange( WIDTH + WIDTH//8, len( EDGES ) - WIDTH, WIDTH ) + WIDTH//2
    e = averages.EDGES[e]
    size = 5e-3*len( nuclides ) # 4 bytes per value, 1 per position
    print( f'\n{quantity.capitalize()} ({len( elements )} elements)\n{"":21}'
           'points      kB   mean' + ''.join(
               f'{f"{lo:.2g}-{hi:.2g}":>17}'.replace( 'e+0', 'e' )
               for lo, hi in itertools.pairwise( RANGES ) ) )
    def line( title, curve, n = None ):
        x = []
        for parts in elements:
            y = sum( w*data[k][FIRST:] for k, w in parts.items() )
            c = sum( w*curve( k ) for k, w in parts.items() )
            c, y = ( means( v[KEV:], WIDTH//8, WIDTH ) for v in ( c, y ) )
            x.append( np.abs( np.log( c/y ) ) )
        x = np.exp( x )
        q = [ np.quantile( x[:,( e > lo ) & ( e < hi )], ( 0.5, 0.9 ) )
              for lo, hi in itertools.pairwise( RANGES ) ]
        print( f'{title:20}' + ( f'{n:7.1f} {n*size:7.0f}' if n else ' '*15 )
               + f'{np.exp( np.mean( np.log( x ) ) ):7.3f}' + ''.join(
                   f'{f"{a:.2f} / {b:.3g}":>17}' for a, b in q ) )
    one = np.ones( len( EDGES ) - 1 - FIRST )
    values = { k : thermal( k )[quantity] for k in nuclides }
    line( 'value at 2200 m/s', lambda k : one*values[k] )
    line( 'average 0.5-1 keV', lambda k : one*data[k][:WIDTH].mean() )
    for n in FIXED:
        line( 'same for all', lambda k, n = n : fits[k][quantity][n][2], n )
    for gain in GAINS:
        n = { k : choose( fits[k][quantity], gain ) for k in nuclides }
        line( f'flexible, {gain:g}',
              lambda k, n = n : fits[k][quantity][n[k]][2],
              np.mean( list( n.values() ) ) )
    n = np.array( [ choose( fits[k][quantity] ) for k in nuclides ] )
    print( f'Flexible, {MIN_GAIN:g}: 90% of the nuclides have up to'
           f' {np.quantile( n, 0.9 ):.0f} points, the largest number is'
           f' {n.max()}' )

def main():
    with concurrent.futures.ProcessPoolExecutor( os.cpu_count() ) as pool:
        fits = dict( pool.map( fit_all, endfres.nuclides(), chunksize = 4 ) )
    for key, x in fits.items():
        write( key, x )
    print( 'Factor by which averages over octaves are wrong (whichever way) for'
           ' natural elements:\naverage, and median / 90% in ranges of energy'
           ' (eV). Curves are for nuclides, up to\n16 MeV, with the'
           ' same number of points for all, or a flexible number. Absorption\n'
           'is times sqrt(E), i.e. a constant is a 1/v law.' )
    for quantity in ( 'absorption', 'scattering' ):
        table( quantity, fits )

if __name__ == '__main__':
    main()
