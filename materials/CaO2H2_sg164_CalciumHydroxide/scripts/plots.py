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
# Ca-O and O-H distances, VDOS curves, heat capacity and entropy against
# NIST-JANAF, msd against the measured displacements, and total cross
# sections of the old and delivered file. Also a check of the uij
# orientation with independent structure factors, the decomposition
# temperature, and the validation data for ncrystal-datalib.

import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, review

name = 'Ca(OH)2'
elements = ( 'H', 'O', 'Ca' )
OLD = compare.old( 'phonondb 2015 + OCLIMAX (Ramic)' )
ALT1 = compare.candidate( 'phonondb (mp-23879, P-3m1, PBEsol), unstable' )
ALT2 = compare.candidate( 'phonondb (mp-626644, C2, PBEsol), unstable' )
ALT3 = compare.candidate( 'Materials Project (mp-23879, PBE), unstable' )
B2U = 1 / ( 8 * np.pi**2 )
# uij (U11 U22 U33 U12 U13 U23) of the CIF files (temperatures not given):
uij = ( ( 'Desgranges 1993, neutron (Ueq)', ( 3.589, 4.911 ),
          { 'Ca' : produce.sites['Ca'][1], 'O' : produce.sites['O'][1],
            'H' : produce.sites['H'][1] } ),
        ( 'Busing 1957, neutron (Ueq)', ( 3.5918, 4.9063 ),
          { 'Ca' : [ B2U * x for x in ( 0.70, 0.70, 1.25, 0.35, 0, 0 ) ],
            'O' : [ B2U * x for x in ( 0.73, 0.73, 0.93, 0.37, 0, 0 ) ],
            'H' : [ B2U * x for x in ( 4.23, 4.23, 1.34, 2.12, 0, 0 ) ] } ) )

def measured():
    out = []
    for lbl, ( a, c ), us in uij:
        cell = ( a, a, c, 90, 90, 120 )
        u = { e : review.ueq( cell, v ) for e, v in us.items() }
        print( f'{lbl}: ' + ', '.join( f'{e} {v:.4f}' for e, v in u.items() )
               + ' Aa^2' )
        out.append( ( compare.measured( lbl ), 293, u ) )
    return out

def files():
    # (label, file, line style) of the data files.
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn,
               '--' ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn,
               '-' ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             *( ( lbl, out / fn.replace( '.ncmat', f'_{key}.ncmat' ) )
                for lbl, key in ( ( ALT1, 'phonondb' ), ( ALT2, 'c2' ),
                                  ( ALT3, 'mp' ) ) ) )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 1001768 (Desgranges 1993, neutron)',
               inp / 'cod_1001768.cif', None ),
             # Not COD 1001787 (H split): its uij of H do not obey the site
             # symmetry of the listed position (see UPSTREAM_ERRORS.md).
             ( 'COD 1008781 (Busing 1957, neutron)', inp / 'cod_1008781.cif',
               None ),
             ( 'COD 1000045 (Busing 1957)', inp / 'cod_1000045.cif', None ),
             ( 'COD 1529752 (Chaix-Pluchery 1987)', inp / 'cod_1529752.cif',
               None ),
             ( 'COD 9000113 (Henderson 1962, 298K)', inp / 'cod_9000113.cif',
               None ),
             ( 'COD 7020138 (Nielsen 2012, 298K)', inp / 'cod_7020138.cif',
               None ),
             ( 'mp-23879 (relaxed)', inp / 'mp-23879.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file', cifs )

def vdos():
    out = matutils.subdir( 'output' )
    c = {}
    for key in ( 'phonondb', 'c2', 'mp' ):
        E, g = review.read_curves( out / f'vdos_{key}.txt' )
        c[key] = { e : ( E, g[e] ) for e in elements }
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( ALT1, c['phonondb'] ), ( ALT2, c['c2'] ), ( ALT3, c['mp'] ) ],
                      produce.fractions, 0.5 )

def main():
    print( 'Decomposition into CaO and H2O (1 bar):',
           f'{produce.tdec():.1f}K' )
    s = structures()
    review.print_distances( s, ( ( 'Ca', 'O', 6 ), ( 'O', 'H', 1 ) ) )
    review.plot_structures( s, 2, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ u[2], u[2], u[0],
                                                    u[2] / 2, 0, 0 ]
                      if el == 'H' else u, 'U11 and U33 of H swapped' )
    vdos()
    review.plot_thermo( dyn(), 'Ca-020', 5, 700,
                        ( 100, 200, 298.15, 500, 700 ) )
    review.plot_msd( dyn(), elements, measured(), tmax = 700 )
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    compare.export_janaf( 'Ca-020', natoms = 5, formula = 'Ca(OH)2' )
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'c2', 'mp' ) )

if __name__ == '__main__':
    main()
