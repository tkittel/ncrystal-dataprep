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
# heat capacity and entropy against the measurements of Skochdopole 1954
# (with the phonon energies the entropy implies), msd against models of the
# phonon density of states from the measured dispersion, and total cross
# sections against EXFOR. Also the files for ncrystal-datalib: validation
# plots and data from publications.

import itertools
import json

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots, review

el = 'Th'
mass = 232.04
cal = 4.184

# R. E. Skochdopole, thesis, Iowa State College (1954), Table 3 (smoothed
# Cp and Cv of Th, cal/(K g-atom), rows chosen here) and Table 4 (entropy,
# rows to 298.16K), read from the page images. Cv at 150K is printed 5.894,
# as at 145K: probably a misprint for about 5.926 (neighbouring rows).
skoch_T = [ 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 120, 150, 200,
            250, 298.16 ]
skoch_cp = [ 1.106, 1.801, 2.397, 2.910, 3.355, 3.733, 4.048, 4.529, 4.878,
             5.132, 5.342, 5.482, 5.717, 5.965, 6.217, 6.392, 6.532 ]
skoch_cv = [ 1.106, 1.800, 2.396, 2.899, 3.352, 3.728, 4.042, 4.520, 4.866,
             5.117, 5.323, 5.460, 5.689, 5.894, 6.161, 6.318, 6.441 ]
skoch_ST = [ 20, 50, 100, 150, 200, 250, 298.16 ]
skoch_S = [ 0.410, 2.770, 6.135, 8.460, 10.215, 11.623, 12.760 ]

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1, Th:
# nu_m (THz), T_m (K), f_-2, f_2 of their model of the Debye-Waller factor,
# fitted to the phonon density of states from the dispersion measured by
# Reese, Sinha and Peterson 1973. And B at 293K of L.-M. Peng et al., Acta
# Cryst. A52 (1996) 456 (Table 46), from the same density of states.
sears = ( 3.51, 168, 4.205, 0.439 )
peng_b = 0.7298

exfor_sets = ( ( '10956002', 'Little 1981' ), ( '10973002', 'Olsen 1982' ),
               ( '21964002', 'Kobayashi 1984' ),
               ( '21759002', 'Kobayashi 1982' ), ( '12247002', 'Havens 1951' ) )

def stdlib():
    return matutils.subdir( 'results' ) / fn

def sears_msd( T ):
    # Eqs. 14 and 15 of Sears and Shelley (above T=0.2 T_m), msd in Aa^2.
    nu, tm, fm2, f2 = sears
    y = np.asarray( T ) / tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( mass * nu ) / ( 8 * np.pi**2 )

def plot_structures():
    inp = matutils.subdir( 'input' )
    n = review.load( stdlib(), ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, n.info ) # noqa: E731
    review.plot_structures(
        [ ( 'Th_sg225.ncmat (a=5.0843)', n, '-' ),
          ( 'COD 9008485 (Wyckoff 1963)', cif( 'cod_9008485.cif' ), ':' ),
          ( 'mp-37 (DFT, a=5.0473)', cif( 'mp-37.cif' ), '--' ) ], 0, 'Th' )

def thermo():
    # Cv of the file against the measured Cv, entropy against the measured
    # entropy (no electronic part removed: no coefficient from that work).
    lbl = compare.old( 'Korshunov 1985' )
    E, g = compare.full_vdos( stdlib() )
    for t, c in zip( skoch_T, skoch_cv, strict = True ):
        print( f'T={t:g}K: Cv/Cv(measured)-1 '
               f'{compare.cv( E, g, t ) / ( cal * c ) - 1:+.3f}' )
    d = compare.softening( E, g, skoch_ST, cal * np.asarray( skoch_S ) )
    for t, x in zip( skoch_ST, d, strict = True ):
        print( f'T={t:g}K: phonon energies from entropy {100 * x:+.1f}%' )
    S = np.interp( skoch_T, skoch_ST, skoch_S )
    compare.plot_thermo( [ ( lbl, stdlib() ) ], skoch_T,
                         cal * np.asarray( skoch_cv ), cal * S,
                         'Skochdopole 1954 (Cv)', 300 )
    return dict( zip( skoch_ST, d, strict = True ) )

def scaled( s, t, cfg = '' ):
    f = stdlib()
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    e0, e1 = di.vdosOrigEgrid()
    c = NC.NCMATComposer( str( f ) )
    c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), di.vdosOrigDensity() )
    return NC.directMultiCreate( c.create_ncmat(), f'temp={t}K{cfg}' )

def effect( d ):
    wl = np.array( [ 0.5, 0.8, 1.0, 2.0 ] )
    ref = review.load( stdlib(), ';comp=bragg' ).scatter.xsect( wl = wl )
    tot = review.load( stdlib() )
    wlt = np.geomspace( 0.3, 10, 50 )
    for t in ( 50, 100 ):
        s = float( np.exp( d[t] ) )
        m = scaled( s, 293.15, ';comp=bragg' )
        dt = np.abs( compare.total_xs( scaled( s, 293.15 ), wlt )
                     / compare.total_xs( tot, wlt ) - 1 ).max()
        print( f'energies x{s:.4f} (entropy at {t:g}K): msd at 293.15K '
               f'{m.info.atominfos[0].msd:.5f} Aa^2, Bragg at 0.5, 0.8, 1, '
               '2Aa ' + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%' for x, y in
                                 zip( m.scatter.xsect( wl = wl ), ref,
                                      strict = True ) )
               + f', total at most {100 * dt:.2f}% different' )

def plot_msd():
    b = 8 * np.pi**2
    review.plot_msd( [ ( compare.old( 'Korshunov 1985' ), stdlib() ) ],
                     [ el ], [],
                     [ ( 'model of Sears and Shelley 1991', 293,
                         { el : float( sears_msd( 293 ) ) } ),
                       ( 'Peng et al. 1996', 293, { el : peng_b / b } ) ],
                     tmax = 400 )
    print( f'msd at 293K: file {review.msd_at( stdlib(), 293 )[el]:.5f}, '
           f'Sears and Shelley {sears_msd( 293 ):.5f}, Peng et al. '
           f'{peng_b / b:.5f} Aa^2' )

def exfor( s ):
    # Energies (eV) and cross sections of an EXFOR subentry in input/,
    # energy bins (EN-MIN, EN-MAX) taken at their geometric mean.
    d = json.loads( ( matutils.subdir( 'input' ) / f'exfor_{s}.json'
                      ).read_text() )['data']
    c = dict( zip( d['heads'], d['data'], strict = True ) )
    if 'EN' not in c:
        return ( np.sqrt( np.asarray( c['EN-MIN'] )
                          * np.asarray( c['EN-MAX'] ) ),
                 np.asarray( c['DATA'] ) )
    return compare.exfor( s )[:2]

def plot_exfor( plt ):
    m = review.load( stdlib() )
    Em = np.geomspace( 0.002, 10, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), 'k', lw = 1,
                 label = 'Th_sg225.ncmat, 293.15K' )
    bands = ( 0.01, 0.03, 0.1, 0.3, 1.0, 3.0 )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = exfor( s )
        sel = ( E > 1e-3 ) & ( E < 10 ) & ( xs > 0 )
        E, xs = E[sel], xs[sel]
        r = xs / compare.total_xs( m, NC.ekin2wl( E ) )
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        parts = []
        for a, b in itertools.pairwise( bands ):
            k = ( a <= E ) & ( b > E )
            if k.sum():
                parts.append( f'{a:g}-{b:g} {np.median( r[k] ):.3f}' )
        print( f'{lbl} ({s}): data/file median per band [eV] '
               + ', '.join( parts ) )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.1 )
    axs[1].set_ylabel( 'Data / Th_sg225.ncmat' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Th_sg225.ncmat against measured total cross sections, heat
# capacities and entropies.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["temp=77K"]
comment = "COMMENT_XS"
xmin = 1e-3
xmax = 10

[[plot.data]]
exfor = "10956002"

[[plot.data]]
exfor = "10973002"

[[plot.data]]
exfor = "21964002"

[[plot.data]]
exfor = "21759002"
extra = true

[[plot.data]]
exfor = "12247002"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 2
xmax = 300

[[plot.data]]
literature = "skochdopole1954_th"
gamma_reason = "GAMMA_REASON"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "COMMENT_S"
xmin = 5
xmax = 300

[[plot.data]]
literature = "skochdopole1954_th_entropy"
gamma_reason = "GAMMA_REASON"
"""

comments = {
    'COMMENT_XS' : """Total cross sections of thorium metal. The four
    most recent sets lie 3 to 7% below Th_sg225.ncmat from 0.01 to 1 eV
    (medians of the ratio 0.93 to 0.97, Kobayashi 1982 0.94 to 1.00) and 8
    to 9% below at 1 to 3 eV, where absorption is small. The phonon
    spectrum changes the curve by less than 0.2% there, so the offset
    points to the element data of NCrystal (bound scattering cross section
    13.36 b), not to this data file. The Bragg edges (the last one at
    5.87 Aa, 2.4 meV) are below the energies measured.""",
    'COMMENT_CP' : """Measured on thorium metal by Skochdopole 1954
    (smoothed values). The phonon spectrum of Th_sg225.ncmat, digitised
    from a figure of Korshunov 1985, is too soft at low temperatures: its
    harmonic heat capacity exceeds the measured one by 17.5% at 20 K, 6.7%
    at 30 K and 3.1% at 50 K, before the electronic part is removed. Above
    100 K, Cp exceeds the harmonic Cv by thermal expansion, anharmonicity
    and the electronic part, so the heat capacity can not test the
    spectrum there.""",
    'COMMENT_S' : """The entropy at a temperature tests the phonon
    energies there. The phonon energies of Th_sg225.ncmat are too low by
    4.0% at 50 K and 4.3% at 100 K by the measured entropy (no electronic
    part removed, which would make the gap larger). With its energies
    scaled by 1.044 (the entropy at 100 K), the mean squared displacement
    at 293 K would be 0.0094 Aa^2 instead of 0.0103 Aa^2 (models from the
    measured dispersion: 0.0092 Aa^2), and Bragg cross sections at 293 K
    9%, 7% and 5% higher at 0.5, 0.8 and 1 Aa wavelength.""",
    'GAMMA_REASON' : """The measurements give no electronic heat capacity
    coefficient (Skochdopole assumed it negligible from 18 to 28 K), and
    none from another source was checked. Removing it would lower the
    measured values and widen the gap to the harmonic curve at low
    temperatures.""",
}

def datalib():
    text = validation.lstrip( '\n' )
    for k, v in comments.items():
        text = text.replace( k, ' '.join( v.split() ) )
    compare.export_validation( fn, text )
    r = { 'authors' : [ 'R.E.Skochdopole' ], 'title' : 'Low temperature'
          ' heat capacities of thorium, gadolinium and erbium',
          'publication' : 'Thesis, Iowa State College (1954)',
          'year' : 1954, 'doi' : '10.31274/rtd-180813-14191' }
    origin = ( ' of thorium metal (adiabatic calorimetry), smoothed values'
               ' of Table {} of the thesis{}, converted from cal/(K g-atom)'
               ' with 1 cal = 4.184 J. The same measurements as Griffel and'
               ' Skochdopole, J. Am. Chem. Soc. 75 (1953) 5250.' )
    compare.export_literature(
        'skochdopole1954_th', r, 'Heat capacity Cp' + origin.format(
            3, ' (a selection of its rows)' ), 'heat_capacity',
        [ { 'temperatures_K' : skoch_T, 'cp_J_per_K_mol' :
            [ round( cal * x, 4 ) for x in skoch_cp ] } ] )
    compare.export_literature(
        'skochdopole1954_th_entropy', r, 'Entropy' + origin.format( 4, '' ),
        'entropy', [ { 'temperatures_K' : skoch_ST, 's_J_per_K_mol' :
                       [ round( cal * x, 4 ) for x in skoch_S ] } ] )

def main():
    plt = plots.plt()
    plot_structures()
    d = thermo()
    effect( d )
    plot_msd()
    plot_exfor( plt )
    datalib()
    review.summary( [ ( 'Th_sg225.ncmat', stdlib() ) ], [ el ] )

if __name__ == '__main__':
    main()
