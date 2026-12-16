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


# Plots for the README: VDOS curves (old file, own DFPT), heat capacity
# against NIST-JANAF, msd against the force constants of Kresch et al. 2008,
# the model of Sears and Shelley 1991 and the measured B of Butt et al.
# 1988, and total cross sections below the Bragg cut-off against EXFOR data.

import functools
import json

import bvk
import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Al_sg225.ncmat'
mass = 26.9815

# M. Kresch et al., Phys. Rev. B 77 (2008) 024301, Table II: force constants
# (N/m) of Born-von Karman models fitted to the phonon DOS measured at 10,
# 150, 300, 525 and 775K, in the order 1xx 1xy 1zz 2xx 2yy 3xx 3xy 3yy 3yz
# 4xx 4xy 4zz 5xx 5xy 5yy 5zz 6xx 6xy 7xx 7xy 7xz 7yy 7yz 7zz 8xx 8yy
# (neighbours (110), (200), (211), (220), (310), (222), (321), (400) in units
# a/2). Shells 4 to 8 are the same at 10, 150 and 300K, and not used at 525
# and 775K.
kresch_far = [ 0.273, -0.051, 0.324, 0.469, 0.090, 0.229, 0.199, 0.144,
               -0.110, -0.061, 0.032, 0.016, -0.088, 0.011, -0.105, -0.536,
               -0.117 ]
kresch = { 10 : [ 10.112, 11.148, -1.356, 2.454, -0.532, -0.634, -0.185,
                  -0.298, -0.149, *kresch_far ],
           150 : [ 9.708, 10.697, -1.201, 2.408, -0.508, -0.636, -0.301,
                   -0.183, -0.147, *kresch_far ],
           300 : [ 9.708, 10.378, -2.059, 2.224, -0.367, -0.635, -0.294,
                   -0.181, -0.148, *kresch_far ],
           525 : [ 10.542, 9.232, -3.370, 1.972, -0.148, -0.707, -0.301,
                   -0.225, -0.151, *[ 0.0 ] * 17 ],
           775 : [ 10.112, 8.970, -3.463, 1.956, -0.144, -0.706, -0.299,
                   -0.222, -0.151, *[ 0.0 ] * 17 ] }

# Kresch et al., Table I: phonon entropy (kB/atom, +-0.03) from the DOS
# measured at each temperature.
kresch_S = { 10 : 0.001, 150 : 1.628, 300 : 3.462, 525 : 5.146,
             775 : 6.332 }

# N. M. Butt et al., Acta Cryst. A44 (1988) 396, Table 1: recommended
# (measured) B of Al at 293K and its uncertainty (Aa^2).
butt = ( 0.86, 0.01 )

def shells( t ):
    c = kresch[t]
    return [ bvk.shell( ( 1, 1, 0 ), xx = c[0], xy = c[1], zz = c[2] ),
             bvk.shell( ( 2, 0, 0 ), xx = c[3], yy = c[4] ),
             bvk.shell( ( 2, 1, 1 ), xx = c[5], xy = c[6], yy = c[7],
                        yz = c[8] ),
             bvk.shell( ( 2, 2, 0 ), xx = c[9], xy = c[10], zz = c[11] ),
             bvk.shell( ( 3, 1, 0 ), xx = c[12], xy = c[13], yy = c[14],
                        zz = c[15] ),
             bvk.shell( ( 2, 2, 2 ), xx = c[16], xy = c[17] ),
             bvk.shell( ( 3, 2, 1 ), xx = c[18], xy = c[19], xz = c[20],
                        yy = c[21], yz = c[22], zz = c[23] ),
             bvk.shell( ( 4, 0, 0 ), xx = c[24], yy = c[25] ) ]

@functools.cache
def model( t ):
    # Mesh energies and weights of the model at t (K).
    return bvk.mesh_energies( shells( t ), mass, 'fcc', 64, 8, 4 )

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (Al: nu_m 9.75 THz, T_m
    # 468K, f_-2 4.029, f_2 0.445), above T=0.2 T_m.
    y = np.asarray( T ) / 468
    J = 2 * 4.029 * y + 1 / ( 6 * y ) - 0.445 / ( 360 * y**3 )
    return 39.904 * J / ( 26.982 * 9.75 ) / ( 8 * np.pi**2 )

# Validation plots for ncrystal-datalib: those it had, with Zhitarev 1981,
# Malik 1970 and the ultracold data at 33 and 95.5K added (Bally 1962 is
# left out: 25% above the other data beyond the Bragg cut-off).
validation = f"""\
# Validation of {fn} against measured total cross sections.

[[plot]]
kind = "total_xs"
cfg = ["temp=100K", "temp=300K", "temp=800K"]

[[plot.data]]
exfor = "11782004"

[[plot.data]]
exfor = "41323002"

[[plot]]
kind = "total_xs"
cfg = ["", "bragg=0"]
xmin = 1e-07
xmax = 10
ymin = 0.3
ymax = 100

[[plot.data]]
exfor = "21017004"

[[plot.data]]
exfor = "11468002"

[[plot.data]]
exfor = "30528002"
note = "single crystal"

[[plot.data]]
exfor = "11361003"

[[plot.data]]
exfor = "10501003"
extra = true

[[plot]]
kind = "total_xs"
cfg = ["temp=33K", "temp=95.5K", "temp=298K"]
comment = "Ultracold neutrons at three temperatures."
extra = true
xmin = 1e-07
xmax = 1e-04

[[plot.data]]
exfor = "21017002"

[[plot.data]]
exfor = "21017003"

[[plot.data]]
exfor = "21017004"
"""

def files():
    return ( ( 'stdlib file (digitised, Togo and Tanaka 2015)',
               matutils.subdir( 'input' ) / fn ),
             ( 'own DFPT', matutils.subdir( 'output' ) / fn ) )

def plot_msd( plt ):
    # msd of the file, the own DFPT and the 10K model of Kresch et al.
    # against temperature, and of each model of Kresch et al. at its own
    # temperature, against the model of Sears and Shelley and the measured
    # B of Butt et al.
    T = np.linspace( 5, 900, 90 )
    msd = lambda f, t: NC.createInfo( # noqa: E731
        f'{f};temp={t}K' ).atominfos[0].msd
    cs = ( ( compare.old( 'Togo and Tanaka 2015, digitised' ),
             lambda t: msd( files()[0][1], t ) ),
           ( compare.candidate( 'own DFPT (PBE)' ),
             lambda t: msd( files()[1][1], t ) ),
           ( compare.candidate( 'force constants of Kresch et al. 2008 '
                                '(10K)' ),
             lambda t: bvk.msd( model( 10 ), mass, t ) ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, f ), st in zip( cs, compare.styles( [ lb for lb, _ in cs ] ),
                               strict = True ):
        ax.plot( T, [ f( t ) for t in T ], label = lbl, **st )
        print( f'{lbl}: msd at 10, 150, 293.15, 525, 775K', ' '.join(
            f'{f( t ):.5f}' for t in ( 10, 150, 293.15, 525, 775 ) ),
            'Aa^2' )
    tk = list( kresch )
    mk = [ bvk.msd( model( t ), mass, t ) for t in tk ]
    ax.plot( tk, mk, 'D', ms = 4, color = 'C2', mfc = 'none', label =
             'force constants of Kresch et al. 2008 at their temperature' )
    ts = np.array( [ 100, 200, 293, 400, 500, 600, 700, 800, 900 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C4', mfc = 'none',
             label = 'model of Sears and Shelley 1991' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o',
                 ms = 4, mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2,'
                                           ' Butt et al. 1988' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 900 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for t in tk:
        E, w = model( t )
        print( f'Kresch et al. {t}K set: msd at 293.15K '
               f'{bvk.msd( ( E, w ), mass, 293.15 ):.5f}, at {t}K '
               f'{bvk.msd( ( E, w ), mass, t ):.5f} Aa^2, mean energy '
               f'{np.average( E.mean( axis = 1 ), weights = w ):.3f} meV' )
    print( f'Sears and Shelley: msd at 293K {sears_msd( 293 ):.5f}, Butt '
           f'et al. {butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )

def entropies():
    # Harmonic entropy of the curves against the phonon entropy measured by
    # Kresch et al., and the shift of the phonon energies it implies.
    T = [ t for t in kresch_S if t > 10 ]
    S = [ kresch_S[t] * compare.R for t in T ]
    for lbl, f in files():
        d = compare.softening( *compare.full_vdos( f ), T, S )
        print( f'{lbl}: energies from the entropy of Kresch et al.', ' '.join(
            f'{t}K {100 * x:+.1f}%' for t, x in zip( T, d, strict = True ) ) )
    for t, s in zip( T, S, strict = True ):
        c = bvk.vdos( model( t ), 0.05 )
        print( f'Kresch et al. {t}K set: entropy at {t}K '
               f'{compare.entropy( *c, t ) / compare.R:.3f} kB/atom, '
               f'measured {s / compare.R:.3f}' )

def plot_vdos( plt ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        ax.plot( 1e3 * E, g / 1e3, lw = 1, label = lbl )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 45 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'vdos.svg' )

def plot_xs_cold( plt ):
    # Below the Bragg cut-off: inelastic, incoherent and absorption only.
    E, xs, cols = compare.exfor( '11782004' )
    temps = np.asarray( cols['TEMP'] )
    Ez, xsz, _ = compare.exfor( '41323002' )
    wl = np.linspace( 4.0, 21.0, 500 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for i, t in enumerate( sorted( set( temps ) ) ):
        sel = temps == t
        ax.plot( NC.ekin2wl( E[sel] ), xs[sel], 'o', ms = 3,
                 color = f'C{i}', label = f'Palevsky et al. 1955, {t:g}K' )
        if t == 300:
            ax.plot( NC.ekin2wl( Ez ), xsz, 's', ms = 3, color = f'C{i}',
                     label = 'Zhitarev 1981, 295K' )
        for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
            m = NC.load( f'{f};temp={t}K' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                     lw = 1, label = lbl if i == 0 else None )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7, ncols = 2 )
    plots.save( fig, 'xs_cold.svg' )

def plot_xs( plt ):
    # Polycrystal (thermal), single crystal (Bragg off) and ultracold.
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ),
                             layout = 'constrained' )
    sets = ( ( axs[0], '', ( ( '11468002', 'Brown and Bollinger 1958' ),
                             ( '11361003', 'Havens 1952' ),
                             ( '30206002', 'Bally 1962' ),
                             ( '10501003', 'Malik 1970' ) ) ),
             ( axs[1], ';bragg=0', ( ( '30528002', 'Grabcev et al. 1979,'
                                       ' single crystal' ), ) ) )
    wl = np.linspace( 0.3, 7, 700 )
    for ax, cfg, data in sets:
        for i, ( s, lbl ) in enumerate( data ):
            E, xs, _ = compare.exfor( s )
            ax.plot( NC.ekin2wl( E ), xs, 'o', ms = 3, color = f'C{i+2}',
                     label = lbl )
        for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
            m = NC.load( f'{f};temp=293.15K{cfg}' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, lw = 1, color = 'k',
                     label = lbl )
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.legend( frameon = False, fontsize = 7 )
    # Ultracold neutrons, Steyerl and Vonach 1972 at three temperatures:
    ax = axs[2]
    wl = np.geomspace( 50, 700, 200 )
    for i, s in enumerate( ( '21017002', '21017003', '21017004' ) ):
        E, xs, cols = compare.exfor( s )
        t = cols['TEMP']
        ax.plot( NC.ekin2wl( E ), xs, 'o', ms = 3, color = f'C{i}',
                 label = f'Steyerl and Vonach 1972, {t:g}K' )
        for ( lbl, f ), ls in zip( files(), ( '--', '-' ), strict = True ):
            m = NC.load( f'{f};temp={t}K' )
            ax.plot( wl, compare.total_xs( m, wl ), ls, lw = 1,
                     color = f'C{i}', label = lbl if i == 0 else None )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Total cross section [barn]' )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.legend( frameon = False, fontsize = 7, ncols = 2 )
    plots.save( fig, 'xs.svg' )

def main():
    plt = plots.plt()
    plot_vdos( plt )
    compare.plot_cv( files(), 'Al-001', 933 )
    plot_msd( plt )
    entropies()
    plot_xs_cold( plt )
    plot_xs( plt )
    compare.export_janaf( 'Al-001' )
    d = matutils.subdir( 'results' ) / 'datalib' / 'validation'
    d.mkdir( parents = True, exist_ok = True )
    ( d / fn.replace( '.ncmat', '.toml' ) ).write_text( validation )
    E, g = np.loadtxt( matutils.subdir( 'output' ) / 'vdos_qe.txt',
                       usecols = ( 0, 1 ), unpack = True )
    dft = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                      .read_text() )['dft']
    q = 'x'.join( map( str, dft['qgrid'] ) )
    compare.export_vdos( fn, [ {
        'label' : 'DFPT (PBE), ncrystal-dataprep', 'element' : 'Al',
        'origin' : 'Calculated in ncrystal-dataprep (materials/Al_sg225):'
        f' {dft["code"]}, PBE, SG15 pseudopotential, {q} q-grid, phonopy',
        'energy_eV' : E, 'density' : g } ] )
    for lbl, f in files():
        m = NC.createInfo( f'{f};temp=293.15K' ).atominfos[0]
        print( f'{lbl}: msd at 293.15K = {m.msd:.5f} Aa^2,'
               f' Debye temperature {m.debyeTemperature:.1f}K' )

if __name__ == '__main__':
    main()
