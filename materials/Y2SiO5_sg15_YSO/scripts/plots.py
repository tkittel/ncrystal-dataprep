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


# Plots for the README: Bragg cross sections of the structures compared and
# with and without uij, Si-O and Y-O distances, VDOS curves (made with
# OCLIMAX and with phonopy from phonondb, and of the Materials Project),
# msd, heat capacity against the measurements of Serrano et al. 2026 and
# the fit of Sun et al. 2009, and total cross sections of the files. Also a
# check of the uij orientation with independent structure factors, and the
# files for ncrystal-datalib: validation plots (for the proposed file
# output/Y2SiO5_sg15_YSO.ncmat), data from publications and the data file
# with the curves made with OCLIMAX.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from produce import cell, fn, sites

from ncdataprep import compare, matutils, plots

mpid = 3520
uuid = '941d3c98-49cb-4c0f-84f0-6d7b6292752b'
elements = ( 'Y', 'Si', 'O' )
fractions = { 'Y' : 2 / 8, 'Si' : 1 / 8, 'O' : 5 / 8 }
def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

# Fit to the measured Cp of Sun et al. 2009 (Eq. 4, J/(K mol Y2SiO5)), and
# the range of the measurements (K, the points are at about 470 to 1170K).
sun_fit = tuple( float( v ) for v in table( 'sun2009_eq4.csv' )[0].values() )
sun_range = ( 473, 1173 )
# Molar mass of Y2SiO5 [g/mol], for the specific heat of Serrano et al.
molar_mass = 2 * 88.906 + 28.085 + 5 * 15.999
OLD = compare.old( 'phonondb mp-3520 (PBEsol), OCLIMAX (NCrystal 4.4.6)' )
NEW = compare.proposed( 'phonondb mp-3520 (PBEsol), phonopy' )

# N. I. Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175, Tables 4 and
# 5: Cr:Y2SiO5 at room temperature (single crystal X-ray, B2/b, R=4.77%).
# Cell and positions in B 1 1 2/b (the positions converted to C 1 2/c 1 by
# (x, 1/2-z, y) where used, which is a, -c, b and an origin shift), with
# y=0.03458 for Y1 (printed .3458, which does not give the distances of
# their Table 6), and Beq (Aa^2, the leading decimal points are missing in
# the table: 39 is 0.39, 7 is 0.7), with the values as printed.
def value( s ):
    return float( s.split( '(' )[0] )

_t4 = table( 'leonyuk1999_table4.csv' )[0]
leonyuk_cell = { 'a' : value( _t4['a'] ), 'b' : value( _t4['c'] ),
                 'c' : value( _t4['b'] ), 'alpha' : 90,
                 'beta' : value( _t4['gamma'] ), 'gamma' : 90 }

def leonyuk_site( r ):
    y = 0.03458 if r['site'] == 'Y1' else float( r['y'] )
    scale = 10**len( r['Beq'] )
    return ( r['site'], ( float( r['x'] ), y, float( r['z'] ) ),
             ( int( r['Beq'] ) / scale, int( r['Beq_err'] ) / scale ),
             f"{r['Beq']} ({r['Beq_err']})" )

leonyuk = tuple( leonyuk_site( r ) for r in table( 'leonyuk1999_table5.csv' ) )
old_positions = ( ( 'Y', .036959, .255706, .467598 ),
                  ( 'Y', .1426405, .3819525, .837488 ),
                  ( 'Si', .181775, .090107, .305678 ),
                  ( 'O', .016665, .406207, .895776 ),
                  ( 'O', .090702, .009143, .137565 ),
                  ( 'O', .120599, .283547, .324225 ),
                  ( 'O', .201181, .072992, .931958 ),
                  ( 'O', .202969, .351974, .676306 ) )

def files():
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'results/, curves made with OCLIMAX',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed, curves made with phonopy',
               matutils.subdir( 'output' ) / fn ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def variant( positions, uij = True ):
    # The new file with other positions (element,x,y,z) and without uij.
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '15:b1' )
    c.set_atomsites( [ ( el, *p, u ) for el, p, u in sites() ] if uij
                     else positions )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def leonyuk_structure():
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **leonyuk_cell, spacegroup = '15:b1' )
    c.set_atomsites( [ ( lbl.rstrip( '12345' ), x, 0.5 - z, y )
                       for lbl, ( x, y, z ), _, _ in leonyuk ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the new and old file, of the
    # cell of COD 1542007 with the positions of the old file, and of the CIF
    # files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    return [ ( 'new file', new, '-' ),
             ( 'new file without uij', variant(
                 [ ( el, *p ) for el, p, _ in sites() ], uij = False ), '-.' ),
             ( 'NCrystal 4.4.6 (DFT cell of 890.0 Aa^3)',
               load( inp / fn, ';comp=bragg' ), '-' ),
             ( 'COD 1542007 (Maksimov et al. 1970)',
               cif( 'cod_1542007.cif' ), ':' ),
             ( 'cell of COD 1542007, positions of NCrystal 4.4.6',
               variant( old_positions, uij = False ), '--' ),
             ( 'COD 1001838 (Michel et al. 1967)',
               cif( 'cod_1001838.cif' ), ':' ),
             ( 'mp-3520 (DFT cell of 858.4 Aa^3)', cif( 'mp-3520.cif' ),
               '--' ),
             ( 'Leonyuk et al. 1999 (Cr:Y2SiO5, X-ray)', leonyuk_structure(),
               ':' ) ]

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        so = compare.neighbours( i, 'Si', 'O', 4 )
        yo = compare.neighbours( i, 'Y', 'O', 8 )
        print( f'{lbl}: V={i.structure_info["volume"]:.1f}Aa^3, density '
               f'{i.density:.4f}, Si-O {so.min():.3f}-{so.max():.3f} (mean '
               f'{so.mean():.3f}), Y-O shortest {yo.min():.3f}, mean of 6 '
               f'nearest {yo[:,:6].mean():.3f} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[3][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != 3:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to COD '
                   f'1542007 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Y2SiO5 at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 1542007 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    xs = variant( [ ( el, *p ) for el, p, _ in sites() ],
                  uij = False ).scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'Y2SiO5 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of C2/c of spglib, hall number 90),
    # also with the off-diagonal uij of all O negated (to show that the
    # check is sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = sites()
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 90, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'phonondb mp-3520 '
                 '(PBEsol), OCLIMAX (Ramic), NCrystal 4.4.6' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb mp-3520 '
                 '(PBEsol), phonopy (proposed)' )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, lw = 1, label = 'OCLIMAX' )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, lw = 1, label = 'phonopy' )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        f'Materials Project (mp-{mpid}, pheasy, own relaxed cell)' ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 135 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4, mfc = 'none',
                 label = 'phonondb (phonopy)' )
        bs = [ b for lbl, _, b, _ in leonyuk if lbl.rstrip( '12345' ) == e ]
        ax.errorbar( [ 293 ] * len( bs ), [ b / ( 8 * np.pi**2 )
                                            for b, _ in bs ],
                     [ db / ( 8 * np.pi**2 ) for _, db in bs ], fmt = 'o',
                     ms = 3, color = 'k', capsize = 2, label =
                     compare.measured( 'Beq of the sites, Leonyuk et al. '
                                       '1999 (X-ray)' ) )
        m = np.mean( [ b for b, _ in bs ] ) / ( 8 * np.pi**2 )
        print( f'{e}: msd at 293.15K ' + ', '.join(
            f'{lbl} {msd_at( f, 293.15 )[e]:.5f}' for lbl, f in files()[1:] )
            + f', Leonyuk et al. mean of the sites {m:.5f} ('
            + ' '.join( f'{b / ( 8 * np.pi**2 ):.5f}' for b, _ in bs )
            + ') Aa^2' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def sun_cp( T ):
    a, b, c = sun_fit
    return a + b * T + c / T**2

def serrano():
    # Temperatures [K] and Cp [J/(K mol Y2SiO5)] of Serrano et al. 2026,
    # traced from their Fig. 2 (scripts/serrano_fig2.py).
    T, cv = np.loadtxt( matutils.subdir( 'input' ) / 'serrano2026_fig2.txt',
                        unpack = True )
    return T, cv * 1e-6 * molar_mass

def plot_cp( plt ):
    # Cv of the VDOS curves made with OCLIMAX and with phonopy against the
    # Cp of Serrano et al. 2026 (2 to 250K) and the fit to the Cp of Sun et
    # al. 2009 (473 to 1173K), per mol of Y2SiO5.
    Ts, cps = serrano()
    T1 = np.geomspace( 2, 300, 120 )
    T2 = np.linspace( 300, 1300, 101 )
    Tm = np.linspace( *sun_range, 81 )
    fig, axs = plt.subplots( 2, 2, figsize = ( 7.2, 5.4 ), sharex = 'col',
                             layout = 'constrained' )
    dyn = ( ( OLD, matutils.subdir( 'results' ) / fn ),
            ( NEW, matutils.subdir( 'output' ) / fn ) )
    for ( lbl, f ), st in zip( dyn, compare.styles( [ lb for lb, _ in dyn ] ),
                               strict = True ):
        axs[0, 0].plot( T1, 8 * compare.cv_file( f, T1 ), label = lbl, **st )
        axs[1, 0].plot( Ts, 8 * compare.cv_file( f, Ts ) / cps - 1, **st )
        axs[0, 1].plot( T2, 8 * compare.cv_file( f, T2 ), **st )
        axs[1, 1].plot( Tm, 8 * compare.cv_file( f, Tm ) / sun_cp( Tm ) - 1,
                        **st )
        pts = [ 5, 10, 20, 32, 44, 69, 105, 150, 200, 250 ]
        cs = np.interp( pts, Ts, cps )
        print( f'{lbl}: Cv/Cp(Serrano)-1 at ' + ', '.join(
            f'{t}K {8 * c / m - 1:+.3f}' for t, c, m in zip(
                pts, compare.cv_file( f, pts ), cs, strict = True ) ) )
        print( f'{lbl}: Cv [J/(K mol Y2SiO5)] and Cv/Cp(Sun fit)-1 at ' +
               ', '.join( f'{t}K {8 * c:.1f} {8 * c / sun_cp( t ) - 1:+.3f}'
                          for t in ( 473, 673, 873, 1073 )
                          for c in compare.cv_file( f, [ t ] ) ) )
    axs[0, 0].plot( Ts, cps, 'ko', ms = 1.5, label = compare.measured(
        'Serrano 2026 (traced from Fig. 2)' ) )
    axs[0, 1].plot( Tm, sun_cp( Tm ), 'k-', lw = 1, label = compare.measured(
        'Sun 2009 (fit, Eq. 4)' ) )
    axs[0, 0].set_xscale( 'log' )
    axs[0, 0].set_yscale( 'log' )
    axs[0, 0].set_ylabel( 'Heat capacity\n[J/(K mol Y2SiO5)]' )
    axs[0, 1].set_ylim( 0, None )
    axs[0, 0].set_ylim( 5e-4, 5e3 )
    axs[1, 0].set_ylim( -0.1, 2.0 )
    axs[1, 0].set_ylabel( 'Cv / Cp(measured) - 1' )
    axs[0, 0].legend( frameon = False, fontsize = 6, loc = 'upper left' )
    axs[0, 1].legend( frameon = False, fontsize = 6, loc = 'lower right' )
    axs[0, 0].set_title( 'Cv of the curves, Cp measured', loc = 'left',
                         fontsize = 8 )
    for ax in axs[1]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.set_xlabel( 'Temperature [K]' )
    axs[1, 0].set_xlim( 2, 300 )
    axs[1, 1].set_xlim( 300, 1300 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[::2], ( '--', '-' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

validation = """
[[datafile]]
file = "Y2SiO5_sg15_YSO_oclimax.ncmat"
label = "phonondb mp-3520 (PBEsol), OCLIMAX"
reason = "VDOS curves made by K. Ramic with OCLIMAX from the same phonondb \
calculation as those of Y2SiO5_sg15_YSO.ncmat (made with phonopy), with more \
weight below about 15 meV. Their heat capacity is further above the measured \
one of Serrano et al. 2026 (80% at 20 K, 26% at 44 K, 14% at 69 K, 3% at \
250 K, against 30, 8, 4 and 1.5%), and their mean squared displacements at \
293 K are 37% (Y), 24% (Si) and 34% (O) above those of the X-ray refinement \
of Leonyuk et al. 1999 (Y2SiO5_sg15_YSO.ncmat: 11, 0 and 10%)."
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity up to 250 K"
cfg = [""]
comment = "The heat capacity of a Eu(0.1%):Y2SiO5 single crystal measured \
by Serrano et al. 2026 with a relaxation calorimeter, traced from the vector \
markers of their Fig. 2 (no table published). A harmonic Cv can not exceed \
the measured Cp, but that of Y2SiO5_sg15_YSO.ncmat does up to 250 K, by 82% \
at 10 K, 30% at 20 K, 8% at 44 K, 4% at 69 K and 1.5% at 250 K. The \
acoustic modes of the phonondb calculation are unstable near Gamma, and its \
curves have too much weight below about 6 meV: their Debye temperature at 0 K \
is 392 K, against 562 K from the T^3 term that Serrano et al. measured from \
0.38 to 2.4 K. The curves made with OCLIMAX (on request) are further above."
xmin = 2
xmax = 260

[[plot.data]]
literature = "serrano2026_yso"
divide_by = 8
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity above 470 K"
cfg = [""]
comment = "The fit of Sun et al. 2009 to laser flash measurements on a \
sintered polycrystal from 473 to 1173 K. Cv of Y2SiO5_sg15_YSO.ncmat is 4% \
above it at 473 K, where Cp must exceed Cv, so the low end of the fit is \
doubtful, within 0.2% at 673 K and 3 and 5.5% below at 873 and 1073 K (Cp - \
Cv and anharmonicity). The curves made with OCLIMAX (on request) are within \
0.5% of Y2SiO5_sg15_YSO.ncmat here."
xmin = 300
xmax = 1200

[[plot.data]]
literature = "sun2009_yso"
divide_by = 8
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "mean squared displacements of Y and Si"
cfg = [""]
comment = "Beq of the sites of Cr-doped Y2SiO5 at room temperature from \
single crystal X-ray diffraction (Leonyuk et al. 1999). \
Y2SiO5_sg15_YSO.ncmat is 11% above for Y (0.0057 against 0.0051 Aa^2, mean \
of the two sites) and equal for Si (0.0048 against 0.0048(6) Aa^2). Its \
curves have too much weight below about 6 meV (see the heat capacity): scaled \
down there to give the measured heat capacity at 5 K, they give 8 to 12% less \
msd for Y and 9 to 13% less for Si. The curves made with OCLIMAX (on request) \
are 37 and 24% above."
xmin = 10
xmax = 1500

[[plot.data]]
literature = "leonyuk1999_yso_y1"
element = "Y"
note = "site Y1"

[[plot.data]]
literature = "leonyuk1999_yso_y2"
element = "Y"
note = "site Y2"

[[plot.data]]
literature = "leonyuk1999_yso_si"
element = "Si"

[[plot]]
kind = "msd"
title = "mean squared displacements of O"
cfg = [""]
comment = "Beq of the five O sites of Cr-doped Y2SiO5 at room temperature \
from single crystal X-ray diffraction (Leonyuk et al. 1999). The msd of \
Y2SiO5_sg15_YSO.ncmat (0.0088 Aa^2) is 10% above their mean, 0.0080 Aa^2, \
that of the curves made with OCLIMAX (on request) 34% above. Scaled down \
below about 6 meV to give the measured heat capacity at 5 K, the curves of \
Y2SiO5_sg15_YSO.ncmat give 5.5 to 8% less msd for O."
xmin = 10
xmax = 1500

[[plot.data]]
literature = "leonyuk1999_yso_o1"
element = "O"
note = "site O1"

[[plot.data]]
literature = "leonyuk1999_yso_o2"
element = "O"
note = "site O2"

[[plot.data]]
literature = "leonyuk1999_yso_o3"
element = "O"
note = "site O3"

[[plot.data]]
literature = "leonyuk1999_yso_o4"
element = "O"
note = "site O4"

[[plot.data]]
literature = "leonyuk1999_yso_o5"
element = "O"
note = "site O5"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Y2SiO5 was found."
"""

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data file of the phonondb candidate.
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    compare.export_datafile( produce.fn_oclimax )
    T, cp = serrano()
    compare.export_literature(
        'serrano2026_yso', ref(
            [ 'D.Serrano', 'T.Klein', 'C.Marcenat', 'P.Goldner',
              'M.T.Hartman', 'B.Fang', 'Y.Le Coq', 'S.Seidelin' ], 'From'
            ' heat capacity to coherence in ultranarrow-linewidth solid-state'
            ' optical emitters at subkelvin temperatures', 'Physical Review'
            ' Applied 25 (2026) 044032', 2026, '10.1103/vj7j-jp9y' ),
        'Specific heat of a 31 mg Czochralski-grown single crystal of'
        ' Eu(0.1%):Y2SiO5 from 2 to 250 K, by thermal relaxation (Physical'
        ' Property Measurement System), converted to J/(K mol Y2SiO5) with'
        f' M = {molar_mass:.2f} g/mol. The values are only in Fig. 2 of the'
        ' publication (data from the authors on request), and were traced'
        ' from the centres of its vector markers in the PDF of the arXiv'
        ' version (2504.21422v3), so to the precision of the drawing.',
        'heat_capacity',
        [ { 'temperatures_K' : [ round( float( t ), 3 ) for t in T ],
            'cp_J_per_K_mol' : [ float( f'{c:.4g}' ) for c in cp ] } ] )

    lref = ref( [ 'N.I.Leonyuk', 'E.L.Belokoneva', 'G.Bocelli', 'L.Righi',
                  'E.V.Shvanskii', 'R.V.Henrykhson', 'N.V.Kulman',
                  'D.E.Kozhbakhteeva' ], 'Crystal growth and structural'
                ' refinements of the Y2SiO5, Y2Si2O7 and LaBSiO5 single'
                ' crystals', 'Crystal Research and Technology 34 (1999)'
                ' 1175', 1999, '10.1002/(SICI)1521-4079(199911)34:9<1175::'
                'AID-CRAT1175>3.0.CO;2-2' )
    for lbl, _, ( b, db ), printed in leonyuk:
        compare.export_literature(
            f'leonyuk1999_yso_{lbl.lower()}', lref, f'Equivalent isotropic'
            f' Debye-Waller factor Beq of site {lbl} of Cr-doped Y2SiO5 (X2'
            ' form) at room temperature, from single crystal X-ray'
            ' diffraction (MoKa, absorption corrected, R = 4.77%), Table 5'
            ' of the publication, which prints the column without its'
            f' leading decimal point: {printed} for {b:g} +- {db:g} Aa^2.',
            'debye_waller_b', [ { 'temperatures_K' : [ 293 ],
                                  'b_AA2' : [ b ], 'b_err_AA2' : [ db ] } ] )
    T = list( range( 473, 1174, 50 ) )
    compare.export_literature(
        'sun2009_yso', ref( [ 'Z.Sun', 'M.Li', 'Y.Zhou' ], 'Thermal'
                            ' properties of single-phase Y2SiO5', 'Journal'
                            ' of the European Ceramic Society 29 (2009) 551',
                            2009, '10.1016/j.jeurceramsoc.2008.07.026' ),
        'Heat capacity Cp of Y2SiO5 per mol of Y2SiO5 from 473 to 1173 K,'
        ' from their fit (Eq. 4, Cp = 177.48 + 29.68e-3 T - 59.2e5 T^-2'
        ' J/(K mol)) to laser flash measurements against graphite on a'
        ' sintered polycrystal (98% dense, 3 mol% LiYO2 added), whose'
        ' points are only in a figure. Values of a fit, so shown as'
        ' calculated.', 'heat_capacity',
        [ { 'temperatures_K' : T,
            'cp_J_per_K_mol' : [ round( float( sun_cp( t ) ), 2 )
                                 for t in T ] } ], calculated = True )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
    for e, v in d['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] ) )

def dcutoff():
    # Printed: dcutoff chosen by NCrystal and number of hkl families of the
    # files of results/ and output/, against dcutoff=0.3 (embedded in the
    # file of NCrystal 4.4.6), and the Bragg cross sections of the two.
    wl = np.array( [ 0.3, 0.4, 0.5, 0.6, 0.8, 1.0 ] )
    for d in ( 'results', 'output' ):
        f = matutils.subdir( d ) / fn
        xs = {}
        for cfg in ( '', ';dcutoff=0.3' ):
            hkl = list( NC.createInfo( f'{f}{cfg}' ).hklObjects() )
            xs[cfg] = NC.createScatter( f'{f}{cfg};comp=bragg' ).xsect(
                wl = wl )
            print( f'{d}/{fn}{cfg or " (dcutoff of NCrystal)"}: smallest d'
                   f' {min( h.d for h in hkl ):.3f} Aa, {len( hkl )} hkl'
                   ' families' )
        print( f'{d}/{fn}: Bragg with the dcutoff of NCrystal against'
               ' dcutoff=0.3 at', ', '.join(
                   f'{w:g} {100 * ( x / y - 1 ):+.1f}%' for w, x, y in zip(
                       wl, xs[''], xs[';dcutoff=0.3'], strict = True ) ),
               'Aa' )

def acoustic():
    # Printed: the lowest branch of the phonondb force constants at small
    # wave vectors q (1/Aa, without 2pi) along b* and in 300 random
    # directions (number with an imaginary branch).
    import phonopy
    ph = phonopy.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-3520_phonopy_params.yaml.xz',
                       log_level = 0 )
    prim, uc = ph.primitive.cell, ph.unitcell.cell
    def lowest( qc ):
        ph.run_qpoints( np.atleast_2d( qc ) @ prim.T )
        return ph.qpoints.frequencies[:, 0]
    bs = np.linalg.inv( uc ).T[1]
    bs /= np.linalg.norm( bs )
    qs = ( 0.002, 0.005, 0.01, 0.015, 0.02, 0.03 )
    print( 'phonondb: supercell', ph.supercell_matrix.tolist(), 'with',
           len( ph.supercell ), 'atoms, Born charges:', ph.nac_params
           is not None, '. Lowest branch along b* at |q|', ', '.join(
               f'{q} {f:.3f}' for q, f in zip(
                   qs, lowest( np.outer( qs, bs ) ), strict = True ) ),
           'THz' )
    d = compare.random_directions( 300 )
    print( 'phonondb: directions (of 300) with an imaginary branch at |q|',
           ', '.join( f'{q} {int( ( lowest( q * d ) < 0 ).sum() )}'
                      for q in qs ) )

def soft_modes():
    # Printed, for the proposed file: the parts of the msd at 293.15K from
    # below the first point of the curves (E^2 law), 3 and 4 meV, its Debye
    # temperature at 0K against that of the T^3 term of Serrano et al.
    # (beta = 306 nJ/(g K^4), 0.38 to 2.4K, their p. 4), and an estimate of
    # the effect of too much VDOS at low energy: all curves scaled below 4
    # or 6 meV by the factor that gives the measured Cp at 5K (renormalised),
    # with the change of the msd at 293.15K and Cv/Cp - 1.
    from scipy.optimize import brentq
    f = matutils.subdir( 'output' ) / fn
    curves = { e : compare.full_vdos( f, e ) for e in elements }
    def msd( E, g, emax = np.inf ):
        # Relative msd at 293.15K (E > 0, linear g, fine grid).
        Ef = np.linspace( E[1], E[-1], 100000 )
        x = Ef / ( 2 * compare.KB * 293.15 )
        w = np.interp( Ef, E, g ) * ( Ef < emax ) / Ef / np.tanh( x )
        return np.trapezoid( w, Ef )
    info = NC.createInfo( str( f ) )
    e0 = info.dyninfos[0].vdosOrigEgrid()[0]
    for e in elements:
        m = msd( *curves[e] )
        print( f'{e}: part of the msd at 293.15K below', ', '.join(
            f'{1e3 * x:g} meV {msd( *curves[e], x ) / m:.3f}'
            for x in ( e0, 0.003, 0.004 ) ) )
    th = compare.debye_from_t3( 306e-9 * molar_mass, 8 )
    E = np.union1d( np.union1d( curves['Y'][0], curves['Si'][0] ),
                    curves['O'][0] )
    g = sum( fractions[e] * np.interp( E, *curves[e] ) for e in elements )
    print( f'Debye temperature at 0K: file {compare.theta0( E, g ):.0f}K,'
           f' T^3 term of Serrano et al. {th:.0f}K. VDOS of the file at 1 meV'
           f' {np.interp( 1e-3, E, g ) / ( 3e-6 / ( compare.KB * th )**3 ):.2f}'
           ' times that of the T^3 term' )
    Ts, cps = serrano()
    o = np.argsort( Ts )
    meas = lambda t: np.interp( t, Ts[o], cps[o] ) # noqa: E731
    def scaled( s, ec ):
        out = {}
        for e, ( en, g ) in curves.items():
            g2 = np.where( en < ec, s * g, g )
            out[e] = ( en, g2 / np.trapezoid( g2, en ) )
        return out
    def ratio( cs, t ):
        return 8 * sum( fractions[e] * compare.cv( *cs[e], t )
                        for e in elements ) / meas( t ) - 1
    print( 'proposed file: Cv/Cp(Serrano)-1 at', ', '.join(
        f'{t}K {ratio( curves, t ):+.3f}' for t in ( 2, 5, 10, 20 ) ) )
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    print( f'Materials Project mp-{mpid} (pheasy): Cv/Cp(Serrano)-1 at',
           ', '.join( f'{t}K {8 * compare.cv( Em, gm, t ) / meas( t ) - 1:+.3f}'
                      for t in ( 5, 10, 20 ) ) )
    for ec in ( 0.004, 0.006 ):
        s = brentq( lambda s, ec = ec: ratio( scaled( s, ec ), 5 ), 0.05, 1 )
        cs = scaled( s, ec )
        dm = { e : 100 * ( msd( *cs[e] ) / msd( *curves[e] ) - 1 )
               for e in elements }
        print( f'curves scaled by {s:.3f} below {1e3 * ec:g} meV: msd at'
               ' 293.15K', ', '.join( f'{e} {v:+.1f}%'
                                      for e, v in dm.items() ),
               '. Cv/Cp(Serrano)-1 at', ', '.join(
                   f'{t}K {ratio( cs, t ):+.3f}'
                   for t in ( 2, 5, 10, 20, 44 ) ) )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd( plt )
    plot_cp( plt )
    plot_xs( plt )
    datalib()
    summary()
    dcutoff()
    acoustic()
    soft_modes()

if __name__ == '__main__':
    main()
