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

# Phonons of CaO from phonondb (mp-2605, PBEsol, with Born charges): VDOS
# per element, msd at 293K, the frequencies at Gamma (TO, and LO along
# [100]), the sound velocities, and the branches along the directions
# measured by Saunderson and Peckham (1971). Also the same force constants
# without the non-analytic term (as used for the curves of NCrystal 4.4.6,
# for comparison only), and the force constants of the Materials Project
# (pheasy, with its Born charges). Both sites are cubic (m-3m), so the
# displacements are isotropic and no per-axis curves are kept.

import csv
import json

import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Ca' : ( 0, 0, 0 ), 'O' : ( 0.5, 0.5, 0.5 ) }

# Directions (cartesian) of the sound velocities: wave vector and
# polarisation.
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )

# Directions of the measured dispersion, in units of 2 pi/a of the cubic
# cell, with the largest xi (X at (1,0,0) and (1,1,0), L at (0.5,0.5,0.5)).
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }

def cubic_a( ph ):
    # Lattice parameter (Aa) of the cubic cell of phonopy's fcc primitive
    # cell (a quarter of its volume).
    return float( ( 4 * abs( np.linalg.det( ph.primitive.cell ) ) )**( 1 / 3 ) )

def reduced( ph, h ):
    # Wave vectors h (rows, units of 2 pi/a of the cubic cell) in reduced
    # coordinates of phonopy's primitive cell.
    return np.asarray( h, dtype = float ) @ ph.primitive.cell.T / cubic_a( ph )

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
    # vectors (phonopy's band connection), and per direction the largest
    # second difference of any branch. With Born charges, the
    # non-analytic term at xi=0 is that of the direction.
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        ph.run_band_structure( [ reduced( ph, np.outer( xi, h ) ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

# Wave vector (units of 2 pi/a) at zeta = 1 of the directions of Table 1
# of Saunderson and Peckham (zeta = q/qmax: X along [100] and [110], L
# along [111]).
ZETA = { '[q00]' : ( 1, 0, 0 ), '[qq0]' : ( 1, 1, 0 ),
         '[qqq]' : ( 0.5, 0.5, 0.5 ) }

def table1( ph ):
    # Frequencies (THz, sorted) at the wave vectors of Table 1 of
    # Saunderson and Peckham (at zeta = 0 the limit along the direction).
    rows = list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' )
                           / 'saunderson1971_table1.csv' ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )
    h = np.array( [ max( float( r['zeta'] ), 1e-4 )
                    * np.array( ZETA[r['direction']] ) for r in rows ] )
    ph.run_qpoints( reduced( ph, h ) )
    return [ [ r['branch'], r['direction'], float( r['zeta'] ),
               [ round( float( x ), 3 ) for x in f ] ]
             for r, f in zip( rows, ph.qpoints.frequencies, strict = True ) ]

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    params = inp / 'phonondb_mp-2605_phonopy_params.yaml.xz'
    res = {}
    for key in ( 'phonondb', 'phonondb_nonac', 'mp' ):
        if key == 'mp':
            ph = phonons.load_mp( inp / 'mp-2605_force_constants.json.xz' )
        else:
            ph = phonons.load( params )
        if key == 'phonondb_nonac':
            ph.nac_params = None
        res[key] = phonons.analyse( ph, temperature = 293.0, sites = sites )
        for k in [ k for k in res[key]['curves'] if '[' in k ]:
            del res[key]['curves'][k]
        for s in res[key]['sites'].values():
            del s['axes']
        res[key]['a'] = round( cubic_a( ph ), 5 )
        res[key]['gamma'] = gamma( ph )
        if key != 'phonondb_nonac':
            res[key]['sound'] = sound( ph )
            res[key]['bands'] = bands( ph )
            res[key]['table1'] = table1( ph )
    for key, title in ( ( 'phonondb', 'CaO from phonondb mp-2605 (PBEsol)' ),
                        ( 'phonondb_nonac', 'CaO from phonondb mp-2605 '
                          '(PBEsol), without the non-analytic term' ),
                        ( 'mp', 'CaO from the force constants of mp-2605 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
