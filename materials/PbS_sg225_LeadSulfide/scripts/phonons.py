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



# Phonons of PbS from the DFT candidates: phonondb (mp-21276, PBEsol, with
# Born charges, 2x2x2 conventional supercell) and the force constants of the
# Materials Project (mp-21276, pheasy, no Born charges). VDOS per element,
# msd and mean phonon energies at 293 K, imaginary modes, the msd against the
# density of the mesh (both have unstable modes, so their msd depend on it),
# frequencies at Gamma, X and L, and the sound velocities over all
# directions. Also the files of phonondb of 2018-04-17, from which the VDOS
# curves of NCrystal 4.4.6 were made: their force constants against those
# of the NIMS entry, and their VDOS without the non-analytic term. Both
# sites are cubic (m-3m), so the displacements are isotropic and no
# per-axis curves are kept.

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np

from ncdataprep import matutils, phonons

# Sites in the unit cells of phonopy: the conventional cell of phonondb and
# the primitive cell of the Materials Project (Pb at (1,1,1/2), S at
# (1/2,1/2,1) there).
sites = { 'phonondb' : { 'Pb' : ( 0, 0, 0 ), 'S' : ( 0.5, 0.5, 0.5 ) },
          'mp' : { 'Pb' : ( 0, 0, 0.5 ), 'S' : ( 0.5, 0.5, 0 ) } }

settings = { 'temperature' : 293.0, 'de' : 0.00025, 'sigma_thz' : 0.04 }

# Mesh lengths (Aa) for the msd against the mesh.
LENGTHS = ( 60.0, 100.0, 140.0, 200.0 )

def cubic_axes( ph ):
    # Lattice parameter (Aa) of the cubic cell and its axes (rows, unit
    # vectors in the cartesian frame of phonopy) from the fcc primitive cell
    # a1, a2, a3 of phonopy (the cube edges are -a1+a2+a3, a1-a2+a3 and
    # a1+a2-a3).
    A = ph.primitive.cell
    E = np.array( [ -A[0] + A[1] + A[2], A[0] - A[1] + A[2],
                    A[0] + A[1] - A[2] ] )
    a = float( np.linalg.norm( E, axis = 1 ).mean() )
    return a, E / np.linalg.norm( E, axis = 1 )[:,None]

def reduced( ph, h ):
    # Wave vectors h (rows, units of 2 pi/a along the cube axes) in reduced
    # coordinates of the primitive cell of phonopy.
    a, E = cubic_axes( ph )
    return np.asarray( h, float ) @ E @ ph.primitive.cell.T / a

def frequencies( ph, h ):
    ph.run_qpoints( reduced( ph, h ) )
    return [ [ round( float( x ), 4 ) for x in f ]
             for f in ph.qpoints.frequencies ]

def points( ph ):
    # Frequencies (THz) at Gamma (TO, and LO along [100] with Born charges),
    # at the three X points and at four L points (equal for cubic force
    # constants).
    return { 'Gamma [100]' : frequencies( ph, [ [ 1e-4, 0, 0 ] ] )[0],
             'X' : frequencies( ph, np.eye( 3 ) ),
             'L' : frequencies( ph, 0.5 * np.array(
                 [ [ 1, 1, 1 ], [ -1, 1, 1 ], [ 1, -1, 1 ], [ 1, 1, -1 ] ] ) ) }

def sound( ph, n = 2000, k = 0.01 ):
    # Sound velocities (km/s, negative for imaginary frequencies) of the
    # three acoustic branches at a wave vector of k (units of 2 pi/a) along
    # n random directions: smallest and largest per branch, and the
    # direction of the smallest.
    a, _ = cubic_axes( ph )
    d = np.random.default_rng( 1 ).normal( size = ( n, 3 ) )
    d /= np.linalg.norm( d, axis = 1 )[:,None]
    ph.run_qpoints( reduced( ph, k * d ) )
    v = ph.qpoints.frequencies[:,:3] * 1e12 * a * 1e-10 / k / 1e3
    i = int( np.argmin( v[:,0] ) )
    return { 'branches' : [ [ round( float( v[:,j].min() ), 3 ),
                              round( float( v[:,j].max() ), 3 ) ]
                            for j in range( 3 ) ],
             'slowest_direction' : d[i].round( 3 ).tolist() }

def msd_mesh( ph ):
    # msd per element at 293 K (modes below 0.05 THz left out) against the
    # mesh length, with the number of imaginary modes (below -0.05 THz).
    out = []
    syms = list( ph.primitive.symbols )
    for length in LENGTHS:
        mesh = phonons.mesh_numbers( ph, length )
        ph.run_mesh( mesh, with_eigenvectors = True, is_mesh_symmetry = False,
                     is_gamma_center = True )
        ph.run_thermal_displacements( temperatures = [ 293.0 ],
                                      freq_min = 0.05 )
        td = ph.thermal_displacements.thermal_displacements[0].reshape( -1, 3 )
        f = ph.mesh.frequencies
        out.append( { 'length' : length, 'mesh' : [ int( x ) for x in mesh ],
                      'fraction_imaginary' : round( float(
                          ( f < -0.05 ).mean() ), 5 ),
                      'min_frequency_THz' : round( float( f.min() ), 4 ),
                      'msd' : { s : round( float( td[i].mean() ), 6 )
                                for i, s in enumerate( syms ) } } )
    return out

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

def candidate( key ):
    inp = matutils.subdir( 'input' )
    if key == 'mp':
        return phonons.load_mp( inp / 'mp-21276_force_constants.json.xz' )
    ph = phonons.load( inp / 'phonondb_mp-21276_phonopy_params.yaml.xz' )
    if key == 'phonondb_nonac':
        ph.nac_params = None
    return ph

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    titles = { 'phonondb' : 'PbS from phonondb mp-21276 (PBEsol, with NAC)',
               'phonondb_nonac' : ( 'PbS from phonondb mp-21276 (PBEsol), '
                                    'without the non-analytic term' ),
               'mp' : ( 'PbS from the force constants of mp-21276 (Materials'
                        ' Project, pheasy)' ) }
    for key, title in titles.items():
        ph = candidate( key )
        s = sites['mp' if key == 'mp' else 'phonondb']
        r = phonons.analyse( ph, sites = s, **settings )
        for k in [ k for k in r['curves'] if '[' in k ]:
            del r['curves'][k]
        for x in r['sites'].values():
            del x['axes']
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        r['a'] = round( cubic_axes( ph )[0], 5 )
        r['symmetry_phonopy'] = ph.symmetry.get_international_table()
        if ph.nac_params:
            r['born_charges'] = [ round( float( x ), 4 ) for x in
                                  ph.nac_params['born'][:,0,0] ]
            r['eps_inf'] = round( float(
                ph.nac_params['dielectric'][0,0] ), 4 )
        r['points'] = points( ph )
        r['sound'] = sound( ph )
        r['msd_mesh'] = msd_mesh( ph )
        res[key] = r
    tarball = inp / 'phonondb_2018_materials-id-21276-pbs-fm-3m-225.tar.lzma'
    old, conf = load_2018( tarball, nac = False )
    fc_new = candidate( 'phonondb_nonac' ).force_constants
    res['phonondb_2018'] = {
        'phonopy_conf_tags' : conf,
        'cell_a' : float( old.unitcell.cell[0][0] ),
        'max_abs_diff_force_constants' : float( np.abs(
            fc_new - old.force_constants ).max() ),
        'max_abs_force_constant' : float( np.abs( fc_new ).max() ) }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
