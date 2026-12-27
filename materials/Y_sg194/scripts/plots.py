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
# the VDOS curve, msd against measured Debye-Waller factors, total cross
# sections against EXFOR, and the effect of the anisotropic displacements
# measured. Also the files for ncrystal-datalib. NIST-JANAF has no Y, and
# the Materials Project no phonons of Y.

import json

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots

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
exfor_sets = ( ( '11886007', 'Rustad et al. 1954' ),
               ( '11634004', 'Schmunk et al. 1960' ),
               ( '11788005', 'Seth et al. 1958' ),
               ( '21842022', 'Koester et al. 1981' ) )
units = { 'EV' : 1.0, 'KEV' : 1e3, 'MEV' : 1e6, 'MILLI-EV' : 1e-3,
          'MICRO-EV' : 1e-6 }

def data_file():
    return matutils.subdir( 'results' ) / fn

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

def exfor( s ):
    # As compare.exfor, also for other units of the energy.
    raw = json.loads( ( matutils.subdir( 'input' ) / f'exfor_{s}.json'
                        ).read_text() )
    d = raw['data']
    cols = dict( zip( d['heads'], d['data'], strict = True ) )
    u = dict( zip( d['heads'], d['units'], strict = True ) )['EN']
    return np.asarray( cols['EN'] ) * units[u], np.asarray( cols['DATA'] )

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
    E, g = compare.full_vdos( data_file() )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( 1e3 * E, g / 1e3, label = kept(), **compare.style( kept() ) )
    print( f'{kept()}: mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f}'
           ' meV, Cv at 20, 100, 200, 298.15K [J/(K mol)]: ' + ', '.join(
               f'{compare.cv( E, g, t ):.2f}' for t in ( 20, 100, 200,
                                                       298.15 ) )
           + f', S at 298.15K {compare.entropy( E, g, 298.15 ):.2f} '
           'J/(K mol)' )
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
    ax.plot( T, [ msd_at( data_file(), t ) for t in T ], label = kept(),
             **compare.style( kept() ) )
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
    bf = b * msd_at( data_file(), krishna['T'] )
    print( f'B at {krishna["T"]}K: file {bf:.4f}, Gopi Krishna and '
           f'Sirdeshmukh {krishna["B"]}({krishna["dB"]}), file/measured-1 '
           f'{bf / krishna["B"] - 1:+.1%} '
           f'({( bf - krishna["B"] ) / krishna["dB"]:+.1f} sd), Sears and '
           f'Shelley {sears_b( krishna["T"] ):.4f} Aa^2; B_c/B_a '
           f'{krishna["Bc"] / krishna["Ba"]:.3f}' )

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

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    Em = np.geomspace( 5e-4, 30, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'Y_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = exfor( s )
        sel = E < 30
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, 4e-3 ), ( 4e-3, 0.02 ), ( 0.02, 0.1 ),
                        ( 0.1, 1 ), ( 1, 30 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.7, 1.3 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

validation = """
# Validation of Y_sg194.ncmat against measured total cross sections and
# Debye-Waller factors.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Below the last Bragg edge (2.05 meV) only absorption and \
inelastic scattering remain: there Rustad et al. 1954 are 12 to 17% above \
Y_sg194.ncmat, and Schmunk et al. 1960 scatter from 25% below to 36% above. \
From 4 meV to 1 eV both agree within 1% (median). Seth et al. 1958 are 3% \
below from 0.5 to 10 eV, Koester et al. 1981 1% above at 1.26 and 5.19 eV."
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
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Gopi Krishna and Sirdeshmukh 1998 recommend B = 0.82(2) Aa^2 at \
295 K from X-ray diffraction (0.83(2) along a and 0.80(3) along c). \
Y_sg194.ncmat is 8% above."
xmin = 5
xmax = 1751

[[plot.data]]
literature = "gopikrishna1998_y"
element = "Y"
"""

def datalib():
    compare.export_validation( fn, validation )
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
    uij_effect()
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
