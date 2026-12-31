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
# VDOS curve, heat capacity and entropy against Desai 1986 and NIST-JANAF
# Fe-004, and msd against measured and modelled Debye-Waller factors.
# Printed: the numbers of the README (also the total cross sections against
# EXFOR). Also the files for ncrystal-datalib: validation plots and data
# from publications.

import csv

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Fe_sg229_Iron-alpha.ncmat'
el = 'Fe'
a = 2.8676
vdos_label = 'Minkiewicz et al. 1967 (digitised)'
cifs = [
    ( 'COD 9008536 (Wyckoff 1963, 298K, a=2.8665)',
      'cod_9008536.cif' ),
    ( 'COD 9006588 (Zhang and Guyot 1999, a=2.8658)',
      'cod_9006588.cif' ),
    ( 'COD 9013414 (Davey 1925, a=2.858)',
      'cod_9013414.cif' ),
    ( 'COD 9013463 (Jette and Foote 1935, a=2.8604)',
      'cod_9013463.cif' ),
    ( 'mp-13 (DFT, a=2.8630)',
      'mp-13.cif' ) ]
janaf_table = 'Fe-004'
# P. D. Desai, J. Phys. Chem. Ref. Data 15 (1986) 967: recommended Cp of
# Table 1 (input/desai1986_table1.csv, from gamma T + beta T^3 below 5K),
# gamma (J/(K^2 mol)) and Debye temperature at 0K (K) with their
# uncertainties (p. 968), S(298.15K) (J/(K mol), table), relative
# uncertainty of Cp (p. 972).
desai_csv = 'desai1986_table1.csv'
desai_src = 'Desai 1986'
desai_id = 'desai1986_fe'
desai_title = 'Thermodynamic properties of iron and silicon'
desai_pub, desai_year, desai_doi = '15 (1986) 967', 1986, '10.1063/1.555761'
desai_where = 'Table 1 (p. 968)'
desai_note = ( 'Below 5 K from gamma T + beta T^3, with the gamma and Debye'
               ' temperature at 0 K recommended there.' )
gamma, gamma_err = 4.942e-3, 0.11e-3
theta0 = ( 465.0, 3.0 )
s298 = 27.085

def cp_unc( T ):
    return np.where( np.asarray( T ) < 10, 0.03, 0.015 )

# R. J. Corruccini and J. J. Gniewek, NBS Monograph 29 (1961), Table 2.1:
# linear thermal expansion coefficient alpha (1e-6/K) of iron from 20 to
# 300K (zero at 0K), and H. M. Ledbetter and R. P. Reed, J. Phys. Chem.
# Ref. Data 2 (1973) 531, Table 14 (p. 580): best value of the isothermal
# bulk modulus K_T of iron at room temperature, 1.649(25)e12 dyn/cm^2
# (GPa).
alpha = ( ( 0, 0.0 ), ( 20, 0.1 ), ( 30, 0.3 ), ( 40, 0.7 ), ( 50, 1.3 ),
          ( 60, 2.0 ), ( 70, 2.8 ), ( 80, 3.5 ), ( 90, 4.2 ), ( 100, 4.9 ),
          ( 120, 6.3 ), ( 140, 7.6 ), ( 160, 8.6 ), ( 180, 9.4 ),
          ( 200, 10.0 ), ( 220, 10.5 ), ( 240, 10.9 ), ( 260, 11.3 ),
          ( 273, 11.4 ), ( 280, 11.5 ), ( 293, 11.6 ), ( 300, 11.7 ) )
bulk = 164.9
# Comparisons: ranges of temperature (K) of the rows of Desai, and the
# temperatures (K) of the entropy.
cp_ranges = ( ( 1, 5 ), ( 6, 10 ), ( 15, 30 ), ( 40, 60 ), ( 70, 100 ),
              ( 110, 200 ), ( 210, 298.15 ) )
s_at = ( 10, 20, 50, 100, 200, 298.15 )
exfor = [
           '13733005', '11714002', '11714003', '11714004', '11732002',
           '11732014', '11732016', '30177002' ]
name = 'iron'
sears_dos = ( 'Minkiewicz, Shirane and Nathans, '
              'Physical Review 162 (1967) 528' )

def table( name ):
    # Rows of a CSV table in input/ (comment lines starting with #).
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def paren( v ):
    # Value and error of a number printed as 0.26(1).
    x, d = v.rstrip( ')' ).split( '(' )
    dec = len( x.split( '.' )[1] ) if '.' in x else 0
    return float( x ), float( d ) * 10.0**-dec

def butt():
    # B (Aa^2) at 293K and its error, from Table 1 of Butt et al. 1988.
    return paren( table( 'butt1988_table1.csv' )[0]['B_AA2'] )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15 with
    # their Table 1, with f_-1 + (pi^2/3) alpha y^2 below y = 0.2.
    r = table( 'sears1991_tables.csv' )[0]
    y = np.asarray( T, dtype = float ) / float( r['T_m_K'] )
    J = np.where( y < 0.2, float( r['f_m1'] ) + np.pi**2 / 3
                  * float( r['alpha'] ) * y**2,
                  2 * float( r['f_m2'] ) * y + 1 / ( 6 * y )
                  - float( r['f_2'] ) / ( 360 * y**3 ) )
    return 39.904 * J / ( float( r['M'] ) * float( r['nu_m_THz'] ) ) / (
        8 * np.pi**2 )

def files():
    return ( ( compare.old( vdos_label ), matutils.subdir( 'input' ) / fn ), )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{inp / fn};temp=293.15K;comp=bragg' )
    wl = np.linspace( 0.5, 2.2 * a, 1501 )
    ref = m.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    ax.plot( wl, ref, lw = 1.4, color = '0.55',
             label = f'{fn} (NCrystal 4.4.6), a={a:g}' )
    for i, ( lbl, cif ) in enumerate( cifs ):
        x = plots.bragg_from_cif( inp / cif, m.info )
        xs = x.scatter.xsect( wl = wl )
        ax.plot( wl, xs, '--' if cif.startswith( 'mp-' ) else ':', lw = 1,
                 color = f'C{i}', label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| '
               f'{np.abs( xs - ref ).mean() / ref.mean():.2%}, density '
               f'{x.info.density:.4f} (file {m.info.density:.4f}) g/cm3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( f'{el} at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, g = compare.full_vdos( files()[0][1] )
    info = NC.createInfo( str( files()[0][1] ) )
    e0 = info.dyninfos[0].vdosOrigEgrid()[0]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    st = compare.style( files()[0][0] )
    ax.plot( 1e3 * E, g / 1e3, label = files()[0][0], **st )
    ax.axvline( 1e3 * e0, color = 'k', lw = 0.5, ls = ':' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )
    lo = e0 >= E
    kt = 2 * compare.KB * 293.15
    w = np.where( E > 0, g / np.where( E > 0, E, 1 ) / np.tanh(
        np.where( E > 0, E, 1 ) / kt ), g[1] * kt / E[1]**2 )
    print( f'VDOS: mean energy {1e3 * np.trapezoid( E * g, E ):.2f} meV, '
           f'grid from {1e3 * e0:.2f} to {1e3 * E[-1]:.2f} meV, modes below '
           f'the grid {np.trapezoid( g[lo], E[lo] ):.2%}, their part of the '
           'msd at 293.15K '
           f'{np.trapezoid( w[lo], E[lo] ) / np.trapezoid( w, E ):.2%}' )

def janaf_ref():
    # T, Cp and S (J/(K mol)) of NIST-JANAF from 100 to 300K.
    return compare.janaf( janaf_table, tmin = 100, tmax = 300 )

def desai_cp( tmin = 1.0 ):
    # T (K) and Cp (J/(K mol)) of the table of Desai, from tmin (the lattice
    # part below 1K is lost in the rounding of Cp).
    r = table( desai_csv )
    t, cp = ( np.array( [ float( x[k] ) for x in r ] )
              for k in ( 'T_K', 'Cp' ) )
    return t[t >= tmin], cp[t >= tmin]

def desai_s():
    # Entropy (J/(K mol)) integrated from the Cp of Desai (trapezoids of
    # Cp/T), from that of gamma T + beta T^3 (theta0) at the first row.
    T, cp = desai_cp( 0.0 )
    beta = 12 * np.pi**4 / 5 * compare.R / theta0[0]**3
    s0 = gamma * T[0] + beta * T[0]**3 / 3
    return T, s0 + np.concatenate( ( [ 0.0 ], np.cumsum(
        0.5 * ( cp[1:] / T[1:] + cp[:-1] / T[:-1] ) * np.diff( T ) ) ) )

def cp_minus_cv( T ):
    # Cp - Cv = T V beta^2 K_T (J/(K mol)), beta = 3 alpha.
    s = NC.createInfo( str( files()[0][1] ) ).structure_info
    v = 1e-30 * s['volume'] / s['n_positions'] * 6.02214076e23
    ta, a = np.array( alpha ).T
    return np.asarray( T ) * v * ( 3e-6 * np.interp( T, ta, a ) )**2 * (
        1e9 * bulk )

def lattice( T, cp ):
    # Measured Cp as the harmonic Cv of the lattice (less gamma T and Cp -
    # Cv), and its relative uncertainty (from those of Cp and gamma).
    cv = cp - gamma * T - cp_minus_cv( T )
    return cv, np.hypot( cp_unc( T ) * cp, gamma_err * T ) / cv

def cv_of( E, g, T ):
    return np.array( [ compare.cv( E, g, t ) for t in np.atleast_1d( T ) ] )

def theta_zero( E, g ):
    # Debye temperature at 0K of a VDOS curve, from its Cv at 1K (in the E^2
    # part of the curve).
    return ( 12 * np.pi**4 / 5 * compare.R / compare.cv( E, g, 1.0 ) )**(
        1 / 3 )

def thermo_numbers():
    # Cv of the curve against the lattice part of the Cp of Desai: mean
    # Cv/Cv(measured)-1, its range, the mean uncertainty and the mean share
    # of Cp - Cv over the rows in cp_ranges; the entropy against that of
    # Desai less gamma T at s_at (S/S-1, and the change of the phonon
    # energies it implies), and the same against NIST-JANAF.
    T, cp = desai_cp()
    cvm, u = lattice( T, cp )
    E, g = compare.full_vdos( files()[0][1] )
    r = cv_of( E, g, T ) / cvm - 1
    rows = []
    for lo, hi in cp_ranges:
        k = ( lo <= T ) & ( hi >= T )
        rows.append( ( lo, hi, r[k].mean(), r[k].min(), r[k].max(),
                       u[k].min(), u[k].max(),
                       ( cp_minus_cv( T[k] ) / cvm[k] ).mean() ) )
    ts, S = desai_s()
    at = np.asarray( s_at, dtype = float )
    sm = np.interp( at, ts, S ) - gamma * at
    sc = np.array( [ compare.entropy( E, g, t ) for t in at ] )
    # Uncertainty of the entropy, for fully correlated errors of Cp.
    w = cp_unc( T ) * cp / T
    su = w[0] * T[0] + np.concatenate( ( [ 0.0 ], np.cumsum(
        0.5 * ( w[1:] + w[:-1] ) * np.diff( T ) ) ) )
    su = np.interp( at, T, su ) + gamma_err * at
    Tj, cpj, Sj = janaf_ref()
    cvj, _ = lattice( Tj, cpj )
    return { 'rows' : rows, 's' : sc / sm - 1, 'su' : su / sm,
             'dlnE' : ( sc - sm ) / ( 3 * compare.R ),
             'theta0' : theta_zero( E, g ), 'T' : T, 'r' : r, 'u' : u,
             'janaf' : ( Tj, cv_of( E, g, Tj ) / cvj - 1,
                         compare.softening( E, g, Tj, Sj, gamma ) ) }

def plot_thermo( plt ):
    # Cv of the curve against the lattice part of the Cp of Desai and of
    # NIST-JANAF (less gamma T and Cp - Cv): Cv/T^3, Cv/Cv(measured)-1 with
    # the uncertainty of Desai, and the change of the phonon energies
    # implied by the entropies less gamma T. Printed: the numbers of the
    # README.
    T, cp = desai_cp()
    cvm, u = lattice( T, cp )
    Tj, cpj, _ = janaf_ref()
    cvj, _ = lattice( Tj, cpj )
    ts, S = desai_s()
    lbl = files()[0][0]
    E, g = compare.full_vdos( files()[0][1] )
    st = compare.style( lbl )
    n = thermo_numbers()
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.geomspace( 1, 300, 200 )
    axs[0].plot( Tc, 1e3 * cv_of( E, g, Tc ) / Tc**3, label = lbl, **st )
    axs[0].plot( T, 1e3 * cvm / T**3, 'ko', ms = 3, label = compare.measured(
        f'{desai_src}, Cp - gamma T - (Cp - Cv)' ) )
    axs[0].plot( Tj, 1e3 * cvj / Tj**3, 'ks', ms = 3, mfc = 'none',
                 label = compare.measured( f'NIST-JANAF {janaf_table},'
                                           ' likewise' ) )
    axs[0].axhline( 1e3 * 12 * np.pi**4 / 5 * compare.R / theta0[0]**3,
                    color = 'k', ls = ':', lw = 0.8, label = 'T^3 law of'
                    f' theta_D(0)={theta0[0]:g}({theta0[1]:g})K, {desai_src}' )
    axs[1].fill_between( T, -100 * u, 100 * u, color = '0.85',
                         label = f'uncertainty of {desai_src}' )
    axs[1].plot( T, 100 * n['r'], marker = 'o', ms = 3,
                 label = f'{lbl}, against {desai_src}', **st )
    axs[1].plot( Tj, 100 * n['janaf'][1], 's', ms = 3, mfc = 'none',
                 color = st['color'], label = 'against NIST-JANAF' )
    sel = ts >= 20
    axs[2].plot( ts[sel], 100 * compare.softening( E, g, ts[sel], S[sel],
                                                   gamma ),
                 marker = 'o', ms = 3, label = f'from {desai_src}', **st )
    axs[2].plot( Tj, 100 * n['janaf'][2], 's', ms = 3, mfc = 'none',
                 color = st['color'], label = 'from NIST-JANAF' )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Cv / T^3 of the lattice\n[mJ/(K^4 mol)]' )
    axs[1].set_ylabel( 'Cv / Cv(measured) - 1 [%]' )
    axs[1].set_ylim( -30, 30 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 300 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'thermo.svg' )
    print( f'Entropy integrated from {desai_src} at 298.15K: {S[-1]:.3f}'
           f' (printed {s298:g})' )
    print( f'Debye temperature at 0K: curve {n["theta0"]:.1f}K, {desai_src}'
           f' {theta0[0]:g}({theta0[1]:g})K' )
    print( f'| T [K] | Cv / Cv({desai_src}) - 1 | range | uncertainty |'
           ' Cp - Cv |' )
    for lo, hi, m, a, b, e0, e1, c in n['rows']:
        print( f'| {lo:g} to {hi:g} | {100 * m:+.1f}% | {100 * a:+.1f} to'
               f' {100 * b:+.1f}% | {100 * e0:.1f} to {100 * e1:.1f}% |'
               f' {100 * c:.2f}% |' )
    print( f'Cv/Cv({desai_src})-1 (uncertainty):', ', '.join(
        f'{t:g}K {100 * x:+.1f}% ({100 * e:.1f}%)' for t, x, e
        in zip( n['T'], n['r'], n['u'], strict = True )
        if t in ( 2, 5, 10, 15, 20, 30, 40, 50, 60, 80, 100, 150, 200,
                  298.15 ) ) )
    print( f'Entropy at 298.15K of NIST-JANAF against {desai_src}:'
           f' {janaf_ref()[2][-2] / S[-1] - 1:+.2%}' )
    print( 'Entropy against Desai less gamma T, S/S-1 (uncertainty) and'
           ' phonon energies:', ', '.join(
               f'{t:g}K {100 * s:+.1f}% ({100 * e:.1f}%) {100 * d:+.1f}%'
               for t, s, e, d in zip( s_at, n['s'], n['su'], n['dlnE'],
                                      strict = True ) ) )
    Tj, rj, dj = n['janaf']
    print( 'Against NIST-JANAF less gamma T and Cp - Cv, Cv/Cv-1 and phonon'
           ' energies from S:', ', '.join(
               f'{t:g}K {100 * x:+.1f}% {100 * y:+.1f}%'
               for t, x, y in zip( Tj, rj, dj, strict = True ) ) )
    print( 'Cp - Cv at 100, 200, 298.15K:', ', '.join(
        f'{x:.3f} J/(K mol) ({x / c:.2%})' for x, c in zip(
            cp_minus_cv( [ 100, 200, 298.15 ] ),
            np.interp( [ 100, 200, 298.15 ], T, cp ), strict = True ) ) )

def plot_msd( plt ):
    T = np.linspace( 2, 600, 120 )
    f = files()[0][1]
    m = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd for t in T ]
    lbl = files()[0][0]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, m, label = lbl, **compare.style( lbl ) )
    ts = np.array( [ 20, 50, 100, 150, 200, 293, 400, 500, 600 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (calculated)' )
    b, db = butt()
    k = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ b / k ], [ db / k ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={b:g}({db:g}) Aa^2, Butt et '
                                           'al. 1988' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 600 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    m293 = NC.createInfo( f'{f};temp=293K' ).atominfos[0].msd
    m20 = NC.createInfo( f'{f};temp=20K' ).atominfos[0].msd
    print( f'msd at 293K {m293:.5f} Aa^2 (B {k * m293:.3f} Aa^2): '
           f'{m293 / ( b / k ) - 1:+.1%} against Butt et al. ({b / k:.5f}, '
           f'{( k * m293 - b ) / db:+.1f} sigma), '
           f'{m293 / sears_msd( 293 ) - 1:+.1%}'
           f' against Sears and Shelley ({sears_msd( 293 ):.5f}); at 20K '
           f'{m20:.5f}, Sears and Shelley {sears_msd( 20 ):.5f} '
           f'({m20 / sears_msd( 20 ) - 1:+.1%})' )
    for wl in ( 1.0, 2.0 ):
        x = [ NC.load( f'{f};temp=293K;comp=bragg;vdoslux=3' )
              .scatter.xsect( wl = wl ) ]
        print( f'Bragg cross section at {wl:g} Aa, 293K: {x[0]:.4f} barn' )

def exfor_data( s ):
    # Energies (eV), cross sections (barn) and temperature (K) of an EXFOR
    # subentry in input/.
    E, xs, _ = compare.exfor( s )
    return E, xs, compare.exfor_temperature( s )

def exfor_ratios():
    # Median ratio of the EXFOR data to the file (at the temperature of the
    # data, if given), in ranges of energy.
    f = files()[0][1]
    for s in exfor:
        E, xs, t = exfor_data( s )
        m = NC.load( f'{f};temp={t}K' )
        ok = np.isfinite( xs ) & ( E > 0 )
        r = xs[ok] / ( m.scatter.xsect( ekin = E[ok] )
                       + m.absorption.xsect( ekin = E[ok] ) )
        Eo = E[ok]
        parts = []
        for lo, hi in ( ( 1e-9, 5e-3 ), ( 5e-3, 0.1 ), ( 0.1, 1.0 ),
                        ( 1.0, 10.0 ), ( 10.0, 30.0 ) ):
            k = ( Eo >= lo ) & ( Eo < hi )
            if k.any():
                parts.append( f'{lo:g}-{hi:g} eV {np.median( r[k] ):.3f} '
                              f'({k.sum()}, {r[k].min():.3f}-'
                              f'{r[k].max():.3f})' )
        print( f'EXFOR {s} ({t:g}K, {Eo.min():.3g}-{Eo.max():.3g} eV): '
               'data/file', ', '.join( parts ) )

def summary():
    f = files()[0][1]
    for t in ( 293.15, 20 ):
        info = NC.createInfo( f'{f};temp={t}K' )
        ai = info.atominfos[0]
        print( f'density {info.density:.4f} g/cm3, msd at {t}K '
               f'{ai.msd:.5f} Aa^2, Debye temperature '
               f'{ai.debyeTemperature:.1f}K' )

validation = """\
# Validation of Fe_sg229_Iron-alpha.ncmat against measured total cross
# sections and Debye-Waller factor, and evaluated heat capacities and
# entropies.

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
comment = "Coherent elastic (Bragg) scattering makes up most of the cross \
section of iron below 0.1 eV (10.3 of 14.1 barn at 1.8 Aa wavelength). Below \
the Bragg cut-off at 4.06 Aa (5.0 meV) absorption, inelastic and incoherent \
scattering remain. Harvey et al. 1982 agree within 1.4% from 0.1 to 1 eV and \
are 2.2% higher from 1 to 5.7 eV. In the Bragg region their median is 8% \
lower than the curve, that of Havens and Rainwater 1951 4.5% higher, that of \
Vinhas et al. 1967 (powder of 1 micron grains) 3 to 7% higher, and that of \
Santisteban et al. 2001 1.3% higher: the heights of the Bragg edges depend on \
texture and extinction in the samples. Vinhas et al. agree within 0.1% from \
50 to 145 meV and are 1.3% higher below the cut-off. Palevsky and Hughes \
1953 (300 K) agree within 0.7% below the cut-off. Magnetic Bragg \
scattering (about 8% of the (110) peak) is not modelled."

[[plot.data]]
exfor = "13733005"

[[plot.data]]
exfor = "11714003"

[[plot.data]]
exfor = "11732014"

[[plot.data]]
exfor = "11732016"
extra = true

[[plot.data]]
exfor = "30177002"


[[plot.data]]
literature = "santisteban2001_fe"

[[plot]]
kind = "total_xs"
title = "below the Bragg cut-off, 100 to 1100 K"
cfg = ["temp=100K", "temp=300K", "temp=1100K"]
comment = "Palevsky and Hughes 1953 measured iron below the Bragg cut-off at \
100, 300 and 1100 K. They agree with the curves within 1.4% at 100 and 300 \
K. At 1100 K, over the Curie point (1042 K), they are 19% higher: the \
paramagnetic scattering, and the scattering by spin waves at lower \
temperatures, are not modelled."

[[plot.data]]
exfor = "11714004"

[[plot.data]]
exfor = "11714003"

[[plot.data]]
exfor = "11714002"

[[plot]]
kind = "total_xs"
title = "293 to 1143 K"
cfg = ["temp=293K", "temp=773K", "temp=1143K"]
extra_cfg = ["temp=573K", "temp=673K", "temp=873K", "temp=923K", "temp=973K",
             "temp=1023K", "temp=1073K"]
comment = "Sato et al. 2023 measured iron powder from 293 to 1143 K by \
wavelength-resolved transmission. Below the Bragg cut-off they are 4% higher \
than the curve at 293 K, and 12 to 17% higher from 1023 to 1143 K, as the \
magnetic scattering, which is not modelled, grows towards and beyond the \
Curie point (1042 K). In the Bragg region they are 6 to 8% lower at all \
temperatures."
xmin = 0.002
xmax = 0.1

[[plot.data]]
literature = "sato2023_fe"
extra_temperatures = [573, 673, 873, 923, 973, 1023, 1073]

[[plot]]
kind = "total_xs"
title = "resonances, 174 eV to 335 keV"
cfg = [""]
comment = "Above about 100 eV the resonances of iron shape the cross section. \
NCrystal does not model them: it gives the scattering of the free atoms and \
an absorption proportional to 1/v, 11.2 barn here. Havens and Rainwater 1951 \
measured 17 energies from 174 eV to 335 keV: within 2% of that at 174 and \
225 eV, up to 24% higher at 260 to 430 eV, and 16 to 61% lower from 0.5 to \
335 keV."
xmin = 100
xmax = 5e5

[[plot.data]]
exfor = "11732002"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Recommended heat capacities of Desai 1986 (an evaluation of \
calorimetry, 1 to 298 K, uncertainty 3% below 10 K and 1.5% above) and of \
NIST-JANAF (from 100 K, on request), less the electronic part (gamma = \
4.942(110) mJ/(K^2 mol), Desai 1986). The spin-wave heat capacity of iron \
is not separated in these values (below 5 K Desai gives gamma T + beta T^3) \
and is left in. Fe_sg229_Iron-alpha.ncmat is 14 to 18% above Cp - gamma T at \
40 to 60 K, 5% at 80 K and 2.6% at 100 K, far beyond the uncertainty (1.7%). \
A harmonic Cv can not exceed Cp, so the curve has too many phonons below \
about 20 meV. Its Debye temperature at 0 K is 458 K, against 465(3) K of \
Desai 1986. Below 15 K the uncertainty of gamma is too large to judge the \
lattice part. At 298 K the curve is 4.2% below Cp - gamma T, where Cp - Cv \
(1.7%, from the thermal expansion and bulk modulus) and the magnetic part \
add to Cp."
xmin = 1
xmax = 300

[[plot.data]]
literature = "desai1986_fe"
gamma = [4.832e-3, 5.052e-3]
gamma_reference = "10.1063/1.555761"

[[plot.data]]
literature = "janaf_fe004_fe"
extra = true
gamma = [4.832e-3, 5.052e-3]
gamma_reference = "10.1063/1.555761"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropies integrated from the heat capacities of Desai 1986 \
(27.088 J/(K mol) at 298.15 K, 27.085(80) printed there) and of NIST-JANAF \
(on request, 0.9% higher at 298.15 K), less the electronic part. The \
entropy of Fe_sg229_Iron-alpha.ncmat is 12% too high at 50 K and 8% at 100 \
K (uncertainty about 2%). The entropies of Desai 1986 imply phonon energies \
1.7 to 1.9% higher than those of the curve at 100 to 200 K and 0.9% higher \
at 298 K, those of NIST-JANAF 1.1% higher at 100 to 200 K and equal at 298 K \
(the magnetic part of the entropy is not separated)."
xmin = 2
xmax = 300

[[plot.data]]
literature = "desai1986_fe_entropy"
gamma = [4.832e-3, 5.052e-3]
gamma_reference = "10.1063/1.555761"

[[plot.data]]
literature = "janaf_fe004_fe_entropy"
extra = true
gamma = [4.832e-3, 5.052e-3]
gamma_reference = "10.1063/1.555761"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "B = 0.35(1) Aa^2 of Butt et al. 1988 at 293 K is 2.9% higher than \
that of Fe_sg229_Iron-alpha.ncmat (0.340 Aa^2), within its error. The model \
of Sears and Shelley 1991, fitted to the phonon spectrum of Minkiewicz et al. \
1967 (the source of the curve of Fe_sg229_Iron-alpha.ncmat), is 1.1% lower \
at 293 K."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_fe"
element = "Fe"

[[plot.data]]
literature = "sears1991_fe"
element = "Fe"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of iron is shown: the partial \
spectrum of 57Fe of Toellner et al. 1997 (nuclear resonant inelastic \
scattering), against which the curve was validated, is not among the data \
used."

# EXFOR data which is not used:
# - 31794002 and 31794003 (Vinhas et al. 1981): as coded in EXFOR, a
#   factor of 9 to 12 below all other data. Read as wavelengths (Aa) in the
#   EN column and cross sections in units of 10 barn, their medians are
#   1.005 and 1.058 of the curve: coding errors, left out until corrected.
"""
def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title, 'publication' : publication,
             'year' : year, 'doi' : doi }

def r4( v ):
    return [ float( f'{x:.4g}' ) for x in v ]

def export_thermo():
    # Heat capacity and entropy: the recommended values of Desai (the
    # entropy integrated from them) and NIST-JANAF from 100K.
    T, cp = desai_cp( 0.0 )
    ts, S = desai_s()
    r = ref( [ 'P.D.Desai' ], desai_title, 'Journal of Physical and Chemical'
             f' Reference Data {desai_pub}', desai_year, desai_doi )
    compare.export_literature(
        desai_id, r, f'Heat capacity Cp of {name} from {T[0]:g} to 298.15 K,'
        f' the recommended values of {desai_where} of the publication (with'
        ' the electronic part), from an evaluation of calorimetry, so shown'
        f' as calculated. {desai_note} Uncertainties as stated there: 3%'
        ' below 10 K, 1.5% from 10 to 298.15 K.', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp,
            'cp_err_J_per_K_mol' : r4( cp_unc( T ) * cp ) } ],
        calculated = True )
    compare.export_literature(
        f'{desai_id}_entropy', r, f'Entropy of {name} from {T[0]:g} to'
        f' 298.15 K, integrated from the recommended heat capacities of'
        f' {desai_where} of the publication (trapezoids of Cp/T, from gamma T'
        f' + beta T^3 at {T[0]:g} K with the gamma and Debye temperature at 0'
        f' K recommended there): {S[-1]:.3f} J/(K mol) at 298.15 K against'
        f' {s298:g} J/(K mol) printed there.', 'entropy',
        [ { 'temperatures_K' : ts, 's_J_per_K_mol' : r4( S ) } ],
        calculated = True )
    T, cp, S = janaf_ref()
    r = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
             f' Edition, table {janaf_table} ({name}, crystal)',
             'Journal of Physical and Chemical Reference Data, Monograph'
             ' 9 (1998)', 1998, '10.18434/T42S31' )
    what = ( f'of {name} from 100 to 298.15 K, from table {janaf_table}'
             ' of NIST-JANAF. An evaluation of calorimetry, so shown as'
             ' calculated.' )
    jid = f'janaf_{janaf_table.replace( "-", "" ).lower()}_{el.lower()}'
    for ident, q, k, v, w in (
            ( jid, 'heat_capacity', 'cp_J_per_K_mol', cp, 'Heat capacity' ),
            ( f'{jid}_entropy', 'entropy', 's_J_per_K_mol', S, 'Entropy' ) ):
        compare.export_literature(
            ident, r, f'{w} {what}', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def export_dw():
    # Debye-Waller factors: recommended by Butt et al. 1988, and the model
    # of Sears and Shelley 1991.
    b, db = butt()
    compare.export_literature(
        f'butt1988_{el.lower()}', ref(
            [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis', 'G.Heger' ],
            'Compilation of temperature factors of cubic elements',
            'Acta Crystallographica A44 (1988) 396-398', 1988,
            '10.1107/S0108767387011929' ),
        f'Debye-Waller factor of {name} at 293 K, the value recommended in'
        ' Table 1 of the publication, an average of the X-ray and neutron'
        ' diffraction measurements of its Table 2.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b ],
                              'b_err_AA2' : [ db ] } ] )
    s = table( 'sears1991_tables.csv' )[0]
    ts = np.array( [ 10, 20, 50, 77, 100, 150, 200, 293, 400, 600, 800,
                     1000 ], dtype = float )
    b293 = 8 * np.pi**2 * float( sears_msd( 293.0 ) )
    compare.export_literature(
        f'sears1991_{el.lower()}', ref(
            [ 'V.F.Sears', 'S.A.Shelley' ], 'Debye-Waller factor for'
            ' elemental crystals', 'Acta Crystallographica A47 (1991)'
            ' 441-446', 1991, '10.1107/S0108767391002970' ),
        f'Debye-Waller factor B of {name} from the model of the publication'
        ' (eqs. 14 and 15, with f_-1 + (pi^2/3) alpha y^2 below T = 0.2'
        f' T_m), with the coefficients of its Table 1 for {el} (nu_m'
        f' {s["nu_m_THz"]} THz, T_m {s["T_m_K"]} K, alpha {s["alpha"]},'
        f' f_-2 {s["f_m2"]}, f_-1 {s["f_m1"]}, f_2 {s["f_2"]}), fitted to'
        f' the phonon spectrum of {sears_dos}. Calculated from these'
        f' coefficients at the temperatures given (B = {b293:.3f} Aa^2 at'
        f' 293 K, {s["B293_model"]} in Table 2 of the publication).',
        'debye_waller_b', [ { 'temperatures_K' : ts, 'b_AA2' : r4(
            8 * np.pi**2 * sears_msd( ts ) ) } ], calculated = True )

def datalib():
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    compare.export_validation( fn, validation )
    export_thermo()
    export_dw()

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo( plt )
    plot_msd( plt )
    exfor_ratios()
    summary()
    datalib()

if __name__ == '__main__':
    main()
