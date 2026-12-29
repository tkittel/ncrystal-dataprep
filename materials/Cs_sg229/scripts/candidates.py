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
# force constants of the own DFPT (output/dfpt_<a>.tar.xz, scripts/dft.py),
# of machine-learned potentials (output/mlip_<model>/, scripts/mlip.py),
# both at the cells calculated, and of the Materials Project (mp-1, pheasy,
# at its own cell), as phonopy objects, and their energies on a mesh
# of the Brillouin zone (as ncdataprep.bvk.mesh_energies, for bvk.vdos,
# bvk.msd and bvk.curve). Energies at other cells are interpolated mode by
# mode between the two cells, linearly in ln(E) against ln(V).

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

def energies( source, a, q ):
    # Phonon energies (meV, shape (len(q),3), sorted) at q (fractional
    # coordinates of the primitive reciprocal cell of bvk.PRIMITIVE['bcc'],
    # which is that of phonopy and of the calculations). Imaginary modes as
    # negative energies.
    ph = phonopy_of( source, a )
    ph.run_qpoints( np.asarray( q, dtype = float ) )
    return ph.qpoints.frequencies * THZ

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
    # Energies (meV) and weights on the mesh at one of the cells calculated.
    F, w = _mesh( n, k, m )
    E = np.concatenate( [ energies( source, a, F[i:i+100000] )
                          for i in range( 0, len( F ), 100000 ) ] )
    return E, w

def at_cell( source, a ):
    # Mesh energies and weights at cell a, interpolated (or extrapolated)
    # mode by mode from the two cells calculated, linearly in ln(E) against
    # ln(V) (mode Grueneisen parameters constant).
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
