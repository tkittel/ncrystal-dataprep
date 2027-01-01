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


# Phonon frequencies of the candidates at the wave vectors of the dispersion
# of hcp Co measured by Wakabayashi, Scherm and Smith 1982 (Fig. 4,
# input/wakabayashi1982_fig4.csv), the zone-centre and A-point modes, and
# branches along the measured directions, in output/dispersion.json: for
# each machine-learned potential (output/mlip_<model>/) in the measured and
# in its relaxed cell, and for the Born-von Karman model of fcc
# Co0.92Fe0.08 of Svensson et al. 1979 placed on the hcp lattice
# (hcp_from_fcc), with its msd and elastic Debye temperature.

import csv
import json

import numpy as np
from phonons import (
    MASS_CO,
    THZ2MEV,
    _directions,
    debye_elastic,
    load,
    svensson_shells,
)

from ncdataprep import bvk, matutils

A, C = 2.5074, 4.0699  # Aa, cell of the data file (COD 9010967)
# Panels of the input and the directions of ncdataprep.bvk (Gamma and M are
# listed once, under their own names).
PANELS = { 'Gamma-K-M [zz0]' : '[xixi0]', 'M-Gamma [z00]' : '[xi00]',
           'M' : '[xi00]', 'Gamma' : '[00xi]', 'Gamma-A [00z]' : '[00xi]' }
# the same directions in reduced coordinates of the hexagonal cell
# (gamma = 120 degrees, as the phonopy cells of scripts/mlip.py)
REDUCED = { '[xixi0]' : ( 1, 1, 0 ), '[xi00]' : ( 1, 0, 0 ),
            '[00xi]' : ( 0, 0, 1 ) }
XI = np.round( np.arange( 0, 0.5 + 1e-9, 0.0125 ), 4 )

def markers():
    # (panel, direction, zeta, frequency in THz) of the input.
    fn = matutils.subdir( 'input' ) / 'wakabayashi1982_fig4.csv'
    with fn.open() as f:
        rows = list( csv.DictReader( line for line in f
                                     if not line.startswith( '#' ) ) )
    return [ ( r['panel'], PANELS[r['panel']], float( r['zeta'] ),
               float( r['frequency_THz'] ) ) for r in rows ]

def hcp_from_fcc( a, c ):
    # The force constants of Svensson et al. on the hcp lattice. With [111]
    # of fcc along c, the bonds within a close-packed plane and to the
    # planes next to it are those of fcc at the same vectors (the plane
    # below by the mirror z -> -z, as hcp stacks ABA where fcc stacks ABC).
    # Bonds to planes two apart differ between fcc and hcp and are left out
    # (6 of the 24 third and 6 of the 12 fourth neighbours of fcc), and the
    # neighbour of hcp at (0, 0, c) gets none. The matrices of bonds within
    # a plane are averaged with their mirror images, as the basal plane is a
    # mirror plane of hcp but not of fcc. Positions are those of fcc for the
    # ideal c/a, scaled to a and c.
    R = np.array( [ np.array( [ 1, 1, -2 ] ) / np.sqrt( 6 ),
                    np.array( [ -1, 1, 0 ] ) / np.sqrt( 2 ),
                    np.array( [ 1, 1, 1 ] ) / np.sqrt( 3 ) ] )
    M = np.diag( [ 1.0, 1.0, -1.0 ] )
    af = np.sqrt( 2 ) * a  # fcc cell with the nearest neighbour distance a
    rs, phis = bvk.neighbours( svensson_shells() )
    shells = []
    for m, p in zip( rs, phis, strict = True ):
        r, T = R @ m * af / 2, R @ p @ R.T
        n = round( float( r[2] ) / ( af / np.sqrt( 3 ) ) )
        if n not in ( 0, 1 ):
            continue
        if n == 0:
            T = ( T + M @ T @ M ) / 2
        shells.append( ( np.array( [ r[0], r[1], n * c / 2 ] ), T ) )
    return bvk.hcp( a, c, shells )

def bvk_results( pts ):
    model = hcp_from_fcc( A, C )
    def f( d, xi ):
        return bvk.hcp_energies( model, MASS_CO, bvk.hcp_q( model, d, xi )
                                 ) / THZ2MEV
    q = 0.01 * _directions()
    v = 2 * np.pi * bvk.hcp_energies( model, MASS_CO, q )[:, :3] / THZ2MEV \
        * 1e12 / 0.01e10
    Ew = bvk.hcp_mesh_energies( model, MASS_CO, 48, 6, 4 )
    return {
        'markers_THz' : [ f( d, [ z ] )[0].round( 4 ).tolist()
                          for _, d, z, _ in pts ],
        'gamma_THz' : f( '[00xi]', [ 0 ] )[0].round( 4 ).tolist(),
        'A_THz' : f( '[00xi]', [ 0.5 ] )[0].round( 4 ).tolist(),
        'bands' : { d : [ ( np.r_[ 0 if b[1] == 'A' else E[0], E[1:] ]
                            / THZ2MEV ).round( 4 ).tolist() for b, E in
                          bvk.hcp_bands( model, MASS_CO, d,
                                         np.r_[ 1e-4, XI[1:] ] ).items() ]
                    for d in REDUCED },
        'theta_elastic' : round( debye_elastic(
            v, np.sqrt( 3 ) / 4 * A**2 * C ), 1 ),
        'msd' : round( bvk.msd( Ew, MASS_CO, 293.15 ), 6 ) }

def mlip_results( ph, pts ):
    ph.run_qpoints( [ np.array( REDUCED[d] ) * z for _, d, z, _ in pts ] )
    out = { 'markers_THz' : ph.qpoints.frequencies.round( 4 ).tolist() }
    ph.run_qpoints( [ [ 0, 0, 0 ], [ 0, 0, 0.5 ] ] )
    g = ph.qpoints.frequencies.round( 4 )
    out['gamma_THz'], out['A_THz'] = g[0].tolist(), g[1].tolist()
    out['bands'] = {}
    for d, h in REDUCED.items():
        ph.run_band_structure( [ np.outer( XI, h ) ],
                               is_band_connection = True )
        out['bands'][d] = np.array( ph.band_structure.frequencies[0]
                                    ).T.round( 4 ).tolist()
    return out

def main():
    out = matutils.subdir( 'output' )
    pts = markers()
    res = { 'xi' : XI.tolist(), 'svensson1979_on_hcp' : bvk_results( pts ),
            'models' : {} }
    for d in sorted( out.glob( 'mlip_*' ) ):
        model = d.name.removeprefix( 'mlip_' )
        res['models'][model] = { tag : mlip_results( load(
            d / f'phonopy_params_hcp_{tag}.yaml.xz' ), pts )
                                 for tag in ( 'measured', 'relaxed' ) }
        print( model, 'done' )
    b = res['svensson1979_on_hcp']
    print( 'Svensson et al. on hcp: Gamma', b['gamma_THz'], 'A', b['A_THz'],
           'theta_elastic', b['theta_elastic'], 'msd', b['msd'] )
    ( out / 'dispersion.json' ).write_text( json.dumps( res ) + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
