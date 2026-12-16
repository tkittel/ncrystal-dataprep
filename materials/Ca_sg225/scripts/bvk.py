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

# Born-von Karman models of monatomic cubic crystals (fcc, bcc) from tables
# of atomic force constants (one 3x3 matrix per neighbour shell, in N/m, as
# springs: positive for a stiff first shell), so that M w^2 is an
# eigenvalue of sum_n Phi_n (1 - cos q.r_n). Energies at chosen q, and the
# VDOS (histogram on a regular mesh) and msd (sum over the same mesh).
# Shared by the materials with such tables (identical copies).

import itertools

import numpy as np

AMU = 1.66053906660e-27 # kg
HBAR = 1.054571817e-34 # J s
KB = 1.380649e-23 # J/K
MEV = 1.602176634e-22 # J

# Primitive vectors in units of a/2, as rows.
PRIMITIVE = { 'fcc' : np.array( [ [ 0, 1, 1 ], [ 1, 0, 1 ], [ 1, 1, 0 ] ] ),
              'bcc' : np.array( [ [ -1, 1, 1 ], [ 1, -1, 1 ],
                                  [ 1, 1, -1 ] ] ) }

def _ops():
    # The 48 operations of the cubic point group (signed permutations).
    out = []
    for p in itertools.permutations( range( 3 ) ):
        for s in itertools.product( ( 1, -1 ), repeat = 3 ):
            R = np.zeros( ( 3, 3 ) )
            R[ range( 3 ), p ] = s
            out.append( R )
    return out

def shell( r, **c ):
    # Force constant matrix of the neighbour at r (units a/2) from the
    # components given (xx, yy, zz, xy, xz, yz as in the tables), completed
    # with those equal by symmetry (e.g. yy=xx for r=(1,1,0)). Returns
    # (r, matrix).
    idx = { 'xx' : ( 0, 0 ), 'yy' : ( 1, 1 ), 'zz' : ( 2, 2 ),
            'xy' : ( 0, 1 ), 'xz' : ( 0, 2 ), 'yz' : ( 1, 2 ) }
    phi, known = np.zeros( ( 3, 3 ) ), np.zeros( ( 3, 3 ), dtype = bool )
    for k, v in c.items():
        i, j = idx[k]
        phi[i, j] = phi[j, i] = v
        known[i, j] = known[j, i] = True
    r = np.asarray( r, dtype = float )
    for R in ( R for R in _ops() if np.allclose( R @ r, r ) ):
        p, P = R @ phi @ R.T, np.abs( R )
        k = ( P @ known @ P.T ) > 0.5
        new = k & ~known
        phi[new], known = p[new], known | k
    return r, phi

def axial( r, radial, tangential ):
    # Force constant matrix of an axially symmetric bond to r (units a/2).
    r = np.asarray( r, dtype = float )
    u = r / np.linalg.norm( r )
    return r, ( ( radial - tangential ) * np.outer( u, u )
                + tangential * np.eye( 3 ) )

def neighbours( shells ):
    # All neighbours (positions in units a/2, matrices) of the shells, with a
    # check that each matrix has the symmetry of its bond.
    rs, phis = [], []
    for r, phi in shells:
        seen = {}
        for R in _ops():
            k = tuple( int( x ) for x in np.round( R @ r ) )
            p = R @ phi @ R.T
            if k in seen:
                assert np.allclose( seen[k], p ), f'matrix of {r} not symmetric'
            else:
                seen[k] = p
        rs += list( seen )
        phis += list( seen.values() )
    return np.array( rs, dtype = float ), np.array( phis )

def energies( shells, mass, q ):
    # Phonon energies (meV, shape (len(q),3)) at q (cartesian, in units of
    # 2pi/a), for force constants in N/m and the mass in amu.
    rs, phis = neighbours( shells )
    w = 1.0 - np.cos( np.pi * np.asarray( q, dtype = float ) @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * AMU )
    ev = np.linalg.eigvalsh( D )
    assert ev.min() > -1e-6 * ev.max(), 'unstable force constants'
    return HBAR * np.sqrt( np.clip( ev, 0.0, None ) ) / MEV

def _grid( f ):
    return np.stack( np.meshgrid( f, f, f, indexing = 'ij' ), -1
                    ).reshape( -1, 3 )

def mesh_energies( shells, mass, lattice, n = 64, k = 8, m = 4 ):
    # Phonon energies (meV, shape (nq,3)) and weights (sum 1) on a jittered
    # n^3 mesh of the Brillouin zone (a random point in each cell, fixed
    # seed, against aliasing with histogram bins), with the (2k)^3 cells
    # nearest to q=0 replaced by the centres of a mesh m times finer (low
    # energies, and no q near 0).
    rng = np.random.default_rng( 1 )
    B = 2 * np.linalg.inv( PRIMITIVE[lattice] ).T
    F = _grid( np.arange( n ) / n - 0.5 )
    near = np.all( np.abs( F + 1e-9 ) < k / n, axis = 1 )
    Ff = _grid( np.arange( 2 * k * m ) / ( n * m ) - k / n )
    F = np.concatenate( ( F[~near] + rng.random( ( ( ~near ).sum(), 3 ) ) / n,
                          Ff + 0.5 / ( n * m ) ) )
    w = np.concatenate( ( np.full( ( ~near ).sum(), 1.0 ),
                          np.full( len( Ff ), 1.0 / m**3 ) ) ) / n**3
    E = np.concatenate( [ energies( shells, mass, F[i:i+200000] @ B )
                          for i in range( 0, len( F ), 200000 ) ] )
    return E, w

def vdos( Ew, de ):
    # VDOS of mesh energies and weights Ew (from mesh_energies) as a
    # histogram with bins of de (meV): bin centres (eV) and normalised
    # density (per eV).
    E, w = Ew
    edges = np.arange( 0.0, E.max() + de, de )
    h, _ = np.histogram( E, edges, weights = np.repeat( w[:, None], 3, 1 ) )
    x = 0.5 * ( edges[1:] + edges[:-1] ) * 1e-3
    return x, h / ( h.sum() * de * 1e-3 )

def msd( Ew, mass, T ):
    # Mean squared displacement per direction (Aa^2) at temperature T (K) of
    # the modes of mesh energies and weights Ew (from mesh_energies), with
    # zero point motion.
    E, w = Ew
    e = E * MEV
    u = HBAR**2 / ( 2 * mass * AMU * e ) / np.tanh( e / ( 2 * KB * T ) )
    return 1e20 * ( u.mean( axis = 1 ) * w ).sum()

def curve( Ew, npts = 200 ):
    # VDOS curve for a data file from mesh energies and weights Ew: bins of
    # Emax/npts, without the first (NCrystal extends the curve as E^2).
    x, g = vdos( Ew, Ew[0].max() * ( 1 + 1e-9 ) / npts )
    return x[1:], g[1:]
