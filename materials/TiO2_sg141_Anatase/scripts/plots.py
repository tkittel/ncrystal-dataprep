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
# Ti-O distances, VDOS curves, heat capacity and entropy against NIST-JANAF,
# msd against the measured displacements, and total cross sections of the
# old, delivered and proposed file. Also a check of the uij orientation with
# independent structure factors, and the validation data for
# ncrystal-datalib.

import produce
from produce import fn

from ncdataprep import compare, matutils, review

name = 'Anatase'
mpid = 390
uuid = 'a241b2c3-70d6-4e0a-9230-952b44c6acf1'
elements = ( 'Ti', 'O' )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb (PBEsol, current)' )
ALT1 = compare.candidate( 'Materials Project (mp-390, PBE)' )
# Ueq (Aa^2) of the CIF files (Howard 1991 with its uij columns in the right
# order, see UPSTREAM_ERRORS.md):
measured = ( ( compare.measured( 'Howard 1991, neutron (Ueq)' ), 295,
               { 'Ti' : 0.0058, 'O' : 0.0072 } ),
             ( compare.measured( 'Horn 1972, X-ray (Uiso)' ), 298,
               { 'Ti' : 0.00494, 'O' : 0.00776 } ) )

def files():
    # (label, file, line style) of the data files.
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn,
               '--' ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn,
               '-' ),
             ( 'proposed (phonondb)', matutils.subdir( 'output' ) / fn, ':' ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ) )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9008213 (Horn 1972, X-ray, 25C)', inp / 'cod_9008213.cif',
               None ),
             ( 'COD 9015929 (Howard 1991, neutron, uij fixed)',
               review.cif_uij_relabelled( inp / 'cod_9015929.cif' ), None ),
             ( 'COD 7206075 (Rezaee 2011, X-ray powder)',
               inp / 'cod_7206075.cif', None ),
             ( 'COD 5000223 (Horn 1972, 300C)', inp / 'cod_5000223.cif',
               None ),
             ( 'mp-390 (relaxed)', inp / 'mp-390.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file (Horn 1972)', cifs )

def vdos():
    out = matutils.subdir( 'output' )
    E, ph = review.read_curves( out / 'vdos_phonondb.txt' )
    Em, mp = review.read_curves( out / 'vdos_mp.txt' )
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( NEW, { e : ( E, ph[e] ) for e in elements } ),
        ( ALT1, { e : ( Em, mp[e] ) for e in elements } ) ],
                      produce.fractions, 0.11 )

def main():
    s = structures()
    review.print_distances( s, ( ( 'Ti', 'O', 6 ), ) )
    review.plot_structures( s, 2, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ u[1], u[0], *u[2:] ]
                      if el == 'O' else u, 'U11, U22 of O swapped' )
    vdos()
    review.plot_thermo( dyn(), 'O-042', 3, 1200,
                        ( 100, 200, 298.15, 500, 1000 ) )
    ph = review.phonopy_results()['elements']
    review.plot_msd( dyn(), elements, measured, ( (
        compare.candidate( 'phonondb (phonopy)' ), 293,
        { e : v['msd'] for e, v in ph.items() } ), ) )
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    compare.export_janaf( 'O-042', natoms = 3, formula = 'TiO2', tmax = 1200 )
    review.export_phonondb_vdos( fn, mpid, uuid, elements )
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )

if __name__ == '__main__':
    main()
