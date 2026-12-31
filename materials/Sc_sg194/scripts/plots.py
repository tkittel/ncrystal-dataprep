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
# the VDOS curve, msd against measured Debye-Waller factors, heat capacity
# and entropy against the calorimetry of Gerstein et al. 1971 and the
# evaluation of Arblaster 2013, total cross
# sections against EXFOR, and the effect of the anisotropic displacements
# measured. Also the files for ncrystal-datalib. NIST-JANAF has no Sc, and
# the Materials Project no phonons of Sc. Printed: the Born-von Karman model
# of Wakabayashi et al. 1982 against the same data (no data file made, see
# README.md), and the check of the hcp model of ncdataprep.bvk with their Ti
# model. The VDOS calculated from the force constants of Wakabayashi et al.
# 1971 (output/, not adopted) is compared throughout, with its dispersion
# against the measured phonons.

import csv

import bvkmodel
import NCrystal as NC
import numpy as np
from produce import fn, fn_bvk

from ncdataprep import bvk, compare, matutils, plots

el = 'Sc'
tmax = 1610
# Measured displacements: C. K. Saw, B. J. Beaudry and C. Stassis, Phys.
# Rev. B 27 (1983) 7013, Table II (pure Sc, neutron single crystal, room
# temperature, 300 K in its figures): <u^2> in the basal plane 0.0083(2),
# along c 0.0094(3) Aa^2, isotropic B 0.68(2) Aa^2. N. Gopi Krishna and
# D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513, Table 1 (recommended at
# 295(3) K): B_a 0.72(1), B_c 0.73(1), mean 0.72(1) Aa^2.
saw = { 'T' : 300, 'U11' : 0.0083, 'U33' : 0.0094, 'B' : 0.68,
        'dB' : 0.02 }
krishna = { 'T' : 295, 'Ba' : 0.72, 'Bc' : 0.73, 'B' : 0.72, 'dB' : 0.01 }
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Sc:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the phonon spectrum of
# Wakabayashi et al. 1971.
sears = ( 44.956, 7.22, 347, 3.511, 0.506 )
# Heat capacity. Gerstein et al. 1971 (input/gerstein1971_table*.csv): the
# measured points of Table II, less the point of series 13 at 48.763 K (10%
# below the other series, a misprint or an outlier), and the entropy of the
# smoothed Table I. Tsang et al. 1985 (input/tsang1985_table6.csv): gamma
# (J/(K^2 mol)) and the Debye temperature at 0 K (K) of all four samples,
# fitted from 1 to 20 K, and (p. 242) the total enhancement lambda_total =
# 1.90 of gamma (1.60 from spin fluctuations, 0.30 from phonons). gamma0 =
# gamma/(1 + lambda_total): the electronic heat capacity lies between
# gamma0 T and gamma T where the enhancement fades (temperatures above those
# of the fit). Rows are compared in the ranges (K) below, the entropy at
# the temperatures (K) below.
# J. W. Arblaster, Handbook on the Physics and Chemistry of Rare Earths 43
# (2013) 321 (input/arblaster2013_table8.csv): selected Cp and S from 5 to
# 298.15 K (Swenson 1996 with Gerstein et al.), less the same electronic
# part.
gerstein_outlier = 48.763
lambda_total = 1.90
hc_ranges = ( ( 4, 10 ), ( 10, 20 ), ( 20, 30 ), ( 30, 60 ), ( 60, 100 ),
              ( 100, 200 ), ( 200, 350 ) )
hc_s_at = ( 20, 50, 100, 298.15 )
gerstein_doi = '10.1063/1.1674747'
tsang_doi = '10.1103/PhysRevB.31.235'
arblaster_doi = '10.1016/B978-0-444-59536-2.00005-2'
exfor_sets = ( ( '10488003', 'Wilson 1967' ),
               ( '22241010', 'Koester et al. 1993' ),
               ( '10687003', 'Liou et al. 1978' ),
               ( '21280002', 'Pattenden 1955 (Sc2O3)' ),
               ( '20965002', 'Dilg and Mannhart 1974' ) )

# N. Wakabayashi, R. H. Scherm and H. G. Smith, Phys. Rev. B 25 (1982) 5122:
# third-neighbour Born-von Karman model of Sc (Table V, input/), without
# delta1 and delta3, which the paper does not give (not determinable from
# the symmetry directions, p. 5128). Its VDOS is computed with both zero and
# with the values of axially symmetric bonds (wak_deltas), to show how much
# they matter. Their Ti model (Table I, input/) checks the hcp model of
# ncdataprep.bvk: the [001] branches against the Fourier constants (THz^2)
# printed in their Fig. 2 (p. 5124) for fits to the same data, L Phi1 17.89
# and Phi2 6.99, T Phi1 8.86 and Phi2 0. The cell of Ti is that of
# Ti_sg194.ncmat of the standard library (the paper gives none).
wak_ti_fourier = { 'T' : ( 8.86, 0.0 ), 'L' : ( 17.89, 6.99 ) }

def data_file():
    return matutils.subdir( 'results' ) / fn

def bvk_file():
    return matutils.subdir( 'output' ) / fn_bvk

def bvk_label():
    return compare.candidate( 'Wakabayashi et al. 1971, Table III, calculated' )

def table( name ):
    # Rows (dicts) of a CSV file in input/, comment lines left out.
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def value( text ):
    # The value of a printed 'value+-error'.
    return float( text.split( '+-' )[0] )

def tsang():
    # gamma (J/(K^2 mol)) and the Debye temperature at 0 K (K) with its
    # error, of the fit to all four samples (Table VI, footnotes a, b).
    r = next( r for r in table( 'tsang1985_table6.csv' )
              if r['reference'] == 'a,b' )
    th, dth = r['theta_D_K'].split( '+-' )
    return 1e-3 * value( r['gamma_mJ_per_K2_mol'] ), float( th ), float( dth )

def gerstein_points():
    # T (K) and Cp (J/(K mol)) of Table II, without the outlier.
    rows = [ ( float( r['T_K'] ), float( r['Cp'] ) )
             for r in table( 'gerstein1971_table2.csv' )
             if float( r['T_K'] ) != gerstein_outlier ]
    T, cp = np.array( sorted( rows ) ).T
    return T, cp

def gerstein_smoothed():
    # T (K), Cp and S (J/(K mol)) of Table I.
    rows = table( 'gerstein1971_table1.csv' )
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def arblaster():
    # T (K), Cp and S (J/(K mol)) of Table 8 of Arblaster 2013.
    rows = table( 'arblaster2013_table8.csv' )
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def wak_constants( name ):
    # Force constants (N/m) of input/<name> (dyn/cm).
    return { r['constant'] : 1e-3 * float( r['dyn_per_cm'] )
             for r in table( name ) }

def wak_deltas( p ):
    # delta1 and delta3 (N/m) of the first and third neighbours if their
    # bonds were axially symmetric (radial and tangential constants only):
    # the off-diagonal xz of such a bond is the square root of (xx - yy)(zz -
    # yy), with the sign of x z of the bond (+ for 1, - for 3).
    return tuple( sg * np.sqrt( max( 0.0, ( p[f'alpha{n}'] - p[f'beta{n}'] )
                                     * ( p[f'gamma{n}'] - p[f'beta{n}'] ) ) )
                  for n, sg in ( ( 1, 1 ), ( 3, -1 ) ) )

def wak_ti_check():
    # The [001] branches of the Ti model of Table I from bvk.hcp_energies
    # against the interplanar sums of its force constants (exact, a check of
    # the code) and against the Fourier fits of Fig. 2 (double zone).
    info = NC.createInfo( 'stdlib::Ti_sg194.ncmat' )
    a, c = info.structure_info['a'], info.structure_info['c']
    mass = info.atominfos[0].atomData.averageMassAMU()
    model = bvk.hcp( a, c, bvk.hcp_table2( a, c, wak_constants(
        'wakabayashi1982_table1.csv' ) ) )
    z = np.linspace( 0, 0.5, 26 )
    nu = bvk.hcp_energies( model, mass, np.outer(
        z, bvk.hcp_reciprocal( model )[2] ) ) / 4.135667696
    zd = np.concatenate( ( z, 1 - z[::-1] ) )
    out = []
    for pol, i in ( ( 'T', 0 ), ( 'L', 2 ) ):
        P = [ sum( p[i, i] for r, p, _ in model[0]
                   if round( 2 * r[2] / c ) == n ) for n in ( 1, 2 ) ]
        f = [ 2 * x / ( 4 * np.pi**2 * mass * bvk.AMU ) * 1e-24 for x in P ]
        def fourier( f1, f2 ):
            return np.sqrt( f1 * ( 1 - np.cos( np.pi * zd ) )
                            + f2 * ( 1 - np.cos( 2 * np.pi * zd ) ) )
        # The branch nearest to the sums in the double zone (acoustic up to
        # z = 0.5, optic beyond).
        an = fourier( *f )
        k = [ *range( len( z ) ), *range( len( z ) )[::-1] ]
        num = np.array( [ nu[i][np.argmin( abs( nu[i] - e ) )]
                          for i, e in zip( k, an, strict = True ) ] )
        dev = num[1:] / fourier( *wak_ti_fourier[pol] )[1:] - 1
        out.append( f'{pol}[001]: Phi1 {f[0]:.2f}, Phi2 {f[1]:.2f} THz^2 '
                    f'(Fig. 2 {wak_ti_fourier[pol][0]}, '
                    f'{wak_ti_fourier[pol][1]}), code against interplanar '
                    f'sums max {np.abs( num - an ).max():.1e} THz,'
                    f' against Fig. 2 {100 * dev.min():+.1f} to '
                    f'{100 * dev.max():+.1f}%' )
    print( f'hcp model of ncdataprep.bvk, Ti of Table I of Wakabayashi et al.'
           f' (a={a}, c={c}): ' + '; '.join( out ) )

def wak_numbers():
    # The model of Table V for delta1, delta3 zero and of axially symmetric
    # bonds: theta0, B at the temperatures of the measured displacements,
    # Cv against Cp - gamma T of Arblaster 2013 (mean per range from 5 K),
    # entropy against S - gamma T. Printed as rows of a table in markdown.
    info = NC.createInfo( str( data_file() ) )
    a, c = info.structure_info['a'], info.structure_info['c']
    mass = info.atominfos[0].atomData.averageMassAMU()
    p = wak_constants( 'wakabayashi1982_table5.csv' )
    d1, d3 = wak_deltas( p )
    gamma = tsang()[0]
    Ta, cpa, Sa = arblaster()
    print( f'Wakabayashi et al. 1982, Table V: axially symmetric delta1 '
           f'{d1:.2f}, delta3 {d3:.2f} N/m' )
    print( '| delta1, delta3 [N/m] | theta0 | B 295K | B 300K | ' + ' | '.join(
        f'Cv {lo}-{hi}K' for lo, hi in hc_ranges ) + ' | ' + ' | '.join(
            f'S {t:g}K' for t in hc_s_at ) + ' |' )
    for x1, x3 in ( ( 0.0, 0.0 ), ( d1, 0.0 ), ( 0.0, d3 ), ( d1, d3 ) ):
        model = bvk.hcp( a, c, bvk.hcp_table2( a, c, {
            **p, 'delta1' : x1, 'delta3' : x3 } ) )
        Ew = bvk.hcp_mesh_energies( model, mass, 48, 6, 4 )
        E, g = bvk.curve( Ew )
        E, g = compare.full_curve( ( E[0], E[-1] ), g )
        r = np.array( [ compare.cv( E, g, t ) for t in Ta ] ) / (
            cpa - gamma * Ta ) - 1
        rr = [ f'{100 * r[m].mean():+.1f}%' if m.any() else ''
               for m in compare.in_ranges( Ta, hc_ranges ) ]
        rs = [ compare.entropy( E, g, t ) / ( Sa[Ta == t][0] - gamma * t ) - 1
               for t in hc_s_at ]
        print( f'| {x1:.2f}, {x3:.2f} | {compare.theta0( E, g ):.0f}K | '
               + ' | '.join( f'{8 * np.pi**2 * bvk.msd( Ew, mass, t ):.3f}'
                             for t in ( 295, 300 ) ) + ' | '
               + ' | '.join( rr ) + ' | '
               + ' | '.join( f'{100 * x:+.1f}%' for x in rs ) + ' |' )

def kept():
    return compare.old( 'Landolt-Boernstein, kept' )

def sears_b( T ):
    # Model B (Aa^2) of Sears and Shelley (eqs. 14 and 15), above 0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu )

def msd_at( f, T ):
    return NC.createInfo( f'{f};temp={T}K' ).atominfos[0].msd

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'Sc_sg194.ncmat, COD 9010985 (Spedding et al. 1956)', new,
                 '-' ),
               ( 'COD 9008514 (Wyckoff 1963)', cif( 'cod_9008514.cif' ),
                 ':' ),
               ( 'COD 9011704 (Saw et al. 1983, a=3.3088, c=5.2680)',
                 cif( 'cod_9011704.cif' ), '--' ),
               ( 'mp-67 (DFT)', cif( 'mp-67.cif' ), '--' ) ]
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
    ax.set_title( 'Sc at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_msd( plt ):
    T = np.linspace( 5, tmax, 80 )
    b = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, [ msd_at( data_file(), t ) for t in T ], label = kept(),
             **compare.style( kept() ) )
    ax.plot( T, [ msd_at( bvk_file(), t ) for t in T ], label = bvk_label(),
             **compare.style( bvk_label() ) )
    ts = np.linspace( 100, tmax, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Wakabayashi et al. '
             '1971)' )
    ax.errorbar( [ saw['T'] ], [ saw['B'] / b ], [ saw['dB'] / b ],
                 fmt = 'o', ms = 4, color = 'k', capsize = 3,
                 label = compare.measured( 'Saw et al. 1983 (neutron)' ) )
    ax.errorbar( [ krishna['T'] ], [ krishna['B'] / b ],
                 [ krishna['dB'] / b ], fmt = 'D', ms = 4, color = 'k',
                 mfc = 'none', capsize = 3, label = compare.measured(
                     'recommended by Gopi Krishna and Sirdeshmukh 1998' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, tmax )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for d, src in ( ( saw, 'Saw et al.' ),
                    ( krishna, 'Gopi Krishna and Sirdeshmukh' ) ):
        for f, name in ( ( data_file(), 'file' ),
                         ( bvk_file(), 'Wakabayashi et al. 1971' ) ):
            bf = b * msd_at( f, d['T'] )
            print( f'B at {d["T"]}K: {name} {bf:.4f}, {src} {d["B"]}('
                   f'{d["dB"]}), {name}/measured-1 {bf / d["B"] - 1:+.1%} ('
                   f'{( bf - d["B"] ) / d["dB"]:+.1f} sd), Sears and Shelley '
                   f'{sears_b( d["T"] ):.4f} Aa^2' )
    print( f'Saw et al.: Ueq {( 2 * saw["U11"] + saw["U33"] ) / 3:.5f} Aa^2,'
           f' U33/U11 {saw["U33"] / saw["U11"]:.3f}, anisotropy '
           f'{matutils.anisotropy( [ saw["U11"] ] * 2 + [ saw["U33"] ] ):.3f}'
           f'; Gopi Krishna and Sirdeshmukh B_c/B_a '
           f'{krishna["Bc"] / krishna["Ba"]:.3f}' )

def plot_vdos( plt ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for f, lbl in ( ( data_file(), kept() ), ( bvk_file(), bvk_label() ) ):
        E, g = compare.full_vdos( f )
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **compare.style( lbl ) )
        nu = E / 1e-3 / 4.135667696
        k = nu > 0
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.2f} meV, Cv at 100, 200, '
               '298.15K [J/(K mol)]: ' + ', '.join(
                   f"{compare.cv( E, g, t ):.2f}"
                   for t in ( 100, 200, 298.15 ) )
               + f', S at 298.15K {compare.entropy( E, g, 298.15 ):.2f} '
               'J/(K mol), moments <nu^-2> '
               f'{np.trapezoid( g[k] / nu[k]**2, E[k] ):.4f} THz^-2, <nu^2> '
               f'{np.trapezoid( g * nu**2, E ):.2f} THz^2' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def heat_numbers( name, E, g ):
    # Cv of a curve against Cp - gamma T and Cp - gamma0 T of the points of
    # Gerstein et al. (mean per range), entropy against S - gamma T and S -
    # gamma0 T of their Table I, Debye temperatures at 0 K and from Cv, and
    # the same against Arblaster 2013. Printed as rows of tables in
    # markdown. Returns Cv/(Cp - electronic) - 1 at the points of Gerstein
    # et al. and at the rows of Arblaster, by electronic part.
    gamma, th0, dth0 = tsang()
    gamma0 = gamma / ( 1 + lambda_total )
    T, cp = gerstein_points()
    Ts, _, S = gerstein_smoothed()
    cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
    print( f'Debye temperature at 0K: {name} {compare.theta0( E, g ):.1f}K, '
           f'Tsang et al. {th0}+-{dth0}K, gamma {1e3 * gamma:.3f}, gamma0 '
           f'{1e3 * gamma0:.3f} mJ/(K^2 mol)' )
    print( f'| {name}: electronic part | ' + ' | '.join(
        f'Cv {lo}-{hi}K' for lo, hi in hc_ranges ) + ' | ' + ' | '.join(
            f'S {t:g}K' for t in hc_s_at ) + ' |' )
    res = {}
    for lbl, gm in ( ( 'gamma T', gamma ), ( 'gamma0 T', gamma0 ) ):
        r = cv / ( cp - gm * T ) - 1
        rr = [ r[m].mean() for m in compare.in_ranges( T, hc_ranges ) ]
        rs = [ compare.entropy( E, g, t ) / ( S[t == Ts][0] - gm * t ) - 1
               for t in hc_s_at ]
        print( f'| {lbl} | ' + ' | '.join( f'{100 * x:+.1f}%'
                                          for x in ( *rr, *rs ) ) + ' |' )
        res[lbl] = r
    for t in ( 20, 30, 40, 60, 100, 200, 300 ):
        k = np.argmin( abs( T - t ) )
        th = [ compare.debye_from_cv( [ T[k] ], [ c ] )[0] for c in (
            cv[k], cp[k] - gamma * T[k], cp[k] - gamma0 * T[k] ) ]
        print( f'Debye temperature from Cv at {T[k]:.1f}K: {name} '
               f'{th[0]:.0f}K, Cp - gamma T {th[1]:.0f}K, Cp - gamma0 T '
               f'{th[2]:.0f}K' )
    # The same against Arblaster 2013 (rows from 5 K, ranges with their
    # lower limit).
    Ta, cpa, Sa = arblaster()
    cva = np.array( [ compare.cv( E, g, t ) for t in Ta ] )
    resa = {}
    for lbl, gm in ( ( 'gamma T', gamma ), ( 'gamma0 T', gamma0 ) ):
        k = Ta >= ( 20 if lbl == 'gamma0 T' else 0 )
        r = cva[k] / ( cpa[k] - gm * Ta[k] ) - 1
        rr = [ f'{100 * r[m].mean():+.1f}%' if m.any() else ''
               for m in compare.in_ranges( Ta[k], hc_ranges ) ]
        rs = [ compare.entropy( E, g, t ) / ( Sa[Ta == t][0] - gm * t ) - 1
               for t in hc_s_at ]
        print( f'| Arblaster, {lbl} | ' + ' | '.join( rr ) + ' | '
               + ' | '.join( f'{100 * x:+.1f}%' for x in rs ) + ' |' )
        print( f'Arblaster, {lbl}: Cv/(Cp - electronic)-1 at', ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( Ta[k], r,
                                                      strict = True ) ) )
        resa[lbl] = ( Ta[k], r )
    for t in ( 5, 10, 15, 20, 30, 40, 60, 100 ):
        k = Ta == t
        th = compare.debye_from_cv( [ t ] * 3, [
            cva[k][0], cpa[k][0] - gamma * t, cpa[k][0] - gamma0 * t ] )
        print( f'Arblaster, Debye temperature from Cv at {t}K: {name} '
               f'{th[0]:.0f}K, Cp - gamma T {th[1]:.0f}K, Cp - gamma0 T '
               f'{th[2]:.0f}K' )
    return res, resa

def plot_heat( plt ):
    # heat_numbers for the file and the curve of Wakabayashi et al. 1971,
    # Gerstein et al. (smoothed, Table I) against Arblaster, and the plot:
    # Debye temperatures from Cv of both curves, the deviations of the
    # file (points) and of the curve of Wakabayashi et al. 1971 (line,
    # against Arblaster less gamma T).
    gamma, th0, dth0 = tsang()
    gamma0 = gamma / ( 1 + lambda_total )
    T, cp = gerstein_points()
    Ts, _, S = gerstein_smoothed()
    Ta, cpa, Sa = arblaster()
    E, g = compare.full_vdos( data_file() )
    res, resa = heat_numbers( 'file', E, g )
    Eb, gb = compare.full_vdos( bvk_file() )
    _, resb = heat_numbers( 'Wakabayashi et al. 1971', Eb, gb )
    _, cps, _ = gerstein_smoothed()
    print( 'Gerstein (Table I)/Arblaster-1 in Cp at', ' '.join(
        f'{t:g}K {100 * ( c / cpa[Ta == t][0] - 1 ):+.1f}%'
        for t, c in zip( Ts, cps, strict = True ) if t in Ta ) )
    # gamma0 T only from 20 K, above the range of the fit of gamma.
    kk = { 'gamma T' : T >= 0, 'gamma0 T' : T >= 20 }
    Tc = np.geomspace( 1, 350, 80 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Tc, compare.debye_from_cv(
        Tc, [ compare.cv( E, g, t ) for t in Tc ] ), label = kept(),
                 **compare.style( kept() ) )
    axs[0].plot( Tc, compare.debye_from_cv(
        Tc, [ compare.cv( Eb, gb, t ) for t in Tc ] ), label = bvk_label(),
                 **compare.style( bvk_label() ) )
    axs[1].plot( *resb['gamma T'][:1], 100 * resb['gamma T'][1],
                 label = f'{bvk_label()}, against Arblaster 2013, gamma T',
                 **compare.style( bvk_label() ) )
    for gm, mk, lbl, lo in ( ( gamma, 'o', 'gamma T', 15 ),
                             ( gamma0, 's', 'gamma T/(1 + lambda)', 20 ) ):
        k = ( lo <= T ) & ( T <= 120 )
        axs[0].plot( T[k], compare.debye_from_cv( T[k], cp[k] - gm * T[k] ),
                     mk, color = 'k', ms = 2.5, mfc = 'none',
                     label = compare.measured(
                         f'Gerstein et al. 1971, Cp - {lbl}' ) )
    for ( lbl, gm ), mk, txt in zip( ( ( 'gamma T', gamma ),
                                       ( 'gamma0 T', gamma0 ) ), ( '^', 'v' ),
                                     ( 'gamma T', 'gamma T/(1 + lambda)' ),
                                     strict = True ):
        Tr, r = resa[lbl]
        k = Tr <= 120
        axs[0].plot( Tr[k], compare.debye_from_cv(
            Tr[k], cpa[np.isin( Ta, Tr[k] )] - gm * Tr[k] ), mk, color = 'k',
                     ms = 3, mfc = 'none', label = compare.measured(
                         f'Arblaster 2013 (evaluation), Cp - {txt}' ) )
        axs[1].plot( Tr, 100 * r, mk, color = 'k', ms = 3, mfc = 'none',
                     label = 'file against Arblaster 2013, electronic part '
                     f'{lbl}' )
        axs[2].plot( Tr[Tr >= 10], 100 * ( np.array(
            [ compare.entropy( E, g, x ) for x in Tr[Tr >= 10] ] )
            / ( Sa[np.isin( Ta, Tr[Tr >= 10] )] - gm * Tr[Tr >= 10] ) - 1 ),
                     mk + '-', color = 'k', ms = 3, mfc = 'none', lw = 0.5 )
    axs[0].errorbar( [ 1.5 ], [ th0 ], [ dth0 ], fmt = 'D', color = 'k',
                     ms = 4, label = compare.measured(
                         'Tsang et al. 1985, at 0 K (fit 1 to 20 K)' ) )
    axs[0].set_ylim( 250, 420 )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    for ( lbl, r ), mk in zip( res.items(), ( 'o', 's' ), strict = True ):
        axs[1].plot( T[kk[lbl]], 100 * r[kk[lbl]], mk, color = 'k', ms = 2.5,
                     mfc = 'none',
                     label = 'file against Gerstein et al., electronic part '
                     f'{lbl}' )
    axs[1].set_ylabel( 'Cv against\nCp less electronic [%]' )
    axs[1].set_ylim( -30, 30 )
    axs[1].legend( frameon = False, fontsize = 6.5 )
    for gm, mk, lo in ( ( gamma, 'o', 10 ), ( gamma0, 's', 20 ) ):
        k = Ts >= lo
        axs[2].plot( Ts[k], 100 * ( np.array( [ compare.entropy( E, g, t )
                                                for t in Ts[k] ] )
                                    / ( S[k] - gm * Ts[k] ) - 1 ), mk + '-',
                     color = 'k', ms = 2.5, mfc = 'none', lw = 0.5 )
    axs[2].set_ylabel( 'S against S\nless electronic [%]' )
    axs[2].set_ylim( -30, 30 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 400 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'heatcapacity.svg' )

wak_directions = { '(0,0,z) x 2pi/c' : '[00xi]',
                   '(z,0,0) x 4pi/(sqrt3 a)' : '[xi00]',
                   '(z,z,0) x 4pi/a' : '[xixi0]' }
datalib_directions = { '[00xi]' : 'Gamma-A', '[xi00]' : 'Gamma-M',
                       '[xixi0]' : 'Gamma-K-M' }
THZ_MEV = 4.135667696

def wak_points():
    # Table II of Wakabayashi et al. 1971: (direction, branch as printed,
    # branch as in bvk.hcp_match, xi, energy, error), energies in meV.
    out = []
    for r in table( 'wakabayashi1971_table2.csv' ):
        b = r['branch']
        pol = b[b.index( '(' ) + 1:-1].replace( 'perp', '(perp)' ).replace(
            'par', '(par)' )
        out.append( ( wak_directions[r['q_vector']], b, pol,
                      float( r['zeta'] ), THZ_MEV * float( r['nu_THz'] ),
                      THZ_MEV * float( r['err_nu_THz'] ) ) )
    return out

def sound_velocities( model ):
    # Sound velocities (m/s) of the model from the slope of the acoustic
    # branches at xi = 0.002 against those of the elastic constants at 298
    # K of Table I of Wakabayashi et al. 1971 (density of the cell): along
    # [001] LA sqrt(c33/rho), TA sqrt(c44/rho), along [100] LA sqrt(c11/rho),
    # TA(par) sqrt(c66/rho), TA(perp) sqrt(c44/rho). Printed.
    a, c = bvkmodel.cell
    m = bvkmodel.mass()
    rho = 2 * m * bvk.AMU / ( np.sqrt( 3 ) / 2 * a * a * c * 1e-30 )
    e = { r['property'].split()[0] : 1e11 * float( r['value'] )
          for r in table( 'wakabayashi1971_table1.csv' )
          if r['property'].startswith( 'c' ) and r['property'] != 'c' }
    meas = { ( '[00xi]', 'LA' ) : e['c33'], ( '[00xi]', 'TA' ) : e['c44'],
             ( '[xi00]', 'LA' ) : e['c11'], ( '[xi00]', 'TA(par)' ) : e['c66'],
             ( '[xi00]', 'TA(perp)' ) : e['c44'] }
    for d in ( '[00xi]', '[xi00]' ):
        xi = np.array( [ 0.001, 0.002 ] )
        q = np.linalg.norm( bvk.hcp_q( model, d, xi[1:] ) ) * 1e10
        for b, E in bvk.hcp_bands( model, m, d, xi ).items():
            if b[1] != 'A':
                continue
            v = E[1] * bvk.MEV / bvk.HBAR / q
            w = np.sqrt( meas[( d, b )] / rho )
            print( f'Sound velocity {b} {d}: model {v:.0f}, elastic constants '
                   f'at 298K {w:.0f} m/s, {v / w - 1:+.1%}' )

def plot_dispersion( plt ):
    # The model of Wakabayashi et al. 1971 against their Table II: rms per
    # branch (printed), branches and points (plotted), sound velocities.
    model, m = bvkmodel.wak_model(), bvkmodel.mass()
    pts = wak_points()
    E = np.array( [ p[4] for p in pts ] )
    x = bvk.hcp_match( model, m, [ ( p[0], p[2], p[3], p[4] )
                                   for p in pts ] ) / E - 1
    print( f'Wakabayashi et al. 1971 at 295K: model/measured-1 rms '
           f'{np.sqrt( ( x**2 ).mean() ):.2%}, mean {x.mean():+.2%} '
           f'({len( pts )} points)' )
    for b in dict.fromkeys( ( p[0], p[1] ) for p in pts ):
        k = np.array( [ ( p[0], p[1] ) == b for p in pts ] )
        print( f'  {b[1]} {b[0]}: rms {np.sqrt( ( x[k]**2 ).mean() ):.1%}, '
               f'mean {x[k].mean():+.1%} ({k.sum()} points), largest '
               f'{x[k][np.argmax( np.abs( x[k] ) )]:+.1%}' )
    sound_velocities( model )
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 3.8 ), sharey = True,
                             layout = 'constrained' )
    for ax, d in zip( axs, datalib_directions, strict = True ):
        xi = np.linspace( 0.005, 0.5, 100 )
        for i, ( b, Eb ) in enumerate( bvk.hcp_bands( model, m, d, xi
                                                      ).items() ):
            ax.plot( xi, Eb, color = f'C{i}', lw = 1, label = b )
        p = [ q for q in pts if q[0] == d ]
        ax.errorbar( [ q[3] for q in p ], [ q[4] for q in p ],
                     [ q[5] for q in p ], fmt = 'o', ms = 3, color = 'k',
                     lw = 0.5, label = compare.measured(
                         'Wakabayashi et al. 1971, 295 K' ) )
        ax.set_title( f'{datalib_directions[d]} {d.replace( "xi", "ξ" )}' )
        ax.set_xlabel( 'ξ [r.l.u.]' )
        ax.set_xlim( 0, 0.5 )
        ax.legend( frameon = False, fontsize = 5.5 )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, None )
    fig.suptitle( 'Lines: model of Wakabayashi et al. 1971, Table III '
                  '(fitted at 295 K, not adopted)', fontsize = 8 )
    plots.save( fig, 'dispersion.svg' )

def uij_effect():
    # Bragg and total cross sections at 293.15K with the uij shapes
    # measured, against the isotropic file (NCrystal scales the shape to the
    # msd of the VDOS).
    shapes = ( ( 'Saw et al. 1983', saw['U11'], saw['U33'] ),
               ( 'Gopi Krishna and Sirdeshmukh 1998', krishna['Ba'],
                 krishna['Bc'] ) )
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
    Em = np.geomspace( 5e-6, 30, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'Sc_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = compare.exfor( s )[:2]
        sel = E < 30
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, 5e-4 ), ( 0.02, 0.1 ), ( 0.1, 2.5 ),
                        ( 2.5, 6 ), ( 6, 30 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.2 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

validation = """
# Validation of Sc_sg194.ncmat against measured total cross sections, heat
# capacities, Debye-Waller factors and phonon dispersion, and evaluated heat
# capacities and entropies.

[[datafile]]
file = "Sc_sg194_bvk_wakabayashi1971.ncmat"
label = "Wakabayashi et al. 1971, Table III, calculated"
reason = "The VDOS calculated from the force constants that Wakabayashi et \
al. 1971 fitted to the dispersion at 295 K (Table III), the model from \
which the curve of Sc_sg194.ncmat (Landolt-Boernstein) comes. It is within \
3.6% (rms) of the 132 frequencies measured, and its Debye temperature at 0 \
K is 350 K against 345.3(1.0) K measured (Sc_sg194.ncmat 386 K), but its \
heat capacity is 5 to 14% above that of Arblaster 2013 less gamma T from \
10 to 30 K (Sc_sg194.ncmat 15% below to 9% above), and its B at 300 K is \
0.778 Aa^2, 14% above the neutron value of Saw et al. 1983 (Sc_sg194.ncmat \
10%)."
extra = true

[[plot]]
kind = "total_xs"
cfg = [""]
comment = "Wilson 1967 agrees within 2% from 0.02 to 2.5 eV and is 1 to 2% \
below from 2.5 to 6 eV, where interference with the resonances of Sc, which \
NCrystal does not describe, sets in. Dilg and Mannhart \
1974 measured at micro-eV energies, where absorption dominates: within 3%. \
Koester et al. 1993 (5 to 6% below at 1.26 and 5.19 eV) used metal with \
3.3 wt% W and 2.2 wt% Ta from the containers, and Pattenden 1955 (shown on \
request, per Sc atom from Sc2O3 powder, below 0.13 eV with the Bragg edges \
of the oxide) is from 3% below to 11% above at 0.02 to 6 eV."
xmin = 1e-05
xmax = 10

[[plot.data]]
exfor = "10488003"

[[plot.data]]
exfor = "20965002"

[[plot.data]]
exfor = "22241010"

[[plot.data]]
exfor = "21280002"
extra = true

[[plot.data]]
exfor = "21280003"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Measured points of Gerstein et al. 1971 (accuracy 1% at 20 K, 0.2% \
from 40 to 300 K, the point at 48.8 K, 10% below the other series, left \
out), less the electronic part. Tsang et al. 1985 found gamma = 10.334(11) \
mJ/(K^2 mol) from 1 to 20 K, enhanced by a factor 1 + lambda = 2.90 (mostly \
spin fluctuations). The enhancement need not hold at higher temperatures, so \
gamma is taken from gamma/2.90 to gamma: at 100 K this changes Cp - gamma T \
by 4.3%, at 300 K by 9%, more than the differences tested. Sc_sg194.ncmat \
is 7% above Cp - gamma T from 20 to 30 K, and from 30 to 350 K it lies \
between the two limits (+1.8 to +4.5% against Cp - gamma T, -2.5 to -3.4% \
against Cp - gamma T/2.90). Its Debye temperature at 0 K is 386 K, against \
345.3(1.0) K of Tsang et al. 1985 (352.2 K selected by Arblaster 2013): \
below 15 K its Cv is too low, by 26% at 5 K and 15% at 10 K against the \
selected heat capacity of Arblaster 2013 (an evaluation, from the \
measurements of Swenson 1996 below 110 K and Gerstein et al.), which \
agrees with the smoothed values of Gerstein et al. within 0.6% from 15 to \
298 K. The VDOS calculated from the force constants of Wakabayashi et al. \
1971 (extra data file) has a Debye temperature at 0 K of 350 K and is \
within 1.5% of Arblaster 2013 less gamma T at 5 K, but 5 to 14% above it \
from 10 to 30 K."
xmin = 5
xmax = 350

[[plot.data]]
literature = "arblaster2013_sc"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot.data]]
literature = "gerstein1971_sc"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy of the smoothed heat capacity of Gerstein et al. 1971 \
(34.78(20) J/(K mol) at 298.15 K), less the electronic part as for the \
heat capacity. Sc_sg194.ncmat is 2.9% above S - gamma T and 3.3% below S - \
gamma T/2.90 at 298 K: the uncertain electronic part leaves the entropy \
untested there. The selected entropy of Arblaster 2013 (34.763 J/(K mol) at \
298.15 K) gives the same numbers within 0.2% from 50 K, and shows the curve \
19% below S - gamma T at 10 K."
xmin = 10
xmax = 350

[[plot.data]]
literature = "arblaster2013_sc_entropy"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot.data]]
literature = "gerstein1971_sc_entropy"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Room temperature Debye-Waller factors: Saw et al. 1983 measured \
B = 0.68(2) Aa^2 by neutron diffraction on a single crystal (in the basal \
plane 0.0083(2) Aa^2, along c 0.0094(3) Aa^2), Gopi Krishna and Sirdeshmukh \
1998 recommend B = 0.72(1) Aa^2 from X-ray diffraction. Sc_sg194.ncmat is \
10% above the first and 2% above the second, the VDOS calculated from the \
force constants of Wakabayashi et al. 1971 (extra data file) 14% and 6%. \
Phonon energies about 5% higher would match the neutron value."
xmin = 5
xmax = 1610

[[plot.data]]
literature = "saw1983_sc"
element = "Sc"

[[plot.data]]
literature = "gopikrishna1998_sc"
element = "Sc"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-A", "Gamma-M", "Gamma-K-M"]
direction_vectors = {{ "Gamma-A" = [0, 0, 1], "Gamma-M" = [1, 0, 0], \
"Gamma-K-M" = [1, 1, 0] }}
comment = "Phonon frequencies measured by inelastic neutron scattering at \
295 K by Wakabayashi et al. 1971, along (0,0,xi), (xi,0,0) and (xi,xi,0) \
(K at xi=1/3), and the branches of their Born-von Karman model fitted to \
them, the source of the curve of Sc_sg194.ncmat. The model is within 3.6% \
(rms) of the 132 frequencies, 0.8 to 3.5% per branch except the TA branch \
polarised in the basal plane along (xi,0,0), 8.5% low on average (16% at \
most). Its sound velocities are within 1.3% of those of the elastic \
constants at 298 K except LA along c, 8% low (the measured LA branch is \
also below the slope of c33)."

[[plot.data]]
literature = "wakabayashi1971_sc"

[[plot.data]]
literature = "wakabayashi1971_sc_model"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.005 in xi, smooth by construction."
branch_reason = "Branches are followed through crossings by the overlap of \
the eigenvectors at successive xi and named by their polarisation near \
Gamma, checked as eigenvectors of the dynamical matrix: L along the wave \
vector, T across it (two equal branches along Gamma-A), T(par) across it \
in the basal plane and T(perp) along c, A the lower and O the upper of \
each pair, as in the publication."
vdos_of_datafile = "Sc_sg194_bvk_wakabayashi1971.ncmat"
"""

GERSTEIN = ref( [ 'B.C.Gerstein', 'W.A.Taylor', 'W.D.Schickell',
                  'F.H.Spedding' ], 'Heat capacity of scandium from 6 to '
                '350 K', 'Journal of Chemical Physics 54 (1971) 4723-4728',
                1971, gerstein_doi )

def datalib():
    gamma = tsang()[0]
    compare.export_validation( fn, validation.format(
        g = gamma, g0 = gamma / ( 1 + lambda_total ), tsang = tsang_doi ) )
    ARB = ref( [ 'J.W.Arblaster' ], 'Selected values of the thermodynamic '
               'properties of scandium, yttrium, and the lanthanide elements',
               'Handbook on the Physics and Chemistry of Rare Earths 43 (2013) '
               '321-565', 2013, arblaster_doi )
    Ta, cpa, Sa = arblaster()
    compare.export_literature(
        'arblaster2013_sc', ARB, 'Selected heat capacity of scandium from 5 '
        'to 298.15 K, Table 8 of the publication: an evaluation, from the '
        'equations of Swenson 1996 (measurements from 1 to 110 K) combined '
        'with the measurements of Gerstein et al. 1971. The electronic part '
        'is included.', 'heat_capacity',
        [ { 'temperatures_K' : Ta, 'cp_J_per_K_mol' : cpa } ] )
    k = Ta >= 10
    compare.export_literature(
        'arblaster2013_sc_entropy', ARB, 'Selected entropy of scandium from '
        '10 to 298.15 K, Table 8 of the publication (an evaluation, from the '
        'selected heat capacity). The electronic part is included.',
        'entropy', [ { 'temperatures_K' : Ta[k], 's_J_per_K_mol' : Sa[k] } ] )
    T, cp = gerstein_points()
    compare.export_literature(
        'gerstein1971_sc', GERSTEIN,
        'Heat capacity of scandium measured by adiabatic calorimetry from 4.5'
        ' to 349 K, all points of Table II of the publication (14 series)'
        f' except the one at {gerstein_outlier} K (5.554 J/(K mol)), 10% below'
        ' the points of the other series around it. Sample of 0.10 at.%'
        ' impurities (300 at. ppm Fe). Stated accuracy 0.2% from 40 to 300 K,'
        ' 1% at 20 K, 2% at 10 K and 10% at 6 K.', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )
    Ts, _, S = gerstein_smoothed()
    k = Ts >= 10
    compare.export_literature(
        'gerstein1971_sc_entropy', GERSTEIN,
        'Entropy of scandium from 10 to 350 K, Table I of the publication'
        ' (from the smoothed heat capacity, extrapolated below 6 K).',
        'entropy', [ { 'temperatures_K' : Ts[k], 's_J_per_K_mol' : S[k] } ] )
    compare.export_literature(
        'saw1983_sc', ref( [ 'C.K.Saw', 'B.J.Beaudry', 'C.Stassis' ],
                           'Location of deuterium in alpha-scandium',
                           'Physical Review B 27 (1983) 7013-7017', 1983,
                           '10.1103/PhysRevB.27.7013' ),
        'Isotropic Debye-Waller factor B of pure scandium at room '
        'temperature (300 K in the figures of the publication), measured by '
        'neutron diffraction on a single crystal (40 reflexions), from '
        'Table II of the publication. The mean squared displacements there '
        'are 0.0083(2) Aa^2 in the basal plane and 0.0094(3) Aa^2 along c.',
        'debye_waller_b',
        [ { 'temperatures_K' : [ saw['T'] ], 'b_AA2' : [ saw['B'] ],
            'b_err_AA2' : [ saw['dB'] ] } ] )
    compare.export_literature(
        'gopikrishna1998_sc', ref( [ 'N.Gopi Krishna', 'D.B.Sirdeshmukh' ],
                                   'Compilation of temperature factors of '
                                   'hexagonal close packed elements',
                                   'Acta Crystallographica A54 (1998) '
                                   '513-514', 1998,
                                   '10.1107/S0108767398004176' ),
        'Debye-Waller factor B of scandium at room temperature (295(3) K), '
        'the mean value recommended in Table 1 of the publication (B_a '
        '0.72(1), B_c 0.73(1) Aa^2), from the X-ray diffraction study of '
        'Gopikrishna et al. 1988, corrected for thermal diffuse scattering.',
        'debye_waller_b',
        [ { 'temperatures_K' : [ krishna['T'] ], 'b_AA2' : [ krishna['B'] ],
            'b_err_AA2' : [ krishna['dB'] ] } ] )
    compare.export_datafile( fn_bvk )
    datalib_dispersion()

WAK1971 = ref( [ 'N.Wakabayashi', 'S.K.Sinha', 'F.H.Spedding' ],
               'Phonon spectrum of scandium metal by inelastic scattering of '
               'neutrons', 'Physical Review B 4 (1971) 2398-2405', 1971,
               '10.1103/PhysRevB.4.2398' )

def datalib_dispersion():
    pts = wak_points()
    series = []
    for d, b in dict.fromkeys( ( p[0], p[1] ) for p in pts ):
        p = [ q for q in pts if ( q[0], q[1] ) == ( d, b ) ]
        series.append( { 'temperature_K' : 295.0,
                         'direction' : datalib_directions[d], 'branch' : b,
                         'xi' : [ q[3] for q in p ], 'frequency_THz' : [
                             round( q[4] / THZ_MEV, 3 ) for q in p ],
                         'frequency_err_THz' : [
                             round( q[5] / THZ_MEV, 3 ) for q in p ] } )
    compare.export_literature(
        'wakabayashi1971_sc', WAK1971, 'Phonon frequencies of hcp scandium at '
        '295 K measured by inelastic neutron scattering (triple axis) on a '
        'single crystal of about 3.5 cm3, with the errors printed, Table II '
        'of the publication, along (0,0,xi) (Gamma-A), (xi,0,0) (Gamma-M) and '
        '(xi,xi,0) (Gamma-K-M), xi in reciprocal lattice units, branch labels '
        'as published (perp: polarised along c, par: in the basal plane).',
        'dispersion', series )
    model, m = bvkmodel.wak_model(), bvkmodel.mass()
    xi = np.round( np.arange( 0, 0.5 + 1e-9, 0.005 ), 3 )
    series = []
    for d, name in datalib_directions.items():
        B = bvk.hcp_bands( model, m, d, np.r_[1e-4, xi[1:]] )
        series += [ { 'temperature_K' : 295.0, 'direction' : name,
                      'branch' : b, 'xi' : xi, 'frequency_THz' : np.round(
                          np.r_[0 if b[1] == 'A' else E[0], E[1:]] / THZ_MEV,
                          4 ) } for b, E in B.items() ]
    compare.export_literature(
        'wakabayashi1971_sc_model', WAK1971, 'Phonon branches of hcp scandium '
        'calculated from the sixth neighbour modified axially symmetric force '
        'constants (Table III of the publication) fitted to the phonons '
        'measured at 295 K, for a=3.309 and c=5.2733 Aa and the natural mass, '
        'along Gamma-A, Gamma-M and Gamma-K-M, at steps of 0.005 in xi.',
        'dispersion', series, calculated = True )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( f'Sc_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
           f'293.15K {info.atominfos[0].msd:.5f} Aa^2' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_heat( plt )
    plot_dispersion( plt )
    uij_effect()
    plot_xs_exfor( plt )
    wak_ti_check()
    wak_numbers()
    datalib()
    summary()

if __name__ == '__main__':
    main()
