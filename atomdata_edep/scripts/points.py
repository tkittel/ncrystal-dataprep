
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

"""Smooth curves given by a few points, with as many points as needed.

A curve is a cubic spline in sqrt(E), i.e. in the velocity of the neutron: at
low energy, scattering lengths and absorption*sqrt(E) are power series in it.
The third derivative does not change at the second point and at the last but
one ("not-a-knot"). So four points give a single cubic, and less than four
points a polynomial of lower degree, i.e. a constant if there is only one. No
points mean zero.

Such curves are a cubic, plus one term for each other inner point. So adding a
point is adding a column to a linear least squares problem, where the strengths
of resonances can be other columns. The best place for a point is found by
trying all."""

import numpy as np
from scipy.interpolate import CubicSpline

NMAX = 30 # points

def places( last, limit = 0.0 ):
    """Energies where points can be, apart from zero and the last energy: 12 per
    factor of 10, twice as many at high energy, and more around the limit."""
    e = last * 10.0**( -np.arange( 1, 145 ) / 24 )[::-1]
    e = np.concatenate( [ e[ e < 0.1*last ][::2], e[ e >= 0.1*last ] ] )
    if e[0] < limit < last:
        near = limit * np.exp( np.linspace( -0.3, 0.3, 25 ) )
        e = np.append( e[ np.abs( np.log( e/limit ) ) > 0.32 ],
                       near[ near < last/1.02 ] )
    return np.sort( e )

def evaluate( points, e, derivative = 0 ):
    """Values at the energies e, of the curve given by energies and values.
    Above the last point, it continues as a straight line."""
    p, y = points
    if len( p ) < 2:
        return np.full( len( e ), y[0] if len( p ) and not derivative else 0.0 )
    x, last = np.sqrt( e ), np.sqrt( p[-1] )
    f = CubicSpline( np.sqrt( p ), y ) # does the right thing below four points
    inside = np.minimum( x, last )
    if derivative:
        return f( inside, 1 ) * 0.5 / x
    return f( inside ) + ( x - inside ) * f( inside, 1 )

def _columns( t, g ):
    # A cubic, and for each g the function where the third derivative changes
    # there. It is zero at one side (it could be either).
    t = t[:,None]
    f = np.where( g < 0.5, 1 - t/g, ( t - g )/( 1 - g ) )
    return np.column_stack( [ t**np.arange( 4 ), np.maximum( f, 0 )**3 ] )

class Fit:
    """Fits of y(e), with weights w (one divided by the tolerances). The fits
    (but not the errors which are returned) use them times the stress."""

    def __init__( self, e, y, w, last, limit = 0.0, poles = None,
                  stress = 1.0 ):
        self.e, self.y, self.w, self.last = e, y, w, last
        self.g = np.sqrt( places( last, limit ) / last )
        self.f = _columns( np.sqrt( e / last ), self.g )
        self.poles = np.zeros( ( len( e ), 0 ) ) if poles is None else poles
        n = self.poles.shape[1]
        w = w * stress
        self.norm = np.linalg.norm( self.poles * w[:,None], axis = 0 )
        self.norm[self.norm==0] = 1
        m = np.column_stack( [ self.poles / self.norm, self.f, y ] )
        r = np.linalg.qr( m * w[:,None], mode = 'r' )
        # Without what the poles can describe
        self.u, self.s, self.vt = np.linalg.svd( r[:,:n], full_matrices=False )
        keep = self.s > 1e-7 * self.s.max( initial = 0 )
        self.u, self.s, self.vt = self.u[:,keep], self.s[keep], self.vt[keep]
        self.r = r[:,n:]
        r = np.linalg.qr( self.r - self.u @ ( self.u.T @ self.r ), mode = 'r' )
        self.m, self.t = r[:,:-1], r[:,-1]

    def _gains( self, used ):
        # Reduction of the sum of squares by each possible new column
        q, _ = np.linalg.qr( self.m[:,used] )
        rest = self.m - q @ ( q.T @ self.m )
        rest -= q @ ( q.T @ rest )
        d = self.t - q @ ( q.T @ self.t )
        norm = np.sum( rest**2, axis = 0 )
        ok = norm > 1e-16*np.sum( self.m**2, axis = 0 )
        ok[used] = False
        return np.where( ok, ( rest.T @ d )**2/np.where( ok, norm, 1 ), -1 )

    def _better( self, used ):
        # Move the points one by one, as long as it helps
        for _ in range( 3*len( used ) ):
            q, r = np.linalg.qr( self.m[:,used] )
            inverse = np.linalg.inv( r )
            loss = ( inverse @ ( q.T @ self.t ) )**2
            loss /= np.sum( inverse**2, axis = 1 )
            moved = False
            for i in 4 + np.argsort( loss[4:] )[:3]:
                others = [ *used[:i], *used[i+1:] ]
                gains = self._gains( others )
                best = int( np.argmax( gains ) )
                if best != used[i] and gains[best] > 1.02*loss[i]:
                    used, moved = [ *others, best ], True
                    break
            if not moved:
                break
        return used

    def sequence( self ):
        """Columns used, for 1, 2, 3, ... points"""
        used = []
        while len( used ) < NMAX:
            if len( used ) < 4:
                used = [ *used, len( used ) ]
            else:
                gains = self._gains( used )
                if not gains.max() > 0:
                    return
                used = self._better( [ *used, int( np.argmax( gains ) ) ] )
            yield used

    def solve( self, used ):
        """Points, strengths of the poles, and errors in units of the
        tolerances"""
        v = np.linalg.lstsq( self.m[:,used], self.t, rcond = 1e-13 )[0]
        c = self.vt.T @ ( ( self.u.T @ ( self.r[:,-1]
                                         - self.r[:,used] @ v ) ) / self.s )
        c /= self.norm
        # Points, where the second and the last but one can be anywhere between
        # their neighbours
        n = len( used )
        if n <= 4:
            t = np.linspace( 0, 1, n )
        else:
            g = np.sort( self.g[ np.array( used[4:] ) - 4 ] )
            t = np.array( [ 0, 0.5*g[0], *g, 0.5 + 0.5*g[-1], 1 ] )
        points = t**2 * self.last, _columns( t, self.g )[:,used] @ v
        return points, c, ( self.y - self.poles @ c
                            - evaluate( points, self.e ) ) * self.w

    def best( self, judge, margin = 1.1 ):
        """The solution with the lowest number of points which is within the
        tolerances (at the energies to judge), or not worse than the best one
        times a margin."""
        res = []
        for used in self.sequence():
            res.append( self.solve( used ) )
            worst = np.abs( res[-1][2][judge] ).max( initial = 0 )
            if worst <= 1:
                return res[-1]
        worst = np.array( [ np.abs( r[2][judge] ).max() for r in res ] )
        return res[ int( np.argmax( worst <= margin*worst.min() ) ) ]
