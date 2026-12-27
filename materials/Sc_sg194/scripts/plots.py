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
# measured. Also the files for ncrystal-datalib. NIST-JANAF has no Sc, and
# the Materials Project no phonons of Sc.

import json

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots

el = 'Sc'
tmax = 1610
# Measured displacements: C. K. Saw, B. J. Beaudry and C. Stassis, Phys.
# Rev. B 27 (1983) 7013, Table II (pure Sc, neutron single crystal, room
# temperature, 300 K in its figures): <u^2> in the basal plane 0.0083(2),
# along c 0.0094(3) Aa^2, isotropic B 0.68(2) Aa^2. N. Gopi Krishna and
# D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513, Table 1 (recommended at
# 295(3) K): B_a 0.72(1), B_c 0.73(1), mean 0.72(1) Aa^2.
saw = { 'T' : 300, 'U11' : 0.0083, 'U33' : 0.0094, 'B' : 0.68,
        'dB' : 0.02 }
krishna = { 'T' : 295, 'Ba' : 0.72, 'Bc' : 0.73, 'B' : 0.72, 'dB' : 0.01 }
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Sc:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the phonon spectrum of
# Wakabayashi et al. 1971.
sears = ( 44.956, 7.22, 347, 3.511, 0.506 )
exfor_sets = ( ( '10488003', 'Wilson 1967' ),
               ( '22241010', 'Koester et al. 1993' ),
               ( '10687003', 'Liou et al. 1978' ),
               ( '21280002', 'Pattenden 1955 (Sc2O3)' ),
               ( '20965002', 'Dilg and Mannhart 1974' ) )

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
    # As compare.exfor, also for energies in keV.
    raw = json.loads( ( matutils.subdir( 'input' ) / f'exfor_{s}.json'
                        ).read_text() )
    d = raw['data']
    cols = dict( zip( d['heads'], d['data'], strict = True ) )
    u = dict( zip( d['heads'], d['units'], strict = True ) )['EN']
    f = { 'EV' : 1.0, 'KEV' : 1e3, 'MEV' : 1e6 }[u]
    return np.asarray( cols['EN'] ) * f, np.asarray( cols['DATA'] )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'Sc_sg194.ncmat, COD 9010985 (Spedding et al. 1956)', new,
                 '-' ),
               ( 'COD 9008514 (Wyckoff 1963)', cif( 'cod_9008514.cif' ),
                 ':' ),
               ( 'COD 9011704 (Saw et al. 1983, a=3.3088, c=5.2680)',
                 cif( 'cod_9011704.cif' ), '--' ),
               ( 'mp-67 (DFT)', cif( 'mp-67.cif' ), '--' ) ]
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
    ax.set_title( 'Sc at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_msd( plt ):
    T = np.linspace( 5, tmax, 80 )
    b = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, [ msd_at( data_file(), t ) for t in T ], label = kept(),
             **compare.style( kept() ) )
    ts = np.linspace( 100, tmax, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Wakabayashi et al. '
             '1971)' )
    ax.errorbar( [ saw['T'] ], [ saw['B'] / b ], [ saw['dB'] / b ],
                 fmt = 'o', ms = 4, color = 'k', capsize = 3,
                 label = compare.measured( 'Saw et al. 1983 (neutron)' ) )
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
    for d, src in ( ( saw, 'Saw et al.' ),
                    ( krishna, 'Gopi Krishna and Sirdeshmukh' ) ):
        bf = b * msd_at( data_file(), d['T'] )
        print( f'B at {d["T"]}K: file {bf:.4f}, {src} {d["B"]}({d["dB"]}),'
               f' file/measured-1 {bf / d["B"] - 1:+.1%} ('
               f'{( bf - d["B"] ) / d["dB"]:+.1f} sd), Sears and Shelley '
               f'{sears_b( d["T"] ):.4f} Aa^2' )
    print( f'Saw et al.: Ueq {( 2 * saw["U11"] + saw["U33"] ) / 3:.5f} Aa^2,'
           f' U33/U11 {saw["U33"] / saw["U11"]:.3f}, anisotropy '
           f'{matutils.anisotropy( [ saw["U11"] ] * 2 + [ saw["U33"] ] ):.3f}'
           f'; Gopi Krishna and Sirdeshmukh B_c/B_a '
           f'{krishna["Bc"] / krishna["Ba"]:.3f}' )

def plot_vdos( plt ):
    E, g = compare.full_vdos( data_file() )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( 1e3 * E, g / 1e3, label = kept(), **compare.style( kept() ) )
    print( f'{kept()}: mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f}'
           ' meV, Cv at 100, 200, 298.15K [J/(K mol)]: ' + ', '.join(
               f'{compare.cv( E, g, t ):.2f}' for t in ( 100, 200, 298.15 ) )
           + f', S at 298.15K {compare.entropy( E, g, 298.15 ):.2f} '
           'J/(K mol)' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def uij_effect():
    # Bragg and total cross sections at 293.15K with the uij shapes
    # measured, against the isotropic file (NCrystal scales the shape to the
    # msd of the VDOS).
    shapes = ( ( 'Saw et al. 1983', saw['U11'], saw['U33'] ),
               ( 'Gopi Krishna and Sirdeshmukh 1998', krishna['Ba'],
                 krishna['Bc'] ) )
    wl = np.linspace( 0.5, 7.0, 2601 )
    base = NC.load( f'{data_file()};temp=293.15K' )
    ref_b = base.scatter.xsect( wl = wl ) - NC.load(
        f'{data_file()};temp=293.15K;bragg=0' ).scatter.xsect( wl = wl )
    ref_t = compare.total_xs( base, wl )
    for lbl, u11, u33 in shapes:
        c = NC.NCMATComposer( str( data_file() ) )
        c.set_atomsites( [ ( el, 1 / 3, 2 / 3, 1 / 4,
                             [ u11, u11, u33, u11 / 2, 0.0, 0.0 ] ) ] )
        txt = c.create_ncmat()
        m = NC.directMultiCreate( txt, 'temp=293.15K' )
        bragg = m.scatter.xsect( wl = wl ) - NC.directMultiCreate(
            txt, 'temp=293.15K;bragg=0' ).scatter.xsect( wl = wl )
        tot = compare.total_xs( m, wl )
        print( f'uij of {lbl}: Bragg cross section mean |difference| '
               f'{np.abs( bragg - ref_b ).mean() / ref_b.mean():.2%}, total'
               f' max {np.abs( tot / ref_t - 1 ).max():.2%} (0.5-7Aa, '
               '293.15K)' )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    Em = np.geomspace( 5e-6, 30, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'Sc_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = exfor( s )
        sel = E < 30
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, 5e-4 ), ( 0.02, 0.1 ), ( 0.1, 2.5 ),
                        ( 2.5, 6 ), ( 6, 30 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.2 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

validation = """
# Validation of Sc_sg194.ncmat against measured total cross sections and
# Debye-Waller factors.

[[plot]]
kind = "total_xs"
cfg = [""]
comment = "Wilson 1967 agrees within 2% from 0.02 to 2.5 eV and is 1 to 2% \
below from 2.5 to 6 eV, where interference with the resonances of Sc, which \
NCrystal does not describe, sets in. Dilg and Mannhart \
1974 measured at micro-eV energies, where absorption dominates: within 3%. \
Koester et al. 1993 (5 to 6% below at 1.26 and 5.19 eV) used metal with \
3.3 wt% W and 2.2 wt% Ta from the containers, and Pattenden 1955 (shown on \
request, per Sc atom from Sc2O3 powder, below 0.13 eV with the Bragg edges \
of the oxide) is from 3% below to 11% above at 0.02 to 6 eV."
xmin = 1e-05
xmax = 10

[[plot.data]]
exfor = "10488003"

[[plot.data]]
exfor = "20965002"

[[plot.data]]
exfor = "22241010"

[[plot.data]]
exfor = "21280002"
extra = true

[[plot.data]]
exfor = "21280003"
extra = true

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Room temperature Debye-Waller factors: Saw et al. 1983 measured \
B = 0.68(2) Aa^2 by neutron diffraction on a single crystal (in the basal \
plane 0.0083(2) Aa^2, along c 0.0094(3) Aa^2), Gopi Krishna and Sirdeshmukh \
1998 recommend B = 0.72(1) Aa^2 from X-ray diffraction. Sc_sg194.ncmat is \
10% above the first and 2% above the second. Phonon energies about 5% \
higher would match the neutron value."
xmin = 5
xmax = 1610

[[plot.data]]
literature = "saw1983_sc"
element = "Sc"

[[plot.data]]
literature = "gopikrishna1998_sc"
element = "Sc"
"""

def datalib():
    compare.export_validation( fn, validation )
    compare.export_literature(
        'saw1983_sc', ref( [ 'C.K.Saw', 'B.J.Beaudry', 'C.Stassis' ],
                           'Location of deuterium in alpha-scandium',
                           'Physical Review B 27 (1983) 7013-7017', 1983,
                           '10.1103/PhysRevB.27.7013' ),
        'Isotropic Debye-Waller factor B of pure scandium at room '
        'temperature (300 K in the figures of the publication), measured by '
        'neutron diffraction on a single crystal (40 reflexions), from '
        'Table II of the publication. The mean squared displacements there '
        'are 0.0083(2) Aa^2 in the basal plane and 0.0094(3) Aa^2 along c.',
        'debye_waller_b',
        [ { 'temperatures_K' : [ saw['T'] ], 'b_AA2' : [ saw['B'] ],
            'b_err_AA2' : [ saw['dB'] ] } ] )
    compare.export_literature(
        'gopikrishna1998_sc', ref( [ 'N.Gopi Krishna', 'D.B.Sirdeshmukh' ],
                                   'Compilation of temperature factors of '
                                   'hexagonal close packed elements',
                                   'Acta Crystallographica A54 (1998) '
                                   '513-514', 1998,
                                   '10.1107/S0108767398004176' ),
        'Debye-Waller factor B of scandium at room temperature (295(3) K), '
        'the mean value recommended in Table 1 of the publication (B_a '
        '0.72(1), B_c 0.73(1) Aa^2), from the X-ray diffraction study of '
        'Gopikrishna et al. 1988, corrected for thermal diffuse scattering.',
        'debye_waller_b',
        [ { 'temperatures_K' : [ krishna['T'] ], 'b_AA2' : [ krishna['B'] ],
            'b_err_AA2' : [ krishna['dB'] ] } ] )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( f'Sc_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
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
