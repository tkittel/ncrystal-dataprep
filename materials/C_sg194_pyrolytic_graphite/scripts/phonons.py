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


# Phonons of graphite from force constants: the own DFPT (LDA, from
# output/dfpt_fc.tar.xz of dft.py), the Materials Project (mp-48, pheasy)
# and the force model of Nicklow et al. (1972). For each: VDOS of
# C, VDOS per principal axis of each site, and of each site and of C
# projected on the c axis and on the basal plane (output/vdos_<key>.txt),
# displacements (uij) at several temperatures, msd per axis against
# temperature, and dense branches along Gamma-A, Gamma-M and Gamma-K.

import itertools
import json
import tarfile
import tempfile

import nicklow
import numpy as np

from ncdataprep import matutils, phonons, qe

sites = { 'C1' : ( 0, 0, 0.25 ), 'C2' : ( 1 / 3, 2 / 3, 0.25 ) }
TEMPS = ( 20, 50, 100, 200, 293.15, 300, 500, 700, 1000, 1150, 1500, 1750,
          2000, 2150 )
# Directions (reduced wave vector in units of the hexagonal reciprocal
# vectors, xi from 0 to the end of the direction).
directions = { 'Gamma-A' : ( ( 0, 0, 1 ), 0.5 ),
               'Gamma-M' : ( ( 1, 0, 0 ), 0.5 ),
               'Gamma-K' : ( ( 1, 1, 0 ), 1 / 3 ) }

def add_axis_curves( res ):
    # Adds to the curves of phonons.analyse the VDOS of each site and of C
    # projected on c (the axis of the largest U) and on the basal plane
    # (mean of the other two axes): C1_c, C1_ab, C2_c, C2_ab, C_c, C_ab.
    c = res['curves']
    for lbl, s in res['sites'].items():
        ax = sorted( s['axes'], key = lambda a: a['U'] )
        assert abs( abs( ax[2]['direction'][2] ) - 1 ) < 1e-3
        c[f'{lbl}_c'] = c[ax[2]['name']]
        c[f'{lbl}_ab'] = 0.5 * ( c[ax[0]['name']] + c[ax[1]['name']] )
    for k in ( 'c', 'ab' ):
        c[f'C_{k}'] = np.mean( [ c[f'{s}_{k}'] for s in sites ], axis = 0 )

def msd_axes( ph, temps ):
    # msd (Aa^2) of each site along c and in the basal plane (U33, U11) at
    # the temperatures, from phonopy's thermal displacement matrices.
    # Fine mesh: the bending modes near Gamma carry much of U33, which
    # converges only from about 67x67x21 on (and 0.01 THz cut).
    ph.run_mesh( phonons.mesh_numbers( ph, 140 ), with_eigenvectors = True,
                 is_mesh_symmetry = False, is_gamma_center = True )
    ph.run_thermal_displacement_matrices( temperatures = list( temps ),
                                          freq_min = 0.01 )
    U = ph.thermal_displacement_matrices.thermal_displacement_matrices
    out = {}
    uc = ph.unitcell
    for lbl, p in sites.items():
        d = uc.scaled_positions - np.asarray( p )
        d -= np.round( d )
        j = int( np.argmin( np.linalg.norm( d, axis = 1 ) ) )
        df = ( uc.positions[j] - ph.primitive.positions ) @ np.linalg.inv(
            ph.primitive.cell )
        k = int( np.argmin( np.linalg.norm( df - np.round( df ), axis = 1 ) ) )
        zc = uc.cell[2] / np.linalg.norm( uc.cell[2] )
        out[lbl] = { 'U33' : [ float( zc @ u[k] @ zc ) for u in U ],
                     'U11' : [ float( ( np.trace( u[k] ) - zc @ u[k] @ zc )
                                      / 2 ) for u in U ] }
    return out

def bands( ph ):
    # Dense branches (THz) along the directions, steps of 0.01 in xi,
    # followed through crossings by the eigenvector overlap of neighbouring
    # wave vectors (phonopy's band connection), with the weight of the
    # displacements along c of each branch at each point (0 to 1).
    zc = ph.unitcell.cell[2] / np.linalg.norm( ph.unitcell.cell[2] )
    out = {}
    for name, ( hkl, end ) in directions.items():
        n = round( end / 0.01 )
        xi = np.round( np.linspace( 0, end, n + 1 ), 4 )
        # reduced q in the primitive cell of phonopy:
        hk = np.outer( xi, hkl )
        q = ( hk @ np.linalg.inv( ph.unitcell.cell ).T ) @ ph.primitive.cell.T
        ph.run_band_structure( [ q ], is_band_connection = True,
                               with_eigenvectors = True )
        f = np.array( ph.band_structure.frequencies[0] )
        ev = np.array( ph.band_structure.eigenvectors[0] )
        e = ev.reshape( len( xi ), -1, 3, ev.shape[-1] )
        wz = ( np.abs( np.einsum( 'qaib,i->qab', e, zc ) )**2 ).sum( axis = 1 )
        d2 = np.abs( np.diff( f, 2, axis = 0 ) )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 4 ) for x in b ]
                           for b in f.T ],
            'c_weight' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in wz.T ],
            'max_second_difference' : float( d2.max() ),
            'reordered_steps' : int( sum(
                not np.array_equal( np.argsort( a, kind = 'stable' ),
                                    np.argsort( b, kind = 'stable' ) )
                for a, b in itertools.pairwise( f ) ) ) }
    return out

def dfpt_model():
    # Phonopy object of the force constants of the own DFPT (dft.py).
    out = matutils.subdir( 'output' )
    q = json.loads( ( out / 'dft.json' ).read_text() )['qgrid']
    with tempfile.TemporaryDirectory() as d:
        with tarfile.open( out / 'dfpt_fc.tar.xz' ) as t:
            t.extractall( d, filter = 'data' )
        return qe.phonopy_from_fc( d, q )

def candidates():
    # (key, title, phonopy object) of the calculations with force constants.
    return [ ( 'dfpt', 'Graphite, own DFPT (Quantum ESPRESSO, LDA)',
               dfpt_model() ),
             ( 'mp', 'Graphite, mp-48 (Materials Project, pheasy)',
               phonons.load_mp( matutils.subdir( 'input' )
                                / 'mp-48_force_constants.json.xz' ) ),
             ( 'nicklow', 'Graphite, force model of Nicklow et al. (1972)',
               nicklow.phonopy_model() ) ]

def main():
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, title, ph in candidates():
        r = phonons.analyse( ph, temperature = 293.15, sites = sites,
                             length = 140.0, sigma_thz = 0.15 )
        add_axis_curves( r )
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        r['cell'] = [ round( float( x ), 5 ) for x in
                      np.linalg.norm( ph.unitcell.cell, axis = 1 ) ]
        r['msd_axes'] = { 'temperatures' : list( TEMPS ),
                          **msd_axes( ph, TEMPS ) }
        r['bands'] = bands( ph )
        res[key] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
