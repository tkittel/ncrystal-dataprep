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
# old and delivered file. Also a check of the uij orientation with
# independent structure factors, and the validation data for
# ncrystal-datalib.

import produce
from produce import fn

from ncdataprep import compare, matutils, review

name = 'Alpha-quartz'
mpid = 7000
uuid = 'ee371b43-32fd-4451-a705-f02fe8f2fb2d'
elements = ( 'Si', 'O' )
OLD = compare.old( 'VASP + OCLIMAX (Ramic)' )
ALT1 = compare.candidate( 'phonondb (mp-7000, PBEsol)' )
ALT2 = compare.candidate( 'Materials Project (mp-6930, PBE)' )
# Ueq (Aa^2) of the CIF files:
measured = ( ( compare.measured( 'Kihara 1990, X-ray (Ueq)' ), 298,
               { 'Si' : 0.0067, 'O' : 0.0126 } ),
             ( compare.measured( 'Lignie 2012, X-ray (Ueq)' ), 298,
               { 'Si' : 0.0069, 'O' : 0.0124 } ),
             ( compare.measured( 'Antao 2008, X-ray powder (Ueq)' ), 293,
               { 'Si' : 0.0062, 'O' : 0.0109 } ) )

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
             ( ALT1, out / fn.replace( '.ncmat', '_phonondb.ncmat' ) ),
             ( ALT2, out / fn.replace( '.ncmat', '_mp.ncmat' ) ) )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9013321 (Antao 2008, X-ray powder)',
               inp / 'cod_9013321.cif', None ),
             # Kihara and Levien: origin shifted by c/3, hence permissive.
             ( 'COD 9005017 (Kihara 1990, X-ray, 298K)',
               inp / 'cod_9005017.cif', None, True ),
             ( 'COD 2300370 (Lignie 2012, X-ray, 298K)',
               inp / 'cod_2300370.cif', None ),
             ( 'COD 9000775 (Levien 1980, X-ray)', inp / 'cod_9000775.cif',
               None, True ),
             ( 'COD 5000035 (Will 1988)', inp / 'cod_5000035.cif', None ),
             ( 'COD 2100188 (Caspi 2005)', inp / 'cod_2100188.cif', None ),
             ( 'mp-6930 (relaxed)', inp / 'mp-6930.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file', cifs )

def vdos():
    out = matutils.subdir( 'output' )
    E, ph = review.read_curves( out / 'vdos_phonondb.txt' )
    Em, mp = review.read_curves( out / 'vdos_mp.txt' )
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( ALT1, { e : ( E, ph[e] ) for e in elements } ),
        ( ALT2, { e : ( Em, mp[e] ) for e in elements } ) ],
                      produce.fractions, 0.17 )

def main():
    s = structures()
    review.print_distances( s, ( ( 'Si', 'O', 4 ), ) )
    review.plot_structures( s, 2, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ *u[:4], -u[4], -u[5] ]
                      if el == 'O' else u, 'U13, U23 of O negated' )
    vdos()
    review.plot_thermo( dyn(), 'O-037', 3, 840,
                        ( 100, 200, 298.15, 500, 800 ) )
    ph = review.phonopy_results()['elements']
    review.plot_msd( dyn(), elements, measured, ( (
        compare.candidate( 'phonondb (phonopy)' ), 293,
        { e : v['msd'] for e, v in ph.items() } ), ), tmax = 850 )
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    # The whole table, as for beta-quartz (same file in ncrystal-datalib):
    compare.export_janaf( 'O-037', natoms = 3, formula = 'SiO2' )
    review.export_phonondb_vdos( fn, mpid, uuid, elements )
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )

if __name__ == '__main__':
    main()
