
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

"""Ways to make incoherent scattering of natural elements agree with NCrystal's
value at 2200 m/s, and what they do to strong resonances.

- factor: a factor at all energies if it has to decrease, a constant added if
  it has to increase.
- limited: the same, but the factor is only used where incoherent scattering is
  below its value at 2200 m/s. Above, at most twice the change at 2200 m/s is
  subtracted.
- shifts: constants are added to the scattering lengths of the spin states and
  isotopes instead: b_i(E) -> b_i(E)+x*(Re(b_i)-Re(b)), with the values of b_i
  and their average b at 2200 m/s. This does not change b(E), can not give
  anything negative, and x can be found so that the incoherent cross section is
  right at 2200 m/s. If a small x is not enough (one isotope without spin, or
  almost the same b_i), a constant cross section is added for the rest.

For comparison ("none"), only the average b is shifted to NCrystal's value,
which is part of all of them.

Shown are the largest changes of all scattering at the strong resonances (where
it is above three times its value at 2200 m/s) below 1 keV, at 293 K."""

import multiprocessing
import warnings

import endfres
import NCrystal as nc
import numpy as np
from amplitude_format import Amplitude

LIMIT, TEMPERATURE = 1000.0, 293.15
XMAX = 3.0

def check( z ):
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    parts = []
    for a, w in endfres.abundances( z ).items():
        if w < 2e-3:
            continue
        limit = min( LIMIT, endfres.resolved_limit( ( z, a ) ) or LIMIT )
        try:
            channels, awr = endfres.channels( ( z, a ) )
        except ValueError:
            return None
        if limit < 1.0:
            return None
        parts += [ ( w * c['g'], Amplitude( c, awr, limit ) )
                   for c in channels ]
    ref = nc.atomDB( z )
    weights = np.array( [ w for w, _ in parts ] )
    weights /= weights.sum()
    end = min( p.limit for _, p in parts )
    e = np.unique( np.concatenate( [ [ endfres.E_THERMAL ] ] + [
        p.p.real for _, p in parts ] ) )
    e = e[ ( e < end ) & ( e > 0 ) ]
    b, square = np.array( [ p( e, TEMPERATURE ) for _, p in parts ]
                          ).swapaxes( 0, 1 )
    square = square.real
    ith = np.searchsorted( e, endfres.E_THERMAL )
    mean = weights @ b
    shift = ref.coherentScatLenFM() / 10 - mean[ith].real
    coherent = 4*np.pi * np.abs( mean + shift )**2
    total = 4*np.pi * weights @ square
    incoherent = total - 4*np.pi * np.abs( mean )**2
    now, want = incoherent[ith], ref.incoherentXS()
    if want > now or now < 1e-4: # as for no incoherent scattering
        factor = limited = incoherent + want - now
    else:
        factor = incoherent * want / now
        u = np.maximum( incoherent / now, 1e-9 )
        limited = incoherent + ( want - now ) * np.where( u < 1, u, 2 - 1/u )
    # 4*pi*sum(weights*(2*x*d*Re(b)+x^2*d^2)) = want-now
    d = b[:,ith].real - mean[ith].real
    c2 = 4*np.pi * weights @ d**2
    c1 = 8*np.pi * weights @ ( d * b[:,ith].real )
    x = 0.0
    if c2 > 1e-9:
        disc = c1**2 + 4*c2*( want - now )
        x = ( -c1 + np.sqrt( max( disc, 0.0 ) ) ) / ( 2*c2 )
        x = min( x, XMAX )
    shifts = incoherent + 4*np.pi * ( weights * ( x*d ) ) @ (
        2*b.real ) + x**2 * c2
    left = want - shifts[ith]
    shifts = shifts + max( 0.0, left )
    strong = total > 3*total[ith]
    res = []
    for y in ( factor, limited, shifts, incoherent ):
        r = ( coherent + y ) / total - 1
        r = np.where( strong, r, 0.0 )
        i = np.argmax( np.abs( r ) )
        res += [ r[i], e[i], total[i], total[i] * ( 1 + r[i] ) ]
    return endfres.symbol( z ), now, want, x, left, res, strong.any()

def main():
    with multiprocessing.Pool() as pool:
        res = [ r for r in pool.imap( check, [
            z for z in range( 1, 93 ) if endfres.abundances( z ) ],
                                      chunksize = 1 ) if r ]
    print( f'{len( res )} elements with resonance parameters, of which'
           f' {sum( r[6] for r in res )} with strong resonances\n' )
    names = ( 'factor', 'limited', 'shifts', 'none' )
    for i, name in enumerate( names ):
        v = np.array( [ abs( r[5][4*i] ) for r in res if r[6] ] )
        print( f'{name:8} median {np.median( v ):.2%}, largest {v.max():.1%},'
               f' above 1%: {np.sum( v > 0.01 )}, above 10%:'
               f' {np.sum( v > 0.1 )}' )
    v = [ r for r in res if abs( r[4] ) > 0.01 ]
    print( '\nNot reached with shifts alone (missing barn): ' + ', '.join(
        f'{r[0]} {r[4]:.2g}' for r in v ) )
    print( '\nElements with changes above 2%: incoherent cross section at 2200'
           ' m/s\n(calculated, NCrystal), x, and for each rule the energy (eV)'
           ' and all scattering\nthere, calculated -> adjusted (barn)\n' )
    for r in sorted( res, key = lambda r : -max( abs( r[5][4*i] )
                                                 for i in range( 3 ) ) ):
        if max( abs( r[5][4*i] ) for i in range( 3 ) ) < 0.02:
            break
        print( f'{r[0]:3}{r[1]:7.3g}{r[2]:7.3g}{r[3]:6.2f} ' + ' '.join(
            f'{r[5][4*i+1]:7.3g}: {r[5][4*i+2]:.4g}->{r[5][4*i+3]:.4g}'.ljust(
                26 ) for i in range( 3 ) ) )

if __name__ == '__main__':
    main()
