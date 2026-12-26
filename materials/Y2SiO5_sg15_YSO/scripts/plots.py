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
# with and without uij, Si-O and Y-O distances, VDOS curves (of the file, of
# phonondb and of the Materials Project), msd, heat capacity against the
# measured fit of Sun et al. 2009, and total cross sections of the old and
# new file. Also a check of the uij orientation with independent
# structure factors, and the files for ncrystal-datalib: validation plots,
# data from publications and the data file of the phonondb candidate.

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
# Fit to the measured Cp of Sun et al. 2009 (Eq. 4, J/(K mol Y2SiO5)), and
# the range of the measurements (K, the points are at about 470 to 1170K).
sun_fit = ( 177.48, 29.68e-3, -59.2e5 )
sun_range = ( 473, 1173 )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic), kept' )
ALT1 = compare.candidate( 'phonondb (PBEsol, later version)' )

# N. I. Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175, Tables 4 and
# 5: Cr:Y2SiO5 at room temperature (single crystal X-ray, B2/b, R=4.77%).
# Cell and positions in B 1 1 2/b, converted to C 1 2/c 1 by (x, 1/2-z, y)
# (a, -c, b and an origin shift), with y=0.03458 for Y1 (printed 0.3458,
# which does not give the distances of their Table 6), and Beq (Aa^2, the
# leading decimal points are missing in the table: 39 is 0.39).
leonyuk_cell = { 'a' : 14.371, 'b' : 6.710, 'c' : 10.388, 'alpha' : 90,
                 'beta' : 122.17, 'gamma' : 90 }
leonyuk = ( ( 'Y1', ( .46301, .03458, .7449 ), ( 0.39, 0.01 ) ),
            ( 'Y2', ( .35843, .16502, .3772 ), ( 0.42, 0.02 ) ),
            ( 'Si', ( .3185, .1925, .9102 ), ( 0.38, 0.05 ) ),
            ( 'O1', ( .4826, .1031, .4032 ), ( 0.36, 0.13 ) ),
            ( 'O2', ( .3806, .1801, .7150 ), ( 0.7, 0.2 ) ),
            ( 'O3', ( .2040, .1751, .8538 ), ( 0.6, 0.1 ) ),
            ( 'O4', ( .2996, .0636, .0662 ), ( 0.7, 0.1 ) ),
            ( 'O5', ( .0887, .1410, .4998 ), ( 0.8, 0.2 ) ) )
old_positions = ( ( 'Y', .036959, .255706, .467598 ),
                  ( 'Y', .1426405, .3819525, .837488 ),
                  ( 'Si', .181775, .090107, .305678 ),
                  ( 'O', .016665, .406207, .895776 ),
                  ( 'O', .090702, .009143, .137565 ),
                  ( 'O', .120599, .283547, .324225 ),
                  ( 'O', .201181, .072992, .931958 ),
                  ( 'O', .202969, .351974, .676306 ) )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'candidate, VDOS of phonondb', matutils.subdir( 'output' )
               / produce.fn_phonondb ) )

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
                       for lbl, ( x, y, z ), _ in leonyuk ] )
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
             ( 'old file, mp-3520 (earlier PBE relaxation)',
               load( inp / fn, ';comp=bragg' ), '-' ),
             ( 'COD 1542007 (Maksimov et al. 1970)',
               cif( 'cod_1542007.cif' ), ':' ),
             ( 'cell of COD 1542007, positions of the old file',
               variant( old_positions, uij = False ), '--' ),
             ( 'COD 1001838 (Michel et al. 1967)',
               cif( 'cod_1001838.cif' ), ':' ),
             ( 'mp-3520 (current relaxation)', cif( 'mp-3520.cif' ), '--' ),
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
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'current version)' )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, lw = 1, label = 'file' )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, lw = 1, label = 'phonondb' )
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
        bs = [ b for lbl, _, b in leonyuk if lbl.rstrip( '12345' ) == e ]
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

def plot_cp( plt ):
    # Cv of the VDOS curves of the file and of phonondb against the fit to
    # the measured Cp of Sun et al. 2009, per mol of Y2SiO5.
    T = np.linspace( 5, 1300, 260 )
    Tm = np.linspace( *sun_range, 81 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    dyn = ( ( OLD, matutils.subdir( 'results' ) / fn ),
            ( ALT1, matutils.subdir( 'output' ) / produce.fn_phonondb ) )
    for ( lbl, f ), st in zip( dyn, compare.styles( [ lb for lb, _ in dyn ] ),
                               strict = True ):
        axs[0].plot( T, 8 * compare.cv_file( f, T ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( Tm, 8 * compare.cv_file( f, Tm ) / sun_cp( Tm ) - 1,
                     **st )
        print( f'{lbl}: Cv [J/(K mol Y2SiO5)] and Cv/Cp(Sun fit)-1 at ' +
               ', '.join( f'{t}K {8 * c:.1f} {8 * c / sun_cp( t ) - 1:+.3f}'
                          for t in ( 473, 673, 873, 1073 )
                          for c in compare.cv_file( f, [ t ] ) ) )
    axs[0].plot( Tm, sun_cp( Tm ), 'k-', lw = 1, label = compare.measured(
        'Cp, Sun 2009 (fit to laser-flash data, Eq. 4)' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol Y2SiO5)]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(Sun fit) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, T[-1] )
    plots.save( fig, 'heatcapacity.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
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
# Validation of Y2SiO5_sg15_YSO.ncmat against measured displacements and
# heat capacities. No measured neutron cross sections of Y2SiO5 were
# found.

[[datafile]]
file = "Y2SiO5_sg15_YSO_phonondb.ncmat"
label = "VDOS of phonondb"
reason = "The VDOS curves of the later PBEsol calculation of phonondb \
(mp-3520) instead of those of an earlier PBE calculation with a 4.4% larger \
cell: mean squared displacements at 293 K 11% (Y), 0% (Si) and 10% (O) above \
those of the X-ray refinement of Leonyuk et al. 1999 (Y2SiO5_sg15_YSO.ncmat: \
37, 24 and 34% above). Heat capacities above 470 K within 0.5% of those of \
Y2SiO5_sg15_YSO.ncmat. Not proposed: the measured displacements are from one \
X-ray study of a Cr-doped crystal with strong absorption, and no measured \
heat capacity below 470 K tests the curves."
extra = true

[[plot]]
kind = "msd"
title = "mean squared displacements of Y and Si"
cfg = [""]
comment = "Beq of the sites of Cr-doped Y2SiO5 at room temperature from \
single crystal X-ray diffraction (Leonyuk et al. 1999). Y2SiO5_sg15_YSO.ncmat \
is 37% above for Y (0.0070 against 0.0051 Aa^2, mean of the two sites) and \
24% for Si (0.0060 against 0.0048(6) Aa^2). The VDOS of phonondb (on request) \
is 11% above and on the measured value."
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
from single crystal X-ray diffraction (Leonyuk et al. 1999). Their mean, \
0.0080 Aa^2, is 34% below the msd of Y2SiO5_sg15_YSO.ncmat (0.0107 Aa^2) and \
10% below that of the VDOS of phonondb (on request)."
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
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The fit of Sun et al. 2009 to laser flash measurements on a \
sintered polycrystal from 473 to 1173 K. Cv of the VDOS curves is 4% above it \
at 473 K, where Cp must exceed Cv, so the low end of the fit is doubtful, \
within 0.1% at 673 K and 3 and 5% below at 873 and 1073 K (Cp - Cv and \
anharmonicity). The VDOS of phonondb (on request) is within 0.5% of these \
curves above 470 K: the measurement can not decide between them."
xmin = 300
xmax = 1200

[[plot.data]]
literature = "sun2009_yso"
divide_by = 8
gamma = [0, 0]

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
    compare.export_datafile( produce.fn_phonondb )
    lref = ref( [ 'N.I.Leonyuk', 'E.L.Belokoneva', 'G.Bocelli', 'L.Righi',
                  'E.V.Shvanskii', 'R.V.Henrykhson', 'N.V.Kulman',
                  'D.E.Kozhbakhteeva' ], 'Crystal growth and structural'
                ' refinements of the Y2SiO5, Y2Si2O7 and LaBSiO5 single'
                ' crystals', 'Crystal Research and Technology 34 (1999)'
                ' 1175', 1999, '10.1002/(SICI)1521-4079(199911)34:9<1175::'
                'AID-CRAT1175>3.0.CO;2-2' )
    for lbl, _, ( b, db ) in leonyuk:
        compare.export_literature(
            f'leonyuk1999_yso_{lbl.lower()}', lref, f'Equivalent isotropic'
            f' Debye-Waller factor Beq of site {lbl} of Cr-doped Y2SiO5 (X2'
            ' form) at room temperature, from single crystal X-ray'
            ' diffraction (MoKa, absorption corrected, R = 4.77%), Table 5'
            ' of the publication, where the leading decimal points of the'
            f' column are missing ({round( 100 * b ):d} for {b:g}).',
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

if __name__ == '__main__':
    main()
