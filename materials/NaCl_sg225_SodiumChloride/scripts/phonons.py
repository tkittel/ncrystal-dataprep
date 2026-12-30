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




# Phonons of NaCl from phonondb (mp-22862, PBEsol, with Born charges): VDOS
# per element, msd at 293K, the frequencies at Gamma (TO, and LO along
# [100]), the sound velocities, the branches along [q00], [qq0] and
# [qqq], and the frequencies at the measured points of
# branches.measured_points (in units of the reciprocal cell, so at the
# relaxed cell). Also without the non-analytic term (as the curves of the
# data file of NCrystal 4.4.6), with a check that the force constants of the
# files of phonondb of 2018-04-17 behind those curves are those of the NIMS
# entry.
# The same for the force constants of the Materials Project (mp-22862,
# pheasy, with its Born charges). Both sites are cubic (m-3m), so the
# displacements are isotropic and no per-axis curves are kept.

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import branches
import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Na' : ( 0, 0, 0 ), 'Cl' : ( 0.5, 0.5, 0.5 ) }

# Directions (cartesian) of the sound velocities: wave vector and
# polarisation.
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )

# Directions of the dispersion, in units of 2 pi/a of the cubic cell, with
# the largest xi (X at (1,0,0) and (1,1,0), L at (0.5,0.5,0.5)).
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }

# A long mesh for the msd, which converge slowly with it.
settings = { 'temperature' : 293.0, 'sites' : sites, 'length' : 160.0 }

def cubic_a( ph ):
    # Lattice parameter (Aa) of the cubic cell of phonopy's fcc primitive
    # cell (a quarter of its volume).
    return float( ( 4 * abs( np.linalg.det( ph.primitive.cell ) ) )**( 1 / 3 ) )

def reduced( ph, h ):
    # Wave vectors h (rows, units of 2 pi/a of the cubic cell) in reduced
    # coordinates of phonopy's primitive cell.
    return np.asarray( h, dtype = float ) @ ph.primitive.cell.T / cubic_a( ph )

def modes_of( ph ):
    # Frequencies (THz) and eigenvectors at a wave vector h (units of 2 pi/a
    # of the cubic cell), for branches.at_points.
    def modes( h ):
        ph.run_qpoints( reduced( ph, [ h ] ), with_eigenvectors = True )
        return ph.qpoints.frequencies[0], ph.qpoints.eigenvectors[0]
    return modes

def gamma( ph ):
    # TO frequency (THz) at Gamma, and LO along [100] if ph has Born charges.
    ph.run_qpoints( [ [ 0, 0, 0 ] ] )
    out = { 'TO' : round( float( ph.qpoints.frequencies[0][-1] ), 4 ) }
    if ph.nac_params:
        ph.run_qpoints( reduced( ph, [ [ 1e-4, 0, 0 ] ] ) )
        out['LO'] = round( float( ph.qpoints.frequencies[0][-1] ), 4 )
    return out

def sound( ph, k = 0.01 ):
    # Sound velocities (km/s) along the directions of SOUND, from the
    # acoustic branch of that polarisation (largest overlap with the mass
    # weighted mean displacement) at a wave vector of k (1/Aa, no 2 pi).
    m = np.array( ph.primitive.masses )
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, dtype = float )
        q = ph.primitive.cell @ ( k * d / np.linalg.norm( d ) )
        ph.run_qpoints( [ q ], with_eigenvectors = True )
        f = ph.qpoints.frequencies[0]
        ev = ph.qpoints.eigenvectors[0]
        p = np.array( pol, dtype = float ) / np.linalg.norm( pol )
        best = None
        for i in range( 3 ):
            u = ( np.sqrt( m )[:, None] * ev[:, i].reshape( -1, 3 ) ).sum( 0 )
            w = abs( np.vdot( p, u ) )**2 / np.vdot( u, u ).real
            if best is None or w > best[0]:
                best = ( w, f[i] )
        out.append( [ name, plbl, round( float( best[1] / k / 10 ), 3 ) ] )
    return out

def bands( ph ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi, followed
    # through crossings by the eigenvector overlap of neighbouring wave
    # vectors (phonopy's band connection), their names (branches.names at
    # xi=0.01), and per direction the largest second difference of any
    # branch. With Born charges, the non-analytic term at xi=0 is that of
    # the direction.
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        ph.run_band_structure( [ reduced( ph, np.outer( xi, h ) ) ],
                               is_band_connection = True,
                               with_eigenvectors = True )
        f = np.array( ph.band_structure.frequencies[0] )
        ev = ph.band_structure.eigenvectors[0][1]
        out[name] = {
            'xi' : xi.tolist(),
            'names' : branches.names( f[1], ev, h ),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def load_2018( tarball ):
    # A phonopy object from the phonondb files of 2018-04-17 (POSCAR-unitcell,
    # FORCE_SETS, the DIM and PRIMITIVE_AXIS of phonopy.conf, without BORN),
    # and the tags of its phonopy.conf.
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
            is_nac = False, log_level = 0 )
    return ph, sorted( conf )

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    fn = inp / 'phonondb_mp-22862_phonopy_params.yaml.xz'
    for key, ph in ( ( 'phonondb', phonons.load( fn ) ),
                     ( 'phonondb_nonac', phonons.load( fn ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-22862_force_constants.json.xz' ) ) ):
        if key.endswith( 'nonac' ):
            ph.nac_params = None
        res[key] = phonons.analyse( ph, **settings )
        for k in [ k for k in res[key]['curves'] if '[' in k ]:
            del res[key]['curves'][k]
        for s in res[key]['sites'].values():
            del s['axes']
        res[key]['a'] = round( cubic_a( ph ), 5 )
        res[key]['gamma'] = gamma( ph )
        res[key]['sound'] = sound( ph )
        res[key]['bands'] = bands( ph )
        res[key]['points'] = [ round( x, 4 ) for x in branches.at_points(
            modes_of( ph ), branches.measured_points() ) ]
        if key == 'phonondb':
            res[key]['born'] = { 'epsilon' : np.asarray(
                ph.nac_params['dielectric'] ).round( 4 ).tolist(),
                                 'Z' : [ np.asarray( z ).round( 4 ).tolist()
                                         for z in ph.nac_params['born'] ] }
            fc_new = ph.force_constants
        if key == 'phonondb_nonac':
            old, conf = load_2018( inp / ( 'phonondb_2018_materials-id-'
                                           '22862-nacl-fm-3m-225.tar.lzma' ) )
            res['phonondb_2018'] = {
                'phonopy_conf_tags' : conf,
                'cell_a' : float( old.unitcell.cell[0][0] ),
                'max_abs_diff_force_constants' : float( np.abs(
                    fc_new - old.force_constants ).max() ),
                'max_abs_force_constant' : float( np.abs( fc_new ).max() ) }
    for key, title in ( ( 'phonondb', 'NaCl from phonondb mp-22862 (PBEsol)' ),
                        ( 'phonondb_nonac', 'NaCl from phonondb mp-22862 '
                          '(PBEsol), without the non-analytic term' ),
                        ( 'mp', 'NaCl from the force constants of mp-22862 '
                          '(Materials Project, pheasy, with its Born '
                          'charges)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
