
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

"""Write the scattering lengths of all spin states, absorption, and other
scattering of all nuclides to text files in the build/ folder, for the C++ test
programs. All resonances up to 1.2 keV are kept.

One file per nuclide, with energies in eV, cross sections in barn and scattering
lengths in sqrt(barn):

- mass in units of the neutron mass, number of spin states, and of resonances,
- the statistical weights of the spin states,
- one line per resonance: energy, half the width, spin state (0 or 1, or -1 if
  it is not in one of the scattering lengths), the numbers before the real and
  imaginary part of its shape for absorption times sqrt(E), and two more: the
  complex number r of the scattering length (see amplitude_format.py), or for
  spin state -1 the same as for absorption but for the scattering cross section,
- the backgrounds of absorption times sqrt(E), of other scattering, and of each
  scattering length (real and imaginary part): number of points, and a line with
  energy and value for each. See points.py for what is between them.

Where the individual resonances of a nuclide end below 1.1 keV, its scattering
lengths continue with their average over the resonances (their value at
energies with a positive imaginary part). The step which ENDF has there, even in
the middle of a peak, is made smooth.

The strengths of resonances for absorption are fitted together with the points
of the background. Scattering lengths are exact functions of the resonance
parameters, so there the background is known and only approximated by points.

Energies and the points of the backgrounds are rounded to 7 digits, and all
other numbers to 6. write_cpp.py turns these files into C++ code.

With the option --check, the errors of these files are shown."""

import itertools
import multiprocessing
import sys
import time
import warnings

import collect
import endfres
import numpy as np
import points
from amplitude_format import Amplitude, broadened
from endfres import abundances

outdir = endfres.workdir / 'amplitudes'

NOTHING = ( np.zeros( 0 ), ) * 2 # points of a curve which is zero
# Ranges of energy (eV), and the limits for errors there. The fits get half of
# each, and the cubics in NCrystal the other half.
EDGES = ( 1e-3, 5.0, 20.0, 1000.0 )
LIMITS = ( 1e-4, 1e-3, 1e-2 )
TOLERANCE = tuple( 0.5*x for x in LIMITS )
# Those of the scattering lengths add up with the others.
TOLERANCE_B = tuple( 0.1*x for x in LIMITS )
NFITS = 8 # with more weight where errors are too large
REFERENCE = 3e-5 # precision of the reference (see run_njoy.py)
# In log(E), distances to where the individual resonances end: the hard step of
# ENDF, where it is made smooth (there, strengths of resonances are not fitted),
# and where errors up to ten times the tolerance are accepted
STEP, NEAR, AROUND = 0.03, 0.1, 0.25
# There, errors are relative to at least this share of the average after it
FLOOR = 0.1
# Without resonances, curves are constant from this share of the upper end on,
# as tables can have a step there.
END = 0.99

class Curves( collect.Nuclide ):

    # Including the last resonances, or nothing would tell their strengths
    last = collect.EPOLES

    def fit_poles( self, grids ):
        try:
            channels, awr = endfres.channels( self.key )
        except ValueError:
            channels = []
        self.states = [ Amplitude( c, awr, collect.EFIT, fit = False, above =
                                   min( collect.EPOLES, self.limit or 1e9 ) )
                        for c in channels ]
        # The s-wave poles as found there, all others are not in b
        rest = self.poles[ ~self.is_s | ( self.poles.real <= endfres.BOUND ) ]
        self.poles = np.concatenate( [ a.p for a in self.states ] + [ rest ] )
        self.state = np.concatenate(
            [ np.full( len( a.p ), i ) for i, a in enumerate( self.states ) ]
            + [ np.full( len( rest ), -1 ) ] )
        other = ( self.state < 0 ) & ( self.poles.real > 0 )
        # Absorption is calculated for levels where a fit can not find it: below
        # zero energy it is smooth like the background, and s-wave resonances
        # near the limit would be used to describe the step there
        known = self.poles.real <= endfres.BOUND
        if channels and self.limit:
            known |= ( self.state >= 0 ) & ( np.abs( np.log( np.maximum(
                self.poles.real, 1e-9 ) / self.limit ) ) < NEAR )
        rows = Rows( grids, self.awr, self.limit )
        self.coef = np.zeros( ( 2, 2, len( self.poles ) ) )
        if known.any():
            self.coef[0,1,known] = endfres.level_strengths( self.key,
                                                            self.poles[known] )
        # Scattering lengths
        self.back = [ [ rows.fit( part( y ), 2, TOLERANCE_B )[0]
                        for part in ( np.real, np.imag ) ]
                      for y in self.backgrounds( rows.e ) ]
        if not channels: # no resonance parameters: b of constant phase
            y = np.concatenate( [ d['ref'][1] for d in grids.values() ] )
            self.back = [ [ rows.fit( np.sqrt( y / ( 4*np.pi ) ), 2, [
                0.5*x for x in TOLERANCE ] )[0], NOTHING ] ]
        near = known & ( self.poles.real > 0 )
        if any( c['GF1'].any() or c['GF2'].any() for c in channels ):
            # Levels also interfere in absorption
            self.coef[0][:,near] = self.interfering()[:,near]
        change = self.smooth_step( near, rows )
        # Absorption, and scattering which is not in the scattering lengths
        self.points = []
        for iq, use in ( ( 0, ~known ), ( 1, other ) ):
            y = np.concatenate( [ d['ref'][iq] for d in grids.values() ] )
            y += change[iq]
            if iq == 0 and known.any():
                p = rows.poles( self.poles[known], False )
                y -= ( p.real @ self.coef[0,0,known]
                       + p.imag @ self.coef[0,1,known] )
            if iq == 1 and not self.states:
                y[:] = 0.0
            if iq == 1 and self.states:
                ref = y.copy()
                y -= np.concatenate( [ self.square( d['e'], t )
                                       for t, d in grids.items() ] )
                # Up to 0.05% is only the precision of the reference
                y -= np.clip( y, -REFERENCE*ref, REFERENCE*ref )
            p = rows.poles( self.poles[use], iq > 0 )
            found, c = rows.fit( y, iq, TOLERANCE,
                                 np.column_stack( [ p.real, p.imag ] ) )
            self.coef[iq][:,use] += c.reshape( 2, -1 )
            self.points.append( found )

    def smooth_step( self, near, rows ):
        """What to add to absorption and scattering where the individual
        resonances (the last ones are near) end and averages start. ENDF has a
        step there, even in the middle of a peak. With this, the averages fade
        in, and the tails of the last resonances fade out."""
        e = rows.e
        res = np.zeros( ( 2, len( e ) ) )
        if not self.limit or self.limit > collect.EFIT:
            return res
        # Potential scattering (not used if there are no spin states)
        low = np.array( [ self.limit * np.exp( -AROUND ) ] )
        rest = ( 0.0, sum( 4*np.pi*a.g * abs( curve( b, low )[0] )**2
                           for a, b in zip( self.states, self.back,
                                            strict = False ) ) )
        x = np.log( e / self.limit )
        above, new = x > 0, step( 0.5 + 0.5*x/NEAR )
        for i in range( 2 ):
            first = np.interp( self.limit*( 1 + 1e-5 ), self.e0k, self.y0k[i] )
            y = np.concatenate( [ d['ref'][i] for d in rows.grids.values() ] )
            res[i] = np.where( above, ( rest[i] - y )*( 1 - new ),
                               max( 0, first - rest[i] ) * new )
        return res + ( above * ( 1 - step( x/AROUND ) )
                       * self.tails( near, rows ) if near.any() else 0 )

    def tails( self, near, rows ):
        """Absorption and scattering of some resonances."""
        res = np.zeros( ( 2, len( rows.e ) ) )
        p, q = ( rows.poles( self.poles[near], x )
                 for x in ( False, True ) )
        res[0] = p.real @ self.coef[0,0,near] + p.imag @ self.coef[0,1,near]
        for i, a in enumerate( self.states ):
            use = near[self.state==i]
            back = curve( self.back[i], rows.e ).conj()
            res[1] += 8*np.pi*a.g * np.sum( q[:,self.state[near]==i] * (
                a.square[use] + a.r[use] * back[:,None] ), axis = 1 ).real
        return res

    def interfering( self ):
        """Strengths for absorption from the optical theorem: what is lost and
        not scattered. For others than fissile nuclides this is less precise
        than endfres.level_strengths(), as the difference of large numbers."""
        res = np.zeros( ( 2, len( self.poles ) ) )
        free = 8*np.pi * ( self.awr / ( self.awr + 1 ) )**2
        for i, a in enumerate( self.states ):
            e = np.maximum( a.p.real, 0 )
            c = a.square + a.r * curve( self.back[i], e ).conj()
            c = -1j*a.r / endfres.OPTICAL + free * c * np.sqrt( a.p )
            res[:,self.state==i] = a.g * np.array( [ -c.real, c.imag ] )
        return res

    def contributions( self, *_ ): # only needed to judge errors
        return None

    def backgrounds( self, e ):
        """Background of each scattering length."""
        x = np.log( e / ( self.limit or 1e9 ) ) / AROUND + 1
        shift = 0.15j * e * step( x )
        res = []
        for a in self.states:
            # Next to the poles there is not enough precision to subtract them
            y = e.copy()
            for p in a.p:
                near = min( -50*p.imag, 1e-3 * abs( p.real ) )
                if near < -2*p.imag:
                    continue
                q = np.abs( e - p.real ) < near
                y[q] = p.real + np.where( e[q] < p.real, -near, near )
            res.append( a.background( y + shift ) )
        return res

    def square( self, e, t ):
        """All scattering from the scattering lengths."""
        res = np.zeros( len( e ) )
        for i, a in enumerate( self.states ):
            at = collect.average_energy( e, t, self.awr, True )
            back, slope = ( curve( self.back[i], at, n ) for n in ( 0, 1 ) )
            for part in np.array_split( np.arange( len( e ) ),
                                        1 + len( e ) // 2000 ):
                res[part] += 4*np.pi*a.g * broadened(
                    e[part], self.awr, t, back[part], slope[part], a.p,
                    a.r, a.square )[1]
        return res

def step( x ):
    """Smooth step from 0 at x=0 to 1 at x=1"""
    x = np.clip( x, 0, 1 )
    return x**2 * ( 3 - 2*x )

def curve( parts, e, derivative = 0 ):
    """Complex curve from points for the real and imaginary part."""
    re, im = ( points.evaluate( x, e, derivative ) for x in parts )
    return re + 1j*im

class Rows:
    """The energies of all temperatures together, and fits there."""

    def __init__( self, grids, awr, limit ):
        self.grids, self.awr = grids, awr
        self.e = np.concatenate( [ d['e'] for d in grids.values() ] )
        self.limit = limit
        # The step at the limit is made smooth
        away = np.abs( np.log( self.e / ( limit or 1e9 ) ) )
        self.around = away < AROUND
        self.after = ( self.around & ( away >= STEP )
                       & ( self.e > ( limit or 0 ) ) )
        self.down = np.where( away < STEP, 1e-3,
                              np.where( self.around, 0.1, 1.0 ) )
        self.judge = ( self.e >= collect.EMIN ) & ( self.e <= collect.EMAX ) \
            & ( away >= STEP )
        if not limit:
            self.judge &= self.e <= END*collect.EMAX

    def poles( self, poles, scattering ):
        return np.concatenate( [ collect.pole_terms( d['e'], poles, t, self.awr,
                                                     scattering )
                                 for t, d in self.grids.items() ] )

    def flat_end( self, y ):
        """The same, but constant near the upper end"""
        res, pos = y.copy(), 0
        for d in self.grids.values():
            n = len( d['e'] )
            above = d['e'] > END*collect.EMAX
            res[pos:pos+n][above] = np.interp( END*collect.EMAX, d['e'],
                                               y[pos:pos+n] )
            pos += n
        return res

    def fit( self, y, iq, tolerance, poles = None ):
        """Points, and strengths of the poles. Without the latter, y does not
        depend on the temperature."""
        scale = np.concatenate( [ d['scale'][0][iq]
                                  for d in self.grids.values() ] )
        if self.after.any():
            # Around the step, errors are not relative to tiny values
            scale = np.where( self.around, np.maximum(
                scale, FLOOR*np.median( scale[self.after] ) ), scale )
        which = np.searchsorted( EDGES[1:3], self.e, side = 'right' )
        w = 1 / ( np.array( tolerance )[which] * scale )
        if np.all( np.abs( y * w ) < 1 ):
            return NOTHING, np.zeros( 0 if poles is None else poles.shape[1] )
        w *= self.down
        w[self.e > collect.EMAX] *= 0.3
        w[self.e > collect.EFIT] *= 0.01
        e = self.e if poles is None else np.concatenate( [
            collect.average_energy( d['e'], t, self.awr, iq > 0 )
            for t, d in self.grids.items() ] )
        if not self.limit:
            y = self.flat_end( y )
        # Where errors are too large, they get more weight in the next fit
        stress, lowest = np.ones( len( y ) ), np.inf
        for _ in range( NFITS ):
            *found, err = points.Fit( e, y, w, collect.EFIT, self.limit, poles,
                                      stress ).best( self.judge )
            err = np.abs( err )
            worst = err[self.judge].max()
            if worst < lowest:
                lowest, best = worst, found
            if worst <= 1:
                break
            stress *= np.sqrt( np.maximum( err, 1 ) )
        return best

def digits( n, *numbers ):
    return ' '.join( f'{float( x ):.{n}g}' for x in numbers )

def job( key ):
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    out = outdir / f'{key[0]}_{key[1]}.txt'
    if out.exists():
        return
    t = time.time()
    n = Curves( key )
    curves = [ *n.points, *( x for b in n.back for x in b ) ]
    weights = [ a.g for a in n.states ] or [ 1.0 ]
    two = n.coef[1].T.copy()
    for i, a in enumerate( n.states ):
        two[ n.state == i ] = np.column_stack( [ a.r.real, a.r.imag ] )
    tmp = out.with_suffix( '.tmp' )
    with tmp.open( 'w' ) as f:
        print( digits( 7, n.awr ), len( weights ), len( n.poles ), file = f )
        print( digits( 7, *weights ), file = f )
        for p, s, a, c in zip( n.poles, n.state, n.coef[0].T, two,
                               strict = True ):
            print( digits( 7, p.real ), digits( 6, -p.imag ), int( s ),
                   digits( 6, *a, *c ), file = f )
        for c in curves:
            print( len( c[0] ), file = f )
            for x, y in zip( *c, strict = True ):
                print( digits( 7, x, y ), file = f )
    tmp.rename( out )
    print( *key, len( n.poles ), *( len( c[0] ) for c in curves ),
           f'{time.time()-t:.1f}s', flush = True )

class Table:
    """Curves from one of the files."""
    def __init__( self, key ):
        with ( outdir / f'{key[0]}_{key[1]}.txt' ).open() as f:
            awr, *n = f.readline().split()
            self.awr = float( awr )
            nj, npoles = map( int, n )
            self.g = np.array( f.readline().split(), float )
            rows = [ f.readline().split() for _ in range( npoles ) ]
            self.points = [
                np.array( [ f.readline().split() for _ in range( int( n ) ) ],
                          float ).reshape( -1, 2 ).T for n in f ]
        p = np.array( rows, float ).reshape( -1, 7 )
        self.p = p[:,0] - 1j*p[:,1]
        self.state, self.a = p[:,2], p[:,3:5]
        self.r = p[:,5] + 1j*p[:,6]
        self.square = np.zeros( npoles, complex )
        for j in range( nj ):
            q = self.state == j
            p, r = self.p[q], self.r[q]
            self.square[q] = r * np.sum( r.conj() / ( p.conj() - p[:,None] ),
                                         axis = 1 )

    def __call__( self, e, temperature ):
        """Absorption*sqrt(E), scattering, and each scattering length and its
        square."""
        at, at_abs = ( collect.average_energy( e, temperature, self.awr, x )
                       for x in ( True, False ) )
        sca = points.evaluate( self.points[1], at )
        t, u = ( collect.pole_terms( e, self.p, temperature, self.awr, x )
                 for x in ( True, False ) )
        absn = ( points.evaluate( self.points[0], at_abs )
                 + u.real @ self.a[:,0] + u.imag @ self.a[:,1] )
        q = self.state < 0
        sca = sca + t.real[:,q] @ self.r[q].real \
            + t.imag[:,q] @ self.r[q].imag
        b, square = [], []
        for j, g in enumerate( self.g ):
            q = self.state == j
            c, dc = ( curve( self.points[2+2*j:4+2*j], at, n )
                      for n in ( 0, 1 ) )
            both = broadened( e, self.awr, temperature, c, dc, self.p[q],
                              self.r[q], self.square[q] )
            b.append( both[0] )
            square.append( both[1] )
            sca = sca + 4*np.pi*g * square[-1]
        return absn, sca, np.array( b ), np.array( square )

def check( key ):
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    table = Table( key )
    limit = endfres.resolved_limit( key )
    e0k, *y0k = collect.reference_0k( key )
    res, where = np.zeros( ( 2, 3, 3 ) )
    poles = table.p[ table.p.real > 0 ]
    for t in ( 1.0, 20.0, 293.15, 1200.0 ):
        e = collect.make_grid( poles, t, table.awr )
        e = e[ e < EDGES[-1] ]
        if limit:
            e = e[ np.abs( np.log( e / limit ) ) > AROUND ]
        absn, sca, b = ( 0*e if y is None else
                         collect.broaden( e0k, y, e, t, table.awr, i > 0 )
                         for i, y in enumerate( y0k ) )
        a, s, bj = in_chunks( table, e, t )[:3]
        scale = np.maximum( sca, collect.SCA_FLOOR )
        err = np.abs( [ ( a - absn ) / ( absn + 0.01*scale*np.sqrt( e ) ),
                        ( s - sca ) / scale,
                        ( table.g @ bj - b ) / np.sqrt( scale / ( 4*np.pi ) )
                        if y0k[2] is not None else 0*e ] )
        if y0k[2] is not None and limit: # only smooth there
            err[2] = np.where( e < limit, err[2], 0.0 )
        for i, ( lo, hi ) in enumerate( itertools.pairwise( EDGES ) ):
            sel = np.flatnonzero( ( e >= lo ) & ( e < hi ) )
            if len( sel ):
                k = sel[ err[:,sel].argmax( axis = 1 ) ]
                v = err[ np.arange( 3 ), k ]
                better = v > res[i]
                res[i][better], where[i][better] = v[better], e[k][better]
    return key, res, where

def in_chunks( table, e, t ):
    parts = [ table( x, t ) for x in np.array_split( e, 1 + len( e ) // 3000 ) ]
    return [ np.concatenate( x, axis = -1 )
             for x in zip( *parts, strict = True ) ]

def show_check( keys ):
    with multiprocessing.Pool( 4 ) as pool:
        res = list( pool.imap_unordered( check, keys, chunksize = 1 ) )
    print( f'Largest errors of {len( res )} nuclides, at 1, 20, 293.15 and'
           ' 1200 K\n' )
    for i, ( lo, hi ) in enumerate( itertools.pairwise( EDGES ) ):
        target = LIMITS[i]
        for j, name in enumerate( ( 'absorption', 'scattering', 'b' ) ):
            v = np.array( [ r[1][i,j] for r in res ] )
            q = np.quantile( v, ( 0.5, 0.9, 1.0 ) )
            print( f'{lo:g}-{hi:g} eV'.ljust( 14 ), f'{name:10} median'
                   f' {q[0]:.4%}, 90% {q[1]:.4%}, largest {q[2]:.3%},'
                   f' above {target:.2%}: {np.sum( v > target )}' )
    print( '\nAbove the target, with error and energy (eV), and abundance:\n' )
    for i in range( 3 ):
        target = LIMITS[i]
        for j, name in enumerate( ( 'absorption', 'scattering', 'b' ) ):
            top = sorted( ( r for r in res if r[1][i,j] > target ),
                          key = lambda r : -r[1][i,j] )
            if top:
                print( f'{EDGES[i]:g}-{EDGES[i+1]:g} eV, {name}: ' + ', '.join(
                    f'{endfres.symbol( k[0] )}{k[1]} {v[i,j]:.3%} at'
                    f' {w[i,j]:.3g} ({abundances( k[0] ).get( k[1], 0 ):.2g})'
                    for k, v, w in top[:25] ) )

def main():
    outdir.mkdir( parents = True, exist_ok = True )
    keys = [ k for k in endfres.nuclides()
             if abundances( k[0] ).get( k[1] ) or '--all' in sys.argv ]
    keys.sort( key = lambda k : k != ( 92, 235 ) ) # first, as it takes longest
    if '--check' in sys.argv:
        show_check( [ k for k in keys
                      if ( outdir / f'{k[0]}_{k[1]}.txt' ).exists() ] )
        return
    with multiprocessing.Pool( 4, maxtasksperchild = 20 ) as pool:
        for _ in pool.imap_unordered( job, keys, chunksize = 1 ):
            pass

if __name__ == '__main__':
    main()
