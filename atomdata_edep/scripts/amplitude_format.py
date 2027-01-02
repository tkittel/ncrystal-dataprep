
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

"""Alternative data format: one complex scattering length per spin state J (two
at most, for s-wave neutrons), and absorption as a separate curve.

    b_J(E) = background + sum over resonances of r*T,   T = 1/(p-E)

with complex numbers r and poles p=E0-i*G/2. From it follow

- b as the average of b_J with the statistical weights g_J,
- all scattering as 4*pi times the average of |b_J|^2, so b does not have to be
  adjusted to stay below it.

T is Doppler broadened with the Faddeeva function. The same goes for
|b_J|^2, since the product of two poles is a sum of poles:

    |sum of r_k*T_k|^2 = 2*Re( sum of R_k*T_k ),
    R_k = r_k * sum over j of conj(r_j)/(conj(p_j)-p_k)

where the R_k do not depend on temperature. Scattering which is not s-wave is
added as a smooth curve and two numbers per resonance, where needed.

Poles and residues r are exact: b_J(E) is an analytic function of the resonance
parameters, so they follow from integrals along circles around each pole. Only
the background is fitted. It has a few powers of sqrt(E), and terms for the
nearest levels at negative energy (which make b vary at low energy).

Shows how well this describes all natural nuclides, compared with the numerical
broadening of the cross sections from NJOY, and of b from the resonance
parameters. The last rows are for absorption calculated from b_J with the
optical theorem instead of the separate curve."""

import itertools
import multiprocessing
import warnings

import collect
import endfres
import numpy as np

EDGES = ( 1e-3, 5.0, 100.0, 1000.0 )
TEMPERATURES = ( 1.0, 293.15 )
LIMIT = 1000.0

NCIRCLE = 12
NBOUND = 2

def amplitude( c, awr, e ):
    """Bound b_J for complex energies (as endfres._amplitude for real ones)."""
    root = np.sqrt( e )
    k = endfres.wavenumber( e, awr )
    phase = np.exp( -2j * k * c['radius'] )
    if not len( c['ER'] ):
        return ( 1 + 1/awr ) * 1j * ( phase - 1 ) / ( 2*k )
    gn = c['GN'] / np.sqrt( np.abs( c['ER'] ) )
    de = c['ER'] - e[:,None]
    if c['kind'] == 'BW':
        w = gn * root[:,None]
        u = 1 + np.sum( 1j * w / ( de - 0.5j * (
            w + c['GG'] + c['GF1'] + c['GF2'] ) ), axis = 1 )
    else:
        den = 1 / ( de - 0.5j * c['GG'] )
        a = np.array( [ np.sign( x ) * np.sqrt( np.abs( x ) )
                        for x in ( gn, c['GF1'], c['GF2'] ) ] )
        m = np.einsum( 'il,jl,el->eij', a, a, den, optimize = True )
        r = np.sqrt( root )
        m[:,0,:] *= r[:,None]
        m[:,:,0] *= r[:,None]
        u = 2 * np.linalg.inv( np.eye( 3 ) - 0.5j * m )[:,0,0] - 1
    return ( 1 + 1/awr ) * 1j * ( phase * u - 1 ) / ( 2*k )

def in_parts( f, e, n = 500 ):
    return np.concatenate( [ f( x ) for x in
                             np.array_split( e, 1 + len( e ) // n ) ] )

def broadened( e, awr, temperature, back, slope, p, r, square ):
    """Averages of b_J and |b_J|^2 over the thermal motion of the atoms, for
    given values and slopes of the background. Within the width d of the
    broadening the latter is assumed to be linear. The average of |b_J|^2 then
    has additional terms, with the averages of (E'-E)^2 and (E'-E)/(p-E')."""
    d = collect.doppler_width( e, temperature, awr )
    t = collect.pole_terms( e, p, temperature, awr, True )
    res = t @ r
    at = collect.average_energy( e, temperature, awr, True )
    linear = ( ( p - at[:,None] )*t - 1 ) @ r
    return back + res, ( np.abs( back )**2 + d**2 / 2 * np.abs( slope )**2
        + 2 * np.real( back.conj()*res + t @ square + slope.conj()*linear ) )

class Amplitude:
    """b_J of one spin state, with the poles up to above (default 20% above
    limit). Poles and residues are exact, from integrals along circles around
    each pole. Only the background is fitted (if fit is set)."""

    def __init__( self, channel, awr, limit, above = None, fit = True ):
        self.g, self.awr, self.limit = channel['g'], awr, limit
        self.channel = channel
        endfres._cache['one', 0] = ( [ channel ], awr )
        p = endfres.swave_poles( ( 'one', 0 ) )
        # Levels at negative energy are smooth, but the nearest need own terms
        first = endfres.BOUND
        self.bound = np.sort_complex( p[ p.real <= first ] )[-NBOUND:]
        p = p[ ( p.imag < 0 ) & ( p.real > first ) ]
        use = p.real <= ( above or 1.2 * limit )
        self.p, self.r = p[use], np.zeros( use.sum(), complex )
        if len( self.p ):
            gap = np.abs( p - self.p[:,None] )
            gap[gap==0] = np.inf
            circle = np.exp( 2j*np.pi * np.arange( NCIRCLE ) / NCIRCLE )
            # Not across negative energies, where sqrt(E) jumps
            radius = np.minimum( gap.min( axis = 1 ), np.where(
                self.p.real > 0, np.abs( self.p ), -self.p.imag ) ) / 3
            # Second time with the pole found by the first
            for f in ( 1.0, 0.5 ):
                x = f * radius[:,None] * circle
                b = in_parts( lambda e : amplitude( channel, awr, e ),
                              ( self.p[:,None] + x ).ravel() ).reshape(
                                  x.shape )
                self.r = -np.mean( b * x, axis = 1 )
                self.p = self.p - np.mean( b * x**2, axis = 1 ) / self.r
        d = self.p.conj() - self.p[:,None]
        self.square = self.r * np.sum( self.r.conj() / d, axis = 1 )
        if fit:
            self.fit()

    def background( self, e ):
        """What is not from the poles, exactly. For energies with a positive
        imaginary part, it is averaged over other resonances."""
        return in_parts( lambda x : amplitude( self.channel, self.awr, x )
                         - ( 1 / ( self.p - x[:,None] ) ) @ self.r, e )

    def fit( self ):
        limit = self.limit
        near = np.maximum( 10 * np.abs( self.p.imag ),
                           1e-3 * np.abs( self.p.real ) )
        e = np.unique( np.concatenate( [
            np.geomspace( 1e-4, limit, 1000 ), self.p.real, self.p.real + near,
            self.p.real - near ] ) )
        e = e[ ( e >= 1e-4 ) & ( e <= limit ) ]
        self.c = np.linalg.lstsq( self.smooth( e ), self.background( e ),
                                  rcond = 1e-10 )[0]

    def smooth( self, e ):
        x = e / self.limit
        cols = [ x**( 0.5*i ) for i in range( 5 ) ]
        cols += [ 1 / ( c - x ) for c in ( 1.25, 1.4, 2.0 ) ]
        for p in self.bound:
            t = p / ( p - e )
            cols += [ t, t * np.sqrt( e / abs( p ) ) ]
        return np.column_stack( cols )

    def __call__( self, e, temperature ):
        """Doppler broadened b_J and |b_J|^2."""
        h = 1e-4 * e
        slope = ( self.smooth( e + h ) - self.smooth( e - h ) ) @ self.c / (2*h)
        return broadened( e, self.awr, temperature, self.smooth( e ) @ self.c,
                          slope, self.p, self.r, self.square )

def check( key ):
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    try:
        channels, awr = endfres.channels( key )
    except ValueError:
        return None
    end = endfres.resolved_limit( key )
    limit = min( end or LIMIT, LIMIT )
    if limit < 1.0:
        return None
    e0k, a0k, s0k, b0k = collect.reference_0k( key )
    amp = [ Amplitude( c, awr, limit ) for c in channels ]
    poles = np.concatenate( [ a.p for a in amp ] )
    errors = np.zeros( ( len( EDGES ) - 1, 3 ) )
    grids = []
    for t in TEMPERATURES:
        e = collect.make_grid( np.concatenate( [ poles,
            endfres.other_poles( key ) ] ), t, awr )
        e = e[ e < ( 0.75 if end and end < 1.4 * LIMIT else 1.0 ) * limit ]
        ref = [ collect.broaden( e0k, y, e, t, awr, i > 0 ) for i, y in
                enumerate( ( a0k, s0k, b0k ) ) ]
        got = [ a( e, t ) for a in amp ]
        grids.append( ( e, ref, sum( a.g * x[0] for a, x in zip(
            amp, got, strict = True ) ), 4*np.pi * sum( a.g * x[1] for a, x
                                    in zip( amp, got, strict = True ) ) ) )
    # Other scattering
    others = endfres.other_poles( key )
    others = others[ ( others.imag < 0 ) & ( others.real > 0 )
                     & ( others.real < 1.2 * limit ) ]
    def terms( e, t ):
        x = e / limit
        p = collect.pole_terms( e, others, t, awr, True )
        return np.column_stack( [ x**0, x**0.5, x, x**1.5, x**2, x**3,
                                  p.real, p.imag ] )
    floor = [ np.maximum( g[1][1], collect.SCA_FLOOR ) for g in grids ]
    x = np.concatenate( [ terms( g[0], t ) / f[:,None] for g, f, t in
                          zip( grids, floor, TEMPERATURES, strict = True ) ] )
    y = np.concatenate( [ ( g[1][1] - g[3] ) / f
                          for g, f in zip( grids, floor, strict = True ) ] )
    norm = np.linalg.norm( x, axis = 0 )
    other = np.linalg.lstsq( x / norm, y, rcond = 1e-8 )[0] / norm
    for ( e, ref, b, sca ), f, t in zip( grids, floor, TEMPERATURES,
                                         strict = True ):
        # With the same mass factor, absorption from the optical theorem
        k = endfres.wavenumber( e, awr )
        sq = np.sqrt( e )
        m = 1 + 1 / awr
        absn = ( -4*np.pi / k * b.imag / m - sca / m**2 ) * sq
        err = np.abs( [ ( sca + terms( e, t ) @ other - ref[1] ) / f,
                        ( b - ref[2] ) / np.sqrt( f / ( 4*np.pi ) ),
                        ( absn - ref[0] ) / ( ref[0] + 0.01 * f * sq ) ] )
        for i in range( len( errors ) ):
            s = ( e >= EDGES[i] ) & ( e < EDGES[i+1] )
            if s.any():
                errors[i] = np.maximum( errors[i], err[:,s].max( axis = 1 ) )
    count = [ int( np.sum( ( p.real > 0 ) & ( p.real < limit ) ) )
              for p in ( poles, others ) ]
    return key, count, limit, errors

def main():
    keys = [ k for k in endfres.nuclides()
             if k[1] in endfres.abundances( k[0] ) or k[0] >= 90 ]
    # Without those with thousands of resonances, which take minutes
    keys = [ k for k in keys if k not in ( ( 92, 233 ), ( 92, 235 ) ) ]
    with multiprocessing.Pool() as pool:
        res = [ r for r in pool.imap_unordered( check, keys, chunksize = 1 )
                if r ]
    print( f'{len( res )} nuclides with resonance parameters of'
           f' {len( keys )}. Largest errors:\n' )
    n = np.sum( [ r[1] for r in res ], axis = 0 )
    print( f'(with {n[0]} s-wave and {n[1]} other resonances below'
           f' {LIMIT:g} eV)\n' )
    cols = ( 'scattering', 'b', 'absorption from b' )
    ranges = [ f'{lo:g}-{hi:g} eV' for lo, hi in itertools.pairwise( EDGES ) ]
    err = np.array( [ r[3] for r in res ] )
    for j, name in enumerate( cols ):
        for i, rng in enumerate( ranges ):
            v = err[:,i,j]
            q = np.quantile( v, ( 0.5, 0.9, 1.0 ) )
            print( f'{name:18} {rng:12} median {q[0]:.3%}, 90% {q[1]:.2%},'
                   f' largest {q[2]:.2%}, above 0.1%: {np.sum( v > 1e-3 )},'
                   f' above 1%: {np.sum( v > 1e-2 )}' )
    for i, rng in enumerate( ranges ):
        top = sorted( res, key = lambda r, i = i : -max( r[3][i][:2] ) )[:12]
        print( f'\nWorst in {rng} (scattering, b): ' + ', '.join(
            f'{endfres.symbol( r[0][0] )}{r[0][1]} {r[3][i][0]:.2%}'
            f' {r[3][i][1]:.2%}' for r in top ) )

if __name__ == '__main__':
    main()
