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

# Plots for the README: Bragg cross sections of the structures compared,
# Si-O distances, VDOS curves, heat capacity and entropy against NIST-JANAF,
# msd against the measured displacements, and total cross sections of the
# old, delivered and proposed file. Also a check of the uij orientation with
# independent structure factors, and the validation data for
# ncrystal-datalib.

import produce
from produce import fn

from ncdataprep import compare, matutils, review

name = 'Beta-quartz'
elements = ( 'Si', 'O' )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
NEW = compare.proposed( 'alpha-quartz, phonondb (mp-7000, PBEsol)' )
ALT1 = compare.candidate( 'phonondb (mp-6922, PBEsol), unstable' )
ALT2 = compare.candidate( 'Materials Project (mp-6922, PBE), unstable' )
# Ueq (Aa^2) of the uij (U11 U22 U33 U12 U13 U23) of Kihara 1990:
kihara = ( ( 848, 'cod_9005025.cif', ( 4.9965, 5.4570 ),
             ( 0.02646, 0.02011, 0.01991, 0.01005, 0, 0 ),
             ( 0.04942, 0.05464, 0.05853, 0.02471, 0, -0.03218 ) ),
           ( 891, 'cod_9005029.cif', ( 4.9972, 5.4569 ),
             ( 0.02647, 0.02106, 0.02037, 0.01053, 0, 0 ),
             ( 0.05256, 0.05484, 0.05853, 0.02628, 0, -0.03099 ) ),
           ( 1078, 'cod_9005033.cif', ( 4.9965, 5.4546 ),
             ( 0.02912, 0.02267, 0.02216, 0.01134, 0, 0 ),
             ( 0.06023, 0.05729, 0.06105, 0.03012, 0, -0.03061 ) ) )

def measured():
    out = []
    for t, _, ( a, c ), usi, uo in kihara:
        cell = ( a, a, c, 90, 90, 120 )
        u = { 'Si' : review.ueq( cell, usi ), 'O' : review.ueq( cell, uo ) }
        print( f'Kihara 1990, Ueq at {t}K: Si {u["Si"]:.4f}, O {u["O"]:.4f}'
               ' Aa^2' )
        out.append( ( compare.measured( f'Kihara 1990, X-ray, {t}K (Ueq)' ),
                      t, u ) )
    return out

def files():
    # (label, file, line style) of the data files.
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn,
               '--' ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn,
               '-' ),
             ( 'proposed (alpha-quartz curves)', matutils.subdir( 'output' )
               / fn, ':' ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, out / fn ),
             ( ALT1, out / fn.replace( '.ncmat', '_phonondb.ncmat' ) ),
             ( ALT2, out / fn.replace( '.ncmat', '_mp.ncmat' ) ) )

def structures( temp ):
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9005025 (Kihara 1990, X-ray, 848K)',
               inp / 'cod_9005025.cif', None ),
             ( 'COD 9005029 (Kihara 1990, 891K)', inp / 'cod_9005029.cif',
               None ),
             ( 'COD 9005033 (Kihara 1990, 1078K)', inp / 'cod_9005033.cif',
               None ),
             ( 'COD 1011200 (Wyckoff 1926)', inp / 'cod_1011200.cif', None ),
             ( 'mp-6922 (relaxed)', inp / 'mp-6922.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file (Wyckoff 1926)', cifs, temp )

def vdos():
    out = matutils.subdir( 'output' )
    c = {}
    for key in ( 'alpha', 'phonondb', 'mp' ):
        E, g = review.read_curves( out / f'vdos_{key}.txt' )
        c[key] = { e : ( E, g[e] ) for e in elements }
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( NEW, c['alpha'] ), ( ALT1, c['phonondb'] ), ( ALT2, c['mp'] ) ],
                      produce.fractions, 0.17 )

def main():
    s = structures( 848 )
    review.print_distances( s, ( ( 'Si', 'O', 4 ), ) )
    review.plot_structures( s, 2, name, 848 )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ *u[:5], -u[5] ]
                      if el == 'O' else u, 'U23 of O negated' )
    vdos()
    review.plot_thermo( dyn(), 'O-037', 3, 1300,
                        ( 900, 1000, 1100, 1300 ), tmin = 848 )
    review.plot_msd( dyn(), elements, measured(), tmax = 1300 )
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 848, 1000 ) )
    # The whole table, as for alpha-quartz (same file in ncrystal-datalib):
    compare.export_janaf( 'O-037', natoms = 3, formula = 'SiO2' )
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements, 848 )
    review.phonopy_summary( ( 'phonondb', 'mp', 'alpha' ) )

if __name__ == '__main__':
    main()
