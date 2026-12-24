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


# Phonons of rutile from phonondb (mp-2657, PBEsol) and from the force
# constants of the Materials Project (mp-2657, VASP and pheasy, PBE): VDOS
# per element, and for phonondb also per principal axis of the
# displacements of each site and the displacements (uij) at 293K, in the
# setting of Meagher and Lager (1979). Also, for phonondb, the lowest (TA)
# energies at points of the zone boundary, dense branches along the measured
# directions and the elastic constants from the acoustic branches near
# Gamma, to compare with measurements.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 4.593, 'b' : 4.593, 'c' : 2.959, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
sites = { 'Ti' : ( 0, 0, 0 ), 'O' : ( 0.3051, 0.3051, 0 ) }
spacegroup = 136

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = spacegroup )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

points = { 'X' : ( 0.5, 0, 0 ), 'Z' : ( 0, 0, 0.5 ), 'M' : ( 0.5, 0.5, 0 ),
           'R' : ( 0.5, 0, 0.5 ), 'A' : ( 0.5, 0.5, 0.5 ) }

# Measured directions: start (reduced units of the tetragonal reciprocal
# cell) and step per unit of xi.
directions = { 'Gamma-X' : ( ( 0, 0, 0 ), ( 1, 0, 0 ) ),
               'Gamma-M' : ( ( 0, 0, 0 ), ( 1, 1, 0 ) ),
               'Gamma-Z' : ( ( 0, 0, 0 ), ( 0, 0, 1 ) ),
               'M-A' : ( ( 0.5, 0.5, 0 ), ( 0, 0, 1 ) ) }

def bands( ph ):
    # Dense branches (meV) along the directions, xi 0 to 0.5 in steps of
    # 0.01, followed through crossings by the eigenvector overlap of
    # neighbouring wave vectors (phonopy's band connection), and per
    # direction the largest second difference along a branch.
    xi = np.round( np.arange( 0, 0.5001, 0.01 ), 2 )
    out = {}
    for name, ( q0, d ) in directions.items():
        ph.run_band_structure( [ np.asarray( q0 ) + np.outer( xi, d ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] ) * (
            phonons.THZ2EV * 1e3 )
        out[name] = { 'xi' : xi.tolist(),
                      'branches' : [ [ round( float( x ), 3 ) for x in b ]
                                     for b in f.T ],
                      'max_second_difference_meV' : round( float( np.abs(
                          np.diff( f, 2, axis = 0 ) ).max() ), 3 ) }
    return out

# Elastic constants (GPa) of the acoustic modes along [100], [110] and [001]
# (rho v^2 for tetragonal 4/mmm), and the values measured at room
# temperature (Table I of Traylor et al. 1971, from other studies).
def christoffel( C11, C12, C33, C44, C66 ):
    return { '100' : sorted( ( C11, C66, C44 ) ),
             '110' : sorted( ( ( C11 + C12 + 2 * C66 ) / 2,
                               ( C11 - C12 ) / 2, C44 ) ),
             '001' : sorted( ( C33, C44, C44 ) ) }

elastic_measured = christoffel( 266.0, 173.3, 469.9, 123.9, 188.6 )

def elastic( ph, xis = ( 0.01, 0.05 ) ):
    # rho v^2 (GPa) of the three acoustic modes along [100], [110], [001]
    # from their frequencies at each xi of xis (reduced units, where the
    # branches should still be linear), sorted as christoffel().
    prim = ph.primitive
    rho = sum( prim.masses ) * 1.66053906660e-27 / ( abs( np.linalg.det(
        prim.cell ) ) * 1e-30 )
    recip = np.linalg.inv( prim.cell ).T
    out = {}
    for xi in xis:
        for name, d in ( ( '100', ( 1, 0, 0 ) ), ( '110', ( 1, 1, 0 ) ),
                         ( '001', ( 0, 0, 1 ) ) ):
            q = xi * np.asarray( d, dtype = float )
            k = 2 * np.pi * np.linalg.norm( q @ recip ) * 1e10
            ph.run_qpoints( [ q ] )
            f = np.sort( ph.qpoints.frequencies[0] )[:3] * 1e12
            out.setdefault( f'{xi:g}', {} )[name] = [
                round( float( rho * ( 2 * np.pi * x / k )**2 / 1e9 ), 1 )
                for x in f ]
    return out

def zone_boundary( ph ):
    # Lowest two energies (meV) at the points (the cell of phonondb is the
    # tetragonal one, with c along z).
    ph.run_qpoints( list( points.values() ) )
    f = ph.qpoints.frequencies
    return { k : [ round( float( x ) * phonons.THZ2EV * 1e3, 3 )
                   for x in sorted( v )[:2] ]
             for k, v in zip( points, f, strict = True ) }

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-2657_phonopy_params.yaml.xz' )
    rot, shift = phonons.match_setting( ph, info() )
    res = { 'phonondb' : phonons.analyse( ph, temperature = 293.0,
                                          sites = sites, rotation = rot,
                                          shift = shift ) }
    res['phonondb']['zone_boundary_meV'] = zone_boundary( ph )
    res['phonondb']['bands'] = bands( ph )
    res['phonondb']['elastic_GPa'] = elastic( ph )
    # The cell of the force constants of the Materials Project is not the
    # tetragonal one: element curves only.
    res['mp'] = phonons.analyse( phonons.load_mp(
        inp / 'mp-2657_force_constants.json.xz' ), temperature = 293.0,
                                 sites = {} )
    for key, title in ( ( 'phonondb', 'TiO2 from phonondb mp-2657 (PBEsol)' ),
                        ( 'mp', 'TiO2 from the force constants of mp-2657 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
