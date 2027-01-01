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


# Phonon branches of the force constants of phonondb mp-10695 and of the own
# DFPT (scripts/dft.py) along [00xi], [xixi0] and [xixixi], named as in
# Table II of Vagelatos, Wehe and King (1974), and their frequencies against
# those measured there. Along these lines symmetry separates the modes:
# along [00xi] and [xixixi] by polarisation along the wave vector (LA, LO)
# or across it (TA, TO, each twice), along [xixi0] by polarisation along
# [1-10] (Sigma2: TA, and TO, which the publication does not give) or in the
# plane of [110] and [001] (Sigma1: A2, A1, O2, O1 in order of frequency).
# Modes of one kind do not cross, so sorting by frequency follows them.

import csv
import functools

import numpy as np

from ncdataprep import matutils, phonons

# Directions of the dispersion plot: wave vector at xi=1 (units 2pi/a of the
# cubic cell, xi in reciprocal lattice units), largest xi (that of q/qmax=1
# in Table II) and the direction as named in Table II.
DIRECTIONS = { 'Gamma-X' : ( ( 0, 0, 1 ), 1.0, '[00z]' ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0, '[zz0]' ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5, '[zzz]' ) }
LABELS = { 'Gamma-X' : ( 'TA', 'LA', 'TO', 'LO' ),
           'Gamma-K-X' : ( 'TA', 'Sigma1A2', 'Sigma1A1', 'TO', 'Sigma1O2',
                           'Sigma1O1' ),
           'Gamma-L' : ( 'TA', 'LA', 'TO', 'LO' ) }
SOURCES = ( 'phonondb', 'dfpt' )
STEP = 0.01

@functools.cache
def phonopy_of( source ):
    # Phonopy object of phonondb mp-10695 or of output/dfpt_fc.tar.xz, both
    # with Born charges and dielectric tensor (LO-TO splitting).
    if source == 'dfpt':
        import dft
        return dft.load()[0]
    return phonons.load( matutils.subdir( 'input' )
                         / 'phonondb_mp-10695_phonopy_params.yaml.xz' )

def measured():
    # Rows of Table II of Vagelatos et al.: (direction, xi, branch, nu, err)
    # with nu and err in THz (err None where none is printed). The zone
    # centre rows, printed alike for each direction, once with the
    # direction 'Gamma'.
    lines = ( matutils.subdir( 'input' ) / 'vagelatos1974_table2.csv'
              ).read_text().splitlines()
    name = { v[2] : k for k, v in DIRECTIONS.items() }
    out, gamma = [], {}
    for r in csv.DictReader( x for x in lines if not x.startswith( '#' ) ):
        d, z = name[r['direction']], float( r['q_over_qmax'] )
        v = ( float( r['nu_THz'] ),
              float( r['err_THz'] ) if r['err_THz'] else None )
        if z == 0:
            gamma.setdefault( r['branch'][-2:], set() ).add( v )
            continue
        out.append( ( d, round( z * DIRECTIONS[d][1], 3 ), r['branch'], *v ) )
    assert all( len( v ) == 1 for v in gamma.values() )
    g = { 'O2' : 'TO', 'O1' : 'LO' }
    return [ ( 'Gamma', 0.0, g.get( b, b ), *next( iter( v ) ) )
             for b, v in sorted( gamma.items(), key = lambda x: x[0] != 'TO' )
             if b in ( 'TO', 'LO' ) ] + out

def modes( source, direction, xi ):
    # {label: frequency (THz)} at the points xi (array) of a direction (at
    # xi=0 that of a small wave vector along it, for the LO-TO splitting).
    ph = phonopy_of( source )
    A = ph.primitive.cell
    a = ( 4 * abs( np.linalg.det( A ) ) )**( 1 / 3 )
    v = np.asarray( DIRECTIONS[direction][0], float )
    xi = np.maximum( np.atleast_1d( xi ), 1e-4 )
    ph.run_qpoints( np.outer( xi, v ) @ A.T / a, with_eigenvectors = True )
    f, ev = ph.qpoints.frequencies, ph.qpoints.eigenvectors
    # Weight of each mode along e (both atoms), and the two modes with the
    # largest weight (those along e, a degenerate pair at X taken either way).
    e = ( v / np.linalg.norm( v ) if direction != 'Gamma-K-X'
          else np.array( [ 1.0, -1.0, 0.0 ] ) / np.sqrt( 2 ) )
    nat = len( A ) - 1
    w = sum( np.abs( np.einsum( 'i,qij->qj', e, ev[:, 3 * k:3 * k + 3] ) )**2
             for k in range( nat ) )
    out = { lbl : np.zeros( len( xi ) ) for lbl in LABELS[direction] }
    for i in range( len( xi ) ):
        along = np.argsort( w[i] )[-2:]
        across = np.setdiff1d( np.arange( 6 ), along )
        fa, fc = np.sort( f[i, along] ), np.sort( f[i, across] )
        if direction == 'Gamma-K-X':
            vals = ( fa[0], *fc[:2], fa[1], *fc[2:] )
        else:
            vals = ( fc[0], fa[0], fc[2], fa[1] )
        for lbl, x in zip( LABELS[direction], vals, strict = True ):
            out[lbl][i] = x
    return out

@functools.cache
def bands( source ):
    # {direction: (xi, {label: frequencies})} in steps of STEP.
    res = {}
    for d, ( _, xmax, _ ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, STEP ), 3 )
        res[d] = ( xi, modes( source, d, xi ) )
    return res

def max_second_difference( source ):
    # Largest second difference (THz) along any branch.
    return max( float( np.abs( np.diff( f, 2 ) ).max() )
                for _, b in bands( source ).values() for f in b.values() )

@functools.cache
def deviations( source ):
    # {(direction, branch): [nu/nu_calc - 1]} over the rows of measured().
    res = {}
    for d, x, b, nu, _ in measured():
        dd = 'Gamma-X' if d == 'Gamma' else d
        res.setdefault( ( d, b ), [] ).append(
            nu / modes( source, dd, x )[b][0] - 1 )
    return res

def summary( source, keys = None ):
    # Number of points, mean, rms and largest of nu/nu_calc - 1 over the
    # branches of keys (all if None).
    v = np.concatenate( [ x for k, x in deviations( source ).items()
                          if keys is None or k in keys ] )
    return len( v ), v.mean(), np.sqrt( ( v**2 ).mean() ), \
        v[np.abs( v ).argmax()]
