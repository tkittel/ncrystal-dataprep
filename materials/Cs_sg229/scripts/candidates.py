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



# Phonons of the candidates for scripts/produce.py and scripts/plots.py:
# Born-von Karman force constants fitted to measured phonons (Mizuki and
# Stassis 1986 at 280K, Nuecker and Buchenau 1985 at 290 and 100K, from
# input/), force constants of the own DFPT (output/dfpt_<a>.tar.xz,
# scripts/dft.py), of machine-learned potentials (output/mlip_<model>/,
# scripts/mlip.py), both at the cells calculated, and of the Materials
# Project (mp-1, pheasy, at its own cell), as phonopy objects, and their
# energies on a mesh of the Brillouin zone (as ncdataprep.bvk.mesh_energies,
# for bvk.vdos, bvk.msd and bvk.curve). Energies at other cells are
# interpolated mode by mode between the two cells, linearly in ln(E) against
# ln(V).

import csv
import functools
import json
import lzma
import tarfile
import tempfile

import numpy as np

from ncdataprep import bvk, matutils, phonons, qe

MASS = 132.90545196
CELLS = ( 6.045, 6.160 )
THZ = 4.135667696 # meV per THz

# Neighbours of the shells of a bcc lattice (units a/2), numbered as in the
# tables of force constants. Neither publication states them: with these,
# and M w^2 an eigenvalue of sum Phi (1 - cos q.r) (ncdataprep.bvk), the
# force constants of Mizuki and Stassis reproduce their Table I and elastic
# constants, and those of Nuecker and Buchenau their Table III (see
# README.md).
NEIGHBOUR = { '1' : ( 1, 1, 1 ), '2' : ( 2, 0, 0 ), '3' : ( 2, 2, 0 ),
              '4' : ( 3, 1, 1 ), '5' : ( 2, 2, 2 ), '6' : ( 4, 0, 0 ),
              '7' : ( 3, 3, 1 ) }
BVK = ( 'mizuki', 'nucker290', 'nucker100' )

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

@functools.cache
def shells( key ):
    # Force constant matrices (N/m) of a Born-von Karman model of BVK: Table
    # II of Mizuki and Stassis (280K), or Table II of Nuecker and Buchenau at
    # 290 or 100K (dyn/cm, components as 1XX, 4YZ, ...). The row printed
    # 2XY by Nuecker and Buchenau, zero by symmetry for a neighbour at
    # (2,0,0), is 2YY. Their 50K set is not used (3XY, see README.md).
    out = {}
    if key == 'mizuki':
        rows = [ ( r['constant'], r['value'] )
                 for r in table( 'mizuki1986_table2.csv' )
                 if r['constant'][0].isdigit() ]
    else:
        col = f'T{key.removeprefix( "nucker" )}K'
        rows = [ ( '2YY' if r['constant'] == '2XY' else r['constant'], r[col] )
                 for r in table( 'nucker1985_table2.csv' ) ]
    for c, v in rows:
        out.setdefault( c[0], {} )[c[1:].lower()] = 1e-3 * float( v )
    return [ bvk.shell( NEIGHBOUR[n], **c ) for n, c in sorted( out.items() ) ]

def dft_settings():
    return json.loads( ( matutils.subdir( 'output' ) / 'dft.json' )
                       .read_text() )

@functools.cache
def phonopy_of( source, a ):
    # Phonopy object of a source ('dfpt' or a model of scripts/mlip.py) at
    # one of the cells calculated, or of 'mp' (a ignored).
    out = matutils.subdir( 'output' )
    if source == 'mp':
        return phonons.load_mp( matutils.subdir( 'input' )
                                / 'mp-1_force_constants.json.xz' )
    if source == 'dfpt':
        with tempfile.TemporaryDirectory() as d:
            with tarfile.open( out / f'dfpt_{a:.3f}.tar.xz' ) as t:
                t.extractall( d, filter = 'data' )
            return qe.phonopy_from_fc( d, dft_settings()['dft']['qgrid'] )
    import phonopy
    with tempfile.NamedTemporaryFile( suffix = '.yaml' ) as f:
        f.write( lzma.decompress( ( out / f'mlip_{source}' /
                                    f'phonopy_params_{a:.3f}.yaml.xz' )
                                  .read_bytes() ) )
        f.flush()
        return phonopy.load( f.name, produce_fc = True, log_level = 0 )

B = 2 * np.linalg.inv( bvk.PRIMITIVE['bcc'] ).T # reciprocal cell (2pi/a)

def modes( source, a, q ):
    # Phonon energies (meV, shape (len(q),3), sorted) and eigenvectors
    # (columns) at q (fractional coordinates of the primitive reciprocal cell
    # of bvk.PRIMITIVE['bcc'], which is that of phonopy and of the
    # calculations). Imaginary modes as negative energies. a is ignored for
    # the Born-von Karman models.
    q = np.asarray( q, dtype = float )
    if source in BVK:
        rs, phis = bvk.neighbours( shells( source ) )
        w = 1.0 - np.cos( np.pi * ( q @ B ) @ rs.T )
        D = np.einsum( 'qn,nij->qij', w, phis ) / ( MASS * bvk.AMU )
        ev, v = np.linalg.eigh( D )
        return np.sign( ev ) * bvk.HBAR * np.sqrt( np.abs( ev ) ) / bvk.MEV, v
    ph = phonopy_of( source, a )
    ph.run_qpoints( q, with_eigenvectors = True )
    return ph.qpoints.frequencies * THZ, ph.qpoints.eigenvectors

def energies( source, a, q ):
    # Phonon energies as in modes, without the eigenvectors.
    return modes( source, a, q )[0]

def polarised( source, a, qc, e ):
    # Energies (meV) of the modes polarised along e at q = qc (cartesian, units
    # 2pi/a of the cell of the force constants), where symmetry makes e an
    # eigenvector: E^2 = sum over modes of |e.v|^2 E^2, checked to be one
    # mode (within 1% in E^2) away from q=0, where the acoustic sum rule of
    # the calculations mixes modes. Followed through crossings, unlike the
    # sorted energies.
    qc = np.atleast_2d( qc )
    E, v = modes( source, a, qc @ np.linalg.inv( B ) )
    e = np.asarray( e, dtype = float ) / np.linalg.norm( e )
    ov = np.abs( np.einsum( 'i,qij->qj', e, v ) )**2
    E2 = ( ov * np.sign( E ) * E**2 ).sum( axis = 1 )
    bad = ( ov > 1e-3 ) & ( np.abs( np.sign( E ) * E**2 - E2[:, None] )
                            > 0.01 * np.abs( E2[:, None] ) )
    assert not bad[ np.linalg.norm( qc, axis = 1 ) > 0.05 ].any()
    return np.sqrt( np.clip( E2, 0.0, None ) )

def theta0( source, a, xi = 0.01 ):
    # Debye temperature (K) of the T^3 limit of the heat capacity, from the
    # sound velocities (energies at |q| = xi 2pi/a, mean of v^-3 over 20000
    # directions). Independent of the cell for given energies at reduced q.
    u = np.random.default_rng( 2 ).normal( size = ( 20000, 3 ) )
    u /= np.linalg.norm( u, axis = 1 )[:, None]
    hv = energies( source, a, xi * u @ np.linalg.inv( B ) ) / ( 2 * np.pi * xi )
    ed3 = 18 * np.pi**2 / ( 0.5 * ( hv**-3.0 ).sum( axis = 1 ).mean() )
    return ed3**( 1 / 3 ) / 8.617333262e-2

def elastic( source, a, xi = 1e-3 ):
    # Elastic constants c11, c44, c12 (GPa) of a Born-von Karman model at the
    # cell a (Aa), from its sound velocities along [100] (L, T) and [110]
    # (T polarised along [1,-1,0], c').
    rho = 2 * MASS * bvk.AMU / ( a * 1e-10 )**3
    def c( v, e ):
        k = 2 * np.pi * xi * np.linalg.norm( v ) / ( a * 1e-10 )
        E = polarised( source, a, xi * np.array( [ v ], dtype = float ), e )
        return rho * ( E[0] * bvk.MEV / bvk.HBAR / k )**2 / 1e9
    c11, c44 = c( ( 1, 0, 0 ), ( 1, 0, 0 ) ), c( ( 1, 0, 0 ), ( 0, 1, 0 ) )
    return c11, c44, c11 - 2 * c( ( 1, 1, 0 ), ( 1, -1, 0 ) )

def _mesh( n, k, m ):
    # q-points and weights as in bvk.mesh_energies (same seed).
    rng = np.random.default_rng( 1 )
    g = lambda f: np.stack( np.meshgrid( f, f, f, indexing = 'ij' ), # noqa: E731
                            -1 ).reshape( -1, 3 )
    F = g( np.arange( n ) / n - 0.5 )
    near = np.all( np.abs( F + 1e-9 ) < k / n, axis = 1 )
    Ff = g( np.arange( 2 * k * m ) / ( n * m ) - k / n )
    F = np.concatenate( ( F[~near] + rng.random( ( ( ~near ).sum(), 3 ) ) / n,
                          Ff + 0.5 / ( n * m ) ) )
    w = np.concatenate( ( np.full( ( ~near ).sum(), 1.0 ),
                          np.full( len( Ff ), 1.0 / m**3 ) ) ) / n**3
    return F, w

@functools.cache
def mesh_energies( source, a, n = 48, k = 6, m = 4 ):
    # Energies (meV) and weights on the mesh at one of the cells calculated
    # (any for the Born-von Karman models, on a mesh twice as fine against
    # the noise of the histogram, as they cost little).
    if source in BVK:
        return bvk.mesh_energies( shells( source ), MASS, 'bcc', 2 * n, 2 * k,
                                  m )
    F, w = _mesh( n, k, m )
    E = np.concatenate( [ energies( source, a, F[i:i+100000] )
                          for i in range( 0, len( F ), 100000 ) ] )
    return E, w

def at_cell( source, a ):
    # Mesh energies and weights at cell a, interpolated (or extrapolated)
    # mode by mode from the two cells calculated, linearly in ln(E) against
    # ln(V) (mode Grueneisen parameters constant). Born-von Karman models as
    # they are.
    if source in BVK:
        return mesh_energies( source, 0.0 )
    ( E1, w ), ( E2, _ ) = ( mesh_energies( source, c ) for c in CELLS )
    if np.isclose( a, CELLS[0] ):
        return E1, w
    if np.isclose( a, CELLS[1] ):
        return E2, w
    assert E1.min() > 0 and E2.min() > 0, 'imaginary modes'
    t = np.log( a / CELLS[0] ) / np.log( CELLS[1] / CELLS[0] )
    return E1 * ( E2 / E1 )**t, w

def stats( Ew, T = 293.15 ):
    # Numbers of a candidate: imaginary modes (fraction), largest energy,
    # mean energy, mean ln(E), <1/E>, <1/E^2> and <E^2> (meV), and the msd
    # (Aa^2) at T.
    E, w = Ew
    ww = np.repeat( w[:, None], 3, 1 ) / 3
    neg = float( ww[E <= 0].sum() )
    if neg > 0:
        return { 'imaginary_fraction' : neg, 'emax' : float( E.max() ) }
    mean = lambda f: float( ( f( E ) * ww ).sum() ) # noqa: E731
    return { 'imaginary_fraction' : 0.0, 'emax' : float( E.max() ),
             'mean' : mean( lambda e: e ), 'mean_ln' : mean( np.log ),
             'inv1' : mean( lambda e: 1 / e ), 'inv2' : mean( lambda e: e**-2 ),
             'sq' : mean( lambda e: e**2 ), 'msd' : bvk.msd( Ew, MASS, T ) }
