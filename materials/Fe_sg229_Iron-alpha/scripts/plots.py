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
# VDOS curve, heat capacity and entropy against NIST-JANAF Fe-004, and msd
# against measured and modelled Debye-Waller factors. Printed: the numbers
# of the README (also the total cross sections against EXFOR). Also the
# files for ncrystal-datalib: validation plots and data from publications.

import csv
import json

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
thermo_table = None
thermo_src = 'NIST-JANAF Fe-004'
gamma = 0.00498
print_temps = ( 10, 20, 30, 40, 50, 60, 70, 80, 100, 120, 150, 200, 250,
                298.15 )
exfor = [
           '13733005', '11714002', '11714003', '11714004', '11732002',
           '11732014', '11732016', '30177002' ]
name = 'iron'
sears_dos = ( 'Minkiewicz, Shirane and Nathans, '
              'Physical Review 162 (1967) 528' )
thermo_id = 'janaf_fe004_fe'
thermo_title = ''
thermo_pub = ''
thermo_year = 0
thermo_doi = ''
thermo_where = ''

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
    # Energies (eV), cross sections (barn) and temperature (K, 293.15 if
    # not given) of an EXFOR subentry in input/ (the column in barn where
    # there are several, e.g. transmissions and cross sections).
    raw = json.loads( ( matutils.subdir( 'input' ) / f'exfor_{s}.json' )
                      .read_text() )
    d = raw['data']
    cols = dict( zip( d['heads'], d['data'], strict = True ) )
    units = dict( zip( d['heads'], d['units'], strict = True ) )
    k = next( h for h in d['heads'] if h.startswith( 'DATA' )
              and 'ERR' not in h and units[h] == 'B' )
    if 'EN' in cols:
        f = { 'EV' : 1.0, 'MILLI-EV' : 1e-3, 'MICRO-EV' : 1e-6, 'KEV' : 1e3,
              'MEV' : 1e6 }[ units['EN'] ]
        E = np.asarray( cols['EN'], dtype = float ) * f
    else:
        # Wavelengths in Aa (e.g. Vinhas et al. 1967).
        assert units['WVE-LN'] == 'ANGSTROM'
        E = NC.wl2ekin( np.asarray( cols['WVE-LN'], dtype = float ) )
    xs = np.asarray( cols[k], dtype = float )
    t = 293.15
    for c in raw.get( 'common', [] ):
        for h, u, v in zip( c['heads'], c['units'], c['data'],
                            strict = True ):
            if h == 'TEMP':
                t = v[0] + ( 273.15 if u == 'DEG-C' else 0.0 )
    return E, xs, t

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
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "NIST-JANAF gives Cp of iron from 100 K, with the electronic part \
(gamma = 4.98 mJ/(K^2 mol) at low temperatures, Kittel, subtracted in the \
plot) and the magnetic part. Fe_sg229_Iron-alpha.ncmat is 2.1% higher than \
Cp - gamma T at 100 K, 1.9% lower at 200 K and 4.2% lower at 298 K, where Cp \
- Cv and the magnetic part add to Cp. No measurements at lower temperatures \
are shown. Over 300 K, Cp - Cv and the magnetic part grow larger than these \
differences, so the plot ends at 300 K."
xmin = 50
xmax = 300

[[plot.data]]
literature = "janaf_fe004_fe"
gamma = [4.98e-3, 4.98e-3]
gamma_reason = "Low-temperature value of C. Kittel, Introduction to Solid \
State Physics, 8th edition (2005), chapter 6, table 2."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
Less the electronic part, the entropies of NIST-JANAF imply phonon energies \
1.1 to 1.2% higher than those of Fe_sg229_Iron-alpha.ncmat at 100 to 200 K, \
and equal to them at 298 K, where the magnetic part of the entropy adds."
xmin = 50
xmax = 300

[[plot.data]]
literature = "janaf_fe004_fe_entropy"
gamma = [4.98e-3, 4.98e-3]
gamma_reason = "Low-temperature value of C. Kittel, Introduction to Solid \
State Physics, 8th edition (2005), chapter 6, table 2."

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
# - 11732002: Havens and Rainwater 1951 from 174 eV to 335 keV, the
#   resonances of iron, out of the range of the plots.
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
