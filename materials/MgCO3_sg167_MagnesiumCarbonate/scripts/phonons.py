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


# Phonons of MgCO3 from two calculations: phonondb (PBEsol, with Born
# charges, hexagonal cell of 30 atoms, supercell 2x2x1) and the Materials
# Project (pheasy, rhombohedral cell of 10 atoms, supercell 3x3x3, with
# the Born charges of its phonon document, as the Materials Project uses
# them). For each: VDOS per element and per principal axis of the
# displacements of each site, the displacements (uij) at 293K in the
# hexagonal setting of the CIF files (O at x,0,1/4), msd per element on
# finer meshes (extrapolated linearly in 1/mesh), and the frequencies at
# Gamma, and the branches along three directions (as for corundum, of the
# same structure type). Both also without the non-analytic term (msd and
# uij, and the VDOS curves of the Materials Project).

import itertools
import json

import numpy as np
from scipy.optimize import linear_sum_assignment

from ncdataprep import matutils, phonons

inp = matutils.subdir( 'input' )

def sites( x_o ):
    return { 'Mg' : ( 0, 0, 0 ), 'C' : ( 0, 0, 0.25 ), 'O' : ( x_o, 0, 0.25 ) }

def load( key, nac = True ):
    if key == 'phonondb':
        ph = phonons.load( inp / 'phonondb_mp-5348_phonopy_params.yaml.xz' )
        if not nac:
            ph.nac_params = None
        return ph
    ph = phonons.load_mp( inp / 'mp-5348_force_constants.json.xz' )
    if nac:
        # Born charges and dielectric constant of the Materials Project (in
        # the order of the atoms of the force constants), VASP units.
        d = json.loads( ( inp / 'mp-5348_nac.json' ).read_text() )
        ph.nac_params = { 'born' : np.array( d['born'] ),
                          'dielectric' : np.array( d['dielectric'] ),
                          'factor' : 14.399652 }
    return ph

def hexagonal( ph ):
    # Hexagonal cell (rows, Aa) of a rhombohedral unit cell (obverse
    # setting, c along a1+a2+a3) and x of O, such that Mg is at (0,0,0), C
    # at (0,0,1/4) and O at (x,0,1/4), as in the CIF files.
    uc = ph.unitcell
    r = uc.cell
    if np.allclose( r[2][:2], 0 ) and abs( r[0][2] ) < 1e-9:
        cands = [ r ]
    else:
        cands = [ np.array( [ s * ( r[i] - r[j] ), s * ( r[j] - r[k] ),
                              r.sum( axis = 0 ) ] )
                  for i, j, k in itertools.permutations( range( 3 ) )
                  for s in ( 1, -1 ) ]
    syms = np.array( uc.symbols )
    for h, shift in itertools.product( cands, uc.scaled_positions[
            syms == 'Mg' ] ):
        # positions of the atoms in the hexagonal cell, Mg at the origin
        cart = ( uc.scaled_positions - shift ) @ r
        f = np.linalg.solve( h.T, cart.T ).T
        if len( cands ) > 1:
            # with the centring translations of the hexagonal cell (obverse)
            if not np.allclose( np.linalg.solve( h.T, r[0] ) % 1.0,
                                ( 2 / 3, 1 / 3, 1 / 3 ), atol = 1e-6 ):
                continue
            f = np.concatenate( [ f + t for t in ( ( 0, 0, 0 ),
                                                   ( 2 / 3, 1 / 3, 1 / 3 ),
                                                   ( 1 / 3, 2 / 3, 2 / 3 ) ) ] )
        f = f % 1.0
        f[f > 1 - 1e-6] -= 1.0
        s3 = np.tile( syms, len( f ) // len( syms ) )
        ok = [ p for p in f[s3 == 'O'] if abs( p[1] ) < 1e-4
               and abs( p[2] - 0.25 ) < 1e-4 and p[0] < 0.5 ]
        c = f[s3 == 'C']
        if ok and np.any( np.linalg.norm( c - [ 0, 0, 0.25 ], axis = 1 )
                          < 1e-4 ):
            return h, float( ok[0][0] ), shift
    raise SystemExit( 'no hexagonal setting found' )

def converged( ph, meshes = ( 15, 21, 27 ), temperature = 293.0 ):
    # msd per element (Aa^2) on Gamma-centred n^3 meshes of the primitive
    # cell, and extrapolated to an infinite mesh from the last two (linear in
    # 1/n).
    out = { 'meshes' : list( meshes ) }
    syms = list( ph.primitive.symbols )
    for n in meshes:
        ph.run_mesh( [ n ] * 3, is_gamma_center = True,
                     with_eigenvectors = True, is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.05 )
        d = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).mean( axis = 1 )
        for el in dict.fromkeys( syms ):
            out.setdefault( el, [] ).append( float( np.mean(
                [ x for s, x in zip( syms, d, strict = True ) if s == el ] ) ) )
    n1, n2 = meshes[-2:]
    for el in dict.fromkeys( syms ):
        m1, m2 = out[el][-2:]
        out[f'{el}_extrapolated'] = m2 + ( m2 - m1 ) * n1 / ( n2 - n1 )
    return out

def gamma( ph ):
    # Frequencies (THz) at Gamma: q=0 and the limit along c* (LO along c
    # split from TO with the non-analytic term) and along a*.
    rec = np.linalg.inv( ph.primitive.cell ).T # columns: reciprocal vectors
    out = {}
    for lbl, d in ( ( '0', None ), ( 'c', ( 0, 0, 1 ) ),
                    ( 'a', ( 1, 0, 0 ) ) ):
        if d is None:
            q = [ 0, 0, 0 ]
        else:
            q = np.linalg.solve( rec, 1e-5 * np.asarray( d, dtype = float ) )
        ph.run_qpoints( [ q ] )
        out[lbl] = [ round( float( x ), 4 )
                     for x in ph.qpoints.frequencies[0] ]
    return out

# Rows: rhombohedral Bravais vectors in units of the hexagonal ones
# (obverse), so rhombohedral reciprocal indices are M @ hexagonal ones.
# Directions along the rhombohedral reciprocal vectors, xi up to 0.5.
M = np.array( [ [ 2, 1, 1 ], [ -1, 1, 1 ], [ -1, -2, 1 ] ] ) / 3
directions = { 'Gamma-Z' : ( 1, 1, 1 ), 'Gamma-A' : ( 0, 1, 0 ),
               'Gamma-D' : ( 1, 0, 1 ) }

def direction_hex( name, xi = 1.0 ):
    # Hexagonal reciprocal indices of xi along a direction.
    return np.linalg.solve( M, xi * np.asarray( directions[name], float ) )

def track( f, v ):
    # Branches through crossings: at each step the order of the modes with
    # the largest overlap of the eigenvectors with those of the step before.
    f, v = np.array( f ), np.array( v )
    for i in range( 1, len( f ) ):
        ov = np.abs( np.conj( v[i-1] ).T @ v[i] )**2
        _, col = linear_sum_assignment( -ov )
        v[i], f[i] = v[i][:,col], f[i][col]
    return f

def bands( ph, h ):
    # Branches (THz) along the directions at xi in steps of 0.01 (at xi=0
    # the limit along the direction), sorted by their frequency at xi 0.01,
    # and the velocities (m/s) of the three acoustic branches near Gamma,
    # (4 v(0.01) - v(0.02))/3 with v = nu/k.
    out = {}
    for name in directions:
        xi = np.round( np.arange( 0, 0.5 + 1e-9, 0.01 ), 2 )
        qc = np.array( [ direction_hex( name, max( x, 1e-4 ) ) for x in xi ]
                       ) @ np.linalg.inv( h ).T # 1/Aa, no 2 pi
        ph.run_qpoints( qc @ ph.primitive.cell.T, with_eigenvectors = True )
        f = track( ph.qpoints.frequencies, ph.qpoints.eigenvectors )
        f = f[:, np.argsort( f[1] )]
        k = np.linalg.norm( qc, axis = 1 )
        v = 100 * ( 4 * f[1,:3] / k[1] - f[2,:3] / k[2] ) / 3
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( y ), 4 ) for y in b ]
                           for b in f.T ],
            'acoustic_velocities' : [ round( float( x ), 1 ) for x in v ],
            'max_second_difference' : float( np.abs( np.diff(
                f, 2, axis = 0 ) ).max() ) }
    return out

def run( key, nac = True, curves = True ):
    ph = load( key, nac )
    h, x_o, shift = hexagonal( ph )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites( x_o ),
                           shift = shift % 1.0, cell = h, dos_qmax = 1e6 )
    res['hexagonal_cell'] = h.round( 6 ).tolist()
    res['a_hex'] = float( np.linalg.norm( h[0] ) )
    res['c_hex'] = float( np.linalg.norm( h[2] ) )
    res['x_O'] = x_o
    res['bands'] = bands( load( key, nac ), h )
    if not curves:
        del res['curves']
    res['gamma_THz'] = gamma( load( key, nac ) )
    res['msd_meshes'] = converged( load( key, nac ) )
    return res

def main():
    out = matutils.subdir( 'output', create = True )
    allres = {}
    for key, title in ( ( 'phonondb', 'MgCO3 from phonondb mp-5348 (PBEsol)' ),
                        ( 'mp', 'MgCO3 from Materials Project mp-5348'
                          ' (pheasy)' ) ):
        res = run( key )
        phonons.write_curves( out / f'vdos_{key}.txt', res, title )
        del res['curves']
        allres[key] = res
    allres['phonondb_nonac'] = run( 'phonondb', nac = False, curves = False )
    res = run( 'mp', nac = False )
    phonons.write_curves( out / 'vdos_mp_nonac.txt', res, 'MgCO3 from'
                          ' Materials Project mp-5348 (pheasy), without the'
                          ' non-analytic term' )
    del res['curves']
    allres['mp_nonac'] = res
    ( out / 'phonons.json' ).write_text( json.dumps( allres, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
