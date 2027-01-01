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
# with and without uij, VDOS curves (of the file of NCrystal 4.4.6 and of
# phonondb, proposed), msd against the measured displacements, heat
# capacity against Nikitov et al. 2024 (read off their figures) and Sagi
# and Hayun 2016, heat capacity and entropy against Konings et al. 1998 and
# Sato and Taira 2021, and total cross sections of the file of NCrystal
# 4.4.6, that of results/ and the proposed one. Also a check of the uij
# orientation with independent structure factors, and the files for
# ncrystal-datalib, for the proposed file as the data file: validation
# plots, the displacements of Dobrzycki et al. 2004 and the heat
# capacities and entropy.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from phonons import a
from produce import fn, site_list

from ncdataprep import compare, matutils, plots

elements = ( 'Y', 'Al', 'O' )
fractions = { 'Y' : 3 / 20, 'Al' : 5 / 20, 'O' : 12 / 20 }
# Ueq (Aa^2) at 293K of Dobrzycki et al. 2004 (COD 4312142, 4312143), per
# element (Al: 2 on 16a, 3 on 24d):
measured = { 'COD 4312142' : { 'Y' : 0.00365, 'Al' : ( 2 * 0.0030 + 3 * 0.0011 )
                               / 5, 'O' : 0.0036 },
             'COD 4312143' : { 'Y' : 0.00514, 'Al' : ( 2 * 0.0042 + 3 * 0.0023 )
                               / 5, 'O' : 0.0048 } }

def nakatsuka():
    # U = Beq/(8 pi^2) (Aa^2) at 296K per element of Nakatsuka et al. 1999
    # (Table 2, x = 0, no uncertainties printed), Al averaged over its sites
    # by multiplicity (Al1 on 16a 2, Al2 on 24d 3), and per site.
    f = matutils.subdir( 'input' ) / 'nakatsuka1999_table2.csv'
    rows = csv.DictReader( line for line in f.read_text().splitlines()
                           if not line.startswith( '#' ) )
    u = { r['site'] : float( r['Beq (A^2)'] ) / ( 8 * np.pi**2 )
          for r in rows }
    return { 'Y' : u['Y'], 'Al' : ( 2 * u['Al1'] + 3 * u['Al2'] ) / 5,
             'O' : u['O'] }, u

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
PROP = compare.proposed( 'phonondb mp-3050 (PBEsol)' )

def files():
    # The file of NCrystal 4.4.6, that of results/ (uij added, its VDOS
    # curves) and the proposed one (VDOS of phonondb).
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'results/ (uij added, VDOS of NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (VDOS of phonondb)',
               matutils.subdir( 'output' ) / fn ) )

def vdos_files():
    # The VDOS candidates, with the structure and uij of results/.
    f = files()
    return ( ( OLD, f[1][1] ), ( PROP, f[2][1] ) )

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

def without_uij():
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 230 )
    c.set_atomsites( site_list( with_uij = False ) )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'results/ (uij added)', new, '-' ),
                ( 'NCrystal 4.4.6', load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 2003066 (Nakatsuka et al. 1999)',
                  cif( 'cod_2003066.cif' ), ':' ),
                ( 'COD 4312142 (Dobrzycki et al. 2004, a=11.990)',
                  cif( 'cod_4312142.cif' ), '--' ),
                ( 'COD 4312143 (Dobrzycki et al. 2004, a=12.0003)',
                  cif( 'cod_4312143.cif' ), '--' ),
                ( 'COD 1529037 (Yoder and Keith 1950)',
                  cif( 'cod_1529037.cif' ), '-.' ),
                ( 'mp-3050 (DFT)', cif( 'mp-3050.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[2][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != 2:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to COD '
                   f'2003066 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Y3Al5O12 at 293.15 K, structures compared '
                      '(dynamics of the file of results/)' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 2003066 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    xs = without_uij().scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'results/ (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'Y3Al5O12 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to results/ [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to the file'
           f' of results/ {np.abs( xs - ref ).mean() / ref.mean():.2%}'
           ' (0.5-7Aa)' )

def check_uij():
    # Structure factors of the file of results/ against an independent sum
    # over the listed sites and uij (operations of Ia-3d of spglib, hall
    # number 530), also with the off-diagonal uij of O negated (to show that
    # the check is sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, ( x, y, z ), u ) for el, x, y, z, u in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 530, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements )
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    so, sp = compare.styles( [ OLD, PROP ] )
    for ax, e in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, label = OLD, **so )
        ax.plot( 1e3 * E, ph[e] / 1e3, label = f'{PROP}, retrieved'
                 ' 2026-12-13', **sp )
        ax.set_title( e, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 115 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in vdos_files() }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        for ( lbl, d ), mk in zip( measured.items(), ( 'C2o', 'C3^' ),
                                   strict = True ):
            ax.plot( [ 293 ], [ d[e] ], mk, ms = 4, label = f'{lbl} (Ueq)' )
        ax.plot( [ 296 ], [ nakatsuka()[0][e] ], 'C4D', ms = 3,
                 label = 'Nakatsuka et al. 1999 (Beq/8pi^2)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    nk, ns = nakatsuka()
    print( 'Nakatsuka et al. 1999, U = Beq/(8 pi^2) at 296K: ' + ', '.join(
        f'{k} {v:.5f}' for k, v in ns.items() ) )
    for lbl, f in files()[::2] :
        m = msd_at( f, 296 )
        print( f'  {lbl} at 296K: ' + ', '.join(
            f'{e} {m[e]:.5f} ({m[e] / nk[e] - 1:+.1%})' for e in elements ) )
    for lbl, d in measured.items():
        print( f'  {lbl}: Al/O {d["Al"] / d["O"]:.2f}, Y/O'
               f' {d["Y"] / d["O"]:.2f}' )
    print( f'  Nakatsuka: Al/O {nk["Al"] / nk["O"]:.2f}, Y/O'
           f' {nk["Y"] / nk["O"]:.2f}' )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6, that of results/
    # and the proposed one, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ),
                                   strict = True ):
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

# Heat capacity of a single crystal of pure Y3Al5O12 measured by Nikitov et
# al. 2024 (relaxation calorimetry, PPMS), read off their figures (input/,
# see the headers of the files): C (J/(K mol Y3Al5O12)) of Fig. 3 (3 to 11
# K) and C/T^3 of Fig. 4 (12 to 67 K). They give no uncertainty. That of the
# digitisation is about 0.0002 J/(K mol) in Fig. 3 and 1% in Fig. 4.
NIKITOV = 'Nikitov et al. 2024'
SAGI = 'Sagi and Hayun 2016'
# Temperatures (K) of the comparisons in the README (points of the figures):
nikitov_at = ( 4.28, 6.45, 8.75, 10.74, 14.63, 19.84, 29.84, 40.52, 54.99,
               67.41 )
nikitov_ranges = ( ( 3, 6 ), ( 6, 12 ), ( 12, 20 ), ( 20, 30 ), ( 30, 45 ),
                   ( 45, 70 ) )

def read_points( name ):
    # The columns of a CSV file of input/ (after the comments and the line
    # of column names).
    lines = [ x for x in ( matutils.subdir( 'input' ) / name )
              .read_text().splitlines() if x and not x.startswith( '#' ) ]
    return np.array( [ [ float( v ) for v in x.split( ',' ) ]
                       for x in lines[1:] ] ).T

def nikitov():
    # T (K), C (J/(K mol Y3Al5O12)) and the uncertainty of the digitisation
    # of Nikitov et al. 2024: Fig. 3, then Fig. 4.
    t3, c3 = read_points( 'nikitov2024_fig3.csv' )
    t4, r4 = read_points( 'nikitov2024_fig4.csv' )
    c4 = 1e-4 * r4 * t4**3
    return ( np.concatenate( ( t3, t4 ) ), np.concatenate( ( c3, c4 ) ),
             np.concatenate( ( np.full_like( c3, 0.0002 ), 0.01 * c4 ) ) )

def sagi( n = 2, tmax = 1700 ):
    # Data set n of the ThermoML file of Sagi and Hayun 2016 (1: sample
    # noted "high temperature treatment", 2: "treated with oxygen"): T (K),
    # Cp and its expanded uncertainty (J/(K mol Y3Al5O12)), up to tmax.
    out = compare.thermoml( 'sagi2016', n )
    return out[:, out[0] <= tmax]

KONINGS = 'Konings et al. 1998'
SATO = 'Sato and Taira 2021'
M = 593.62 # g/mol, as in Eq. (7) of Sato et al. 2025
konings_ranges = ( ( 5, 12 ), ( 12, 20 ), ( 20, 30 ), ( 30, 45 ),
                   ( 45, 70 ), ( 70, 100 ), ( 100, 200 ), ( 200, 300 ) )
konings_at = ( 10, 20, 30, 50, 80, 100, 140, 200, 298.15 )

def konings():
    # T (K) and Cp (J/(K mol Y3Al5O12)) of all measured points of Konings et
    # al. 1998 (Table 1, runs 2 to 10), sorted by T.
    _, T, cp = read_points( 'konings1998_table1.csv' )
    o = np.argsort( T )
    return T[o], cp[o]

def konings_smoothed():
    # T (K), Cp and S (per mol of Y3Al5O12) of Table 3 of Konings et al.
    T, cp, S, _, _ = read_points( 'konings1998_table3.csv' )
    return T, cp, S

def sato():
    # T (K), Cp and its standard uncertainty (J/(K mol Y3Al5O12)) measured
    # by Sato and Taira 2021 (Table 3, exp column, u = 0.015 J/(g K)).
    rows = [ x for x in ( matutils.subdir( 'input' ) / 'sato2021_table3.csv' )
             .read_text().splitlines() if x and not x.startswith( '#' ) ]
    v = [ x.split( ',' ) for x in rows[1:] ]
    T = np.array( [ float( x[0] ) for x in v if x[1] != '-' ] )
    cp = M * np.array( [ float( x[1] ) for x in v if x[1] != '-' ] )
    return T, cp, np.full_like( cp, 0.015 * M )

def goncharov():
    # Elastic constants, bulk modulus B_H (Pa) and density (kg/m^3) of the
    # ceramic with 0.025 at.% Ce of Goncharov et al. 2021 (room temperature,
    # resonant ultrasound), from input/goncharov2021_tables2_3.csv.
    lines = [ x.split( ',' ) for x in ( matutils.subdir( 'input' )
                                         / 'goncharov2021_tables2_3.csv' )
              .read_text().splitlines() if x and not x.startswith( '#' ) ]
    v = { x[0] : float( x[1] ) for x in lines[1:] }
    return ( 1e9 * v['C11'], 1e9 * v['C12'], 1e9 * v['C44'] ), \
        1e9 * v['B_H'], 1e3 * v['rho']

def cp_minus_cv( T ):
    # Cp - Cv = T V beta^2 K (J/(K mol Y3Al5O12)), with beta = 3 alpha, the
    # linear expansion alpha of Sato et al. 2025 (Eq. (8), Table 6, 50 to
    # 700 K), the bulk modulus B_H of Goncharov et al. 2021 (room
    # temperature, adiabatic) at all temperatures and V of the cell of the
    # data file. Zero below 50 K (where it is below 0.01% of Cp).
    ( a0, a1, a2, a3, tmin, tmax ), = read_points( 'sato2025_table6.csv' ).T
    def alpha( t ):
        return 1e-6 * a0 + 1e-8 * a1 * t + 1e-11 * a2 * t**2 + 1e-14 * a3 * t**3
    T = np.asarray( T, dtype = float )
    tt = np.clip( T, tmin, tmax )
    d = 20 * compare.cp_minus_cv( matutils.subdir( 'results' ) / fn, tt,
                                  3 * alpha( tt ), goncharov()[1] )
    return np.where( tmin > T, 0.0, d )

def elastic_debye():
    # Printed: Debye temperature at 0K of the elastic constants of Goncharov
    # et al. 2021 (sound velocities in all directions, at their density), and
    # Cp - Cv of the calculation of Sato and Taira 2021 at 300 K.
    c, bulk, rho = goncharov()
    v = compare.christoffel( compare.elastic_cubic( *c ), rho,
                             compare.sphere_directions( 20000 ) )
    natoms = rho / ( 1e-3 * M ) * 6.02214076e23 * 20
    th = compare.debye_from_sound( v, natoms )
    print( f'Goncharov et al. 2021 (0.025 at.% Ce): Debye temperature at 0K'
           f' of the elastic constants {th:.0f}'
           f' K, (C11 + 2 C12)/3 {( c[0] + 2 * c[1] ) / 3e9:.2f} GPa, B_H'
           f' {bulk / 1e9:.2f} GPa' )
    rows = [ x.split( ',' ) for x in ( matutils.subdir( 'input' )
                                        / 'sato2021_table3.csv' )
             .read_text().splitlines() if x and x[0].isdigit() ]
    r300 = next( x for x in rows if x[0] == '300' )
    print( f'{SATO}: Cp - Cv of their calculation at 300 K'
           f' {M * ( float( r300[2] ) - float( r300[3] ) ):.2f} J/(K mol)' )

def konings_local( t ):
    # Cp of Konings et al. at temperatures t, from a quadratic fit of ln Cp
    # in ln T to their points within 12% of each t (None with fewer than 3,
    # or outside the range of the points).
    T, cp = konings()
    out = []
    for x in t:
        k = ( abs( T - x ) < 0.12 * x ) & ( T[0] <= x ) & ( x <= T[-1] )
        out.append( float( np.exp( np.polyval( np.polyfit(
            np.log( T[k] ), np.log( cp[k] ), 2 ), np.log( x ) ) ) )
                    if k.sum() >= 3 else None )
    return out

def cv_mol( f, T ):
    # Harmonic Cv per mol of Y3Al5O12 (20 atoms) of a data file.
    return 20 * compare.cv_file( f, np.asarray( T, dtype = float ) )

def debye_t3( c_over_t3 ):
    # Debye temperature (K) of C/T^3 (J/(K^4 mol Y3Al5O12)) for T -> 0.
    return compare.debye_from_t3( c_over_t3, 20 )

def plot_heat_capacity( plt ):
    # Cv/T^3 of the VDOS curves against C/T^3 of Nikitov et al. 2024, and
    # Cv/Cp-1 at their points (band: the uncertainty of the digitisation)
    # and at those of Sagi and Hayun 2016 up to 300 K (with their
    # uncertainty), per mol of Y3Al5O12.
    T, C, u = nikitov()
    Ts, Cs, us = sagi( tmax = 300 )
    Tc = np.linspace( 2, 75, 300 )
    labels = [ lbl for lbl, _ in vdos_files() ]
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vdos_files(), compare.styles( labels ),
                               strict = True ):
        axs[0].plot( Tc, 1e4 * cv_mol( f, Tc ) / Tc**3, label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, 100 * ( cv_mol( f, T ) / C - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
        axs[1].errorbar( Ts, 100 * ( cv_mol( f, Ts ) / Cs - 1 ),
                         100 * us / Cs, fmt = 's', ms = 4, mfc = 'none',
                         color = st['color'] )
    meas = compare.measured( f'{NIKITOV} (read off Figs. 3 and 4)' )
    axs[0].errorbar( T, 1e4 * C / T**3, 1e4 * u / T**3, fmt = 'o', ms = 3,
                     label = f'C, {meas}', **compare.style( meas ) )
    axs[1].fill_between( T, -100 * u / C, 100 * u / C, color = '0.85',
                         label = f'digitisation uncertainty of {NIKITOV}' )
    axs[1].plot( [], [], 's', ms = 4, mfc = 'none', color = 'k', label = (
        f'against {SAGI} (DSC, uncertainty 95%)' ) )
    axs[0].set_xlim( 0, 75 )
    axs[0].set_ylim( 0, 2.6 )
    axs[0].set_ylabel( 'C / T^3 [1e-4 J/(K^4 mol Y3Al5O12)]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xticks( [ 3, 5, 10, 20, 50, 100, 300 ],
                       [ '3', '5', '10', '20', '50', '100', '300' ] )
    axs[1].set_xlim( 2.5, 400 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / C - 1 [%]' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_konings( plt ):
    # Cv/Cp-1 of the VDOS curves at the points of Konings et al. 1998, of
    # Nikitov et al. 2024 and of Sato and Taira 2021, with the estimate of
    # (Cp - Cv)/Cp, and the harmonic entropy against Table 3 of Konings et
    # al., per mol of Y3Al5O12.
    T, cp = konings()
    tn, cn, _ = nikitov()
    tsa, csa, usa = sato()
    Ts, _, Ss = konings_smoothed()
    labels = [ lbl for lbl, _ in vdos_files() ]
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 7.0 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vdos_files(), compare.styles( labels ),
                               strict = True ):
        axs[0].plot( T, 100 * ( cv_mol( f, T ) / cp - 1 ), 'o', ms = 2.5,
                     color = st['color'], label = f'{lbl}, against {KONINGS}' )
        axs[0].plot( tn, 100 * ( cv_mol( f, tn ) / cn - 1 ), '-',
                     label = f'against {NIKITOV}', **st )
        axs[0].errorbar( tsa, 100 * ( cv_mol( f, tsa ) / csa - 1 ),
                         100 * usa / csa, fmt = 's', ms = 4, mfc = 'none',
                         color = st['color'], lw = 0.8,
                         label = f'against {SATO} (DSC, standard uncertainty)' )
        axs[1].plot( Ts, 100 * ( 20 * compare.entropy_file( f, Ts ) / Ss
                                 - 1 ), marker = 'o', ms = 2.5, label = lbl,
                     **st )
    tc = np.geomspace( 50, 420, 50 )
    axs[0].plot( tc, -100 * cp_minus_cv( tc ) / np.interp( tc, T, cp ), 'k--',
                 lw = 0.8, label = 'Cv/Cp - 1 of exact harmonic curves:'
                 ' -(Cp - Cv)/Cp, estimated (see README)' )
    axs[0].set_ylim( -80, 60 )
    axs[0].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_ylabel( f'S / S({KONINGS}) - 1 [%]' )
    for ax in axs:
        ax.set_xscale( 'log' )
        ticks = [ 5, 10, 20, 50, 100, 200, 400, 900 ]
        ax.set_xticks( ticks, [ str( t ) for t in ticks ] )
        ax.set_xlim( 5, 950 )
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 6.5 )
    axs[0].legend( frameon = False, fontsize = 6.5, loc = 'lower right' )
    axs[0].set_xlim( 5, 450 )
    plots.save( fig, 'konings.svg' )

def konings_numbers():
    # Per VDOS label: mean Cv/Cp-1 per range of konings_ranges against the
    # points of Konings et al. (as measured, and with the estimate of Cp -
    # Cv subtracted), Cv/Cp-1 and S/S-1 at konings_at against their Table
    # 3, and against Sato and Taira 2021.
    T, cp = konings()
    m = compare.in_ranges( T, konings_ranges )
    Ts, cs, Ss = konings_smoothed()
    i = [ list( Ts ).index( t ) for t in konings_at ]
    tsa, csa, _ = sato()
    out = {}
    for lbl, f in vdos_files():
        cv = cv_mol( f, T )
        r, r2 = cv / cp - 1, cv / ( cp - cp_minus_cv( T ) ) - 1
        cvs = cv_mol( f, Ts[i] )
        out[lbl] = {
            'ranges' : [ np.mean( r[k] ) for k in m ],
            'ranges_cv' : [ np.mean( r2[k] ) for k in m ],
            'smoothed' : cvs / cs[i] - 1,
            's' : 20 * compare.entropy_file( f, Ts[i] ) / Ss[i] - 1,
            'sato' : cv_mol( f, tsa ) / csa - 1,
            'sato_cv' : cv_mol( f, tsa ) / ( csa - cp_minus_cv( tsa ) ) - 1 }
    return out, [ int( k.sum() ) for k in m ]

def print_konings():
    d, n = konings_numbers()
    labels = list( d )
    print( f'Cv/Cp-1 against the points of {KONINGS} (mean per range; after'
           ' subtracting the estimate of Cp - Cv):' )
    print( '| Range [K] | points | ' + ' | '.join( labels ) + ' |' )
    for j, ( t1, t2 ) in enumerate( konings_ranges ):
        print( f'| {t1}-{t2} | {n[j]} | ' + ' | '.join(
            f'{100 * d[k]["ranges"][j]:+.1f}%'
            f' ({100 * d[k]["ranges_cv"][j]:+.1f}%)' for k in labels ) + ' |' )
    print( f'Against Table 3 of {KONINGS}, Cv/Cp-1 and S/S-1:' )
    for j, t in enumerate( konings_at ):
        print( f'| {t:g} | ' + ' | '.join(
            f'{100 * d[k]["smoothed"][j]:+.1f}% | {100 * d[k]["s"][j]:+.1f}%'
            for k in labels ) + ' |' )
    tsa, csa, usa = sato()
    for k in labels:
        print( f'{k} against {SATO}: ' + ', '.join(
            f'{t:g} K {100 * x:+.1f}% ({100 * y:+.1f}%)' for t, x, y in zip(
                tsa, d[k]['sato'], d[k]['sato_cv'], strict = True )
            if t in ( 129, 150, 200, 250, 300 ) ) )
    kl = konings_local( tsa )
    print( f'{SATO} against {KONINGS}: ' + ', '.join(
        f'{t:g} K {100 * ( c / x - 1 ):+.1f}% (u {100 * u / c:.1f}%)'
        for t, c, u, x in zip( tsa, csa, usa, kl, strict = True )
        if x is not None ) )
    tn, cn, _ = nikitov()
    kl = konings_local( tn )
    print( f'{KONINGS} against {NIKITOV}: ' + ', '.join(
        f'{t:.1f} K {x / c:.2f}' for t, c, x in zip( tn, cn, kl,
                                                     strict = True )
        if x is not None ) )
    Ts, _, Ss = konings_smoothed()
    print( f'{KONINGS}: Debye temperature from their T^3 coefficient'
           f' (0.219e-3 J/(K^4 mol), to 18 K) {debye_t3( 0.219e-3 ):.0f} K,'
           f' S(298.15 K) {Ss[list( Ts ).index( 298.15 )]:g}(9) J/(K mol).'
           f' Cp - Cv estimated {cp_minus_cv( [ 100.0 ] )[0]:.2f},'
           f' {cp_minus_cv( [ 200.0 ] )[0]:.2f} and'
           f' {cp_minus_cv( [ 300.0 ] )[0]:.2f} J/(K mol) at 100, 200 and'
           ' 300 K, its part of S(298.15 K)'
           f' {quad_s( 298.15 ):.2f} J/(K mol).' )
    s30 = compare.entropy_of_cp( tn, cn )( 29.84 )
    print( f'S(29.84 K) from the points of {NIKITOV} {s30:.3f}, from Table 3'
           f' of {KONINGS} at 30 K {Ss[list( Ts ).index( 30 )]:g} J/(K mol)' )

def quad_s( t ):
    # The part of the entropy at t from Cp - Cv (the estimate), J/(K mol).
    x = np.linspace( 1.0, t, 2000 )
    return float( np.trapezoid( cp_minus_cv( x ) / x, x ) )

def heat_capacity_numbers():
    # Cv/C-1 of the VDOS curves against Nikitov et al. 2024 at the points
    # of nikitov_at and on average over nikitov_ranges, against Sagi and
    # Hayun 2016 at 298 K, and the Debye temperatures for T -> 0, printed.
    t, c, u = nikitov()
    ts, cs, us = sagi( tmax = 300 )
    at = [ int( np.argmin( abs( t - x ) ) ) for x in nikitov_at ]
    lo = ( t > 6 ) & ( t < 12 )
    print( f'{NIKITOV}: Debye temperature from the mean C/T^3 of 6 to 12 K'
           f' {debye_t3( np.mean( c[lo] / t[lo]**3 ) ):.0f} K' )
    for lbl, f in vdos_files():
        r = cv_mol( f, t ) / c - 1
        print( f'{lbl}, Cv/C-1 against {NIKITOV}: ' + ', '.join(
            f'{t[i]:g} K {100 * r[i]:+.1f}% (digitisation'
            f' {100 * u[i] / c[i]:.1f}%)' for i in at ) )
        print( '  mean over the points: ' + ', '.join(
            f'{a:g}-{b:g} K {100 * r[( t >= a ) & ( t < b )].mean():+.1f}%'
            for a, b in nikitov_ranges ) )
        print( f'  Debye temperature for T -> 0'
               f' {debye_t3( cv_mol( f, [ 2.0 ] )[0] / 8 ):.0f} K; against'
               f' {SAGI}: ' + ', '.join(
                   f'{x:g} K Cv {cv:.1f}, Cp {cp:g}({e:g}),'
                   f' {100 * ( cv / cp - 1 ):+.1f}%' for x, cv, cp, e in zip(
                       ts, cv_mol( f, ts ), cs, us, strict = True ) ) )

# The two refinements of pure YAG of Dobrzycki et al. 2004 (X-ray, single
# crystals at 293K), by CIF file, with the IDs of their data sets.
refinements = { 'cod_4312142.cif' : 'dobrzycki2004_yag_cod4312142',
                'cod_4312143.cif' : 'dobrzycki2004_yag_cod4312143' }
# The sites of the CIF files (labels) and of the data file (index in
# produce.site_list), and the components of their uij which symmetry leaves
# independent.
cif_sites = { 'Y1' : ( 0, ( 'U11', 'U22', 'U23' ) ),
              'Al1' : ( 1, ( 'U11', 'U12' ) ),
              'Al2' : ( 2, ( 'U11', 'U22' ) ),
              'O1' : ( 3, ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' ) ) }
components = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def num( text ):
    # Value and uncertainty (None if not given) of a CIF number, e.g.
    # 0.0031(2).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), float( f'{e.rstrip( ")" )}e-{d}' )

def cif_loop( name, first ):
    # The rows of the loop of a CIF file in input/ which starts with the
    # field first, as dicts of texts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( first )
    prefix = first.rsplit( '_', 1 )[0] + '_'
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( prefix ) )
        i += 1
    rows = []
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        rows.append( dict( zip( cols, lines[i].split(), strict = True ) ) )
        i += 1
    return rows

def refinement( name ):
    # {label: (position, Ueq text, {component: text})} of a CIF file.
    pos = { r['label'] : ( [ num( r[f'fract_{c}'] )[0] for c in 'xyz' ],
                           r['U_iso_or_equiv'] )
            for r in cif_loop( name, '_atom_site_label' ) }
    return { r['label'] : ( *pos[r['label']],
                            { c : r[f'U_{c[1:]}'] for c in components } )
             for r in cif_loop( name, '_atom_site_aniso_label' ) }

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def image( p0, p ):
    # The position of the orbit of p0 (data file, Ia-3d, hall number 530)
    # nearest to p, in [0,1), and the rotation which takes p0 there.
    import spglib
    sym = spglib.get_symmetry_from_database( 530 )
    best = min( ( ( ( R @ p0 + t ) % 1, R ) for R, t in zip(
        sym['rotations'], sym['translations'], strict = True ) ),
        key = lambda x: np.linalg.norm( ( x[0] - p + 0.5 ) % 1 - 0.5 ) )
    return [ round( float( x ), 4 ) % 1 for x in best[0] ], best[1]

def data_sites():
    # For each site of the CIF files: (element, position in the data file
    # nearest that of the CIF files, uij shape of the data file there).
    sl = produce.site_list()
    p = refinement( 'cod_4312143.cif' )
    out = {}
    for lbl, ( i, _ ) in cif_sites.items():
        el, *p0, u = sl[i]
        pos, R = image( np.asarray( p0 ), np.asarray( p[lbl][0] ) )
        U = R @ tensor( u ) @ R.T
        out[lbl] = ( el, pos, [ U[0, 0], U[1, 1], U[2, 2], U[0, 1],
                                U[0, 2], U[1, 2] ] )
    return out

def file_uij( f, el, u, t = 293.0 ):
    # The uij (by component) NCrystal makes from the shape u at temperature
    # t: scaled to the msd of the element (Ueq = msd, cubic cell).
    m = msd_at( f, t )[el]
    return dict( zip( components, np.asarray( u ) * m / ( sum( u[:3] ) / 3 ),
                      strict = True ) )

def zero_point():
    # The lowest msd of Al (at 1K) of the data files.
    return min( msd_at( f, 1 )['Al'] for _, f in files()[1:] )

def al_ueq( r ):
    # Ueq of Al averaged over its sites by multiplicity (16a 2, 24d 3), with
    # its uncertainty, or None if the value of a site is below the
    # zero-point motion.
    ( u1, e1 ), ( u2, e2 ) = ( num( r[lbl][1] ) for lbl in ( 'Al1', 'Al2' ) )
    if min( u1, u2 ) < zero_point():
        return None
    return ( 2 * u1 + 3 * u2 ) / 5, np.hypot( 2 * e1, 3 * e2 ) / 5

def ueqs():
    # {element: {CIF file: (Ueq, uncertainty)}}, without unphysical ones.
    out = { el : {} for el in elements }
    for name in refinements:
        r = refinement( name )
        out['Y'][name] = num( r['Y1'][1] )
        out['O'][name] = num( r['O1'][1] )
        if al_ueq( r ):
            out['Al'][name] = al_ueq( r )
    return out

def cod( name ):
    return 'COD ' + name.removeprefix( 'cod_' ).removesuffix( '.cif' )

def rel( x, y ):
    # x against y, as a signed percentage.
    v = round( 100 * ( x / y - 1 ) )
    return f'{v:+d}%' if v else '0%'

def validation():
    # The validation plots of ncrystal-datalib, for the proposed file (VDOS
    # of phonondb) as the data file.
    fo, f = ( f for _, f in files()[1:] )
    m, mo = msd_at( f, 293 ), msd_at( fo, 293 )
    ue = ueqs()
    r1, r2 = ( refinement( n ) for n in refinements )
    al1 = r1['Al2'][1]
    spread = [ num( r2[lbl][1] )[0] / num( r1[lbl][1] )[0] - 1
               for lbl in ( 'Y1', 'Al1', 'O1' ) ]
    def meas( el ):
        # (the values as printed in the CIF files, Al as averaged)
        lbl = { 'Y' : 'Y1', 'O' : 'O1' }.get( el )
        return ' and '.join(
            f'{cod( n )} ' + ( refinement( n )[lbl][1] if lbl else
                                f'{u:.5f}({round( 1e5 * e )})' )
            for n, ( u, e ) in ue[el].items() )
    def vs( mm, el ):
        return ' and '.join( rel( mm[el], u ) for u, _ in ue[el].values() )
    intro = ( 'Ueq from the anisotropic displacements of two X-ray'
              ' refinements of single crystals of pure YAG at 293 K'
              ' (Dobrzycki et al. 2004), whose Ueq differ by'
              f' {100 * min( spread ):.0f} to {100 * max( spread ):.0f}%'
              ' (Y, Al on 16a and O)' )
    msd_comment = {
        'Y' : f'{intro}: {meas( "Y" )} Aa^2 for Y.',
        'Al' : ( f'{intro}. The Ueq of Al are averaged over its sites by'
                 f' multiplicity (16a 2, 24d 3): {meas( "Al" )} Aa^2. COD'
                 f' 4312142 is left out, as its Ueq of Al on 24d, {al1}'
                 ' Aa^2, is below the zero-point motion of Al in the phonon'
                 f' spectra ({zero_point():.4f} Aa^2).' ),
        'O' : f'{intro}: {meas( "O" )} Aa^2 for O.' }
    nk = nakatsuka()[0]
    m296 = msd_at( f, 296 )
    for el in elements:
        msd_comment[el] += (
            ' Nakatsuka et al. 1999 (X-ray, single crystal, 296 K, Beq'
            f' without uncertainties) give U = Beq/(8 pi^2) = {nk[el]:.5f}'
            f' Aa^2 (data file at 296 K {rel( m296[el], nk[el] )}), with Al'
            ' above O, unlike the phonon spectra and the other refinements.' )
        msd_comment[el] += (
            f' The data file gives {m[el]:.5f} Aa^2 at 293 K'
            f' ({vs( m, el )}). Curves made with OCLIMAX from the 2018'
            ' version of phonondb, which are too soft at low energies (see'
            f' the heat capacity), give {mo[el]:.5f} ({vs( mo, el )}).' )
    t, c, _ = nikitov()
    at = [ int( np.argmin( abs( t - x ) ) ) for x in ( 10.74, 19.84, 40.52,
                                                       67.41 ) ]
    def over( ff ):
        r = cv_mol( ff, t ) / c - 1
        return ', '.join( f'{100 * r[i]:.0f}% at {t[i]:.0f} K' for i in at )
    lo = t < 6
    ratio = cv_mol( f, t[lo] ) / c[lo]
    ts, cs, us = sagi( tmax = 300 )
    dk, _ = konings_numbers()
    kr = [ 100 * x for x in dk[PROP]['ranges'] ]
    ko = [ 100 * x for x in dk[OLD]['ranges'] ]
    tn, cn, _ = nikitov()
    kn = [ ( t, x / c ) for t, c, x in zip( tn, cn, konings_local( tn ),
                                            strict = True ) if x ]
    kn_max = 100 * max( abs( r - 1 ) for t, r in kn if t > 29 )
    kn_40 = 100 * max( abs( r - 1 ) for t, r in kn if t > 40 )
    kn_lo = max( r for _, r in kn )
    tsa, csa, _ = sato()
    ks_max = 100 * max( abs( c / x - 1 ) for c, x in zip(
        csa, konings_local( tsa ), strict = True ) if x )
    Ts, _, Ss = konings_smoothed()
    i298 = list( Ts ).index( 298.15 )
    s298 = { k : 20 * compare.entropy_file( ff, [ 298.15 ] )[0] / Ss[i298]
             - 1 for k, ff in vdos_files() }
    s_comment = (
        f'Entropy of Table 3 of {KONINGS}, from their adiabatic calorimetry'
        ' up to 300 K (with Cp = 0.219e-3 T^3 J/(K mol) below 10 K) and from'
        ' drop calorimetry above. S(298.15 K) = 284.8(9) J/(K mol). The'
        f' harmonic entropy of the data file is {100 * s298[PROP]:+.1f}%'
        ' from it at 298.15 K, that of the curves made with OCLIMAX from the'
        f' 2018 version of phonondb {100 * s298[OLD]:+.1f}%. Cp - Cv adds an'
        f' estimated {quad_s( 298.15 ):.1f} J/(K mol) to the measured'
        ' entropy at 298.15 K (T V beta^2 K with the thermal expansion of'
        ' Sato et al. 2025 and the bulk modulus of Goncharov et al. 2021),'
        ' so both sets of curves have too much entropy: their phonons are'
        ' too soft.'
        f' Below 30 K Table 3 rests on the points of {KONINGS} there, which'
        f' lie above those of {NIKITOV} (S at 30 K 1.656 J/(K mol), from the'
        f' points of {NIKITOV} {compare.entropy_of_cp( tn, cn )( 29.84 ):.2f}'
        ' at 29.84 K).' )
    cp_comment = (
        'Heat capacity of a single crystal of pure Y3Al5O12 (grown by the'
        ' Bridgman method) measured by relaxation calorimetry (PPMS) by'
        f' {NIKITOV}, read off Figs. 3 ({t[0]:.0f} to 11 K) and 4 (12 to'
        f' {t[-1]:.0f} K) of the publication by a script: no table of these'
        ' values was found. The uncertainty of the digitisation is about 1%'
        ' above 12 K and 1 to 5% from 6 down to 3 K, the publication gives'
        ' no uncertainty of the measurement. Above 67 K the curve of pure'
        ' YAG is hidden behind those of the other garnets of their Fig. 1.'
        ' At 298 and 300 K, Cp of sintered YAG measured by DSC by'
        f' {SAGI} (expanded uncertainty {100 * us[0] / cs[0]:.1f}%). The'
        ' harmonic Cv of the data file agrees on average with the measured'
        f' C from 3 to 6 K ({rel( ratio.mean(), 1 )}, the points scatter by'
        f' {100 * ratio.std() / ratio.mean():.0f}% there). Its Debye'
        ' temperature for T -> 0 is'
        f' {debye_t3( cv_mol( f, [ 2.0 ] )[0] / 8 ):.0f} K (measured about'
        f' {debye_t3( np.mean( ( c / t**3 )[( t > 6 ) & ( t < 12 )] ) ):.0f}'
        f' K). It is above the measured C by {over( f )}: its modes below'
        ' about 20 meV are too soft. Curves made with OCLIMAX from the 2018'
        f' version of phonondb are softer, above it by {over( fo )}. At 298 K'
        ' the Cv of the data file is'
        f' {rel( cv_mol( f, ts[:1] )[0], cs[0] )} from the Cp'
        f' of {SAGI}, within its uncertainty. Towards room temperature Cp'
        ' exceeds the harmonic Cv by thermal expansion, so the plot stops'
        f' there. Also all measured points of {KONINGS} (adiabatic'
        ' calorimetry, 99.9% YAG, 5.65 to 419 K, no uncertainty given) and'
        f' the Cp measured by DSC of {SATO} (129 to 573 K, standard'
        f' uncertainty 0.015 J/(g K)). From 30 to 67 K {KONINGS} agree with'
        f' {NIKITOV} within {kn_max:.0f}% ({kn_40:.1f}% from 40 K), and'
        f' {SATO} with {KONINGS}'
        f' within {ks_max:.1f}% from 129 to 420 K. Against {KONINGS} the'
        ' Cv of the data file is'
        f' {kr[5]:.1f}%, {kr[6]:.1f}% and {kr[7]:.1f}% above Cp on average'
        ' from 70 to 100, 100 to 200 and 200 to 300 K, that of the curves'
        f' made with OCLIMAX {ko[5]:.1f}%, {ko[6]:.1f}% and {ko[7]:.1f}%.'
        f' Below 27 K the points of {KONINGS} scatter by 10 to 30% and lie'
        f' up to {kn_lo:.1f} times above those of {NIKITOV}.' )
    sites = data_sites()
    where = { 'Al1' : ' on 16a', 'Al2' : ' on 24d' }
    def uij_text( lbls, comps = None ):
        # The uij of the curves and of the refinements at 293 K.
        cur, mes = [], { n : [] for n in refinements }
        for lbl in lbls:
            el, _, uu = sites[lbl]
            fu = file_uij( f, el, uu )
            cs = comps or cif_sites[lbl][1]
            at = where.get( lbl, '' )
            cur.append( ', '.join( f'{c} {fu[c]:.4f}' for c in cs )
                        + ' Aa^2' + at )
            for n in refinements:
                if not ( n == 'cod_4312142.cif' and lbl == 'Al2' ):
                    mes[n].append( ', '.join( refinement( n )[lbl][2][c]
                                              for c in cs ) + at )
        return ( 'At 293 K the curves give ' + '; '.join( cur ) + '. '
                 + '. '.join( f'{cod( n )} has ' + '; '.join( v )
                              for n, v in mes.items() if v ) + '.' )
    shape = ( 'The curves have the shape of the uij of the site in'
              f' {fn}, scaled to the mean squared displacement of its phonon'
              ' spectrum.' )
    xray = ( 'X-ray refinements of single crystals of pure YAG at 293 K'
             ' (Dobrzycki et al. 2004).' )
    o_at = ( 'The values are at the position ('
             + ', '.join( f'{x:g}' for x in sites['O1'][1] ) + ') of O, the'
             ' one nearest to that of the refinements.' )
    uij_plots = [
        ( 'Y', 'uij_y', f'{xray} {shape} By symmetry U33 = U22 and U12 ='
          f' U13 = 0. {uij_text( [ "Y1" ] )}', 9 ),
        ( 'Al', 'uij_al', f'{xray} {shape} By symmetry U22 = U33 = U11 and'
          ' U13 = U23 = U12 on 16a (0, 0, 0), and U33 = U22 and no'
          ' off-diagonal components on 24d (3/8, 0, 1/4). Al on 24d of COD'
          ' 4312142 is left out (below the zero-point motion).'
          f' {uij_text( [ "Al1", "Al2" ] )}', 10 ),
        ( 'O, diagonal', 'uij_o', f'{xray} {shape} {o_at}'
          f' {uij_text( [ "O1" ], components[:3] )}', 9 ),
        ( 'O, off-diagonal', 'uij_o_offdiag', f'{xray} {shape} {o_at}'
          f' {uij_text( [ "O1" ], components[3:] )}', 9 ) ]
    def data( suffix, extra = '' ):
        return ''.join( f'[[plot.data]]\nliterature = "{i}_{suffix}"\n'
                        f'{extra}\n' for n, i in refinements.items()
                        if suffix != 'al' or n in ue['Al'] )
    out = f'''\
# Validation of {fn} against the heat capacity of a
# single crystal (read off figures), of a sintered sample, of a sample of
# unstated form (with its entropy) and of crystals and ceramics, and the
# displacements (msd and uij) of Y, Al and O from X-ray diffraction on
# single crystals.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = 310

[[plot.data]]
literature = "nikitov2024_yag"
divide_by = 20
gamma = [0, 0]

[[plot.data]]
literature = "sagi2016_yag"
divide_by = 20
gamma = [0, 0]

[[plot.data]]
literature = "konings1998_yag"
divide_by = 20
gamma = [0, 0]

[[plot.data]]
literature = "sato2021_yag"
divide_by = 20
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 900

[[plot.data]]
literature = "konings1998_yag_entropy"
divide_by = 20
gamma = [0, 0]

'''
    for el in elements:
        element = f'element = "{el}"\n'
        out += f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment[el] )}
xmin = 5
xmax = 1000

{data( el.lower(), element )}[[plot.data]]
literature = "nakatsuka1999_yag_{el.lower()}"
{element}
'''
    max_reason = 'A curve for each component and a series for each refinement.'
    for title, suffix, comment, n in uij_plots:
        out += f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {title}"
cfg = [""]
comment = {q( comment )}
xmin = 5
xmax = 1000
max_shown = {n}
max_shown_reason = {q( max_reason )}

{data( suffix )}'''
    return out + '''\
[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of YAG was found."
'''

def datalib():
    # Files for ncrystal-datalib, for the proposed file as the data file:
    # validation plots, the heat capacities of Nikitov et al. 2024 and of
    # Sagi and Hayun 2016, and the displacements of Dobrzycki et al. 2004.
    compare.export_validation( fn, validation() )
    export_heat_capacity()
    export_konings_sato()
    ref = { 'authors' : [ 'L.Dobrzycki', 'E.Bulska', 'D.A.Pawlak',
                          'Z.Frukacz', 'K.Woźniak' ], 'title' : 'Structure'
            ' of YAG crystals doped/substituted with erbium and ytterbium',
            'publication' : 'Inorganic Chemistry 43 (2004) 7656-7664',
            'year' : 2004, 'doi' : '10.1021/ic049920z' }
    nref = { 'authors' : [ 'A.Nakatsuka', 'A.Yoshiasa', 'T.Yamanaka' ],
             'title' : 'Cation distribution and crystal chemistry of'
             ' Y3Al5-xGaxO12 (0<=x<=5) garnet solid solutions',
             'publication' : 'Acta Crystallographica B 55 (1999) 266-272',
             'year' : 1999, 'doi' : '10.1107/S0108768198012567' }
    for el, u in nakatsuka()[0].items():
        what = { 'Y' : 'Y', 'O' : 'O',
                 'Al' : 'Al, averaged over its sites 16a and 24d by'
                 ' multiplicity (2 and 3)' }[el]
        compare.export_literature(
            f'nakatsuka1999_yag_{el.lower()}', nref, 'Mean squared'
            f' displacement U = Beq/(8 pi^2) of {what} in pure Y3Al5O12 at'
            ' 296 K, from the equivalent isotropic B of Table 2 of the'
            ' publication (X-ray diffraction, Mo Ka, on a flux grown single'
            ' crystal ground to a sphere, the x = 0 member of their'
            ' Y3Al5-xGaxO12 series). No uncertainties of B are printed.',
            'msd', [ { 'temperatures_K' : [ 296.0 ],
                       'msd_AA2' : [ round( u, 6 ) ] } ] )
    ue = ueqs()
    sites = data_sites()
    for name, ident in refinements.items():
        how = ( ' in pure Y3Al5O12 at 293 K, from X-ray diffraction (Mo Ka)'
                ' on a single crystal, refined with a correction for'
                f' extinction, as given in COD entry'
                f' {cod( name ).removeprefix( "COD " )}.' )
        for el in elements:
            if name not in ue[el]:
                continue
            u, e = ue[el][name]
            what = { 'Y' : 'Y', 'O' : 'O',
                     'Al' : 'Al, averaged over its sites 16a and 24d by'
                     ' multiplicity (2 and 3)' }[el]
            compare.export_literature(
                f'{ident}_{el.lower()}', ref, 'Mean squared displacement'
                f' (Ueq) of {what}' + how, 'msd',
                [ { 'temperatures_K' : [ 293.0 ],
                    'msd_AA2' : [ round( u, 6 ) ],
                    'msd_err_AA2' : [ round( e, 6 ) ] } ] )
        r = refinement( name )
        def series( lbls, comps = None, r = r ):
            out = []
            for lbl in lbls:
                el, pos, _ = sites[lbl]
                for c in comps or cif_sites[lbl][1]:
                    v, e = num( r[lbl][2][c] )
                    out.append( { 'site' : el, 'position' : pos,
                                  'component' : c,
                                  'temperatures_K' : [ 293.0 ],
                                  'uij_AA2' : [ v ],
                                  **( { 'uij_err_AA2' : [ e ] } if e
                                      else {} ) } )
            return out
        al = [ 'Al1' ] + ( [ 'Al2' ] if name in ue['Al'] else [] )
        for suffix, what, s in (
                ( 'uij_y', 'U11, U22 (= U33) and U23 of Y',
                  series( [ 'Y1' ] ) ),
                ( 'uij_al', 'U11 and U12 of Al on 16a' + (
                    ', and U11 and U22 of Al on 24d' if len( al ) > 1 else
                    f' (those of Al on 24d, Ueq {r["Al2"][1]} Aa^2, are'
                    ' below the zero-point motion and left out)' ),
                  series( al ) ),
                ( 'uij_o', 'U11, U22 and U33 of O',
                  series( [ 'O1' ], components[:3] ) ),
                ( 'uij_o_offdiag', 'U12, U13 and U23 of O',
                  series( [ 'O1' ], components[3:] ) ) ):
            compare.export_literature(
                f'{ident}_{suffix}', ref, f'Anisotropic displacements {what}'
                + how + ' The position is that of the site in'
                f' {fn} nearest to that of the refinement.', 'uij', s )

def export_heat_capacity():
    t, c, _ = nikitov()
    compare.export_literature(
        'nikitov2024_yag', { 'authors' : [ 'S.A.Nikitov', 'A.V.Taranov',
                                           'E.N.Khazanov', 'E.V.Charnaya',
                                           'M.V.Likholetova',
                                           'E.V.Shevchenko' ],
                             'title' : 'Heat capacity and features of the'
                             ' phonon spectrum of single crystals of solid'
                             ' solutions of yttrium-lutetium aluminum'
                             ' garnets', 'publication' : 'Acoustical'
                             ' Physics 70 (2024) 259-263', 'year' : 2024,
                             'doi' : '10.1134/S1063771024601559' },
        'Heat capacity of a single crystal of pure Y3Al5O12 (x = 0, grown by'
        ' the Bridgman method, a plate 0.3 mm thick) per mol of Y3Al5O12,'
        ' measured by relaxation calorimetry (PPMS). Read off the figures of'
        ' the publication (open access, CC BY 4.0), which gives no table: C'
        f' from {t[0]:g} to 10.74 K from the lower panel of Fig. 3, and C/T^3'
        f' from 11.93 to {t[-1]:g} K from Fig. 4, multiplied by T^3. The'
        ' uncertainty of the digitisation is about 1% from Fig. 4 and 0.0002'
        ' J/(K mol) from Fig. 3 (1% at 6 K, 5% at 3 K). The publication gives'
        ' no uncertainty of the measurement.', 'heat_capacity',
        [ { 'temperatures_K' : t, 'cp_J_per_K_mol' : [
            float( f'{x:.4g}' ) for x in c ] } ],
        internal_note = 'Digitised by a script from the raster images of the'
        ' figures in the PDF (marker centres, axes from the vector tick marks'
        ' of the pages), see input/nikitov2024_fig3.csv and'
        ' input/nikitov2024_fig4.csv of the Y3Al5O12_sg230_YAG material.' )
    ts, cs, us = sagi()
    compare.export_literature(
        'sagi2016_yag', { 'authors' : [ 'S.Sagi', 'S.Hayun' ],
                          'title' : 'High-temperature heat capacity of'
                          ' SPS-processed Y3Al5O12 (YAG) and Nd:YAG',
                          'publication' : 'The Journal of Chemical'
                          ' Thermodynamics 93 (2016) 123-126', 'year' : 2016,
                          'doi' : '10.1016/j.jct.2015.09.035' },
        'Heat capacity Cp per mol of Y3Al5O12 of a sample made by spark'
        ' plasma sintering (99.995%, purity stated by the supplier) and'
        ' treated in oxygen, measured by differential scanning calorimetry'
        ' from 298 to 1600 K, from the ThermoML file of the publication in'
        ' the ThermoML archive of NIST TRC (https://trc.nist.gov/ThermoML/'
        '10.1016/j.jct.2015.09.035.json, data set 2): smoothed values of a'
        ' fit, with the expanded uncertainties evaluated there.',
        'heat_capacity', [ { 'temperatures_K' : ts, 'cp_J_per_K_mol' : cs,
                             'cp_err_J_per_K_mol' : us } ] )

def export_konings_sato():
    ref = { 'authors' : [ 'R.J.M.Konings', 'R.R.van der Laan',
                          'A.C.G.van Genderen', 'J.C.van Miltenburg' ],
            'title' : 'The heat capacity of Y3Al5O12 from 0 to 900 K',
            'publication' : 'Thermochimica Acta 313 (1998) 201-206',
            'year' : 1998, 'doi' : '10.1016/S0040-6031(98)00261-5' }
    sample = ( ' per mol of Y3Al5O12, a sample of 99.9% purity (Cerac, Ca, Cu'
               ' and Mg below 0.01%, Fe 0.02%, Si 0.01%, only cubic YAG by'
               ' X-ray diffraction, form not stated)' )
    T, cp = konings()
    compare.export_literature(
        'konings1998_yag', ref, 'Heat capacity Cp' + sample + ', measured'
        ' by adiabatic calorimetry: all points of runs 2 to 10 (Table 1 of'
        f' the publication, {T[0]:g} to {T[-1]:g} K, run 1 excluded by the'
        ' authors), sorted by temperature. No uncertainty is given. Below'
        ' 27 K the points scatter by 10 to 30% between and within runs.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )
    Ts, _, Ss = konings_smoothed()
    compare.export_literature(
        'konings1998_yag_entropy', ref, 'Entropy' + sample + ', from their'
        ' adiabatic calorimetry up to 300 K (with Cp = 0.219e-3 T^3 J/(K mol)'
        ' below 10 K) and their drop calorimetry from 300 to 900 K (Table 3'
        ' of the publication, whose entropy column is headed S(298.15 K) but'
        ' holds S(T)). S(298.15 K) = 284.8(9) J/(K mol).', 'entropy',
        [ { 'temperatures_K' : Ts, 's_J_per_K_mol' : Ss } ] )
    tsa, csa, usa = sato()
    compare.export_literature(
        'sato2021_yag', { 'authors' : [ 'Y.Sato', 'T.Taira' ],
                          'title' : 'Study on the specific heat of Y3Al5O12'
                          ' between 129 K and 573 K', 'publication' : 'Optical'
                          ' Materials Express 11 (2021) 551-558',
                          'year' : 2021, 'doi' : '10.1364/OME.416480' },
        'Heat capacity Cp of undoped YAG (single crystals and ceramics, which'
        ' of them the values hold is not stated) measured by differential'
        ' scanning calorimetry (Table 3 of the publication, exp column,'
        f' {tsa[0]:g} to {tsa[-1]:g} K), converted from J/(g K) with a molar'
        f' mass of {M} g/mol (as in Sato et al. 2025), with the standard'
        ' uncertainty stated, 0.015 J/(g K).', 'heat_capacity',
        [ { 'temperatures_K' : tsa, 'cp_J_per_K_mol' : np.round( csa, 2 ),
            'cp_err_J_per_K_mol' : np.round( usa, 2 ) } ] )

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
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd( plt )
    plot_xs( plt )
    plot_heat_capacity( plt )
    heat_capacity_numbers()
    plot_konings( plt )
    print_konings()
    elastic_debye()
    datalib()
    summary()

if __name__ == '__main__':
    main()
