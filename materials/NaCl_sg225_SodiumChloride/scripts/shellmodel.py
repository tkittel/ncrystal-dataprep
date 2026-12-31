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




# Phonons of the shell models of G. Raunio and S. Rolandson, Phys. Rev. B 2
# (1970) 2098, fitted to the phonon frequencies of NaCl measured by Raunio,
# Almqvist and Stedman (Phys. Rev. 178 (1969) 1496) by inelastic neutron
# scattering at 80K. Parameters of the NaCl columns of their Table I, with
# the erratum of Phys. Rev. B 6 (1972) 2511 (A11 and A22, B11 and B22
# exchanged), in the notation of Buyers 1967 as ncdataprep.rocksalt takes
# them: A=A12, A1=A11, B1=B11 (Na-Na), A2=A22, B2=B22 (Cl-Cl), all in
# e^2/2v with v=2r0^3 the volume of the primitive cell, polarisabilities
# from 1e-24 cm^3 to units of v. The tangential nearest neighbour constant
# B12 is fixed by the equilibrium of the lattice, B12 = -(2/3) alpha_M Z^2
# - 2 (B11 + B22) (alpha_M: Madelung constant 1.74756, from the balance of
# the Coulomb and short-range forces at r0), and the equations of motion
# take B12 + B'' (B'': non-central nearest neighbour forces). Computed at
# the nearest neighbour distance r0 of the table: the frequencies at
# Gamma, the elastic constants, the frequencies at the measured points
# (branches.measured_points), the sound velocities, the branches along
# [q00], [qq0] and [qqq] with their names, VDOS per element and msd
# against the temperature. Model 2, the one the authors used for their
# frequency spectrum, on a finer mesh. Meshes are centred at Gamma and
# reduced by the cubic symmetry, which keeps the curves smooth at low
# energies. Also the shell model II of Schmunk and Winder 1970, fitted to
# the dispersion at 300K (key schmunk2).

import json

import branches
import NCrystal as NC
import numpy as np
from scipy.optimize import linear_sum_assignment

from ncdataprep import matutils, phonons, rocksalt

KB = 8.617333262e-5 # [eV/K]
MADELUNG = 1.747565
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
# Rows of the table as printed, and where the erratum puts them.
ERRATUM = { 'A11' : 'A22', 'A22' : 'A11', 'B11' : 'B22', 'B22' : 'B11' }

def table():
    # {model: {parameter: value}} of the NaCl columns of Table I, with the
    # erratum applied (empty cells as 0, r0 of model 1 for all).
    out = {}
    for r in branches.rows( 'raunio1970_table1.csv' ):
        k = ERRATUM.get( r['parameter'], r['parameter'] )
        for m in ( '1', '2', '3' ):
            out.setdefault( m, {} )[k] = ( float( r[f'model{m}'] )
                                           if r[f'model{m}'] else 0.0 )
    for t in out.values():
        t['r0'] = out['1']['r0']
    return out

def models():
    # {model: parameters for rocksalt}.
    m = [ NC.atomDB( el ).averageMassAMU() for el in ( 'Na', 'Cl' ) ]
    out = {}
    for key, t in table().items():
        a = 2 * t['r0']
        v = a**3 / 4
        b12 = -2 / 3 * MADELUNG * t['Z']**2 - 2 * ( t['B11'] + t['B22'] )
        out[key] = {
            'el1' : 'Na', 'el2' : 'Cl', 'a' : a, 'A' : t['A12'],
            'B' : b12 + t['B\'\''], 'A1' : t['A11'], 'B1' : t['B11'],
            'A2' : t['A22'], 'B2' : t['B22'], 'Z' : t['Z'],
            'alpha1' : t['alpha1'] / v, 'd1' : t['d1'],
            'alpha2' : t['alpha2'] / v, 'd2' : t['d2'],
            'm1' : m[0], 'm2' : m[1], 'B12' : round( b12, 4 ) }
    return out

def schmunk():
    # Parameters for rocksalt of the shell model II of Schmunk and Winder
    # 1970 (Table 2), fitted to the dispersion at 300K, in the notation of
    # Cowley et al. 1963 that rocksalt takes (A' and B' between Na, A'' and
    # B'' between Cl, alpha in units of v, B including the non-central
    # forces, as printed), at the lattice constant at 295K of Fugate and
    # Schuele 1966 (Table 1). Checked: it gives their C11, C12, C44.
    m = [ NC.atomDB( el ).averageMassAMU() for el in ( 'Na', 'Cl' ) ]
    t = { r['parameter'] : r['II'] for r in branches.rows(
        'schmunk1970_table2.csv' ) }
    a = float( next( r['T295'] for r in branches.rows(
        'fugate1966_table1.csv' ) if r['quantity'] == 'a_AA' ) )
    names = { 'A' : 'A', 'B' : 'B', 'A1' : "A'", 'B1' : "B'", 'A2' : "A''",
              'B2' : "B''", 'Z' : 'Z', 'alpha1' : 'alpha1', 'd1' : 'd1',
              'alpha2' : 'alpha2', 'd2' : 'd2' }
    return { 'el1' : 'Na', 'el2' : 'Cl', 'a' : a, 'm1' : m[0], 'm2' : m[1],
             **{ k : float( t[v] ) for k, v in names.items() } }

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

def analyse( p, n, temps, de = 0.0002, sigma = 0.0002, chunk = 400 ):
    # Partial VDOS of Na and Cl (normalised to 1/eV, Gaussian broadening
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
    if E.min() <= 0:
        raise SystemExit( f'unstable model (lowest frequency {E.min()} eV)' )
    w = np.concatenate( w, axis = 1 ) * cnt[None,:,None]
    E, w = E.ravel(), w.reshape( 2, -1 )
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves, msd = { 'egrid' : egrid }, {}
    for k, el in enumerate( ( 'Na', 'Cl' ) ):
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

def points( p ):
    # Frequencies (THz) of the model at the measured points.
    def modes( h ):
        f, v = rocksalt.modes( p, q_cart( p['a'], h ) )
        return f[0], v[0]
    return branches.at_points( modes, branches.measured_points() )

def main():
    out = matutils.subdir( 'output', create = True )
    temps = ( 0.0, *range( 10, 100, 10 ), *range( 100, 1001, 25 ) )
    res = { 'models' : {} }
    for key, p in { **models(), 'schmunk2' : schmunk() }.items():
        n = 100 if key in ( '2', 'schmunk2' ) else 40
        curves, msd = analyse( p, n, [ max( t, 0.01 ) for t in temps ] )
        name = f'vdos_{key}.txt' if key == 'schmunk2' else \
            f'vdos_raunio{key}.txt'
        phonons.write_curves( out / name, { 'curves' : curves },
                              f'NaCl from shell model II of Schmunk and '
                              f'Winder 1970 ({n}^3 mesh)'
                              if key == 'schmunk2' else
                              f'NaCl from shell model {key} of Raunio and '
                              f'Rolandson 1970 ({n}^3 mesh)' )
        g, _ = rocksalt.modes( p, q_cart( p['a'], [ [ 0, 0, 0 ],
                                                    [ 1e-4, 0, 0 ] ] ) )
        res['models'][key] = {
            'parameters' : p, 'mesh' : n,
            'gamma' : { 'TO' : round( float( g[0][-1] ), 4 ),
                        'LO' : round( float( g[1][-1] ), 4 ) },
            'elastic_GPa' : elastic( p ),
            'sound' : sound( p ),
            'points' : [ round( x, 4 ) for x in points( p ) ],
            'msd' : { 'temperatures' : list( temps ),
                      **{ el : [ round( x, 6 ) for x in v ]
                          for el, v in msd.items() } },
            'bands' : bands( p ) }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
