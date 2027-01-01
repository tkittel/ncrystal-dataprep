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

# Phonons of the shell models of M. J. L. Sangster, G. Peckham and D. H.
# Saunderson, J. Phys. C 3 (1970) 1026 (Table 3, models A to G), with
# breathing.py at a=4.211Aa (room temperature): VDOS per element, msd
# against the temperature, frequencies at the wave vectors of their Table
# 1 (LO), at Gamma, sound velocities and branches along [q00], [qq0] and
# [qqq]. Model D, fitted to the elastic and dielectric constants and to
# the neutron data, and model G, its closest rival, on a finer mesh.
# Meshes are centred at Gamma and reduced by the cubic symmetry, which
# keeps the curves smooth at low energies. Also a check of breathing.py
# against rocksalt.py for the normal shell models A and B.

import csv
import json

import breathing
import NCrystal as NC
import numpy as np
from scipy.optimize import linear_sum_assignment

from ncdataprep import matutils, phonons, rocksalt

a = 4.211
KB = 8.617333262e-5 # [eV/K]

# Sound velocities: wave vector and polarisation (as in phonons.py).
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0, '(q00)' ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0, '(qq0)' ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5, '(qqq)' ) }

def models():
    # {model: parameters for breathing.py} of Table 3 (G2 infinite: None).
    rows = csv.DictReader( line for line in ( matutils.subdir( 'input' )
                                              / 'sangster1970_table3.csv' )
                           .read_text().splitlines()
                           if not line.startswith( '#' ) )
    m = [ NC.atomDB( el ).averageMassAMU() for el in ( 'Mg', 'O' ) ]
    out = {}
    for r in rows:
        g = float( r['G2'] )
        out[r['model']] = {
            'a' : a, 'A' : float( r['A'] ), 'B' : float( r['B'] ),
            'A1' : float( r['A1'] ), 'B1' : float( r['B1'] ),
            'D1' : float( r['D1'] ), 'K' : float( r['K2'] ),
            'G' : None if np.isinf( g ) else g, 'Z' : float( r['Z'] ),
            'Y' : float( r['Y2'] ), 'm1' : m[0], 'm2' : m[1] }
    return out

def irreducible( n ):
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
    while True:
        cand = q[:,None,:] + G[None,:,:]
        n2 = ( cand**2 ).sum( -1 )
        j = n2.argmin( 1 )
        better = n2[np.arange( len( q ) ), j] < ( q**2 ).sum( -1 )
        if not better.any():
            break
        q[better] = cand[better, j[better]]
    key, cnt = np.unique( np.sort( np.abs( q ), axis = 1 ), axis = 0,
                          return_counts = True )
    keep = key.any( 1 )
    return np.pi / ( a * n ) * key[keep], cnt[keep]

def analyse( p, n, temps, de = 0.0005, sigma = 0.0003, chunk = 1500 ):
    # Partial VDOS of Mg and O (normalised to 1/eV, Gaussian broadening
    # sigma eV, grid step de eV) and msd per direction (Aa^2) at temps, on
    # the mesh of irreducible(n), as rocksalt.analyse.
    qs, cnt = irreducible( n )
    E, w = [], []
    for i in range( 0, len( qs ), chunk ):
        f, v = breathing.modes( p, qs[i:i+chunk] )
        E.append( f * 4.135667696e-3 )
        w.append( np.stack( [ ( np.abs( v[:,3*k:3*k+3,:] )**2 ).sum( 1 )
                              for k in range( 2 ) ] ) )
    E = np.concatenate( E )
    w = np.concatenate( w, axis = 1 ) * cnt[None,:,None]
    E, w = E.ravel(), w.reshape( 2, -1 )
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves, msd = { 'egrid' : egrid }, {}
    for k, el in enumerate( ( 'Mg', 'O' ) ):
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

def check_rocksalt( p ):
    # Largest difference (THz) of breathing.py and rocksalt.py (normal shell
    # model, O-O forces A2 and B2, alpha and d of the O shell from Y and K)
    # at random wave vectors, for a model without breathing and with D'=B'.
    r0 = p['A'] + 2 * p['B']
    q = { **p, 'A1' : 0.0, 'B1' : 0.0, 'A2' : p['A1'], 'B2' : p['B1'],
          'alpha1' : 0.0, 'd1' : 0.0, 'alpha2' : p['Y']**2 / ( p['K'] + r0 ),
          'd2' : -r0 * p['Y'] / ( p['K'] + r0 ) }
    qs = np.random.default_rng( 1 ).uniform( -2, 2, ( 50, 3 ) )
    m = np.repeat( [ p['m1'], p['m2'] ], 3 )
    D = rocksalt.dynmat( q, qs ) / np.sqrt( np.outer( m, m ) )
    w2 = np.linalg.eigvalsh( 0.5 * ( D + np.conj( np.transpose(
        D, ( 0, 2, 1 ) ) ) ) )
    f = np.sign( w2 ) * np.sqrt( np.abs( w2 ) ) * rocksalt.THZ
    return float( np.abs( f - breathing.modes( p, qs )[0] ).max() )

def q_cart( h ):
    # Wave vectors (1/Aa) from units of 2 pi/a.
    return 2 * np.pi / a * np.atleast_2d( np.asarray( h, dtype = float ) )

def sound( p, k = 0.01 ):
    # Sound velocities (km/s) as in phonons.py, at a wave vector of k (1/Aa,
    # no 2 pi).
    m = np.array( [ p['m1'], p['m2'] ] )
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, dtype = float )
        f, v = breathing.modes( p, 2 * np.pi * k * ( d / np.linalg.norm( d )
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
    for name, ( h, xmax, _ ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        f, v = breathing.modes( p, q_cart( np.outer( np.maximum( xi, 1e-4 ),
                                                     h ) ) )
        order = np.arange( 6 )
        fb = [ f[0] ]
        for i in range( 1, len( xi ) ):
            ov = np.abs( np.conj( v[i-1][:,order] ).T @ v[i] )**2
            _, col = linear_sum_assignment( -ov )
            v[i] = v[i][:,col]
            f[i] = f[i][col]
            fb.append( f[i] )
        fb = np.array( fb )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in fb.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( fb, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def table1( p ):
    # Frequencies (THz, sorted) at the wave vectors of Table 1.
    rows = csv.DictReader( line for line in ( matutils.subdir( 'input' )
                                              / 'sangster1970_table1.csv' )
                           .read_text().splitlines()
                           if not line.startswith( '#' ) )
    dirs = { d : h for h, _, d in DIRECTIONS.values() }
    out = []
    for r in rows:
        h = float( r['q'] ) * np.array( dirs[r['direction']] )
        f, _ = breathing.modes( p, q_cart( h ) )
        out.append( [ r['direction'], float( r['q'] ),
                      [ round( float( x ), 3 ) for x in f[0] ] ] )
    return out

def main():
    out = matutils.subdir( 'output', create = True )
    temps = ( 0.0, *range( 25, 1001, 25 ) )
    res = { 'a' : a, 'models' : {} }
    for key, p in models().items():
        n = 120 if key in 'DG' else 60
        curves, msd = analyse( p, n, [ max( t, 0.01 ) for t in temps ] )
        phonons.write_curves( out / f'vdos_sangster{key}.txt',
                              { 'curves' : curves },
                              f'MgO from shell model {key} of Sangster et al. '
                              f'1970 ({n}^3 mesh)' )
        g, _ = breathing.modes( p, q_cart( [ [ 0, 0, 0 ], [ 1e-4, 0, 0 ] ] ) )
        r = { 'parameters' : p, 'mesh' : n,
              'gamma' : { 'TO' : round( float( g[0][-1] ), 4 ),
                          'LO' : round( float( g[1][-1] ), 4 ) },
              'sound' : sound( p ), 'table1' : table1( p ),
              'msd' : { 'temperatures' : list( temps ),
                        **{ el : [ round( x, 6 ) for x in v ]
                            for el, v in msd.items() } },
              'bands' : bands( p ) }
        if p['G'] is None and p['D1'] == p['B1']:
            r['check_rocksalt_THz'] = check_rocksalt( p )
        res['models'][key] = r
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
