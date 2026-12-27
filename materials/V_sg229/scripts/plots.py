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
# VDOS curve, heat capacity and entropy against Arblaster 2017, and msd
# against measured and modelled Debye-Waller factors. Printed: the numbers
# of the README (also the total cross sections against EXFOR). Also the
# files for ncrystal-datalib: validation plots and data from publications.

import csv
import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'V_sg229.ncmat'
el = 'V'
a = 3.024
vdos_label = 'Munoz et al. 2011 (digitised)'
cifs = [
    ( 'COD 9008557 (Wyckoff 1963, a=3.0240)',
      'cod_9008557.cif' ),
    ( 'COD 9012770 (James and Straumanis 1960, a=3.0241)',
      'cod_9012770.cif' ),
    ( 'mp-146 (DFT, a=2.9824)',
      'mp-146.cif' ) ]
janaf_table = 'V-002'
thermo_table = 'arblaster2017_table17.csv'
thermo_src = 'Arblaster 2017'
gamma = 0.00967
print_temps = ( 10, 20, 30, 40, 50, 60, 70, 80, 100, 120, 150, 200, 250,
                298.15 )
exfor = [
           '40294002', '11663002', '11653002', '20369004', '12840002',
           '11652002', '11634003', '21278002', '20965003', '22241012' ]
name = 'vanadium'
sears_dos = ( 'Page, '
              'Proceedings of the Physical Society 91 (1967) 76' )
thermo_id = 'arblaster2017_v'
thermo_title = 'Thermodynamic Properties of Vanadium'
thermo_pub = 'Journal of Phase Equilibria and Diffusion 38 (2017) 51-64'
thermo_year = 2017
thermo_doi = '10.1007/s11669-016-0514-7'
thermo_where = 'Table 17'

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
# Validation of V_sg229.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
title = "thermal and ultracold neutrons"
cfg = [""]
comment = "Vanadium scatters almost only incoherently: absorption and \
incoherent elastic scattering make up most of its cross section below 0.1 \
eV (5.1 and 4.3 barn at 1.8 Aa wavelength), Bragg scattering only 0.01 barn. \
At 1 Aa inelastic scattering is 1.8 barn of the total 7.7 barn. Vertebnyi et \
al. 1973 agree within 0.4% from 7 to 100 meV and are 2% lower from 0.1 to 10 \
eV. Schmunk et al. 1960 are 1.1 to 1.6% higher from 2 meV to 0.3 eV, \
Egelstaff 1953 3 to 6% higher from 1 to 72 meV. Dilg and Mannhart 1974 (8 to \
470 micro-eV) agree within 0.2%, Polo and Robson 1983 (0.1 to 1.3 micro-eV) \
within 1.1%: they test absorption and incoherent scattering, not the \
phonons. On request: Palevsky 1953 (1% lower from 0.9 to 36 meV), Brockhouse \
1953 and Bendt 1953 (3% higher), Ceulemans and Poortmans 1970 (1% lower) and \
Koester et al. 1993 (2% lower from 1.3 to 19 eV)."
xmin = 5e-8

[[plot.data]]
exfor = "40294002"

[[plot.data]]
exfor = "11634003"

[[plot.data]]
exfor = "21278002"

[[plot.data]]
exfor = "20965003"

[[plot.data]]
exfor = "12840002"

[[plot.data]]
exfor = "11663002"
extra = true

[[plot.data]]
exfor = "11653002"
extra = true

[[plot.data]]
exfor = "11652002"
extra = true

[[plot.data]]
exfor = "20369004"
extra = true

[[plot.data]]
exfor = "22241012"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The selected values of Arblaster 2017 are an evaluation of \
calorimetry, with the electronic part (gamma = 9.67 mJ/(K^2 mol) of the \
normal state, subtracted in the plot, 9.64 to 9.82 in the measurements \
listed there). Vanadium is superconducting below 5.4 K. V_sg229.ncmat is not \
consistent with these values: its harmonic heat capacity exceeds even the \
total Cp from 35 to 145 K (by 14.5% at 50 K), and Cp - gamma T by 30% at 50 \
K, 14% at 100 K and 8% at 298 K. The curve, a phonon spectrum measured by \
inelastic neutron scattering (Munoz et al. 2011), has too many modes at low \
energies. The table ends at 298.15 K."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2017_v"
gamma = [9.64e-3, 9.82e-3]
gamma_reference = "10.1007/s11669-016-0514-7"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
V_sg229.ncmat exceeds the selected entropies of Arblaster 2017 from 60 to \
298 K, even with the electronic part left in them. They imply phonon \
energies 1.6% (electronic part left in) to 5.5% (gamma T subtracted) higher \
than those of V_sg229.ncmat at 100 K, and 0.3 to 12% higher at 298 K."
xmin = 20
xmax = 300

[[plot.data]]
literature = "arblaster2017_v_entropy"
gamma = [9.64e-3, 9.82e-3]
gamma_reference = "10.1007/s11669-016-0514-7"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "B = 0.55(3) Aa^2 of Butt et al. 1988 at 293 K equals that of \
V_sg229.ncmat (0.550 Aa^2). The model of Sears and Shelley 1991, fitted to \
the phonon spectrum of Page 1967, is 5.7% higher at 293 K (0.581 Aa^2). \
Phonon energies 12% higher than those of V_sg229.ncmat, as the entropy at \
298 K implies with gamma T subtracted, would give 19% less."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_v"
element = "V"

[[plot.data]]
literature = "sears1991_v"
element = "V"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The phonon spectrum measured by Munoz et al. 2011 is the \
source of the curve of V_sg229.ncmat (digitised from their figure), and no \
table of it is among the data used."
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
