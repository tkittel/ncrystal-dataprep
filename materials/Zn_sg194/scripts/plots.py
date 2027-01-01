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


# Plots for the README: VDOS curves (old file, the same scaled by 0.977, own
# DFPT, also per principal axis of the displacements, and the phonons of the
# Materials Project, mp-79), msd, U11 and U33
# against the measured values of Nuss et al. 2010, Skelton and Katz 1968
# and Merisalo and Larsen 1977 (and the model of Sears and Shelley 1991),
# heat capacity and entropy against NBS Monograph 21, Cetas et al. 1969 and
# NIST-JANAF (less the electronic part and Cp - Cv), the dispersion of own
# DFPT and of mp-79 against Almqvist and Stedman 1971 (80 K) and McDonald et
# al. 1969
# (room temperature), sound velocities and Debye temperatures against the
# elastic constants at 300 K, and total cross sections against EXFOR data.
# Also the cell against that measured by Nuss et al.

import csv
import json
import subprocess
import tarfile
import tempfile

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import compare, matutils, phonons, plots, qe, review, tools

fn = 'Zn_sg194.ncmat'
OLD = compare.old( 'Landolt-Boernstein VDOS (kept), uij shape of '
                   'Nuss 2010' )
ALT1 = compare.candidate( 'own DFPT (PBE, unstable at qz=c*/2)' )
# The VDOS of the file with its energies scaled by SCALE: the entropy of
# NIST-JANAF at 298.15K, less gamma T, implies phonons 2.3% softer.
SCALE = 0.977
ALT2 = compare.candidate( f'VDOS of NCrystal 4.4.6 scaled by {SCALE}' )
ALT3 = compare.candidate( 'Materials Project mp-79 (PBE, pheasy), uij '
                          'shape of Nuss 2010' )
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (input/corruccini1960_zinc.csv): smoothed Cp per gram (atomic weight
# 65.38), and Table 3: the electronic part gamma T and the Debye temperature
# at 0K. Garland and Silverman 1961 (J. Chem. Phys. 34, 781, abstract) give
# gamma = 1.56e-4 cal/(K^2 mol) (0.653 mJ/(K^2 mol)). H. M. Ledbetter, J.
# Phys. Chem. Ref. Data 6 (1977) 1181 recommends the elastic Debye
# temperature at 0K, 328K (calorimetric 322K, p. 1198), and gives the bulk
# modulus of polycrystals as 0.60(3)e11 N/m^2 (Table 4, average of static
# measurements), used here as K_T.
MONO21 = 'NBS Monograph 21'
MASS = 65.38
gamma = 0.63e-3
theta0_mono21 = 300.0
theta0_elastic = 328.0
K_T = 60e9
# T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 (1969) 679:
# Cp from 1 to 25 K (Tables III and IV, in input/, accuracy about 0.5%), and
# from Table II (p. 681) a1 = 643.3(10) microJ/(K^2 mol) and the Debye
# temperature at 0K 325.4(3.5) K of their fit from 1 to 4 K. Table III (T58
# scale) is used below 3.8 K, Table IV (T618) from 3.8 K. Ranges (K) of the
# comparison.
CETAS = 'Cetas et al. 1969'
a1_cetas = ( 643.3e-6, 10e-6 )
theta0_cetas = ( 325.4, 3.5 )
cetas_ranges = ( ( 1, 3 ), ( 3, 5 ), ( 5, 8 ), ( 8, 12 ), ( 12, 16 ),
                 ( 16, 20 ), ( 20, 25 ) )
# Ranges (K) of the rows compared, and temperatures of the entropy and of
# the comparisons with NIST-JANAF.
cp_ranges = ( ( 1, 4 ), ( 6, 10 ), ( 15, 25 ), ( 30, 60 ), ( 70, 140 ),
              ( 160, 300 ) )
s_at = ( 100, 200, 298.15 )
# Nuss et al. 2010, Table 2: T (K), a, c (pm), U11, U33 (pm^2), first series
# (40-300K, APEX II) and second series (260-500K, APEX I).
nuss = ( ( ( 40, 265.90, 486.32, 39, 63 ), ( 50, 265.87, 486.66, 40, 68 ),
           ( 60, 265.86, 486.91, 42, 73 ), ( 80, 265.88, 487.46, 45, 86 ),
           ( 100, 265.88, 488.12, 49, 101 ), ( 120, 265.91, 488.68, 53, 115 ),
           ( 140, 265.92, 489.39, 59, 131 ), ( 160, 265.90, 490.39, 64, 146 ),
           ( 180, 266.00, 490.69, 72, 162 ), ( 200, 266.05, 491.41, 78, 180 ),
           ( 220, 266.11, 491.83, 84, 197 ), ( 240, 266.17, 492.62, 90, 216 ),
           ( 260, 266.23, 493.27, 97, 233 ), ( 280, 266.28, 493.91, 104, 251 ),
           ( 300, 266.36, 494.57, 110, 269 ) ),
         ( ( 260, 266.23, 493.27, 97, 233 ), ( 300, 266.36, 494.57, 112, 276 ),
           ( 350, 266.50, 496.20, 131, 331 ), ( 400, 266.64, 497.83, 152, 386 ),
           ( 450, 266.86, 498.93, 174, 445 ),
           ( 500, 267.02, 500.20, 197, 504 ) ) )
# Skelton and Katz 1968 (p. 803): U11, U33 (Aa^2) at 300K.
skelton = ( 300, 0.0112, 0.0259 )
# M. Merisalo and F. K. Larsen, Acta Cryst. A33 (1977) 351, Table 3
# (input/merisalo1977_table3.csv): U11, U33 (Aa^2) at 295 K from neutron
# diffraction on a single crystal, harmonic and two anharmonic models.
MERISALO = 'Merisalo and Larsen 1977'

def merisalo():
    # {model: ((U11, esd), (U33, esd))} in Aa^2, at 295 K.
    f = matutils.subdir( 'input' ) / 'merisalo1977_table3.csv'
    out = {}
    for r in f.read_text().splitlines()[1:]:
        if r.startswith( ( '#', 'model' ) ) or not r:
            continue
        m, x, z = r.split( ',' )
        out[m] = tuple( ( float( v.split( '(' )[0] ), int(
            v.split( '(' )[1].rstrip( ')' ) ) * 1e-4 ) for v in ( x, z ) )
    return out
# Sears and Shelley 1991, Table 1, Zn: M, nu_m (THz), T_m (K), alpha, f_-2,
# f_-1, f_2 of their model of the Debye-Waller factor (eqs. 14, 15).
sears = ( 65.39, 6.29, 302, 4.060, 5.991, 2.147, 0.381 )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley at temperatures T.
    M, nu, Tm, al, fm2, fm1, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = np.where( y < 0.2, fm1 + np.pi**2 / 3 * al * y**2,
                  2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 ) )
    return 39.904 * J / ( M * nu ) / ( 8 * np.pi**2 )

def scaled():
    # The data file with the energies of its VDOS scaled by SCALE (in
    # memory, as Zn_sg194_scaled.ncmat).
    f = matutils.subdir( 'results' ) / fn
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    e0, e1 = di.vdosOrigEgrid()
    c = NC.NCMATComposer( str( f ) )
    c.set_dyninfo_vdos( 'Zn', ( SCALE * e0, SCALE * e1 ),
                        di.vdosOrigDensity() )
    NC.registerInMemoryFileData( 'Zn_sg194_scaled.ncmat', c.create_ncmat() )
    return 'Zn_sg194_scaled.ncmat'

def files():
    return ( ( 'old file (digitised, Landolt-Boernstein)',
               matutils.subdir( 'input' ) / fn ),
             ( 'new file (old VDOS, measured uij)',
               matutils.subdir( 'results' ) / fn ),
             ( 'own DFPT (unstable, not proposed)',
               matutils.subdir( 'output' ) / fn ),
             ( 'Materials Project mp-79 (candidate)',
               matutils.subdir( 'output' ) / produce.fn_mp ) )

def dyn():
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( ALT2, scaled() ),
             ( ALT1, matutils.subdir( 'output' ) / fn ),
             ( ALT3, matutils.subdir( 'output' ) / produce.fn_mp ) )

def uij_at( f, t ):
    # (U11, U33, msd) in Aa^2 of a data file with uij at temperature t.
    info = NC.createInfo( f'{f};temp={t}K' )
    ai = info.atominfos[0]
    u = ai.sites[0]['uij']
    return u[0], u[2], ai.msd

def plot_msd( plt ):
    T = np.linspace( 5, 700, 70 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 4.4 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        u = np.array( [ uij_at( f, t ) for t in T ] )
        axs[0].plot( T, u[:, 2], label = lbl, **st )
        axs[1].plot( T, u[:, 0], **st )
        axs[1].plot( T, u[:, 1], **st )
    axs[0].plot( T, sears_msd( T ), 'C0:', lw = 1, label = (
        'Sears 1991 model (from measured dispersion)' ) )
    for ser, mk, lbl in zip( nuss, 'os', ( '40-300K', '260-500K' ),
                             strict = True ):
        t, _, _, u11, u33 = np.array( ser ).T
        u11, u33 = 1e-4 * u11, 1e-4 * u33
        axs[0].plot( t, ( 2 * u11 + u33 ) / 3, mk, ms = 4, mfc = 'none',
                     color = 'k', label = compare.measured(
                         f'Nuss 2010, X-ray, {lbl}, (2U11+U33)/3' ) )
        axs[1].plot( t, u11, mk, ms = 4, mfc = 'none', color = 'k' )
        axs[1].plot( t, u33, mk, ms = 4, mfc = 'none', color = 'k' )
    t, u11, u33 = skelton
    axs[0].plot( [ t ], [ ( 2 * u11 + u33 ) / 3 ], 'kd', ms = 5,
                 mfc = 'none', label = compare.measured(
                     'Skelton 1968, X-ray, 300K' ) )
    axs[1].plot( [ t, t ], [ u11, u33 ], 'kd', ms = 5, mfc = 'none' )
    for k, ( m, ( ( x, ex ), ( z, ez ) ) ) in enumerate(
            merisalo().items() ):
        t = 295 + 6 * ( k - 1 )
        axs[0].errorbar( [ t ], [ ( 2 * x + z ) / 3 ], [ ( 2 * ex + ez ) / 3 ],
                         fmt = 'k^', ms = 4, mfc = 'k' if k == 0 else 'none',
                         lw = 0.6, label = compare.measured(
                             f'Merisalo 1977, neutrons, 295K, {m}' ) )
        axs[1].errorbar( [ t, t ], [ x, z ], [ ex, ez ], fmt = 'k^', ms = 4,
                         mfc = 'k' if k == 0 else 'none', lw = 0.6 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[1].set_ylabel( 'U11 (lower), U33 (upper) [Aa^2]' )
    for ax, top in zip( axs, ( 0.04, 0.06 ), strict = True ):
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
        ax.set_ylim( 0, top )
    fig.legend( loc = 'outside lower center', ncols = 1, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def print_msd():
    # msd, U11 and U33 of the VDOS curves against the measured values.
    rows = [ ( 'Nuss 2010', t, 1e-4 * u11, 1e-4 * u33 )
             for ser in nuss for t, _, _, u11, u33 in ser
             if t in ( 40, 100, 200, 300, 400, 500 ) ]
    rows.append( ( 'Skelton 1968', *skelton ) )
    rows += [ ( f'{MERISALO} ({m})', 295, x, z )
              for m, ( ( x, _ ), ( z, _ ) ) in merisalo().items() ]
    for src, t, u11, u33 in rows:
        m = ( 2 * u11 + u33 ) / 3
        txt = ', '.join(
            f'{lbl.split( ":" )[0]} {mf / m - 1:+.1%}'
            f' (U11 {a / u11 - 1:+.0%}, U33 {c / u33 - 1:+.0%})'
            for lbl, f in dyn() for a, c, mf in [ uij_at( f, t ) ] )
        print( f'{src} at {t}K: U11 {u11:.4f}, U33 {u33:.4f}, msd {m:.5f} '
               f'Aa^2 (Sears model {sears_msd( t ):.5f}). Files: {txt}' )

def print_cell():
    # Temperatures at which the cell of the file matches the measured one
    # (second series of Nuss et al., 260-500K).
    t, a, c, _, _ = np.array( nuss[1] ).T
    print( f'Cell of the file: a as measured at '
           f'{np.interp( 100 * produce.cell["a"], a, t ):.0f}K, c at '
           f'{np.interp( 100 * produce.cell["c"], c, t ):.0f}K (Nuss 2010)' )
    f = matutils.subdir( 'results' ) / fn
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( 'Debye temperature of the file at 293.15K: '
           f'{info.atominfos[0].debyeTemperature:.1f}K' )

def mono21():
    # T (K) and Cp (J/(K mol)) of NBS Monograph 21.
    return compare.mono21( 'corruccini1960_zinc.csv', MASS )[:2]

def mono21_entropy( at ):
    # Entropy (J/(K mol)) at temperatures at from the Cp of NBS Monograph 21:
    # gamma T plus the T^3 law below its first row, then the integral of
    # Cp/T, with Cp interpolated linearly in log-log.
    T, cp = mono21()
    Tf = np.geomspace( T[0], T[-1], 4000 )
    y = np.exp( np.interp( np.log( Tf ), np.log( T ), np.log( cp ) ) ) / Tf
    s0 = gamma * T[0] + ( cp[0] - gamma * T[0] ) / 3
    S = s0 + np.concatenate( ( [ 0.0 ], np.cumsum(
        0.5 * ( y[1:] + y[:-1] ) * np.diff( Tf ) ) ) )
    return np.interp( at, Tf, S )

def cetas():
    # T (K) and Cp (J/(K mol)) of Cetas et al., Table III below 3.8 K, then
    # Table IV.
    out = []
    for name, keep in ( ( 'cetas1969_table3_zn.csv', lambda x: x < 3.8 ),
                        ( 'cetas1969_table4_zn.csv', lambda x: x >= 3.8 ) ):
        f = matutils.subdir( 'input' ) / name
        rows = [ r.split( ',' ) for r in f.read_text().splitlines()
                 if r and not r.startswith( ( '#', 'T_K' ) ) ]
        out += [ ( float( r[0] ), 1e-3 * float( r[1] ) ) for r in rows
                 if keep( float( r[0] ) ) ]
    return tuple( np.array( x ) for x in zip( *out, strict = True ) )

def print_cetas():
    # Cv of the curves against the Cp of Cetas et al. less a1 T (Cp - Cv is
    # below 0.2% of Cp up to 40 K, left out): Cv/(Cp - a1 T) - 1 at each row
    # and its smallest and largest value in cetas_ranges, the Debye
    # temperatures from Cv, and Cetas et al. against NBS Monograph 21.
    T, cp = cetas()
    lat = cp - a1_cetas[0] * T
    tm, cpm = mono21()
    print( f'{CETAS} against {MONO21}, Cp/Cp-1 at', ', '.join(
        f'{t:g}K {spct( c / cpm[tm == t][0] - 1 )}'
        for t, c in zip( T, cp, strict = True ) if t in tm ) )
    rl = [ ( t, x / ( cpm[tm == t][0] - gamma * t ) - 1 )
           for t, x in zip( T, lat, strict = True ) if t in tm ]
    print( f'{CETAS} against {MONO21}, Cp less own electronic part, at',
           ', '.join( f'{t:g}K {spct( x )}' for t, x in rl ) )
    k = np.isin( T, ( 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25 ) )
    print( f'{CETAS}: Debye temperatures from Cp - a1 T at', ' '.join(
        f'{t:g}K {x:.0f}K' for t, x in zip(
            T[k], compare.debye_from_cv( T[k], lat[k] ), strict = True ) ) )
    print( '| curve | theta0 | ' + ' | '.join(
        f'{lo}-{hi}K' for lo, hi in cetas_ranges ) + ' |' )
    for lbl, f in dyn():
        cv = compare.cv_file( f, T )
        r = cv / lat - 1
        rr = [ ( r[m].min(), r[m].max() ) for m in compare.in_ranges(
            T, cetas_ranges, closed = True ) ]
        print( f'| {lbl} | {compare.theta0_e2( f ):.0f}K | ' + ' | '.join(
            f'{spct( x )} to {spct( y )}' for x, y in rr ) + ' |' )
        print( f'  {lbl}: Cv/(Cp - a1 T) - 1 at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( T, r, strict = True ) ) )
        print( f'  {lbl}: Debye temperatures from Cv at', ' '.join(
            f'{t:g}K {x:.0f}K' for t, x in zip(
                T[k], compare.debye_from_cv( T[k], cv[k] ),
                strict = True ) ) )

def beta( T ):
    # Volume expansion coefficient 2 alpha_a + alpha_c (1/K) from cubic fits
    # of the cell of Nuss et al. 2010 (first series, 40 to 300K).
    t, a, c, _, _ = np.array( nuss[0] ).T
    pa, pc = np.polyfit( t, a, 3 ), np.polyfit( t, c, 3 )
    T = np.asarray( T, dtype = float )
    return ( 2 * np.polyval( np.polyder( pa ), T ) / np.polyval( pa, T )
             + np.polyval( np.polyder( pc ), T ) / np.polyval( pc, T ) )

def nl_a():
    # Cp - Cv = T V beta^2 K_T at the rows of NBS Monograph 21 from 100 to
    # 300K, as A Cp^2 T (Nernst-Lindemann, also used below 100K where the
    # fitted expansion is unreliable): A (mol/J), mean over those rows.
    T, cp = mono21()
    sel = T >= 100
    c = produce.cell
    V = ( np.sqrt( 3 ) / 4 * c['a']**2 * c['c'] * 1e-30
          * 6.02214076e23 )
    x = T[sel] * V * beta( T[sel] )**2 * K_T / ( cp[sel]**2 * T[sel] )
    return x.mean(), x.min(), x.max()

def lattice( T, cp ):
    # Measured Cp less gamma T and Cp - Cv, to compare with harmonic Cv.
    return cp - gamma * T - nl_a()[0] * cp**2 * T

def msd_slope( f ):
    # Slope (Aa^2/K) of the msd from 100 to 300K, of a data file and of the
    # measurements of Nuss et al. (first series), and the msd measured less
    # that of the file at 100, 200 and 300K.
    t, _, _, u11, u33 = np.array( nuss[0] ).T
    sel = t >= 100
    m = 1e-4 * ( 2 * u11 + u33 ) / 3
    mf = np.array( [ uij_at( f, x )[2] for x in t ] )
    off = [ m[t == x][0] - mf[t == x][0] for x in ( 100, 200, 300 ) ]
    return ( np.polyfit( t[sel], mf[sel], 1 )[0],
             np.polyfit( t[sel], m[sel], 1 )[0], off )

def numbers():
    # Per curve of dyn(): Cv against the Cp of NBS Monograph 21 less gamma T
    # and Cp - Cv (Cv/Cv-1 at its rows, smallest and largest in cp_ranges),
    # and less gamma T only, against NIST-JANAF the same way at s_at, the
    # relative change of the phonon energies implied by the entropy
    # (compare.softening_file: that integrated from NBS Monograph 21, and
    # that of NIST-JANAF, less gamma T) at s_at, the Debye temperature at 0K
    # and the slope of the msd.
    tm, cp = mono21()
    lat = lattice( tm, cp )
    Tj, cpj, Sj = compare.janaf( 'Zn-001', tmax = 300 )
    k = np.isin( Tj, s_at )
    Tj, cpj, Sj = Tj[k], cpj[k], Sj[k]
    at = np.asarray( s_at, dtype = float )
    sm = mono21_entropy( at ) - gamma * at
    out = {}
    for lbl, f in dyn():
        r = compare.cv_file( f, tm ) / lat - 1
        out[lbl] = {
            'r' : r, 'ranges' : [ ( r[k].min(), r[k].max() ) for k in
                          compare.in_ranges( tm, cp_ranges, closed = True ) ],
            'r_gamma' : compare.cv_file( f, tm ) / ( cp - gamma * tm ) - 1,
            'janaf' : compare.cv_file( f, Tj ) / lattice( Tj, cpj ) - 1,
            'de_mono21' : compare.softening_file( f, at, sm ),
            'de_janaf' : compare.softening_file( f, Tj, Sj - gamma * Tj ),
            'theta0' : compare.theta0_e2( f ), 'slope' : msd_slope( f ) }
    return out

def plot_thermo( plt ):
    # Cv of the curves against the Cp of NBS Monograph 21 and NIST-JANAF,
    # less gamma T and Cp - Cv: Cv/T^3 (with the T^3 laws of the Debye
    # temperatures at 0K), Cv/Cv(measured)-1, and the phonon energies
    # implied by the entropy (less gamma T).
    T, cp = mono21()
    lat = lattice( T, cp )
    Tj, cpj, Sj = compare.janaf( 'Zn-001', tmax = 300 )
    Tj, cpj, Sj = Tj[Tj > 0], cpj[Tj > 0], Sj[Tj > 0]
    TS = T[T >= 20]
    SM = mono21_entropy( TS ) - gamma * TS
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.geomspace( 1, 320, 200 )
    sts = compare.styles( [ lb for lb, _ in dyn() ] )
    for ( lbl, f ), st in zip( dyn(), sts, strict = True ):
        axs[0].plot( Tc, 1e3 * compare.cv_file( f, Tc ) / Tc**3,
                     label = f'{lbl}, Debye temperature at 0K '
                     f'{compare.theta0_e2( f ):.0f}K', **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / lat - 1 ), 'o',
                     ms = 3, mfc = 'none', color = st['color'] )
        axs[1].plot( Tj, 100 * ( compare.cv_file( f, Tj ) / lattice(
            Tj, cpj ) - 1 ), 'x', ms = 4, color = st['color'] )
        axs[2].plot( TS, 100 * compare.softening_file( f, TS, SM ), 'o',
                     ms = 3, mfc = 'none', color = st['color'] )
        axs[2].plot( Tj, 100 * compare.softening_file( f, Tj,
                                                       Sj - gamma * Tj ),
                     'x', ms = 4, color = st['color'] )
    Tc_, cpc = cetas()
    latc = cpc - a1_cetas[0] * Tc_
    for ( _, f ), st in zip( dyn(), sts, strict = True ):
        axs[1].plot( Tc_, 100 * ( compare.cv_file( f, Tc_ ) / latc - 1 ), 's',
                     ms = 2.5, color = st['color'] )
    axs[0].plot( Tc_, 1e3 * latc / Tc_**3, 'ks', ms = 2.5,
                 label = compare.measured( f'{CETAS}, Cp less a1 T (s)' ) )
    for th, ls, src in ( ( theta0_mono21, ':', MONO21 ),
                         ( theta0_cetas[0], '--', CETAS ),
                         ( theta0_elastic, '-.', 'Ledbetter 1977 (elastic)' ) ):
        axs[0].axhline( 1e3 * compare.debye_t3( th ),
                        color = 'k', ls = ls, lw = 1, label = f'T^3 law, '
                        f'Debye temperature at 0K {th:.0f}K ({src})' )
    axs[0].plot( T, 1e3 * lat / T**3, 'ko', ms = 3, mfc = 'none',
                 label = compare.measured( f'{MONO21}, Cp less gamma T and'
                                           ' Cp - Cv (o)' ) )
    axs[0].set_ylim( 0, 0.55 )
    axs[0].set_ylabel( 'Cv / T^3 [mJ/(K^4 mol)]' )
    axs[1].set_ylabel( 'Cv / Cv(measured) - 1 [%]' )
    axs[1].set_ylim( -20, 60 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_ylim( -4, 4 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( Tc[0], Tc[-1] )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'upper right' )
    axs[1].set_title( f'o: {MONO21}, x: NIST-JANAF Zn-001 (from 100K), less'
                      f' gamma T and Cp - Cv, s: {CETAS}, less a1 T',
                      loc = 'left', fontsize = 7 )
    axs[2].set_title( f'o: {MONO21} (S from Cp), x: NIST-JANAF Zn-001, less'
                      ' gamma T', loc = 'left', fontsize = 7 )
    plots.save( fig, 'thermo.svg' )

def print_extension():
    # The part of the VDOS of the file below its first point (E^2 in
    # NCrystal): fraction of the modes, and share of the msd at 293.15K
    # (modes weighted by coth(E/2kT)/E).
    f = matutils.subdir( 'results' ) / fn
    info = NC.createInfo( str( f ) )
    e0 = info.dyninfos[0].vdosOrigEgrid()[0]
    e, g = compare.full_vdos( f )
    e, g = e[1:], g[1:]
    w = g / e / np.tanh( e / ( 2 * compare.KB * 293.15 ) )
    lo = e <= e0
    share = np.trapezoid( w[lo], e[lo] ) / np.trapezoid( w, e )
    print( f'Below {1e3 * e0:.2f} meV: {np.trapezoid( g[lo], e[lo] ):.4f} of'
           f' the modes, {share:.3f} of the msd at 293.15K' )

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def print_thermo( n ):
    T, cp = mono21()
    a, amin, amax = nl_a()
    Tj, cpj, Sj = compare.janaf( 'Zn-001', tmax = 300 )
    print( f'Cp - Cv = A Cp^2 T with A = {a:.3g} mol/J ({amin:.3g} to '
           f'{amax:.3g} from 100 to 300K): ' + ', '.join(
               f'{t:g}K {spct( a * c * t )}' for t, c in zip(
                   T, cp, strict = True ) if t in ( 40, 60, 100, 200, 300 ) ) )
    print( f'beta at 100, 200, 300K: {beta( [ 100, 200, 300 ] )} 1/K' )
    print( f'{MONO21}: S at 298.15K from Cp {mono21_entropy( 298.15 ):.3f}'
           f' J/(K mol), NIST-JANAF {Sj[Tj == 298.15][0]:.3f}' )
    print( f'{MONO21} against NIST-JANAF, Cp/Cp-1 at', ', '.join(
        f'{t:g}K {spct( np.interp( t, T, cp ) / c - 1 )}' for t, c in zip(
            Tj, cpj, strict = True ) if t > 0 ) )
    for lbl, d in n.items():
        print( f'{lbl}: Debye temperature at 0K {d["theta0"]:.0f}K' )
        print( '  Cv/(Cp - gamma T - (Cp - Cv)) - 1 at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( T, d['r'],
                                                    strict = True ) ) )
        print( '  ranges:', ', '.join(
            f'{lo}-{hi}K {spct( x )} to {spct( y )}' for ( lo, hi ), ( x, y )
            in zip( cp_ranges, d['ranges'], strict = True ) ) )
        print( '  Cv/(Cp - gamma T) - 1 at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( T, d['r_gamma'],
                                                    strict = True ) ) )
        print( '  NIST-JANAF, Cv/(Cp - gamma T - (Cp - Cv)) - 1 at',
               ', '.join( f'{t:g}K {spct( x )}' for t, x in zip(
                   s_at, d['janaf'], strict = True ) ) )
        for k in ( 'mono21', 'janaf' ):
            print( f'  phonon energies from the entropy ({k}) at', ', '.join(
                f'{t:g}K {spct( x )}' for t, x in zip(
                    s_at, d[f'de_{k}'], strict = True ) ) )
        Th, _, Sh = compare.janaf( 'Zn-001', tmin = 400 )
        sh = compare.softening_file( dict( dyn() )[lbl], Th, Sh - gamma * Th )
        print( '  phonon energies from the entropy (janaf) at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( Th, sh, strict = True ) ) )
        sf, sm, off = d['slope']
        print( f'  msd slope 100-300K {sf:.3g} Aa^2/K, Nuss 2010 {sm:.3g} '
               f'(ratio {sf / sm:.3f}), Nuss less file at 100, 200, 300K '
               + ', '.join( f'{x:.5f}' for x in off ) + ' Aa^2' )

# L. Almqvist and R. Stedman, J. Phys. F 1 (1971) 785, Table 1 (in input/):
# phonon frequencies at 80 K. Their reduced coordinates as points of the
# reciprocal cell of the data file (fractions of b1, b2, b3): qx runs from
# Gamma to K (1) and on to M (1.5), qy from Gamma to M (1), qz from Gamma
# to A (1). Branches S (qx) and R (qy) lie on the plane qz = 1, U and P are
# at qz = 0.5 above M and K.
ALMQVIST = 'Almqvist and Stedman 1971'
K_RED = np.array( [ 1 / 3, 1 / 3, 0 ] )
M_RED = np.array( [ 1 / 2, 0, 0 ] )
A_RED = np.array( [ 0, 0, 1 / 2 ] )

def almqvist():
    # Rows (axis, q, branch, nu, error in THz) of Table 1, with q as a
    # point of the reciprocal cell.
    f = matutils.subdir( 'input' ) / 'almqvist1971_table1.csv'
    out = []
    for r in f.read_text().splitlines():
        if not r or r.startswith( ( '#', 'q_axis' ) ):
            continue
        ax, q, br, nu, err = r.split( ',' )
        q = float( q )
        if ax == 'qx':
            p = q * K_RED + ( A_RED if br.startswith( 'S' ) else 0 )
        elif ax == 'qy':
            p = q * M_RED + ( A_RED if br.startswith( 'R' ) else 0 )
        elif br.startswith( 'U' ):
            p = M_RED + q * A_RED
        elif br.startswith( 'P' ):
            p = K_RED + q * A_RED
        else:
            p = q * A_RED
        out.append( ( ax, q, br, p, float( nu ), float( err ) ) )
    return out

# D. L. McDonald, M. M. Elcombe and A. W. Pryor, J. Phys. C 2 (1969) 1857,
# Table 1 (input/mcdonald1969_table1.csv): phonon frequencies at room
# temperature (not stated), their own (source a) and those of Borgonovi et
# al. 1963 (b) and Iyengar et al. 1965 (c), along Delta (q/qmax 1 at A),
# Sigma (1 at M) and T, T' (Gamma-K-M, K at 0.667, M at 1).
MCDONALD = 'McDonald et al. 1969'

def mcdonald():
    # Rows (axis, q/qmax, branch, source, nu, sigma or None in THz) of Table
    # 1, with q as a point of the reciprocal cell.
    f = matutils.subdir( 'input' ) / 'mcdonald1969_table1.csv'
    out = []
    for r in csv.DictReader( line for line in f.read_text().splitlines()
                             if not line.startswith( '#' ) ):
        q, br = float( r['q_qmax'] ), r['branch']
        ax = { 'D' : 'Delta', 'S' : 'Sigma' }.get( br[0], 'T' )
        p = q * { 'Delta' : A_RED, 'Sigma' : M_RED, 'T' : 1.5 * K_RED }[ax]
        out.append( ( ax, q, br, r['source'], p, float( r['nu_THz'] ),
                      float( r['sigma_THz'] ) if r['sigma_THz'] else None ) )
    return out

def print_mcdonald():
    # Own DFPT, mp-79 and Almqvist and Stedman (80 K, the nearest measured
    # frequency at the same q) against McDonald et al., per axis and branch
    # as printed, (calculated or 80 K - room temperature)/room temperature.
    # Pairs with Almqvist and Stedman more than 25% apart are left out
    # (and counted): there the branch is not in their table at that q.
    rows = mcdonald()
    al = almqvist()
    low, out = {}, []
    for ax, q, br, src, p, f, _ in rows:
        same = [ a[4] for a in al if np.allclose( a[3], p ) ]
        if same:
            g = min( same, key = lambda x, f = f: abs( x - f ) )
            if abs( g / f - 1 ) < 0.25:
                low.setdefault( ax, [] ).append( ( g - f ) / f )
            else:
                out.append( f'{br} {q:g} ({src})' )
    print( f'left out of the comparison with {ALMQVIST}: ' + ', '.join(
        out ) )
    for name, freq in calculated():
        nu = freq( [ r[4] for r in rows ] )
        res = {}
        for ( _, _, br, _, _, f, _ ), n in zip( rows, nu, strict = True ):
            res.setdefault( br, [] ).append(
                ( n[np.argmin( np.abs( n - f ) )] - f ) / f )
        print( f'{name} against {MCDONALD} (all sources):' )
        print( '| branch | points | rms | mean |' )
        for b, v in [ *res.items(), ( 'all', np.concatenate(
                list( res.values() ) ) ) ]:
            x = np.array( v )
            print( f'| {b} | {len( x )} |'
                   f' {100 * np.sqrt( ( x**2 ).mean() ):.1f}%'
                   f' | {spct( x.mean() )} |' )
    for ax, v in [ *low.items(), ( 'all', np.concatenate(
            list( low.values() ) ) ) ]:
        x = np.array( v )
        print( f'{ALMQVIST} (80 K) against {MCDONALD}, {ax}: {len( x )}'
               f' points at the same q, mean {spct( x.mean() )}, median'
               f' {spct( np.median( x ) )}, rms'
               f' {100 * np.sqrt( ( x**2 ).mean() ):.1f}%' )

def elastic():
    # Elastic constants (Pa) at 300 K of Alers and Neighbours 1958, as
    # quoted in Table 3 of McDonald et al. 1969 (1e11 dyn/cm^2 = 1e10 Pa),
    # and the density (kg/m^3) of the cell of the file.
    f = matutils.subdir( 'input' ) / 'mcdonald1969_table3.csv'
    C = { r['elastic_constant'] : 1e10 * float( r['value_1e11_dyn_per_cm2'] )
          for r in csv.DictReader( line for line in f.read_text().splitlines()
                                   if not line.startswith( '#' ) ) }
    a, c = produce.cell['a'], produce.cell['c']
    vol = np.sqrt( 3 ) / 2 * a**2 * c
    return C, 2 * MASS * 1.66053906660e-27 / ( vol * 1e-30 ), vol / 2

def christoffel( C, rho, n ):
    # Acoustic velocities (m/s) of a hexagonal crystal along unit vectors n
    # (cartesian, z along c), sorted.
    return compare.christoffel( compare.elastic_hexagonal(
        *( C[k] for k in ( 'C11', 'C12', 'C13', 'C33', 'C44' ) ) ), rho, n )

def print_elastic():
    # Sound velocities along [100] (Gamma-M) and [001] (Gamma-A) of the
    # elastic constants at 300 K and of own DFPT and mp-79 (wave vectors of
    # 0.01 of the reciprocal cell vectors of each cell), the Debye
    # temperature at 0 K of these elastic constants (1/v^3 averaged over 4000
    # directions) against that of the VDOS of the file and of mp-79.
    C, rho, vat = elastic()
    th = compare.debye_from_sound( christoffel(
        C, rho, compare.sphere_directions( 4000 ) ), 1 / ( vat * 1e-30 ) )
    meas = { 'Gamma-M' : christoffel( C, rho, np.array( [ [ 1.0, 0, 0 ] ] )
                                      )[0],
             'Gamma-A' : christoffel( C, rho, np.array( [ [ 0, 0, 1.0 ] ] )
                                      )[0] }
    lmp = np.linalg.norm( mp_phonopy().primitive.cell, axis = 1 )
    cells = { 'Own DFPT' : ( produce.cell['a'], produce.cell['c'] ),
              'mp-79' : ( lmp[0], lmp[2] ) }
    for name, freq in calculated():
        a, c = cells[name]
        nu = freq( [ [ 0.01, 0, 0 ], [ 0, 0, 0.01 ] ] )
        qlen = { 'Gamma-M' : 0.01 * 2 / ( np.sqrt( 3 ) * a ),
                 'Gamma-A' : 0.01 / c }
        for k, ( d, vv ) in enumerate( meas.items() ):
            vd = np.sort( nu[k] )[:3] * 1e12 / ( qlen[d] * 1e10 )
            print( f'{d}: sound velocities of the elastic constants at 300 K '
                   + ', '.join( f'{x:.0f}' for x in vv ) + f' m/s, {name} '
                   + ', '.join( f'{x:.0f} ({100 * ( x / y - 1 ):+.0f}%)'
                                for x, y in zip( vd, vv, strict = True ) ) )
    E, g = compare.full_vdos( matutils.subdir( 'results' ) / fn )
    Em, gm = compare.full_vdos( matutils.subdir( 'output' ) / produce.fn_mp )
    print( f'Debye temperature at 0 K of the elastic constants at 300 K'
           f' (density {rho:.0f} kg/m^3): {th:.1f} K; VDOS of the file'
           f' {compare.theta0( E, g ):.1f} K, scaled'
           f' {SCALE * compare.theta0( E, g ):.1f} K, mp-79'
           f' {compare.theta0( Em, gm ):.1f} K' )

def dfpt_frequencies( qpoints ):
    # Frequencies (THz, 6 per point, imaginary ones negative) of own DFPT at
    # points of the reciprocal cell: force constants from the dynamical
    # matrices kept in output/dfpt_dyn.tar.xz (q2r.x, as in the run), then
    # phonopy.
    qgrid = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                        .read_text() )['dft']['qgrid']
    with tempfile.TemporaryDirectory() as d:
        with tarfile.open( matutils.subdir( 'output' ) / 'dfpt_dyn.tar.xz' ) \
                as tf:
            tf.extractall( d, filter = 'data' )
        subprocess.run( [ str( tools.env() / 'bin' / 'q2r.x' ) ],
                        input = "&input\n  fildyn = 'x.dyn'\n  zasr = "
                        "'crystal'\n  flfrc = 'x.fc'\n/\n", text = True,
                        cwd = d, check = True, capture_output = True )
        ph = qe.phonopy_from_fc( d, qgrid )
    ph.run_qpoints( np.asarray( qpoints ) )
    return ph.get_qpoints_dict()['frequencies']

def mp_phonopy():
    # Phonopy object of the force constants of mp-79 (at its relaxed cell).
    return phonons.load_mp( matutils.subdir( 'input' )
                            / 'mp-79_force_constants.json.xz' )

def mp_frequencies( qpoints ):
    # Frequencies (THz, 6 per point) of mp-79 at points of the reciprocal
    # cell (the same fractions as for the data file).
    ph = mp_phonopy()
    ph.run_qpoints( np.asarray( qpoints ) )
    return ph.qpoints.frequencies

def print_mp():
    # mp-79: the lowest mode at wave vectors of 0.005 to 0.05 of |b1| in
    # 2000 directions (the share of directions where it is imaginary, their
    # angles from c, and the lowest sound velocity), and the msd and uij of
    # phonopy at 293 K (output/phonons_mp.json, mesh sum without the modes
    # below 0.05 THz, and the msd on coarser and finer meshes) against the
    # candidate file.
    ph = mp_phonopy()
    L = ph.primitive.cell
    b1 = np.linalg.norm( np.linalg.inv( L )[:, 0] )
    d = compare.sphere_directions( 2000 )
    ang = np.degrees( np.arccos( np.abs( d[:, 2] ) ) )
    for eps in ( 0.005, 0.01, 0.02, 0.05 ):
        ph.run_qpoints( eps * b1 * d @ L.T )
        lo = ph.qpoints.frequencies[:, 0]
        neg = lo < 0
        txt = ( f', {ang[neg].min():.0f} to {ang[neg].max():.0f} deg from c'
                if neg.any() else '' )
        v = max( lo.min(), 0 ) * 1e12 / ( eps * b1 * 1e10 )
        print( f'mp-79, lowest mode at {eps:g} |b1|: {lo.min():.4f} THz,'
               f' imaginary in {neg.mean():.1%} of the directions{txt},'
               f' lowest sound velocity {v:.0f} m/s' )
    r = json.loads( ( matutils.subdir( 'output' ) / 'phonons_mp.json' )
                    .read_text() )
    u, a, c = r['sites']['Zn']['uij'], r['cell'][0], r['cell'][2]
    f = matutils.subdir( 'output' ) / produce.fn_mp
    print( f'mp-79, phonopy at 293 K (mesh {r["mesh"]}): msd'
           f' {r["elements"]["Zn"]["msd"]:.5f} Aa^2, U11 {u[0]:.5f}, U33'
           f' {u[2]:.5f} (U33/U11 {u[2] / u[0]:.2f}); candidate file'
           f' {uij_at( f, 293 )[2]:.5f} Aa^2; cell a {a:.4f}, c {c:.4f} Aa'
           f' ({a / produce.cell["a"] - 1:+.1%},'
           f' {c / produce.cell["c"] - 1:+.1%} against the file)' )
    for m in ( ( 21, 21, 11 ), ( 51, 51, 25 ) ):
        ph.run_mesh( m, is_mesh_symmetry = False, with_eigenvectors = True,
                     is_gamma_center = True )
        ph.run_thermal_displacement_matrices( temperatures = [ 293.0 ],
                                              freq_min = 0.05 )
        U = ph.thermal_displacement_matrices.thermal_displacement_matrices
        print( f'mp-79, phonopy msd at 293 K on mesh {m}:'
               f' {np.trace( U[0][0] ) / 3:.5f} Aa^2' )

def calculated():
    # Label and frequency function of each calculation compared.
    return ( ( 'Own DFPT', dfpt_frequencies ), ( 'mp-79', mp_frequencies ) )

def print_dispersion():
    # Own DFPT against Table 1 of Almqvist and Stedman: each measured
    # frequency against the nearest mode at its q, (measured - DFPT)/measured,
    # rms and mean per branch, and the mean over all points.
    rows = almqvist()
    for name, freq in calculated():
        nu = freq( [ r[3] for r in rows ] )
        res = {}
        for ( ax, _, br, _, f, _ ), n in zip( rows, nu, strict = True ):
            res.setdefault( f'{br} ({ax})', [] ).append(
                ( f - n[np.argmin( np.abs( n - f ) )] ) / f )
        print( f'{name} against {ALMQVIST}, lowest mode at the points of '
               f'Table 1: {nu.min():.2f} THz' )
        print( '| branch | points | rms | mean |' )
        for b, v in [ *res.items(), ( 'all', np.concatenate(
                list( res.values() ) ) ) ]:
            x = np.array( v )
            print( f'| {b} | {len( x )} |'
                   f' {100 * np.sqrt( ( x**2 ).mean() ):.1f}%'
                   f' | {spct( x.mean() )} |' )

def plot_dispersion( plt ):
    # Own DFPT and mp-79 along Gamma-K-M-Gamma-A and A-H-L-A (as in Table 1)
    # against the measured frequencies.
    rows = almqvist()
    legs = ( ( 'Gamma', np.zeros( 3 ), 'K', K_RED, ( 'qx', 0, 1, 'T' ) ),
             ( 'K', K_RED, 'M', 1.5 * K_RED, ( 'qx', 1, 1.5, 'T' ) ),
             ( 'M', M_RED, 'Gamma', np.zeros( 3 ), ( 'qy', 1, 0, 'Sigma' ) ),
             ( 'Gamma', np.zeros( 3 ), 'A', A_RED, ( 'qz', 0, 1, 'Delta' ) ),
             ( 'A', A_RED, 'H', K_RED + A_RED, ( 'qx', 0, 1, 'S' ) ),
             ( 'H', K_RED + A_RED, 'L', 1.5 * K_RED + A_RED,
               ( 'qx', 1, 1.5, 'S' ) ),
             ( 'L', M_RED + A_RED, 'A', A_RED, ( 'qy', 1, 0, 'R' ) ) )
    s = np.linspace( 0, 1, 41 )
    qs = np.concatenate( [ p0 + s[:, None] * ( p1 - p0 )
                           for _, p0, _, p1, _ in legs ] )
    nu = dfpt_frequencies( qs ).reshape( len( legs ), len( s ), -1 )
    nm = mp_frequencies( qs ).reshape( len( legs ), len( s ), -1 )
    fig, axs = plt.subplots( 1, len( legs ), figsize = ( 6.4, 3.6 ),
                             sharey = True, layout = 'constrained',
                             gridspec_kw = { 'wspace' : 0 } )
    for ax, ( l0, _, _, _, ( axis, q0, q1, br ) ), n, m in zip(
            axs, legs, nu, nm, strict = True ):
        ax.plot( s, n, color = 'C3', lw = 1 )
        ax.plot( s, m, color = 'C2', lw = 1, ls = '--' )
        for a, q, b, _, f, e in rows:
            lo, hi = sorted( ( q0, q1 ) )
            if a == axis and b.startswith( br ) and lo <= q <= hi:
                ax.errorbar( [ ( q - q0 ) / ( q1 - q0 ) ], [ f ], [ e ],
                             fmt = 'o', ms = 2.5, mfc = 'none', color = 'k',
                             lw = 0.5 )
        ax.set_xticks( [ 0 ], [ l0 ] )
        ax.set_xlim( 0, 1 )
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[-1].set_xticks( [ 0, 1 ], [ legs[-1][0], legs[-1][2] ] )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( -1.5, 7 )
    mc = mcdonald()
    for ax, ( _, _, _, _, ( axis, q0, q1, br ) ) in zip( axs, legs,
                                                        strict = True ):
        for a, q, _, _, _, f, e in mc:
            if br in ( 'S', 'R' ) or { 'qx' : 'T', 'qy' : 'Sigma',
                                       'qz' : 'Delta' }[axis] != a:
                continue
            x = 1.5 * q if a == 'T' else q
            lo, hi = sorted( ( q0, q1 ) )
            if lo <= x <= hi:
                ax.errorbar( [ ( x - q0 ) / ( q1 - q0 ) ], [ f ],
                             [ e or 0 ], fmt = 's', ms = 2.2, color = '0.5',
                             mfc = 'none', lw = 0.5 )
    axs[0].plot( [], [], color = 'C3', label = ALT1 )
    axs[0].plot( [], [], color = 'C2', ls = '--', label = ALT3 )
    axs[0].errorbar( [], [], [], fmt = 'o', ms = 2.5, mfc = 'none',
                     color = 'k', label = compare.measured(
                         f'{ALMQVIST}, Table 1 (80 K)' ) )
    axs[0].errorbar( [], [], [], fmt = 's', ms = 2.2, mfc = 'none',
                     color = '0.5', label = compare.measured(
                         f'{MCDONALD}, Table 1 (room temperature, with'
                         ' Borgonovi et al. and Iyengar et al.)' ) )
    fig.legend( loc = 'outside lower center', ncols = 1, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

def plot_vdos( plt ):
    out = matutils.subdir( 'output' )
    lines = ( out / 'vdos_qe.txt' ).read_text().splitlines()
    keys = lines[2].split()[3:]
    data = np.loadtxt( out / 'vdos_qe.txt' )
    axes = json.loads( ( out / 'phonons.json' ).read_text()
                       )['sites']['Zn']['axes']
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        E, g = compare.full_vdos( f )
        axs[0].plot( 1e3 * E, g / 1e3, label = lbl, **st )
    E = data[:, 0]
    for a in sorted( axes, key = lambda a: -a['U'] ):
        g = data[:, 1 + keys.index( a['name'] )]
        em = 1e3 * np.trapezoid( E * g, E )
        axs[1].plot( 1e3 * E, g / 1e3, lw = 1, label = (
            f"{a['name']}: U={a['U']:.4f} Aa^2 at 293K, mean E {em:.1f} meV" ) )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_title( 'own DFPT, per principal axis', loc = 'left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 35 )
    plots.save( fig, 'vdos.svg' )

def plot_xs( plt ):
    sets = ( ( '30547002', 'Kropff et al.' ), ( '11732005', 'Havens' ),
             ( '30217002', 'Abu El-Ela et al.' ) )
    E = np.geomspace( 5e-4, 1.0, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ),
                             layout = 'constrained' )
    for i, ( s, lbl ) in enumerate( sets ):
        e, x, _ = compare.exfor( s )
        axs[0].plot( e, x, 'o', ms = 2, color = f'C{i+2}',
                     label = f'{lbl} (EXFOR {s})' )
    e, x, _ = compare.exfor( '30528005' )
    axs[1].plot( e, x, 'o', ms = 3, color = 'C2',
                 label = 'Grabcev et al., single crystal (EXFOR 30528005)' )
    for ( lbl, f ), ls in zip( files(), ( '--', '-', ':', '-.' ),
                               strict = True ):
        m = NC.load( f'{f};temp=293.15K' )
        axs[0].plot( E, compare.total_xs( m, NC.ekin2wl( E ) ), ls,
                     color = 'k', lw = 1, label = lbl )
        m = NC.load( f'{f};temp=293.15K;bragg=0' )
        axs[1].plot( E, compare.total_xs( m, NC.ekin2wl( E ) ), ls,
                     color = 'k', lw = 1, label = f'{lbl}, no Bragg' )
    for ax in axs:
        ax.set_xscale( 'log' )
        ax.set_xlim( E[0], E[-1] )
        ax.set_ylabel( 'Total cross section [barn]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlim( 2e-3, 0.2 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    plots.save( fig, 'xs.svg' )

def main():
    plt = plots.plt()
    plot_vdos( plt )
    plot_msd( plt )
    print_msd()
    print_cell()
    plot_thermo( plt )
    print_thermo( numbers() )
    print_cetas()
    print_dispersion()
    print_mcdonald()
    print_elastic()
    print_mp()
    plot_dispersion( plt )
    print_extension()
    plot_xs( plt )
    review.summary( [ ( lbl, f ) for lbl, f in files() ], ( 'Zn', ) )

if __name__ == '__main__':
    main()
