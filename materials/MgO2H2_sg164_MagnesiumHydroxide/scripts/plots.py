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
# Mg-O and O-H distances, VDOS curves, heat capacity and entropy against
# NIST-JANAF, msd against the measured displacements, and total cross
# sections of the old and delivered file. Also a check of the uij
# orientation with independent structure factors, the decomposition
# temperature, and the validation data for ncrystal-datalib.

import produce
from produce import fn

from ncdataprep import compare, matutils, review

name = 'Mg(OH)2'
elements = ( 'H', 'O', 'Mg' )
OLD = compare.old( 'phonondb 2015 + OCLIMAX (Ramic)' )
ALT1 = compare.candidate( 'phonondb (mp-30247, P-3m1, PBEsol), unstable' )
ALT2 = compare.candidate( 'phonondb (mp-626143, C2, PBEsol), unstable' )

def measured():
    # Catti 1995 (temperature not given): Ueq of H, Uiso of Mg and O.
    c = produce.cell
    u = { 'H' : review.ueq( ( c['a'], c['b'], c['c'], 90, 90, 120 ),
                            produce.sites['H'][1] ),
          'O' : 0.00532, 'Mg' : 0.00545 }
    print( 'Catti 1995: ' + ', '.join( f'{e} {v:.4f}' for e, v in u.items() )
           + ' Aa^2' )
    return ( ( compare.measured( 'Catti 1995, neutron powder (Ueq, Uiso)' ),
               293, u ), )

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
                for lbl, key in ( ( ALT1, 'phonondb' ), ( ALT2, 'c2' ) ) ) )

def with_occupancies( f ):
    # Text of COD 2101438 or 2101439 with the occupancy (1/3) of the
    # disordered H, missing in the entries (see UPSTREAM_ERRORS.md).
    t = f.read_text()
    old = '_atom_site_fract_z\nMg .0 .0 .0\nO .3333 .6667'
    assert t.count( old ) == 1 and t.count( '\nH .3' ) == 1
    t = t.replace( old, '_atom_site_fract_z\n_atom_site_occupancy\n'
                   'Mg .0 .0 .0 1\nO .333333 .666667' )
    lines = t.split( '\n' )
    for i, ln in enumerate( lines ):
        if ln.startswith( ( 'O .333333', 'H .3' ) ):
            lines[i] = ln + ( ' 1' if ln.startswith( 'O' ) else ' 0.333333' )
    return '\n'.join( lines )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9006330 (Catti 1995, neutron powder)',
               inp / 'cod_9006330.cif', None ),
             # H split over 3 sites, hence permissive:
             ( 'COD 2101438 (Desgranges 1996, neutron, 298K, H occupancy '
               'added)', with_occupancies( inp / 'cod_2101438.cif' ), None,
               True ),
             ( 'COD 2101439 (Desgranges 1996, neutron, 70K, H occupancy '
               'added)', with_occupancies( inp / 'cod_2101439.cif' ), None,
               True ),
             ( 'COD 1000054 (Zigan 1967)', inp / 'cod_1000054.cif', None ),
             ( 'mp-30247 (relaxed)', inp / 'mp-30247.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file', cifs )

def vdos():
    out = matutils.subdir( 'output' )
    c = {}
    for key in ( 'phonondb', 'c2' ):
        E, g = review.read_curves( out / f'vdos_{key}.txt' )
        c[key] = { e : ( E, g[e] ) for e in elements }
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( ALT1, c['phonondb'] ), ( ALT2, c['c2'] ) ],
                      produce.fractions, 0.5 )

def main():
    print( 'Decomposition into MgO and H2O (1 bar):',
           f'{produce.tdec():.1f}K' )
    s = structures()
    review.print_distances( s, ( ( 'Mg', 'O', 6 ), ( 'O', 'H', 1 ) ) )
    review.plot_structures( s, 2, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ u[2], u[2], u[0],
                                                    u[2] / 2, 0, 0 ]
                      if el == 'H' else u, 'U11 and U33 of H swapped' )
    vdos()
    review.plot_thermo( dyn(), 'H-057', 5, 500,
                        ( 100, 200, 298.15, 400, 500 ) )
    review.plot_msd( dyn(), elements, measured(), tmax = 600 )
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    compare.export_janaf( 'H-057', natoms = 5, formula = 'Mg(OH)2' )
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'c2' ) )

if __name__ == '__main__':
    main()
