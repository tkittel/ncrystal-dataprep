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

# Born-von Karman model of the diamond structure (two atoms per primitive
# cell, an extension of ncdataprep.bvk, which has monatomic cubic lattices
# only), from the force constants of Flensburg and Stewart (Phys. Rev. B 60
# (1999) 284, Table I, sixth neighbours, in N/m, as springs: positive for a
# stiff first shell), in the notation of Herman (1959). Positions are in
# units of a/4, with atom A at the origin and the atoms B at odd coordinates
# with a sum of 3 modulo 4 (B at (1,1,1)). Energies at chosen q from the
# dynamical matrix, and force constants for phonopy (for the VDOS, the
# displacements and the branches, as for the DFT phonons).

import itertools

import numpy as np

from ncdataprep.bvk import AMU, HBAR, MEV

# The representative neighbour of each shell and the components of its
# matrix (row-major, 'name' or '-name'). The assignment of the symbols of
# Herman to components was found by testing all those allowed by symmetry
# against Tables II and III of Flensburg and Stewart (see README.md).
SHELLS = (
    ( ( 1, 1, 1 ), ( ( 'alpha', 'beta', 'beta' ), ( 'beta', 'alpha', 'beta' ),
                     ( 'beta', 'beta', 'alpha' ) ) ),
    ( ( 2, 2, 0 ), ( ( 'mu', 'nu', 'delta' ), ( 'nu', 'mu', 'delta' ),
                     ( '-delta', '-delta', 'lambda' ) ) ),
    ( ( -3, -1, -1 ), ( ( "lambda'", "delta'", "delta'" ),
                        ( "delta'", "mu'", "nu'" ),
                        ( "delta'", "nu'", "mu'" ) ) ),
    ( ( 4, 0, 0 ), ( ( "lambda''", 0, 0 ), ( 0, "mu''", 0 ),
                     ( 0, 0, "mu''" ) ) ),
    ( ( 3, 3, 1 ), ( ( "mu'''", "nu'''", "delta'''" ),
                     ( "nu'''", "mu'''", "delta'''" ),
                     ( "delta'''", "delta'''", "lambda'''" ) ) ),
    ( ( 4, 2, 2 ), ( ( "lambda''''", "gamma''''", "gamma''''" ),
                     ( "delta''''", "mu''''", "nu''''" ),
                     ( "delta''''", "nu''''", "mu''''" ) ) ) )

def _signed_permutations():
    out = []
    for p in itertools.permutations( range( 3 ) ):
        for s in itertools.product( ( 1, -1 ), repeat = 3 ):
            R = np.zeros( ( 3, 3 ), dtype = int )
            R[ range( 3 ), p ] = s
            out.append( R )
    return out

# The 48 operations of the cubic point group, and the 24 of the site
# symmetry (-43m), which map the four first neighbours onto each other. The
# others map A onto B (with a translation).
OH = _signed_permutations()
_first = { ( 1, 1, 1 ), ( 1, -1, -1 ), ( -1, 1, -1 ), ( -1, -1, 1 ) }
TD = [ R for R in OH if { tuple( R @ v ) for v in _first } == _first ]

def is_b( r ):
    return all( x % 2 for x in r ) and sum( r ) % 4 == 3

def is_a( r ):
    return all( x % 2 == 0 for x in r ) and sum( r ) % 4 == 0

def shells( fc ):
    # (representative, matrix) of each shell from the force constants fc
    # {symbol: value in N/m}.
    def val( c ):
        if c == 0:
            return 0.0
        return -fc[c[1:]] if c.startswith( '-' ) else fc[c]
    return [ ( np.array( r ), np.array( [ [ val( c ) for c in row ]
                                          for row in m ] ) )
             for r, m in SHELLS ]

def _put( got, k, p, r ):
    # Matrix p of the neighbour k (of the shell of r) into got, or a check
    # that it is the one already there.
    if k in got:
        assert np.allclose( got[k], p ), f'shell of {r} not symmetric'
    else:
        got[k] = p

def neighbours( shell_list ):
    # {r: matrix} of all neighbours of atom A (r a tuple in units a/4), with
    # checks: each shell complete, the matrices consistent with the symmetry
    # (site operations, and for neighbours on the same sublattice those
    # exchanging the sublattices, phi(r) = (R phi R^T)^T, and phi(-r) =
    # phi(r)^T), and those of neighbours B symmetric.
    out = {}
    for r, phi in shell_list:
        same = is_a( r )
        assert same or is_b( r )
        got = {}
        for R in OH:
            k = tuple( int( x ) for x in R @ r )
            if any( R is T for T in TD ):
                _put( got, k, R @ phi @ R.T, r )
            elif same:
                _put( got, k, ( R @ phi @ R.T ).T, r )
        if same:
            for k, p in got.items():
                assert np.allclose( got[tuple( -x for x in k )], p.T )
        else:
            assert np.allclose( phi, phi.T )
        n2 = int( r @ r )
        rng = range( -5, 6 )
        full = { v for v in itertools.product( rng, rng, rng )
                 if sum( x * x for x in v ) == n2
                 and ( is_a( v ) if same else is_b( v ) ) }
        assert full == set( got ), f'shell of {r} incomplete'
        out.update( got )
    return out

def energies( nb, mass, q ):
    # Phonon energies (meV, shape (len(q),6), sorted) at q (cartesian, in
    # units of 2pi/a) of the neighbours nb (from neighbours()), mass in amu.
    q = np.atleast_2d( np.asarray( q, dtype = float ) )
    D = np.zeros( ( len( q ), 6, 6 ), dtype = complex )
    tot = sum( nb.values() )
    D[:, :3, :3] = tot
    D[:, 3:, 3:] = tot
    for r, phi in nb.items():
        ph = np.exp( 0.5j * np.pi * ( q @ np.asarray( r, dtype = float ) ) )
        if is_a( r ):
            D[:, :3, :3] -= ph[:, None, None] * phi
            D[:, 3:, 3:] -= np.conj( ph )[:, None, None] * phi
        else:
            D[:, :3, 3:] -= ph[:, None, None] * phi
    D[:, 3:, :3] = np.conj( np.transpose( D[:, :3, 3:], ( 0, 2, 1 ) ) )
    ev = np.linalg.eigvalsh( D / ( mass * AMU ) )
    assert ev.min() > -1e-6 * ev.max(), 'unstable force constants'
    return HBAR * np.sqrt( np.clip( ev, 0.0, None ) ) / MEV

def phonopy_model( nb, a, mass, n = 3 ):
    # A phonopy object of the model: conventional cell (8 atoms, origin
    # choice 1 of Fd-3m, a in Aa) with the fcc primitive cell, force
    # constants (phonopy convention: second derivatives of the energy, in
    # eV/Aa^2) of an n x n x n supercell of the conventional cell (n=3 holds
    # the sixth neighbours without overlapping images).
    from phonopy import Phonopy
    from phonopy.structure.atoms import PhonopyAtoms
    fcc = np.array( [ [ 0, 0, 0 ], [ 0, .5, .5 ], [ .5, 0, .5 ],
                      [ .5, .5, 0 ] ] )
    pos = np.concatenate( ( fcc, fcc + 0.25 ) )
    uc = PhonopyAtoms( symbols = [ 'Si' ] * 8, cell = np.eye( 3 ) * a,
                       scaled_positions = pos, masses = [ mass ] * 8 )
    ph = Phonopy( uc, supercell_matrix = np.eye( 3, dtype = int ) * n,
                  primitive_matrix = 'F' )
    sc = ph.supercell
    # positions in units of a/4, and the sublattice of each atom:
    P = np.rint( sc.scaled_positions * 4 * n ).astype( int )
    L = 4 * n
    sub_b = np.array( [ is_b( tuple( p ) ) for p in P ] )
    jnm = 1.0 / 1.602176634e-19 * 1e-20 # N/m in eV/Aa^2
    N = len( P )
    fc = np.zeros( ( N, N, 3, 3 ) )
    for i in range( N ):
        d = P - P[i]
        d -= L * np.rint( d / L ).astype( int )
        for j in range( N ):
            if i == j:
                continue
            r = tuple( int( x ) for x in d[j] )
            # neighbours of B are those of A with -r:
            key = tuple( -x for x in r ) if sub_b[i] else r
            if key in nb:
                fc[i, j] = -nb[key] * jnm
        fc[i, i] = -fc[i].sum( axis = 0 )
    ph.force_constants = fc
    return ph

def mesh_energies( nb, mass, n = 48, k = 6, m = 4 ):
    # Phonon energies (meV, shape (nq,6)) and weights (sum 1) on a jittered
    # n^3 mesh of the Brillouin zone of the fcc lattice, with the (2k)^3
    # cells nearest to q=0 replaced by the centres of a mesh m times finer,
    # as bvk.mesh_energies.
    rng = np.random.default_rng( 1 )
    B = 2 * np.linalg.inv( np.array( [ [ 0, 1, 1 ], [ 1, 0, 1 ],
                                       [ 1, 1, 0 ] ], dtype = float ) ).T
    def grid( f ):
        return np.stack( np.meshgrid( f, f, f, indexing = 'ij' ), -1
                        ).reshape( -1, 3 )
    F = grid( np.arange( n ) / n - 0.5 )
    near = np.all( np.abs( F + 1e-9 ) < k / n, axis = 1 )
    Ff = grid( np.arange( 2 * k * m ) / ( n * m ) - k / n )
    F = np.concatenate( ( F[~near] + rng.random( ( ( ~near ).sum(), 3 ) ) / n,
                          Ff + 0.5 / ( n * m ) ) )
    w = np.concatenate( ( np.full( ( ~near ).sum(), 1.0 ),
                          np.full( len( Ff ), 1.0 / m**3 ) ) ) / n**3
    E = np.concatenate( [ energies( nb, mass, F[i:i+20000] @ B )
                          for i in range( 0, len( F ), 20000 ) ] )
    return E, w

def debye_frequencies( Ew, ns ):
    # Equivalent Debye frequencies nu_D(n) (THz) of mesh energies and weights
    # Ew (from mesh_energies), as in Table II of Flensburg and Stewart:
    # ((n+3)/3 M_n)^(1/n), and exp(1/3 + <ln nu>) for n=0.
    E, w = Ew
    nu = E / 4.135667696
    W = np.repeat( w[:, None], E.shape[1], 1 ) / E.shape[1]
    sel = nu > 0
    out = {}
    for n in ns:
        if n == 0:
            out[n] = float( np.exp( 1 / 3 + ( W[sel] * np.log( nu[sel] ) )
                                    .sum() / W[sel].sum() ) )
        else:
            out[n] = float( ( ( n + 3 ) / 3 * ( W[sel] * nu[sel]**n ).sum()
                              / W[sel].sum() )**( 1 / n ) )
    return out
