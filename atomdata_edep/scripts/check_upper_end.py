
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
"""Check how the curves of natural elements continue where the individual
resonances end, i.e. from 707 eV to 1 keV and above, at 293.15 K, in the tables
of prototype/tables.cc: averages over half octaves against ENDF, and that values
and slopes have no steps, also not where the factors needed at 1 keV reach 1.

Usage: check_upper_end.py <path to compiled prototype/dump_curves>

NCrystal's own values at 2200 m/s are the reference, so the curves differ from
ENDF, roughly by a factor (absorption) or a constant (scattering) at these
energies. They are found from the averages from 500 to 707 eV."""

import concurrent.futures
import os
import subprocess
import sys

import endfres
import high_energy_averages as averages
import NCrystal as nc
import numpy as np
from endfres import abundances

HALF = averages.BINS_PER_OCTAVE // 2
PER_BIN = 250 # energies
JOINTS = 1000 * np.sqrt( 0.5 ), 1000.0, 1e5

def run( z, energies ):
    d = nc.atomDB( z )
    text = ' '.join( map( str, (
        z, d.coherentScatLenFM() / 10, d.incoherentXS(), d.captureXS(), 293.15,
        1000, len( energies ), *map( repr, map( float, energies ) ) ) ) )
    p = subprocess.run( [ sys.argv[1], 'upper' ], text = True, check = True,
                        capture_output = True, input = text )
    out = np.array( p.stdout.split(), float ).reshape( len( energies ), -1 )
    return { 'absorption' : out[:,0:2], 'scattering' : out[:,12:14] }

def check( z ):
    n = 8*HALF
    edges = averages.EDGES[:n+1:HALF]
    x = np.geomspace( edges[0], edges[-1], n*PER_BIN, endpoint = False )
    x *= ( x[1] / x[0] )**0.5
    curves = run( z, x )
    h = 1e-7
    steps = run( z, [ e*f for e in JOINTS for f in ( 1 - h, 1 + h ) ] )
    parts = [ ( w, averages.load( ( z, a ) ) ) for a, w in
              abundances( z ).items() ]
    res = {}
    for k, c in curves.items():
        true = sum( w * p[k][:n] for w, p in parts ).reshape( -1, HALF )
        true = true.mean( axis = 1 )
        y = c[:,0].reshape( len( true ), -1 ).mean( axis = 1 )
        true = ( true * ( y[0]/true[0] ) if k == 'absorption' else
                 true + y[0] - true[0] )
        # What remains when the slopes are taken into account, since the joints
        # can be next to a resonance
        v0, v1 = steps[k][::2].T, steps[k][1::2].T
        e = np.array( JOINTS )
        step = np.abs( v1[0] - v0[0] - ( v0[1] + v1[1] )*h*e ) / v0[0]
        kink = np.abs( v1[1] - v0[1] ) / ( np.abs( v0[1] ) + v0[0]/e )
        res[k] = y / true, max( step ), max( kink )
    return endfres.symbol( z ), res

def main():
    zs = [ z for z in range( 1, 93 ) if abundances( z ) ]
    with concurrent.futures.ThreadPoolExecutor( os.cpu_count() ) as pool:
        res = list( pool.map( check, zs ) )
    e = averages.EDGES[:8*HALF+1:HALF]
    print( f'Averages over half octaves relative to ENDF ({len( res )} natural'
           ' elements), as factor by\nwhich they are wrong: median / 90% /'
           ' largest\n' )
    for k in ( 'absorption', 'scattering' ):
        r = np.array( [ x[1][k][0] for x in res ] )
        r = np.exp( np.abs( np.log( r ) ) )
        print( k )
        for i in range( 1, 8 ):
            j = np.argsort( -r[:,i] )[:4]
            q = np.quantile( r[:,i], ( 0.5, 0.9, 1 ) )
            print( f'  {e[i]:5.0f}-{e[i+1]:5.0f} eV  '
                   + ' / '.join( f'{x:.3g}' for x in q ) + '   ('
                   + ', '.join( f'{res[a][0]} {r[a,i]:.2f}' for a in j ) + ')' )
        print( f'  largest step at {JOINTS[0]:.0f} eV, 1 keV or 100 keV:'
               f' {max( x[1][k][1] for x in res ):.1e} of the value,'
               f' and {max( x[1][k][2] for x in res ):.1e} of the slope\n' )

if __name__ == '__main__':
    main()
