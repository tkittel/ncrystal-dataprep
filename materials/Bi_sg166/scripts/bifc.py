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

# Phonons of Bi (two atoms in the rhombohedral cell, A7 structure) from the
# force constant models of H. G. Smith, Los Alamos Scientific Laboratory
# report LA-3773 (1967): the second-neighbour Born-von Karman model (Table
# 12) and the fourth-neighbour axially symmetric model (Table 13). The
# geometry is that of Table 6 (orthohexagonal axes: X binary, Z trigonal,
# lengths in units of a, gamma = c/a, atom 0 at Z = -u gamma), the force
# constant matrices those of Tables A-1 and A-2. The neighbours of the
# second atom follow by inversion, the self terms from translational
# invariance. Energies in eV, wave vectors in 1/Aa (Cartesian, X Y Z).

import csv
import functools

import numpy as np

from ncdataprep import matutils

AMU = 1.66053906660e-27     # kg
HBAR = 1.054571817e-34      # J s
EV = 1.602176634e-19        # J
KB = 1.380649e-23           # J/K
MASS = 208.98040 * AMU
S3 = np.sqrt( 3.0 )

# Smith, Table 1: cell (Aa) and u at 298K, the cell of the models.
A_H, C_H, U = 4.546, 11.862, 0.23398

def neighbours( a = A_H, c = C_H, u = U ):
    # Neighbours 1 to 18 of atom 0 (Smith, Table 6): number -> (position
    # relative to atom 0 in Aa, True if on the other sublattice).
    g = c / a
    z0 = -u * g
    p = { 1 : ( -0.5, S3 / 6, ( u - 1 / 3 ) * g ),
          2 : ( 0.0, -S3 / 3, ( u - 1 / 3 ) * g ),
          3 : ( 0.5, S3 / 6, ( u - 1 / 3 ) * g ),
          4 : ( -0.5, -S3 / 6, ( u - 2 / 3 ) * g ),
          5 : ( 0.5, -S3 / 6, ( u - 2 / 3 ) * g ),
          6 : ( 0.0, S3 / 3, ( u - 2 / 3 ) * g ),
          7 : ( 0.5, -S3 / 2, z0 ), 8 : ( 1.0, 0.0, z0 ),
          9 : ( 0.5, S3 / 2, z0 ), 10 : ( -0.5, S3 / 2, z0 ),
          11 : ( -1.0, 0.0, z0 ), 12 : ( -0.5, -S3 / 2, z0 ),
          13 : ( 0.5, -S3 / 6, ( -u + 1 / 3 ) * g ),
          14 : ( 0.0, S3 / 3, ( -u + 1 / 3 ) * g ),
          15 : ( -0.5, -S3 / 6, ( -u + 1 / 3 ) * g ),
          16 : ( -0.5, S3 / 6, ( -u - 1 / 3 ) * g ),
          17 : ( 0.0, -S3 / 3, ( -u - 1 / 3 ) * g ),
          18 : ( 0.5, S3 / 6, ( -u - 1 / 3 ) * g ) }
    return { k : ( a * ( np.array( v ) - ( 0, 0, z0 ) ), k <= 6 )
             for k, v in p.items() }

def lattice( a = A_H, c = C_H ):
    # Primitive translations (rows, Aa) and reciprocal vectors (rows, 1/Aa).
    t = a * np.array( [ [ 1, 0, 0 ], [ -0.5, S3 / 2, 0 ],
                        [ 0, -S3 / 3, -c / a / 3 ] ] )
    return t, 2 * np.pi * np.linalg.inv( t ).T

def _rot( r, ref ):
    # Rotation about Z taking the direction of ref (x, y) to that of r.
    t = np.arctan2( r[1], r[0] ) - np.arctan2( ref[1], ref[0] )
    c, s = np.cos( t ), np.sin( t )
    return np.array( [ [ c, -s, 0 ], [ s, c, 0 ], [ 0, 0, 1 ] ] )

def matrices( k ):
    # Force constant matrices (N/m) of the neighbours, from the constants k
    # (name -> value in 1e4 dyn/cm, names as printed by Smith). Those of a
    # shell follow from that of neighbour 2 (first shell) or 6 (second
    # shell) by the threefold rotation (Table A-1), the axially symmetric
    # ones are A n n + B (n along the bond, scaled to unit length in the XY
    # plane for the fourth shell, Table A-2).
    nb = neighbours()
    out = {}
    for shell, ref, members in ( ( '1', 2, ( 1, 2, 3 ) ),
                                 ( '2', 6, ( 4, 5, 6 ) ) ):
        m = np.array( [ [ k[f'{shell}K11'], 0, 0 ],
                        [ 0, k[f'{shell}K22'], k[f'{shell}K23'] ],
                        [ 0, k[f'{shell}K23'], k[f'{shell}K33'] ] ] )
        for i in members:
            R = _rot( nb[i][0], nb[ref][0] )
            out[i] = R @ m @ R.T
    if 'A3' in k:
        for i in range( 7, 13 ):
            n = nb[i][0] / np.linalg.norm( nb[i][0] )
            out[i] = k['A3'] * np.outer( n, n ) + k['B3'] * np.eye( 3 )
        for i in range( 13, 19 ):
            n = nb[i][0] / np.linalg.norm( nb[i][0][:2] )
            out[i] = k['A4'] * np.outer( n, n ) + k['B4'] * np.eye( 3 )
    return { i : 10.0 * m for i, m in out.items() }

def dynmat( k, q ):
    # Dynamical matrices (n, 6, 6) at wave vectors q (n, 3), in 1/s^2. The
    # force on atom 0 from a displacement of neighbour i is K_i (u_i - u_0).
    nb = neighbours()
    D = np.zeros( ( len( q ), 6, 6 ), complex )
    for i, K in matrices( k ).items():
        r, other = nb[i]
        ph = np.exp( 1j * q @ r )[:,None,None]
        if other:
            D[:,0:3,3:6] -= K * ph
            D[:,3:6,0:3] -= K * np.conj( ph )
        else:
            D[:,0:3,0:3] -= K * ph
            D[:,3:6,3:6] -= K * np.conj( ph )
        D[:,0:3,0:3] += K
        D[:,3:6,3:6] += K
    return D / MASS

def modes( k, q ):
    # Energies (eV, n x 6) and eigenvectors (n x 6 x 6, columns) at q.
    w2, v = np.linalg.eigh( dynmat( k, np.atleast_2d( q ) ) )
    return HBAR * np.sqrt( np.abs( w2 ) ) / EV * np.sign( w2 ), v

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def constants( model ):
    # Force constants of Smith's model '2nn' (Table 12) or '4nn' (Table 13).
    f = { '2nn' : 'smith1967_table12.csv', '4nn' : 'smith1967_table13.csv' }
    return { r['constant'] : float( r['value'] ) for r in table( f[model] ) }

# Directions of Smith (Tables 8 and 9, Fig. 10) and Yarnell et al.: the wave
# vector at z=1 (1/Aa), half the first reciprocal lattice vector along each.
def directions():
    return { 'Gamma-T' : np.array( [ 0, 0, 3 * np.pi / C_H ] ),
             'Gamma-K-X' : np.array( [ 2 * np.pi / A_H, 0, 0 ] ),
             'Gamma-X' : np.array( [ 0, 2 * np.pi / ( S3 * A_H ),
                                     -2 * np.pi / C_H ] ) }

@functools.cache
def mesh( model, n = 48 ):
    # Energies (eV, N x 6) and squared eigenvector components per axis
    # (N x 3 x 6, averaged over the two atoms) on an n^3 mesh shifted off
    # Gamma.
    _, B = lattice()
    f = ( np.stack( np.meshgrid( *[ np.arange( n ) ] * 3, indexing = 'ij' ),
                    -1 ).reshape( -1, 3 ) + 0.5 ) / n
    k = constants( model )
    E, P = [], []
    for i in range( 0, len( f ), 20000 ):
        e, v = modes( k, f[i:i + 20000] @ B )
        E.append( e )
        a = np.abs( v )**2
        P.append( 0.5 * ( a[:,0:3,:] + a[:,3:6,:] ) )
    return np.concatenate( E ), np.concatenate( P )

def displacements( model, T ):
    # Mean squared displacements (Aa^2) along X, Y and Z at temperature T.
    E, P = mesh( model )
    e = E * EV
    w = HBAR**2 / ( 2 * MASS * e ) / np.tanh( e / ( 2 * KB * T ) ) * 1e20
    return np.einsum( 'nm,nam->a', w, P ) / len( E )

def curve( model, de = 1e-4, emin = 1e-3 ):
    # VDOS curve (egrid (emin, emax), density) of the mesh as a histogram
    # with bins of de (eV), from emin (below which the histogram is noisy,
    # NCrystal extends it as E^2).
    E, _ = mesh( model )
    nb = int( np.ceil( E.max() / de ) )
    h, edges = np.histogram( E.ravel(), bins = nb, range = ( 0, nb * de ) )
    x = 0.5 * ( edges[1:] + edges[:-1] )
    keep = x >= emin
    x, h = x[keep], h[keep].astype( float )
    return ( float( x[0] ), float( x[-1] ) ), list( h / h.max() )
