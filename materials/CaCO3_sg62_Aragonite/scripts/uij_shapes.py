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


# Displacements (uij, CIF convention, setting of the data file) at 293K of
# the sites of aragonite from phonondb and from the force constants of the
# Materials Project, on several meshes and with several lower cut-offs of
# the frequencies (imaginary modes are always left out), to show how much
# they depend on both. Summed over the irreducible wave vectors in chunks,
# so that dense meshes need little time and memory (checked against phonopy
# on the default mesh).

import json

import numpy as np
from phonons import candidates, info, sites

from ncdataprep import matutils, phonons

temperature = 293.0
lengths = ( 80.0, 120.0, 160.0, 240.0, 320.0 )
freq_mins = ( 0.05, 0.2, 0.5 )  # THz
THZ2EV = 4.135667696e-3
kB = 8.617333262e-5  # eV/K
HBAR2_2AMU = 1.054571817e-34**2 / ( 2 * 1.66053906660e-27 ) \
    / 1.602176634e-19 * 1e20  # eV Aa^2

def site_atoms( ph, rot, shift ):
    # {label: index in the primitive cell} of the sites, and the matrix A
    # (cell vectors as columns, Aa) of the setting of the data file.
    uc, prim = ph.unitcell, ph.primitive
    A = uc.cell.T @ rot
    out = {}
    for lbl, pos in sites.items():
        p = np.linalg.solve( uc.cell.T, A @ np.asarray( pos ) )
        d = uc.scaled_positions - p - shift
        d -= np.round( d )
        j = int( np.argmin( np.linalg.norm( d, axis = 1 ) ) )
        assert np.linalg.norm( d[j] ) < 0.03
        df = ( uc.positions[j] - prim.positions ) @ np.linalg.inv( prim.cell )
        out[lbl] = int( np.argmin( np.linalg.norm( df - np.round( df ),
                                                   axis = 1 ) ) )
    return out, A

def symmetry( ph ):
    # Operations of the space group of the primitive cell of phonopy: the
    # rotations (fractional), the same as cartesian matrices, and the atom
    # each atom goes to.
    import spglib
    prim = ph.primitive
    L, x = prim.cell, prim.scaled_positions
    s = spglib.get_symmetry( ( L, x, prim.numbers ), symprec = 1e-3 )
    out = []
    for R, tr in zip( s['rotations'], s['translations'], strict = True ):
        d = ( x @ R.T + tr )[:, None, :] - x[None, :, :]
        d -= np.round( d )
        perm = np.argmin( np.linalg.norm( d, axis = 2 ), axis = 1 )
        assert sorted( perm ) == list( range( len( x ) ) )
        out.append( ( R, L.T @ R @ np.linalg.inv( L.T ), perm ) )
    return out

def irreducible( mesh, ops ):
    # Wave vectors (fractional) of a Gamma-centred mesh, one of each set of
    # equivalent ones, and the number of wave vectors of each set.
    m = np.asarray( mesh )
    grid = np.indices( mesh ).reshape( 3, -1 ).T
    rep = np.arange( len( grid ) )
    for R, _, _ in ops:
        # q transforms with the inverse transpose of the rotation:
        g = np.rint( grid @ np.linalg.inv( R ) ).astype( int )
        assert np.allclose( g @ R, grid )
        rep = np.minimum( rep, np.ravel_multi_index( ( g % m ).T, mesh ) )
    first, count = np.unique( rep, return_counts = True )
    q = grid[first] / m
    return q - np.round( q ), count

def displacements( ph, mesh, atoms, chunk = 2000 ):
    # {freq_min: {k: cartesian displacement matrix of primitive atom k}} at
    # the temperature, on a Gamma-centred mesh, leaving out the modes below
    # freq_min (THz), and the number of imaginary modes (below -0.05 THz)
    # and lowest frequency. Only one wave vector of each set of equivalent
    # ones is calculated: the sum over a set is the average over the
    # operations g of R_g T_j R_g^T, with T_j the contribution of atom j =
    # g^-1(k) at that wave vector.
    ops = symmetry( ph )
    q, count = irreducible( mesh, ops )
    nat = len( ph.primitive )
    T = { f : np.zeros( ( nat, 3, 3 ) ) for f in freq_mins }
    nim, fmin = 0, np.inf
    for i in range( 0, len( q ), chunk ):
        ph.run_qpoints( q[i:i+chunk], with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies, ph.qpoints.eigenvectors
        n = count[i:i+chunk]
        nim += int( ( n[:, None] * ( f < -0.05 ) ).sum() )
        fmin = min( fmin, float( f.min() ) )
        E = np.abs( f ) * THZ2EV
        with np.errstate( divide = 'ignore', invalid = 'ignore' ):
            w0 = n[:, None] / E / np.tanh( E / ( 2 * kB * temperature ) )
        e = ev.reshape( len( f ), nat, 3, -1 )
        for fm in freq_mins:
            w = np.where( f > fm, w0, 0.0 )
            T[fm] += np.einsum( 'qjam,qjbm,qm->jab', e, e.conj(), w,
                                optimize = True ).real
    m = ph.primitive.masses
    out = {}
    for fm, Tj in T.items():
        out[fm] = {}
        for k in atoms:
            S = np.mean( [ Rc @ Tj[np.flatnonzero( perm == k )[0]] @ Rc.T
                           for _, Rc, perm in ops ], axis = 0 )
            out[fm][k] = HBAR2_2AMU / m[k] / np.prod( mesh ) * S
    return out, nim, fmin

def cif_uij( Uc, A ):
    # uij (CIF convention: U11 U22 U33 U12 U13 U23) in the cell A.
    Ainv = np.linalg.inv( A )
    Ninv = np.diag( 1.0 / np.linalg.norm( Ainv, axis = 1 ) )
    U = Ninv @ Ainv @ Uc @ Ainv.T @ Ninv
    return [ float( f'{U[a, b]:.6g}' ) for a, b in
             ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) ) ]

def check( ph, mesh, atoms, U ):
    # Against the thermal displacements of phonopy itself.
    ph.run_mesh( mesh, with_eigenvectors = True, is_mesh_symmetry = False,
                 is_gamma_center = True )
    ph.run_thermal_displacement_matrices( temperatures = [ temperature ],
                                          freq_min = freq_mins[0] )
    ref = ph.thermal_displacement_matrices.thermal_displacement_matrices[0]
    dev = max( np.abs( U[k] - ref[k] ).max() for k in atoms )
    print( f'deviation from phonopy on {mesh}: {dev:.1e} Aa^2' )
    assert dev < 1e-7

def main():
    res = {}
    for key, ph, _ in candidates():
        rot, shift = phonons.match_setting( ph, info() )
        atoms, A = site_atoms( ph, rot, shift )
        res[key] = []
        for length in lengths:
            mesh = phonons.mesh_numbers( ph, length )
            U, nim, fmin = displacements( ph, mesh, atoms.values() )
            if length == lengths[0]:
                check( ph, mesh, atoms.values(), U[freq_mins[0]] )
            print( f'{key} {mesh}: {nim} imaginary modes, lowest {fmin:.3f}'
                   ' THz', flush = True )
            res[key].append( {
                'mesh' : mesh, 'n_imaginary' : nim,
                'fraction_imaginary' : round( nim / np.prod( mesh ) / 3
                                              / len( ph.primitive ), 5 ),
                'min_frequency_THz' : round( fmin, 4 ),
                'uij' : { str( fm ) : { lbl : cif_uij( U[fm][k], A )
                                        for lbl, k in atoms.items() }
                          for fm in freq_mins } } )
    out = matutils.subdir( 'output' )
    ( out / 'uij_shapes.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
