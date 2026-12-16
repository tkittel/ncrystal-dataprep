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
# them), and total cross sections of the old and new file. Also a check of
# the uij with independent structure factors, an estimate of how H would
# differ from the measured D, and the validation data for ncrystal-datalib.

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
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn,
               '--' ),
             ( 'new file (old VDOS)', matutils.subdir( 'results' ) / fn,
               '-' ) )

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
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file (Gajhede 1986, 105K)', cifs )

def plot_directions( meas, tmax = 450 ):
    # msd of the old VDOS in the layers and normal to them (scaled by the uij
    # shapes of the new file, as NCrystal does), against the measured ones,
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
        print( f'old VDOS / {lbl.removeprefix( "MEASURED: " )} at {t}K: '
               + ', '.join(
                   f'{e} ' + ' '.join(
                       f'{m[e] * s / v:.2f}' for s, v in zip(
                           ( 1, sh[e][1] / sh[e][0], sh[e][2] / sh[e][0] ),
                           u[e], strict = True ) )
                   for e in elements if e in u ) + ' (mean, in, normal)' )

def h_vs_d( T = 293 ):
    # Estimate of the msd of H minus that of D (Aa^2), from the O-H modes
    # alone (external modes give both nearly the same msd): measured bands
    # of H3BO3 (Bezerra da Silva et al. 2018, Table 2): B-O-H bending normal
    # to the layers 881 cm-1, in the layers 1196 cm-1, O-H stretching 3217
    # cm-1, each taken as moving H alone, D at 1/sqrt(2) of the energies.
    c = 1.239841984e-1 # meV per cm-1
    hb = 2.0901 # hbar^2/(2 amu) in meV Aa^2
    def msd( E, M ):
        return hb / ( M * E ) / np.tanh( E / ( 2 * compare.KB * 1e3 * T ) )
    out = []
    for wn in ( 1196, 3217, 881 ):
        E = wn * c
        out.append( msd( E, 1.008 ) - msd( E / np.sqrt( 2 ), 2.014 ) )
    inl, norm = ( out[0] + out[1] ) / 2, out[2]
    print( f'H minus D at {T}K (estimate): in the layers {inl:.4f}, normal '
           f'{norm:.4f}, mean {( 2 * inl + norm ) / 3:.4f} Aa^2' )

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
    h_vs_d()
    review.plot_xs( list( files() ), ( 293.15, 20 ) )
    compare.export_janaf( 'B-056', natoms = 7, formula = 'B(OH)3' )
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )

if __name__ == '__main__':
    main()
