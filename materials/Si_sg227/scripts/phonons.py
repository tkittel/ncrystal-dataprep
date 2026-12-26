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

# Phonons of Si from the sixth-neighbour Born-von Karman model of Flensburg
# and Stewart (1999, Table I, fitted to measured phonons, scripts/
# bvk_diamond.py), from phonondb (mp-149, PBEsol) and from the force
# constants of the Materials Project (mp-149, PBE, pheasy), all through
# phonopy: VDOS, msd at 293K and branches along the directions measured by
# Nilsson and Nelin (1972). Also checks of the model against Flensburg and
# Stewart: the equivalent Debye frequencies (Table II), the Debye-Waller
# factor at 293K and its derivatives (Table III), and the frequencies of
# phonopy against those of the dynamical matrix of bvk_diamond.py.

import csv
import json

import bvk
import bvk_diamond as bd
import numpy as np

from ncdataprep import matutils, phonons

MASS = 28.0855
A = 5.4307 # Aa, the cell of the data file
THZ = 4.135667696 # meV

# Directions of the measured dispersion, wave vector at xi=1 in units of
# 2pi/a of the cubic cell, and the largest xi.
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }

def table( name ):
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def force_constants():
    # {symbol: N/m} of Table I of Flensburg and Stewart.
    return { r['symbol'] : float( r['value (N/m)'] )
             for r in table( 'flensburg1999_table1.csv' ) }

def model( fc ):
    return bd.neighbours( bd.shells( fc ) )

def checks( fc ):
    # The model against Tables II and III of Flensburg and Stewart.
    Ew = bd.mesh_energies( model( fc ), MASS )
    nuD = bd.debye_frequencies( Ew, range( -2, 9 ) )
    def b293( f ):
        e = bd.mesh_energies( model( f ), MASS, 32, 4, 4 )
        return 8 * np.pi**2 * bvk.msd( e, MASS, 293.0 )
    b0 = b293( fc )
    dbdp = {}
    for k in fc:
        f2 = dict( fc )
        f2[k] += 0.1
        dbdp[k] = round( ( b293( f2 ) - b0 ) / 0.1, 4 )
    return { 'nu_D_THz' : { str( n ) : round( v, 3 ) for n, v in nuD.items() },
             'B_293K' : round( 8 * np.pi**2 * bvk.msd( Ew, MASS, 293.0 ), 4 ),
             'msd_293K' : round( bvk.msd( Ew, MASS, 293.0 ), 6 ),
             'msd_293.15K' : round( bvk.msd( Ew, MASS, 293.15 ), 6 ),
             'dB_dP_AA2_per_Nm_mesh32' : dbdp }

def to_prim( ph, qconv ):
    # Wave vectors in units of 2pi/a of the cubic cell to reduced
    # coordinates of the primitive cell of phonopy.
    P = ph.primitive.cell
    a = ( 4 * abs( np.linalg.det( P ) ) )**( 1 / 3 )
    return np.asarray( qconv, dtype = float ) @ P.T / a

def bands( ph ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 in xi, followed
    # through crossings by the eigenvector overlap of neighbouring wave
    # vectors (phonopy's band connection), and the largest second difference
    # of any branch per direction.
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-4, 0.01 ), 2 )
        ph.run_band_structure( [ to_prim( ph, np.outer( xi, h ) ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def measured():
    # Phonons of Nilsson and Nelin (1972) at 300K: (label, q in units of
    # 2pi/a, frequency and error in THz), from Tables I and II.
    out = [ ( r['block'], [ float( r[k] ) for k in ( 'qx', 'qy', 'qz' ) ],
              float( r['nu (THz)'] ), float( r['nu error'] ) )
            for r in table( 'nilsson1972_table1.csv' ) ]
    # (columns by position: the error columns share a name)
    lines = ( matutils.subdir( 'input' ) / 'nilsson1972_table2.csv'
              ).read_text().splitlines()
    rows = list( csv.reader( r for r in lines if not r.startswith( '#' ) ) )
    out += [ ( r[0], [ float( x ) for x in r[1:4] ], float( r[4] ),
               float( r[5] ) ) for r in rows[1:] if r[4] != '...' ]
    return out

def at_measured( ph ):
    # Frequencies (THz) of all branches at the wave vectors of measured().
    m = measured()
    ph.run_qpoints( to_prim( ph, [ x[1] for x in m ] ) )
    return [ [ round( float( x ), 3 ) for x in f ]
             for f in ph.qpoints.frequencies ]

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    fc = force_constants()
    nb = model( fc )
    ph_bvk = bd.phonopy_model( nb, A, MASS )
    q = np.array( [ [ 1, 0, 0 ], [ .5, .5, .5 ], [ .3, .3, 0 ],
                    [ .7, .4, 0 ] ] )
    ph_bvk.run_qpoints( to_prim( ph_bvk, q ) )
    dev = np.abs( ph_bvk.qpoints.frequencies
                  - bd.energies( nb, MASS, q ) / THZ ).max()
    assert dev < 1e-4, dev
    res = { 'bvk' : { 'checks' : checks( fc ),
                      'phonopy_vs_dynamical_matrix_THz' : float( dev ) } }
    models = ( ( 'bvk', ph_bvk, 'Si from the force constants of Flensburg and '
                 'Stewart 1999' ),
               ( 'phonondb', phonons.load(
                   inp / 'phonondb_mp-149_phonopy_params.yaml.xz' ),
                 'Si from phonondb mp-149 (PBEsol)' ),
               ( 'mp', phonons.load_mp(
                   inp / 'mp-149_force_constants.json.xz' ),
                 'Si from the force constants of mp-149 (Materials Project, '
                 'pheasy)' ) )
    for key, ph, title in models:
        r = phonons.analyse( ph, temperature = 293.15, sites = {
            'Si' : tuple( ph.unitcell.scaled_positions[0] ) } )
        r['a'] = round( float( ( 4 * abs( np.linalg.det(
            ph.primitive.cell ) ) )**( 1 / 3 ) ), 5 )
        r['bands'] = bands( ph )
        r['at_measured'] = at_measured( ph )
        ph.run_qpoints( to_prim( ph, [ [ 0, 0, 0 ] ] ) )
        r['gamma_THz'] = round( float( ph.qpoints.frequencies[0].max() ), 3 )
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        res.setdefault( key, {} ).update( r )
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
