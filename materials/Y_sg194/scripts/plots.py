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
# and entropy against the calorimetry of Jennings et al. 1960 and Cetas et al.
# 1969 and the evaluation of Arblaster 2013, total cross
# sections against EXFOR, and the effect of the anisotropic displacements
# measured, for the file and the proposed output/Y_sg194.ncmat (VDOS of the
# Born-von Karman model of Sinha et al. 1970), and that model against the
# dispersion they measured, and its displacements along a and c. Also the
# files for ncrystal-datalib, written
# for the proposed file. NIST-JANAF has no Y, and the Materials Project no
# phonons of Y. Printed: the Born-von Karman model of Wakabayashi et al.
# 1982 against the same data (no data file made, see README.md).

import csv

import bvkmodel
import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import bvk, compare, matutils, plots

THZ_MEV = 4.135667696   # meV per THz

el = 'Y'
tmax = 1751
# N. Gopi Krishna and D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513,
# Table 1 (recommended at 295(3) K, from Gopikrishna et al. 1986): B_a
# 0.83(2), B_c 0.80(3), mean 0.82(2) Aa^2.
krishna = { 'T' : 295, 'Ba' : 0.83, 'Bc' : 0.80, 'B' : 0.82, 'dB' : 0.02 }
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Y:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the phonon spectrum of Sinha
# et al. 1970.
sears = ( 88.906, 4.76, 228, 3.454, 0.503 )
# Heat capacity. Jennings et al. 1960 (input/jennings1960_table1.csv): the
# smoothed Cp and S of Table I from 15 K (the lowest measured temperature,
# below extrapolated). Tsang et al. 1985 (input/tsang1985_table7.csv): gamma
# (J/(K^2 mol)) and the Debye temperature at 0 K (K), fitted from 1 to 20
# K, and (p. 242) the total enhancement lambda_total = 0.74 of gamma (0.44
# from spin fluctuations, 0.30 from phonons). gamma0 = gamma/(1 +
# lambda_total): the electronic heat capacity lies between gamma0 T and
# gamma T where the enhancement fades (from 20 K, above the fit of gamma).
# J. W. Arblaster, Handbook on the Physics and Chemistry of Rare Earths 43
# (2013) 321 (input/arblaster2013_table20.csv): selected Cp and S from 5 to
# 298.15 K, based on Tsang et al. 1985 and Berezovskii et al. 1989, less the
# same electronic part. T. C. Cetas, J. C. Holste and C. A. Swenson, Phys.
# Rev. 182 (1969) 679 (input/cetas1969_table8.csv): smoothed Cp from 1 to 26
# K of two analyses of a 99.5% sample with magnetic impurities, each less its
# own a1 T (Table VII, input/cetas1969_table7.csv), as for the Debye
# temperatures of their Table VIII. Rows are compared in the ranges (K)
# below, the entropy at the temperatures (K) below.
jennings_tmin = 15
lambda_total = 0.74
hc_ranges = ( ( 1, 5 ), ( 5, 10 ), ( 10, 15 ), ( 15, 20 ), ( 20, 30 ),
              ( 30, 60 ), ( 60, 100 ), ( 100, 200 ), ( 200, 340 ) )
hc_s_at = ( 20, 50, 100, 298.15 )
jennings_doi = '10.1063/1.1731516'
arblaster_doi = '10.1016/B978-0-444-59536-2.00005-2'
cetas_doi = '10.1103/PhysRev.182.679'
tsang_doi = '10.1103/PhysRevB.31.235'
exfor_sets = ( ( '11886007', 'Rustad et al. 1966' ),
               ( '11634004', 'Schmunk et al. 1960' ),
               ( '11788005', 'Seth et al. 1958' ),
               ( '21842022', 'Koester et al. 1981' ) )

# N. Wakabayashi, R. H. Scherm and H. G. Smith, Phys. Rev. B 25 (1982) 5122:
# third-neighbour Born-von Karman model of Y (Table V, input/), without
# delta1 and delta3, which the paper does not give (not determinable from
# the symmetry directions, p. 5128). Its VDOS is computed with both zero and
# with the values of axially symmetric bonds (wak_deltas), to show how much
# they matter.

def data_file():
    return matutils.subdir( 'results' ) / fn

def proposed_file():
    return matutils.subdir( 'output' ) / fn

def proposed():
    return compare.proposed( 'Sinha et al. 1970, Born-von Karman model '
                             '(295 K)' )

def curves():
    # (label, path) of the file and the proposed file.
    return ( ( kept(), data_file() ), ( proposed(), proposed_file() ) )

def table( name ):
    # Rows (dicts) of a CSV file in input/, comment lines left out.
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def tsang():
    # gamma (J/(K^2 mol)) and the Debye temperature at 0 K (K) with its
    # error, of Table VII (this study).
    r = next( r for r in table( 'tsang1985_table7.csv' )
              if r['reference'] == 'this study' )
    th, dth = r['theta_D_K'].split( '+-' )
    return ( 1e-3 * float( r['gamma_mJ_per_K2_mol'].split( '+-' )[0] ),
             float( th ), float( dth ) )

def jennings():
    # T (K), Cp and S (J/(K mol)) of Table I from jennings_tmin.
    rows = [ r for r in table( 'jennings1960_table1.csv' )
             if float( r['T_K'] ) >= jennings_tmin ]
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def arblaster():
    # T (K), Cp and S (J/(K mol)) of Table 20 of Arblaster 2013.
    rows = table( 'arblaster2013_table20.csv' )
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def cetas():
    # T (K), and for the first and second analysis Cp (J/(K mol)) and a1
    # (J/(K^2 mol)) of Tables VIII and VII of Cetas et al. 1969.
    rows = table( 'cetas1969_table8.csv' )
    a1 = next( r for r in table( 'cetas1969_table7.csv' )
               if r['coefficient'] == 'a1' )
    T = np.array( [ float( r['T_K'] ) for r in rows ] )
    return T, { k : ( 1e-3 * np.array( [ float( r[f'{k}_Cp'] )
                                         for r in rows ] ),
                      1e-3 * float( a1[f'{k}_fit_4_10K'] ) )
                for k in ( 'first', 'second' ) }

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

def wak_numbers():
    # The model of Table V for delta1, delta3 zero and of axially symmetric
    # bonds: theta0, B at the temperature of the measured displacements, Cv
    # against Cp - gamma T of Arblaster 2013 (mean per range from 5 K),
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
    print( '| delta1, delta3 [N/m] | theta0 | B 295K | ' + ' | '.join(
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
               f'{8 * np.pi**2 * bvk.msd( Ew, mass, krishna["T"] ):.3f} | '
               + ' | '.join( rr ) + ' | '
               + ' | '.join( f'{100 * x:+.1f}%' for x in rs ) + ' |' )

def kept():
    return compare.old( 'Landolt-Boernstein' )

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
    curves = [ ( 'Y_sg194.ncmat, COD 9010984 (Spedding et al. 1956)', new,
                 '-' ),
               ( 'COD 9008521 (Wyckoff 1963)', cif( 'cod_9008521.cif' ),
                 ':' ),
               ( 'mp-112 (DFT)', cif( 'mp-112.cif' ), '--' ) ]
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
    ax.set_title( 'Y at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for lbl, f in curves():
        E, g = compare.full_vdos( f )
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **compare.style( lbl ) )
        k = E <= 5e-3
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.2f} meV, fraction of modes '
               f'below 5 meV {np.trapezoid( g[k], E[k] ):.4f}, Cv at 20, 100,'
               ' 200, 298.15K [J/(K mol)]: ' + ', '.join(
                   f'{compare.cv( E, g, t ):.2f}' for t in ( 20, 100, 200,
                                                           298.15 ) )
               + f', S at 298.15K {compare.entropy( E, g, 298.15 ):.2f} '
               'J/(K mol)' )
    E, g = compare.full_vdos( data_file() )
    Ep, gp = compare.full_vdos( proposed_file() )
    k = E >= 5e-3
    d = np.abs( np.interp( E[k], Ep, gp ) - g[k] ).mean() / g.max()
    print( f'Shapes above 5 meV: mean |difference| {d:.2%} of the peak of '
           'the file' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    T = np.linspace( 5, tmax, 80 )
    b = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for lbl, f in curves():
        ax.plot( T, [ msd_at( f, t ) for t in T ], label = lbl,
                 **compare.style( lbl ) )
    ts = np.linspace( 60, tmax, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Sinha et al. 1970)' )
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
    for lbl, f in curves():
        bf = b * msd_at( f, krishna['T'] )
        print( f'B at {krishna["T"]}K, {lbl}: {bf:.4f}, Gopi Krishna and '
               f'Sirdeshmukh {krishna["B"]}({krishna["dB"]}), '
               f'/measured-1 {bf / krishna["B"] - 1:+.1%} '
               f'({( bf - krishna["B"] ) / krishna["dB"]:+.1f} sd), Sears '
               f'and Shelley {sears_b( krishna["T"] ):.4f} Aa^2; B_c/B_a '
               f'{krishna["Bc"] / krishna["Ba"]:.3f}' )

def plot_heat( plt ):
    # Cv of the curves against Cp - gamma T and Cp - gamma0 T of Jennings
    # et al. and of Arblaster (mean per range), against Cp - a1 T of the
    # two analyses of Cetas et al., entropy against S - gamma T and S -
    # gamma0 T, Debye temperatures at 0 K and from Cv, and the sets against
    # each other. Printed as rows of tables in markdown, and plotted (the
    # deviations for the proposed curve).
    gamma, th0, dth0 = tsang()
    gamma0 = gamma / ( 1 + lambda_total )
    Tj, cpj, Sj = jennings()
    Ta, cpa, Sa = arblaster()
    Tc, ce = cetas()
    print( '| curve | set, electronic part | ' + ' | '.join(
        f'Cv {lo}-{hi}K' for lo, hi in hc_ranges ) + ' | ' + ' | '.join(
            f'S {t:g}K' for t in hc_s_at ) + ' |' )
    vd = {}
    for name, f in curves():
        E, g = compare.full_vdos( f )
        vd[name] = ( E, g )
        def cvc( T, E = E, g = g ):
            return np.array( [ compare.cv( E, g, t ) for t in T ] )
        def sc( T, E = E, g = g ):
            return np.array( [ compare.entropy( E, g, t ) for t in T ] )
        print( f'Debye temperature at 0K: {name} '
               f'{compare.theta0( E, g ):.1f}K, Tsang et al. {th0}+-{dth0}K,'
               f' gamma {1e3 * gamma:.3f}, gamma0 {1e3 * gamma0:.3f} '
               'mJ/(K^2 mol)' )
        rows = []
        for src, T, cp, S in ( ( 'Jennings', Tj, cpj, Sj ),
                               ( 'Arblaster', Ta, cpa, Sa ) ):
            for lbl, gm in ( ( 'gamma T', gamma ), ( 'gamma0 T', gamma0 ) ):
                # gamma0 T only from 20 K, above the range of the fit of
                # gamma.
                k = ( 20 if lbl == 'gamma0 T' else 0 ) <= T
                rows.append( ( f'{src}, {lbl}', T[k], cvc( T[k] ) / (
                    cp[k] - gm * T[k] ) - 1, [
                        sc( [ t ] )[0] / ( S[t == T][0] - gm * t ) - 1
                        for t in hc_s_at ] ) )
        for k, ( cp, a1 ) in ce.items():
            rows.append( ( f'Cetas {k}, a1 T', Tc, cvc( Tc ) / (
                cp - a1 * Tc ) - 1, [] ) )
        res = {}
        for lbl, T, r, rs in rows:
            rr = [ f'{100 * r[m].mean():+.1f}%' if m.any() else ''
                   for m in compare.in_ranges( T, hc_ranges ) ]
            print( f'| {name} | {lbl} | ' + ' | '.join( rr ) + ' | '
                   + ' | '.join( f'{100 * x:+.1f}%' for x in rs ) + ' |' )
            res[lbl] = ( T, r )
        print( f'S - gamma T at 298.15K: Jennings '
               f'{Sj[Tj == 298.15][0] - gamma * 298.15:.3f}, Arblaster '
               f'{Sa[Ta == 298.15][0] - gamma * 298.15:.3f}, {name} '
               f'{sc( [ 298.15 ] )[0]:.3f} J/(K mol)' )
        print( f'Debye temperature from Cv, {name}: ' + ', '.join(
            f'{t}K {compare.debye_from_cv( [ t ], cvc( [ t ] ) )[0]:.0f}K'
            for t in ( 5, 10, 15, 20, 30, 40, 60, 100 ) ) )
    print( 'Jennings/Arblaster-1 in Cp at', ' '.join(
        f'{t:g}K {100 * ( c / cpa[Ta == t][0] - 1 ):+.1f}%' for t, c in zip(
            Tj, cpj, strict = True ) if t in Ta ) )
    for k, ( cp, _ ) in ce.items():
        print( f'Cetas {k}/Arblaster-1 in Cp at', ' '.join(
            f'{t:g}K {100 * ( c / cpa[Ta == t][0] - 1 ):+.1f}%'
            for t, c in zip( Tc, cp, strict = True ) if t in Ta ) )
    def theta( t, c ):
        return f'{compare.debye_from_cv( [ t ], c )[0]:.0f}K'
    for t in ( 5, 10, 15, 20, 30, 40, 60, 100 ):
        txt = []
        for src, T, cp in ( ( 'Jennings', Tj, cpj ), ( 'Arblaster', Ta, cpa ) ):
            if t in T:
                k = t == T
                txt += [ f'{src} Cp - gamma T {theta( t, cp[k] - gamma * t )}' ]
                if t >= 20:
                    txt += [ f'{src} Cp - gamma0 T '
                             f'{theta( t, cp[k] - gamma0 * t )}' ]
        print( f'Debye temperature from Cv at {t}K:', ', '.join( txt ) )
    Tp = np.geomspace( 1, 340, 80 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 9.0 ), sharex = True,
                             layout = 'constrained' )
    for name, ( E, g ) in vd.items():
        axs[0].plot( Tp, compare.debye_from_cv(
            Tp, [ compare.cv( E, g, t ) for t in Tp ] ), label = name,
                     **compare.style( name ) )
    marks = { 'Jennings, gamma T' : ( 'o', 'Jennings et al. 1960, Cp - '
                                      'gamma T' ),
              'Jennings, gamma0 T' : ( 's', 'Jennings et al. 1960, Cp - gamma '
                                       'T/(1 + lambda)' ),
              'Arblaster, gamma T' : ( '^', 'Arblaster 2013 (evaluation), Cp '
                                       '- gamma T' ),
              'Arblaster, gamma0 T' : ( 'v', 'Arblaster 2013 (evaluation), Cp '
                                        '- gamma T/(1 + lambda)' ),
              'Cetas first, a1 T' : ( '+', 'Cetas et al. 1969, first analysis,'
                                      ' Cp - a1 T' ),
              'Cetas second, a1 T' : ( 'x', 'Cetas et al. 1969, second '
                                       'analysis, Cp - a1 T' ) }
    sets = { 'Jennings, gamma T' : ( Tj, cpj, gamma ),
             'Jennings, gamma0 T' : ( Tj, cpj, gamma0 ),
             'Arblaster, gamma T' : ( Ta, cpa, gamma ),
             'Arblaster, gamma0 T' : ( Ta, cpa, gamma0 ),
             **{ f'Cetas {k}, a1 T' : ( Tc, cp, a1 )
                 for k, ( cp, a1 ) in ce.items() } }
    for lbl, ( mk, txt ) in marks.items():
        T, cp, gm = sets[lbl]
        lo = 20 if 'gamma0' in lbl else ( 15 if 'Jennings' in lbl else 0 )
        k = ( lo <= T ) & ( T <= 120 )
        axs[0].plot( T[k], compare.debye_from_cv( T[k], cp[k] - gm * T[k] ),
                     mk, color = 'k', ms = 3, mfc = 'none',
                     label = compare.measured( txt ) )
        Tr, r = res[lbl]
        axs[1].plot( Tr, 100 * r, mk, color = 'C3', ms = 3, mfc = 'none' )
    axs[0].errorbar( [ 1.5 ], [ th0 ], [ dth0 ], fmt = 'D', color = 'k',
                     ms = 4, label = compare.measured(
                         'Tsang et al. 1985, at 0 K (fit 1 to 20 K)' ) )
    axs[0].set_ylim( 180, 290 )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    axs[0].legend( frameon = False, fontsize = 6 )
    E, g = vd[proposed()]
    for T, S, mks in ( ( Tj, Sj, 'os' ), ( Ta, Sa, '^v' ) ):
        for gm, mk, lo in ( ( gamma, mks[0], 0 ), ( gamma0, mks[1], 20 ) ):
            k = max( lo, 10 ) <= T
            sc = np.array( [ compare.entropy( E, g, t ) for t in T[k] ] )
            axs[2].plot( T[k], 100 * ( sc / ( S[k] - gm * T[k] ) - 1 ),
                         mk + '-', color = 'C3', ms = 3, mfc = 'none',
                         lw = 0.5 )
    axs[1].set_ylabel( 'Cv (proposed) against\nCp less electronic [%]' )
    axs[1].set_ylim( -10, 40 )
    axs[2].set_ylabel( 'S (proposed) against\nS less electronic [%]' )
    axs[2].set_ylim( -10, 20 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 400 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'heatcapacity.svg' )

def uij_effect():
    # Bragg and total cross sections at 293.15K with the uij shape measured,
    # against the isotropic file (NCrystal scales the shape to the msd).
    wl = np.linspace( 0.5, 7.0, 2601 )
    base = NC.load( f'{data_file()};temp=293.15K' )
    ref_b = base.scatter.xsect( wl = wl ) - NC.load(
        f'{data_file()};temp=293.15K;bragg=0' ).scatter.xsect( wl = wl )
    ref_t = compare.total_xs( base, wl )
    u11, u33 = krishna['Ba'], krishna['Bc']
    c = NC.NCMATComposer( str( data_file() ) )
    c.set_atomsites( [ ( el, 1 / 3, 2 / 3, 1 / 4,
                         [ u11, u11, u33, u11 / 2, 0.0, 0.0 ] ) ] )
    txt = c.create_ncmat()
    m = NC.directMultiCreate( txt, 'temp=293.15K' )
    bragg = m.scatter.xsect( wl = wl ) - NC.directMultiCreate(
        txt, 'temp=293.15K;bragg=0' ).scatter.xsect( wl = wl )
    tot = compare.total_xs( m, wl )
    db = np.abs( bragg - ref_b ).mean() / ref_b.mean()
    print( 'uij of Gopi Krishna and Sirdeshmukh 1998: Bragg cross section '
           f'mean |difference| {db:.2%}, total max '
           f'{np.abs( tot / ref_t - 1 ).max():.2%} (0.5-7Aa, 293.15K)' )

def model_uij( n = 36, T = 295.0 ):
    # Printed: U11 and U33 (Aa^2) at T of the model of Sinha et al. 1970,
    # from its eigenvectors on a shifted n^3 mesh (q = 0 left out, so the
    # msd is about 1% low, the ratio is not affected), and its anisotropy.
    model, m = bvkmodel.sinha_model(), bvkmodel.mass()
    f = np.stack( np.meshgrid( *[ ( np.arange( n ) + 0.5 ) / n ] * 3,
                               indexing = 'ij' ), -1 ).reshape( -1, 3 )
    u = np.zeros( 3 )
    for i in range( 0, len( f ), 20000 ):
        ev, V = np.linalg.eigh( bvk.hcp_dynmat(
            model, m, f[i:i+20000] @ bvk.hcp_reciprocal( model ) ) )
        e = bvk.HBAR * np.sqrt( ev )
        x = bvk.HBAR**2 / ( 2 * m * bvk.AMU * e ) / np.tanh(
            e / ( 2 * bvk.KB * T ) )
        pol = ( np.abs( V[:, :3] )**2 + np.abs( V[:, 3:] )**2 ) / 2
        u += np.einsum( 'qam,qm->a', pol, x )
    u *= 1e20 / len( f )
    u11 = ( u[0] + u[1] ) / 2
    print( f'Model of Sinha et al. 1970 at {T:g}K: U11 {u11:.5f}, U33'
           f' {u[2]:.5f} Aa^2, U33/U11 {u[2] / u11:.3f}, anisotropy'
           f' {matutils.anisotropy( [ u11, u11, u[2] ] ):.3f}' )

def xs_model( f, cfg = 'temp=293.15K' ):
    m = NC.load( f'{f};{cfg}' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    return model

def plot_xs_exfor( plt ):
    # The proposed file against EXFOR (plotted), and the ratios to both
    # files (printed).
    model, old = xs_model( proposed_file() ), xs_model( data_file() )
    Em = np.geomspace( 5e-4, 30, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'proposed Y_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = compare.exfor( s )[:2]
        sel = E < 30
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r, ro = xs / model( E ), xs / old( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, 4e-3 ), ( 4e-3, 0.02 ), ( 0.02, 0.1 ),
                        ( 0.1, 1 ), ( 1, 30 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/proposed at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points), data/results '
                       f'file median {np.median( ro[k] ):.3f}, '
                       f'{ro[k].min():.3f} to {ro[k].max():.3f}' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.7, 1.3 )
    axs[1].set_ylabel( 'Data / proposed file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

# Directions of Table I of Sinha et al. 1970, as in bvk.hcp_q, and their
# names in ncrystal-datalib (xi in reciprocal lattice units along (0,0,xi),
# (xi,0,0) and (xi,xi,0)).
directions = { '(0,0,z)2pi/c' : '[00xi]', '(z,0,0)4pi/sqrt3 a' : '[xi00]',
               '(z,z,0)4pi/a' : '[xixi0]' }
datalib_directions = { '[00xi]' : 'Gamma-A', '[xi00]' : 'Gamma-M',
                       '[xixi0]' : 'Gamma-K-M' }

def sinha_points():
    # Table I of Sinha et al. 1970: (direction, branch as printed, branch as
    # in bvk.hcp_match, xi, energy, error), energies in meV.
    out = []
    for r in table( 'sinha1970_table1.csv' ):
        b = r['branch']
        pol = b[b.index( '(' ) + 1:-1].replace( 'perp', '(perp)' ).replace(
            'par', '(par)' )
        out.append( ( directions[r['q']], b, pol, float( r['zeta'] ),
                      THZ_MEV * float( r['nu_THz'] ),
                      THZ_MEV * float( r['sd_THz'] ) ) )
    return out

def plot_dispersion( plt ):
    # The model of Sinha et al. 1970 against their Table I: rms per branch
    # (printed), branches and points (plotted).
    model, m = bvkmodel.sinha_model(), bvkmodel.mass()
    pts = sinha_points()
    E = np.array( [ p[4] for p in pts ] )
    x = bvk.hcp_match( model, m, [ ( p[0], p[2], p[3], p[4] )
                                   for p in pts ] ) / E - 1
    print( f'Sinha et al. 1970 at 295K: model/measured-1 rms '
           f'{np.sqrt( ( x**2 ).mean() ):.2%}, mean {x.mean():+.2%} '
           f'({len( pts )} points)' )
    for b in dict.fromkeys( ( p[0], p[1] ) for p in pts ):
        k = np.array( [ ( p[0], p[1] ) == b for p in pts ] )
        print( f'  {b[1]} {b[0]}: rms {np.sqrt( ( x[k]**2 ).mean() ):.1%}, '
               f'mean {x[k].mean():+.1%} ({k.sum()} points)' )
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
                         'Sinha et al. 1970, 295 K' ) )
        ax.set_title( f'{datalib_directions[d]} {d.replace( "xi", "ξ" )}' )
        ax.set_xlabel( 'ξ [r.l.u.]' )
        ax.set_xlim( 0, 0.5 )
        ax.legend( frameon = False, fontsize = 5.5 )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, None )
    fig.suptitle( 'Lines: model of Sinha et al. 1970 (fitted at 295 K, '
                  'proposed Y_sg194.ncmat)', fontsize = 8 )
    plots.save( fig, 'dispersion.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

validation = """
# Validation of the proposed Y_sg194.ncmat (VDOS of the Born-von Karman
# model of Sinha et al. 1970) against measured total cross sections, heat
# capacities, Debye-Waller factors and phonon dispersion, and evaluated
# heat capacities and entropies.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Below the last Bragg edge (2.05 meV) only absorption and \
inelastic scattering remain: there Rustad et al. 1966 are 12 to 17% above \
Y_sg194.ncmat, and Schmunk et al. 1960 scatter from 25% below to 36% above. \
From 4 meV to 1 eV both agree within 1% (median). Seth et al. 1958 are 3% \
below from 0.5 to 10 eV, Koester et al. 1981 1% above at 1.26 and 5.19 eV. \
The VDOS of NCrystal 4.4.6 gives the same ratios within 0.1%."
xmin = 1e-3
xmax = 10

[[plot.data]]
exfor = "11634004"

[[plot.data]]
exfor = "11886007"

[[plot.data]]
exfor = "21842022"

[[plot.data]]
exfor = "11788005"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Selected heat capacity of Arblaster 2013 (an evaluation based on \
the high purity samples of Tsang et al. 1985 and Berezovskii et al. 1989), \
smoothed heat capacity of Jennings et al. 1960 from 15 K (stated error at \
most 0.3% above 30 K, 2% at 15 K, but a sample with 0.44% Ta and 0.97% \
oxyfluoride, 1.4 to 2.3% below Arblaster from 40 to 100 K) and of Cetas et \
al. 1969 \
from 10 to 26 K (99.5% sample with magnetic impurities, within 2% of \
Arblaster there), less the electronic part. Tsang et al. 1985 found gamma = \
7.878(4) mJ/(K^2 mol) from 1 to 20 K, enhanced by a factor 1 + lambda = \
1.74. The enhancement need not hold at higher temperatures, so gamma is \
taken from gamma/1.74 to gamma. Cetas et al. are shown less their own \
electronic coefficients (8.180 and 8.748 mJ/(K^2 mol)). Y_sg194.ncmat \
(force constants fitted to the dispersion at 295 K) has a Debye temperature \
at 0 K of 246 K, close to the 244.4(5) K of Tsang et al. 1985, but set by \
the elastic constants at room temperature that the model is fitted to, so \
not an independent test (the Debye temperature at 0 K of elastic constants \
used by Cetas et al. 1969 is 256 K). It is within 1% of Cp - gamma T of \
Arblaster at 5 K, but 10.5 and 13.2% above it at 10 and 15 K and 5.1% from \
20 to 30 K (1.8% with gamma T/1.74), which a harmonic \
Cv can not be. The VDOS of NCrystal 4.4.6, the spectrum of the same model \
in Landolt-Boernstein from 4.2 meV, is 16 to 20% above at 5 to 15 K \
(Debye temperature at 0 K 232 K). From 30 K Cv lies within 2.4% of \
Arblaster, between the two limits of the electronic part."
xmin = 5
xmax = 340

[[plot.data]]
literature = "arblaster2013_y"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot.data]]
literature = "jennings1960_y"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot.data]]
literature = "cetas1969_y"
gamma = [{c2:.4e}, {c1:.4e}]
gamma_reference = "{cetas}"
gamma_reason = "The electronic heat capacity coefficients of the two analyses \
of the publication (Table VII), each used for its Debye temperatures."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Selected entropy of Arblaster 2013 (44.826 J/(K mol) at 298.15 \
K) and entropy of Jennings et al. 1960 (44.48 J/(K mol), within 0.25 J/(K \
mol)), less the electronic part as for the heat capacity. Y_sg194.ncmat is \
10.6% above S - gamma T of Arblaster at 20 K, 2.8% at 50 K and 1.3% at 100 \
K (the VDOS of NCrystal 4.4.6: 15.3%, 3.8% and 1.7%). At 298 K it is 0.9% \
above S - gamma T and 1.4% below S - gamma T/1.74 (Jennings et al.: 1.7% \
above and 0.6% below)."
xmin = 10
xmax = 340

[[plot.data]]
literature = "arblaster2013_y_entropy"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot.data]]
literature = "jennings1960_y_entropy"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Gopi Krishna and Sirdeshmukh 1998 recommend B = 0.82(2) Aa^2 at \
295 K from X-ray diffraction (0.83(2) along a and 0.80(3) along c). \
Y_sg194.ncmat is 4.9% above (2.0 standard deviations), the VDOS of NCrystal \
4.4.6 7.7% above. Along c the model of Y_sg194.ncmat gives displacements 6% \
larger than in the basal plane (the file takes them as isotropic), the \
measured ones are 4% smaller."
xmin = 5
xmax = 1751

[[plot.data]]
literature = "gopikrishna1998_y"
element = "Y"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-A", "Gamma-M", "Gamma-K-M"]
direction_vectors = {{ "Gamma-A" = [0, 0, 1], "Gamma-M" = [1, 0, 0], \
"Gamma-K-M" = [1, 1, 0] }}
comment = "Phonon frequencies measured by inelastic neutron scattering at \
295 K by Sinha et al. 1970, along (0,0,xi), (xi,0,0) and (xi,xi,0) (K at \
xi=1/3), and the branches of their Born-von Karman model fitted to them, \
whose VDOS is that of Y_sg194.ncmat. The model is within 3.3% (rms) of the \
91 frequencies, 1.0 to 4.6% per branch but for three transverse acoustic \
ones (Delta5 along Gamma-A, Sigma3 and Sigma4 along Gamma-M, 6.8 to 7.9%, \
Sigma4 polarised in the basal plane 5.6% low on average, as the publication \
notes)."

[[plot.data]]
literature = "sinha1970_y"

[[plot.data]]
literature = "sinha1970_y_model"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.005 in xi, smooth by construction."
branch_reason = "Branches are followed through crossings by the overlap of \
the eigenvectors at successive xi and named by their polarisation near \
Gamma, checked as eigenvectors of the dynamical matrix: L along the wave \
vector, T across it (two equal branches along Gamma-A), T(par) across it \
in the basal plane and T(perp) along c, A the lower and O the upper of \
each pair. The measured branches carry the labels of the publication."
vdos_of_cfg = ""
"""

JENNINGS = ref( [ 'L.D.Jennings', 'R.E.Miller', 'F.H.Spedding' ],
                'Lattice heat capacity of the rare earths. Heat capacities of'
                ' yttrium and lutetium from 15-350 K', 'Journal of Chemical'
                ' Physics 33 (1960) 1849-1852', 1960, jennings_doi )

SINHA = ref( [ 'S.K.Sinha', 'T.O.Brun', 'L.D.Muhlestein', 'J.Sakurai' ],
             'Lattice dynamics of yttrium at 295 K', 'Physical Review B 1 '
             '(1970) 2430-2440', 1970, '10.1103/PhysRevB.1.2430' )

def datalib_dispersion():
    pts = sinha_points()
    series = []
    for d, b in dict.fromkeys( ( p[0], p[1] ) for p in pts ):
        p = [ q for q in pts if ( q[0], q[1] ) == ( d, b ) ]
        series.append( { 'temperature_K' : 295.0,
                         'direction' : datalib_directions[d], 'branch' : b,
                         'xi' : [ q[3] for q in p ], 'frequency_THz' : [
                             round( q[4] / THZ_MEV, 3 ) for q in p ],
                         'frequency_err_THz' : [ round( q[5] / THZ_MEV, 3 )
                                                 for q in p ] } )
    compare.export_literature(
        'sinha1970_y', SINHA, 'Phonon frequencies of yttrium at 295 K '
        'measured by inelastic neutron scattering (triple axis, constant Q) '
        'on a single crystal of about 4 cm3, with the errors printed, Table '
        'I of the publication, along (0,0,xi) (Gamma-A), (xi,0,0) (Gamma-M) '
        'and (xi,xi,0) (Gamma-K-M), xi in reciprocal lattice units, branch '
        'labels as published (perp: polarised along c, par: in the basal '
        'plane).', 'dispersion', series )
    model, m = bvkmodel.sinha_model(), bvkmodel.mass()
    xi = np.round( np.arange( 0, 0.5 + 1e-9, 0.005 ), 3 )
    series = []
    for d, name in datalib_directions.items():
        B = bvk.hcp_bands( model, m, d, np.r_[1e-4, xi[1:]] )
        series += [ { 'temperature_K' : 295.0, 'direction' : name,
                      'branch' : b, 'xi' : xi, 'frequency_THz' : np.round(
                          np.r_[0 if b[1] == 'A' else E[0], E[1:]] / THZ_MEV,
                          4 ) } for b, E in B.items() ]
    compare.export_literature(
        'sinha1970_y_model', SINHA, 'Phonon branches of yttrium calculated '
        'from the sixth neighbour modified axially symmetric force constants '
        '(Table III of the publication) fitted to the phonons measured at '
        '295 K, for a=3.6474 and c=5.7306 Aa and the natural mass, along '
        'Gamma-A, Gamma-M and Gamma-K-M, at steps of 0.005 in xi.',
        'dispersion', series, calculated = True )

def datalib():
    datalib_dispersion()
    gamma = tsang()[0]
    Tc, ce = cetas()
    compare.export_validation( fn, validation.format(
        g = gamma, g0 = gamma / ( 1 + lambda_total ), tsang = tsang_doi,
        c1 = ce['first'][1], c2 = ce['second'][1], cetas = cetas_doi ) )
    ARB = ref( [ 'J.W.Arblaster' ], 'Selected values of the thermodynamic '
               'properties of scandium, yttrium, and the lanthanide elements',
               'Handbook on the Physics and Chemistry of Rare Earths 43 (2013) '
               '321-565', 2013, arblaster_doi )
    Ta, cpa, Sa = arblaster()
    compare.export_literature(
        'arblaster2013_y', ARB, 'Selected heat capacity of yttrium from 5 to '
        '298.15 K, Table 20 of the publication: an evaluation based on the '
        'measurements of Tsang et al. 1985 (1 to 20 K, electrotransport '
        'purified) and Berezovskii et al. 1989 (8 to 296 K). The electronic '
        'part is included.', 'heat_capacity',
        [ { 'temperatures_K' : Ta, 'cp_J_per_K_mol' : cpa } ] )
    k = Ta >= 10
    compare.export_literature(
        'arblaster2013_y_entropy', ARB, 'Selected entropy of yttrium from 10 '
        'to 298.15 K, Table 20 of the publication (an evaluation, from the '
        'selected heat capacity). The electronic part is included.',
        'entropy', [ { 'temperatures_K' : Ta[k], 's_J_per_K_mol' : Sa[k] } ] )
    k = Tc >= 10
    compare.export_literature(
        'cetas1969_y', ref( [ 'T.C.Cetas', 'J.C.Holste', 'C.A.Swenson' ],
                            'Heat capacities from 1 to 30 K of Zn, Cd, Sn, '
                            'Bi, and Y', 'Physical Review 182 (1969) 679-685',
                            1969, cetas_doi ),
        'Smoothed heat capacity of yttrium from 10 to 26 K, Table VIII of the '
        'publication (the two analyses agree there), without the anomalous '
        'contribution of magnetic impurities of the 99.5% sample, the '
        'electronic part included. Stated accuracy about 0.5%. Below 10 K '
        'the two analyses differ by up to 6.7% and the impurity anomaly '
        'dominates: left out.', 'heat_capacity',
        [ { 'temperatures_K' : Tc[k],
            'cp_J_per_K_mol' : ce['first'][0][k] } ] )
    T, cp, S = jennings()
    compare.export_literature(
        'jennings1960_y', JENNINGS,
        'Heat capacity of yttrium from 15 to 340 K, smoothed values of Table I'
        ' of the publication from adiabatic calorimetry (the measured points'
        ' are not printed), corrected for 0.44% Ta and 0.97% yttrium'
        ' oxyfluoride in the sample (net 0 to 0.6% of Cp). Stated error at'
        ' most about 0.3% above 30 K, precision 0.3% at 20 K and 2% at 15 K.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )
    compare.export_literature(
        'jennings1960_y_entropy', JENNINGS,
        'Entropy of yttrium from 15 to 340 K, Table I of the publication (from'
        ' the smoothed heat capacity, extrapolated below about 13 K), error at'
        ' room temperature at most 0.25 J/(K mol).',
        'entropy', [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ] )
    compare.export_literature(
        'gopikrishna1998_y', ref( [ 'N.Gopi Krishna', 'D.B.Sirdeshmukh' ],
                                  'Compilation of temperature factors of '
                                  'hexagonal close packed elements',
                                  'Acta Crystallographica A54 (1998) '
                                  '513-514', 1998,
                                  '10.1107/S0108767398004176' ),
        'Debye-Waller factor B of yttrium at room temperature (295(3) K), '
        'the mean value recommended in Table 1 of the publication (B_a '
        '0.83(2), B_c 0.80(3) Aa^2), from the X-ray diffraction study of '
        'Gopikrishna et al. 1986, corrected for thermal diffuse scattering.',
        'debye_waller_b',
        [ { 'temperatures_K' : [ krishna['T'] ], 'b_AA2' : [ krishna['B'] ],
            'b_err_AA2' : [ krishna['dB'] ] } ] )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( f'Y_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
           f'293.15K {info.atominfos[0].msd:.5f} Aa^2' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_heat( plt )
    plot_dispersion( plt )
    uij_effect()
    model_uij()
    plot_xs_exfor( plt )
    wak_numbers()
    datalib()
    summary()

if __name__ == '__main__':
    main()
