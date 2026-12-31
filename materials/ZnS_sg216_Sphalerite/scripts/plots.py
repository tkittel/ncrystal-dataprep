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


# Plots for the README: Bragg cross sections of the structures compared, VDOS
# curves (of the file of NCrystal 4.4.6, phonondb and Materials Project), heat
# capacity and entropy against Gurevich et al. (2016, 13 to 313 K) and Robie
# and Hemingway (1995, 298.15 to 1300 K), and total cross sections of the file
# of NCrystal 4.4.6, the same with the quick fix and the proposed file. Also
# the files for ncrystal-datalib: validation plots and the data of Gurevich
# et al. and of Robie and Hemingway.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'ZnS_sg216_Sphalerite.ncmat'
elements = ( 'Zn', 'S' )
OLD = compare.old( 'Ramic (phonondb 2018, OCLIMAX), a=5.4145' )
FIX = compare.candidate( 'VDOS of NCrystal 4.4.6, a=5.4093 (Skinner 1961)' )
NEW = compare.proposed( 'phonondb mp-10695 (PBEsol), a=5.4093' )
GUR = 'Gurevich et al. 2016'
# R. A. Robie and B. S. Hemingway, U.S. Geological Survey Bulletin 2131
# (1995), p. 170, sphalerite: T (K), Cp and S (J/(K mol ZnS)).
rh_T = ( 298.15, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300 )
rh_cp = ( 45.76, 45.82, 48.30, 49.93, 51.12, 52.04, 52.79, 53.42, 53.96,
          54.43, 54.85, 55.23 )
rh_S = ( 58.70, 58.98, 72.53, 83.50, 92.71, 100.66, 107.66, 113.92, 119.57,
         124.74, 129.49, 133.90 )
# Measured Cp of Gurevich et al. below this temperature (13.23, 16.01 and
# 17.97 K) are left out: they are 48, 27 and 10% below the smoothed values
# of the same publication, which do not follow them. Smoothed entropies are
# used from 14 K, within the measured range.
gur_tmin_cp, gur_tmin_s = 19.0, 14.0
# Cp - Cv = T V beta^2 K (printed, not removed), beta = 3 alpha: linear
# expansion coefficient (1e-6/K) of hot-pressed polycrystalline ZnS (Irtran
# 2, recommended, within 5%) from Y. S. Touloukian, R. K. Kirby, R. E.
# Taylor and T. Y. R. Lee, Thermal Expansion: Nonmetallic Solids,
# Thermophysical Properties of Matter 13 (1977), Table 337R (p. 1232), and
# the measured bulk modulus 76.9 GPa quoted in Table I of Cardona et al.,
# Phys. Rev. B 81 (2010) 075207.
alpha_tprc = ( ( 60, 80, 100, 120, 140, 160, 180, 200, 220, 240, 260, 280,
                 293, 300, 315, 325 ),
               ( 0.4, 0.8, 1.7, 2.6, 3.4, 4.1, 4.7, 5.2, 5.6, 6.0, 6.3, 6.6,
                 6.8, 6.9, 7.0, 7.1 ) )
bulk_cardona = 76.9e9

def files():
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( FIX, matutils.subdir( 'results' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ) )

def thermo_files():
    # The data files with different VDOS curves (the quick fix keeps those
    # of NCrystal 4.4.6).
    return files()[0], files()[2]

def gurevich( n ):
    # Data set n (1: measured Cp, 2: smoothed Cp, 3: smoothed entropy) of
    # the ThermoML file of Gurevich et al. 2016: T (K), value and expanded
    # uncertainty (95%), per mol of ZnS.
    return compare.thermoml( 'gurevich2016', n )

def gurevich_cp():
    # Measured Cp, with the points used (sel).
    t, cp, u = gurevich( 1 )
    return t, cp, u, t >= gur_tmin_cp

def gurevich_s():
    t, S, u = gurevich( 3 )
    sel = t >= gur_tmin_s
    return t[sel], S[sel], u[sel]

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'COD 9000107 (Skinner 1961, a=5.4093), proposed', new,
                 '-' ),
               ( 'COD 1100043 (Jumpertz 1955, a=5.4145), NCrystal 4.4.6',
                 cif( 'cod_1100043.cif' ), '-' ),
               ( 'COD 1538617 (Juza 1956, a=5.404)', cif( 'cod_1538617.cif' ),
                 ':' ),
               ( 'mp-10695 (DFT, a=5.387)', cif( 'mp-10695.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 1801 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'ZnS (sphalerite) at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'input' ) / fn
    Em, gm, am = compare.mp_phonon_dos( 10695 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, label = OLD, **compare.style( OLD ) )
        ax.plot( 1e3 * E, ph[el] / 1e3, label = NEW, **compare.style( NEW ) )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    lbl = compare.candidate( f'Materials Project mp-10695 (total, a={am:.3f})' )
    axs[1].plot( 1e3 * Em, gm / 1e3, label = lbl, **compare.style( lbl ) )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 50 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T = np.asarray( rh_T )
    dev = compare.plot_thermo( thermo_files(), T, np.asarray( rh_cp ) / 2,
                               np.asarray( rh_S ) / 2,
                               'Robie and Hemingway 1995', 1300 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 500, 800, 1300 ) ) )

def plot_gurevich( plt ):
    # Cv of the curves against the Cp measured by Gurevich et al. (points
    # left out open), Cv/Cp-1 with the uncertainty of Cp (band), and the
    # harmonic entropy against the measured one, per mol of atoms.
    T, cp, u, sel = gurevich_cp()
    Ts, S, us = gurevich_s()
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ),
                             layout = 'constrained' )
    Tc = np.linspace( 2, 120, 300 )
    for ( lbl, f ), st in zip( thermo_files(),
                               compare.styles( [ OLD, NEW ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T[sel], 100 * ( compare.cv_file( f, T[sel] )
                                     / ( cp[sel] / 2 ) - 1 ),
                     marker = 'o', ms = 3, label = lbl, **st )
        axs[2].plot( Ts, 100 * ( compare.entropy_file( f, Ts ) / ( S / 2 )
                                 - 1 ), marker = 'o', ms = 3, label = lbl,
                     **st )
    meas = compare.measured( f'{GUR} (adiabatic calorimetry)' )
    axs[0].errorbar( T[sel], cp[sel] / 2, u[sel] / 2, fmt = 'o', ms = 3,
                     label = f'Cp, {meas}', **compare.style( meas ) )
    axs[0].plot( T[~sel], cp[~sel] / 2, 'o', ms = 3, mfc = 'none',
                 color = 'k', label = f'Cp, {GUR}, left out' )
    axs[1].fill_between( T[sel], -100 * u[sel] / cp[sel],
                         100 * u[sel] / cp[sel], color = '0.85',
                         label = f'uncertainty of {GUR} (95%)' )
    axs[2].fill_between( Ts, -100 * us / S, 100 * us / S, color = '0.85',
                         label = f'uncertainty of {GUR} (95%)' )
    axs[0].set_xlim( 0, 120 )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[2].set_ylabel( 'S / S(measured) - 1 [%]' )
    for ax in axs[1:]:
        ax.set_xlim( 0, 320 )
        ax.set_ylim( -4, 20 )
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'gurevich.svg' )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6, the same with the
    # quick fix and the proposed file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', ':', '-' ),
                                   strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, m.scatter.xsect( wl = wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Scattering cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def msd_at( f, t = 293.0 ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def numbers():
    # Per data file of thermo_files(): Cv/Cp-1 and S/S-1 against the
    # smoothed values of Gurevich et al. at the temperatures of gur_at, with
    # their relative uncertainties, the mean Cv/Cp-1 over the measured
    # points in the ranges of gur_ranges, and the change of the phonon
    # energies implied by the entropy of Robie and Hemingway (dlnE, positive
    # where the measured entropy is lower) at their temperatures.
    Tg, cpg, ug = gurevich( 2 )
    _, Sg, usg = gurevich( 3 )
    at = [ int( np.argmin( abs( Tg - t ) ) ) for t in gur_at ]
    t, cp, u, sel = gurevich_cp()
    ranges = [ sel & ( t >= lo ) & ( t < hi ) for lo, hi in gur_ranges ]
    out = {}
    for lbl, f in thermo_files():
        r = compare.cv_file( f, t ) / ( cp / 2 ) - 1
        out[lbl] = {
            'cv' : compare.cv_file( f, Tg[at] ) / ( cpg[at] / 2 ) - 1,
            's' : compare.entropy_file( f, Tg[at] ) / ( Sg[at] / 2 ) - 1,
            'raw' : [ r[x].mean() for x in ranges ],
            'dlnE' : ( compare.entropy_file( f, rh_T ) - np.asarray( rh_S )
                       / 2 ) / ( 3 * compare.R ) }
    unc = { 'cv' : ug[at] / cpg[at], 's' : usg[at] / Sg[at],
            'raw' : [ ( u / cp )[x].mean() for x in ranges ] }
    return out, unc

def cp_minus_cv():
    # Cp - Cv over the smoothed Cp of Gurevich et al., and Cv/(Cp - (Cp -
    # Cv)) - 1 of the curves, at 100, 150, 200 and 300K.
    Tg, cpg, _ = gurevich( 2 )
    at = np.array( [ 100.0, 150.0, 200.0, 300.0 ] )
    c = np.interp( at, Tg, cpg ) / 2
    ta, al = ( np.asarray( x, dtype = float ) for x in alpha_tprc )
    d = compare.cp_minus_cv( files()[2][1], at,
                             3e-6 * np.interp( at, ta, al ), bulk_cardona )
    print( 'Cp - Cv over Cp (Gurevich et al.) at', ', '.join(
        f'{t:g}K {x:.3f} J/(K mol atoms) {100 * x / y:.2f}%'
        for t, x, y in zip( at, d, c, strict = True ) ) )
    for lbl, f in thermo_files():
        r = compare.cv_file( f, at ) / ( c - d ) - 1
        print( f'{lbl}: Cv/(Cp-(Cp-Cv))-1 at', ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( at, r, strict = True ) ) )

gur_at = ( 20, 30, 50, 75, 100, 150, 200, 300 )
gur_ranges = ( ( 19, 30 ), ( 30, 60 ), ( 60, 90 ), ( 90, 150 ),
               ( 150, 320 ) )

def validation():
    n, unc = numbers()
    new, old = n[NEW], n[OLD]
    i = { t : k for k, t in enumerate( gur_at ) }
    r = { t : k for k, t in enumerate( rh_T ) }
    m = msd_at( files()[2][1] )
    cv3 = lambda d: ', '.join( pct( d['cv'][i[t]] ) # noqa: E731
                                for t in ( 20, 50, 100 ) )
    cp_comment = (
        f'{GUR} (adiabatic calorimetry, uncertainties of 95% evaluated by'
        f' NIST TRC) and Robie and Hemingway 1995 (an evaluation). The'
        f' harmonic Cv of {fn} (phonondb mp-10695) is above the measured Cp'
        f' by {cv3( new )} at 20, 50 and 100 K (uncertainties'
        f' {", ".join( pct( unc["cv"][i[t]] ) for t in ( 20, 50, 100 ) )}):'
        ' its acoustic phonons are slightly too soft (Cv can not exceed Cp,'
        ' so the excess is a lower bound of the error). The curves made with'
        ' OCLIMAX from the 2018 version of phonondb mp-10695 are softer,'
        f' {cv3( old )} above. From about'
        ' 150 K both lie below Cp by more than they differ (thermal'
        f' expansion and anharmonicity: {spct( new["cv"][i[300]] )} and'
        f' {spct( old["cv"][i[300]] )} at 300 K), so only below 150 K does'
        ' the heat capacity tell them apart. The plot ends with the'
        ' measurements, at 320 K.'
        ' The three points of Gurevich et al. below 19 K are left out: they'
        ' are 10 to 48% below the smoothed values of the publication, which'
        ' do not follow them.' )
    s_comment = (
        f'{GUR} (from 14 K) and Robie and Hemingway 1995. The harmonic'
        f' entropy of {fn} is {spct( new["s"][i[50]] )},'
        f' {spct( new["s"][i[100]] )} and {spct( new["s"][i[300]] )} from'
        f' that of {GUR} at 50, 100 and 300 K (uncertainties'
        f' {", ".join( pct( unc["s"][i[t]] ) for t in ( 50, 100, 300 ) )}),'
        ' that of the curves made with OCLIMAX from the 2018 version of'
        f' phonondb mp-10695 {spct( old["s"][i[50]] )},'
        f' {spct( old["s"][i[100]] )} and {spct( old["s"][i[300]] )}. At'
        ' higher temperatures the'
        ' phonons soften with thermal expansion: the entropy of Robie and'
        f' Hemingway implies phonon energies {pct( new["dlnE"][r[800]] )}'
        f' below those of {fn} at 800 K and'
        f' {pct( new["dlnE"][r[1300]] )} at 1300 K.' )
    vdos_reason = (
        'No measured phonon spectrum of ZnS is shown: that of Vagelatos,'
        ' Wehe and King 1974 (inelastic neutron scattering) is not among the'
        f' data used. The mean squared displacements at 293 K are'
        f' {m["Zn"]:.4f} (Zn) and {m["S"]:.4f} Aa^2 (S), with no measured'
        ' values among the data used.' )
    return f"""\
# Validation of {fn} against the heat capacity and entropy
# of Gurevich et al. 2016 and Robie and Hemingway 1995.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 320

[[plot.data]]
literature = "gurevich2016_zns"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_zns"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1300

[[plot.data]]
literature = "gurevich2016_zns_entropy"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_zns_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( vdos_reason )}
"""

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, the data of Gurevich et al. 2016 and of Robie and
    # Hemingway 1995.
    compare.export_validation( fn, validation() )
    ref = { 'authors' : [ 'V.M.Gurevich', 'V.O.Osadchii', 'V.B.Polyakov',
                          'K.S.Gavrichev', 'E.G.Osadchii' ], 'title' :
            'Heat capacity and thermodynamic functions of sphalerite:'
            ' Implication to sulfide solid-state galvanic cell measurements',
            'publication' : 'Thermochimica Acta 641 (2016) 14-23',
            'year' : 2016, 'doi' : '10.1016/j.tca.2016.08.006' }
    src = ( ' of sphalerite (cubic ZnS, 99.99%) per mol of ZnS, measured by'
            ' vacuum adiabatic calorimetry, from the ThermoML file of the'
            ' publication in the ThermoML archive of NIST TRC'
            ' (https://trc.nist.gov/ThermoML/10.1016/j.tca.2016.08.006.json),'
            ' with the expanded uncertainties (95%) evaluated there.' )
    T, cp, u, sel = gurevich_cp()
    compare.export_literature(
        'gurevich2016_zns', ref, 'Heat capacity Cp' + src + ' The measured'
        f' points (data set 1) from {T[sel][0]:g} to {T[sel][-1]:g} K. The'
        f' three points below {gur_tmin_cp:g} K (13.23, 16.01 and 17.97 K)'
        ' are left out: they are 48, 27 and 10% below the smoothed values of'
        ' the publication (data set 2), which do not follow them.',
        'heat_capacity', [ { 'temperatures_K' : T[sel],
                             'cp_J_per_K_mol' : cp[sel],
                             'cp_err_J_per_K_mol' : u[sel] } ],
        stated_at = 'https://www.nist.gov/open/license' )
    Ts, S, us = gurevich_s()
    compare.export_literature(
        'gurevich2016_zns_entropy', ref, 'Entropy' + src + ' The smoothed'
        f' values (data set 3) from {Ts[0]:g} K, in the measured range'
        ' (13 to 313 K), with the extrapolation of the publication below'
        ' 13 K.', 'entropy', [ { 'temperatures_K' : Ts,
                                 's_J_per_K_mol' : S,
                                 's_err_J_per_K_mol' : us } ],
        stated_at = 'https://www.nist.gov/open/license' )
    ref = { 'authors' : [ 'R.A.Robie', 'B.S.Hemingway' ], 'title' :
            'Thermodynamic properties of minerals and related substances at'
            ' 298.15 K and 1 bar (10^5 pascals) pressure and at higher'
            ' temperatures', 'publication' : 'U.S. Geological Survey'
            ' Bulletin 2131 (1995)', 'year' : 1995, 'doi' : '10.3133/b2131' }
    origin = ( ' of sphalerite (cubic ZnS) per mol of ZnS, from 298.15 to'
               ' 1300 K, from the table of sphalerite on p. 170 of the'
               ' publication (cubic crystals to 1300 K). An evaluation of'
               ' calorimetric data, so shown as calculated.' )
    compare.export_literature(
        'robie1995_zns', ref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : list( rh_T ),
            'cp_J_per_K_mol' : list( rh_cp ) } ], calculated = True )
    compare.export_literature(
        'robie1995_zns_entropy', ref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : list( rh_T ),
            's_J_per_K_mol' : list( rh_S ) } ], calculated = True )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            m = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                           for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {m}' )
    Em, gm, _ = compare.mp_phonon_dos( 10695 )
    print( f'mp-10695 (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
    for el in elements:
        for lbl, f in thermo_files():
            e, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( e * g, e ):.2f} meV' )
    n, unc = numbers()
    for lbl, f in thermo_files():
        d = n[lbl]
        print( f'{lbl}, against {GUR} (smoothed):' )
        for k, t in enumerate( gur_at ):
            print( f'  {t:g} K: Cv/Cp-1 {spct( d["cv"][k] )} (uncertainty'
                   f' {pct( unc["cv"][k] )}), S/S-1 {spct( d["s"][k] )}'
                   f' ({pct( unc["s"][k] )})' )
        print( '  mean Cv/Cp-1 over the measured points: ' + ', '.join(
            f'{lo}-{hi} K {spct( x )} ({pct( e )})' for ( lo, hi ), x, e
            in zip( gur_ranges, d['raw'], unc['raw'], strict = True ) ) )
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms) (Robie and'
               ' Hemingway 29.35)' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo()
    plot_gurevich( plt )
    cp_minus_cv()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
