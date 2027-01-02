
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

"""Print reference values for the test of the curves in NCrystal, as C++ code,
from Python code which is independent of the C++ code: scattering lengths and
cross sections among the resonances, from check_prototype.py, and above them.
Together, the cases need all parts of the code.
Needs the files written by export_amplitudes.py and high_energy.py."""

import endfres
import numpy as np
import points
from check_prototype import Element
from endfres import abundances
from scipy.interpolate import CubicSpline

CASES = ( # Z, mass number (or 0), temperature (K), and energies (eV)
    ( 1, 0, 293.15, ( 1e-3, 1.0, 100.0 ) ),
    ( 2, 3, 293.15, ( 1.0, ) ),
    ( 3, 0, 293.15, ( 1.0, ) ),
    ( 5, 10, 293.15, ( 1.0, 100.0 ) ),
    ( 13, 0, 293.15, ( 1e-3, 10.0, 300.0 ) ),
    ( 25, 0, 293.15, ( 1.0, 336.0 ) ),
    ( 26, 0, 293.15, ( 1.0, 400.0 ) ),
    ( 27, 0, 293.15, ( 1.0, 132.0 ) ),
    ( 40, 96, 293.15, ( 1e-3, 303.3 ) ),
    ( 43, 0, 20.0, ( 5.6, 20.0 ) ),
    ( 45, 103, 293.15, ( 0.1, 1.257 ) ),
    ( 48, 0, 20.0, ( 1e-3, 0.178, 1.0, 89.6 ) ),
    ( 48, 0, 293.15, ( 1e-3, 0.178, 1.0, 89.6, 850.0 ) ),
    ( 48, 113, 293.15, ( 0.128, 0.178 ) ),
    ( 49, 0, 600.0, ( 1.457, 3.0 ) ),
    ( 60, 143, 20.0, ( 263.7, ) ),
    ( 60, 144, 293.15, ( 74.9, ) ),
    ( 62, 0, 293.15, ( 0.0976, 8.05 ) ),
    ( 62, 147, 20.0, ( 31.8, 647.9 ) ),
    ( 63, 0, 293.15, ( 0.01, 0.321, 0.46 ) ),
    ( 64, 0, 293.15, ( 1e-3, 0.0314, 0.3, 2.0 ) ),
    ( 66, 158, 293.15, ( 82.8, ) ),
    ( 66, 160, 293.15, ( 8.33, ) ),
    ( 72, 177, 293.15, ( 1.1, 2.38 ) ),
    ( 72, 177, 1200.0, ( 1e-5, 0.0253 ) ),
    ( 73, 180, 293.15, ( 0.435, ) ),
    ( 74, 0, 20.0, ( 4.15, 18.8 ) ),
    ( 77, 0, 293.15, ( 0.654, 5.36 ) ),
    ( 78, 190, 293.15, ( 490.0, ) ),
    ( 79, 197, 293.15, ( 4.89, 5.2, 60.3 ) ),
    ( 92, 0, 293.15, ( 0.3, 6.67, 36.7, 500.0 ) ),
    ( 92, 235, 293.15, ( 0.3, 8.78 ) ) )
HIGH = ( ( 1, 0 ), ( 18, 38 ), ( 21, 0 ), ( 22, 49 ), ( 26, 0 ), ( 38, 88 ),
         ( 48, 113 ), ( 92, 0 ) )
HIGH_ENERGIES = ( 1.5e3, 3e4, 2e6, 3e7 )
FADE = ( 1000 * 0.5**0.5, 1000.0 ) # gradual change to averages (eV)
FACTORS = ( 1000.0, 1e5 ) # and of their factors to 1

def smooth_step( e, limits ):
    """From 0 to 1 between the limits, evenly in log(e)"""
    x = np.log( e / limits[0] ) / np.log( limits[1] / limits[0] )
    x = np.clip( x, 0, 1 )
    return x*x*( 3 - 2*x )

def averages( z, a, e ):
    """Absorption*sqrt(E) and all scattering, for one isotope"""
    lines = iter( ( endfres.workdir / 'high' / f'{z}_{a}.txt' ).read_text()
                  .splitlines() )
    for _ in range( 2 ):
        p = np.array( [ next( lines ).split() for _ in
                        range( int( next( lines ) ) ) ], float ).T
        if not p.size:
            yield 0.0*e
            continue
        f = CubicSpline( *np.log( p ), bc_type = 'natural' )
        yield np.exp( f( np.log( np.clip( e, p[0,0], p[0,-1] ) ) ) )

def factors( el, z, a, e = 1000.0 ):
    """Factors for absorption and scattering which the changes of the scattering
    lengths and of 1/v absorption give at some energies from 1 keV on, if
    scattering lengths remain as at 1 keV"""
    absn, scat = sum_averages( el, z, a, np.atleast_1d( e ) )
    add = el.add + el.dinc[1]
    for ( w, t ), s in zip( el.parts, el.shift, strict = True ):
        b = np.array( [ points.evaluate( t.points[2+2*j],
                                         np.array( [ 1000.0 ] ) )[0]
                        for j in range( len( t.g ) ) ] )
        add += 4*np.pi*w*( t.g @ ( s*( 2*b + s ) ) )
    return ( np.maximum( 0.0, 1 + el.absadd/absn ) if absn[0] else 1 + 0*absn,
             np.maximum( 0.5, 1 + add/scat ) )

def sum_averages( el, z, a, e ):
    keys = [ a ] if a else list( abundances( z ) )
    return sum( w * np.array( list( averages( z, n, e ) ) )
                for n, ( w, _ ) in zip( keys, el.parts, strict = True ) )

def above_resonances( z, a, e ):
    """As from Element, but above the resonances"""
    el = Element( z, a )
    left = 1 - smooth_step( e, FACTORS )
    absn, scat = ( x*( 1 + ( f - 1 )*left ) for x, f in
                   zip( sum_averages( el, z, a, e ), factors( el, z, a ),
                        strict = True ) )
    # Scattering is divided as in the average around 750 eV, with a Lorentzian
    # with a half width of 250 eV
    for _, t in el.parts:
        t.p = t.p - 250.0j
    v = { k : x[0] for k, x in el( np.array( [ 750.0 ] ), 293.15 ).items() }
    r = scat / v['tot']
    return { 're' : np.sqrt( r )*v['re'], 'im' : np.sqrt( r )*v['im'],
             'inc' : r*v['inc'], 'rest' : r*v['rest'], 'abs' : absn }

def values( z, a, t, e ):
    """Re(b), Im(b), scattering not from these, and absorption*sqrt(E)"""
    def parts( v ):
        return np.array( [ v['re'], v['im'], v['inc'] + v['rest'], v['abs'] ] )
    if e <= FADE[0]:
        return parts( Element( z, a )( np.array( [ e ] ), t ) )[:,0]
    high = parts( above_resonances( z, a, np.array( [ e ] ) ) )[:,0]
    if e >= FADE[1]:
        return high
    low = parts( Element( z, a )( np.array( [ e ] ), t ) )[:,0]
    x = smooth_step( e, FADE )
    res = ( 1 - x )*low + x*high
    # All scattering changes gradually
    res[2] = -4*np.pi*( res[:2]**2 ).sum() + sum(
        w * ( 4*np.pi*( v[:2]**2 ).sum() + v[2] )
        for w, v in ( ( 1 - x, low ), ( x, high ) ) )
    return res

def main():
    for z, a, t, energies in CASES + tuple(
            ( *k, 293.15, HIGH_ENERGIES ) for k in HIGH ):
        for e in energies:
            v = values( z, a, t, e )
            v[3] /= e**0.5
            print( f'    {{ {z}, {a}, {t:g}, {e:g}, '
                   + ', '.join( f'{x:.6g}' for x in v ) + ' },' )

if __name__ == '__main__':
    main()
