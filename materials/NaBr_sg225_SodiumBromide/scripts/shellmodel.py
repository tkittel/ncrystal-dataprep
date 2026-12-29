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


# Phonons of the rigid-shell models of J. S. Reid, T. Smith and W. J. L.
# Buyers, Phys. Rev. B 1 (1970) 1833, fitted to their phonon frequencies of
# NaBr measured by inelastic neutron scattering at 295K (parameters of
# their Table II, in the notation of Buyers 1967, as ncdataprep.rocksalt
# takes them), at the lattice parameter of their Table V (295K): the
# frequencies at Gamma, the elastic constants from the sound velocities
# (to check the parameters against their Table III), the frequencies at
# the wave vectors of their Table I, the sound velocities, the branches
# along [q00], [qq0] and [qqq] with their names, VDOS per element and msd
# against the temperature. Model II, which they consider the best, on a
# finer mesh. Meshes are centred at Gamma and reduced by the cubic
# symmetry, which keeps the curves smooth at low energies.

import csv
import json

import branches
import NCrystal as NC
import numpy as np
from scipy.optimize import linear_sum_assignment

from ncdataprep import matutils, phonons, rocksalt

KB = 8.617333262e-5 # [eV/K]
# Sound velocities: wave vector and polarisation (as in phonons.py).
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }

def rows( f ):
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def lattice_parameter():
    # a (Aa) at 295K of Table V.
    return float( next( r for r in rows( 'reid1970_table5.csv' )
                        if r['quantity'] == 'd' )['T295K'] )

def models():
    # {model: parameters for rocksalt} of the rigid-shell models of Table
    # II (polarisabilities from 1e-24 cm^3 to units of the volume of the
    # primitive cell, a^3/4). The deformable-shell model II D (which
    # ncdataprep.rocksalt does not handle) is left out.
    a = lattice_parameter()
    v = a**3 / 4
    m = [ NC.atomDB( el ).averageMassAMU() for el in ( 'Na', 'Br' ) ]
    out = {}
    for r in rows( 'reid1970_table2.csv' ):
        if r['S']:
            continue # II D, a deformable-shell model
        def x( k, r = r ):
            return float( r[k] ) if r[k] else 0.0
        out[r['model']] = {
            'el1' : 'Na', 'el2' : 'Br', 'a' : a, 'A' : x( 'A' ),
            'B' : x( 'B' ), 'A1' : 0.0, 'B1' : 0.0, 'A2' : x( 'A2' ),
            'B2' : x( 'B2' ), 'Z' : x( 'Z' ),
            'alpha1' : x( 'alpha_p' ) / v, 'd1' : x( 'd_p' ),
            'alpha2' : x( 'alpha_m' ) / v, 'd2' : x( 'd_m' ),
            'm1' : m[0], 'm2' : m[1] }
    return out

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

def analyse( p, n, temps, de = 0.0002, sigma = 0.0002, chunk = 500 ):
    # Partial VDOS of Na and Br (normalised to 1/eV, Gaussian broadening
    # sigma eV, grid step de eV) and msd per direction (Aa^2) at temps, on
    # the mesh of irreducible(n), as rocksalt.analyse.
    qs, cnt = irreducible( p['a'], n )
    E, w = [], []
    for i in range( 0, len( qs ), chunk ):
        f, v = rocksalt.modes( p, qs[i:i+chunk] )
        E.append( f * 4.135667696e-3 )
        w.append( np.stack( [ ( np.abs( v[:,3*k:3*k+3,:] )**2 ).sum( 1 )
                              for k in range( 2 ) ] ) )
    E = np.concatenate( E )
    w = np.concatenate( w, axis = 1 ) * cnt[None,:,None]
    E, w = E.ravel(), w.reshape( 2, -1 )
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves, msd = { 'egrid' : egrid }, {}
    for k, el in enumerate( ( 'Na', 'Br' ) ):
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

def q_cart( a, h ):
    # Wave vectors (1/Aa) from units of 2 pi/a.
    return 2 * np.pi / a * np.atleast_2d( np.asarray( h, dtype = float ) )

def elastic( p, k = 0.005 ):
    # Elastic constants C11, C12, C44 (1e11 dyn/cm^2) from the sound
    # velocities along [100] (LA: C11, TA: C44) and [110] (LA:
    # (C11+C12+2C44)/2), at a wave vector of k (1/Aa, no 2 pi), with the
    # density of the masses of the model.
    rho = 4 * ( p['m1'] + p['m2'] ) * 1.66053906660e-27 / ( 1e-10 * p['a'] )**3
    def v( d ):
        d = np.asarray( d, dtype = float ) / np.linalg.norm( d )
        f, _ = rocksalt.modes( p, 2 * np.pi * k * d[None,:] )
        return f[0][:3] * 1e12 / ( k * 1e10 ) # m/s, sorted
    v100, v110 = v( ( 1, 0, 0 ) ), v( ( 1, 1, 0 ) )
    c11, c44 = rho * v100[2]**2, rho * v100[0]**2
    c12 = 2 * rho * v110[2]**2 - c11 - 2 * c44
    return [ round( float( x ) / 1e10, 4 ) for x in ( c11, c12, c44 ) ]

def sound( p, k = 0.01 ):
    # Sound velocities (km/s) as in phonons.py, at a wave vector of k (1/Aa,
    # no 2 pi).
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
    # neighbouring wave vectors, their names (branches.names at xi=0.01)
    # and the largest second difference along a branch. At xi=0 the limit
    # along the direction (xi=1e-4: LO split).
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        f, v = rocksalt.modes( p, q_cart( p['a'], np.outer(
            np.maximum( xi, 1e-4 ), h ) ) )
        fb = [ f[0] ]
        for i in range( 1, len( xi ) ):
            ov = np.abs( np.conj( v[i-1] ).T @ v[i] )**2
            _, col = linear_sum_assignment( -ov )
            v[i] = v[i][:,col]
            f[i] = f[i][col]
            fb.append( f[i] )
        fb = np.array( fb )
        out[name] = {
            'xi' : xi.tolist(),
            'names' : branches.names( f[1], v[1], h ),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in fb.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( fb, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def table1( p ):
    # Frequencies (THz) of the model at the points of Table I (as
    # branches.at_points).
    def modes( h ):
        f, v = rocksalt.modes( p, q_cart( p['a'], h ) )
        return f[0], v[0]
    return branches.at_points( modes, branches.measured_points(
                                   rows( 'reid1970_table1.csv' ) ) )

def table1_rms( key = 'II' ):
    # rms relative deviation of a model of output/shellmodel.json from the
    # frequencies of Table I.
    f = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                    .read_text() )['models'][key]['table1']
    meas = [ x[4] for x in branches.measured_points(
        rows( 'reid1970_table1.csv' ) ) ]
    return float( np.sqrt( np.mean( ( np.array( f ) / meas - 1 )**2 ) ) )

def main():
    out = matutils.subdir( 'output', create = True )
    temps = ( 0.0, *range( 10, 100, 10 ), *range( 100, 1001, 25 ) )
    res = { 'a' : lattice_parameter(), 'models' : {} }
    for key, p in models().items():
        n = 100 if key == 'II' else 40
        curves, msd = analyse( p, n, [ max( t, 0.01 ) for t in temps ] )
        phonons.write_curves( out / f'vdos_reid{key}.txt',
                              { 'curves' : curves },
                              f'NaBr from shell model {key} of Reid et al. '
                              f'1970 ({n}^3 mesh)' )
        g, _ = rocksalt.modes( p, q_cart( p['a'], [ [ 0, 0, 0 ],
                                                    [ 1e-4, 0, 0 ] ] ) )
        res['models'][key] = {
            'parameters' : p, 'mesh' : n,
            'gamma' : { 'TO' : round( float( g[0][-1] ), 4 ),
                        'LO' : round( float( g[1][-1] ), 4 ) },
            'elastic_1e11_dyn_per_cm2' : elastic( p ),
            'sound' : sound( p ),
            'table1' : [ round( x, 3 ) for x in table1( p ) ],
            'msd' : { 'temperatures' : list( temps ),
                      **{ el : [ round( x, 6 ) for x in v ]
                          for el, v in msd.items() } },
            'bands' : bands( p ) }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
