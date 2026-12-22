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


# Phonons of corundum from phonondb (mp-1143, PBEsol) and from the force
# constants of the Materials Project (mp-1143, VASP and pheasy): VDOS per
# element and per principal axis of the displacements of each site, the
# displacements (uij) at 293.15K in the setting of the data file, and the
# frequencies at the wave vectors measured by Schober et al. (1993).

import csv
import itertools
import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 4.757, 'b' : 4.757, 'c' : 12.9877, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'Al' : ( 0, 0, 0.35218 ), 'O' : ( 0.30625, 0, 0.25 ) }

# Hexagonal setting of Schober et al. (Table 1, a_h = a1-a2, b_h = a2-a3,
# c_h = a1+a2+a3, obverse): the same structure with O at x = 0.694.
sites_schober = { 'Al' : ( 0, 0, 0.352 ), 'O' : ( 0.694, 0, 0.25 ) }
# Rows: rhombohedral Bravais vectors in units of the hexagonal ones (so
# rhombohedral reciprocal indices are M @ hexagonal ones).
M = np.array( [ [ 2, 1, 1 ], [ -1, 1, 1 ], [ -1, -2, 1 ] ] ) / 3
directions = { 'Gamma-Z' : ( 1, 1, 1 ), 'Gamma-A' : ( 0, 1, 0 ),
               'Gamma-D' : ( 1, 0, 1 ) }
tables = { 5 : 'Gamma-Z', 6 : 'Gamma-Z', 7 : 'Gamma-Z', 8 : 'Gamma-A',
           9 : 'Gamma-A', 10 : 'Gamma-D', 11 : 'Gamma-D' }

def info( s ):
    # The structure with sites s.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '167:h' )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in s.items() ] )
    for el in s:
        c.set_dyninfo_debyetemp( el, 600 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def measured():
    # Rows (table, representation, xi, branch, THz, error) of Schober et al.
    with ( matutils.subdir( 'input' ) / 'schober1993_tables5-11.csv'
          ).open() as f:
        return [ ( int( r['table'] ), r['rep'], float( r['xi'] ),
                   int( r['branch'] ), float( r['nu'] ), float( r['err'] ) )
                 for r in csv.DictReader( line for line in f
                                          if not line.startswith( '#' ) ) ]

def hex_setting( ph, s ):
    # Hexagonal cell (rows, Aa, cartesian axes of phonopy) built from the
    # rhombohedral primitive cell of ph, and origin shift t, such that the
    # atoms of ph are at the positions of the structure with sites s plus t
    # (phonons.match_setting only permutes the axes of the unit cell).
    inf = info( s )
    ours = [ ( a.atomData.displayLabel(), np.array( p ) )
             for a in inf.atominfos for p in a.positions ]
    prim = ph.primitive
    cart = prim.scaled_positions @ prim.cell
    best = None
    for perm in itertools.permutations( range( 3 ) ):
        for sgn in ( 1, -1 ):
            Ah = np.linalg.solve( M, sgn * prim.cell[list( perm )] )
            g = Ah @ Ah.T
            if abs( g[0, 1] / g[0, 0] + 0.5 ) > 1e-3 or abs( g[0, 2] ) > 1e-3:
                continue
            xh = np.linalg.solve( Ah.T, cart.T ).T
            p0 = xh[prim.symbols.index( 'Al' )]
            for el0, q in ours:
                if el0 != 'Al':
                    continue
                t = p0 - q
                dev = 0.0
                for el, x in zip( prim.symbols, xh, strict = True ):
                    d = np.array( [ p for e, p in ours if e == el ] ) \
                        - ( x - t )
                    d -= np.round( d )
                    dev = max( dev, np.linalg.norm( d, axis = 1 ).min() )
                key = ( round( dev, 3 ), np.linalg.det( Ah ) < 0 )
                if best is None or key < best[0]:
                    best = ( key, Ah, t )
    if best[0][0] > 0.05:
        raise SystemExit( f'no hexagonal setting matches ({best[0][0]})' )
    return best[1], best[2]

def dispersion( ph ):
    # Frequencies (THz, sorted) of ph at the measured wave vectors, by
    # direction and xi.
    Ah, _ = hex_setting( ph, sites_schober )
    recip = np.linalg.inv( Ah ).T   # rows, no 2pi
    out = {}
    for name, hr in directions.items():
        out[name] = {}
        for xi in np.arange( 0.05, 0.501, 0.05 ):
            hh = np.linalg.solve( M, xi * np.array( hr, dtype = float ) )
            ph.run_qpoints( [ ph.primitive.cell @ ( hh @ recip ) ] )
            f = np.sort( ph.qpoints.frequencies[0] )
            out[name][f'{xi:.2f}'] = [ round( float( x ), 4 ) for x in f ]
    return out

def bands( ph ):
    # Dense branches (THz) along the measured directions, xi 0 to 0.5 in
    # steps of 0.01 (rhombohedral, as Schober et al.), followed through
    # crossings by the eigenvector overlap of neighbouring wave vectors
    # (phonopy's band connection). Also, per direction, the largest step and
    # second difference of any branch, and the number of steps at which
    # following the branches changed the order of the frequencies.
    Ah, _ = hex_setting( ph, sites_schober )
    recip = np.linalg.inv( Ah ).T
    xi = np.round( np.arange( 0, 0.5001, 0.01 ), 2 )
    out = {}
    for name, hr in directions.items():
        hh = np.linalg.solve( M, np.outer( xi, hr ).T ).T
        q = ( hh @ recip ) @ ph.primitive.cell.T
        ph.run_band_structure( [ q ], is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        d2 = np.abs( np.diff( f, 2, axis = 0 ) )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_step' : float( np.abs( np.diff( f, axis = 0 ) ).max() ),
            'max_second_difference' : float( d2.max() ),
            'xi_max_second_difference' : float( xi[1:-1][
                np.unravel_index( d2.argmax(), d2.shape )[0]] ),
            'reordered_steps' : int( sum(
                not np.array_equal( np.argsort( a, kind = 'stable' ),
                                    np.argsort( b, kind = 'stable' ) )
                for a, b in itertools.pairwise( f ) ) ) }
    return out

def compare_dispersion( disp ):
    # For each measured frequency: the nearest calculated one at its wave
    # vector, and for the acoustic branches (branches 1 of Tables 5, 7, 8,
    # 9, 10 and 2 of 8 and 10) at xi 0.15 to 0.25 the matching one of the
    # three lowest calculated modes (closer to Gamma the measured values are
    # raised by the wave vector resolution, Schober et al. p. 276, further
    # out the branches mix with optical ones).
    acoustic = { ( 5, 1 ), ( 7, 1 ), ( 8, 1 ), ( 8, 2 ), ( 9, 1 ), ( 10, 1 ),
                 ( 10, 2 ) }
    allrel, acrel, rows = [], [], []
    for t, rep, xi, b, nu, err in measured():
        f = np.array( disp[tables[t]][f'{xi:.2f}'] )
        near = float( f[np.argmin( np.abs( f - nu ) )] )
        allrel.append( near / nu - 1 )
        ac = None
        if ( t, b ) in acoustic and 0.15 - 1e-9 <= xi <= 0.25 + 1e-9:
            low = f[:3]
            ac = float( low[np.argmin( np.abs( low - nu ) )] )
            acrel.append( ac / nu - 1 )
        rows.append( [ t, rep, xi, b, nu, err, near, ac ] )
    return { 'rows' : rows,
             'nearest_mean_rel' : float( np.mean( allrel ) ),
             'nearest_rms_rel' : float( np.sqrt( np.mean( np.square(
                 allrel ) ) ) ),
             'acoustic_mean_rel' : float( np.mean( acrel ) ),
             'acoustic_sem_rel' : float( np.std( acrel, ddof = 1 )
                                         / np.sqrt( len( acrel ) ) ),
             'acoustic_n' : len( acrel ) }

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-1143_phonopy_params.yaml.xz' ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-1143_force_constants.json.xz' ) ) ):
        Ah, t = hex_setting( ph, sites )
        shift = -np.linalg.solve( ph.unitcell.cell.T, Ah.T @ t )
        res[key] = phonons.analyse( ph, temperature = 293.15, sites = sites,
                                    cell = Ah, shift = shift )
        res[key]['cell'] = [ round( float( x ), 5 ) for x in
                             np.linalg.norm( Ah, axis = 1 ) ]
        disp = dispersion( ph )
        res[key]['dispersion'] = disp
        res[key]['schober'] = compare_dispersion( disp )
        res[key]['bands'] = bands( ph )
    for key, title in ( ( 'phonondb', 'Al2O3 from phonondb mp-1143 (PBEsol)' ),
                        ( 'mp', 'Al2O3 from the force constants of mp-1143 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
