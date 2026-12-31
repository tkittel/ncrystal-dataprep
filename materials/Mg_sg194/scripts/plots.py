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
# the VDOS curve against the phonons of the Materials Project, msd against
# measured Debye-Waller factors, heat capacity against NIST-JANAF, total
# cross sections against EXFOR, and the effect of anisotropic displacements
# of the shapes found. Also the files for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots

el = 'Mg'
mpid = 153
janaf_table = 'Mg-002'
tmelt = 923
# C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. Ref. Data 22
# (1993) 1, Table 3-1: electronic heat capacity coefficient adopted (1.265
# mJ/(K^2 mol)) and the range of the studies listed (1.224 to 1.360).
gamma = 1.265e-3
gamma_range = ( 1.224e-3, 1.360e-3 )
alcock = '10.1063/1.555935'
# Measured Debye-Waller factors B (Aa^2) at T (K): P. D. Pathak and R. J.
# Desai, phys. stat. sol. (a) 64 (1981) 741, Table 2 (X-ray, B along a and
# c and their mean (2 B_a + B_c)/3, accuracy stated as 1 to 2%, checked
# against the page), and N. Gopi Krishna and D. B. Sirdeshmukh, Acta Cryst.
# A54 (1998) 513, Table 1 (recommended values at 295(3) K: B_a 1.34, B_c
# 1.58, mean 1.42, no uncertainties).
pathak_T = [ 300, 400, 500, 600, 700, 800, 900 ]
pathak_Ba = [ 1.278, 1.769, 2.379, 3.122, 3.905, 4.832, 5.949 ]
pathak_Bc = [ 1.278, 1.782, 2.396, 3.137, 3.939, 4.895, 6.113 ]
pathak_B = [ 1.278, 1.773, 2.385, 3.127, 3.916, 4.853, 6.004 ]
pathak = ( pathak_T[0], pathak_B[0] )
krishna = { 'T' : 295, 'Ba' : 1.34, 'Bc' : 1.58, 'B' : 1.42 }
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Mg:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the model spectrum of Young and
# Koppel 1964.
sears = ( 24.305, 6.49, 311, 3.723, 0.475 )
exfor_sets = ( ( '11145004', 'Rainwater et al. 1948' ),
               ( '21660014', 'Koester and Knopf 1979' ),
               ( '11026008', 'Rayburn and Wollan 1965' ),
               ( '10500008', 'Singh et al. 1974' ) )
exfor_cold = '11782003'

def data_file():
    return matutils.subdir( 'results' ) / fn

def kept():
    return compare.old( 'Landolt-Boernstein, kept' )

def sears_b( T ):
    # Model B (Aa^2) of Sears and Shelley (eqs. 14 and 15), above 0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu )

def mp():
    d = json.loads( ( matutils.subdir( 'output' ) / 'phonons_mp.json'
                      ).read_text() )
    E, g = np.loadtxt( matutils.subdir( 'output' ) / 'vdos_mp.txt',
                       unpack = True )
    return d, E, g

def msd_at( f, T ):
    return NC.createInfo( f'{f};temp={T}K' ).atominfos[0].msd

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'Mg_sg194.ncmat (a=3.20927, c=5.21033)', new, '-' ),
               ( 'COD 9012001 (Straumanis 1949, 25C)',
                 cif( 'cod_9012001.cif' ), ':' ),
               ( 'mp-153 (DFT, a=3.172, c=5.141)', cif( 'mp-153.cif' ),
                 '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        xs = m.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| to the '
               f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} '
               '(0.5-7Aa)' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Mg at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    _, Em, gm = mp()
    curves = ( ( kept(), compare.full_vdos( data_file() ) ),
               ( compare.candidate( f'Materials Project mp-{mpid} (DFT, '
                                    'phonopy)' ), ( Em, gm ) ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.2f} meV, Cv at 100, 200,'
               ' 298.15K [J/(K mol)]: ' + ', '.join(
                   f'{compare.cv( E, g, t ):.2f}' for t in ( 100, 200,
                                                           298.15 ) ) )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    d, _, _ = mp()
    T = np.linspace( 5, tmelt, 80 )
    b = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, [ msd_at( data_file(), t ) for t in T ], label = kept(),
             **compare.style( kept() ) )
    ts = np.linspace( 100, tmelt, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Young and Koppel '
             '1964)' )
    tm = [ float( t ) for t in d['temperatures'] ]
    ax.plot( tm, [ v['msd'] for v in d['temperatures'].values() ], 's',
             ms = 4, mfc = 'none', color = 'C2',
             label = f'Materials Project mp-{mpid} (phonopy)' )
    Bp = np.asarray( pathak_B )
    ax.errorbar( pathak_T, Bp / b, 0.02 * Bp / b, fmt = 'o', ms = 4,
                 color = 'k', capsize = 3, label = compare.measured(
                     'Pathak and Desai 1981, (2 B_a + B_c)/3' ) )
    for v, mk, w in ( ( pathak_Ba, '<', 'a' ), ( pathak_Bc, '^', 'c' ) ):
        ax.plot( pathak_T, np.asarray( v ) / b, mk, ms = 3, color = 'k',
                 mfc = 'none', label = compare.measured(
                     f'Pathak and Desai 1981, along {w}' ) )
    ax.plot( [ krishna['T'] ], [ krishna['B'] / b ], 'D', ms = 4,
             color = 'k', mfc = 'none', label = compare.measured(
                 'recommended by Gopi Krishna and Sirdeshmukh 1998' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, tmelt )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for t, bm, src in ( ( pathak[0], pathak[1], 'Pathak and Desai' ),
                        ( krishna['T'], krishna['B'], 'Gopi Krishna and '
                          'Sirdeshmukh' ) ):
        bf = b * msd_at( data_file(), t )
        print( f'B at {t}K: file {bf:.4f}, {src} {bm}, file/measured-1 '
               f'{bf / bm - 1:+.1%}, Sears and Shelley {sears_b( t ):.4f}'
               f' Aa^2' )
    print( 'B of the file over Pathak and Desai (mean, along a, along c) at',
           ', '.join( f'{t}K {b * msd_at( data_file(), t ) / x:.3f} '
                      f'{b * msd_at( data_file(), t ) / y:.3f} '
                      f'{b * msd_at( data_file(), t ) / z:.3f}'
                      for t, x, y, z in zip( pathak_T, pathak_B, pathak_Ba,
                                             pathak_Bc, strict = True ) ) )
    for t, v in d['temperatures'].items():
        print( f'mp-{mpid} at {t}K: msd {v["msd"]:.5f}, U_plane '
               f'{v["U_plane"]:.5f}, U_c {v["U_c"]:.5f} Aa^2, anisotropy '
               f'{v["anisotropy"]:.3f}; file msd '
               f'{msd_at( data_file(), float( t ) ):.5f} Aa^2' )
    print( f'mp-{mpid}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz), cell '
           f'a={d["a"]:.4f} c={d["c"]:.4f} Aa' )

def plot_cv():
    _, dev = compare.plot_cv( ( ( 'Mg_sg194.ncmat', data_file() ), ),
                              janaf_table, tmelt )
    T, cp, S = compare.janaf( janaf_table )
    E, g = compare.full_vdos( data_file() )
    for t, c, s, x in zip( T, cp, S, dev['Mg_sg194.ncmat'], strict = True ):
        if t in ( 100, 200, 298.15, 400, 600 ):
            print( f'T={t:g}K: Cv/Cp(JANAF)-1 {x:+.3f}, Cv/(Cp-gamma T)-1 '
                   f'{compare.cv( E, g, t ) / ( c - gamma * t ) - 1:+.3f}, '
                   f'S/(S(JANAF)-gamma T)-1 '
                   f'{compare.entropy( E, g, t ) / ( s - gamma * t ) - 1:+.3f}'
                   )

def uij_effect():
    # Bragg and total cross sections at 293.15K with the uij shapes found,
    # against the isotropic file (NCrystal scales the shape to the msd).
    d, _, _ = mp()
    v = d['temperatures']['293.15']
    shapes = ( ( 'Gopi Krishna and Sirdeshmukh 1998 (B_c/B_a '
                 f'{krishna["Bc"] / krishna["Ba"]:.3f})', krishna['Ba'],
                 krishna['Bc'] ),
               ( f'mp-{mpid} (U_c/U_plane {v["U_c"] / v["U_plane"]:.3f})',
                 v['U_plane'], v['U_c'] ) )
    wl = np.linspace( 0.5, 7.0, 2601 )
    base = NC.load( f'{data_file()};temp=293.15K' )
    ref_b = base.scatter.xsect( wl = wl ) - NC.load(
        f'{data_file()};temp=293.15K;bragg=0' ).scatter.xsect( wl = wl )
    ref_t = compare.total_xs( base, wl )
    for lbl, u11, u33 in shapes:
        c = NC.NCMATComposer( str( data_file() ) )
        c.set_atomsites( [ ( el, 1 / 3, 2 / 3, 1 / 4,
                             [ u11, u11, u33, u11 / 2, 0.0, 0.0 ] ) ] )
        txt = c.create_ncmat()
        m = NC.directMultiCreate( txt, 'temp=293.15K' )
        bragg = m.scatter.xsect( wl = wl ) - NC.directMultiCreate(
            txt, 'temp=293.15K;bragg=0' ).scatter.xsect( wl = wl )
        tot = compare.total_xs( m, wl )
        print( f'uij of {lbl}: Bragg cross section mean |difference| '
               f'{np.abs( bragg - ref_b ).mean() / ref_b.mean():.2%}, total'
               f' max {np.abs( tot / ref_t - 1 ).max():.2%} (0.5-7Aa, '
               '293.15K)' )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    Em = np.geomspace( 1e-3, 70, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'Mg_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs, _ = compare.exfor( s )
        sel = E < 70
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0.02, 0.1 ), ( 0.1, 1 ), ( 1, 10 ), ( 10, 70 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def plot_xs_cold( plt ):
    # Palevsky 1955 below the Bragg cut-off, at its three temperatures.
    E, xs, cols = compare.exfor( exfor_cold )
    T = np.asarray( cols['TEMP'] )
    Em = np.geomspace( 3e-4, 3e-3, 300 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for i, t in enumerate( sorted( set( T ) ) ):
        m = NC.load( f'{data_file()};temp={t}K' )
        mod = m.scatter.xsect( ekin = Em ) + m.absorption.xsect( ekin = Em )
        k = t == T
        ax.plot( Em, mod, color = f'C{i}', lw = 1,
                 label = f'Mg_sg194.ncmat, {t:g}K' )
        ax.plot( E[k], xs[k], 'o', ms = 3, color = f'C{i}',
                 label = f'Palevsky 1955, {t:g}K' )
        r = xs[k] / ( m.scatter.xsect( ekin = E[k] )
                      + m.absorption.xsect( ekin = E[k] ) )
        print( f'Palevsky {t:g}K: data/file {r.min():.3f} to {r.max():.3f},'
               f' median {np.median( r ):.3f} ({k.sum()} points)' )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_cold.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth '
             'Edition, table Mg-002 (magnesium, crystal)', 'Journal of '
             'Physical and Chemical Reference Data, Monograph 9 (1998)', 1998,
             '10.18434/T42S31' )

validation = """
# Validation of Mg_sg194.ncmat against measured total cross sections and
# Debye-Waller factors, and evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Koester and Knopf 1979 measured 3.421(40) and 3.417(40) barn at \
1.26 and 5.19 eV, within 0.3% of Mg_sg194.ncmat. Rainwater et al. 1948 \
agree within 1% from 0.1 to 10 eV (median) and are 5% below from 0.02 to \
0.1 eV, Rayburn and Wollan 1965 are 2.3% below at 1.44 eV. Singh et al. 1974 \
(shown on request) are 5 to 8% above at 4 to 14 eV, above all others."
xmin = 1e-3
xmax = 70

[[plot.data]]
exfor = "21660014"

[[plot.data]]
exfor = "11145004"

[[plot.data]]
exfor = "11026008"

[[plot.data]]
exfor = "10500008"
extra = true

[[plot]]
kind = "total_xs"
title = "below the Bragg cut-off"
cfg = ["temp=298K"]
extra_cfg = ["temp=101K", "temp=781K"]
comment = "Below the last Bragg edge (2.65 meV) only absorption and \
inelastic scattering remain, so the cross section there tests the phonon \
spectrum. Palevsky 1955 (shown at 298 K, and on request at 101 and 781 K): \
at 298 K within 3% of Mg_sg194.ncmat but for the first point (+11%), at \
101 K 4 to 20% above, at 781 K 4 to 12% above. The capture cross section \
of Mg in NCrystal (0.063 barn at 25.3 meV) is 5% below the value recommended \
by Mughabghab 2006 (0.0666(11) barn), which explains part of the excess at \
101 K."
xmin = 3e-4
xmax = 3e-3

[[plot.data]]
exfor = "11782003"
extra_temperatures = [101, 781]

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "NIST-JANAF from 100 K, less the electronic part (Alcock et al. \
1993). Mg_sg194.ncmat is 0.7% above it at 100 K, 2.0% below at 200 K and \
3.8% below at 298 K: towards room temperature Cp exceeds the harmonic Cv by \
thermal expansion and anharmonicity."
xmin = 20
xmax = 600

[[plot.data]]
literature = "janaf_mg002_mg"
gamma = [1.224e-3, 1.360e-3]
gamma_reference = "10.1063/1.555935"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "NIST-JANAF, less the electronic part (Alcock et al. 1993). \
Mg_sg194.ncmat, from phonons at 290 K, is 2.0% above it at 100 K and within \
0.6% at 200 and 298 K."
xmin = 20
xmax = 600

[[plot.data]]
literature = "janaf_mg002_mg_entropy"
gamma = [1.224e-3, 1.360e-3]
gamma_reference = "10.1063/1.555935"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "X-ray Debye-Waller factors. Pathak and Desai 1981 give B = 1.278 \
Aa^2 at 300 K, equal along a and c, 2% above Mg_sg194.ncmat. Gopi Krishna \
and Sirdeshmukh 1998 recommend B = 1.42 Aa^2 at 295 K (1.34 along a, 1.58 \
along c), 15% above. The heat capacity at 100 K leaves little room for a \
softer phonon spectrum. On heating, B/T of Pathak and Desai rises by 57% \
from 300 to 900 K (B along c 3% above B along a at 900 K), while a harmonic \
crystal keeps it nearly constant. Mg_sg194.ncmat uses the phonons of 290 K \
and the cell of room temperature at all temperatures, so it can not follow \
this softening and expansion: its B is 7% below theirs at 400 K, 22% at 600 \
K and 39% at 900 K."
xmin = 5
xmax = 923

[[plot.data]]
literature = "pathak1981_mg"
element = "Mg"

[[plot.data]]
literature = "gopikrishna1998_mg"
element = "Mg"
"""

def datalib():
    compare.export_validation( fn, validation )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 900 )
    for ident, q, k, v, what in (
            ( 'janaf_mg002_mg', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_mg002_mg_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of crystalline magnesium from 100 to 900'
            ' K, from table Mg-002 of NIST-JANAF. An evaluation of '
            'calorimetry, so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )
    compare.export_literature(
        'pathak1981_mg', ref( [ 'P.D.Pathak', 'R.J.Desai' ], 'Thermal '
                              'properties of some H.C.P. metals. II. '
                              'Debye-Waller factors of zinc, cadmium and '
                              'magnesium', 'physica status solidi (a) 64 '
                              '(1981) 741-745', 1981,
                              '10.1002/pssa.2210640240' ),
        'Debye-Waller factor B of magnesium from 300 to 900 K, measured by'
        ' X-ray diffraction (300 and 600 reflexions), the mean (2 B_a +'
        ' B_c)/3 of Table 2 of the publication. B along a and along c are'
        ' equal at 300 K, and B along c is 3% larger at 900 K. The'
        ' uncertainty is 2%, the upper end of the accuracy stated there (1'
        ' to 2%).', 'debye_waller_b',
        [ { 'temperatures_K' : pathak_T, 'b_AA2' : pathak_B,
            'b_err_AA2' : [ round( 0.02 * x, 3 ) for x in pathak_B ] } ] )
    compare.export_literature(
        'gopikrishna1998_mg', ref( [ 'N.Gopi Krishna', 'D.B.Sirdeshmukh' ],
                                   'Compilation of temperature factors of '
                                   'hexagonal close packed elements',
                                   'Acta Crystallographica A54 (1998) '
                                   '513-514', 1998,
                                   '10.1107/S0108767398004176' ),
        'Debye-Waller factor B of magnesium at room temperature (295(3) K),'
        ' the mean (2 B_a + B_c)/3 of the values recommended in Table 1 of '
        'the publication (B_a 1.34, B_c 1.58 Aa^2, corrected for thermal '
        'diffuse scattering) from X-ray diffraction studies. No uncertainty '
        'is given.', 'debye_waller_b',
        [ { 'temperatures_K' : [ krishna['T'] ],
            'b_AA2' : [ krishna['B'] ] } ] )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    E, g = compare.full_vdos( f )
    print( f'Mg_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
           f'293.15K {info.atominfos[0].msd:.5f} Aa^2, mean phonon energy '
           f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_cv()
    uij_effect()
    plot_xs_exfor( plt )
    plot_xs_cold( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
