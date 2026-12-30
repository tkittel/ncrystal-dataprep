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


# Phonons of AgBr from phonondb (mp-23231, PBEsol, with Born charges), from
# the files of phonondb of 2018-04-17 without the non-analytic term (NAC), as
# the VDOS curves of NCrystal 4.4.6 were made from them, and from the force
# constants of the Materials Project (mp-23231, pheasy, with its Born charges):
# VDOS per element and msd at 293 K (both sites are cubic, so no uij and no
# per-axis curves), frequencies at Gamma, sound velocities, the limiting
# Debye temperature from the sound velocities in all directions, and the
# branches along the directions measured by Dorner et al. 1976. Also the
# force constants of 2018 against those of the NIMS entry.

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Ag' : ( 0, 0, 0 ), 'Br' : ( 0.5, 0.5, 0.5 ) }

# A long mesh for the msd (they converge slowly with it), a grid of 0.25 meV
# for the curves (which end below 20 meV), and fewer points for the VDOS than
# the default (memory).
settings = { 'temperature' : 293.0, 'sites' : sites, 'length' : 200.0,
             'de' : 0.00025, 'sigma_thz' : 0.04, 'dos_qmax' : 1.5e6 }

# Wave vector and polarisation (cartesian) of the sound waves.
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )

# Paths of the branches, in units of 2 pi/a of the cubic cell: start, step
# per unit of xi, largest xi (as in Table 1 of Dorner et al. 1976: X at
# (1,0,0) and (1,1,0), L at (0.5,0.5,0.5), W at (1,0.5,0)).
DIRECTIONS = { 'Gamma-X' : ( ( 0, 0, 0 ), ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 0, 0, 0 ), ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 0, 0, 0 ), ( 1, 1, 1 ), 0.5 ),
               'X-W-X' : ( ( 1, 0, 0 ), ( 0, 1, 0 ), 1.0 ) }

def load_2018( tarball, nac ):
    # A phonopy object from the phonondb files of 2018-04-17 (POSCAR-unitcell,
    # FORCE_SETS, the DIM and PRIMITIVE_AXIS of phonopy.conf, with BORN if
    # nac), and the settings of its phonopy.conf.
    import phonopy
    with tempfile.TemporaryDirectory() as t:
        with tarfile.open( tarball ) as tf:
            tf.extractall( t, filter = 'data' )
        d = next( Path( t ).glob( '*/phonopy.conf' ) ).parent
        conf = { k.strip() : v.split() for k, v in (
            line.split( '=' ) for line in
            ( d / 'phonopy.conf' ).read_text().splitlines() if '=' in line ) }
        mat = lambda k: np.array( # noqa: E731
            [ float( Fraction( x ) ) for x in conf[k] ] ).reshape( 3, 3 )
        ph = phonopy.load(
            unitcell_filename = str( d / 'POSCAR-unitcell' ),
            supercell_matrix = mat( 'DIM' ),
            primitive_matrix = mat( 'PRIMITIVE_AXIS' ),
            force_sets_filename = str( d / 'FORCE_SETS' ),
            born_filename = str( d / 'BORN' ) if nac else None,
            is_nac = nac, log_level = 0 )
    return ph, sorted( conf )

def gamma( ph ):
    # Frequencies (THz) at Gamma by representation (phonopy's labels), and
    # the LO frequency with the non-analytic term along [100].
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-3 )
    ir = ph.irreps
    out = [ [ lbl, round( float( ir.frequencies[d[0]] ), 4 ) ]
            for lbl, d in zip( ir._ir_labels, ir._degenerate_sets,
                               strict = True ) if lbl ]
    to = np.sort( ir.frequencies )
    ph.run_qpoints( [ ph.primitive.cell @ np.array( [ 1e-4, 0, 0 ] ) ] )
    f = np.sort( ph.qpoints.frequencies[0] )
    # (none without Born charges: then LO and TO coincide)
    lo = [ round( float( x ), 4 ) for x in f if np.abs( to - x ).min() > 0.01 ]
    return { 'modes' : out, 'lo_100' : lo }

def acoustic( ph, d, k ):
    # Frequencies (THz) and mass weighted mean displacements of the three
    # acoustic modes at the wave vector k d (1/Aa, no 2 pi, d a unit vector).
    m = np.sqrt( np.array( ph.primitive.masses ) )[:, None]
    ph.run_qpoints( [ ph.primitive.cell @ ( k * d ) ],
                    with_eigenvectors = True )
    ev = ph.qpoints.eigenvectors[0]
    u = [ ( m * ev[:, i].reshape( -1, 3 ) ).sum( 0 ) for i in range( 3 ) ]
    return ph.qpoints.frequencies[0][:3], u

def sound( ph, k = 0.005 ):
    # Sound velocities (km/s) of SOUND, from the acoustic branch with the
    # largest overlap with the polarisation.
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, float ) / np.linalg.norm( dirn )
        p = np.array( pol, float ) / np.linalg.norm( pol )
        f, u = acoustic( ph, d, k )
        w = [ abs( np.vdot( p, x ) )**2 / np.vdot( x, x ).real for x in u ]
        out.append( [ name, plbl, round( float( f[int( np.argmax( w ) )]
                                                / k / 10 ), 4 ) ] )
    return out

def debye0( ph, k = 0.005, n = 400 ):
    # Limiting Debye temperature (K) from the acoustic branches at k (1/Aa)
    # in n directions (Fibonacci sphere): theta0 = h/kB (9 N / (4 pi V)
    # / sum over branches of the mean 1/v^3)^(1/3), N/V atoms per volume.
    i = np.arange( n ) + 0.5
    z = 1 - 2 * i / n
    phi = np.pi * ( 1 + 5**0.5 ) * i
    dirs = np.c_[ np.sqrt( 1 - z * z ) * np.cos( phi ),
                  np.sqrt( 1 - z * z ) * np.sin( phi ), z ]
    inv3 = np.mean( [ np.sum( ( acoustic( ph, d, k )[0] * 1e12 / ( k * 1e10 )
                                )**-3.0 ) for d in dirs ] )
    nv = len( ph.primitive.masses ) / abs( np.linalg.det(
        ph.primitive.cell ) ) * 1e30
    return float( 6.62607015e-34 / 1.380649e-23
                  * ( 9 * nv / ( 4 * np.pi * inv3 ) )**( 1 / 3 ) )

def bands( ph, a ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi, followed
    # through crossings by the eigenvector overlap of neighbouring wave
    # vectors (phonopy's band connection), with the polarisation of each
    # mode at each point (weight along the wave vector, and for each ion the
    # weight of its displacements), and per direction the largest second
    # difference of any branch. The non-analytic term at xi=0 is that of the
    # direction.
    out = {}
    for name, ( h0, h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        hs = np.asarray( h0, float ) + np.outer( xi, h )
        q = hs @ ph.primitive.cell.T / a
        ph.run_band_structure( [ q ], is_band_connection = True,
                               with_eigenvectors = True )
        f = np.array( ph.band_structure.frequencies[0] )
        ev = np.array( ph.band_structure.eigenvectors[0] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'cation_weight' : [ [ round( float( x ), 3 ) for x in b ] for b in
                                ( np.abs( ev[:, 0:3, :] )**2 ).sum( 1 ).T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def cubic_a( ph ):
    # Lattice parameter (Aa) of the cubic cell (four primitive cells).
    return float( ( 4 * abs( np.linalg.det( ph.primitive.cell ) ) )**( 1 / 3 ) )

def analyse( ph ):
    r = phonons.analyse( ph, **settings )
    for k in [ k for k in r['curves'] if '[' in k ]:
        del r['curves'][k]
    for s in r['sites'].values():
        del s['axes']
    r['cell'] = cubic_a( ph )
    r['gamma'] = gamma( ph )
    r['sound'] = sound( ph )
    r['debye0'] = round( debye0( ph ), 1 )
    r['bands'] = bands( ph, r['cell'] )
    return r

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    ph = phonons.load( inp / 'phonondb_mp-23231_phonopy_params.yaml.xz' )
    tarball = inp / 'phonondb_2018_materials-id-23231-agbr-fm-3m-225.tar.lzma'
    old, conf = load_2018( tarball, nac = False )
    res['phonondb_2018'] = {
        'phonopy_conf_tags' : conf,
        'cell_a' : cubic_a( old ),
        'max_abs_diff_force_constants' : float( np.abs(
            ph.force_constants - old.force_constants ).max() ),
        'max_abs_force_constant' : float( np.abs(
            ph.force_constants ).max() ) }
    for key, p, title in (
            ( 'phonondb', ph, 'AgBr from phonondb mp-23231 (PBEsol, with'
              ' NAC)' ),
            ( 'phonondb_nonac', old, 'AgBr from phonondb mp-23231 of'
              ' 2018-04-17 (PBEsol, without NAC)' ),
            ( 'mp', phonons.load_mp( inp
                                     / 'mp-23231_force_constants.json.xz' ),
              'AgBr from the force constants of mp-23231 (Materials Project,'
              ' pheasy)' ) ):
        r = analyse( p )
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        res[key] = r
        print( key, r['cell'], r['elements'], r['debye0'], r['gamma'] )
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
