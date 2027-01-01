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
# the model of Sears and Shelley, heat capacity and entropy against
# NIST-JANAF and against the calorimetry of Skinner and Johnston 1951, and
# total cross sections against EXFOR, and the Born-von Karman model of
# Stassis et al. 1978 (proposed, output/Zr_sg194.ncmat) against the
# dispersion they measured. Also the files for ncrystal-datalib, written for
# the proposed file.

import csv
import json

import NCrystal as NC
import numpy as np
from bvkmodel import mass, stassis_model
from produce import fn

from ncdataprep import bvk, compare, matutils, plots

el = 'Zr'
mpid = 131
janaf_table = 'Zr-002'
tmax = 1135
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Zr:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the phonon spectrum of Stassis
# et al. 1978 (measured dispersion at room temperature).
sears = ( 91.224, 6.29, 302, 4.136, 0.440 )
# Heat capacity of Skinner and Johnston 1951 (input/skinner1951_table*.csv):
# the measured points of Table I and the entropy of the smoothed Table II,
# in calories of 4.184 J (the defined calorie: the publication does not say
# which, and S(298.16 K) = 9.29 cal/(K mol) gives the 38.87 J/(K mol) of
# NIST-JANAF with it). No measured gamma of Zr is held, so Cv is compared
# with Cp itself: an upper bound of the lattice part, and a Cv above it is a
# lower bound of the error whatever gamma is. Cp - Cv is negligible below
# about 100 K. Rows are compared in the ranges (K) below, the entropy at
# the temperatures (K) below.
cal = 4.184
skinner_doi = '10.1021/ja01154a016'
hc_ranges = ( ( 14, 20 ), ( 20, 25 ), ( 25, 30 ), ( 30, 60 ), ( 60, 100 ),
              ( 100, 150 ), ( 150, 200 ), ( 200, 300 ) )
hc_s_at = ( 25, 50, 100, 200, 298.16 )
exfor_sets = ( ( '30468008', 'Salama et al. 1973' ),
               ( '11635006', 'Joki et al. 1961' ),
               ( '21144003', 'Egelstaff 1952' ),
               ( '30726002', 'Rapeanu et al. 1973' ),
               ( '21842023', 'Koester et al. 1981' ),
               ( '10501018', 'Malik et al. 1970' ) )
exfor_cold = '11782006'
# For comparison only: the energies of the proposed curve scaled by
# stiffer, about the stiffening from 295 to 5.5 K of the TA mode at A and
# the E2g mode measured by Stassis et al. 1978 (4 to 5%). Of the seven modes
# measured at both, three are higher at 5.5 K, one within 1%, three lower.
stiffer = 1.03

def data_file():
    return matutils.subdir( 'results' ) / fn

def proposed_file():
    return matutils.subdir( 'output' ) / fn

def kept():
    return compare.old( 'Crocombette et al. 2015' )

def proposed():
    return compare.proposed( 'Stassis et al. 1978, Born-von Karman model '
                             '(295 K)' )

# Table I of Stassis et al. 1978 (input/stassis1978_table1.csv): measured
# energies (meV) at 5.5, 295, 773 and 1007 K. Directions as in bvk.hcp_q.
stassis_temps = ( '5.5', '295', '773', '1007' )

def stassis_points( T ):
    # Measured points at T (one of stassis_temps): (direction, branch, xi,
    # energy, error), branches as printed.
    out = []
    for r in table( 'stassis1978_table1.csv' ):
        b, d = r['branch'].split()
        if r[f'E_{T}K_meV']:
            out.append( ( d, b, float( r['xi'] ), float( r[f'E_{T}K_meV'] ),
                          float( r[f'sd_{T}K'] ) ) )
    return out

def table( name ):
    # Rows (dicts) of a CSV file in input/, comment lines left out.
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def skinner_points():
    # T (K) and Cp (J/(K mol)) of Table I, sorted.
    rows = sorted( ( float( r['T_K'] ), cal * float( r['Cp_cal'] ) )
                   for r in table( 'skinner1951_table1.csv' ) )
    return tuple( np.array( x ) for x in zip( *rows, strict = True ) )

def skinner_smoothed():
    # T (K), Cp and S (J/(K mol)) of Table II.
    rows = table( 'skinner1951_table2.csv' )
    return ( np.array( [ float( r['T_K'] ) for r in rows ] ),
             *( cal * np.array( [ float( r[k] ) for r in rows ] )
                for k in ( 'Cp_cal', 'S_cal' ) ) )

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
    curves = [ ( 'Zr_sg194.ncmat, COD 9008523 (a=3.232, c=5.147)', new,
                 '-' ),
               ( 'mp-131 (DFT)', cif( 'mp-131.cif' ), '--' ) ]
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
    ax.set_title( 'Zr at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    d, Em, gm = mp()
    curves = ( ( kept(), compare.full_vdos( data_file() ) ),
               ( proposed(), compare.full_vdos( proposed_file() ) ),
               ( compare.candidate(
                   f'Materials Project mp-{mpid} (DFT, phonopy, '
                   f'{d["n_imaginary"]} imaginary modes on the mesh)' ),
                 ( Em, gm ) ) )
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
    T = np.linspace( 5, tmax, 80 )
    b = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, [ msd_at( data_file(), t ) for t in T ], label = kept(),
             **compare.style( kept() ) )
    ax.plot( T, [ msd_at( proposed_file(), t ) for t in T ],
             label = proposed(), **compare.style( proposed() ) )
    ts = np.linspace( 70, tmax, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Stassis et al. 1978)' )
    tm = [ float( t ) for t in d['temperatures'] ]
    ax.plot( tm, [ v['msd'] for v in d['temperatures'].values() ], 's',
             ms = 4, mfc = 'none', color = 'C2',
             label = f'Materials Project mp-{mpid} (phonopy)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, tmax )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for t in ( 100, 293.15, 600, 1000 ):
        bf = b * msd_at( data_file(), t )
        bp = b * msd_at( proposed_file(), t )
        print( f'B at {t}K: file {bf:.4f}, proposed {bp:.4f}, Sears and '
               f'Shelley {sears_b( t ):.4f} Aa^2, file/model-1 '
               f'{bf / sears_b( t ) - 1:+.1%}, proposed/model-1 '
               f'{bp / sears_b( t ) - 1:+.1%}' )
    for t, v in d['temperatures'].items():
        print( f'mp-{mpid} at {t}K: msd {v["msd"]:.5f}, U_plane '
               f'{v["U_plane"]:.5f}, U_c {v["U_c"]:.5f} Aa^2, anisotropy '
               f'{v["anisotropy"]:.3f}; file msd '
               f'{msd_at( data_file(), float( t ) ):.5f} Aa^2' )
    print( f'mp-{mpid}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz), cell '
           f'a={d["a"]:.4f} c={d["c"]:.4f} Aa' )

def plot_cv():
    files = ( ( kept(), data_file() ), ( proposed(), proposed_file() ) )
    _, dev = compare.plot_cv( files, janaf_table, tmax )
    T, cp, S = compare.janaf( janaf_table )
    for lbl, f in files:
        E, g = compare.full_vdos( f )
        for t, c, s, x in zip( T, cp, S, dev[lbl], strict = True ):
            if t in ( 100, 200, 298.15, 400, 600 ):
                print( f'{lbl}, T={t:g}K: Cv {compare.cv( E, g, t ):.2f}, '
                       f'Cp(JANAF) {c:.3f}, Cv/Cp-1 {x:+.3f}; S '
                       f'{compare.entropy( E, g, t ):.2f}, S(JANAF) '
                       f'{s:.3f}, S/S(JANAF)-1 '
                       f'{compare.entropy( E, g, t ) / s - 1:+.3f}' )

def plot_lowtemp( plt ):
    # Cv of the curve and of mp-131 against the points of Skinner and
    # Johnston (mean of Cv/Cp - 1 per range), entropy against their Table
    # II, Debye temperatures at 0 K and from Cv and Cp. Printed as rows of
    # tables in markdown, and plotted.
    d, Em, gm = mp()
    E, g = compare.full_vdos( proposed_file() )
    curves = ( ( kept(), compare.full_vdos( data_file() ) ),
               ( proposed(), ( E, g ) ),
               ( compare.candidate( 'Stassis et al. 1978 with energies '
                                    f'x{stiffer} (not a data file)' ),
                 ( stiffer * E, g / stiffer ) ),
               ( compare.candidate( f'Materials Project mp-{mpid} '
                                    f'({d["n_imaginary"]} imaginary modes)' ),
                 ( Em, gm / np.trapezoid( gm, Em ) ) ) )
    T, cp = skinner_points()
    Ts, cps, S = skinner_smoothed()
    jT, jcp, jS = compare.janaf( janaf_table, tmax = 300 )
    for t in ( 100, 200, 298.15 ):
        print( f'Skinner and Johnston Table II against NIST-JANAF at {t}K: '
               f'Cp {np.interp( t, Ts, cps ) / jcp[jT == t][0] - 1:+.2%}, S '
               f'{np.interp( t, Ts, S ) / jS[jT == t][0] - 1:+.2%}' )
    print( '| VDOS | theta0 [K] | ' + ' | '.join(
        f'Cv {lo}-{hi}K' for lo, hi in hc_ranges ) + ' | ' + ' | '.join(
            f'S {t:g}K' for t in hc_s_at ) + ' |' )
    res = []
    # theta0: the E^2 law below the first point of the curves of data files
    # (scaled with the energies), Cv/T^3 at 1 K for mp-131 (no E^2 part).
    th0 = ( compare.theta0_e2( data_file() ),
            compare.theta0_e2( proposed_file() ),
            stiffer * compare.theta0_e2( proposed_file() ),
            compare.theta0( Em, gm / np.trapezoid( gm, Em ) ) )
    for ( lbl, ( E, g ) ), t0 in zip( curves, th0, strict = True ):
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        r = cv / cp - 1
        rr = [ r[m].mean() for m in compare.in_ranges( T, hc_ranges ) ]
        rs = [ compare.entropy( E, g, t ) / S[t == Ts][0] - 1
               for t in hc_s_at ]
        print( f'| {lbl} | {t0:.0f} | ' + ' | '.join(
            f'{100 * x:+.1f}%' for x in ( *rr, *rs ) ) + ' |' )
        res.append( ( lbl, E, g, r ) )
    for t in ( 20.93, 25.46, 31.07, 41.43, 53.59, 76.04, 101.97 ):
        k = t == T
        th = [ compare.debye_from_cv( [ t ], [ compare.cv( E, g, t ) ] )[0]
               for _, E, g, _ in res ]
        print( f'Debye temperature from Cv at {t}K: ' + ', '.join(
            f'{lbl.split( ":" )[1].split( "(" )[0].strip()} {x:.0f}K'
            for ( lbl, *_ ), x in zip( res, th, strict = True ) ) + ', Cp '
            f'{compare.debye_from_cv( [ t ], cp[k] )[0]:.0f}K' )
    Tc = np.geomspace( 10, 300, 60 )
    k = T <= 120
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, E, g, r ), st in zip( res, compare.styles(
            [ x[0] for x in res ] ), strict = True ):
        axs[0].plot( Tc, compare.debye_from_cv(
            Tc, [ compare.cv( E, g, t ) for t in Tc ] ), label = lbl, **st )
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2.5, **st )
    axs[0].plot( T[k], compare.debye_from_cv( T[k], cp[k] ), 'ko', ms = 3,
                 mfc = 'none', label = compare.measured(
                     'Skinner and Johnston 1951, Cp (electronic part not '
                     'removed)' ) )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    axs[0].set_ylim( 150, 300 )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv against Cp [%]' )
    axs[1].set_ylim( -30, 50 )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( 10, 300 )
    axs[1].set_xlabel( 'Temperature [K]' )
    plots.save( fig, 'lowtemp.svg' )

def xs_model( f, cfg ):
    m = NC.load( f'{f};{cfg}' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    return model

def plot_xs_exfor( plt ):
    # The proposed file against EXFOR (plotted), and the ratios to both
    # files (printed).
    model = xs_model( proposed_file(), 'temp=293.15K' )
    old = xs_model( data_file(), 'temp=293.15K' )
    Em = np.geomspace( 1e-3, 30, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'proposed Zr_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs, _ = compare.exfor( s )
        sel = ( E < 30 ) & ( E > 1e-3 )
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        ro = xs / old( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 1e-3, 2.6e-3 ), ( 2.6e-3, 0.02 ), ( 0.02, 0.1 ),
                        ( 0.1, 1 ), ( 1, 30 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/proposed at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points), data/results '
                       f'file median {np.median( ro[k] ):.3f}' )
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

def plot_xs_cold( plt ):
    # Below the Bragg cut-off (2.61 meV): Palevsky 1955 at its three
    # temperatures (ratios below 2.4 meV, clear of the first Bragg edge),
    # against the proposed file (plotted) and both files (printed).
    E, xs, cols = compare.exfor( exfor_cold )
    T = np.asarray( cols['TEMP'] )
    Em = np.geomspace( 1e-4, 6e-3, 300 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for i, t in enumerate( sorted( set( T ) ) ):
        k = t == T
        for lbl, f in ( ( 'results file', data_file() ),
                        ( 'proposed', proposed_file() ) ):
            model = xs_model( f, f'temp={t}K' )
            kk = k & ( E < 2.4e-3 )
            r = xs[kk] / model( E[kk] )
            print( f'Palevsky {t:g}K: data/{lbl} {r.min():.3f} to '
                   f'{r.max():.3f}, median {np.median( r ):.3f} '
                   f'({kk.sum()} points, {1e3 * E[kk].min():.2f} to '
                   f'{1e3 * E[kk].max():.2f} meV)' )
        ax.plot( Em, model( Em ), color = f'C{i}', lw = 1,
                 label = f'proposed Zr_sg194.ncmat, {t:g}K' )
        ax.plot( E[k], xs[k], 'o', ms = 3, color = f'C{i}',
                 label = f'Palevsky 1955, {t:g}K' )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_cold.svg' )

# Directions of bvk.hcp_q and their names in ncrystal-datalib (xi in
# reciprocal lattice units along (0,0,xi), (xi,0,0) and (xi,xi,0)).
directions = { '[00xi]' : 'Gamma-A', '[xi00]' : 'Gamma-M',
               '[xixi0]' : 'Gamma-K-M' }

def dispersion_numbers():
    # Deviations of the model of Stassis et al. 1978 (Table II, fitted at
    # 295 K) from their measured energies: rms per branch at 295 K, overall
    # at each temperature, and the ratios of the energies measured at 5.5 K
    # to those at 295 K. Printed, and returned for the plot.
    model, m = stassis_model(), mass()
    out = {}
    for T in stassis_temps:
        pts = stassis_points( T )
        E = np.array( [ p[3] for p in pts ] )
        x = bvk.hcp_match( model, m, [ p[:4] for p in pts ] ) / E - 1
        print( f'Stassis et al. 1978 at {T}K: model/measured-1 rms '
               f'{np.sqrt( ( x**2 ).mean() ):.2%}, mean {x.mean():+.2%} '
               f'({len( pts )} points)' )
        out[T] = pts
        if T == '295':
            for b in dict.fromkeys( ( p[0], p[1] ) for p in pts ):
                k = np.array( [ ( p[0], p[1] ) == b for p in pts ] )
                print( f'  {b[1]} {b[0]}: rms '
                       f'{np.sqrt( ( x[k]**2 ).mean() ):.1%}, mean '
                       f'{x[k].mean():+.1%} ({k.sum()} points)' )
    hot = { p[:3] : p[3] for p in out['295'] }
    for p in out['5.5']:
        if p[:3] in hot:
            print( f'  5.5K/295K {p[1]} {p[0]} xi={p[2]:g}: '
                   f'{p[3]} / {hot[p[:3]]} = {p[3] / hot[p[:3]]:.3f}' )
    return model, m, out

def plot_dispersion( plt ):
    model, m, pts = dispersion_numbers()
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 3.8 ), sharey = True,
                             layout = 'constrained' )
    for ax, d in zip( axs, directions, strict = True ):
        xi = np.linspace( 0.005, 0.5, 100 )
        for i, ( b, E ) in enumerate( bvk.hcp_bands( model, m, d, xi
                                                     ).items() ):
            ax.plot( xi, E, color = f'C{i}', lw = 1, label = b )
        for T, mk, lbl in ( ( '295', 'o', '295 K' ), ( '5.5', 's',
                                                       '5.5 K' ) ):
            p = [ q for q in pts[T] if q[0] == d ]
            ax.errorbar( [ q[2] for q in p ], [ q[3] for q in p ],
                         [ q[4] for q in p ], fmt = mk, ms = 3, color = 'k',
                         mfc = 'k' if T == '295' else 'none', lw = 0.5,
                         label = compare.measured(
                             f'Stassis et al. 1978, {lbl}' ) )
        ax.set_title( f'{directions[d]} {d.replace( "xi", "ξ" )}' )
        ax.set_xlabel( 'ξ [r.l.u.]' )
        ax.set_xlim( 0, 0.5 )
        ax.legend( frameon = False, fontsize = 5.5 )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, None )
    fig.suptitle( 'Lines: model of Stassis et al. 1978 (fitted at 295 K, '
                  'proposed Zr_sg194.ncmat)', fontsize = 8 )
    plots.save( fig, 'dispersion.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth '
             'Edition, table Zr-002 (zirconium, alpha)', 'Journal of '
             'Physical and Chemical Reference Data, Monograph 9 (1998)', 1998,
             '10.18434/T42S31' )

GAMMA_REASON = ( 'No measured electronic heat capacity coefficient of '
                 'zirconium is held, so the values include the electronic '
                 'part.' )

validation = f"""
# Validation of the proposed Zr_sg194.ncmat (VDOS of the Born-von Karman
# model of Stassis et al. 1978) against measured total cross sections,
# measured and evaluated heat capacities and entropies, and the measured
# phonon dispersion.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Joki et al. 1961 agree within 3% (median) from 20 meV to 10 eV, \
Malik et al. 1970 and Koester et al. 1981 (shown on request, 4 and 2 points) \
within 1.2%. \
Egelstaff 1952 is 4 to 10% above from 0.15 to 8 eV. Salama et al. 1973 \
scatter mostly within 30%, 8 of 200 points to 33% below and 86% above (5% \
errors stated). Rapeanu et al. 1973 are within 10% from 3.5 to 5.5 meV, \
but scatter from 17% to 255% above below the last Bragg edge (2.61 meV). \
The VDOS of NCrystal 4.4.6 gives the same ratios within 1%."
xmin = 1e-3
xmax = 10

[[plot.data]]
exfor = "30468008"

[[plot.data]]
exfor = "11635006"

[[plot.data]]
exfor = "21144003"

[[plot.data]]
exfor = "30726002"

[[plot.data]]
exfor = "21842023"
extra = true

[[plot.data]]
exfor = "10501018"
extra = true

[[plot]]
kind = "total_xs"
title = "below the Bragg cut-off"
cfg = ["temp=300K"]
extra_cfg = ["temp=120K", "temp=1039K"]
comment = "Below the last Bragg edge (2.61 meV) only absorption and \
inelastic scattering remain. Palevsky 1955 is 5 to 14% above Zr_sg194.ncmat \
at 300 K, and (shown on request) 16 to 38% above at 120 K and 38 to 50% \
above at 1039 K (the VDOS of NCrystal 4.4.6: 5 to 13%, 16 to 38% and 37 to \
48%). The phonons measured at 1007 K are on average 6.3% below the model \
fitted at 295 K (56 energies), which would raise the curve at 1039 K."
xmin = 3e-4
xmax = 5e-3

[[plot.data]]
exfor = "11782006"
extra_temperatures = [120, 1039]

# EXFOR data which is not used:
# - 14225003: a zirconia (ZrO2) crystal of unknown composition.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Measured points of Skinner and Johnston 1951 (14 to 298 K, \
corrected for 0.67 mole% Fe, calories of 4.184 J) and NIST-JANAF from 100 \
K (which follows them from 200 to 300 K), both including the electronic \
part. Zr_sg194.ncmat (force constants fitted to the dispersion at 295 K) \
is above Cp from 25 to 95 K, by up to 7.9% at 31 K, 3.4 to 3.6% from 41 to \
54 K and 0.1 to 1.3% from 65 to 95 K, which a harmonic heat capacity \
without the electronic part can not be, and 0.4 to 1.9% below it from 100 \
to 150 K. Phonons are stiffer at low temperatures than at 295 K (Stassis et \
al. 1978 measured 4 to 5% higher energies at 5.5 K for the TA mode at A and \
the E2g mode at Gamma, but lower ones for three other modes). The VDOS of \
NCrystal 4.4.6, from an embedded atom potential, is 10% above from 30 to 60 \
K and 5% from 60 to 100 K. Below 25 K the curve is below Cp, where the \
electronic part is a larger share of Cp. Above 150 K Cp exceeds the \
harmonic Cv by the electronic part, thermal expansion and anharmonicity."
xmin = 14
xmax = 600

[[plot.data]]
literature = "skinner1951_zr"
gamma_reason = "{GAMMA_REASON}"

[[plot.data]]
literature = "janaf_zr002_zr"
gamma_reason = "{GAMMA_REASON}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy of the smoothed heat capacity of Skinner and Johnston \
1951 (9.29(4) cal/(K mol) = 38.87 J/(K mol) at 298.16 K) and NIST-JANAF \
(from 100 K, within 0.1% of it), both including the electronic part. \
Zr_sg194.ncmat is 2.7% above at 50 K, 1.7% at 100 K and 1.1% below at \
298 K (the VDOS of NCrystal 4.4.6: 6.4%, 5.9% and 1.2% above)."
xmin = 20
xmax = 600

[[plot.data]]
literature = "skinner1951_zr_entropy"
gamma_reason = "{GAMMA_REASON}"

[[plot.data]]
literature = "janaf_zr002_zr_entropy"
gamma_reason = "{GAMMA_REASON}"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-A", "Gamma-M", "Gamma-K-M"]
direction_vectors = {{ "Gamma-A" = [0, 0, 1], "Gamma-M" = [1, 0, 0], \
"Gamma-K-M" = [1, 1, 0] }}
comment = "Phonon energies measured by inelastic neutron scattering at 295 K \
(shown) and at 5.5, 773 and 1007 K (on request) by Stassis et al. 1978, along \
(0,0,xi), (xi,0,0) and (xi,xi,0) (K at xi=1/3), and the branches of their \
Born-von Karman model fitted at 295 K, whose VDOS is that of Zr_sg194.ncmat. \
The model is within 2.5% (rms) of the 93 energies at 295 K (about 80 distinct \
modes), 1.1 to 4.1% per branch. At 5.5 K the TA mode at A and the E2g mode at \
Gamma are 4 to 5% higher than at 295 K. At 773 and 1007 K most phonons are \
softer (model 6.3% and 7.5% above on average)."

[[plot.data]]
literature = "stassis1978_zr_295k"

[[plot.data]]
literature = "stassis1978_zr_5k"
extra = true

[[plot.data]]
literature = "stassis1978_zr_773k"
extra = true

[[plot.data]]
literature = "stassis1978_zr_1007k"
extra = true

[[plot.data]]
literature = "stassis1978_zr_model"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.005 in xi, smooth by construction."
branch_reason = "Branches are followed through crossings by the overlap of \
the eigenvectors at successive xi and named by their polarisation near \
Gamma, checked as eigenvectors of the dynamical matrix: L along the wave \
vector, T across it (two equal branches along Gamma-A), T(par) across it \
in the basal plane and T(perp) along c, A the lower and O the upper of \
each pair, as in the publication."
vdos_of_cfg = ""
"""

SKINNER = ref( [ 'G.B.Skinner', 'H.L.Johnston' ], 'Low temperature heat '
               'capacities of inorganic solids. VIII. Heat capacity of '
               'zirconium from 14 to 300 K', 'Journal of the American '
               'Chemical Society 73 (1951) 4549-4550', 1951, skinner_doi )

STASSIS = ref( [ 'C.Stassis', 'J.Zarestky', 'D.Arch', 'O.D.McMasters',
                 'B.N.Harmon' ], 'Temperature dependence of the normal '
               'vibrational modes of hcp Zr', 'Physical Review B 18 (1978) '
               '2632-2642', 1978, '10.1103/PhysRevB.18.2632' )

def datalib_dispersion():
    for T, ident in ( ( '295', '295k' ), ( '5.5', '5k' ), ( '773', '773k' ),
                      ( '1007', '1007k' ) ):
        pts = stassis_points( T )
        series = []
        for d, b in dict.fromkeys( ( p[0], p[1] ) for p in pts ):
            p = [ q for q in pts if ( q[0], q[1] ) == ( d, b ) ]
            series.append( { 'temperature_K' : float( T ),
                             'direction' : directions[d], 'branch' : b,
                             'xi' : [ q[2] for q in p ],
                             'energy_meV' : [ q[3] for q in p ],
                             'energy_err_meV' : [ q[4] for q in p ] } )
        compare.export_literature(
            f'stassis1978_zr_{ident}', STASSIS, 'Phonon energies of hcp '
            f'zirconium at {T} K measured by inelastic neutron scattering '
            '(triple axis, constant Q) on a single crystal, with the errors '
            'printed, Table I of the publication, along (0,0,xi) (Gamma-A), '
            '(xi,0,0) (Gamma-M) and (xi,xi,0) (Gamma-K-M), xi in reciprocal '
            'lattice units, branch labels as published (perp: polarised '
            'along c, par: in the basal plane). As printed, the zone centre '
            'B1g energy at 5.5 K is 17.50 meV along Gamma-A and 17.95 meV '
            'along Gamma-M, and the E2g energy at 295 K 10.59 meV twice and '
            '10.54 meV once.', 'dispersion', series )
    model, m = stassis_model(), mass()
    xi = np.round( np.arange( 0, 0.5 + 1e-9, 0.005 ), 3 )
    series = []
    for d, name in directions.items():
        B = bvk.hcp_bands( model, m, d, np.r_[1e-4, xi[1:]] )
        series += [ { 'temperature_K' : 295.0, 'direction' : name,
                      'branch' : b, 'xi' : xi,
                      'energy_meV' : np.round( np.r_[0 if b[1] == 'A' else
                                                     E[0], E[1:]], 3 ) }
                    for b, E in B.items() ]
    compare.export_literature(
        'stassis1978_zr_model', STASSIS, 'Phonon branches of hcp zirconium '
        'calculated from the sixth neighbour modified axially symmetric '
        'force constants (Table II of the publication) fitted to the '
        'phonons measured at 295 K, for a=3.232 and c=5.147 Aa and the '
        'natural mass, along Gamma-A, Gamma-M and Gamma-K-M, at steps of '
        '0.005 in xi.', 'dispersion', series, calculated = True )

def datalib():
    compare.export_validation( fn, validation )
    datalib_dispersion()
    T, cp = skinner_points()
    compare.export_literature(
        'skinner1951_zr', SKINNER,
        'Heat capacity of zirconium measured by adiabatic calorimetry from 14'
        ' to 298 K, all points of Table I of the publication (cal/(K mol),'
        f' multiplied by {cal} J/cal: the calorie is not defined there), on a'
        ' sample with 0.67 mole% Fe, for which Cp was corrected (at most'
        ' 0.3%). Only two points above 60 K deviate by more than 0.3% from a'
        ' smooth curve.', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : np.round( cp, 4 ) } ] )
    Ts, _, S = skinner_smoothed()
    k = Ts >= 25
    compare.export_literature(
        'skinner1951_zr_entropy', SKINNER,
        'Entropy of zirconium from 25 to 300 K, Table II of the publication'
        f' (cal/(K mol), multiplied by {cal} J/cal), from the smoothed heat'
        ' capacity with a Debye T^3 law (theta = 242 K) below 14 K.',
        'entropy', [ { 'temperatures_K' : Ts[k],
                       's_J_per_K_mol' : np.round( S[k], 4 ) } ] )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    for ident, q, k, v, what in (
            ( 'janaf_zr002_zr', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_zr002_zr_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of alpha-zirconium from 100 to 1100 K, '
            'from table Zr-002 of NIST-JANAF. An evaluation of calorimetry, '
            'so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( f'Zr_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
           f'293.15K {info.atominfos[0].msd:.5f} Aa^2' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_cv()
    plot_lowtemp( plt )
    plot_dispersion( plt )
    plot_xs_exfor( plt )
    plot_xs_cold( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
