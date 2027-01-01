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
# VDOS (histogram on a regular mesh) and msd (sum over the same mesh). Also
# monatomic hcp crystals (two atoms per cell, hcp_* below, general tensors
# to third neighbours or the modified axially symmetric model to sixth
# neighbours), with the same conventions.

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
    # energies, and no q near 0). The smallest cube of these cells that holds
    # all modes below a fortieth of the highest energy (the first bins of
    # curve) is made finer again, to at least 32 cells from q=0 to its faces
    # (else only a few shells of points fall in those bins).
    B = 2 * np.linalg.inv( PRIMITIVE[lattice] ).T
    return _mesh( lambda q: energies( shells, mass, q ), B, n, k, m )

def _mesh( f, B, n, k, m ):
    # Energies f(q) and weights on the mesh of mesh_energies, q in the units
    # of the reciprocal basis B (rows).
    rng = np.random.default_rng( 1 )
    F = _grid( np.arange( n ) / n - 0.5 )
    near = np.all( np.abs( F + 1e-9 ) < k / n, axis = 1 )
    Ff = _grid( np.arange( 2 * k * m ) / ( n * m ) - k / n )
    F = np.concatenate( ( F[~near] + rng.random( ( ( ~near ).sum(), 3 ) ) / n,
                          Ff + 0.5 / ( n * m ) ) )
    w = np.concatenate( ( np.full( ( ~near ).sum(), 1.0 ),
                          np.full( len( Ff ), 1.0 / m**3 ) ) ) / n**3
    def ev( F ):
        return np.concatenate( [ f( F[i:i+200000] @ B )
                                 for i in range( 0, len( F ), 200000 ) ] )
    E = ev( F )
    # Half width (in fine cells) of the smallest cube about q=0 holding each
    # fine cell.
    nc = ( ~near ).sum()
    c = np.full( len( F ), np.inf )
    c[nc:] = np.round( np.abs( F[nc:] ).max( axis = 1 ) * n * m + 0.5 )
    h = c[E.min( axis = 1 ) < E.max() / 40].max()
    r = int( np.ceil( 32 / h ) )
    if r > 1:
        low = c <= h
        Fs = ( F[low][:, None] + ( _grid( np.arange( r ) ) + 0.5 - 0.5 * r )
               / ( n * m * r ) ).reshape( -1, 3 )
        E = np.concatenate( ( E[~low], ev( Fs ) ) )
        w = np.concatenate( ( w[~low], np.repeat( w[low] / r**3, r**3 ) ) )
    return E, w

def vdos( Ew, de ):
    # VDOS of mesh energies and weights Ew (from mesh_energies or
    # hcp_mesh_energies) as a
    # histogram with bins of de (meV): bin centres (eV) and normalised
    # density (per eV).
    E, w = Ew
    edges = np.arange( 0.0, E.max() + de, de )
    h, _ = np.histogram( E, edges, weights = np.repeat( w[:, None],
                                                         E.shape[1], 1 ) )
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
    # Emax/npts, without the first (NCrystal extends the curve as E^2 below
    # the first point, so that point is the value of E^2 at the centre of its
    # bin, 27/28 of the mean over the bin).
    x, g = vdos( Ew, Ew[0].max() * ( 1 + 1e-9 ) / npts )
    g[1] *= 27 / 28
    return x[1:], g[1:]

# hcp: the frame of Table II of Wakabayashi, Scherm and Smith, Phys. Rev. B 25
# (1982) 5122: atom A at the origin, z along c, y along the lattice vector
# (0, a, 0), x towards the first neighbours (atom B at (a/sqrt3, 0, c/2)).
# Neighbours of A are given by a typical one of each shell (position in Aa,
# matrix in N/m as springs), the others follow from the site symmetry
# -6m2 of A. B is the image of A under inversion through their midpoint,
# so the neighbours of B are those of A at -r with the same matrices.

def hcp_lattice( a, c ):
    # Lattice vectors (rows, Aa) and the position of B.
    return ( np.array( [ [ 0, a, 0 ], [ a * np.sqrt( 3 ) / 2, a / 2, 0 ],
                         [ 0, 0, c ] ] ),
             np.array( [ a / np.sqrt( 3 ), 0, c / 2 ] ) )

def _hcp_ops():
    # The 12 operations of the site symmetry -6m2 of A: generated by the
    # threefold axis along z, the mirror z -> -z and the mirror y -> -y.
    t = 2 * np.pi / 3
    gen = [ np.array( [ [ np.cos( t ), -np.sin( t ), 0 ],
                        [ np.sin( t ), np.cos( t ), 0 ], [ 0, 0, 1 ] ] ),
            np.diag( [ 1.0, 1.0, -1.0 ] ), np.diag( [ 1.0, -1.0, 1.0 ] ) ]
    ops = [ np.eye( 3 ) ]
    while True:
        new = [ g @ o for g in gen for o in ops ]
        new = [ x for i, x in enumerate( new ) if not any(
            np.allclose( x, y ) for y in ops + new[:i] ) ]
        if not new:
            return ops
        ops += new

def hcp( a, c, shells ):
    # Model of the shells (typical neighbour r in Aa, matrix in N/m) for the
    # cell a, c (Aa): (bonds of A as (r, matrix, 0 for A or 1 for B), cell),
    # with checks that each neighbour is a site of the crystal and that each
    # matrix has the symmetry of its bond (and the transposed one at -r).
    L, b = hcp_lattice( a, c )
    bonds = {}
    for r0, phi0 in shells:
        # A neighbour of A at r on A is also one at -r, with the transposed
        # matrix (translation by -r).
        rp = [ ( g @ np.asarray( r0, dtype = float ), g @ phi0 @ g.T )
               for g in _hcp_ops() ]
        for r, p in list( rp ):
            if round( 2 * float( r[2] ) / c ) % 2 == 0:
                rp.append( ( -r, p.T ) )
        for r, p in rp:
            k = tuple( np.round( r, 6 ) )
            if k in bonds:
                assert np.allclose( bonds[k][1], p ), f'matrix of {r0} not'\
                    ' symmetric'
                continue
            s = round( 2 * float( r[2] ) / c ) % 2
            f = np.linalg.solve( L.T, r - s * b )
            assert np.allclose( f, np.round( f ), atol = 1e-6 ), \
                f'{r0} is not a site of the hcp crystal'
            if s == 1:
                assert np.allclose( p, p.T ), f'matrix of {r0} not symmetric'
            bonds[k] = ( r, p, s )
    return list( bonds.values() ), ( a, c )

def hcp_dynmat( model, mass, q ):
    # Dynamical matrices (shape (len(q),6,6), 1/s^2) at q (cartesian, 1/Aa,
    # with the 2pi), atoms A then B.
    bonds, _ = model
    q = np.atleast_2d( np.asarray( q, dtype = float ) )
    D = np.zeros( ( len( q ), 6, 6 ), dtype = complex )
    for r, p, s in bonds:
        for i, sign in ( ( 0, 1 ), ( 1, -1 ) ):
            j = ( i + s ) % 2
            e = np.exp( 1j * sign * ( q @ r ) )[:, None, None]
            D[:, 3*i:3*i+3, 3*i:3*i+3] += p
            D[:, 3*i:3*i+3, 3*j:3*j+3] -= p * e
    assert np.allclose( D, np.conj( np.swapaxes( D, 1, 2 ) ) ), \
        'dynamical matrix not hermitian'
    return D / ( mass * AMU )

def hcp_energies( model, mass, q ):
    # Phonon energies (meV, shape (len(q),6)) at q (cartesian, 1/Aa, with the
    # 2pi), for force constants in N/m and the mass in amu.
    ev = np.linalg.eigvalsh( hcp_dynmat( model, mass, q ) )
    assert ev.min() > -1e-6 * ev.max(), 'unstable force constants'
    return HBAR * np.sqrt( np.clip( ev, 0.0, None ) ) / MEV

def hcp_reciprocal( model ):
    # Reciprocal lattice vectors (rows, 1/Aa, with the 2pi).
    return 2 * np.pi * np.linalg.inv( hcp_lattice( *model[1] )[0] ).T

def hcp_mesh_energies( model, mass, n = 64, k = 8, m = 4 ):
    # Phonon energies (meV, shape (nq,6)) and weights (sum 1) on the mesh of
    # mesh_energies, for vdos, msd and curve.
    return _mesh( lambda q: hcp_energies( model, mass, q ),
                  hcp_reciprocal( model ), n, k, m )

def hcp_positions( a, c ):
    # Typical neighbours 1 to 6 of A (Aa), as in Table II of Wakabayashi et
    # al. 1982: B, A, B, A, B, A.
    s3 = np.sqrt( 3 )
    return { 1 : ( a / s3, 0, c / 2 ), 2 : ( 0, a, 0 ),
             3 : ( -2 * a / s3, 0, c / 2 ), 4 : ( 0, 0, c ),
             5 : ( 5 * a / ( 2 * s3 ), a / 2, c / 2 ), 6 : ( a * s3, 0, 0 ) }

def hcp_table2( a, c, p ):
    # Shells (for hcp) of force constants p (N/m) named as in Table II of
    # Wakabayashi et al. 1982: alpha1, beta1, gamma1, delta1 (first
    # neighbours), alpha2, beta2, gamma2, epsilon2, alpha3 to delta3, alpha4,
    # gamma4, and phi_r5, phi_t5, phi_r6, phi_t6 (axially symmetric). Missing
    # constants are zero, neighbours 4 to 6 only if given.
    g = lambda k: p.get( k, 0.0 ) # noqa: E731
    r = hcp_positions( a, c )
    out = [ ( r[1], np.array( [
                [ g( 'alpha1' ), 0, g( 'delta1' ) ], [ 0, g( 'beta1' ), 0 ],
                [ g( 'delta1' ), 0, g( 'gamma1' ) ] ] ) ),
            ( r[2], np.array( [
                [ g( 'alpha2' ), g( 'epsilon2' ), 0 ],
                [ -g( 'epsilon2' ), g( 'beta2' ), 0 ],
                [ 0, 0, g( 'gamma2' ) ] ] ) ),
            ( r[3], np.array( [
                [ g( 'alpha3' ), 0, g( 'delta3' ) ], [ 0, g( 'beta3' ), 0 ],
                [ g( 'delta3' ), 0, g( 'gamma3' ) ] ] ) ) ]
    if 'gamma4' in p:
        out.append( ( r[4], np.diag( [ g( 'alpha4' ), g( 'alpha4' ),
                                       g( 'gamma4' ) ] ) ) )
    out += [ axial( r[n], g( f'phi_r{n}' ), g( f'phi_t{n}' ) )
             for n in ( 5, 6 ) if f'phi_r{n}' in p ]
    return out

def hcp_mas( a, c, p ):
    # Shells (for hcp) of the modified axially symmetric model of DeWames,
    # Wolfram and Lehman, Phys. Rev. 138 (1965) A717: p[n] = ( K, C_Bx, C_Bz )
    # (N/m) for the neighbours n of hcp_positions, matrix K u u^T + diag(
    # C_Bx, C_Bx, C_Bz ) with u the unit vector of the bond (as written in
    # Table 3 Zr of Landolt-Boernstein III/13a, p. 177). For n = 4 only K +
    # C_Bz counts.
    r = hcp_positions( a, c )
    out = []
    for n, ( k, cx, cz ) in sorted( p.items() ):
        u = np.asarray( r[n], dtype = float )
        u = u / np.linalg.norm( u )
        out.append( ( r[n], k * np.outer( u, u ) + np.diag( [ cx, cx, cz ] ) ) )
    return out

# Branches of hcp models along the symmetry directions of measured
# dispersion: '[00xi]' (Gamma-A, xi in units of 2pi/c, A at 0.5), '[xi00]'
# (Gamma-M along x, units of the reciprocal lattice vector 4pi/(sqrt3 a), M
# at 0.5) and '[xixi0]' (Gamma-K-M along y, units of 4pi/a, K at 1/3, M at
# 0.5). Branches are named L, T, T(par) or T(perp) (polarised along the wave
# vector, across it, across it in the basal plane, along c) with A or O.

def hcp_q( model, direction, xi ):
    # Wave vectors (1/Aa, with the 2pi) at xi along direction.
    a, c = model[1]
    v = { '[00xi]' : ( 0, 0, 2 * np.pi / c ),
          '[xi00]' : ( 4 * np.pi / ( np.sqrt( 3 ) * a ), 0, 0 ),
          '[xixi0]' : ( 0, 4 * np.pi / a, 0 ) }[direction]
    return np.outer( np.atleast_1d( xi ), v )

def _hcp_axes( direction, branch ):
    # Axes (0 x, 1 y, 2 z) of the polarisation of branch: L and T(par) mix
    # along [xixi0], so both are taken as in the basal plane there.
    if direction == '[00xi]':
        return ( 2, ) if branch.startswith( 'L' ) else ( 0, 1 )
    if branch.endswith( '(perp)' ):
        return ( 2, )
    if direction == '[xixi0]':
        return ( 0, 1 )
    return ( 0, ) if branch.startswith( 'L' ) else ( 1, )

def hcp_modes( model, mass, q ):
    # Energies (meV, shape (len(q),6), ascending) and the axis (0 x, 1 y, 2
    # z) that holds most of the polarisation of each mode.
    ev, V = np.linalg.eigh( hcp_dynmat( model, mass, q ) )
    pol = np.abs( V[:, :3, :] )**2 + np.abs( V[:, 3:, :] )**2
    return ( HBAR * np.sqrt( np.clip( ev, 0.0, None ) ) / MEV,
             np.argmax( pol, axis = 1 ) )

def hcp_match( model, mass, points ):
    # Model energies (meV) for measured points (direction, branch, xi,
    # energy in meV): of the modes polarised as the branch, the one nearest
    # to the measured energy.
    out = []
    for d, b, xi, e in points:
        E, ax = hcp_modes( model, mass, hcp_q( model, d, xi ) )
        sel = E[0][ np.isin( ax[0], _hcp_axes( d, b ) ) ]
        out.append( sel[ np.argmin( np.abs( sel - e ) ) ] )
    return np.array( out )

def hcp_bands( model, mass, direction, xi ):
    # Branches (name -> energies in meV at xi, xi ascending from above 0)
    # along direction, followed through crossings by the overlap of the
    # eigenvectors at successive xi, named by their polarisation at xi[0]
    # (A below O within each polarisation). Degenerate branches (T along
    # [00xi]) are given once.
    q = hcp_q( model, direction, xi )
    ev, V = np.linalg.eigh( hcp_dynmat( model, mass, q ) )
    E = HBAR * np.sqrt( np.clip( ev, 0.0, None ) ) / MEV
    from scipy.optimize import linear_sum_assignment
    order = [ np.arange( 6 ) ]
    for i in range( 1, len( q ) ):
        ov = np.abs( np.conj( V[i - 1][:, order[-1]] ).T @ V[i] )**2
        order.append( linear_sum_assignment( -ov )[1] )
    E = np.array( [ E[i][o] for i, o in enumerate( order ) ] )
    pol = np.abs( V[0][:3] )**2 + np.abs( V[0][3:] )**2
    names = { '[00xi]' : ( 'T', 'T', 'L' ), '[xi00]' : ( 'L', 'T(par)',
                                                       'T(perp)' ),
              '[xixi0]' : ( 'T(par)', 'L', 'T(perp)' ) }[direction]
    out = {}
    for name in dict.fromkeys( names ):
        k = [ j for j in range( 6 ) if names[np.argmax( pol[:, j] )] == name ]
        k = sorted( k, key = lambda j: E[:, j].mean() )
        if direction == '[00xi]' and name == 'T':
            k = k[::2]
        for j, ao in zip( k, 'AO', strict = True ):
            out[ name[0] + ao + name[1:] ] = E[:, j]
    return out
