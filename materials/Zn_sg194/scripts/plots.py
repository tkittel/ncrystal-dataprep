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


# Plots for the README: VDOS curves (old file, own DFPT, also per principal
# axis of the displacements), msd, U11 and U33 against the measured values
# of Nuss et al. 2010 and Skelton and Katz 1968 (and the model of Sears and
# Shelley 1991), heat capacity and entropy against NIST-JANAF, and total
# cross sections against EXFOR data. Also the cell against that measured by
# Nuss et al.

import json

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import compare, matutils, plots, review

fn = 'Zn_sg194.ncmat'
OLD = compare.old( 'Landolt-Boernstein VDOS (kept), uij shape of '
                   'Nuss 2010' )
ALT1 = compare.candidate( 'own DFPT (PBE, unstable at qz=c*/2)' )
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

def files():
    return ( ( 'old file (digitised, Landolt-Boernstein)',
               matutils.subdir( 'input' ) / fn ),
             ( 'new file (old VDOS, measured uij)',
               matutils.subdir( 'results' ) / fn ),
             ( 'own DFPT (unstable, not proposed)',
               matutils.subdir( 'output' ) / fn ) )

def dyn():
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( ALT1, matutils.subdir( 'output' ) / fn ) )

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
    for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ), strict = True ):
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
    review.plot_thermo( dyn(), 'Zn-001', 1, 692,
                        ( 100, 200, 298.15, 400, 600 ) )
    plot_xs( plt )
    review.summary( [ ( lbl, f ) for lbl, f in files() ], ( 'Zn', ) )

if __name__ == '__main__':
    main()
