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


# Phonons of MgF2 from phonondb (mp-1249, PBEsol, with Born charges) and
# from the force constants of the Materials Project (mp-1249, VASP and
# pheasy, with Born charges): VDOS per element and per principal axis of the
# displacements of each site, the displacements (uij) at 293K, the
# frequencies at Gamma by representation (with LO along a and c), the
# sound velocities, and the branches along the directions measured by
# Almairac and Benoit (1974).

import json

import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Mg' : ( 0, 0, 0 ), 'F' : ( 0.3028, 0.3028, 0 ) }

# Directions (cartesian, tetragonal axes) of the sound velocities of
# Almairac and Benoit (Table 5), wave vector and polarisation.
SOUND = ( ( '[001]', '[001]', ( 0, 0, 1 ), ( 0, 0, 1 ) ),
          ( '[001]', '[100]', ( 0, 0, 1 ), ( 1, 0, 0 ) ),
          ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[001]', ( 1, 0, 0 ), ( 0, 0, 1 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ) )

# Directions of the measured dispersion (Almairac and Benoit, Fig. 4), in
# reciprocal lattice units of the tetragonal cell.
DIRECTIONS = { 'Gamma-M' : ( 1, 1, 0 ), 'Gamma-X' : ( 1, 0, 0 ),
               'Gamma-Z' : ( 0, 0, 1 ) }

def gamma( ph ):
    # Frequencies (THz) at Gamma by representation (phonopy's labels), and
    # the LO frequencies with the non-analytic term along a (Eu) and c
    # (A2u), if ph has Born charges.
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-3 )
    ir = ph.irreps
    out = [ [ lbl, round( float( ir.frequencies[d[0]] ), 4 ) ]
            for lbl, d in zip( ir._ir_labels, ir._degenerate_sets,
                               strict = True ) if lbl ]
    lo = {}
    if ph.nac_params:
        to = np.sort( ir.frequencies )
        for key, q in ( ( 'a', [ 1e-4, 0, 0 ] ), ( 'c', [ 0, 0, 1e-4 ] ) ):
            ph.run_qpoints( [ q ] )
            f = np.sort( ph.qpoints.frequencies[0] )
            lo[key] = [ round( float( x ), 4 ) for x in f
                        if np.abs( to - x ).min() > 0.01 ]
    return { 'modes' : out, 'lo' : lo }

def sound( ph, k = 0.01 ):
    # Sound velocities (km/s) along the directions of SOUND, from the
    # acoustic branch of that polarisation (largest overlap with the mass
    # weighted mean displacement) at a wave vector of k (1/Aa, no 2 pi).
    cell = ph.primitive.cell
    m = np.array( ph.primitive.masses )
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, dtype = float )
        qc = k * d / np.linalg.norm( d )
        q = cell @ qc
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
    # Branches (THz) along DIRECTIONS, xi 0 to 0.5 in steps of 0.01,
    # followed through crossings by the eigenvector overlap of neighbouring
    # wave vectors (phonopy's band connection), and per direction the largest
    # second difference of any branch. The non-analytic term, if any, is
    # that of the direction at xi=0.
    xi = np.round( np.arange( 0, 0.5001, 0.01 ), 2 )
    out = {}
    for name, h in DIRECTIONS.items():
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

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-1249_phonopy_params.yaml.xz' ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-1249_force_constants.json.xz' ) ) ):
        res[key] = phonons.analyse( ph, temperature = 293.0, sites = sites )
        res[key]['cell'] = [ round( float( x ), 5 ) for x in
                             np.linalg.norm( ph.unitcell.cell, axis = 1 ) ]
        res[key]['gamma'] = gamma( ph )
        res[key]['sound'] = sound( ph )
        res[key]['bands'] = bands( ph )
    for key, title in ( ( 'phonondb', 'MgF2 from phonondb mp-1249 (PBEsol)' ),
                        ( 'mp', 'MgF2 from the force constants of mp-1249 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
