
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
"""Check the curves of prototype/tables.cc against a direct sum over all
resonances in the files written by export_amplitudes.py, for all natural
elements at 1, 20, 293.15 and 1200 K, below 1 keV: the fast sums, the cubics
between the energies of the tables, and the direct sums of curves.cc.

Usage: check_prototype.py <path to compiled prototype/dump_curves>

Errors of b are relative to the square root of scattering/4pi, those of all
kinds of scattering to all scattering, and those of absorption to itself plus 1%
of scattering. Slopes are compared with differences of values nearby. The cubics
should be within 0.005% below 5 eV, 0.05% from 5 to 20 eV and 0.5% above, which
is half of the limits for everything together."""

import collections
import itertools
import multiprocessing
import subprocess
import sys

import collect
import endfres
import NCrystal as nc
import numpy as np
from endfres import abundances
from export_amplitudes import EDGES, Table

XMAX, EMAX = 3.0, 1000.0
KEYS = ( 'abs', 're', 'im', 'coh', 'inc', 'rest', 'tot' )
WHAT = ( 'fast sums', 'tables', 'direct sums' )
TEMPERATURES = ( 1.0, 20.0, 293.15, 1200.0 )
REST_FADE = ( 14.0, 20.0 ) # as in curves.hh

def change( x, value, diff ):
    u = np.maximum( x / value, 1e-30 )
    return x + diff * np.where( u < 1, u, 2 - 1/u )

def level_absorption( table, e ):
    """Absorption*sqrt(E) of one nuclide from each of its levels up to 1 keV."""
    t = collect.pole_terms( e, table.p, 293.15, table.awr )
    return t.imag * table.a[:,1] * ( table.p.real < 1000 )

def shared( value, total, levels ):
    """What is missing in absorption*sqrt(E) at 2200 m/s is shared between the
    levels which provide it, and what is not from levels. Each is changed by a
    factor 1+f*(what it provides), but not below 0. Returns the relative change
    of each level, followed by the change of what is not from levels."""
    c = np.maximum( 0.0, levels )
    c = np.append( c, max( 0.0, total - c.sum() ) )
    change = np.zeros( len( c ) )
    use, missing = c > 0, value - total
    while use.any():
        change[use] = missing * c[use] / ( c[use] @ c[use] )
        gone = use & ( change < -1 )
        if not gone.any():
            break
        change[gone] = -1
        missing += c[gone].sum()
        use &= ~gone
    change[-1] *= c[-1]
    return change

class Element:
    """Natural mixture of isotopes, or a single one, which agrees with NCrystal
    at 2200 m/s."""

    def __init__( self, z, a = 0 ):
        ab = { a : 1.0 } if a else abundances( z )
        norm = sum( ab.values() )
        self.parts = [ ( w / norm, Table( ( z, a ) ) ) for a, w in ab.items() ]
        d = nc.atomDB( z, a ) if a else nc.atomDB( z )
        self.b, self.inc = d.coherentScatLenFM() / 10, d.incoherentXS()
        self.absn = d.captureXS()
        self.shift = [ np.zeros( len( t.g ) ) for _, t in self.parts ]
        self.dinc = ( 1.0, 0.0 )
        self.add = self.absadd = self.scatref = 0.0
        e = np.array( [ endfres.E_THERMAL ] )
        self.adjust_absorption( e )
        raw = self.raw( e, 293.15 )
        mean = raw['mean'][0].real
        d = [ x[0].real - mean for x in raw['b'] ]
        self.shift = [ np.full( len( t.g ), self.b - mean )
                       for _, t in self.parts ]
        raw = self.raw( e, 293.15 )
        v = self.adjust( e, raw )
        var = 4*np.pi * sum( w * t.g @ x**2 for ( w, t ), x in
                             zip( self.parts, d, strict = True ) )
        x = 0.0
        if var > 1e-9:
            miss = self.inc - v['inc'][0] - v['rest'][0]
            x = min( np.sqrt( max( 0.0, 1 + miss / var ) ) - 1, XMAX )
        self.shift = [ self.b - mean + x*y for y in d ]
        raw = self.raw( e, 293.15 )
        v = self.adjust( e, raw )
        miss = self.inc - v['inc'][0] - v['rest'][0]
        if miss > 0:
            self.add = miss
        elif v['inc'][0] > 1e-9:
            self.dinc = ( v['inc'][0], max( miss, -v['inc'][0] ) )
        self.adjust( e, raw )
        self.scatref = self.scat[0]

    def adjust_absorption( self, e ):
        total = self.raw( e, 293.15 )['abs'][0]
        c = [ w * level_absorption( t, e )[0] for w, t in self.parts ]
        change = shared( self.absn * e[0]**0.5, total, np.concatenate( c ) )
        self.absadd = change[-1]
        n = np.cumsum( [ len( x ) for x in c ] )
        for ( _, t ), x in zip( self.parts, np.split( change[:-1], n[:-1] ),
                                strict = True ):
            t.a[:,1] *= 1 + x

    def raw( self, e, temperature ):
        r = collections.defaultdict( float )
        r['b'] = []
        for ( w, t ), s in zip( self.parts, self.shift, strict = True ):
            absn, sca, b, square = t( e, temperature )
            b = b.reshape( -1, len( e ) ).T
            square = square.reshape( -1, len( e ) ).T
            r['abs'] += w * absn
            r['sca'] += w * ( sca + 4*np.pi * ( s * ( 2*b.real + s ) ) @ t.g )
            r['f2'] += w * ( t.awr / ( t.awr + 1 ) )**2
            r['square'] += w * 4*np.pi * square @ t.g
            r['other'] += w * ( sca - 4*np.pi * square @ t.g )
            r['mean'] = r['mean'] + w * b @ t.g
            r['b'].append( b )
        r['abs'] += self.absadd
        return r

    def adjust( self, e, raw ):
        v = { 'abs' : np.maximum( 0.0, raw['abs'] ) }
        v['re'] = raw['mean'].real + sum(
            w * t.g @ s for ( w, t ), s in
            zip( self.parts, self.shift, strict = True ) )
        rest = np.maximum( 0.0, raw['square'] - 4*np.pi*sum(
            w * ( np.abs( b )**2 @ t.g ) for ( w, t ), b in
            zip( self.parts, raw['b'], strict = True ) ) )
        x = np.interp( e, REST_FADE, ( 0, 1 ) )
        v['rest'] = rest * ( 1 - x*x*( 3 - 2*x ) )
        # From the spread of the scattering lengths, and what is not in them
        spread = sum( w * 4*np.pi * ( np.abs( b + s )**2 @ t.g )
                      for ( w, t ), b, s in zip( self.parts, raw['b'],
                                                 self.shift, strict = True ) )
        spread = spread - 4*np.pi*( v['re']**2 + raw['mean'].imag**2 )
        inc = np.maximum( 0.0, spread + raw['other'] + rest - v['rest'] )
        v['inc'] = change( inc, *self.dinc ) + self.add
        # The imaginary part is from absorption, and scattering above its value
        # at 2200 m/s. What is missing is added to all scattering lengths, which
        # does not change their spread
        self.scat = raw['sca'] + v['inc'] - inc
        v['im'] = endfres.OPTICAL * ( v['abs'] + np.sqrt( e ) * raw['f2']
                  * np.maximum( 0.0, self.scat - self.scatref ) )
        v['coh'] = 4*np.pi * ( v['re']**2 + v['im']**2 )
        v['tot'] = v['coh'] + v['inc'] + v['rest']
        return v

    def __call__( self, e, temperature ):
        return self.adjust( e, self.raw( e, temperature ) )

def check( z ):
    el = Element( z )
    rng = np.random.default_rng( z )
    poles = np.concatenate( [ t.p.real for _, t in el.parts ] )
    poles = poles[ ( poles > 0 ) & ( poles < EMAX ) ]
    if len( poles ) > 300:
        poles = rng.choice( poles, 300, replace = False )
    e = np.concatenate( [ np.geomspace( 1.01e-3, 0.99*EMAX, 200 ), poles,
                          poles * ( 1 + rng.normal( 0, 0.01, len( poles ) ) )
                        ] )
    e = np.sort( e[ e < 0.999*EMAX ] )
    res = np.zeros( ( len( WHAT ), len( KEYS ) + 1, len( EDGES ) - 1 ) )
    share, times = [], []
    for t in TEMPERATURES:
        width = collect.doppler_width( e, t, el.parts[0][1].awr )
        h = 1e-3 * width
        x = np.concatenate( [ e, e - h, e + h ] )
        text = ' '.join( map( str, (
            z, el.b, el.inc, el.absn, t, EMAX, len( x ), *x ) ) )
        p = subprocess.run( [ sys.argv[1] ], text = True, check = True,
                            capture_output = True, input = text )
        times.append( [ float( y ) for y in p.stderr.split()[2:] ] )
        out = np.array( p.stdout.split(), float )
        out = out.reshape( 3, len( e ), len( WHAT ), -1 )
        ref = el( e, t )
        scales = dict.fromkeys( KEYS, ref['tot'] )
        scales['re'] = scales['im'] = np.sqrt( ref['tot'] / ( 4*np.pi ) )
        scales['abs'] = np.abs( ref['abs'] ) + 0.01*ref['tot']*np.sqrt( e )
        band = np.searchsorted( EDGES, e, side = 'right' ) - 1
        for m, i in itertools.product( range( len( WHAT ) ),
                                       range( len( KEYS ) ) ):
            k, y = KEYS[i], out[:,:,m,2*i]
            diff = ( y[2] - y[1] ) / ( 2*h )
            for j, err in ( ( i, y[0] - ref[k] ),
                            ( -1, ( out[0,:,m,2*i+1] - diff ) * width ) ):
                np.maximum.at( res[m,j], band, np.abs( err ) / scales[k] )
        low = e < 5
        share.append( np.max( ref['rest'][low] / ref['tot'][low] ) )
    return endfres.symbol( z ), res, share, times

def load_times():
    keys = [ ( z, a ) for z in range( 1, 93 ) for a in abundances( z ) ]
    text = '\n'.join( f'{z} {a}' for z, a in keys )
    passes = [ subprocess.run( [ sys.argv[1], 'load' ], text = True,
                               check = True, capture_output = True,
                               input = text ).stdout.split()
               for _ in range( 5 ) ]
    t = np.min( np.array( passes, float ), axis = 0 )
    last = keys[ t.argmax() ]
    print( '\nReading the data of a nuclide, with products of resonances (ms):'
           f'\nmedian {np.median( t ):.2g}, 90% {np.quantile( t, 0.9 ):.2g},'
           f' largest {t.max():.2g} ({endfres.symbol( last[0] )}{last[1]}), all'
           f' {len( t )} together {t.sum():.2g}' )

def main():
    zs = [ z for z in range( 1, 93 ) if abundances( z ) ]
    with multiprocessing.Pool() as pool:
        res = pool.map( check, zs, chunksize = 1 )
    names = [ f'{a:g}-{b:g} eV' for a, b in itertools.pairwise( EDGES ) ]
    print( f'Largest errors of {len( res )} elements, and for which' )
    errs = np.array( [ r[1] for r in res ] )
    for m, what in enumerate( WHAT ):
        print( f'\n{what:11}' + ''.join( f'{n:>16}   ' for n in names ) )
        for i, k in enumerate( ( *KEYS, 'slopes' ) ):
            n = errs[:,m,i].argmax( axis = 0 )
            print( f'{k:8}' + ''.join(
                f'{errs[q,m,i,j]:12.1e} ({res[q][0]:2}) ' for j, q in
                enumerate( n ) ) )
    print( '\nLargest share of scattering below 5 eV which is not elastic for'
           ' any momentum\ntransfer (at 1, 20, 293.15, 1200 K), where above 1%'
           ' at 293.15 K:\n' )
    for name, _, share, _ in res:
        if share[2] > 0.01:
            print( f'{name:3}' + ''.join( f'{s:7.1%}' for s in share ) )
    print( '\nTables: number of energies, and time to make them (ms), for'
           ' median / 90% /\nlargest element. All processors are busy, so times'
           ' are too long.\n' )
    times = np.array( [ r[3] for r in res ] )
    for t, x in zip( TEMPERATURES, times.swapaxes( 0, 1 ), strict = True ):
        q = np.quantile( x, ( 0.5, 0.9, 1 ), axis = 0 ).T
        print( f'{t:7g} K  ' + '   '.join(
            ' / '.join( f'{v:.3g}' for v in y ) for y in q ) )
    load_times()

if __name__ == '__main__':
    main()
