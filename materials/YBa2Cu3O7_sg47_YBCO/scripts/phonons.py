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


# Analyses the phonons of each machine-learned potential (scripts/mlip.py,
# output/mlip_<model>/): VDOS per element, per site and per principal axis
# of each site, msd and uij at 293K (ncdataprep.phonons.analyse), the
# diagonal uij of each site at the temperatures of the measured ones, the
# zone-centre modes with their irreducible representations and character
# (share of each site and direction in the eigenvector), and branches along
# the three axes. Sites are labelled as by Williams et al. 1988: O1 chain,
# O2 and O3 plane (along a and b of Cu2), O4 apical.

import json
import lzma
import sys

import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Y' : ( 0.5, 0.5, 0.5 ), 'Ba' : ( 0.5, 0.5, 0.18393 ),
          'Cu1' : ( 0.0, 0.0, 0.0 ), 'Cu2' : ( 0.0, 0.0, 0.35501 ),
          'O1' : ( 0.0, 0.5, 0.0 ), 'O2' : ( 0.5, 0.0, 0.37819 ),
          'O3' : ( 0.0, 0.5, 0.37693 ), 'O4' : ( 0.0, 0.0, 0.15840 ) }
TEMPS = ( 45.0, 90.0, 293.15, 296.0 )
THZ2CM = 33.35641

def load( d ):
    import phonopy
    with lzma.open( d / 'phonopy_params.yaml.xz' ) as f:
        raw = f.read()
    tmp = d / '_tmp_params.yaml'
    tmp.write_bytes( raw )
    try:
        ph = phonopy.load( tmp, log_level = 0, produce_fc = True,
                           symmetrize_fc = True )
    finally:
        tmp.unlink()
    return ph

def _dist( p, q ):
    d = np.asarray( p ) - np.asarray( q )
    return float( np.linalg.norm( d - np.round( d ) ) )

def site_of_atoms( ph ):
    # Site label of each atom of the primitive cell of phonopy (the sites
    # and their images under z -> -z).
    return [ min( sites, key = lambda s, p = p: min(
        _dist( p, sites[s] ), _dist( p, np.multiply( sites[s],
                                                     ( 1, 1, -1 ) ) ) ) )
             for p in ph.primitive.scaled_positions ]

def gamma_modes( ph ):
    # Frequencies (cm-1) at Gamma with irreps, and for each mode the share
    # of each site and direction (a, b, c) in the eigenvector, and the sign
    # of the product of the c displacements of O2 and O3 in the upper half
    # of the cell (+1 in phase, -1 out of phase).
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-4 )
    irr = ph.irreps
    lab = [ None ] * len( irr.frequencies )
    for deg, lb in zip( irr.band_indices, irr._ir_labels, strict = True ):
        for i in deg:
            lab[i] = lb
    ev = irr.eigenvectors
    at = site_of_atoms( ph )
    z = ph.primitive.scaled_positions[:, 2] % 1.0
    m = np.repeat( ph.primitive.masses, 3 )
    out = []
    for i, f in enumerate( irr.frequencies ):
        e = ev[:, i]
        e = ( e * np.conj( e[np.argmax( np.abs( e ) )] ) ).real
        e /= np.linalg.norm( e )
        w = {}
        for k, s in enumerate( at ):
            w.setdefault( s, np.zeros( 3 ) )
            w[s] += e[3*k:3*k+3]**2
        u = e / np.sqrt( m )
        def uz( s, u = u ):
            return sum( u[3*k+2] for k, t in enumerate( at )
                        if t == s and z[k] < 0.5 )
        p = uz( 'O2' ) * uz( 'O3' )
        out.append( { 'cm1' : float( f * THZ2CM ), 'irrep' : lab[i],
                      'weights' : { s : [ round( float( x ), 4 ) for x in v ]
                                    for s, v in w.items() },
                      'o23_phase' : int( np.sign( p ) ) if abs( p ) > 1e-4
                      * np.abs( u ).max()**2 else 0 } )
    return out

DIRECTIONS = { 'Gamma-X' : ( 1, 0, 0 ), 'Gamma-Y' : ( 0, 1, 0 ),
               'Gamma-Z' : ( 0, 0, 1 ) }

def bands( ph ):
    # Branches (THz) along DIRECTIONS, xi 0 to 0.5 in steps of 0.02,
    # followed through crossings by the eigenvector overlap of neighbouring
    # wave vectors (phonopy's band connection), and per direction the largest
    # second difference of any branch.
    xi = np.round( np.arange( 0, 0.5001, 0.02 ), 2 )
    out = {}
    for name, h in DIRECTIONS.items():
        ph.run_band_structure( [ np.outer( xi, h ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def site_curves( ph, res, mesh ):
    # Partial DOS of each site on the mesh of the element curves (normalised
    # to 1/eV, on the egrid of res), and the msd of each site at TEMPS from
    # the diagonal of its uij (crystal axes).
    at = site_of_atoms( ph )
    egrid = res['curves']['egrid']
    ph.run_mesh( mesh, with_eigenvectors = True, is_mesh_symmetry = True,
                 is_gamma_center = True )
    E = ph.mesh.frequencies * phonons.THZ2EV
    ev, qw = ph.mesh.eigenvectors, ph.mesh.weights
    sig = max( 0.5 * ( egrid[1] - egrid[0] ), 0.08 * phonons.THZ2EV
               * res['mesh'][0] / mesh[0] )
    curves = {}
    for s in sites:
        ks = [ k for k, t in enumerate( at ) if t == s ]
        w = qw[:, None] * sum( ( np.abs( ev[:, 3*k:3*k+3, :] )**2 )
                               .sum( axis = 1 ) for k in ks )
        curves[f'site_{s}'] = phonons._normalised(
            egrid, phonons._smear( E, w, egrid, sig ) )
    ph.run_mesh( res['mesh'], with_eigenvectors = True,
                 is_mesh_symmetry = False, is_gamma_center = True )
    ph.run_thermal_displacement_matrices( temperatures = list( TEMPS ),
                                          freq_min = 0.05 )
    U = ph.thermal_displacement_matrices.thermal_displacement_matrices
    diag = {}
    for s in sites:
        ks = [ k for k, t in enumerate( at ) if t == s ]
        diag[s] = { f'{t:g}' : [ round( float( np.mean(
            [ U[i][k][a, a] for k in ks ] ) ), 6 ) for a in range( 3 ) ]
                    for i, t in enumerate( TEMPS ) }
    return curves, diag

def main():
    out = matutils.subdir( 'output' )
    dirs = sorted( out.glob( 'mlip_*' ) ) if len( sys.argv ) < 2 else [
        out / f'mlip_{m}' for m in sys.argv[1:] ]
    for d in dirs:
        model = d.name.removeprefix( 'mlip_' )
        ph = load( d )
        modes = gamma_modes( ph )
        res = phonons.analyse( ph, temperature = 293.0, sites = sites )
        curves, diag = site_curves( ph, res, res['dos_mesh'] )
        res['curves'].update( curves )
        phonons.write_curves( d / 'vdos.txt', res,
                              f'YBa2Cu3O7 from {model} (phonopy, cell of '
                              'Williams et al. 1988)' )
        for k in curves:
            c = res['curves'][k]
            s = k.removeprefix( 'site_' )
            res['sites'][s]['mean_energy'] = float( np.trapezoid(
                res['curves']['egrid'] * c, res['curves']['egrid'] ) )
            res['sites'][s]['uii_T'] = diag[s]
        del res['curves']
        res['gamma_modes'] = modes
        res['bands'] = bands( ph )
        ( d / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                           + '\n' )
        el = res['elements']
        print( f'{model}: mesh {res["mesh"]}, dos mesh {res["dos_mesh"]}, '
               f'imaginary {res["n_imaginary"]} (min '
               f'{res["min_frequency_THz"]:.3f} THz), msd 293K '
               + ', '.join( f'{e} {v["msd"]:.5f}' for e, v in el.items() ) )
        print( '  site msd 296K: ' + ', '.join(
            f'{s} {sum( v["uii_T"]["296"] ) / 3:.5f}'
            for s, v in res['sites'].items() ) )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
