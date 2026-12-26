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
# distances, total cross sections of the data file of NCrystal 4.4.6 and of
# the proposed one, and the msd of the VDOS curves against the measured Beq.
# Also the validation data for ncrystal-datalib.

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, review

OLD = compare.old( 'Ga and Se swapped' )

def files():
    # (label, file, line style) of the data files.
    return ( ( OLD, matutils.subdir( 'input' ) / fn, '--' ),
             ( compare.proposed( 'Benazeth 1988' ),
               matutils.subdir( 'results' ) / fn, '-' ) )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9008968 (Wyckoff 1963)', inp / 'cod_9008968.cif', None ),
             ( 'COD 1530863 (Tatarinova 1956)', inp / 'cod_1530863.cif',
               None ),
             ( 'mp-1943 (relaxed)', inp / 'mp-1943.cif', None ) )
    s = review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                           OLD, cifs )
    return [ ( compare.proposed( 'Benazeth 1988' ), *s[0][1:] ), *s[1:] ]

def f2( structs ):
    # Squared structure factors (barn) of the first reflexions at 293.15K.
    for lbl, m, _ in structs:
        hkl = { tuple( int( x ) for x in h.hkl_label ) : h.f2
                for h in m.info.hklObjects() }
        print( f'F^2 of {lbl}: ' + ', '.join(
            f'{"".join( str( i ) for i in k )} {hkl.get( k, 0.0 ):.2f}'
            for k in ( ( 0, 0, 2 ), ( 0, 0, 4 ), ( 0, 0, 6 ), ( 0, 0, 8 ),
                       ( 1, 0, 0 ), ( 1, 0, 1 ), ( 1, 0, 3 ) ) ) )

def ratios():
    # Total cross section of the proposed file over that of NCrystal 4.4.6,
    # and the longest Bragg edges.
    wl = np.array( [ 1.0, 2.0, 4.0, 5.0, 6.0, 8.0, 10.0 ] )
    for t in ( 293.15, 20 ):
        for what, xs in ( ( 'total', compare.total_xs ),
                          ( 'scattering', lambda m, w: m.scatter.xsect(
                              wl = w ) ) ):
            old, new = ( xs( NC.load( f'{f};temp={t}K' ), wl )
                         for _, f, _ in files() )
            print( f'{what} cross section, proposed / NCrystal 4.4.6 at '
                   f'{t:g}K: ' + ', '.join(
                       f'{w:g}Aa {r:.3f}' for w, r
                       in zip( wl, new / old, strict = True ) ) )
    for lbl, f, _ in files():
        info = NC.createInfo( f )
        print( f'{lbl}: density {info.density:.4f} g/cm3, Bragg edges '
               + ', '.join( f'{h.hkl_label} {2 * h.d:.3f}'
                            for h in list( info.hklObjects() )[:4] ) + ' Aa' )

def msd():
    # msd of the VDOS curves at 293.15K against the Beq of Benazeth et al.
    m = review.msd_at( matutils.subdir( 'results' ) / fn, 293.15 )
    for el, b in produce.measured_msd().items():
        print( f'{el}: msd of the VDOS {m[el]:.5f}, of the Beq of Benazeth et '
               f'al. {b:.5f} Aa^2, ratio {m[el] / b:.3f}' )

def datalib():
    ref = { 'authors' : [ 'S.Benazeth', 'Nguyen-Huy Dung', 'M.Guittard',
                          'P.Laruelle' ],
            'title' : ( 'Affinement sur monocristal de la structure du '
                        'polytype 2H du seleniure de gallium GaSe forme beta' ),
            'publication' : 'Acta Crystallographica C44 (1988) 234-236',
            'year' : 1988, 'doi' : '10.1107/S0108270187010102' }
    for el, ( _, b ) in produce.benazeth.items():
        compare.export_literature(
            f'benazeth1988_gase_{el.lower()}', ref,
            f'Equivalent isotropic displacement Beq of {el} in beta-GaSe at'
            ' 293 K, from Table 1 of the publication: single crystal X-ray'
            ' diffraction (Mo Ka, 119 reflexions, R 0.057), corrected for'
            ' absorption and extinction, from anisotropic displacements which'
            ' are not printed. No uncertainty is given.',
            'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                                  'b_AA2' : [ b ] } ] )
    m = review.msd_at( matutils.subdir( 'results' ) / fn, 293.15 )
    r = { el : m[el] / b for el, b in produce.measured_msd().items() }
    compare.export_validation( fn, f"""\
# Validation of {fn} against measured displacements. No total cross
# section of GaSe is in EXFOR.

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Beq of Ga and Se at 293 K from single crystal X-ray diffraction \
(Benazeth et al. 1988). The phonon spectra of {fn} give {r['Ga']:.2f} (Ga) \
and {r['Se']:.2f} (Se) times these values: too much weight at low energy, \
where NCrystal extends them below their first point (2.25 meV) as E^2. On the \
same force constants, phonopy gives displacements about 16% smaller."
xmin = 5
xmax = 400

[[plot.data]]
literature = "benazeth1988_gase_ga"
element = "Ga"

[[plot.data]]
literature = "benazeth1988_gase_se"
element = "Se"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of GaSe in tabulated form was \
found."
""" )

def main():
    s = structures()
    review.print_distances( s, ( ( 'Ga', 'Ga', 1 ), ( 'Ga', 'Se', 3 ),
                                 ( 'Se', 'Se', 1 ) ) )
    review.plot_structures( s, 0, 'GaSe', wl = np.linspace( 0.5, 16.5,
                                                            1601 ) )
    f2( s )
    review.plot_xs( list( files() ), ( 293.15, 20 ), wl = np.linspace(
        0.3, 10.0, 486 ) )
    ratios()
    msd()
    datalib()

if __name__ == '__main__':
    main()
