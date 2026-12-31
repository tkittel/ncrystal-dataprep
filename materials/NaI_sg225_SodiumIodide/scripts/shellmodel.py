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

# Phonons of NaI from the shell models IV and VI of R. A. Cowley, W.
# Cochran, B. N. Brockhouse and A. D. B. Woods, Phys. Rev. 131 (1963) 1030
# (Table III), fitted to the dispersion of NaI measured at 100K by Woods et
# al. 1963, with ncdataprep.rocksalt. In their notation A, B'' are the
# nearest neighbour forces (B'' non-central), A', B' the second neighbour
# forces between the negative ions (rocksalt: A2, B2), in e^2/2v with v =
# 2 r0^3 = 66.0e-24 cm^3 (Table IV), so a = (4v)^(1/3), polarisabilities
# from 1e-24 cm^3 to units of v. The tangential nearest neighbour constant
# B is fixed by the equilibrium of the lattice, B + 2B' = -(2/3) alpha_M Z^2
# (alpha_M: Madelung constant), and the equations of motion take B + B''.
# Model IV ties d1 = alpha1 d2/alpha2. Models I to III fix d1 = 0 with
# alpha1 > 0 (short-range forces on the core of Na), which rocksalt does
# not take. Computed: the frequencies at Gamma, X and L (named by their
# polarisation), the elastic constants and sound velocities, the branches
# along [q00], [qq0] and [qqq], VDOS per element on a Gamma-centred mesh
# reduced by the cubic symmetry, and msd against the temperature. Written
# to output/vdos_cowley<model>.txt and output/shellmodel.json.

import csv
import json

import NCrystal as NC
import numpy as np
from scipy.optimize import linear_sum_assignment

from ncdataprep import matutils, phonons, rocksalt

KB = 8.617333262e-5 # [eV/K]
MADELUNG = 1.747565
ELEMENTS = ( 'Na', 'I' )
MESH = { 'IV' : 48, 'VI' : 100 }
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }
SOUND = ( ( '[100]', 'L', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', 'T', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', 'L', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', 'T [1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[110]', 'T [001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[111]', 'L', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', 'T', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )

def rows( name ):
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( x for x in f
                                     if not x.startswith( '#' ) ) )

def models():
    # {model: parameters for rocksalt} of models IV and VI of Table III.
    v = float( next( r['measured'] for r in rows( 'cowley1963_table4.csv' )
                     if r['quantity'] == 'v_1e-24_cm3' ) )
    a = ( 4 * v )**( 1 / 3 )
    m = [ NC.atomDB( el ).averageMassAMU() for el in ELEMENTS ]
    out = {}
    for r in rows( 'cowley1963_table3.csv' ):
        if r['model'] not in MESH:
            continue
        t = { k : float( r[k] ) for k in ( 'A', 'Bpp', 'Ap', 'Bp', 'Z',
                                           'alpha1', 'alpha2', 'd2' ) }
        d1 = ( float( r['d1'] ) if r['d1'] else t['alpha1'] * t['d2']
               / t['alpha2'] )
        b = -2 / 3 * MADELUNG * t['Z']**2 - 2 * t['Bp']
        out[r['model']] = {
            'el1' : 'Na', 'el2' : 'I', 'a' : a, 'm1' : m[0], 'm2' : m[1],
            'A' : t['A'], 'B' : b + t['Bpp'], 'A1' : 0.0, 'B1' : 0.0,
            'A2' : t['Ap'], 'B2' : t['Bp'], 'Z' : t['Z'],
            'alpha1' : t['alpha1'] / v, 'd1' : d1,
            'alpha2' : t['alpha2'] / v, 'd2' : t['d2'],
            'B_equilibrium' : round( b, 4 ) }
    return out

def q_cart( a, h ):
    # Wave vectors (1/Aa) from units of 2 pi/a.
    return 2 * np.pi / a * np.atleast_2d( np.asarray( h, dtype = float ) )

def irreducible( a, n ):
    # Wave vectors (1/Aa) of the Gamma-centred n^3 mesh of the reciprocal
    # cell, folded into the Brillouin zone and reduced by the cubic point
    # group (sorted absolute cartesian components), with their numbers of
    # points. Gamma is left out.
    k = 2 * np.arange( n )
    c = np.array( np.meshgrid( k, k, k, indexing = 'ij' ) ).reshape( 3, -1 )
    b = np.array( [ [ -1, 1, 1 ], [ 1, -1, 1 ], [ 1, 1, -1 ] ] )
    q = ( b.T @ c ).T # (cartesian, integers in units of pi/(a n))
    G = 2 * n * np.array( [ s * np.array( v ) for v in (
        ( 1, 1, 1 ), ( 1, 1, -1 ), ( 1, -1, 1 ), ( -1, 1, 1 ), ( 2, 0, 0 ),
        ( 0, 2, 0 ), ( 0, 0, 2 ) ) for s in ( 1, -1 ) ] )
    for i in range( 0, len( q ), 50000 ): # in chunks, to save memory
        qc = q[i:i+50000]
        while True:
            cand = qc[:,None,:] + G[None,:,:]
            n2 = ( cand**2 ).sum( -1 )
            j = n2.argmin( 1 )
            better = n2[np.arange( len( qc ) ), j] < ( qc**2 ).sum( -1 )
            if not better.any():
                break
            qc[better] = cand[better, j[better]]
    key, cnt = np.unique( np.sort( np.abs( q ), axis = 1 ), axis = 0,
                          return_counts = True )
    keep = key.any( 1 )
    return np.pi / ( a * n ) * key[keep], cnt[keep]

def analyse( p, n, temps, de = 0.0001, sigma = 0.0001, chunk = 400 ):
    # Partial VDOS per element (normalised to 1/eV, Gaussian broadening
    # sigma eV, grid step de eV) and msd per direction (Aa^2) at temps.
    qs, cnt = irreducible( p['a'], n )
    E, w = [], []
    for i in range( 0, len( qs ), chunk ):
        f, v = rocksalt.modes( p, qs[i:i+chunk] )
        E.append( f * 4.135667696e-3 )
        w.append( np.stack( [ ( np.abs( v[:,3*k:3*k+3,:] )**2 ).sum( 1 )
                              for k in range( 2 ) ] ) )
    E = np.concatenate( E )
    if E.min() <= 0:
        raise SystemExit( f'unstable model (lowest frequency {E.min()} eV)' )
    w = np.concatenate( w, axis = 1 ) * cnt[None,:,None]
    E, w = E.ravel(), w.reshape( 2, -1 )
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves, msd = { 'egrid' : egrid }, {}
    for k, el in enumerate( ELEMENTS ):
        g = np.zeros_like( egrid )
        for i in range( 0, len( E ), 20000 ):
            g += ( w[k,i:i+20000,None] * np.exp( -0.5 * ( (
                egrid[None,:] - E[i:i+20000,None] ) / sigma )**2 ) ).sum( 0 )
        curves[el] = g / np.trapezoid( g, egrid )
        # msd = hbar^2/(2 m) <coth(E/2kT)/E> / 3 per direction
        hb2m = ( 1.054571817e-34**2 / ( 2 * p[f'm{k+1}'] * 1.66053906660e-27 )
                 / 1.602176634e-19 * 1e20 ) # [eV Aa^2]
        msd[el] = [ float( hb2m * np.sum( w[k] / E / np.tanh(
            E / ( 2 * KB * t ) ) ) / ( cnt.sum() + 1 ) / 3 ) for t in temps ]
    return curves, msd

def longitudinal( p, h ):
    # Frequencies (THz) at the wave vector h (units of 2 pi/a) and the
    # longitudinal fraction of the displacements of each mode.
    f, v = rocksalt.modes( p, q_cart( p['a'], h ) )
    m = np.sqrt( np.array( [ p['m1'], p['m2'] ] ) )[:,None]
    d = np.asarray( h, float ) / np.linalg.norm( h )
    lf = []
    for i in range( 6 ):
        u = v[0][:,i].reshape( 2, 3 ) / m
        lf.append( float( np.sum( np.abs( u @ d )**2 )
                          / np.sum( np.abs( u )**2 ) ) )
    return f[0], np.array( lf )

def points( p ):
    # Frequencies (THz) at the points of Table I of Woods et al. 1963:
    # {point: {branch: frequency}}, acoustic below optical per polarisation.
    out = {}
    for k, h in ( ( 'Gamma', ( 1e-4, 0, 0 ) ), ( 'X', ( 1, 0, 0 ) ),
                  ( 'L', ( 0.5, 0.5, 0.5 ) ) ):
        f, lf = longitudinal( p, h )
        lo = np.sort( f[lf > 0.5] )
        tr = np.sort( f[lf <= 0.5] )
        out[k] = { 'TA' : float( tr[0] ), 'LA' : float( lo[0] ),
                   'TO' : float( tr[-1] ), 'LO' : float( lo[-1] ) }
        if k == 'Gamma':
            out[k] = { b : round( out[k][b], 4 ) for b in ( 'TO', 'LO' ) }
        else:
            out[k] = { b : round( x, 4 ) for b, x in out[k].items() }
    return out

def elastic( p, k = 0.005 ):
    # Elastic constants C11, C12, C44 (GPa) from the sound velocities along
    # [100] (LA: C11, TA: C44) and [110] (LA: (C11+C12+2C44)/2), at a wave
    # vector of k (1/Aa, no 2 pi), with the density of the masses of the
    # model.
    rho = 4 * ( p['m1'] + p['m2'] ) * 1.66053906660e-27 / ( 1e-10 * p['a'] )**3
    def v( d ):
        d = np.asarray( d, dtype = float ) / np.linalg.norm( d )
        f, _ = rocksalt.modes( p, 2 * np.pi * k * d[None,:] )
        return f[0][:3] * 1e12 / ( k * 1e10 ) # m/s, sorted
    v100, v110 = v( ( 1, 0, 0 ) ), v( ( 1, 1, 0 ) )
    c11, c44 = rho * v100[2]**2, rho * v100[0]**2
    c12 = 2 * rho * v110[2]**2 - c11 - 2 * c44
    return [ round( float( x ) / 1e9, 3 ) for x in ( c11, c12, c44 ) ]

def sound( p, k = 0.01 ):
    # Sound velocities (km/s) at a wave vector of k (1/Aa, no 2 pi).
    m = np.array( [ p['m1'], p['m2'] ] )
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, dtype = float )
        f, v = rocksalt.modes( p, 2 * np.pi * k * ( d / np.linalg.norm( d )
                                                    )[None,:] )
        pv = np.array( pol, dtype = float ) / np.linalg.norm( pol )
        best = None
        for i in range( 3 ):
            u = ( np.sqrt( m )[:,None] * v[0][:,i].reshape( 2, 3 ) ).sum( 0 )
            w = abs( np.vdot( pv, u ) )**2 / np.vdot( u, u ).real
            if best is None or w > best[0]:
                best = ( w, f[0][i] )
        out.append( [ name, plbl, round( float( best[1] / k / 10 ), 3 ) ] )
    return out

def bands( p ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi, followed
    # through crossings by the largest overlap of the eigenvectors at
    # neighbouring wave vectors, and the largest second difference along a
    # branch. At xi=0 the limit along the direction (xi=1e-4: LO split).
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        f, v = rocksalt.modes( p, q_cart( p['a'], np.outer(
            np.maximum( xi, 1e-4 ), h ) ) )
        for i in range( 1, len( xi ) ):
            ov = np.abs( np.conj( v[i-1] ).T @ v[i] )**2
            _, col = linear_sum_assignment( -ov )
            v[i] = v[i][:,col]
            f[i] = f[i][col]
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 4 ) for x in b ]
                           for b in f.T[ np.argsort( f[1] ) ] ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def main():
    out = matutils.subdir( 'output', create = True )
    temps = ( 0.0, 4.2, *range( 10, 100, 10 ), *range( 100, 1001, 25 ),
              295.0 )
    res = { 'models' : {} }
    for key, p in models().items():
        n = MESH[key]
        curves, msd = analyse( p, n, [ max( t, 0.01 ) for t in temps ] )
        phonons.write_curves( out / f'vdos_cowley{key}.txt',
                              { 'curves' : curves },
                              f'NaI from shell model {key} of Cowley et al.'
                              f' 1963 ({n}^3 mesh)' )
        res['models'][key] = {
            'parameters' : p, 'mesh' : n, 'points' : points( p ),
            'elastic_GPa' : elastic( p ), 'sound' : sound( p ),
            'msd' : { 'temperatures' : list( temps ),
                      **{ el : [ round( x, 6 ) for x in v ]
                          for el, v in msd.items() } },
            'bands' : bands( p ) }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
