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
# distances, the VDOS curves, heat capacity and entropy against NIST-JANAF,
# msd against the measured displacements (mean, in the layers and normal to
# them), and total cross sections of the data file of NCrystal 4.4.6 and
# of the proposed one. Also a check of the uij with independent structure
# factors, and the validation data for ncrystal-datalib.

import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots, review

name = 'B(OH)3'
elements = ( 'H', 'O', 'B' )
OLD = compare.old( 'Bezerra da Silva 2018 (PBE+TS, digitised)' )
CRAVEN = 'Craven 1966, neutron, D3BO3 (D as H)'

def measured():
    # (label, temperature, {element: (Ueq, in the layers, normal)}).
    inp = matutils.subdir( 'input' )
    return ( ( compare.measured( 'Gajhede 1986, X-ray, 105K' ), 105,
               produce.directions( inp / 'cod_9007675.cif', 2 ) ),
             ( compare.measured( 'COD 7134159, X-ray, 167(90)K' ), 167,
               produce.directions( inp / 'cod_7134159.cif', 0 ) ),
             ( compare.measured( CRAVEN ), 293, produce.measured_msd() ) )

def files():
    # (label, file, line style) of the data files.
    return ( ( compare.old( '105K structure' ),
               matutils.subdir( 'input' ) / fn, '--' ),
             ( compare.proposed( 'room temperature structure' ),
               matutils.subdir( 'results' ) / fn, '-' ) )

def gajhede():
    # Text of COD 9007675 with the Uiso of O1 fixed: 0.123 for 0.0123 (its
    # uij give Ueq 0.0128, see UPSTREAM_ERRORS.md).
    t = ( matutils.subdir( 'input' ) / 'cod_9007675.cif' ).read_text()
    old = 'O1 0.42559 0.30116 0.26361 0.12300'
    assert t.count( old ) == 1
    return t.replace( old, old[:-7] + '0.01230' )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9014010 (Zachariasen 1934)', inp / 'cod_9014010.cif',
               None ),
             ( 'COD 9007675 (Gajhede 1986, 105K, O1 Uiso fixed)', gajhede(),
               None ),
             ( 'COD 7134159 (X-ray, 167(90)K)', inp / 'cod_7134159.cif', None ),
             ( 'mp-23791 (relaxed)', inp / 'mp-23791.cif', None ) )
    s = review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                           compare.old( 'Gajhede 1986, 105K' ), cifs )
    return [ ( compare.proposed( 'Zachariasen 1954, Craven 1966' ),
               *s[0][1:] ),
             *s[1:] ]

def plot_directions( meas, tmax = 450 ):
    # msd of the VDOS curves in the layers and normal to them (scaled by the uij
    # measured shapes, as NCrystal does), against the measured ones,
    # with the in-plane U of Zachariasen 1954 (B = 2.37 Aa^2 for B and O, at
    # room temperature).
    plt = plots.plt()
    T = np.linspace( 5, tmax, 60 )
    old = [ review.msd_at( matutils.subdir( 'input' ) / fn, t ) for t in T ]
    shape = { e : ( v[1] / v[0], v[2] / v[0] )
              for e, v in produce.measured_msd().items() }
    zach = ( compare.measured( 'Zachariasen 1954, X-ray, in the layers' ),
             293, dict.fromkeys( 'BO', ( 0, 2.37 / ( 8 * np.pi**2 ), 0 ) ) )
    fig, axs = plt.subplots( 2, 3, figsize = ( 6.4, 5.6 ),
                             layout = 'constrained', sharex = True )
    seen = set()
    for r, d in enumerate( ( 'in the layers', 'normal to the layers' ) ):
        for k, e in enumerate( elements ):
            ax = axs[r][k]
            last = r == 0 and k == 0
            ax.plot( T, [ m[e] * shape[e][r] for m in old ],
                     label = OLD if last else None,
                     **compare.style( OLD ) )
            for ( lbl, t, u ), mk in zip( ( *meas, zach ), 'odvs',
                                          strict = True ):
                if e in u and u[e][r + 1]:
                    ax.plot( [ t ], [ u[e][r + 1] ], mk, ms = 5, mfc = 'none',
                             color = 'k', label = None if lbl in seen
                             else lbl )
                    seen.add( lbl )
            ax.set_title( f'{e}, {d}', loc = 'left', fontsize = 8 )
            ax.set_xlim( 0, tmax )
            ax.set_ylim( 0, None )
            if r:
                ax.set_xlabel( 'Temperature [K]' )
        axs[r][0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd_layers.svg' )

def ratios( meas ):
    # File VDOS msd over measured msd, per element and direction.
    for lbl, t, u in meas:
        m = review.msd_at( matutils.subdir( 'input' ) / fn, t )
        sh = produce.measured_msd()
        print( f'VDOS curves / {lbl.removeprefix( "MEASURED: " )} at {t}K: '
               + ', '.join(
                   f'{e} ' + ' '.join(
                       f'{m[e] * s / v:.2f}' for s, v in zip(
                           ( 1, sh[e][1] / sh[e][0], sh[e][2] / sh[e][0] ),
                           u[e], strict = True ) )
                   for e in elements if e in u ) + ' (mean, in, normal)' )

def xs_ratios():
    # Total cross section per atom of the proposed file over that of
    # NCrystal 4.4.6, and the macroscopic one.
    wl = np.array( [ 0.5, 1.0, 1.8, 4.0, 6.0, 8.0 ] )
    for t in ( 293.15, 20 ):
        old, new = ( compare.total_xs( review.load( f, '', t ), wl )
                     for _, f, _ in files() )
        print( f'total cross section per atom, proposed / NCrystal 4.4.6 at'
               f' {t:g}K: ' + ', '.join( f'{w:g}Aa {r:.3f}' for w, r
                                         in zip( wl, new / old,
                                                 strict = True ) ) )

def datalib( meas ):
    ref = { 'janaf' : {
        'authors' : [ 'M.W.Chase' ],
        'title' : ( 'NIST-JANAF Thermochemical Tables, Fourth Edition, table'
                    ' B-056 (boric acid, crystal)' ),
        'publication' : ( 'Journal of Physical and Chemical Reference Data,'
                          ' Monograph 9 (1998)' ),
        'year' : 1998, 'doi' : '10.18434/T42S31' },
            'craven' : {
        'authors' : [ 'B.M.Craven', 'T.M.Sabine' ],
        'title' : ( 'A neutron diffraction study of orthoboric acid'
                    ' D3 11BO3' ),
        'publication' : 'Acta Crystallographica 20 (1966) 214-219',
        'year' : 1966, 'doi' : '10.1107/S0365110X66000446' } }
    T, cp, S = compare.janaf( 'B-056', tmin = 100, tmax = 400 )
    behind = ( ' An evaluation of calorimetry (Johnston and Kerr 1950 below'
               ' room temperature), so shown as calculated.' )
    compare.export_literature(
        'janaf_b056_bo3h3', ref['janaf'], 'Heat capacity of crystalline boric'
        ' acid per mol of B(OH)3, from 100 to 400 K, from table B-056 of'
        ' NIST-JANAF.' + behind, 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_b056_bo3h3_entropy', ref['janaf'], 'Entropy of crystalline'
        ' boric acid per mol of B(OH)3, from 100 to 400 K, from table B-056 of'
        ' NIST-JANAF.' + behind, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    crav = meas[-1][2]
    for e, name in ( ( 'B', 'boron' ), ( 'O', 'oxygen' ), ( 'H', None ) ):
        compare.export_literature(
            f'craven1966_bo3h3_{e.lower()}', ref['craven'],
            ( f'Equivalent isotropic displacement Ueq of {name}' if name else
              'Equivalent isotropic displacement Ueq of deuterium' )
            + ' in D3 11BO3 (93% D), mean over its sites, from the'
            ' anisotropic displacements of Table 3 of the publication'
            ' (single crystal neutron diffraction, temperature not stated,'
            ' presumably room temperature, R 0.13, no extinction'
            ' correction).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( float( crav[e][0] ), 4 ) ] } ] )
    m = review.msd_at( matutils.subdir( 'results' ) / fn, 293 )
    r = { e : m[e] / crav[e][0] for e in elements }
    cv = 7 * compare.cv_file( matutils.subdir( 'results' ) / fn, T )
    q = cv / cp
    compare.export_validation( fn, f"""\
# Validation of {fn} against measured displacements and evaluated heat
# capacities and entropies. No total cross section of boric acid is in
# EXFOR, and absorption by boron dominates below a few eV.

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Ueq of B, O and D (for H) from the neutron study of Craven and \
Sabine 1966 (D3 11BO3, room temperature). The phonon spectra of {fn} give \
{r['B']:.2f} (B), {r['O']:.2f} (O) and {r['H']:.2f} (H) of these values: \
they were calculated at a cell 6.5% smaller, and the interlayer modes are \
too stiff. An X-ray study at 296 K (Wu et al. 2022) gives B and O 20% \
smaller than Craven and Sabine. All atoms move 2.4 to 3.2 times more normal \
to the layers than in them."
xmin = 5
xmax = 400

[[plot.data]]
literature = "craven1966_bo3h3_b"
element = "B"

[[plot.data]]
literature = "craven1966_bo3h3_o"
element = "O"

[[plot.data]]
literature = "craven1966_bo3h3_h"
element = "H"
note = "D in D3BO3"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "NIST-JANAF from 100 K (an evaluation of calorimetry). The harmonic \
heat capacity of {fn} is {100 * ( 1 - q.max() ):.0f} to \
{100 * ( 1 - q.min() ):.0f}% below it from 100 to 400 K. Part of this is \
the difference of Cp and Cv, large in boric acid (volume expansion 2.6e-4/K \
near room temperature, Lonappan 1955), so the heat capacity is a weaker test \
than the displacements."
xmin = 10
xmax = 400

[[plot.data]]
literature = "janaf_b056_bo3h3"
divide_by = 7
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "NIST-JANAF from 100 K. The entropy of {fn} is below it at all \
temperatures: the entropy implies phonon energies 3% (100 K) to 9% (400 K) \
lower than those of {fn}."
xmin = 10
xmax = 400

[[plot.data]]
literature = "janaf_b056_bo3h3_entropy"
divide_by = 7
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum per element of boric acid \
was found: the inelastic neutron spectrum measured on TOSCA (Parker, STFC \
eData 2015) weighs the modes by their neutron cross sections, mostly H."
""" )

def main():
    s = structures()
    review.print_distances( s, ( ( 'B', 'O', 3 ), ( 'O', 'H', 1 ) ) )
    review.plot_structures( s, 0, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda _, u: [ u[2], u[1], u[0], u[5],
                                                   u[4], u[3] ],
                      'U11 and U33 swapped' )
    review.plot_vdos( [ ( OLD, { e : compare.full_vdos(
        matutils.subdir( 'input' ) / fn, e ) for e in elements } ) ],
                      produce.fractions, 0.4 )
    dyn = ( ( OLD, matutils.subdir( 'input' ) / fn ), )
    review.plot_thermo( dyn, 'B-056', 7, 400, ( 100, 200, 298.15, 400 ) )
    meas = measured()
    review.plot_msd( dyn, elements, [ ( lbl, t, { e : v[0] for e, v
                                                  in u.items() } )
                                      for lbl, t, u in meas ], tmax = 450 )
    plot_directions( meas )
    ratios( meas )
    review.plot_xs( list( files() ), ( 293.15, 20 ) )
    xs_ratios()
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    datalib( meas )

if __name__ == '__main__':
    main()
