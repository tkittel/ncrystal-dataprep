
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

"""Data collection: how many resonances are needed to describe each nuclide
to a given precision. Writes one JSON file per nuclide to the build/ folder.

For each nuclide, reference curves at 0 K (NJOY for the cross sections, the
resonance parameters for the coherent scattering length b) are Doppler
broadened numerically. They are described by a smooth background plus poles,
with the same coefficients at all temperatures. Poles are then dropped,
weakest first, as long as the errors stay within the targets.

Errors are relative to:

- absorption: itself plus 1% of the scattering cross section,
- scattering: itself, but at least SCA_FLOOR,
- b: the square root of scattering/(4 pi), and only below B_EMAX,

each either of the nuclide itself, or of the natural element divided by the
abundance of the nuclide (it can then be described less precisely if rare)."""

import itertools
import json
import multiprocessing
import sys
import time
import warnings

import endfres
import numpy as np
from numba import njit
from scipy.special import erf, wofz

EMIN = 1e-3 # eV
EMAX = 1000.0 # precision is judged below this
EFIT = 1100.0 # but described up to this
EPOLES = 1200.0 # with resonances up to this, to keep strong ones off the edge
EREF = 2000.0 # and the reference data goes up to this
EFLAT = 20.0 # below this, the tables of cross sections in ENDF are not used
# except for these strong absorbers: their absorption really falls slightly
# below 1/v (0.3% at 5 eV for He3, from the optical theorem).
KEEP_TABLES = ( ( 2, 3 ), ( 3, 6 ), ( 5, 10 ) )
AVERAGE_WIDTH = 0.25 # in log(E), of averages above endfres.LIMITS
B_EMAX = 100.0
SCA_FLOOR = 0.05 # barn, for relative errors at interference dips
EDGES = ( EMIN, 5.0, 20.0, 100.0, EMAX )
RANGES = tuple( itertools.pairwise( EDGES ) )
SMOOTH = 9.0 # as target: no resonances in the range, only the background (but
             # see MARGIN)
TARGETS = ( ( 0.001,)*4, ( 0.01,)*4, ( 0.05,)*4, ( 0.20,)*4,
            ( 0.001, 0.001, 0.05, 0.20 ), ( 0.01, 0.01, 0.20, 0.20 ),
            ( 0.01, 0.01, 0.01, SMOOTH ), ( 0.01, 0.01, 0.05, SMOOTH ),
            ( 0.05, 0.05, 0.20, SMOOTH ), ( 0.01, 0.01, SMOOTH, SMOOTH ),
            ( 0.01, SMOOTH, SMOOTH, SMOOTH ) )
# Resonances just above the last range with a target disturb it, so those up to
# this factor above it are included if needed.
MARGIN = 1.5
TFIT = ( 1.0, 50.0, 293.15 ) # temperatures used in fits and to judge errors
TCHECK = ( 0.1, 1.0, 5.0, 20.0, 50.0, 293.15, 600.0, 1200.0 )
NUMBERS_S, NUMBERS_OTHER = 10, 6 # per pole: with and without b

def doppler_width( e, temperature, awr ): # of the energy
    return np.sqrt( 4 * endfres.KBOLTZ * temperature * e / awr )

@njit( cache = True )
def _convolve( x, y, at, d, table ):
    # Piecewise linear y(x) convolved with exp(-(t/d)^2)/(d sqrt(pi)), exactly
    # for each piece. The erf is passed in as a table on [-6,6].
    res = np.empty( len( at ) )
    n = ( len( table ) - 1 ) / 12.0
    c = 0.5 / np.sqrt( np.pi )
    def erf_( u ):
        if u <= -6.0:
            return -1.0
        if u >= 6.0:
            return 1.0
        s = ( u + 6.0 ) * n
        i = min( int( s ), len( table ) - 2 )
        return table[i] + ( s - i ) * ( table[i+1] - table[i] )
    for k in range( len( at ) ):
        lo = max( np.searchsorted( x, at[k] - 6*d[k] ) - 1, 0 )
        hi = min( np.searchsorted( x, at[k] + 6*d[k] ) + 1, len( x ) - 1 )
        s = 0.0
        norm = 0.0
        u0 = ( x[lo] - at[k] ) / d[k]
        e0, g0 = erf_( u0 ), np.exp( -u0*u0 )
        for i in range( lo, hi ):
            u1 = ( x[i+1] - at[k] ) / d[k]
            e1, g1 = erf_( u1 ), np.exp( -u1*u1 )
            if u1 > u0:
                slope = ( y[i+1] - y[i] ) / ( u1 - u0 )
                w = 0.5*( e1 - e0 )
                s += ( y[i] - slope*u0 )*w + slope*( g0 - g1 )*c
                norm += w
            u0, e0, g0 = u1, e1, g1
        res[k] = s / norm if norm > 1e-3 else np.interp( at[k], x, y )
    return res

_erf_table = erf( np.linspace( -6, 6, 240001 ) )
def broaden( x, y, at, temperature, awr, scattering = False ):
    """The curve y at the energies x, averaged over the thermal motion of the
    atoms (free gas), at other energies: v is replaced by the relative speed v',
    with the weight v'*exp(-A*m*(v-v')^2/(2kT)). This is for the scattering
    length, and for absorption*sqrt(E), which is the rate of absorption. The
    average for scattering is over the collisions instead: their rate gives
    another factor v'. Relative to a constant, so the usual increase of the
    cross section at low energy is not included."""
    if np.iscomplexobj( y ):
        return ( broaden( x, y.real, at, temperature, awr, scattering )
                 + 1j*broaden( x, y.imag, at, temperature, awr, scattering ) )
    # Constant below the first energy
    x = np.concatenate( [ x[0]*np.linspace( 0.001, 0.999, 60 )**2, x ] )
    y = np.concatenate( [ np.full( 60, y[0] ), y ] )
    # In units of sqrt(eV) for speeds. What is added at negative speeds is for
    # the angles where the atom overtakes the neutron.
    v, d = np.sqrt( x ), np.sqrt( endfres.KBOLTZ * temperature / awr )
    y = y * v**2 if scattering else y * v
    y = np.concatenate( [ y[::-1] if scattering else -y[::-1], y ] )
    y = _convolve( np.concatenate( [ -v[::-1], v ] ), y, np.sqrt( at ),
                   np.full( len( at ), d ), _erf_table )
    return y / ( at + 0.5*d**2 ) if scattering else y / np.sqrt( at )

def endf_0k( key ):
    """Grid, and the curves absorption*sqrt(E) and scattering of ENDF at 0 K."""
    e = np.unique( np.concatenate( [
        endfres.njoy_grid( key, broadened = False, mt = 2 ),
        np.geomspace( 1e-5, EREF, 4000 ) ] ) )
    e = e[ ( e >= 1e-5 ) & ( e <= EREF ) ]
    bound = 1 + 1/endfres.mass_ratio( key )
    sca = endfres.njoy_xs( key, (2,), e, broadened = False ) * bound**2
    if key == ( 71, 176 ):
        # Error in ENDF/B-VIII.1: elastic 1.9182 instead of 19.182 b at 200 eV
        # (MT=1 minus MT=102 there, and the neighbouring points).
        bad = ( e > 140 ) & ( e < 300 )
        sca[bad] = np.interp( e[bad], [ 140, 200, 300 ],
                              np.array( [ 19.898, 19.182, 18.336 ] )
                              * bound**2 )
    absn = endfres.njoy_xs( key, endfres.MT_ABSORPTION, e, broadened = False )
    return e, absn * np.sqrt( e ), sca

def flat_tables( key, e, absn, sca ):
    """The curves of endf_0k, but with only resonances making them vary below
    EFLAT: the tables of cross sections, which ENDF adds to those from resonance
    parameters, are replaced by constant scattering and 1/v absorption there."""
    if key in KEEP_TABLES:
        return absn, sca
    if key == ( 38, 88 ): # without its background term, see endfres.py
        sca = endfres.evaluate( key, e )[1]
    ta, ts = endfres.tabulated( key, np.append( np.minimum( e, EFLAT ),
                                                EFLAT ) )
    return absn + ta[-1] - ta[:-1], sca + ts[-1] - ts[:-1]

def average_above( limit, e, y ):
    """The curve y, but its average in log(E) above the limit."""
    x = np.linspace( np.log( e[0] ), np.log( e[-1] ), 10000 )
    area = np.append( 0, np.cumsum( 0.5*( y[1:] + y[:-1] )
                                    * np.diff( np.log( e ) ) ) )
    step = x[1] - x[0]
    bins = np.append( x - 0.5*step, x[-1] + 0.5*step )
    y0 = np.diff( np.interp( bins, np.log( e ), area ) )
    width = np.diff( np.clip( bins, x[0], x[-1] ) )
    n = int( 5*AVERAGE_WIDTH/step )
    w = np.exp( -0.5*( np.arange( -n, n + 1 )*step/AVERAGE_WIDTH )**2 )
    mean = np.convolve( y0, w, 'same' ) / np.convolve( width, w, 'same' )
    return np.where( e > limit, np.interp( np.log( e ), x, mean ), y )

def reference_0k( key ):
    """Grid, and the curves absorption*sqrt(E), scattering and b at 0 K. The
    last is None if the resonance parameters can not be used."""
    f = endfres.workdir / 'collect' / f'ref_{key[0]}_{key[1]}.npz'
    if f.exists():
        with np.load( f ) as z:
            return z['e'], z['a'], z['s'], ( z['b'] if z['b'].size else None )
    e, absn, sca = endf_0k( key )
    absn, sca = flat_tables( key, e, absn, sca )
    if key in endfres.LIMITS:
        absn, sca = ( average_above( endfres.LIMITS[key], e, y )
                      for y in ( absn, sca ) )
    try:
        b = np.concatenate( [ endfres.evaluate( key, x )[0] for x in
                              np.array_split( e, 1 + len( e ) // 4000 ) ] )
    except ValueError:
        b = None
    f.parent.mkdir( exist_ok = True )
    tmp = f.with_suffix( f'.{multiprocessing.current_process().pid}.npz' )
    np.savez( tmp, e = e, a = absn, s = sca,
              b = np.zeros( 0 ) if b is None else b )
    tmp.rename( f )
    return e, absn, sca, b

def make_grid( poles, temperature, awr, last = EFIT ):
    """Energies where errors are judged: evenly in log(E), and around each
    resonance in units of its broadened width."""
    offs = np.array( [ 0, 0.3, 0.7, 1.3, 2.5, 6 ] )
    offs = np.concatenate( [ offs, -offs[1:] ] )
    e0 = poles.real
    w = np.hypot( 2*poles.imag, doppler_width( np.abs( e0 ), temperature,
                                               awr ) )
    near = e0 > 0
    e = np.concatenate( [ np.geomspace( EMIN, last, 600 ), EDGES[1:],
                          ( e0[near,None] + offs * w[near,None] ).ravel() ] )
    return np.unique( e[ ( e >= EMIN ) & ( e <= last ) ] )

def average_energy( e, temperature, awr, scattering = False ):
    """Where to evaluate smooth curves instead of averaging them: the square of
    the average relative speed, to first order in kT/A."""
    return e + ( 1 + scattering ) * endfres.KBOLTZ * temperature / awr

def pole_terms( e, poles, temperature, awr, scattering = False ):
    """1/(p-E) for all poles p, averaged as in broaden(). With v=sqrt(E) and
    s=sqrt(p) it is a sum of 1/(s-v) and 1/(s+v), and the average of each is
    given by the Faddeeva function."""
    d = np.sqrt( endfres.KBOLTZ * temperature / awr )
    v, s = np.sqrt( e )[:,None], np.sqrt( poles )
    minus, plus = ( 1j * np.sqrt( np.pi ) / d * wofz( ( x - s ) / d )
                    for x in ( v, -v ) )
    if scattering: # E'/(p-E') = p/(p-E') - 1
        return ( 0.5*s*( minus + plus ) - 1 ) / ( e[:,None] + 0.5*d**2 )
    return ( minus - plus ) / ( 2*v )

def smooth_terms( e, limit ):
    """The smooth background: powers of sqrt(E), tails of what is above the
    range, very broad bumps, and a soft step where the resolved resonances end
    (if they do). Also returns how many of the terms to try, simplest
    description first."""
    x = e / EMAX
    cols = [ np.ones( len( e ) ), np.sqrt( x ), x, x**2 ]
    tries = [ 1, 2, 4 ]
    stepped = EMIN < limit < EFIT
    if stepped:
        step = 0.5 + 0.5*np.tanh( np.log( e / limit ) / 0.05 )
        cols += [ step, step*np.sqrt( x ), step*x ]
        tries.append( len( cols ) )
    cols += [ x**1.5, x**2.5 ] + [ EMAX / ( c - e ) for c in ( 1300., 1800. ) ]
    tries.append( len( cols ) )
    bumps = []
    for c in ( 1000.0, 100.0, 10.0, 300.0, 30.0, 3.0, 1500.0 ):
        p = c / ( c - e - 0.35j*c )
        bumps += [ p.real, p.imag ]
    for lo, hi in ( ( 0, 6 ), ( 6, 14 ) ):
        cols += bumps[lo:hi]
        tries.append( len( cols ) )
    if stepped:
        cols += [ step*b for b in bumps[:2] + bumps[6:8] ]
        tries.append( len( cols ) )
    return np.column_stack( cols ), tries

def _solve( x, y, rcond = 1e-7 ):
    # Least squares, reducing to a small problem first to save memory.
    norm = np.linalg.norm( x, axis = 0 )
    norm[norm==0] = 1
    if len( x ) > 2*x.shape[1]:
        q = np.linalg.qr( np.column_stack( [ x / norm, y ] ), mode = 'r' )
        x, y = q[:,:-1], q[:,-1]
    else:
        x = x / norm
    return np.linalg.lstsq( x, y, rcond = rcond )[0] / norm

def summary( errs ):
    """Largest and typical (rms, evenly in log(E)) error in each range, for a
    list of ( energies, errors )."""
    res = []
    for lo, hi in RANGES:
        big, typ = 0.0, 0.0
        for e, r in errs:
            s = ( e >= lo ) & ( e <= hi )
            if s.sum() < 3:
                continue
            le = np.log( e[s] )
            big = max( big, np.abs( r[s] ).max() )
            typ = max( typ, np.sqrt( np.trapezoid( r[s]**2, le )
                                     / ( le[-1] - le[0] ) ) )
        res.append( ( float( big ), float( typ ) ) )
    return res

class Nuclide:

    last = EFIT # of the energies used in fits

    def __init__( self, key ):
        self.key = key
        self.e0k, *self.y0k = reference_0k( key )
        try:
            s = endfres.swave_poles( key )
            self.awr = endfres.channels( key )[1]
        except ValueError:
            s, self.awr = np.zeros( 0, complex ), endfres.mass_ratio( key )
        o = endfres.other_poles( key )
        self.limit = endfres.resolved_limit( key )
        p = np.concatenate( [ s, o ] )
        self.is_s = np.concatenate( [ np.ones( len( s ), bool ),
                                      np.zeros( len( o ), bool ) ] )
        # Resonances above the end of the resolved range are in the files for
        # their tails only, and are left to the background. Very broad ones
        # above EPOLES are included.
        use = ( p.imag < 0 ) & ( np.abs( p.real ) < EPOLES ) \
            & ( p.real <= ( self.limit or EPOLES ) )
        use |= ( -2*p.imag > 0.01*p.real ) & self.is_s & ( p.real > EPOLES ) \
            & ( p.real < min( 2*EPOLES, self.limit ) )
        self.poles, self.is_s = p[use], self.is_s[use]
        self.region = np.clip( np.searchsorted( EDGES, np.maximum(
            self.poles.real, EMIN ) ) - 1, 0, len( RANGES ) - 1 )
        # Which curves to describe, with index of quantity.
        self.parts = [ ( 0, np.real ), ( 1, np.real ) ]
        if self.y0k[2] is not None:
            self.parts += [ ( 2, np.real ), ( 2, np.imag ) ]
        ab = endfres.abundances( key[0] )
        self.abundance = ab.get( key[1], 0.0 )
        self.others = [ ( a, f ) for a, f in ab.items() if self.abundance
                        and a != key[1] and ( key[0], a )
                        in endfres.endf_files() ]
        self.fit_poles( { t : self.prepare( t ) for t in TFIT } )
        self.curves = { t : self.contributions( self.prepare( t ) )
                        for t in TFIT }

    def prepare( self, t ):
        """Grid, reference curves and what they are described with, at the
        temperature t (K)."""
        e = make_grid( self.poles, t, self.awr, self.last )
        ref = [ None if y is None else broaden( self.e0k, y, e, t, self.awr,
                                                i > 0 )
                for i, y in enumerate( self.y0k ) ]
        sqe = np.sqrt( e )
        def scales( absn, sca ):
            return [ absn + 0.01*sca*sqe, sca, np.sqrt( sca / (4*np.pi) ) ]
        sca = np.maximum( ref[1], SCA_FLOOR )
        natural = [ x * self.abundance for x in ( ref[0], sca ) ]
        for a, f in self.others:
            e0k, *y0k = reference_0k( ( self.key[0], a ) )
            for i in range( 2 ):
                natural[i] = natural[i] + f * broaden( e0k, y0k[i], e, t, a,
                                                       i > 0 )
        own = scales( ref[0], sca )
        if self.abundance:
            nat = [ np.maximum( x / self.abundance, y ) for x, y in
                    zip( scales( *natural ), own, strict = True ) ]
        else:
            nat = own
        # Where to judge: not at the end of the resolved resonances, where
        # ENDF itself has a step.
        ok = ( e <= EMAX ) & ( np.abs( np.log( e / ( self.limit or 1e9 ) ) )
                               > 0.25 )
        okb = ok & ( e < B_EMAX ) & ( ( e < self.limit ) | ( not self.limit ) )
        return {
            't' : t, 'e' : e, 'ref' : ref, 'scale' : ( own, nat ),
            'judge' : ( ok, ok, okb ),
            'smooth' : smooth_terms( e, self.limit )[0],
            'logw' : np.sqrt( np.gradient( np.log( e ) ) ) }

    def _terms( self, d, iq, rows ):
        # Matrix with the terms of all poles which quantity iq has, and which
        # pole each column belongs to.
        n = np.arange( len( self.poles ) )
        use = self.is_s if iq == 2 else n >= 0
        p = pole_terms( d['e'][rows], self.poles[use], d['t'], self.awr,
                        iq > 0 )
        return ( np.column_stack( [ p.real, p.imag ] ),
                 np.concatenate( [ n[use], n[use] ] ) )

    def b_fit_range( self ):
        return min( 1.2*B_EMAX, self.limit or 1e9 )

    def fit_poles( self, grids ):
        """Fit all poles and the background, at all of TFIT together."""
        self.coef, self.smooth_coef = [], []
        for iq, f in self.parts:
            xs, ys, idx = [], [], np.zeros( 0, int )
            for d in grids.values():
                # Not b above the end of the resolved resonances
                j = ( d['e'] < self.b_fit_range() if iq == 2 else d['e'] > 0 )
                w = 1 / d['scale'][0][iq][j]
                if self.limit: # the step can not be described
                    w[ np.abs( np.log( d['e'][j] / self.limit ) ) < 0.25 ] \
                        *= 0.1
                p, idx = self._terms( d, iq, j )
                xs.append( np.column_stack( [ p, d['smooth'][j] ] )
                           * w[:,None] )
                ys.append( f( d['ref'][iq] )[j] * w )
            del p
            x = np.concatenate( xs )
            del xs
            sol = _solve( x, np.concatenate( ys ) )
            self.coef.append( ( sol[:len( idx )], idx ) )
            self.smooth_coef.append( sol[len( idx ):] )

    def contributions( self, d, coef = None ):
        """Reference curves, weights and the contribution of each pole."""
        res = { 'e' : d['e'], 'parts' : [] }
        for ( iq, f ), ( c, idx ) in zip( self.parts, coef or self.coef,
                                          strict = True ):
            j = d['judge'][iq]
            v = np.zeros( ( j.sum(), len( self.poles ) ) )
            if len( idx ):
                p = self._terms( d, iq, j )[0] * c
                np.add.at( v.T, idx, p.T )
            res['parts'].append( {
                'e' : d['e'][j], 'ref' : f( d['ref'][iq] )[j], 'poles' : v,
                'scale' : [ s[iq][j] for s in d['scale'] ],
                'smooth' : d['smooth'][j], 'logw' : d['logw'][j] } )
        return res

    def importance( self, natural, temps ):
        """Largest size of each pole in units of the scales."""
        best = np.zeros( len( self.poles ) )
        for t in temps:
            for p in self.curves[t]['parts']:
                if not len( p['e'] ):
                    continue
                i = np.abs( p['e'][:,None] - self.poles.real ).argmin( 0 )
                k = np.arange( len( self.poles ) )
                best = np.maximum( best, np.abs( p['poles'][i,k] )
                                   / p['scale'][natural][i] )
        return best

    def background( self, keep, nsmooth, natural, targets, kind, temps ):
        """Coefficients of the background for the given poles, and what is
        left to describe for each curve."""
        # What does not depend on keep is cached.
        ck = ( nsmooth, natural, targets, kind, temps )
        if getattr( self, '_ck', None ) != ck:
            self._ck, self._cache = ck, []
            for ic in range( len( self.parts ) ):
                xs, ws = [], []
                for t in temps:
                    p = self.curves[t]['parts'][ic]
                    w = 1 / ( p['scale'][natural] * np.asarray( targets )[
                        np.clip( np.searchsorted( EDGES, p['e'] ) - 1,
                                 0, 3 ) ] )
                    if kind or max( targets ) >= SMOOTH:
                        w = w * p['logw']
                    xs.append( p['smooth'][:,:nsmooth] * w[:,None] )
                    ws.append( w )
                x = np.concatenate( xs )
                norm = np.linalg.norm( x, axis = 0 )
                norm[norm==0] = 1
                inv = np.linalg.pinv( x / norm, rcond = 1e-7 )
                self._cache.append( ( inv / norm[:,None],
                                      np.concatenate( ws ) ) )
        k = keep.astype( float )
        res = []
        for ic, ( inv, w ) in enumerate( self._cache ):
            r = [ self.curves[t]['parts'][ic] for t in temps ]
            r = [ p['ref'] - p['poles'] @ k for p in r ]
            res.append( ( inv @ ( np.concatenate( r ) * w ), r ) )
        return res

    def errors( self, background, natural, temps ):
        errs = []
        for ic, ( c, rest ) in enumerate( background ):
            for t, r in zip( temps, rest, strict = True ):
                p = self.curves[t]['parts'][ic]
                errs.append( ( p['e'], ( r - p['smooth'][:,:len( c )] @ c )
                               / p['scale'][natural] ) )
        return summary( errs )

    def constants( self, natural ):
        """Errors of what NCrystal has: 1/v absorption and constant scattering
        and b, right at 2200 m/s."""
        return summary( [
            ( p['e'], ( np.interp( endfres.E_THERMAL, p['e'], p['ref'] )
                        - p['ref'] ) / p['scale'][natural] )
            for t in TFIT for p in self.curves[t]['parts'] ] )

    def smallest( self, targets, kind, natural, temps ):
        """Simplest description within the targets. The ranges are treated
        one after the other. kind: 0 for the largest, 1 for the typical error.
        If a target can not be reached with all poles, the limit is 5% above
        what they give."""
        order = np.argsort( self.importance( natural, temps ) )
        nall = smooth_terms( np.ones( 1 ), self.limit )[1][-1]
        def errs( keep, nsmooth ):
            bg = self.background( keep, nsmooth, natural, targets, kind,
                                  temps )
            return self.errors( bg, natural, temps )
        top = max( r[1] for r, t in zip( RANGES, targets, strict = True )
                   if t < SMOOTH )
        keep = self.poles.real < MARGIN * top
        limits = [ max( t, 1.05*x[kind] ) for t, x in
                   zip( targets, errs( keep, nall ), strict = True ) ]
        def fine( keep, nsmooth ):
            return all( t >= SMOOTH or x[kind] <= m for t, x, m in
                        zip( targets, errs( keep, nsmooth ), limits,
                             strict = True ) )
        for ir in range( len( RANGES ) ):
            idx = order[ self.region[order] == ir ]
            idx = idx[ keep[idx] ]
            lo, hi = 0, len( idx ) # number dropped: lo is fine
            while lo < hi:
                mid = ( lo + hi + 1 ) // 2
                k = keep.copy()
                k[idx[:mid]] = False
                if fine( k, nall ):
                    lo = mid
                else:
                    hi = mid - 1
            keep[idx[:lo]] = False
        nsmooth = next( n for n in smooth_terms( np.ones( 1 ), self.limit )[1]
                        if n == nall or fine( keep, n ) )
        return keep, nsmooth, errs( keep, nsmooth )

    def step( self ):
        """Average scattering and absorption just above the end of the
        resolved resonances, relative to just below."""
        if not EMIN < self.limit < 0.7*EREF:
            return None
        res = []
        for y in ( self.y0k[1], self.y0k[0] ):
            av = []
            for lo, hi in ( ( 0.6, 1.0 ), ( 1.0, 1.4 ) ):
                e = self.e0k
                s = ( e > lo*self.limit ) & ( e < hi*self.limit )
                av.append( np.trapezoid( y[s], e[s] ) / np.ptp( e[s] ) )
            res.append( float( av[1] / av[0] ) if av[0] else None )
        return res

    def check_temperatures( self, out ):
        """Errors with all poles by temperature, also with every number
        rounded to 4 bytes."""
        full = np.ones( len( self.poles ), bool )
        nall = smooth_terms( np.ones( 1 ), self.limit )[1][-1]
        bg = [ c for c, _ in self.background( full, nall, 0, ( 0.01, )*4, 0,
                                              TFIT ) ]
        def single( x ):
            return x.astype( np.complex64 if np.iscomplexobj( x )
                             else np.float32 )
        out['full'], out['rounded'] = {}, {}
        poles, saved = self.poles, self.curves
        for t in TCHECK:
            for what, cut in ( ( 'full', np.copy ), ( 'rounded', single ) ):
                self.poles = cut( poles ).astype( complex )
                coef = [ ( cut( c ), i ) for c, i in self.coef ]
                if what == 'full':
                    d = self.prepare( t )
                self.curves = { t : self.contributions( d, coef ) }
                left = [ ( cut( c ), [ p['ref'] - p['poles'] @ full ] ) for
                         c, p in zip( bg, self.curves[t]['parts'],
                                      strict = True ) ]
                out[what][t] = self.errors( left, 0, ( t, ) )
        self.poles, self.curves = poles, saved

    def run( self ):
        out = { 'key' : self.key, 'abundance' : self.abundance,
                'resolved_limit' : self.limit, 'step' : self.step(),
                'has_b' : self.y0k[2] is not None,
                'poles_available' : np.bincount( self.region,
                                                 minlength = 4 ).tolist(),
                'constants' : [ self.constants( n ) for n in ( 0, 1 ) ] }
        self.check_temperatures( out )
        out['needed'] = []
        with_b = self.is_s & ( self.poles.real < 1.2*B_EMAX ) \
            if out['has_b'] else np.zeros( len( self.poles ), bool )
        per = np.where( with_b, NUMBERS_S, NUMBERS_OTHER )
        for natural in ( 0, 1 ):
            if natural and not self.abundance:
                continue
            for kind in ( 0, 1 ):
                for targets in TARGETS:
                    for temps in ( TFIT, TFIT[-1:] ):
                        if temps != TFIT and targets[0] != 0.01:
                            continue
                        keep, ns, errs = self.smallest( targets, kind,
                                                        natural, temps )
                        n = int( per[keep].sum() + ns*len( self.parts ) )
                        if ns == 1 and not keep.any():
                            n = 0 # constants are enough
                        out['needed'].append( {
                            'natural' : natural, 'targets' : targets,
                            'kind' : ( 'largest', 'typical' )[kind],
                            'tmin' : temps[0], 'errors' : errs,
                            'poles' : np.bincount( self.region[keep],
                                                   minlength = 4 ).tolist(),
                            'smooth' : ns, 'numbers' : n } )
        return out

def path_of( key ):
    return endfres.workdir / 'collect' / f'{key[0]}_{key[1]}.json'

def process( key ):
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    f = path_of( key )
    if f.exists():
        return
    t = time.time()
    try:
        out = Nuclide( key ).run()
    except Exception as e: # report and go on with the others
        print( *key, 'FAILED', repr( e ), flush = True )
        return
    f.write_text( json.dumps( out ) )
    print( *key, sum( out['poles_available'] ), f'{time.time()-t:.1f}s',
           flush = True )

def main():
    path_of( ( 0, 0 ) ).parent.mkdir( parents = True, exist_ok = True )
    keys = [ tuple( int( x ) for x in a.split( '_' ) ) for a in sys.argv[1:] ]
    with multiprocessing.Pool() as pool:
        pool.map( process, keys or endfres.nuclides(), chunksize = 1 )

if __name__ == '__main__':
    main()
