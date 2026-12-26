#!/usr/bin/env python3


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

# Fits force constants of a Born-von Karman model with 12 neighbour shells
# (general matrices, components allowed by the symmetry of each bond) to
# the phonon frequencies of Pb at 80K in Table I of Stedman, Almqvist and
# Nilsson (1967): 145 wave vectors of a grid of 0.1 (2pi/a) over an
# irreducible part of the zone, three frequencies each, measured and
# interpolated. The model frequencies, sorted, are fitted to the sorted
# table values (relative deviations, unweighted), starting from the
# eight-shell force constants of Gilat (1965). Writes output/stedman_fc.json
# (force constants in N/m and the quality of the fit).

import csv
import itertools
import json

import bvk
import numpy as np
from scipy.optimize import least_squares

from ncdataprep import matutils

NSHELLS = 12
mass = 207.2
RADS = 1e10 * bvk.HBAR / bvk.MEV # meV per 10^10 rad/s

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def stedman():
    # Wave vectors (2pi/a), frequencies (meV, decreasing) and flags (True for
    # measured) of Table I.
    rows = table( 'stedman1967_table1.csv' )
    q = np.array( [ [ int( r[k] ) for k in ( 'q1', 'q2', 'q3' ) ]
                    for r in rows ] ) / 10
    w = np.array( [ [ float( r[f'w{i}'] ) for i in ( 1, 2, 3 ) ]
                    for r in rows ] ) * RADS
    m = np.array( [ [ r[f'w{i}_flag'] == 'm' for i in ( 1, 2, 3 ) ]
                    for r in rows ] )
    return q, w, m

def gilat():
    # Force constant matrices (N/m) of Table 1 of Gilat (1965), by neighbour
    # (units a/2). Components as <x,y> etc., <z,x> is xz.
    out = {}
    for r in table( 'gilat1965_table1.csv' ):
        pos = tuple( int( x ) for x in
                     r['position'].split( '(' )[1].rstrip( ')' ).split( ',' ) )
        comp = r['symbol'].split( '<' )[1].rstrip( '>' ).replace(
            ',', '' ).replace( ' ', '' )
        out.setdefault( pos, {} )[ { 'zx' : 'xz' }.get( comp, comp ) ] = (
            1e-3 * float( r['value'] ) )
    return { p : bvk.shell( p, **c )[1] for p, c in out.items() }

def shells_fcc( n ):
    # The n nearest neighbour shells of the fcc lattice, as representatives
    # (h >= k >= l >= 0, units a/2, h+k+l even).
    reps = { tuple( sorted( p, reverse = True ) )
             for p in itertools.product( range( 7 ), repeat = 3 )
             if sum( p ) % 2 == 0 and sum( p ) > 0 }
    return sorted( reps, key = lambda p : ( sum( x * x for x in p ), p ) )[:n]

def basis( r ):
    # Orthonormal basis of the symmetric matrices with the symmetry of the
    # bond to r (invariant under the operations which keep r).
    r = np.array( r, dtype = float )
    stab = [ R for R in bvk._ops() if np.allclose( R @ r, r ) ]
    out = []
    for i, j in ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) ):
        E = np.zeros( ( 3, 3 ) )
        E[i, j] = E[j, i] = 1.0
        out.append( ( sum( R @ E @ R.T for R in stab ) / len( stab ) ).ravel() )
    _, s, vt = np.linalg.svd( np.array( out ) )
    return [ v.reshape( 3, 3 ) for v in vt[:( s > 1e-9 ).sum()] ]

def shells_of( bases, p ):
    # Shells (position, matrix) from the parameters p of all bases in order.
    out, i = [], 0
    for r, bs in bases:
        out.append( ( np.array( r, dtype = float ),
                      sum( x * b for x, b in zip( p[i:i + len( bs )], bs,
                                                  strict = True ) ) ) )
        i += len( bs )
    return out

def energies( shells, q ):
    # As bvk.energies, without its check of stability (needed during the
    # fit), negative for unstable modes.
    rs, phis = bvk.neighbours( shells )
    D = np.einsum( 'qn,nij->qij', 1.0 - np.cos( np.pi * q @ rs.T ),
                   phis ) / ( mass * bvk.AMU )
    ev = np.linalg.eigvalsh( D )
    return bvk.HBAR * np.sign( ev ) * np.sqrt( np.abs( ev ) ) / bvk.MEV

def main():
    q, w, meas = stedman()
    bases = [ ( r, basis( r ) ) for r in shells_fcc( NSHELLS ) ]
    g = gilat()
    p0 = np.array( [ ( b * g.get( r, np.zeros( ( 3, 3 ) ) ) ).sum()
                     for r, bs in bases for b in bs ] )
    def res( p ):
        E = np.sort( energies( shells_of( bases, p ), q ), axis = 1 )[:, ::-1]
        return ( E / w - 1 ).ravel()
    sol = least_squares( res, p0 )
    shells = shells_of( bases, sol.x )
    E = np.sort( bvk.energies( shells, mass, q ), axis = 1 )[:, ::-1]
    r = E / w - 1
    rg = np.sort( bvk.energies( [ ( np.array( k, dtype = float ), m )
                                  for k, m in g.items() ], mass, q ),
                  axis = 1 )[:, ::-1] / w - 1
    rms = lambda x : float( np.sqrt( ( x**2 ).mean() ) ) # noqa: E731
    out = { 'source' : 'Stedman, Almqvist and Nilsson, Phys. Rev. 162 (1967)'
            ' 549, Table I (80K)', 'mass_amu' : mass,
            'fit' : { 'nshells' : NSHELLS, 'nparameters' : len( sol.x ),
                      'rms' : rms( r ), 'rms_measured' : rms( r[meas] ),
                      'rms_interpolated' : rms( r[~meas] ),
                      'mean' : float( r.mean() ),
                      'largest' : float( r.ravel()[np.argmax( abs( r ) )] ),
                      'gilat_rms' : rms( rg ),
                      'gilat_mean' : float( rg.mean() ) },
            'shells' : [ { 'r' : [ int( x ) for x in k ],
                           'phi_N_per_m' : np.round( m, 6 ).tolist() }
                         for k, m in shells ] }
    d = matutils.subdir( 'output', create = True )
    ( d / 'stedman_fc.json' ).write_text( json.dumps( out, indent = 1 )
                                          + '\n' )
    print( json.dumps( out['fit'], indent = 1 ) )
    matutils.record_versions( d )

if __name__ == '__main__':
    main()
