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
# NIST-JANAF, msd against the measured displacements (at 80 to 300K), and
# total cross sections of the old and delivered file. Also a check of the
# uij orientation with independent structure factors, the static and
# dynamic parts of the measured displacements, the decomposition
# temperature, and the validation data for ncrystal-datalib.

import numpy as np
import produce
from produce import fn
from scipy.optimize import brentq

from ncdataprep import compare, matutils, review

name = 'Ca(OH)2'
elements = ( 'H', 'O', 'Ca' )
OLD = compare.old( 'phonondb 2015 + OCLIMAX (Ramic)' )
ALT1 = compare.candidate( 'phonondb (mp-23879, P-3m1, PBEsol), unstable' )
ALT2 = compare.candidate( 'phonondb (mp-626644, C2, PBEsol), unstable' )
ALT3 = compare.candidate( 'Materials Project (mp-23879, PBE), unstable' )
B2U = 1 / ( 8 * np.pi**2 )
# Busing and Levy 1957 (COD 1008781, temperature not given), B (Aa^2):
busing = { 'Ca' : [ B2U * x for x in ( 0.70, 0.70, 1.25, 0.35, 0, 0 ) ],
           'O' : [ B2U * x for x in ( 0.73, 0.73, 0.93, 0.37, 0, 0 ) ],
           'H' : [ B2U * x for x in ( 4.23, 4.23, 1.34, 2.12, 0, 0 ) ] }
# L. Desgranges et al., Acta Cryst. B 49 (1993) 812, single crystal neutron
# diffraction at 300K (room temperature) and 80K. Table 1: u11 and u33
# (1e-4 Aa^2) with one H site (this work, and Busing and Levy at 130K):
one_site = { 300 : { 'Ca' : ( 42, 145 ), 'O' : ( 82, 106 ),
                     'H' : ( 510, 157 ) },
             80 : { 'Ca' : ( 16, 62 ), 'O' : ( 32, 49 ), 'H' : ( 346, 107 ) },
             130 : { 'Ca' : ( 38, 78 ), 'O' : ( 49, 66 ),
                     'H' : ( 419, 103 ) } }
# Table 3, with H split over three sites (x,2x,z), at x=0.3606 (300K) and
# 0.3599 (80K): u11 u33 (Aa^2) of Ca and O, U11 U33 U12 U13 (Aa^2) of H
# (U22=2U12, U23=2U13 there):
split = { 300 : { 'Ca' : ( 0.0041, 0.0145 ), 'O' : ( 0.0083, 0.0105 ),
                  'H' : ( 0.0353, 0.0162, 0.0187, 0.0025 ) },
          80 : { 'Ca' : ( 0.0015, 0.0061 ), 'O' : ( 0.0031, 0.0044 ),
                 'H' : ( 0.0204, 0.0113, 0.0136, 0.0014 ) } }
# Cells (a, c in Aa): 300K from the abstract of that paper, 80K from
# Desgranges et al., Acta Cryst. B 52 (1996) 82, Table 5 (130K: assumed).
cells = { 300 : ( 3.589, 4.911 ), 80 : ( 3.583, 4.894 ),
          130 : ( 3.589, 4.911 ) }

def ueq( t, u ):
    a, c = cells[t]
    return review.ueq( ( a, a, c, 90, 90, 120 ), u )

def ueq_one( t ):
    return { e : ueq( t, ( u11 * 1e-4, u11 * 1e-4, u33 * 1e-4,
                           u11 * 5e-5, 0, 0 ) )
             for e, ( u11, u33 ) in one_site[t].items() }

def ueq_split( t ):
    # Ueq with H split (of one H site: their spread left out).
    s = split[t]
    u11, u33, u12, u13 = s['H']
    return { 'H' : ueq( t, ( u11, 2 * u12, u33, u12, u13, 2 * u13 ) ),
             **{ e : ueq( t, ( u[0], u[0], u[1], u[0] / 2, 0, 0 ) )
                 for e, u in s.items() if e != 'H' } }

def measured():
    out = [ ( f'Desgranges 1993, one H site, {t}K', t, ueq_one( t ) )
            for t in ( 300, 80 ) ]
    out += [ ( f'Desgranges 1993, H split (one of 3 sites), {t}K', t,
               ueq_split( t ) ) for t in ( 300, 80 ) ]
    out.append( ( 'Busing 1957, at 293K (not given)', 293,
                  { e : review.ueq( ( 3.5918, 3.5918, 4.9063, 90, 90, 120 ),
                                    v ) for e, v in busing.items() } ) )
    out.append( ( 'Busing 1957, 130K', 130, ueq_one( 130 ) ) )
    for lbl, _, u in out:
        print( f'Ueq, {lbl}: ' + ', '.join( f'{e} {v:.4f}'
                                            for e, v in u.items() ) + ' Aa^2' )
    return [ ( compare.measured( f'{lbl} (Ueq)' ), t, u )
             for lbl, t, u in out ]

def separate():
    # Static and dynamic parts of the Ueq measured at 80 and 300K: energy
    # scale s of the VDOS and temperature-independent part u0 for which
    # u0 + msd(T/s)/s (the msd with all phonon energies times s) gives both.
    meas = ( ( 'one site', ueq_one( 80 ), ueq_one( 300 ) ),
             ( 'H split', { 'H' : ueq_split( 80 )['H'] },
               { 'H' : ueq_split( 300 )['H'] } ) )
    for lbl, f in dyn():
        print( f'{lbl}:' )
        for model, u1, u2 in meas:
            for e in u1:
                def m( s, t, e = e, f = f ):
                    return review.msd_at( f, t / s )[e] / s
                du = u2[e] - u1[e]
                s = brentq( lambda s, du = du, m = m: m( s, 300 )
                            - m( s, 80 ) - du, 0.3, 6, xtol = 1e-4 )
                m1, m2 = m( 1, 80 ), m( 1, 300 )
                print( f'  {e} ({model}): msd 80K {m1:.4f}, 300K {m2:.4f}, '
                       f'difference {m2 - m1:.4f} (measured {du:.4f}): '
                       f'energies x{s:.2f}, static {u2[e] - m( s, 300 ):.4f},'
                       f' dynamic at 300K {m( s, 300 ):.4f} Aa^2' )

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
    separate()
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    compare.export_janaf( 'Ca-020', natoms = 5, formula = 'Ca(OH)2' )
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'c2', 'mp' ) )

if __name__ == '__main__':
    main()
