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

# Plots for the README: VDOS curves, phonon dispersion against Nilsson and
# Nelin (1972), msd against diffraction, heat capacity against Flubacher et
# al. (1959), heat capacity and entropy against NIST-JANAF, single crystal
# cross sections against EXFOR (measured over calculated), and polycrystal
# cross sections of the files compared, and the phonon spectra measured by
# Kim et al. (2015) from 100 to 1500K. Also the files for
# ncrystal-datalib, with the proposed file as the data file of the
# material. Numbers quoted in README.md and the validation texts are
# printed.

import itertools

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'Liu et al. 2014 (PBEsol), digitised' )
NEW = compare.proposed( 'force constants of Flensburg and Stewart 1999' )
PDB = compare.candidate( 'phonondb mp-149 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-149 (pheasy)' )
fn_liu = fn.replace( '.ncmat', '_liu.ncmat' )
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
phonondb_uuid = '634c64a4-2849-47ae-9011-f53d1cf6bcac'
DIRECTIONS = ( 'Gamma-X', 'Gamma-K-X', 'Gamma-L' )

# msd (Aa^2) at room temperature: N. M. Butt et al., Acta Cryst. A44 (1988)
# 396, Table 1 (B 0.45(1) Aa^2 at 293K, recommended), and as quoted by
# Flensburg and Stewart (1999, p. 284 and 290): M. A. Spackman, Acta Cryst.
# A42 (1986) 271 (X-rays, 0.005866(14) Aa^2, structure factors measured at
# 293 to 298K) and Z. Baisheng et al., Acta Cryst. A46 (1990) 435 (neutron
# powder diffraction, B 0.45(2) Aa^2 at 284K). W. H. Hardy II, Debye-Waller
# measurements in silicon, thesis, University of Illinois (1974), report
# COO-1198-1075, https://doi.org/10.2172/4296998: B 0.470(4) Aa^2 at 298K
# (p. 14, 95% confidence limits) from the X-ray structure factors of 2012
# reflections of a single crystal. Lattice dynamics of Flensburg and
# Stewart: 0.005941(21) Aa^2 at 293K.
butt = ( 293.0, 0.45, 0.01 )
hardy = ( 298.0, 0.470, 0.004 )
spackman = ( 293.0, 0.005866, 0.000014 )
baisheng = ( 284.0, 0.45, 0.02 )
fs_msd = ( 293.0, 0.005941, 0.000021 )
B2U = 1 / ( 8 * np.pi**2 )

# Single crystal total cross sections (EXFOR subentry, temperature K,
# label).
crystals = ( ( '10943002', 21.0, 'Brugger et al. 1979, 21K' ),
             ( '10943003', 77.0, 'Brugger et al. 1979, 77K' ),
             ( '10943004', 298.0, 'Brugger et al. 1979, 298K' ),
             ( '13733004', 293.0, 'Harvey and Mook 1982, room temperature' ) )

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( PDB, out( fn_pdb ) ), ( MP, out( fn_mp ) ) )

def calc_bands():
    res = produce.phonopy_results()
    return { k : res[k]['bands'] for k in ( 'bvk', 'phonondb', 'mp' ) }

BAND_LABEL = { 'bvk' : NEW, 'phonondb' : PDB, 'mp' : MP }

def nilsson_points():
    # Measured phonons of Nilsson and Nelin at 300K along the directions:
    # {direction: [(label, xi, nu)]}, and those at 80K (Table II).
    def direction( q ):
        q = np.asarray( q )
        if q[1] == 0 and q[2] == 0:
            return 'Gamma-X', q[0]
        if q[2] == 0 and q[0] == q[1]:
            return 'Gamma-K-X', q[0]
        if q[0] == q[1] == q[2]:
            return 'Gamma-L', q[0]
        return None, None
    pts = { 300 : {}, 80 : {} }
    for lbl, q, nu, _e in produce.measured_phonons():
        d, x = direction( q )
        if d:
            pts[300].setdefault( d, [] ).append( ( lbl, x, nu ) )
    for r in produce.table( 'nilsson1972_table2.csv' ):
        q = [ float( r[k] ) for k in ( 'qx', 'qy', 'qz' ) ]
        d, x = direction( q )
        if d and r['nu80 (THz)'] != '...':
            pts[80].setdefault( d, [] ).append( ( r['branch'], x,
                                                  float( r['nu80 (THz)'] ) ) )
    return pts

def plot_vdos():
    curves = [ ( lbl, { 'Si' : compare.full_vdos( f ) } ) for lbl, f in dyn() ]
    review.plot_vdos( curves, { 'Si' : 1.0 }, 0.068 )

def plot_dispersion():
    plt = plots.plt()
    pts = nilsson_points()
    calc = calc_bands()
    lbls = [ lb for lb, _ in dyn() ]
    sts = dict( zip( lbls, compare.styles( lbls ), strict = True ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.2 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = ( 1, 1, 0.5 ) )
    for ax, dn in zip( axs, DIRECTIONS, strict = True ):
        for k, b in calc.items():
            st = sts[BAND_LABEL[k]]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], f, color = st['color'],
                         lw = st['lw'] * 0.7, ls = st.get( 'ls', '-' ),
                         label = BAND_LABEL[k] if i == 0 and dn == 'Gamma-X'
                         else None )
        for T, mk in ( ( 300, 'o' ), ( 80, 's' ) ):
            p = pts[T].get( dn, [] )
            ax.plot( [ x[1] for x in p ], [ x[2] for x in p ], mk, ms = 4,
                     mfc = 'none', mec = 'k',
                     label = compare.measured( f'Nilsson and Nelin 1972, {T}K' )
                     if dn == 'Gamma-X' else None )
        if dn == 'Gamma-X':
            ax.plot( [ 0 ], [ produce.raman ], 'k^', ms = 5,
                     label = compare.measured( 'Raman, Parker et al. 1967' ) )
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, calc['bvk'][dn]['xi'][-1] )
        ax.set_xlabel( 'xi [r.l.u.]' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 16.5 )
    fig.legend( loc = 'outside lower center', ncols = 3, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    res = produce.phonopy_results()
    for k in ( 'bvk', 'phonondb', 'mp' ):
        rms, mean = produce.ta_rms( k )
        d = produce.deviations( k )
        allv = np.array( [ x for _, _, x in d ] )
        tax = { lbl : f / nu - 1 for ( lbl, q, nu, _ ), f in zip(
            produce.measured_phonons(), res[k]['at_measured'], strict = True )
            for f in [ min( f, key = lambda v: abs( v - nu ) ) ]
            if q == [ 1.0, 0.0, 0.0 ] and lbl == 'Delta5(A)' }
        print( f'dispersion {k}: TA rms {rms:.1f}% (mean {mean:+.1f}%), all'
               f' {len( allv )} points nu_meas/nu_calc-1 rms'
               f' {100 * np.sqrt( ( allv**2 ).mean() ):.1f}%, TA(X) calculated/'
               f'measured(4.51 THz)-1 {100 * tax["Delta5(A)"]:+.1f}%, Gamma'
               f' {res[k]["gamma_THz"]} THz (Raman {produce.raman})' )

def msd_curve( f, T ):
    return np.array( [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
                       for t in T ] )

def plot_msd():
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 2, figsize = ( 8.0, 3.8 ),
                             layout = 'constrained', width_ratios = ( 1.4, 1 ) )
    T = np.linspace( 5, 900, 80 )
    Tz = np.linspace( 270, 310, 9 )
    files = dyn()
    for ( lbl, f ), st in zip( files, compare.styles( [ lb for lb, _
                                                        in files ] ),
                               strict = True ):
        axs[0].plot( T, msd_curve( f, T ), label = lbl, **st )
        axs[1].plot( Tz, msd_curve( f, Tz ), **st )
    for ax in axs:
        for ( t, b, db ), mk, lbl in (
                ( butt, 'o', 'Butt et al. 1988 (compilation)' ),
                ( baisheng, 'v', 'Baisheng et al. 1990 (neutron powder)' ),
                ( hardy, '^', 'Hardy 1974 (X-rays, 95% limits)' ) ):
            ax.errorbar( [ t ], [ b * B2U ], [ db * B2U ], fmt = mk, ms = 5,
                         mfc = 'none', color = 'k', capsize = 2,
                         label = compare.measured( lbl ) if ax is axs[0]
                         else None )
        ax.errorbar( [ spackman[0] + 2.5 ], [ spackman[1] ], [ 0.000099 ],
                     fmt = 'd', ms = 5, mfc = 'none', color = 'k',
                     capsize = 2, label = compare.measured(
                         'Spackman 1986 (X-rays, 293 to 298K)' )
                     if ax is axs[0] else None )
        ax.plot( [ fs_msd[0] ], [ fs_msd[1] ], 's', ms = 4, color = 'C0',
                 label = 'Flensburg and Stewart 1999 (lattice dynamics)'
                 if ax is axs[0] else None )
        ax.set_xlabel( 'Temperature [K]' )
    axs[0].set_xlim( 0, 900 )
    axs[0].set_ylim( 0, None )
    axs[1].set_xlim( 270, 310 )
    axs[1].set_title( 'near room temperature', fontsize = 9 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, f in files:
        m = msd_curve( f, [ 20, 293.0, hardy[0] ] )
        db, ds = m[1] / ( butt[1] * B2U ) - 1, m[1] / spackman[1] - 1
        print( f'msd {lbl}: {m[1]:.5f} at 293K ({100 * db:+.1f}% against'
               f' Butt, {100 * ds:+.1f}% against Spackman), {m[2]:.5f} at'
               f' 298K ({100 * ( m[2] / ( hardy[1] * B2U ) - 1 ):+.1f}%'
               f' against Hardy), {m[0]:.5f} at 20K' )

def plot_heatcapacity():
    plt = plots.plt()
    T, cp = produce.flubacher()
    Tc = np.linspace( 5, 310, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    files = dyn()
    for ( lbl, f ), st in zip( files, compare.styles( [ lb for lb, _
                                                        in files ] ),
                               strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        d = compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * d, marker = 'o', ms = 2, label = lbl, **st )
        sel = ( T >= 30 ) & ( T <= 300 )
        at = { t : 100 * d[np.abs( T - t ).argmin()]
               for t in ( 20, 30, 40, 50, 100, 200, 298 ) }
        print( f'Cv/Cp-1 {lbl}: ' + ', '.join(
            f'{t}K {v:+.1f}%' for t, v in at.items() )
            + f'; 30-300K range {100 * d[sel].min():+.1f} to'
            f' {100 * d[sel].max():+.1f}%' )
    axs[0].plot( T, cp, 'ko', ms = 2, mfc = 'none', label = compare.measured(
        'Cp, Flubacher et al. 1959' ) )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylim( -10, 60 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 310 )
    plots.save( fig, 'heatcapacity.svg' )
    s, ds = produce.flubacher_s298()
    for lbl, f in files:
        v = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'S(298.15K) {lbl}: {v:.3f} J/(K mol),'
               f' {100 * ( v / s - 1 ):+.1f}%'
               f' against Flubacher {s:.3f}({1000 * ds:.0f})' )

def plot_thermo():
    review.plot_thermo( dyn(), 'Si-001', 1, 1600,
                        ( 100, 200, 298.15, 500, 1000, 1500 ) )

# Phonon spectra of Kim et al. 2015 (Fig. 1, digitised): file, energy grid
# (meV), windows (meV) of the transverse acoustic and optical peaks, and the
# temperatures of the tables (100 to 300K in a refrigerator, 301K and up in
# a furnace).
kim_file = 'kim2015_fig1.csv'
kim_x = np.arange( 0.0, 80.05, 0.1 )
kim_peaks = ( ( 12, 22 ), ( 55, 67 ) )
kim_temps = ( 100, 200, 300, 301, 600, 1000, 1500 )

def kim():
    # {T: DOS on kim_x (1/meV, normalised over 0 to 80 meV)}, linear between
    # the points, negative values set to zero.
    d = {}
    for r in produce.table( kim_file ):
        e, g = d.setdefault( int( r['T_K'] ), ( [], [] ) )
        e.append( float( r['energy_meV'] ) )
        g.append( float( r['dos_per_meV'] ) )
    out = {}
    for t, ( e, g ) in d.items():
        y = np.clip( np.interp( kim_x, e, g, right = 0.0 ), 0.0, None )
        out[t] = y / np.trapezoid( y, kim_x )
    return out

def kim_curve( f ):
    # VDOS of a file on kim_x (1/meV, normalised).
    E, g = compare.full_vdos( f )
    y = np.interp( kim_x, 1e3 * E, 1e-3 * g, right = 0.0 )
    return y / np.trapezoid( y, kim_x )

def kim_stats( y ):
    # Mean energy (meV) and peak energies (meV) of a DOS on kim_x.
    m = np.trapezoid( kim_x * y, kim_x )
    return m, [ kim_x[np.argmax( np.where( ( kim_x >= lo ) & ( kim_x < hi ),
                                           y, -1 ) )] for lo, hi in kim_peaks ]

def kim_entropy( y, t ):
    # Harmonic entropy (J/(K mol)) of a DOS on kim_x at t (K).
    return compare.entropy( 1e-3 * kim_x[1:], 1e3 * y[1:], t )

def kim_numbers():
    # Measured: mean energy, peaks, harmonic entropy. Each curve: mean energy
    # and rms difference (from 4 meV, of the highest measured value) against
    # the spectra, and the change of its phonon energies that gives the
    # entropy of the measured spectrum (no resolution is removed or added:
    # the paper gives none).
    d = kim()
    for t, y in sorted( d.items() ):
        m, pk = kim_stats( y )
        print( f'Kim et al. {t}K: mean energy {m:.2f} meV, peaks '
               + ' '.join( f'{v:.0f}' for v in pk ) + ' meV, S '
               f'{kim_entropy( y, t ):.3f} J/(K mol)' )
    Tj, _, Sj = compare.janaf( 'Si-001' )
    print( 'Kim et al., entropy of the spectra/NIST-JANAF-1: ' + ', '.join(
        f'{t}K {kim_entropy( d[t], t ) / Sj[Tj == t][0] - 1:+.1%}'
        for t in kim_temps if t in Tj ) )
    s, ds = produce.flubacher_s298()
    print( f'Kim et al. 300K at 298.15K: S {kim_entropy( d[300], 298.15 ):.3f}'
           f', Flubacher {s:.3f}({1000 * ds:.0f}) J/(K mol)' )
    for lbl, f in dyn():
        E, g = compare.full_vdos( f )
        yc = kim_curve( f )
        mc, pc = kim_stats( yc )
        k = kim_x >= 4
        def rms( t, yc = yc, k = k ):
            return np.sqrt( np.mean( ( yc[k] - d[t][k] )**2 ) ) / d[t].max()
        def shift( t, E = E, g = g ):
            return compare.softening( E, g, [ t ],
                                      [ kim_entropy( d[t], t ) ] )[0]
        print( f'{lbl}: mean energy {mc:.2f} meV, peaks '
               + ' '.join( f'{v:.1f}' for v in pc ) + ' meV; T, measured/'
               'curve-1 of the mean energy, rms difference, energies from'
               ' the entropy of the spectrum: ' + ', '.join(
                   f'{t}K {kim_stats( d[t] )[0] / mc - 1:+.1%} '
                   f'{rms( t ):.1%} {shift( t ):+.1%}' for t in kim_temps ) )

def plot_kim():
    d = kim()
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 2, figsize = ( 9.0, 3.6 ),
                             layout = 'constrained' )
    lbls = [ lb for lb, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( lbls ), strict = True ):
        axs[0].plot( kim_x, kim_curve( f ), label = lbl, **st )
        axs[1].axhline( kim_stats( kim_curve( f ) )[0], label = lbl, **st )
    for t, mk in ( ( 100, 'o' ), ( 300, 's' ) ):
        axs[0].plot( kim_x[::20], d[t][::20], mk, ms = 3, mfc = 'none',
                     color = 'k', label = compare.measured(
                         f'Kim et al. 2015, {t} K (digitised)' ) )
    ts = sorted( d )
    axs[1].plot( ts, [ kim_stats( d[t] )[0] for t in ts ], 'ko', ms = 4,
                 mfc = 'none', label = compare.measured(
                     'Kim et al. 2015 (digitised)' ) )
    axs[0].set_xlabel( 'Energy [meV]' )
    axs[0].set_ylabel( 'DOS [1/meV]' )
    axs[0].set_xlim( 0, 80 )
    axs[0].set_ylim( 0, None )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylabel( 'Mean energy [meV]' )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'kim.svg' )

def crystal_xs( f, T, E ):
    sc = NC.createScatter( f'{f};temp={T}K;comp=inelas,incoh_elas' )
    ab = NC.createAbsorption( f'{f};temp={T}K' )
    return sc.xsect( ekin = E ) + ab.xsect( ekin = E )

# Bins (eV) of the measured over calculated scattering of single crystals,
# from where scattering dominates the cross section at 21K to 1eV.
SCAT_BINS = ( 0.04, 0.08, 0.15, 0.3, 0.6, 1.0 )

def scattering_ratio( sub, T, f ):
    # Measured over calculated scattering (total minus absorption) of a
    # single crystal (no Bragg scattering), relative to its mean from 5 to
    # 40eV, where it no longer depends on the phonons: geometric means in
    # SCAT_BINS, and that mean itself.
    en, s, _ = compare.exfor( sub )
    ab = NC.createAbsorption( f'{f};temp={T}K' ).xsect( ekin = en )
    r = ( s - ab ) / ( crystal_xs( f, T, en ) - ab )
    def mean( lo, hi ):
        sel = ( en >= lo ) & ( en < hi )
        return np.exp( np.log( r[sel] ).mean() )
    lvl = mean( 5, 40 )
    return [ mean( lo, hi ) / lvl
             for lo, hi in itertools.pairwise( SCAT_BINS ) ], lvl

def plot_crystals():
    # Measured over calculated total cross sections of single crystals,
    # without Bragg scattering, and the printed means of the log of the
    # ratio from 12meV to 1eV (phonons) and from 5 to 40eV (free atoms).
    plt = plots.plt()
    fig, axs = plt.subplots( 2, 2, figsize = ( 8.0, 6.0 ), sharex = True,
                             sharey = True, layout = 'constrained' )
    files = dyn()
    sts = compare.styles( [ lb for lb, _ in files ] )
    for ax, ( sub, T, title ) in zip( axs.flat, crystals, strict = True ):
        E, s, _ = compare.exfor( sub )
        sel = ( E >= 0.003 ) & ( E <= 40 )
        E, s = E[sel], s[sel]
        for ( lbl, f ), st in zip( files, sts, strict = True ):
            r = s / crystal_xs( f, T, E )
            ax.plot( E, r, label = lbl, **st )
            th = ( E >= 0.012 ) & ( E < 1 )
            ep = ( E >= 5 ) & ( E < 40 )
            print( f'xs {sub} {T:g}K {lbl}: measured/calculated 12meV-1eV'
                   f' {100 * np.expm1( np.log( r[th] ).mean() ):+.1f}% (sd'
                   f' {100 * np.log( r[th] ).std():.1f}%), 5-40eV'
                   f' {100 * np.expm1( np.log( r[ep] ).mean() ):+.1f}%' )
            sr, lvl = scattering_ratio( sub, T, f )
            print( f'  scattering measured/calculated relative to 5-40eV'
                   f' ({lvl:.3f}), 40meV-1eV bins: ' + ' '.join(
                       f'{100 * ( x - 1 ):+.1f}%' for x in sr ) )
        ax.axhline( 1, color = 'k', lw = 0.5 )
        ax.set_xscale( 'log' )
        ax.set_title( title, fontsize = 9 )
        ax.set_ylim( 0.8, 1.3 )
    for ax in axs[1]:
        ax.set_xlabel( 'Neutron energy [eV]' )
    for ax in axs[:, 0]:
        ax.set_ylabel( 'measured / calculated' )
    h, lb = axs[0, 0].get_legend_handles_labels()
    fig.legend( h, lb, loc = 'outside lower center', ncols = 2,
                frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_crystals.svg' )

def plot_xs():
    review.plot_xs( [ ( OLD, matutils.subdir( 'results' ) / fn, '-' ),
                      ( NEW, out( fn ), '--' ) ], ( 20, 293.15 ) )
    wl = np.array( [ 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0 ] )
    for t in ( 20, 293.15 ):
        o, n = ( NC.createScatter( f'{f};temp={t}K;comp=coh_elas'
                                   ).xsect( wl = wl )
                 for f in ( matutils.subdir( 'results' ) / fn, out( fn ) ) )
        print( f'coherent elastic {t:g}K, proposed/old-1 at ' + ', '.join(
            f'{w:g}Aa {100 * ( b / a - 1 ):+.1f}%' for w, a, b
            in zip( wl, o, n, strict = True ) ) )
        o, n = ( NC.createScatter( f'{f};temp={t}K;comp=inelas'
                                   ).xsect( wl = wl )
                 for f in ( matutils.subdir( 'results' ) / fn, out( fn ) ) )
        print( f'inelastic {t:g}K, proposed/old-1 at ' + ', '.join(
            f'{w:g}Aa {100 * ( b / a - 1 ):+.1f}%' for w, a, b
            in zip( wl, o, n, strict = True ) ) )

def checks():
    c = produce.phonopy_results()['bvk']['checks']
    t2 = { r['n'] : float( r['nu_D A (THz)'] )
           for r in produce.table( 'flensburg1999_table2.csv' ) }
    print( 'nu_D(n) model/Flensburg-Stewart-1 (%): ' + ', '.join(
        f'{n} {100 * ( v / t2[n] - 1 ):+.2f}' for n, v in c['nu_D_THz'].items()
        if n in t2 ) )
    print( f'B(293K) {c["B_293K"]} (Flensburg and Stewart 0.4691), msd'
           f' {c["msd_293K"]}' )
    t3 = { r['force constant'] : float( r['dB/dP (m A^2/N)'] )
           for r in produce.table( 'flensburg1999_table3.csv' ) }
    d = c['dB_dP_AA2_per_Nm_mesh32']
    print( 'dB/dP model against Table III: ' + ', '.join(
        f'{k} {d[k]:+.4f}/{t3[k]:+.4f}' for k in t3 ) )
    print( 'phonopy against the dynamical matrix:',
           produce.phonopy_results()['bvk']['phonopy_vs_dynamical_matrix_THz'],
           'THz' )

def main():
    checks()
    plot_vdos()
    plot_dispersion()
    plot_msd()
    plot_heatcapacity()
    plot_thermo()
    plot_kim()
    kim_numbers()
    plot_crystals()
    plot_xs()
    import datalib
    datalib.main()

if __name__ == '__main__':
    main()
