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
# VDOS curve, heat capacity and entropy against Arblaster 2025, and msd
# against measured and modelled Debye-Waller factors. Printed: the numbers
# of the README (also the total cross sections against EXFOR). Also the
# files for ncrystal-datalib: validation plots and data from publications.
# The VDOS recomputed from the force constants of Shaw and Muhlestein 1971
# (output/, scripts/bvkmodel.py) is compared throughout as a check.

import csv

import bvkmodel
import NCrystal as NC
import numpy as np
from produce import fn_bvk

from ncdataprep import bvk, compare, matutils, plots

fn = 'Cr_sg229.ncmat'
el = 'Cr'
a = 2.8839
vdos_label = 'Landolt-Boernstein (300K)'
cifs = [
    ( 'COD 9008531 (Wyckoff 1963, a=2.8839)',
      'cod_9008531.cif' ),
    ( 'COD 5000220 (Swanson et al. 1955, a=2.8839)',
      'cod_5000220.cif' ),
    ( 'mp-90 (DFT, a=2.9689)',
      'mp-90.cif' ) ]
janaf_table = 'Cr-002'
thermo_table = 'arblaster2025_table2.csv'
thermo_src = 'Arblaster 2025'
gamma = 0.00142
print_temps = ( 10, 20, 30, 40, 50, 60, 70, 80, 100, 120, 150, 200, 250,
                298.15 )
exfor = [
           '30311002', '30468002', '32927002', '20813008' ]
name = 'chromium'
sears_dos = ( 'Shaw and Muhlestein, '
              'Physical Review B 4 (1971) 969' )
thermo_id = 'arblaster2025_cr'
thermo_title = 'Thermodynamic Properties of Chromium'
thermo_pub = 'Journal of Phase Equilibria and Diffusion 46 (2025) 8-19'
thermo_year = 2025
thermo_doi = '10.1007/s11669-024-01144-5'
thermo_where = 'Table 2'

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

def thermo_ref():
    # Measured (evaluated) T, Cp and S (J/(K mol)) up to 300K.
    if thermo_table:
        rows = table( thermo_table )
        return tuple( np.array( [ float( r[k] ) for r in rows ] )
                      for k in ( 'T_K', 'Cp', 'S' ) )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 300 )
    return T, cp, S

def files():
    return ( ( compare.old( vdos_label ), matutils.subdir( 'input' ) / fn ), )

def bvk_label():
    return compare.candidate( 'Shaw and Muhlestein 1971, Table I, recomputed' )

def bvk_file():
    return matutils.subdir( 'output' ) / fn_bvk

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
    Eb, gb = compare.full_vdos( bvk_file() )
    ax.plot( 1e3 * Eb, gb / 1e3, label = bvk_label(),
             **compare.style( bvk_label() ) )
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
    # The recomputed curve against the file: shape on the grid of the file
    # (relative to the peak), modes below the grid, and the energies of the
    # model at H, N and P.
    gi = np.interp( E, Eb, gb )
    k = e0 <= E
    d = np.abs( gi - g )[k] / g.max()
    print( f'Recomputed: mean energy {1e3 * np.trapezoid( Eb * gb, Eb ):.2f}'
           f' meV, highest {1e3 * Eb[-1]:.2f} meV, modes below '
           f'{1e3 * e0:.2f} meV {np.trapezoid( gb[Eb < e0], Eb[Eb < e0] ):.2%}'
           f'; against the file above it mean |difference| {d.mean():.2%},'
           f' largest {d.max():.1%} of the peak at '
           f'{1e3 * E[k][np.argmax( d )]:.1f} meV' )
    sh, m = bvkmodel.shaw_shells(), bvkmodel.mass()
    for lbl, q in ( ( 'H', ( 1, 0, 0 ) ), ( 'N', ( 0.5, 0.5, 0 ) ),
                    ( 'P', ( 0.5, 0.5, 0.5 ) ) ):
        nu = bvk.energies( sh, m, [ q ] )[0] / 4.135667696
        print( f'Recomputed at {lbl}: ' + ', '.join(
            f'{x:.2f}' for x in nu ) + ' THz' )

def plot_thermo( plt ):
    # Cv against Cp and Cp - gamma T, and the mean shift of the phonon
    # energies implied by the entropy (with and without gamma T).
    T, cp, S = thermo_ref()
    E, g = compare.full_vdos( files()[0][1] )
    cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
    d0 = compare.softening( E, g, T, S )
    dg = compare.softening( E, g, T, S, gamma )
    lbl, st = files()[0][0], compare.style( files()[0][0] )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.linspace( 2, 300, 300 )
    axs[0].plot( Tc, [ compare.cv( E, g, t ) for t in Tc ], label = lbl,
                 **st )
    Eb, gb = compare.full_vdos( bvk_file() )
    cvb = np.array( [ compare.cv( Eb, gb, t ) for t in T ] )
    stb = compare.style( bvk_label() )
    axs[0].plot( Tc, [ compare.cv( Eb, gb, t ) for t in Tc ],
                 label = bvk_label(), **stb )
    axs[1].plot( T, cvb / ( cp - gamma * T ) - 1, label = 'recomputed, '
                 'against Cp - gamma T', **stb )
    axs[2].plot( T, 100 * compare.softening( Eb, gb, T, S, gamma ),
                 label = 'recomputed, from S - gamma T', **stb )
    axs[0].plot( T, cp, 'ko', ms = 3, mfc = 'none',
                 label = compare.measured( f'Cp, {thermo_src}' ) )
    axs[0].plot( T, cp - gamma * T, 'ko', ms = 3, label = compare.measured(
        f'Cp - gamma T, gamma={1e3 * gamma:g} mJ/(K^2 mol)' ) )
    axs[1].plot( T, cv / cp - 1, marker = 'o', ms = 3, mfc = 'none',
                 label = 'against Cp', **st )
    axs[1].plot( T, cv / ( cp - gamma * T ) - 1, marker = 'o', ms = 3,
                 label = 'against Cp - gamma T', **st )
    axs[2].plot( T, 100 * d0, marker = 'o', ms = 3, mfc = 'none',
                 label = 'from S', **st )
    axs[2].plot( T, 100 * dg, marker = 'o', ms = 3,
                 label = 'from S - gamma T', **st )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1' )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 300 )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'thermo.svg' )
    for t, c, p, x, y in zip( T, cv, cp, d0, dg, strict = True ):
        if t in print_temps:
            print( f'T={t:g}K: Cv {c:.3f}, Cp {p:.3f}, Cp-gamma T '
                   f'{p - gamma * t:.3f} J/(K mol), Cv/Cp-1 {c / p - 1:+.3f},'
                   f' Cv/(Cp-gamma T)-1 {c / ( p - gamma * t ) - 1:+.3f}; S '
                   f'{compare.entropy( E, g, t ):.3f} against '
                   f'{S[t == T][0]:.3f}'
                   f'; energies from S {100 * x:+.1f}%, from S-gamma T '
                   f'{100 * y:+.1f}%' )
    print( f'Debye temperature at 0K: file {compare.theta0( E, g ):.0f}K, '
           f'recomputed {compare.theta0( Eb, gb ):.0f}K' )
    for t, c, cb, p in zip( T, cv, cvb, cp, strict = True ):
        if t in print_temps:
            x = p - gamma * t
            print( f'T={t:g}K: Cv/(Cp-gamma T)-1 file {c / x - 1:+.3f}, '
                   f'recomputed {cb / x - 1:+.3f}; S '
                   f'recomputed {compare.entropy( Eb, gb, t ):.3f}' )
    th = compare.debye_from_entropy( T[T >= 50], S[T >= 50], gamma )
    print( 'Debye temperatures from S - gamma T:', ' '.join(
        f'{t:g}K {x:.0f}' for t, x in zip( T[T >= 50], th, strict = True )
        if t in ( 50, 100, 200, 298.15 ) ) )

def plot_msd( plt ):
    T = np.linspace( 2, 600, 120 )
    f = files()[0][1]
    m = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd for t in T ]
    lbl = files()[0][0]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, m, label = lbl, **compare.style( lbl ) )
    ax.plot( T, [ NC.createInfo( f'{bvk_file()};temp={t}K' ).atominfos[0].msd
                  for t in T ], label = bvk_label(),
             **compare.style( bvk_label() ) )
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
    mb = NC.createInfo( f'{bvk_file()};temp=293K' ).atominfos[0].msd
    print( f'Recomputed: msd at 293K {mb:.5f} Aa^2 (B {k * mb:.3f} Aa^2), '
           f'{mb / m293 - 1:+.1%} against the file' )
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
# Validation of Cr_sg229.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

[[datafile]]
file = "Cr_sg229_bvk_shaw1971.ncmat"
label = "Shaw and Muhlestein 1971, Table I, recomputed"
reason = "A check of the curve of Cr_sg229.ncmat: the VDOS recomputed on a \
fine mesh from the fourth neighbour force constants of Shaw and Muhlestein \
1971 (Table I), the model whose spectrum, tabulated in Landolt-Boernstein, \
Cr_sg229.ncmat holds from 2.5 THz. Above 2.5 THz the two differ by 0.45% \
of the peak on average, their mean phonon energies by 0.1% and their msd \
at 293 K by 1.0%, and they give the same heat capacity within 0.2% from 50 \
to 298 K. Below 2.5 THz the recomputed curve is stiffer than the E^2 law \
of the file (Debye temperature at 0 K 619 K against 592 K, Cv 25% and 17% \
below Cp - gamma T of Arblaster 2025 at 10 K)."
extra = true

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
comment = "Below the Bragg cut-off at 4.08 Aa, absorption and incoherent \
elastic scattering make up most of the cross section of chromium (6.8 and 1.8 \
barn at 4 Aa wavelength). At 1 Aa inelastic scattering is 0.66 barn of the \
total 5.0 barn. Kropff Moreno et al. 1976 (at 20 C) are 3.0% higher than the \
curve from 5 to 100 meV and 1 to 2% from 0.1 to 28 eV, and up to 34% higher \
below 5 meV, rising towards their lowest energy (0.13 meV). Salama et al. \
1973 agree within 1.2% from 5 to 100 meV and are 4.6% lower from 0.1 to 1 \
eV. Li et al. 2024 (0.3 to 30 eV) and Koester et al. 1978 (1.26 and 5.19 eV) \
agree within 1%: they test the free atom cross section, not the phonons."
xmin = 1e-4
xmax = 30

[[plot.data]]
exfor = "30311002"

[[plot.data]]
exfor = "30468002"

[[plot.data]]
exfor = "32927002"

[[plot.data]]
exfor = "20813008"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The selected values of Arblaster 2025 are an evaluation of \
calorimetry, with the electronic part (gamma = 1.42 mJ/(K^2 mol) at low \
temperatures, subtracted in the plot). Cr_sg229.ncmat is 5 to 7% higher than \
Cp - gamma T from 50 to 80 K, 3.5% at 100 K, and 4.1% lower at 298 K, where \
Cp - Cv and the magnetic part (Neel point 311.5 K) add to Cp. At 10 K it is \
17% lower: the measured Debye temperature at the lowest temperatures is 600 \
K. From room temperature on, Cp - Cv grows larger than these differences, so \
the plot ends at 300 K."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2025_cr"
gamma = [1.42e-3, 1.42e-3]
gamma_reference = "10.1007/s11669-024-01144-5"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
Less the electronic part, the selected entropies of Arblaster 2025 imply \
phonon energies within 2.0% of those of Cr_sg229.ncmat from 50 to 298 K."
xmin = 20
xmax = 300

[[plot.data]]
literature = "arblaster2025_cr_entropy"
gamma = [1.42e-3, 1.42e-3]
gamma_reference = "10.1007/s11669-024-01144-5"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "B = 0.26(1) Aa^2 of Butt et al. 1988 at 293 K is 2.3% below that \
of Cr_sg229.ncmat (0.266 Aa^2), within its error. The model of Sears and \
Shelley 1991, fitted to the phonon spectrum of the same force constants \
(Shaw and Muhlestein 1971), is 1.1% lower at 293 K."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_cr"
element = "Cr"

[[plot.data]]
literature = "sears1991_cr"
element = "Cr"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of chromium is shown: the \
spectra in the sources of Cr_sg229.ncmat are calculated from force constants \
fitted to the measured dispersion. The extra data file holds the spectrum \
recomputed from those force constants (Shaw and Muhlestein 1971, Table I)."
"""
def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title, 'publication' : publication,
             'year' : year, 'doi' : doi }

def r4( v ):
    return [ float( f'{x:.4g}' ) for x in v ]

def export_thermo():
    # Heat capacity and entropy up to 298.15K: the selected values of
    # Arblaster where held, else NIST-JANAF.
    T, cp, S = thermo_ref()
    if thermo_table:
        r = ref( [ 'J.W.Arblaster' ], thermo_title, thermo_pub, thermo_year,
                 thermo_doi )
        what = ( f'of {name} from {T[0]:g} to 298.15 K, the selected values'
                 f' of {thermo_where} of the publication (with the electronic'
                 ' part), from an evaluation of calorimetry, so shown as'
                 ' calculated. Copied from the text layer of the PDF of the'
                 ' publisher.' )
    else:
        r = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                 f' Edition, table {janaf_table} ({name}, crystal)',
                 'Journal of Physical and Chemical Reference Data, Monograph'
                 ' 9 (1998)', 1998, '10.18434/T42S31' )
        what = ( f'of {name} from 100 to 298.15 K, from table {janaf_table}'
                 ' of NIST-JANAF. An evaluation of calorimetry, so shown as'
                 ' calculated.' )
    for ident, q, k, v, w in (
            ( thermo_id, 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( f'{thermo_id}_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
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
    compare.export_datafile( fn_bvk )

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
