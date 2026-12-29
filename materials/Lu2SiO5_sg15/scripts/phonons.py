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


# Phonons of Lu2SiO5 in phonondb (mp-16969, PBEsol, no Born charges): VDOS
# per element and per principal axis of the displacements of each site, the
# displacements (uij) at 293K of the sites at the positions of the neutron
# refinement of Gustafsson et al. 2001 (COD 2012009, in its setting), the
# msd on a denser mesh (convergence), and the mean sound velocity of the
# acoustic branches near Gamma (the Debye limit of the VDOS). Also compares
# the files of phonondb of 2018-04-17, from which the VDOS curves of
# NCrystal 4.4.6 were made, with the NIMS entry. Meshes are chosen to keep
# the memory below 1 GB.

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np
from produce import cell, cif_sites

from ncdataprep import matutils, phonons

HBAR_EVS = 6.582119569e-16

def lattice_rows( ph ):
    # The cell of the data file as rows (Aa), with a and b along those of
    # the unit cell of phonopy (whose a is tilted by 0.12 degrees from x).
    a, b, c, be = cell['a'], cell['b'], cell['c'], np.radians( cell['beta'] )
    ua, ub = ( v / np.linalg.norm( v ) for v in ph.unitcell.cell[:2] )
    return np.array( [ a * ua, b * ub, c * ( np.cos( be ) * ua + np.sin( be )
                                             * np.cross( ua, ub ) ) ] )

def compare_2018( tarball, ph ):
    # The phonondb files of 2018-04-17 (VASP inputs, FORCE_SETS, its
    # phonopy.conf) against the phonopy object ph of the NIMS entry, on the
    # same mesh: functional (GGA of INCAR-force, PS is PBEsol), volume, and
    # the largest relative differences of msd (293K) and Cv (10 to 300K).
    import phonopy
    with tempfile.TemporaryDirectory() as t:
        with tarfile.open( tarball ) as tf:
            tf.extractall( t, filter = 'data' )
        d = next( Path( t ).glob( '**/FORCE_SETS' ) ).parent
        conf = { k.strip() : v.split() for k, v in (
            line.split( '=' ) for line in
            ( d / 'phonopy.conf' ).read_text().splitlines() if '=' in line ) }
        gga = next( ( line.split( '=' )[1].strip() for line in
                      ( d / 'INCAR-force' ).read_text().splitlines()
                      if line.strip().startswith( 'GGA' ) ), 'none' )
        dim = np.array( [ int( x ) for x in conf['DIM'] ] )
        dim = dim.reshape( 3, 3 ) if dim.size == 9 else np.diag( dim )
        prim = conf.get( 'PRIMITIVE_AXIS' ) or conf.get( 'PRIMITIVE_AXES' )
        prim = ( np.array( [ float( Fraction( x ) ) for x in prim ] )
                 .reshape( 3, 3 ) if prim and prim[0].lower() != 'auto'
                 else 'auto' )
        old = phonopy.load( unitcell_filename = str( d / 'POSCAR-unitcell' ),
                            supercell_matrix = dim, primitive_matrix = prim,
                            force_sets_filename = str( d / 'FORCE_SETS' ),
                            is_nac = False, log_level = 0 )
    T = [ 10, 20, 50, 100, 300 ]
    res = {}
    for lbl, p in ( ( '2018', old ), ( 'nims', ph ) ):
        p.run_mesh( phonons.mesh_numbers( p, 40.0 ), is_gamma_center = True,
                    with_eigenvectors = True, is_mesh_symmetry = False )
        p.run_thermal_properties( temperatures = T )
        p.run_thermal_displacements( temperatures = [ 293.0 ],
                                     freq_min = 0.05 )
        u = p.thermal_displacements.thermal_displacements[0]
        res[lbl] = ( p.thermal_properties.heat_capacity,
                     u.reshape( -1, 3 ).mean( axis = 1 ),
                     abs( np.linalg.det( p.unitcell.cell ) ) )
    rel = lambda a, b: float( np.abs( a / b - 1 ).max() ) # noqa: E731
    return { 'gga' : gga, 'supercell' : dim.tolist(),
             'volume_2018' : res['2018'][2], 'volume_nims' : res['nims'][2],
             'max_rel_diff_msd' : rel( res['2018'][1], res['nims'][1] ),
             'max_rel_diff_cv' : rel( res['2018'][0], res['nims'][0] ) }

def msd_dense( ph, length ):
    # msd per element at 293K on a mesh of about this length (Aa).
    ph.run_mesh( phonons.mesh_numbers( ph, length ), with_eigenvectors = True,
                 is_mesh_symmetry = False, is_gamma_center = True )
    ph.run_thermal_displacements( temperatures = [ 293.0 ], freq_min = 0.05 )
    u = ph.thermal_displacements.thermal_displacements[0].reshape( -1, 3 )
    syms = np.array( ph.primitive.symbols )
    return { 'mesh' : [ int( x ) for x in ph.mesh.mesh_numbers ],
             'msd' : { el : float( u[syms == el].mean() )
                       for el in dict.fromkeys( syms ) } }

def sound_velocities( ph, ndir = 400, qlen = 0.01 ):
    # Velocities (m/s) of the three acoustic branches along ndir directions
    # spread over the sphere (Fibonacci points), from their frequencies at
    # a wave vector of qlen (1/Aa, without 2 pi), and the Debye mean
    # v_D = (mean of v^-3 over branches and directions)^(-1/3), with the
    # Debye energy (eV) and low-energy limit g = 3 E^2 / E_D^3 (per atom,
    # normalised VDOS) it gives.
    i = np.arange( ndir ) + 0.5
    th, phi = np.arccos( 1 - 2 * i / ndir ), np.pi * ( 1 + 5**0.5 ) * i
    dirs = np.c_[ np.sin( th ) * np.cos( phi ), np.sin( th ) * np.sin( phi ),
                  np.cos( th ) ]
    rec = np.linalg.inv( ph.primitive.cell ) # columns: reciprocal vectors
    qs = ( qlen * dirs ) @ np.linalg.inv( rec ).T # in reduced coordinates
    ph.run_qpoints( qs )
    f = np.sort( ph.qpoints.frequencies, axis = 1 )[:, :3]
    v = f * 1e12 / ( qlen * 1e10 ) # THz / (1/Aa) = m/s per unit 2 pi
    vd = float( np.mean( v**-3.0 )**( -1 / 3 ) )
    n = len( ph.primitive.symbols ) / abs( np.linalg.det(
        ph.primitive.cell ) )
    ed = HBAR_EVS * vd * ( 6 * np.pi**2 * n * 1e30 )**( 1 / 3 )
    return { 'q_inv_AA' : qlen, 'directions' : ndir,
             'v_mean_branch_m_s' : [ float( x ) for x in v.mean( axis = 0 ) ],
             'v_debye_m_s' : vd, 'atoms_per_AA3' : float( n ),
             'debye_energy_eV' : float( ed ),
             'debye_coefficient_per_eV3' : float( 3 / ed**3 ) }

def main():
    inp = matutils.subdir( 'input' )
    params = inp / 'phonondb_mp-16969_phonopy_params.yaml.xz'
    res_2018 = compare_2018( inp / ( 'phonondb_2018_materials-id-16969-'
                                     'lu2sio5-c2-c-15.tar.lzma' ),
                             phonons.load( params ) )
    ph = phonons.load( params )
    sites = { lbl : pos for lbl, ( _, pos, _ ) in cif_sites().items() }
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           cell = lattice_rows( ph ), length = 120.0,
                           dos_qmax = 4e5 )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'Lu2SiO5 from phonondb mp-16969 (PBEsol)' )
    del res['curves']
    res['msd_dense'] = msd_dense( ph, 170.0 )
    res['sound'] = [ sound_velocities( ph, qlen = q )
                     for q in ( 0.003, 0.01, 0.03 ) ]
    res['phonondb_2018'] = res_2018
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
