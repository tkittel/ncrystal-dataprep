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


# Phonons of LaBr3 from phonondb (mp-23263, PBEsol, with Born charges, also
# without the non-analytic term, as in the curves of the data file of
# NCrystal 4.4.6) and from the force constants of the Materials Project
# (mp-23263, pheasy, without Born charges): VDOS per element and per
# principal axis of the displacements of each site (output/vdos_*.txt), msd
# per element on finer meshes, the uij at 293K, harmonic Cv and entropy from
# mode sums, the frequencies at Gamma by representation (LO along a and c
# where there are Born charges), the sound velocities (along a and c, and
# the Debye mean over directions), and the branches along Gamma-M, Gamma-K
# and Gamma-A. Sites at the positions of COD 1540318 (Br of the data file of
# NCrystal 4.4.6 is at another position of the same orbit), settings found
# with phonons.match_setting. Also compares the phonondb files of 2018-04-17,
# from which the curves of NCrystal 4.4.6 were made, with the NIMS entry.
# Meshes are kept small, as memory is limited to well below 1 GB.

import json
import tarfile
import tempfile
from pathlib import Path

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 7.9648, 'b' : 7.9648, 'c' : 4.5119, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'La' : ( 1 / 3, 2 / 3, 0.25 ), 'Br' : ( 0.38506, 0.29878, 0.25 ) }
elements = ( 'La', 'Br' )
dos_qmax = 1.5e6
ca = cell['a'] / cell['c']

# Directions of the branches, in reciprocal lattice units of the hexagonal
# cell, and the end of xi (M, K and A).
DIRECTIONS = { 'Gamma-M' : ( ( 1, 0, 0 ), 0.5 ),
               'Gamma-K' : ( ( 1, 1, 0 ), 1 / 3 ),
               'Gamma-A' : ( ( 0, 0, 1 ), 0.5 ) }

def info():
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 176 )
    c.set_atomsites( [ ( el, *p ) for el, p in sites.items() ] )
    for el in elements:
        c.set_dyninfo_debyetemp( el, 200 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def load( which ):
    inp = matutils.subdir( 'input' )
    if which == 'mp':
        return phonons.load_mp( inp / 'mp-23263_force_constants.json.xz' )
    ph = phonons.load( inp / 'phonondb_mp-23263_phonopy_params.yaml.xz' )
    if which == 'phonondb_without_nac':
        ph.nac_params = None
    return ph

def mesh( n ):
    return [ n, n, round( n * ca ) | 1 ]

def converged( ph, temperature = 293.0, meshes = ( 13, 19, 25 ) ):
    # msd per element (Aa^2) on Gamma-centred n x n x m meshes (m about
    # n*a/c), and extrapolated linearly in 1/n from the last two.
    out = { 'meshes' : list( meshes ) }
    for n in meshes:
        ph.run_mesh( mesh( n ), is_gamma_center = True,
                     with_eigenvectors = True, is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.01 )
        d = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).mean( axis = 1 )
        for el in elements:
            sel = np.array( ph.primitive.symbols ) == el
            out.setdefault( el, [] ).append( float( d[sel].mean() ) )
    n1, n2 = meshes[-2:]
    for el in elements:
        m1, m2 = out[el][-2:]
        out[f'{el}_extrapolated'] = m2 + ( m2 - m1 ) * n1 / ( n2 - n1 )
    return out

temps = [ 5, 10, 15, 20, 30, 40, 50, 60, 80, 100, 150, 200, 250, 298.15,
          400, 600, 1000 ]

def thermal( ph, n = 25 ):
    # Harmonic Cv and entropy (J/(K mol LaBr3)) from mode sums (the primitive
    # cell has two formula units).
    ph.run_mesh( mesh( n ), is_gamma_center = True )
    ph.run_thermal_properties( temperatures = temps, cutoff_frequency = 0.01 )
    tp = ph.thermal_properties
    return { 'temperatures' : [ float( t ) for t in tp.temperatures ],
             'cv' : [ float( x ) / 2 for x in tp.heat_capacity ],
             'entropy' : [ float( x ) / 2 for x in tp.entropy ] }

def gamma( ph ):
    # Frequencies (THz) at Gamma by representation (phonopy's labels), and
    # the LO frequencies with the non-analytic term along a and c.
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-3 )
    ir = ph.irreps
    out = [ [ lbl, round( float( ir.frequencies[d[0]] ), 4 ) ]
            for lbl, d in zip( ir._ir_labels, ir._degenerate_sets,
                               strict = True ) if lbl ]
    to = np.sort( ir.frequencies )
    lo = {}
    for key, q in ( ( 'a', [ 1e-4, 0, 0 ] ), ( 'c', [ 0, 0, 1e-4 ] ) ):
        ph.run_qpoints( [ q ] )
        f = np.sort( ph.qpoints.frequencies[0] )
        lo[key] = [ round( float( x ), 4 ) for x in f
                    if np.abs( to - x ).min() > 0.01 ]
    return { 'modes' : out, 'lo' : lo }

def acoustic( ph, d, k = 0.01 ):
    # Velocities (km/s) of the three acoustic branches for a wave vector
    # along the cartesian direction d (x along a, z along c), at |q| = k
    # (1/Aa, no 2 pi), sorted.
    d = np.asarray( d, dtype = float ) / np.linalg.norm( d )
    ph.run_qpoints( [ ph.primitive.cell @ ( k * d ) ] )
    return [ float( x / k / 10 ) for x in ph.qpoints.frequencies[0][:3] ]

def sound( ph ):
    # Sound velocities along a and c, and the Debye mean velocity over
    # directions (Gauss-Legendre in cos(theta), velocities nearly isotropic
    # in the basal plane): <1/v^3> over directions and branches, v_D =
    # <1/v^3>^(-1/3), with the limiting Debye temperature it gives.
    out = { 'a' : acoustic( ph, ( 1, 0, 0 ) ),
            'c' : acoustic( ph, ( 0, 0, 1 ) ) }
    x, w = np.polynomial.legendre.leggauss( 16 )
    inv3 = 0.0
    for xi, wi in zip( x, w, strict = True ):
        v = acoustic( ph, ( np.sqrt( 1 - xi * xi ), 0, xi ) )
        inv3 += wi / 2 * np.mean( 1 / np.array( v )**3 )
    vd = float( inv3**( -1 / 3 ) )
    n = len( ph.primitive.masses ) / abs( np.linalg.det( ph.primitive.cell ) )
    out['debye_mean'] = vd
    out['debye0'] = float( 6.62607015e-34 / 1.380649e-23 * vd * 1e3
                           * ( 3 * n * 1e30 / ( 4 * np.pi ) )**( 1 / 3 ) )
    return out

def bands( ph ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 (and the end point),
    # followed through crossings by the eigenvector overlap of neighbouring
    # wave vectors (phonopy's band connection), with the largest second
    # difference of any branch.
    out = {}
    for name, ( h, end ) in DIRECTIONS.items():
        xi = np.round( np.append( np.arange( 0, end - 1e-9, 0.01 ), end ),
                       4 )
        q = np.outer( xi, h )
        ph.run_band_structure( [ q ], is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def compare_2018( tarball, ph ):
    # The phonondb files of 2018-04-17 (VASP inputs, FORCE_SETS, BORN)
    # against the phonopy object ph of the NIMS entry (without the
    # non-analytic term in both), on the same mesh: functional (GGA of
    # INCAR-force, PS is PBEsol), volume, and the largest relative
    # differences of msd (293K) and Cv (10 to 300K).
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
        old = phonopy.load( unitcell_filename = str( d / 'POSCAR-unitcell' ),
                            supercell_matrix = dim, primitive_matrix = 'auto',
                            force_sets_filename = str( d / 'FORCE_SETS' ),
                            is_nac = False, log_level = 0 )
    T = [ 10, 20, 50, 100, 300 ]
    res = {}
    for lbl, p in ( ( '2018', old ), ( 'nims', ph ) ):
        p.run_mesh( mesh( 19 ), is_gamma_center = True,
                    with_eigenvectors = True, is_mesh_symmetry = False )
        p.run_thermal_properties( temperatures = T )
        p.run_thermal_displacements( temperatures = [ 293.0 ],
                                     freq_min = 0.01 )
        u = p.thermal_displacements.thermal_displacements[0]
        res[lbl] = ( p.thermal_properties.heat_capacity,
                     u.reshape( -1, 3 ).mean( axis = 1 ),
                     abs( np.linalg.det( p.unitcell.cell ) ) )
    rel = lambda a, b: float( np.abs( a / b - 1 ).max() ) # noqa: E731
    return { 'gga' : gga, 'supercell' : dim.tolist(),
             'volume_2018' : res['2018'][2], 'volume_nims' : res['nims'][2],
             'max_rel_diff_msd' : rel( res['2018'][1], res['nims'][1] ),
             'max_rel_diff_cv' : rel( res['2018'][0], res['nims'][0] ) }

def candidate( which ):
    ph = load( which )
    rot, shift = phonons.match_setting( ph, info() )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift,
                           dos_qmax = dos_qmax )
    for s in res['sites'].values():
        s['anisotropy'] = matutils.anisotropy( [ a['U'] for a in s['axes'] ] )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    res['cell'] = [ round( float( x ), 5 ) for x in
                    np.linalg.norm( ph.unitcell.cell, axis = 1 ) ]
    res['positions'] = [ [ s, [ round( float( x ), 5 ) for x in p ] ] for s, p
                         in zip( ph.unitcell.symbols,
                                 ph.unitcell.scaled_positions,
                                 strict = True ) ]
    curves = res.pop( 'curves' )
    res['msd_meshes'] = converged( load( which ) )
    res['thermal'] = thermal( load( which ) )
    res['gamma'] = gamma( load( which ) )
    res['sound'] = sound( load( which ) )
    res['bands'] = bands( load( which ) )
    return res, curves

def main():
    out = matutils.subdir( 'output', create = True )
    titles = { 'phonondb' : 'LaBr3 from phonondb mp-23263 (PBEsol, with Born'
               ' charges)', 'phonondb_without_nac' : 'LaBr3 from phonondb'
               ' mp-23263 (PBEsol, without the non-analytic term)',
               'mp' : 'LaBr3 from the force constants of mp-23263 (pheasy)' }
    res = {}
    for which, title in titles.items():
        r, curves = candidate( which )
        phonons.write_curves( out / f'vdos_{which}.txt',
                              { 'curves' : curves }, title )
        res[which] = r
    res['phonondb_2018'] = compare_2018(
        matutils.subdir( 'input' ) / ( 'phonondb_2018_materials-id-23263-'
                                       'labr3-p6-3-m-176.tar.lzma' ),
        load( 'phonondb_without_nac' ) )
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
