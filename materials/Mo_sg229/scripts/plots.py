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
# VDOS curve, heat capacity and entropy against Desai 1987 and NIST-JANAF
# Mo-002, and msd against measured and modelled Debye-Waller factors.
# Printed: the numbers of the README (also the total cross sections against
# EXFOR). Also the files for ncrystal-datalib: validation plots and data
# from publications (with the dispersion and the model of Powell et al.
# 1977 recalculated by scripts/powell.py, and its VDOS for the comparison
# of curves).

import csv

import NCrystal as NC
import numpy as np
import powell

from ncdataprep import compare, matutils, plots

fn = 'Mo_sg229.ncmat'
el = 'Mo'
a = 3.1473
vdos_label = 'Landolt-Boernstein (296K)'
cifs = [
    ( 'COD 9008543 (Wyckoff 1963, a=3.1473)',
      'cod_9008543.cif' ),
    ( 'COD 9012432 (Jette and Foote 1935, a=3.1410)',
      'cod_9012432.cif' ),
    ( 'mp-129 (DFT, a=3.1676)',
      'mp-129.cif' ) ]
janaf_table = 'Mo-002'
# P. D. Desai, J. Phys. Chem. Ref. Data 16 (1987) 91: recommended Cp of
# Table 9 (input/desai1987_table9.csv, normal state, from gamma T + beta T^3
# below 4K), gamma (J/(K^2 mol)) and Debye temperature at 0K (K) with their
# uncertainties (p. 98), S(298.15K) (J/(K mol), table), relative
# uncertainty of Cp (p. 101).
desai_csv = 'desai1987_table9.csv'
desai_src = 'Desai 1987'
desai_id = 'desai1987_mo'
desai_title = 'Thermodynamic properties of manganese and molybdenum'
desai_pub, desai_year, desai_doi = '16 (1987) 91', 1987, '10.1063/1.555794'
desai_where = 'Table 9 (p. 98)'
desai_note = ( 'Normal state (below 0.912 K in a magnetic field), below 4 K'
               ' from gamma T + beta T^3, with the gamma and Debye'
               ' temperature at 0 K recommended there.' )
gamma, gamma_err = 1.85e-3, 0.02e-3
theta0 = ( 430.0, 20.0 )
s298 = 28.592

def cp_unc( T ):
    return np.where( np.asarray( T ) < 10, 0.03, 0.015 )

# R. J. Corruccini and J. J. Gniewek, NBS Monograph 29 (1961), Table 2.1:
# linear thermal expansion coefficient alpha (1e-6/K) of molybdenum from 10
# to 300K (zero at 0K), and K. W. Katahara, M. H. Manghnani, L. C. Ming and
# E. S. Fisher, report CONF-760716-4 (Argonne National Laboratory, 1976),
# https://www.osti.gov/biblio/7317845, Table 2 (p. 19): isothermal bulk
# modulus K_T of molybdenum from ultrasonic measurements, 2.6099 Mbar at
# 25C (GPa).
alpha = ( ( 0, 0.0 ), ( 10, 0.01 ), ( 20, 0.06 ), ( 30, 0.2 ), ( 40, 0.5 ),
          ( 50, 0.8 ), ( 60, 1.2 ), ( 70, 1.7 ), ( 80, 2.1 ), ( 90, 2.48 ),
          ( 100, 2.80 ), ( 120, 3.39 ), ( 140, 3.77 ), ( 160, 4.13 ),
          ( 180, 4.42 ), ( 200, 4.63 ), ( 220, 4.78 ), ( 240, 4.89 ),
          ( 260, 4.98 ), ( 273, 5.02 ), ( 280, 5.04 ), ( 293, 5.07 ),
          ( 300, 5.09 ) )
bulk = 261.0
# Comparisons: ranges of temperature (K) of the rows of Desai, and the
# temperatures (K) of the entropy.
cp_ranges = ( ( 1, 4 ), ( 5, 10 ), ( 15, 20 ), ( 25, 50 ), ( 60, 100 ),
              ( 110, 200 ), ( 210, 298.15 ) )
s_at = ( 10, 20, 50, 100, 200, 298.15 )
exfor = [
           '30413002', '21278015', '21376005', '31594002', '11915002',
           '30795002', '31603002' ]
name = 'molybdenum'
sears_dos = ( 'Powell, Martel and Woods, '
              'Canadian Journal of Physics 55 (1977) 1601' )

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
    beta = compare.debye_t3( theta0[0] )
    s0 = gamma * T[0] + beta * T[0]**3 / 3
    return T, s0 + np.concatenate( ( [ 0.0 ], np.cumsum(
        0.5 * ( cp[1:] / T[1:] + cp[:-1] / T[:-1] ) * np.diff( T ) ) ) )

def cp_minus_cv( T ):
    # Cp - Cv = T V beta^2 K_T (J/(K mol)), beta = 3 alpha.
    ta, a = np.array( alpha ).T
    return compare.cp_minus_cv( files()[0][1], T, 3e-6 * np.interp( T, ta, a ),
                                1e9 * bulk )

def lattice( T, cp ):
    # Measured Cp as the harmonic Cv of the lattice (less gamma T and Cp -
    # Cv), and its relative uncertainty (from those of Cp and gamma).
    cv = cp - gamma * T - cp_minus_cv( T )
    return cv, np.hypot( cp_unc( T ) * cp, gamma_err * T ) / cv

def cv_of( E, g, T ):
    return np.array( [ compare.cv( E, g, t ) for t in np.atleast_1d( T ) ] )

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
             'dE' : compare.softening( E, g, at, sm ),
             'theta0' : compare.theta0( E, g ), 'T' : T, 'r' : r, 'u' : u,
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
    axs[0].axhline( 1e3 * compare.debye_t3( theta0[0] ),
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
               for t, s, e, d in zip( s_at, n['s'], n['su'], n['dE'],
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
# Validation of Mo_sg229.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
comment = "Bragg scattering makes up most of the cross section of molybdenum \
below 0.1 eV (4.9 of 7.7 barn at 1.8 Aa wavelength), absorption most of the \
rest. At 1 Aa inelastic scattering is 0.98 barn of the total 6.9 barn. \
Kropff Moreno et al. 1978, on lathe shavings made to remove the texture of \
the rolled sheet, are 2 to 3% lower than the curve from 5 meV to 10 eV and \
4% higher below the Bragg cut-off (4.1 meV). Levin et al. 1951 agree within \
0.3% from 0.1 to 1 eV, Meaze et al. 2007 are 6% lower at 16 to 100 meV and \
2% higher from 1 to 10 eV, Wang et al. 2008 are 4 to 10% lower. Over 10 eV \
the resonances of the isotopes are not modelled. Shown on request: Egelstaff \
1953 (1.2 to 5.7 meV, as Kropff Moreno et al. there), Egelstaff and Taylor \
1950 (rolled sheet, read from a figure: 3% higher than the curve in the \
Bragg region and 13 to 14% higher from 0.1 to 8 eV, above all other sets) \
and Salama and Mazher 1984 (metal sheets, 8 to 14% lower than the curve from \
5 meV to 2 eV)."

[[plot.data]]
exfor = "30413002"

[[plot.data]]
exfor = "11915002"

[[plot.data]]
exfor = "31594002"

[[plot.data]]
exfor = "31603002"

[[plot.data]]
exfor = "21278015"
extra = true

[[plot.data]]
exfor = "21376005"
note = "read from a figure"
extra = true

[[plot.data]]
exfor = "30795002"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Recommended heat capacities of Desai 1987 (an evaluation of \
calorimetry, normal state, uncertainty 3% below 10 K and 1.5% above) and of \
NIST-JANAF (from 100 K, on request), less the electronic part (gamma = \
1.85(2) mJ/(K^2 mol), Desai 1987). Mo_sg229.ncmat is within 0.8% of Desai \
1987 from 60 to 298 K and within -4.4 to +2.5% from 20 to 50 K. Below 20 K \
the values of Desai do not agree with each other: below 4 K they follow \
his Debye temperature at 0 K of 430(20) K, from 6 to 15 K their lattice part \
falls to 36% below that T^3 law (as for a Debye temperature of 500 K), then \
rises again. The curve is 17% below them at 2 to 4 K and 24 to 30% above at 10 \
to 15 K. Its Debye temperature at 0 K, 457 K, is close to the median, 458 K, \
of the 21 measured values listed by Desai (375 to 527 K). Cp - Cv (0.7% at 298 \
K, from the thermal expansion and bulk modulus) is not subtracted in the \
plot."
xmin = 1
xmax = 300

[[plot.data]]
literature = "desai1987_mo"
gamma = [1.83e-3, 1.87e-3]
gamma_reference = "10.1063/1.555794"

[[plot.data]]
literature = "janaf_mo002_mo"
extra = true
gamma = [1.83e-3, 1.87e-3]
gamma_reference = "10.1063/1.555794"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropies integrated from the heat capacities of Desai 1987 \
(28.581 J/(K mol) at 298.15 K, 28.592(80) printed there) and of NIST-JANAF \
(on request), less the electronic part. The entropy at a temperature tests \
the phonon energies there. The entropy of Mo_sg229.ncmat is within 1% of \
that of Desai 1987 from 50 to 298 K (uncertainty 1.6%), and both imply \
phonon energies within 0.3% of those of the curve from 50 to 298 K (Desai \
1987 2.9% at 20 K). At 20 \
K it is 9% higher, from the disagreement of the values of Desai below 20 \
K."
xmin = 2
xmax = 300

[[plot.data]]
literature = "desai1987_mo_entropy"
gamma = [1.83e-3, 1.87e-3]
gamma_reference = "10.1063/1.555794"

[[plot.data]]
literature = "janaf_mo002_mo_entropy"
extra = true
gamma = [1.83e-3, 1.87e-3]
gamma_reference = "10.1063/1.555794"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "B = 0.25(2) Aa^2 of Butt et al. 1988 at 293 K is 14% higher than \
that of Mo_sg229.ncmat (0.220 Aa^2), 1.5 times its error. The model of Sears \
and Shelley 1991, fitted to the phonon spectrum of the same force constants \
(Powell et al. 1977), agrees within 0.2% at 293 K. Phonons 6.5% softer, \
which match Butt et al., would lower the Bragg cross section by 2.8% at 1 \
Aa wavelength (6.6% at 0.6 Aa)."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_mo"
element = "Mo"

[[plot.data]]
literature = "sears1991_mo"
element = "Mo"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-H", "Gamma-N", "Gamma-P-H"]
direction_vectors = {{ "Gamma-H" = [1, 0, 0], "Gamma-N" = [1, 1, 0], \
"Gamma-P-H" = [1, 1, 1] }}
comment = "Powell et al. 1977 measured 139 phonon frequencies of molybdenum \
at 296 K (Table 8). The seventh-neighbour Born-von Karman model they fitted \
to them (Table 9), whose phonon spectrum is the VDOS curve of Mo_sg229.ncmat \
(read off a figure of Landolt-Boernstein), recalculated from the printed \
constants, reproduces them with a root mean square deviation of {rms:.1f}% \
(chi^2 per mode {chi2:.2f}, Kohn anomalies missed). Its elastic constants, \
c11 {c11:.0f}, c12 {c12:.0f} and c44 {c44:.0f} GPa, differ from those of \
Featherston and Neighbours 1963 at 300 K ({f11:.0f}, {f12:.0f} and {f44:.0f} \
GPa): its transverse sound velocity of c44 is 5% low, that of (c11 - c12)/2 \
7% high. xi is along [xi,0,0], [xi,xi,0] and [xi,xi,xi] in reciprocal units \
of the cubic cell (H at xi=1, N at 0.5, P at 0.5)."

[[plot.data]]
literature = "powell1977_mo"

[[plot.data]]
literature = "featherston1963_mo"

[[plot.data]]
literature = "powell1977_mo_model"
line = true
line_reason = "Each branch is computed from the printed force constants at \
steps of 0.01 in xi, smooth by construction."
branch_reason = "Branches are labelled by their polarisation, fixed by \
symmetry along each direction (checked as eigenvectors of the dynamical \
matrix): L along the wave vector, T (two equal branches) across it, and \
along [xi,xi,0] T1 along [1,-1,0] (Sigma4) and T2 along [0,0,1] (Sigma3)."
vdos_of_cfg = ""

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of molybdenum is shown: the \
spectra in the sources of Mo_sg229.ncmat are calculated from force constants \
fitted to the measured dispersion."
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

def export_dispersion():
    # Dispersion: the frequencies of Table 8 of Powell et al., the branches
    # of their model (Table 9) and the sound velocities of Featherston and
    # Neighbours at 300 K. Also the VDOS of the model for the comparison of
    # curves.
    pr = ref( [ 'B.M.Powell', 'P.Martel', 'A.D.B.Woods' ], 'Phonon'
              ' properties of niobium, molybdenum, and their alloys',
              'Canadian Journal of Physics 55 (1977) 1601-1612', 1977,
              '10.1139/p77-204' )
    pts = powell.measured_points()
    ser = []
    for d, b in dict.fromkeys( ( d, b ) for d, b, *_ in pts ):
        sel = [ p for p in pts if p[:2] == ( d, b ) ]
        ser.append( { 'temperature_K' : 296.0, 'direction' : d,
                      'branch' : b, 'xi' : [ p[2] for p in sel ],
                      'frequency_THz' : [ p[3] for p in sel ],
                      'frequency_err_THz' : [ p[4] for p in sel ] } )
    compare.export_literature(
        'powell1977_mo', pr, 'Phonon frequencies of molybdenum measured by'
        ' coherent inelastic neutron scattering at 296 K, with their errors,'
        ' Table 8 of the publication, along [xi,0,0], [xi,xi,0] (T1 is the'
        ' branch printed as Sigma4, polarised along [1,-1,0], T2 that'
        ' printed as Sigma3, along [0,0,1], by their frequencies at N) and'
        ' [xi,xi,xi] (beyond P at xi = 0.5 the branches printed as F1 and'
        ' F3), xi in reciprocal units of the cubic cell.', 'dispersion',
        ser )
    c = powell.featherston( 300 )
    compare.export_literature(
        'featherston1963_mo', ref( [ 'F.H.Featherston', 'J.R.Neighbours' ],
                                   'Elastic constants of tantalum, tungsten,'
                                   ' and molybdenum', 'Physical Review 130'
                                   ' (1963) 1324-1333', 1963,
                                   '10.1103/PhysRev.130.1324' ),
        'Sound velocities of molybdenum at 300 K along [xi,0,0], [xi,xi,0]'
        ' (T1 polarised along [1,-1,0], T2 along [0,0,1]) and [xi,xi,xi],'
        ' calculated from the elastic constants c11, c12, c44 ='
        f' {c[0]:.2f}, {c[1]:.2f}, {c[2]:.2f} GPa of Table IV of the'
        ' publication (ultrasound) and the density of the cell of'
        f' {fn} (a = {a} Aa).', 'sound_velocity',
        [ { 'direction' : d, 'branch' : b, 'velocity_m_per_s' : round( v ),
            'method' : 'elastic constants' }
          for ( d, b ), v in powell.sound_velocities( c ).items() ] )
    series = []
    for name, ( _, xmax, _ ) in powell.directions.items():
        xi = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100, 2 )
        for lbl, y in powell.branches( name, xi ).items():
            series.append( { 'temperature_K' : 296.0, 'direction' : name,
                             'branch' : lbl, 'xi' : [ float( v ) for v in xi ],
                             'energy_meV' : r4( y ) } )
    compare.export_literature(
        'powell1977_mo_model', pr, 'Phonon branches of molybdenum calculated'
        ' from the force constants of the seventh-neighbour tensor'
        ' Born-von Karman model of Table 9 of the publication (fitted there'
        ' to the frequencies measured at 296 K), as printed, along [xi,0,0],'
        ' [xi,xi,0] and [xi,xi,xi] in reciprocal units of the cubic cell, at'
        ' steps of 0.01 in xi.', 'dispersion', series, calculated = True )
    d = np.loadtxt( matutils.subdir( 'output' ) / 'vdos_powell.txt' )
    compare.export_vdos( fn, [ {
        'label' : 'Born-von Karman model of Powell et al. 1977, recalculated',
        'element' : el, 'origin' : 'VDOS of the seventh-neighbour tensor'
        ' Born-von Karman model of B. M. Powell, P. Martel and A. D. B.'
        ' Woods, Can. J. Phys. 55 (1977) 1601, doi 10.1139/p77-204, Table 9'
        ' (296 K), on a 128^3 mesh (scripts/powell.py), the model behind the'
        f' curve of {fn}', 'energy_eV' : d[:, 0], 'density' : d[:, 1] } ] )

def datalib():
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    res = powell.numbers()
    f0 = powell.featherston( 300 )
    c11, c12, c44 = res['elastic_GPa']
    compare.export_validation( fn, validation.format(
        rms = 100 * res['rms'], chi2 = res['chi2'], c11 = c11, c12 = c12,
        c44 = c44, f11 = f0[0], f12 = f0[1], f44 = f0[2] ) )
    export_thermo()
    export_dw()
    export_dispersion()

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
