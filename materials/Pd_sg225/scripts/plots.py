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



# Plots for the README: Bragg cross sections of the structures compared, the
# VDOS curve, the msd against the measured Debye-Waller factor, heat capacity
# and entropy against the evaluation of Arblaster 2018, the phonon branches
# of the force constants of Miiller and Brockhouse 1971 against their
# measured phonons, and total cross sections against EXFOR. Printed: the
# numbers of the README and of the headers. Also the files for
# ncrystal-datalib: validation plots and data from publications.

import csv

import NCrystal as NC
import numpy as np
import produce
from produce import fn_mp1, fn_mp2, mass

from ncdataprep import bvk, compare, matutils, plots

fn = 'Pd_sg225.ncmat'
el = 'Pd'

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Pd at 293K and its
# uncertainty (Aa^2).
butt = ( 0.45, 0.06 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1: model
# of the Debye-Waller factor fitted to a measured phonon DOS (M, nu_m in THz,
# T_m in K, f_-2, f_2).
sears = ( 106.42, 6.88, 330, 4.526, 0.439 )

# Heat capacity: J. W. Arblaster, Johnson Matthey Technol. Rev. 62 (2018) 48,
# Table I (input/arblaster2018_table1.csv), selected Cp and S from 5 to
# 298.15 K, and the electronic heat capacity coefficient gamma (J/(K^2 mol))
# with its error and the Debye temperature at 0 K (K) with its error selected
# by G. T. Furukawa, M. L. Reilly and J. S. Gallagher, J. Phys. Chem. Ref.
# Data 3 (1974) 163, p. 180. Rows are compared in the ranges (K) below, the
# entropy at the temperatures (K) below.
furukawa_gamma = ( 9.40e-3, 0.09e-3 )
furukawa_theta0 = ( 274.5, 2.5 )
furukawa_doi = '10.1063/1.3253137'
arblaster_doi = '10.1595/205651318X696648'
hc_ranges = ( ( 5, 10 ), ( 10, 20 ), ( 20, 30 ), ( 30, 60 ), ( 60, 100 ),
              ( 100, 200 ), ( 200, 298.15 ) )
hc_s_at = ( 20, 50, 100, 200, 298.15 )

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
exfor_shown = [ '31092002', '11926003', '11926004', '21143002', '30828003' ]
exfor_extra = []

def data_file():
    return matutils.subdir( 'results' ) / fn

def label():
    return compare.old( 'Fig. 4 of Landolt-Boernstein (Miiller and '
                        'Brockhouse 1971, 296K), kept' )

lbl_mp1 = compare.candidate( 'force constants MP1 of Miiller and Brockhouse'
                             ' 1971 (120 K)' )
lbl_mp2 = compare.candidate( 'force constants MP2 of Miiller and Brockhouse'
                             ' 1971 (296 K)' )

def files():
    # Label and path of each curve set, the file of NCrystal 4.4.6 first.
    out = matutils.subdir( 'output' )
    return ( ( label(), data_file() ), ( lbl_mp1, out / fn_mp1 ),
             ( lbl_mp2, out / fn_mp2 ) )

def styled():
    return zip( files(), compare.styles( [ lb for lb, _ in files() ] ),
                strict = True )

THZ = 4.135667696 # meV per THz
CAL = 4.184 # J per cal

def table( name ):
    return produce.table( name )

# Directions of Table 3 of Miiller and Brockhouse, as named in
# ncrystal-datalib: name in the table, q = start + x vector (units 2pi/a),
# the largest x, and the branches with their polarisation. Along the lines
# from Gamma each branch has a fixed polarisation (checked as eigenvectors).
# Along X-W-X ((1,x,0), the [0z1] of the table) only [001] is such: the
# other two mix [100] and [010], Lambda the lower and Pi the upper one
# (matched by the energies, within 0.6% rms, the branch polarised along
# [001] was not measured).
directions = {
    'Gamma-X' : ( '[00z]', ( 0, 0, 0 ), ( 1, 0, 0 ), 1.0,
                  ( ( 'L', ( 1, 0, 0 ) ), ( 'T', ( 0, 1, 0 ) ) ) ),
    'Gamma-K-X' : ( '[0zz]', ( 0, 0, 0 ), ( 1, 1, 0 ), 1.0,
                    ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                      ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-L' : ( '[zzz]', ( 0, 0, 0 ), ( 1, 1, 1 ), 0.5,
                  ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ),
    'X-W-X' : ( '[0z1]', ( 1, 0, 0 ), ( 0, 1, 0 ), 1.0,
                ( ( 'Lambda', 'lower' ), ( 'Pi', 'upper' ),
                  ( 'T001', ( 0, 0, 1 ) ) ) ) }
temps = ( 120, 296, 673, 853 )
model_at = { 120 : 'MP1', 296 : 'MP2', 673 : 'MP3', 853 : 'MP4' }

def branches( shells, name, x ):
    # Frequencies (THz) of the branches of force constants along a direction
    # at x: {label: array}.
    _, q0, v, _, pol = directions[name]
    rs, phis = bvk.neighbours( shells )
    q = np.asarray( q0, dtype = float ) + np.outer( x, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    blk = np.linalg.eigvalsh( D[:, :2, :2] )
    res = {}
    for lbl, p in pol:
        if isinstance( p, str ):
            lam = blk[:, int( p == 'upper' )]
        else:
            e = np.array( p, dtype = float ) / np.linalg.norm( p )
            De = D @ e
            lam = De @ e
            assert np.allclose( De, np.outer( lam, e ),
                                atol = 1e-9 * abs( D ).max() )
        res[lbl] = bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV / THZ
    return res

def miiller( T, flagged = False ):
    # Phonons of Table 3 at temperature T (K): {(direction, branch): (x, nu,
    # err)} (THz), without the rows flagged as probable misprints unless
    # flagged.
    names = { v[0] : k for k, v in directions.items() }
    res = {}
    for r in table( 'miiller1971_table3.csv' ):
        if r[f'nu_{T}K'] == '' or ( r['flag'] == '1' and not flagged
                                     and T == 120 ):
            continue
        d, b = r['branch'][:5], r['branch'][5:]
        res.setdefault( ( names[d], b ), [] ).append(
            [ float( r[k] ) for k in ( 'zeta', f'nu_{T}K', f'err_{T}K' ) ] )
    return { k : tuple( np.array( v ).T ) for k, v in res.items() }

def dispersion_numbers( key, T ):
    # calculated/measured-1 of model key against the phonons at T: all
    # points, and the rms per branch.
    sh = produce.shells( key )
    r = { k : branches( sh, k[0], x )[k[1]] / y - 1
          for k, ( x, y, _ ) in miiller( T ).items() }
    return np.concatenate( list( r.values() ) ), r

def plot_dispersion( plt ):
    # Branches of MP1 (120K) and MP2 (296K) against the phonons measured at
    # 120 and 296K.
    lbls = [ lbl_mp1, lbl_mp2 ]
    fig, axs = plt.subplots( 1, 4, figsize = ( 8.4, 4.2 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = ( 1.0, 1.0, 0.6, 1.0 ) )
    for ax, ( name, ( _, _, _, xmax, _ ) ) in zip( axs, directions.items(),
                                                   strict = True ):
        x = np.linspace( 0, xmax, 201 )
        for ( lbl, key ), st in zip( ( ( lbl_mp1, 'MP1' ), ( lbl_mp2, 'MP2' ) ),
                                     compare.styles( lbls ), strict = True ):
            for i, y in enumerate( branches( produce.shells( key ), name,
                                             x ).values() ):
                ax.plot( x, y, label = lbl if i == 0 else None, **st )
        for T, mfc in ( ( 120, 'k' ), ( 296, 'none' ) ):
            first = True
            for ( n, _ ), ( xm, y, dy ) in miiller( T ).items():
                if n == name:
                    ax.errorbar( xm, y, dy, fmt = 'o', ms = 2.5, color = 'k',
                                 mfc = mfc, mew = 0.7, elinewidth = 0.6,
                                 label = compare.measured(
                                     f'Miiller and Brockhouse 1971, {T} K' )
                                 if first else None )
                    first = False
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'x' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 7.5 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

def theta0_elastic( c11, c12, c44, rho, n = 40 ):
    # Debye temperature at 0K (K) of the elastic constants (GPa) and density
    # (kg/m^3) of a cubic crystal: mean of v^-3 over the three acoustic waves
    # and over directions (Christoffel equation, Gauss-Legendre in cos theta,
    # uniform in phi), with the number density of an fcc cell.
    u, wu = np.polynomial.legendre.leggauss( n )
    phi = ( np.arange( 2 * n ) + 0.5 ) * np.pi / n
    s = 0.0
    for ui, wi in zip( u, wu, strict = True ):
        st = np.sqrt( 1 - ui**2 )
        for p in phi:
            k = np.array( [ st * np.cos( p ), st * np.sin( p ), ui ] )
            G = np.array( [ [ ( c11 - c44 ) * k[i]**2 + c44 if i == j else
                              ( c12 + c44 ) * k[i] * k[j] for j in range( 3 ) ]
                            for i in range( 3 ) ] ) * 1e9 / rho
            s += wi * ( np.linalg.eigvalsh( G )**-1.5 ).sum() * np.pi / n
    vm = ( 3 / ( s / ( 4 * np.pi ) ) )**( 1 / 3 )
    nd = 4 / ( produce.a * 1e-10 )**3
    return bvk.HBAR / bvk.KB * vm * ( 6 * np.pi**2 * nd )**( 1 / 3 )

def miiller_numbers():
    # The numbers of the README from the tables of Miiller and Brockhouse:
    # branches of the models against the phonons, the model at the rows
    # flagged as misprints, entropies against Table 9, Cv against Table 10,
    # Debye temperatures at 0K from the elastic constants of Table 1.
    for T in temps:
        for key in ( model_at[T], 'MP2*', 'MP1' ) if T == 296 else (
                model_at[T], ):
            a, r = dispersion_numbers( key, T )
            print( f'{key} against the phonons at {T}K: rms'
                   f' {100 * np.sqrt( ( a**2 ).mean() ):.1f}% mean'
                   f' {100 * a.mean():+.1f}% ({len( a )} points);', ' '.join(
                       f'{n} {b} {100 * np.sqrt( ( v**2 ).mean() ):.1f}%'
                       for ( n, b ), v in r.items() ) )
    for k, ( x, y, _ ) in miiller( 120, True ).items():
        for xi, yi in zip( x, y, strict = True ):
            if ( k, xi ) in ( ( ( 'X-W-X', 'Lambda' ), 0.8 ),
                              ( ( 'Gamma-K-X', 'L' ), 0.15 ) ):
                v = branches( produce.shells( 'MP1' ), k[0], [ xi ] )[k[1]][0]
                v2 = branches( produce.shells( 'MP2' ), k[0], [ xi ] )[k[1]][0]
                print( f'Flagged row {k} x={xi:g} at 120K: printed {yi:g},'
                       f' MP1 {v:.2f}, MP2 {v2:.2f} THz' )
    t9 = table( 'miiller1971_table9.csv' )
    t10 = table( 'miiller1971_table10.csv' )
    T10 = np.array( [ float( r['T_K'] ) for r in t10 ] )
    ch = CAL * np.array( [ float( r['Pd_Ch'] ) for r in t10 ] )
    cl = CAL * np.array( [ float( r['Pd_Cl'] ) for r in t10 ] )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        s9 = [ compare.entropy( E, g, float( r['T_K'] ) ) / CAL for r in t9 ]
        print( f'{lbl}: entropy (cal/(K mol)) against Table 9 (g at 296K, g'
               ' at T):', ', '.join(
                   f'{r["T_K"]}K {x:.3f} ({r["S_g1"]}, {r["S_gT"]})'
                   for r, x in zip( t9, s9, strict = True ) ) )
        cv = np.array( [ compare.cv( E, g, t ) for t in T10 ] )
        print( '  Cv against C_h of Table 10:', ', '.join(
            f'{t:g}K {100 * ( c / h - 1 ):+.1f}%' for t, c, h in zip(
                T10, cv, ch, strict = True ) if t in ( 10, 20, 30, 50, 100,
                                                      200, 300, 500, 900 ) ) )
        m = NC.createInfo( f'{f};temp=293K' ).atominfos[0].msd
        print( f'  Debye temperature at 0K {compare.theta0( E, g ):.1f}K,'
               f' mean energy {1e3 * np.trapezoid( E * g, E ):.2f} meV, msd'
               f' at 293K {m:.5f} Aa^2' )
    E, g = compare.full_vdos( data_file() )
    for key, t in ( ( 'MP1', 120 ), ( 'MP1', 296 ), ( 'MP2', 296 ) ):
        x, gg = bvk.vdos( produce.model( key ), 0.05 )
        x, gg = np.concatenate( ( [ 0 ], x ) ), np.concatenate( ( [ 0 ], gg ) )
        se, sf = compare.entropy( x, gg, t ), compare.entropy( E, g, t )
        print( f'Entropy of the curve against that of {key} at {t}K:'
               f' {100 * ( sf / se - 1 ):+.2f}%' )
    s296 = CAL * float( t9[1]['S_gT'] )
    sf = compare.entropy( E, g, 296 )
    print( 'Entropy of the curve against Table 9 at 296K:'
           f' {100 * ( sf / s296 - 1 ):+.2f}%, phonon energies of the curve'
           f' {100 * ( s296 - sf ) / ( 3 * compare.R ):+.2f}% against those'
           ' at 296K' )
    print( 'Table 10, (C_l - C_h) / C_h (Cp - Cv):', ', '.join(
        f'{t:g}K {100 * ( a / b - 1 ):.2f}%' for t, a, b in zip(
            T10, cl, ch, strict = True ) if t in ( 60, 100, 200, 300 ) ) )
    rho = mass * bvk.AMU * 4 / ( produce.a * 1e-10 )**3
    c = { ( r['quantity'], r['T_K'] ) : float( r['value'] )
          for r in table( 'miiller1971_table1.csv' ) if r['element'] == 'Pd' }
    for t in ( '120', '296' ):
        th = theta0_elastic( *( 100 * c[( q, t )]
                                for q in ( 'C11', 'C12', 'C44' ) ), rho )
        print( f'Debye temperature at 0K of the elastic constants at {t}K'
               f' (Table 1): {th:.1f}K' )

def plot_structures():
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    structs = [ ( f'{fn}, COD 9008478 (Wyckoff 1963, a=3.8898)', m, '-' ),
                ( 'COD 9009820 (Ellner 1981)', cif( 'cod_9009820.cif' ),
                  ':' ),
                ( 'COD 9012962 (Owen and Yates 1933, 18C, a=3.8824 kX '
                  'read as Aa)', cif( 'cod_9012962.cif' ), ':' ),
                ( 'mp-2 (DFT, a=3.917)', cif( 'mp-2.cif' ), '--' ) ]
    from ncdataprep import review
    review.plot_structures( structs, 0, el )

def plot_vdos( plt ):
    curves = [ ( lbl, compare.full_vdos( f ) ) for lbl, f in files() ]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( x, y ) ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        ax.plot( 1e3 * x, y / 1e3, label = lbl, **st )
        Em = 1e3 * np.trapezoid( x * y, x )
        print( f'{lbl}: mean phonon energy {Em:.2f} meV, cut-off '
               f'{1e3 * x[y > 0][-1]:.2f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15,
    # above T=0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu ) / ( 8 * np.pi**2 )

def plot_msd( plt ):
    T = np.linspace( 5, 1000, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, f ), st in styled():
        msd_f = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
                  for t in T ]
        ax.plot( T, msd_f, label = lbl, **st )
        m = NC.createInfo( f'{f};temp=293.15K' ).atominfos[0].msd
        print( f'{lbl}: msd at 293.15K {m:.6f} Aa^2,'
               f' {m / ( butt[0] / ( 8 * np.pi**2 ) ) - 1:+.1%} against Butt'
               ' et al.' )
    ts = np.array( [ 100, 200, 293, 400, 600, 800, 1000 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (from a measured DOS)' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2, '
                                           'Butt et al. 1988' ) )
    m293 = NC.createInfo( f'{data_file()};temp=293.15K' ).atominfos[0].msd
    print( f'msd at 293.15K: file {m293:.6f}, Sears and '
           f'Shelley (293K) {sears_msd( 293 ):.6f}, Butt et al. '
           f'{butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, T[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def arblaster():
    # T (K), Cp and S (J/(K mol)) of Table I of Arblaster 2018.
    lines = ( matutils.subdir( 'input' ) / 'arblaster2018_table1.csv'
              ).read_text().splitlines()
    rows = list( csv.DictReader( r for r in lines if not r.startswith( '#' ) ) )
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def cp_minus_cv( T ):
    # Cp - Cv (J/(K mol)): C_l - C_h of Table 10 of Miiller and Brockhouse
    # (thermal expansion and anharmonicity), interpolated, zero at 0K.
    t10 = table( 'miiller1971_table10.csv' )
    t = np.array( [ 0.0 ] + [ float( r['T_K'] ) for r in t10 ] )
    d = np.array( [ 0.0 ] + [ CAL * ( float( r['Pd_Cl'] )
                                      - float( r['Pd_Ch'] ) ) for r in t10 ] )
    return np.interp( T, t, d )

def plot_heat( plt ):
    # Cv of the curves against Cp - gamma T of Arblaster 2018 (mean per range,
    # and smallest and largest), and against Cp - gamma T - (Cp - Cv),
    # entropy against S - gamma T, Debye temperatures at 0 K and from Cv.
    # Printed as rows of tables in markdown, and plotted.
    gamma = furukawa_gamma[0]
    th0, dth0 = furukawa_theta0
    T, cp, S = arblaster()
    lat = cp - gamma * T
    lat2 = lat - cp_minus_cv( T )
    ms = compare.in_ranges( T, hc_ranges, closed = True )
    Tc = np.geomspace( 1, 300, 80 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    print( f'Debye temperature at 0K of Furukawa et al. {th0}({dth0})K' )
    print( '| | ' + ' | '.join( f'Cv {lo:g}-{hi:g}K' for lo, hi in hc_ranges )
           + ' | ' + ' | '.join( f'S {t:g}K' for t in hc_s_at ) + ' |' )
    for ( lbl, f ), st in styled():
        E, g = compare.full_vdos( f )
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        sf = np.array( [ compare.entropy( E, g, t ) for t in T ] )
        r = cv / lat - 1
        r2 = cv / lat2 - 1
        rs = [ sf[t == T][0] / ( S[t == T][0] - gamma * t ) - 1
               for t in hc_s_at ]
        print( f'{lbl}: Debye temperature at 0K {compare.theta0( E, g ):.1f}K' )
        print( '| mean | ' + ' | '.join(
            f'{100 * r[m].mean():+.1f}%' for m in ms ) + ' | ' + ' | '.join(
                f'{100 * x:+.1f}%' for x in rs ) + ' |' )
        print( '| range | ' + ' | '.join(
            f'{100 * r[m].min():+.1f} to {100 * r[m].max():+.1f}%'
            for m in ms ) + ' |' )
        print( '| less Cp - Cv, mean | ' + ' | '.join(
            f'{100 * r2[m].mean():+.1f}%' for m in ms ) + ' |' )
        rg = [ cv[t == T][0] / ( cp[t == T][0] - gm * t ) - 1
               for t in ( 10, 20 ) for gm in ( gamma - furukawa_gamma[1],
                                               gamma + furukawa_gamma[1] ) ]
        print( 'Cv/(Cp - gamma T) - 1 with gamma -1 and +1 sd at 10, 20K: '
               + ', '.join( f'{100 * x:+.1f}%' for x in rg ) )
        de = [ ( sf[t == T][0] - S[t == T][0] + gamma * t ) / ( 3 * compare.R )
               for t in hc_s_at ]
        print( 'phonon energies from the entropy at ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( hc_s_at, de,
                                                         strict = True ) ) )
        k = np.isin( T, ( 100, 150, 200, 250, 298.15 ) )
        print( 'Cv + (Cp - Cv) + gamma T against Cp at ' + ', '.join(
            f'{t:g}K {100 * ( ( c + d + gamma * t ) / p - 1 ):+.1f}%'
            for t, c, d, p in zip( T[k], cv[k], cp_minus_cv( T[k] ), cp[k],
                                   strict = True ) ) )
        for t in ( 5, 10, 15, 20, 30, 50, 100 ):
            kk = t == T
            th = compare.debye_from_cv( [ t, t ], [ cv[kk][0], lat[kk][0] ] )
            print( f'Debye temperature from Cv at {t}K: curve {th[0]:.0f}K, '
                   f'Cp - gamma T {th[1]:.0f}K' )
        axs[0].plot( Tc, compare.debye_from_cv(
            Tc, [ compare.cv( E, g, t ) for t in Tc ] ), label = lbl, **st )
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2.5, **st )
        axs[2].plot( T, 100 * ( sf / ( S - gamma * T ) - 1 ), marker = 'o',
                     ms = 2.5, **st )
    print( 'electronic part gamma T / Cp at ' + ', '.join(
        f'{t:g}K {gamma * t / c:.0%}' for t, c in zip( T, cp, strict = True )
        if t in ( 5, 10, 20, 50, 100, 298.15 ) ) )
    k = T <= 120
    axs[0].plot( T[k], compare.debye_from_cv( T[k], lat[k] ), 'o',
                 color = 'k', ms = 3, mfc = 'none', label = compare.measured(
                     'Arblaster 2018 (evaluation), Cp - gamma T' ) )
    axs[0].errorbar( [ 1.5 ], [ th0 ], [ dth0 ], fmt = 'D', color = 'k',
                     ms = 4, label = compare.measured(
                         'Furukawa et al. 1974 (evaluation), at 0 K' ) )
    axs[0].set_ylim( 240, 300 )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].set_ylabel( 'Cv against\nCp - gamma T [%]' )
    axs[1].set_ylim( -10, 10 )
    axs[2].set_ylabel( 'S against\nS - gamma T [%]' )
    axs[2].set_ylim( -10, 10 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 320 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_title( 'Arblaster 2018, Table I, less gamma T (gamma = '
                      f'{1e3 * gamma:.2f} mJ/(K^2 mol), Furukawa et al. 1974)',
                      loc = 'left', fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 1e-3, 10, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = f'{fn}, 293.15K' )
    for i, s in enumerate( exfor_shown + exfor_extra ):
        E, y, _ = compare.exfor( s )
        r = y / xs( E )
        mk = 'o' if s in exfor_shown else 'x'
        axs[0].plot( E, y, mk, ms = 2, color = f'C{i % 10}',
                     label = f'EXFOR {s}' )
        axs[1].plot( E, r, mk, ms = 2, color = f'C{i % 10}' )
        sel = E < 10
        if sel.any():
            print( f'EXFOR {s}: data/file below 10 eV median '
                   f'{np.median( r[sel] ):.3f} ({sel.sum()} points)' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].legend( frameon = False, fontsize = 6, ncols = 2 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.7, 3 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Pd_sg225.ncmat against measured total cross sections,
# Debye-Waller factor and phonon dispersion, and evaluated heat capacities
# and entropies.

[[datafile]]
file = "Pd_sg225_mp1.ncmat"
label = "force constants MP1 (120 K)"
reason = "Phonon spectrum of the eighth neighbour force constants MP1 that \
Miiller and Brockhouse 1971 fitted to the phonons they measured at 120 K \
(within 1.5% rms). Above about 20 K it is the spectrum of Pd_sg225.ncmat \
(entropy within 0.03% at 120 and 296 K). Below, its heat capacity is closer \
to the measured one (1.6 to 4.2% below at 5 to 10 K, within 1.6% at 10 to 20 \
K, against 2.3 to 5.8% below for Pd_sg225.ncmat), with a Debye temperature \
at 0 K of 277 K (274.5(2.5) K of Furukawa et al. 1974)."
extra = true

[[datafile]]
file = "Pd_sg225_mp2.ncmat"
label = "force constants MP2 (296 K)"
reason = "Phonon spectrum of the eighth neighbour force constants MP2 that \
Miiller and Brockhouse 1971 fitted to the phonons they measured at 296 K \
(within 1.6% rms). Its phonons are 1.3% softer than those of Pd_sg225.ncmat \
(entropy at 296 K), its mean squared displacement at 293 K 2.9% larger, \
0.3% below the measured one. Its heat capacity is 2 to 5% above the \
measured one less the electronic part from 20 to 100 K, as expected for \
phonons of room temperature."
extra = true

[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Duggal and Thaper 1962 and Teich et al. 1967 are within 3% of \
Pd_sg225.ncmat from 2 meV to 0.1 eV (7% below at 5 to 10 meV, near the Bragg \
cut-off at 4.1 meV, for Teich). From 0.3 to 2.5 eV the sets disagree: Teich \
et al. 1967 is 12 to 15% below, Richter and Bagge 1964 2 to 7% below, Meaze \
and Kim 2011 7 to 15% above. Scattering lengths are taken as constant and \
absorption as 1/v, so the resonance near 2.9 eV is missing, where the \
measurements reach 2.8 times the curve."
xmin = 1e-3
xmax = 10

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\n\n' for s in exfor_shown ) + \
    ''.join( f'[[plot.data]]\nexfor = "{s}"\nextra = true\n\n'
             for s in exfor_extra ) + """\
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Selected heat capacity of Arblaster 2018 (an evaluation, based \
mainly on Boerstoel et al., Clusius and Schachinger and Mitacek and Aston), \
less the electronic part gamma T, with gamma = 9.40(9) mJ/(K^2 mol) and the \
Debye temperature at 0 K 274.5(2.5) K selected by Furukawa et al. 1974. The \
Debye temperature at 0 K of Pd_sg225.ncmat is 272 K. Its Cv is 2 to 6% below \
Cp - gamma T from 5 to 20 K, where gamma T is 79 to 19% of Cp, within 2.3% \
from 20 to 60 K, and 1.5 to 3.4% above from 60 to 298 K. The spectrum of the \
force constants fitted at 120 K by Miiller and Brockhouse 1971 (on request) \
is the same above 20 K, and closer below (within 1.6% at 10 to 20 K). That \
of 296 K (on request) is 2 to 5% above from 20 to 100 K. Cp - Cv (0.3% at 60 \
K, 2.9% at 300 K, from Table 10 of Miiller and Brockhouse) is not removed: \
with it, and gamma T, the curve exceeds Cp by 2.9% at 100 K and 5.6% at 298 \
K, so the electronic heat capacity of palladium, enhanced by spin \
fluctuations at low temperatures, falls below gamma T higher up, and the \
excess above 60 K does not show phonons too soft."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2018_pd"
gamma = [{g0:.3e}, {g1:.3e}]
gamma_reference = "{doi}"
gamma_reason = "The electronic heat capacity coefficient selected by Furukawa \
et al. 1974 (p. 180), with its error."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Selected entropy of Arblaster 2018 (37.638 J/(K mol) at 298.15 K) \
less gamma T as for the heat capacity. Pd_sg225.ncmat is 4.6% below at 20 \
K, within 1.7% from 50 to 200 K and 1.9% above at 298 K. Against the \
lattice entropy of Miiller and Brockhouse 1971 from their spectrum at 296 K \
(Table 9, not shown, a calculation from measured phonons) it is 0.9% low \
at 296 K (phonons 1.3% too stiff), 2.0% at 673 K and 2.5% at 853 K: the \
curve is harmonic."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2018_pd_entropy"
gamma = [{g0:.3e}, {g1:.3e}]
gamma_reference = "{doi}"
gamma_reason = "The electronic heat capacity coefficient selected by Furukawa \
et al. 1974 (p. 180), with its error."

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.45(6) Aa^2 at 293 K, the mean of \
X-ray diffraction measurements, a mean squared displacement of 0.0057(8) \
Aa^2. Pd_sg225.ncmat gives 0.0055 Aa^2, 3% less, the spectra of the force \
constants of Miiller and Brockhouse 1971 at 120 and 296 K (on request) 2.4 \
and 0.3% less."
xmin = 2
xmax = 1828

[[plot.data]]
literature = "butt1988_pd"
element = "Pd"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L", "X-W-X"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "Measured by Miiller and Brockhouse 1971 at 120, 296, 673 and 853 \
K (triple axis), against the branches of their force constants at 120 K \
(MP1, within 1.5% rms of the points at 120 K) and 296 K (MP2, 1.6% at 296 \
K). The spectrum of Pd_sg225.ncmat is that of MP1 above about 4 meV: MP1 \
is 1.1% above the phonons at 296 K on average. Two values at 120 K are \
left out as misprints."

[[plot.data]]
literature = "miiller1971_pd"
extra_temperatures = [673, 853]

[[plot.data]]
literature = "miiller1971_pd_mp1"
line = true
line_reason = "Each branch is computed from the force constants at steps \
of 0.01 in x, smooth by construction."
branch_reason = "Branches are labelled by their polarisation where \
symmetry fixes it (checked as eigenvectors of the dynamical matrix): L \
along the wave vector, T across it (two equal branches along Gamma-X and \
Gamma-L), T1 along [1,-1,0] and T2 along [0,0,1] for Gamma-K-X. Along X-W-X \
(1,x,0) the branch polarised along [0,0,1] is T001, and the other two mix \
[1,0,0] and [0,1,0]: Lambda the lower and Pi the upper, the labels of \
Miiller and Brockhouse matched by the energies (within 0.6% rms)."
vdos_of_datafile = "Pd_sg225_mp1.ncmat"
extra = true

[[plot.data]]
literature = "miiller1971_pd_mp2"
line = true
line_reason = "Each branch is computed from the force constants at steps \
of 0.01 in x, smooth by construction."
branch_reason = "As for MP1."
vdos_of_datafile = "Pd_sg225_mp2.ncmat"
extra = true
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
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    g, dg = furukawa_gamma
    compare.export_validation( fn, validation.lstrip( '\n' ).format(
        g0 = g - dg, g1 = g + dg, doi = furukawa_doi ) )
    ARB = ref( [ 'J.W.Arblaster' ], 'A re-assessment of the thermodynamic '
               'properties of palladium: improved values for the enthalpy of '
               'fusion', 'Johnson Matthey Technology Review 62 (2018) 48-59',
               2018, arblaster_doi )
    T, cp, S = arblaster()
    compare.export_literature(
        'arblaster2018_pd', ARB, 'Selected heat capacity of palladium from 5 '
        'to 298.15 K, Table I of the publication: an evaluation based mainly '
        'on the measurements of Boerstoel et al., Clusius and Schachinger and '
        'Mitacek and Aston. The electronic part is included.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )
    compare.export_literature(
        'arblaster2018_pd_entropy', ARB, 'Selected entropy of palladium from '
        '5 to 298.15 K, Table I of the publication (an evaluation, from the '
        'selected heat capacity). The electronic part is included.',
        'entropy', [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ] )
    compare.export_literature(
        'butt1988_pd', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of palladium at 293 K, the value recommended in'
        ' Table 1 of the publication from diffraction measurements.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )
    export_dispersion()
    for f in ( fn_mp1, fn_mp2 ):
        compare.export_datafile( f )

def export_dispersion():
    # Phonons of Table 3 of Miiller and Brockhouse (a series per temperature
    # and branch, the two rows flagged as misprints left out), and the
    # branches of MP1 and MP2.
    mref = ref( [ 'A.P.Miiller', 'B.N.Brockhouse' ], 'Crystal dynamics and'
                ' electronic specific heats of palladium and copper',
                'Canadian Journal of Physics 49 (1971) 704-723', 1971,
                '10.1139/p71-087' )
    series = []
    for T in temps:
        for ( n, b ), ( x, y, dy ) in miiller( T ).items():
            series.append( { 'temperature_K' : float( T ), 'direction' : n,
                             'branch' : b, 'xi' : x, 'frequency_THz' : y,
                             'frequency_err_THz' : dy } )
    compare.export_literature(
        'miiller1971_pd', mref, 'Phonon frequencies of palladium at 120, 296,'
        ' 673 and 853 K measured by inelastic neutron scattering (triple'
        ' axis), Table 3 of the publication, with the errors printed (about'
        ' twice standard deviations, p. 707), along [0,0,z] (Gamma-X),'
        ' [0,z,z] (Gamma-K-X), [z,z,z] (Gamma-L) and [0,z,1] (X-W-X), z in'
        ' units of 2 pi/a, with the branch labels printed there. Left out as'
        ' probable misprints: 3.44 THz at [0,0.8,1] Lambda, 120 K (4.44 at'
        ' 296 K, 4.53 from the force constants at 120 K) and 2.75 THz at'
        ' [0,0.15,0.15] L, 120 K (2.46 at 296 K, 2.56 from the force'
        ' constants at 120 K).', 'dispersion', series )
    for key, T in ( ( 'MP1', 120 ), ( 'MP2', 296 ) ):
        series = []
        for name, ( _, _, _, xmax, _ ) in directions.items():
            x = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100, 2 )
            br = branches( produce.shells( key ), name, x )
            series += [ { 'temperature_K' : float( T ), 'direction' : name,
                          'branch' : lbl, 'xi' : [ float( v ) for v in x ],
                          'frequency_THz' : [ float( f'{v:.4g}' )
                                              for v in y ] }
                        for lbl, y in br.items() ]
        compare.export_literature(
            f'miiller1971_pd_{key.lower()}', mref, 'Phonon branches of'
            f' palladium calculated from the eighth neighbour force constants'
            f' {key} (Table 6 of the publication) fitted to the phonons'
            f' measured at {T} K, along Gamma-X, Gamma-K-X, Gamma-L and X-W-X,'
            ' at steps of 0.01 in x.', 'dispersion', series,
            calculated = True )

def summary():
    for t in ( 293.15, 100, 20 ):
        info = NC.createInfo( f'{data_file()};temp={t}K' )
        a = info.atominfos[0]
        print( f'{fn}: density {info.density:.4f} g/cm3, msd at {t}K '
               f'{a.msd:.6f} Aa^2, Debye temperature '
               f'{a.debyeTemperature:.1f}K' )
    E, g = compare.full_vdos( data_file() )
    print( f'mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    plot_msd( plt )
    plot_heat( plt )
    plot_dispersion( plt )
    miiller_numbers()
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
