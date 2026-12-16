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
# NIST-JANAF, msd against the measured displacements (at 70 to 298K), and
# total cross sections of the old and delivered file. Also a check of the
# uij orientation with independent structure factors, the static and
# dynamic parts of the measured displacements, the decomposition
# temperature, and the validation data for ncrystal-datalib.

import produce
from produce import fn
from scipy.optimize import brentq

from ncdataprep import compare, matutils, review

name = 'Mg(OH)2'
elements = ( 'H', 'O', 'Mg' )
OLD = compare.old( 'phonondb 2015 + OCLIMAX (Ramic)' )
ALT1 = compare.candidate( 'phonondb (mp-30247, P-3m1, PBEsol), unstable' )
ALT2 = compare.candidate( 'phonondb (mp-626143, C2, PBEsol), unstable' )

# L. Desgranges et al., Acta Cryst. B 52 (1996) 82, single crystal neutron
# diffraction at 298 and 70K. Table 2: u11 and u33 (1e-4 Aa^2) with one H
# site. Table 4: the same with H split over three sites (x,-x,z), at
# x=0.3616 (298K) and 0.3569 (70K), with U11 U33 U12 U13 (1e-4 Aa^2) of H
# (U22=U11, U23=-U13 there). Cells (a, c in Aa) from Table 1.
one_site = { 298 : { 'Mg' : ( 61, 165 ), 'O' : ( 74, 133 ),
                     'H' : ( 484, 181 ) },
             70 : { 'Mg' : ( 47, 100 ), 'O' : ( 48, 98 ), 'H' : ( 347, 145 ) } }
split = { 298 : { 'Mg' : ( 59, 164 ), 'O' : ( 75, 130 ),
                  'H' : ( 349, 183, 163, -41 ) },
          70 : { 'Mg' : ( 46, 99 ), 'O' : ( 50, 93 ),
                 'H' : ( 254, 149, 112, -64 ) } }
cells = { 298 : ( 3.148, 4.779 ), 70 : ( 3.145, 4.740 ) }
# M. Catti et al., Phys. Chem. Minerals 22 (1995) 200 (COD 9006330,
# temperature not given): uij of H, Uiso (Aa^2) of Mg and O.
catti_h = ( 0.04192, 0.04192, 0.01039, 0.02096, 0, 0 )
catti_iso = { 'O' : 0.00532, 'Mg' : 0.00545 }

def ueq( t, u ):
    a, c = cells[t]
    return review.ueq( ( a, a, c, 90, 90, 120 ),
                       [ x * 1e-4 for x in u ] )

def ueq_one( t ):
    return { e : ueq( t, ( u11, u11, u33, u11 / 2, 0, 0 ) )
             for e, ( u11, u33 ) in one_site[t].items() }

def ueq_split( t ):
    # Ueq with H split (of one H site: their spread left out).
    s = split[t]
    u11, u33, u12, u13 = s['H']
    return { 'H' : ueq( t, ( u11, u11, u33, u12, u13, -u13 ) ),
             **{ e : ueq( t, ( u[0], u[0], u[1], u[0] / 2, 0, 0 ) )
                 for e, u in s.items() if e != 'H' } }

def measured():
    c = produce.cell
    out = [ ( f'Desgranges 1996, one H site, {t}K', t, ueq_one( t ) )
            for t in ( 298, 70 ) ]
    out += [ ( f'Desgranges 1996, H split (one of 3 sites), {t}K', t,
               ueq_split( t ) ) for t in ( 298, 70 ) ]
    out.append( ( 'Catti 1995, powder, 293K (not given), Mg and O isotropic',
                  293, { 'H' : review.ueq( ( c['a'], c['b'], c['c'], 90, 90,
                                             120 ), catti_h ),
                         **catti_iso } ) )
    for lbl, _, u in out:
        print( f'Ueq, {lbl}: ' + ', '.join( f'{e} {v:.4f}'
                                            for e, v in u.items() ) + ' Aa^2' )
    return [ ( compare.measured( f'{lbl} (Ueq)' ), t, u )
             for lbl, t, u in out ]

def separate():
    # Static and dynamic parts of the Ueq measured at 70 and 298K: energy
    # scale s of the VDOS and temperature-independent part u0 for which
    # u0 + msd(T/s)/s (the msd with all phonon energies times s) gives both.
    meas = ( ( 'one site', ueq_one( 70 ), ueq_one( 298 ) ),
             ( 'H split', { 'H' : ueq_split( 70 )['H'] },
               { 'H' : ueq_split( 298 )['H'] } ) )
    for lbl, f in dyn():
        print( f'{lbl}:' )
        for model, u1, u2 in meas:
            for e in u1:
                def m( s, t, e = e, f = f ):
                    return review.msd_at( f, t / s )[e] / s
                du = u2[e] - u1[e]
                s = brentq( lambda s, du = du, m = m: m( s, 298 )
                            - m( s, 70 ) - du, 0.3, 6, xtol = 1e-4 )
                m1, m2 = m( 1, 70 ), m( 1, 298 )
                print( f'  {e} ({model}): msd 70K {m1:.4f}, 298K {m2:.4f}, '
                       f'difference {m2 - m1:.4f} (measured {du:.4f}): '
                       f'energies x{s:.2f}, static {u2[e] - m( s, 298 ):.4f},'
                       f' dynamic at 298K {m( s, 298 ):.4f} Aa^2' )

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
    separate()
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    compare.export_janaf( 'H-057', natoms = 5, formula = 'Mg(OH)2' )
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'c2' ) )

if __name__ == '__main__':
    main()
