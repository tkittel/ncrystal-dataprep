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




# Phonons of AlN from phonondb (mp-661, PBEsol, with Born charges, also
# without the non-analytic term as in the curves of the data file) and from
# the force constants of the Materials Project (mp-661, pheasy, without Born
# charges): VDOS per element and per principal axis of the displacements of
# each site (output/vdos_*.txt), msd per element on finer meshes, the uij at
# 293K, harmonic Cv and entropy from mode sums, the frequencies at Gamma by
# representation (LO along a and c where there are Born charges), the sound
# velocities (along a and c, and the Debye mean over directions), and the
# branches along Gamma-M, Gamma-K and Gamma-A. Sites as in the data file
# (Al at z=1/2), settings found with phonons.match_setting.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 3.11, 'b' : 3.11, 'c' : 4.98, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'Al' : ( 1 / 3, 2 / 3, 0.5 ), 'N' : ( 1 / 3, 2 / 3, 0.882 ) }
elements = ( 'Al', 'N' )
# Small meshes for the VDOS, as memory is limited to well below 1 GB.
dos_qmax = 1.5e6

# Directions of the branches, in reciprocal lattice units of the hexagonal
# cell, and the end of xi (M, K and A).
DIRECTIONS = { 'Gamma-M' : ( ( 1, 0, 0 ), 0.5 ),
               'Gamma-K' : ( ( 1, 1, 0 ), 1 / 3 ),
               'Gamma-A' : ( ( 0, 0, 1 ), 0.5 ) }

def info():
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 186 )
    c.set_atomsites( [ ( el, *p ) for el, p in sites.items() ] )
    for el in elements:
        c.set_dyninfo_debyetemp( el, 800 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def load( which ):
    inp = matutils.subdir( 'input' )
    if which == 'mp':
        return phonons.load_mp( inp / 'mp-661_force_constants.json.xz' )
    ph = phonons.load( inp / 'phonondb_mp-661_phonopy_params.yaml.xz' )
    if which == 'phonondb_without_nac':
        ph.nac_params = None
    return ph

def converged( ph, temperature = 293.0, meshes = ( 15, 23, 31 ) ):
    # msd per element (Aa^2) on Gamma-centred n x n x m meshes (m about
    # n*a/c), and extrapolated linearly in 1/n from the last two.
    out = { 'meshes' : list( meshes ) }
    for n in meshes:
        m = round( n * 3.11 / 4.98 ) | 1
        ph.run_mesh( [ n, n, m ], is_gamma_center = True,
                     with_eigenvectors = True, is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.05 )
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

temps = [ 10, 20, 30, 40, 50, 60, 80, 100, 150, 200, 250, 298.15, 400, 600,
          1000 ]

def thermal( ph, n = 31 ):
    # Harmonic Cv and entropy (J/(K mol AlN)) from mode sums (the primitive
    # cell has two formula units).
    m = round( n * 3.11 / 4.98 ) | 1
    ph.run_mesh( [ n, n, m ], is_gamma_center = True )
    ph.run_thermal_properties( temperatures = temps, cutoff_frequency = 0.05 )
    tp = ph.thermal_properties
    return { 'temperatures' : [ float( t ) for t in tp.temperatures ],
             'cv' : [ float( x ) / 2 for x in tp.heat_capacity ],
             'entropy' : [ float( x ) / 2 for x in tp.entropy ] }

def gamma( ph ):
    # Frequencies (THz) at Gamma by representation (phonopy's labels), and
    # the LO frequencies with the non-analytic term along a (E1) and c (A1).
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
    # (1/Aa, no 2 pi), sorted, with the polarisation of each (cartesian).
    d = np.asarray( d, dtype = float ) / np.linalg.norm( d )
    q = ph.primitive.cell @ ( k * d )
    ph.run_qpoints( [ q ], with_eigenvectors = True )
    f = ph.qpoints.frequencies[0][:3]
    ev = ph.qpoints.eigenvectors[0]
    m = np.sqrt( np.array( ph.primitive.masses ) )
    pol = []
    for i in range( 3 ):
        u = ( m[:, None] * ev[:, i].reshape( -1, 3 ) ).sum( 0 ).real
        pol.append( ( u / np.linalg.norm( u ) ).round( 3 ).tolist() )
    return [ float( x / k / 10 ) for x in f ], pol

def sound( ph ):
    # Sound velocities along a and c, and the Debye mean velocity over
    # directions (Gauss-Legendre in cos(theta), velocities isotropic in the
    # basal plane of a hexagonal crystal): <1/v^3> over directions and
    # branches, v_D = <1/v^3>^(-1/3).
    out = { 'a' : acoustic( ph, ( 1, 0, 0 ) ),
            'c' : acoustic( ph, ( 0, 0, 1 ) ) }
    x, w = np.polynomial.legendre.leggauss( 16 )
    inv3 = 0.0
    for xi, wi in zip( x, w, strict = True ):
        v, _ = acoustic( ph, ( np.sqrt( 1 - xi * xi ), 0, xi ) )
        inv3 += wi / 2 * np.mean( 1 / np.array( v )**3 )
    out['debye_mean'] = float( inv3**( -1 / 3 ) )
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
    titles = { 'phonondb' : 'AlN from phonondb mp-661 (PBEsol, with Born'
               ' charges)', 'mp' : 'AlN from the force constants of mp-661'
               ' (pheasy)' }
    res = {}
    for which in ( 'phonondb', 'phonondb_without_nac', 'mp' ):
        r, curves = candidate( which )
        if which in titles:
            phonons.write_curves( out / f'vdos_{which}.txt',
                                  { 'curves' : curves }, titles[which] )
        res[which] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
