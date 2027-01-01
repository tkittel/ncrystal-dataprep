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



# Plots for the README: Bragg cross sections of the structures compared and
# with and without uij, VDOS curves (of NCrystal 4.4.6, of phonondb, from
# the force constants of the Materials Project, and the total DOS of the
# Materials Project), msd against the measured displacements (at room
# temperature, and from 295 to 1255 K with their slopes), heat capacity and
# entropy against those of Komada et al. 1995 and of Schliesser et al.
# 2017, and total cross sections of the file of NCrystal 4.4.6, that of
# results/, the proposed one and the candidate of the Materials Project.
# Also a check of the uij orientation with independent structure factors,
# the acoustic branches and low energy part of the candidates, and the
# files for ncrystal-datalib (for the proposed file): validation plots,
# the measured displacements and heat capacities.

import csv
import json

import NCrystal as NC
import numpy as np
from phonons import a
from produce import fn, fn_mp, fn_oclimax, site_list

from ncdataprep import compare, matutils, plots, review

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
PROP = compare.proposed( 'phonondb mp-23145 (PBEsol, phonopy)' )
MPFC = compare.candidate( 'Materials Project mp-23145 (pheasy, force'
                          ' constants, phonopy)' )

mpid = 23145
uuid = 'c191b6f9-8353-48db-9ec5-ba9d31d89159'
elements = ( 'Na', 'Al', 'Si', 'O', 'Cl' )
fractions = { 'Na' : 4 / 23, 'Al' : 3 / 23, 'Si' : 3 / 23, 'O' : 12 / 23,
              'Cl' : 1 / 23 }
# Isotropic displacements (Uiso or Ueq) of the refinements (CIF files in
# input/), with their temperatures (K): Antao et al. 2008 (synchrotron
# powder, room temperature, not stated in the CIF file, taken as 293K) and
# Hassan et al. 2004 (synchrotron powder, 301 and 543K).
refinements = { 'cod_9013320.cif' : 293.0, 'cod_9003318.cif' : 301.15,
                'cod_9003323.cif' : 543.15 }

def cif_uiso( name ):
    # {element: Uiso or Ueq (Aa^2)} of a CIF file in input/, as given.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( '_atom_site_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_' ) )
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        r = dict( zip( cols, lines[i].split(), strict = True ) )
        out[r['label']] = float( r['U_iso_or_equiv'] )
        i += 1
    return out

def hassan():
    # {element: ([temperatures], [Uiso], [esd])} of Hassan et al. 2004
    # (Table 2, 301 to 1255 K, without the single crystal row at 20 C),
    # without O (its Uiso at 301K is below the zero-point motion of the
    # curves), and without Al and Si (U(Al) = U(Si) imposed).
    out = {}
    for r in csv_rows( 'hassan2004_table2.csv' ):
        if 'SC' in r['T_degC']:
            continue
        for e in ( 'Na', 'Cl' ):
            k = f'U_{e}_x100_A2'
            t, v, ev = out.setdefault( e, ( [], [], [] ) )
            t.append( float( r['T_degC'] ) + 273.15 )
            v.append( 1e-2 * float( r[k] ) )
            # esd in units of the last printed digit
            ev.append( 1e-2 * float( r[f'esd_{k}'] )
                       * 10.0**-len( r[k].split( '.' )[1] ) )
    return out

measured = { 'COD 9013320' : cif_uiso( 'cod_9013320.cif' ),
             'COD 9003318' : cif_uiso( 'cod_9003318.cif' ) }

def csv_rows( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    return list( csv.DictReader( lines ) )

# Temperatures (K) of McMullan et al. 1996, those of crystal S1, and the
# values left out of the comparisons: U11(Cl) at 700 K (690(5) in Table 3,
# 0.0590(10) in Table 7(a)) and Na at 1200 K (principal values of Table 3
# and Table 7(a) differ).
MC_T = ( 295, 500, 600, 700, 900, 1200 )
MC_S1 = ( 295, 500, 600, 700 )
MC_DOUBTFUL = { ( 'Cl', 700 ), ( 'Na', 1200 ) }

def mcmullan_all():
    # {T: {element: (Ueq, esd)}} (Aa^2) of McMullan et al. 1996 (neutron,
    # Table 3) at all temperatures, from U11, U22 and U33 (the others fixed
    # by the site symmetry: Na and Cl U22 = U33 = U11, Si and Al U33 = U22).
    rows = { r['parameter'] : r for r in csv_rows(
        'mcmullan1996_table3_uij.csv' ) }
    diag = { 'O' : ( 'U11(O)', 'U22(O)', 'U33(O)' ),
             'Na' : ( 'U11(Na)', ) * 3, 'Cl' : ( 'U11(Cl)', ) * 3,
             'Si' : ( 'U11(Si)', 'U22(Si)=U33', 'U22(Si)=U33' ),
             'Al' : ( 'U11(Al)', 'U22(Al)=U33', 'U22(Al)=U33' ) }
    return { t : { e : ( 1e-4 * sum( float( rows[k][f'{t}K'] )
                                     for k in ks ) / 3,
                         1e-4 * sum( float( rows[k][f'esd_{t}K'] )
                                     for k in ks ) / 3 )
                   for e, ks in diag.items() } for t in MC_T }

def mcmullan():
    # {element: (Ueq, esd)} (Aa^2) at 295 K of McMullan et al. 1996.
    return mcmullan_all()[295]

def mcmullan_series( keep_doubtful = False ):
    # {element: ([T], [Ueq], [esd])} of McMullan et al. 1996, without the
    # values of MC_DOUBTFUL unless keep_doubtful.
    d = mcmullan_all()
    out = {}
    for e in elements:
        ts = [ t for t in MC_T if keep_doubtful
               or ( e, t ) not in MC_DOUBTFUL ]
        out[e] = ( ts, [ d[t][e][0] for t in ts ],
                   [ d[t][e][1] for t in ts ] )
    return out

def mcmullan_7a_ueq():
    # {T: {element: Ueq}} from the principal values of Table 7(a): Al and Si
    # (U1 + 2 U3)/3, Na (2 U1 + U3)/3, O the mean of three, Cl U1.
    rows = { r['parameter'] : r for r in csv_rows(
        'mcmullan1996_table7a.csv' ) }
    def u( k, t ):
        return float( rows[k][f'{t}K'] )
    return { t : { 'Al' : ( u( 'U1(Al)', t ) + 2 * u( 'U3(Al)', t ) ) / 3,
                   'Si' : ( u( 'U1(Si)', t ) + 2 * u( 'U3(Si)', t ) ) / 3,
                   'O' : sum( u( f'U{i}(O)', t ) for i in ( 1, 2, 3 ) ) / 3,
                   'Na' : ( 2 * u( 'U1(Na)', t ) + u( 'U3(Na)', t ) ) / 3,
                   'Cl' : u( 'U1(Cl)', t ) } for t in MC_T }

def mcmullan_7b_slopes():
    # Slopes of Ueq (Aa^2/K) from the fits of Table 7(b) (all six
    # temperatures) of the principal values, for Al, Si and O. The fits of
    # U3(Na) and U1(Cl) are not used (their A reproduce the printed
    # residuals only with a minus sign), so Na and Cl have none.
    b = { r['parameter'] : 1e-5 * float( r['B_x1e5'] ) for r in csv_rows(
        'mcmullan1996_table7b.csv' )[:8] }
    return { 'Al' : ( b['U1(Al)'] + 2 * b['U3(Al)'] ) / 3,
             'Si' : ( b['U1(Si)'] + 2 * b['U3(Si)'] ) / 3,
             'O' : ( b['U1(O)'] + b['U2(O)'] + b['U3(O)'] ) / 3 }

def hassan1984():
    # Ueq (Aa^2) of Hassan and Grundy 1984 (X-ray, room temperature).
    return { r['atom'] : 1e-4 * float( r['Ueq (A^2 x 10^4)'] )
             for r in csv_rows( 'hassan1984_table1.csv' ) }

# Heat capacity of Komada et al. 1995 (natural, anhydrous sodalite, M =
# 970.67 g/mol for 46 atoms): measured points (Table 1, adiabatic, 15.83 to
# 344.85 K) without those from 225 to 265 K, where the melting of the
# fluid inclusions adds to them, and the smoothed functions of Table 5
# (inclusions subtracted, from 15 K, the values at 5 and 10 K being
# extrapolated).
KOMADA = compare.measured( 'Komada et al. 1995 (anhydrous sample)' )
KOMADA_M = 970.67
ANOMALY = ( 225, 265 )

def komada_points():
    # T and Cp per mol of the sample formula (Table 1), the anomaly left
    # out, sorted by temperature.
    r = [ ( float( x['T/K'] ), float( x['cp/(J K^-1 g^-1)'] ) * KOMADA_M )
          for x in csv_rows( 'komada1995_table1.csv' ) ]
    r = sorted( v for v in r if not ANOMALY[0] <= v[0] <= ANOMALY[1] )
    return np.array( [ v[0] for v in r ] ), np.array( [ v[1] for v in r ] )

def komada_smoothed():
    # T, Cp and S per mol of the sample formula (Table 5), from 15 K.
    R = 8.31451
    r = [ x for x in csv_rows( 'komada1995_table5.csv' )
          if float( x['T/K'] ) >= 15 ]
    return ( np.array( [ float( x['T/K'] ) for x in r ] ),
             R * np.array( [ float( x['Cp,m/R'] ) for x in r ] ),
             R * np.array( [ float( x['S/R'] ) for x in r ] ) )

def komada_numbers():
    # {label: (Cv/Cp-1 at the points of Table 1, Cv/Cp-1 and S/S-1 at the
    # temperatures of Table 5)} of the curves, per atom.
    T1, c1 = komada_points()
    T5, c5, s5 = komada_smoothed()
    return T1, T5, { lbl : ( cv( T1 ) * NATOMS / c1 - 1,
                             cv( T5 ) * NATOMS / c5 - 1,
                             s( T5 ) * NATOMS / s5 - 1 )
                     for lbl, cv, s in thermo_curves() }

KOMADA_RANGES = ( ( 15, 30 ), ( 30, 60 ), ( 60, 120 ), ( 120, 225 ),
                  ( 265, 345 ) )

def komada_ranges( T1, d ):
    # Mean, lowest and highest Cv/Cp-1 at the points of Table 1 by range.
    out = []
    for lo, hi in KOMADA_RANGES:
        m = ( lo <= T1 ) & ( hi > T1 )
        out.append( ( lo, hi, d[m].mean(), d[m].min(), d[m].max() ) )
    return out

def plot_komada():
    plt = plots.plt()
    T1, c1 = komada_points()
    T5, c5, _ = komada_smoothed()
    _, _, dev = komada_numbers()
    Tc = np.geomspace( 10, 1000, 150 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ), sharex = True,
                             layout = 'constrained' )
    curves = thermo_curves()
    for ( lbl, cv, _ ), st in zip( curves, compare.styles(
            [ c[0] for c in curves ] ), strict = True ):
        axs[0].plot( Tc, cv( Tc ), label = f'Cv, {lbl}', **st )
        axs[1].plot( T1, 100 * dev[lbl][0], marker = 'o', ms = 2, **st )
        axs[1].plot( T5[T5 > 345], 100 * dev[lbl][1][T5 > 345], ls = ':',
                     marker = 's', ms = 2,
                     **{ k : v for k, v in st.items() if k != 'ls' } )
        axs[2].plot( T5, 100 * dev[lbl][2], marker = 'o', ms = 2, **st )
    axs[0].plot( T1, c1 / NATOMS, 'ko', ms = 2.5, mfc = 'none',
                 label = f'Cp, {KOMADA}, Table 1' )
    axs[0].plot( T5[T5 > 345], c5[T5 > 345] / NATOMS, 'ks', ms = 2.5,
                 mfc = 'none', label = 'Cp, Komada et al. 1995, Table 5' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_title( 'Sodalite, measured values per atom (46 atoms per'
                      ' formula), points from 225 to 265 K left out',
                      fontsize = 9 )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].set_ylabel( 'Cv / Cp(measured) - 1 [%]' )
    axs[1].set_ylim( -15, 40 )
    axs[2].set_ylabel( 'S / S(measured) - 1 [%]' )
    axs[2].set_ylim( -30, 40 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 10, 1000 )
    plots.save( fig, 'heatcapacity_komada.svg' )
    print( f'Komada et al. 1995: {len( T1 )} points of Table 1 used (those'
           f' from {ANOMALY[0]} to {ANOMALY[1]} K left out)' )
    for lbl, ( d1, d5, ds ) in dev.items():
        print( f'{lbl} against Komada et al.: Cv/Cp-1 (Table 1) ' + ', '.join(
            f'{lo}-{hi}K mean {100 * m:+.1f}% ({100 * a:+.1f} to'
            f' {100 * b:+.1f}%)' for lo, hi, m, a, b in komada_ranges(
                T1, d1 ) ) )
        print( '  Cv/Cp-1 (Table 5) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T5, d5, strict = True )
            if t in ( 15, 20, 30, 50, 100, 200, 298.15, 500, 1000 ) ) )
        print( '  S/S-1 (Table 5) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T5, ds, strict = True )
            if t in ( 15, 20, 30, 50, 100, 200, 298.15, 1000 ) ) )
    low = T5 <= 30
    print( 'Debye temperatures from Cv at ' + ', '.join(
        f'{t:g}' for t in T5[low] ) + ' K: Komada et al. ' + ', '.join(
            f'{v:.0f}' for v in compare.debye_from_cv(
                T5[low], c5[low] / NATOMS ) ) + ' K; ' + '; '.join(
            f'{lbl} ' + ', '.join( f'{v:.0f}' for v in compare.debye_from_cv(
                T5[low], cv( T5[low] ) ) ) for lbl, cv, _ in thermo_curves() ) )
    T6, cp6, _ = measured_cp()
    sel = ( T6 > 15 ) & ( T6 < 300 ) & ( ( T6 < 180 ) | ( T6 > 290 ) )
    r = cp6[sel] / np.interp( T6[sel], T5, c5 )
    print( 'Schliesser et al. 2017 (hydrous sample) against Komada et al.'
           ' (Table 5), per formula Na8Al6Si6O24Cl2:'
           f' {100 * ( r.min() - 1 ):+.0f} to {100 * ( r.max() - 1 ):+.0f}%'
           ' from 15 to 300 K' )

# Heat capacity and entropy of Schliesser et al. 2017 (input/, from its
# Tables 6 and 13), per mol of Na8.04Al6.06Si5.94O24Cl1.92.7.33H2O (the
# water included), compared per mol of atoms of sodalite: divided by the 46
# atoms of Na8Al6Si6O24Cl2 (two formula units of the file), the water not
# counted. The water only adds to the measured values, so they are upper
# bounds of those of anhydrous sodalite: a harmonic Cv above them is wrong.
NATOMS = 46
SCHLIESSER = compare.measured( 'Schliesser et al. 2017 (hydrous sample)' )

def schliesser( table ):
    # Columns of a table of Schliesser et al. 2017 in input/ ({name: array}).
    lines = [ x for x in ( matutils.subdir( 'input' )
                           / f'schliesser2017_table{table}_cl_sodalite.csv'
                           ).read_text().splitlines()
              if not x.startswith( '#' ) ]
    rows = np.array( [ [ float( v ) for v in x.split( ',' ) ]
                       for x in lines[1:] ] )
    return dict( zip( lines[0].split( ',' ), rows.T, strict = True ) )

def measured_cp():
    # Measured Cp (Table 6, runs 1 and 2) sorted by temperature: T, Cp per
    # mol of the formula of the publication, and its expanded uncertainty.
    d = schliesser( 6 )
    i = np.argsort( d['T_K'] )
    T, cp = d['T_K'][i], d['Cp_J_per_K_mol'][i]
    return T, cp, np.where( T < 10, 0.02, 0.01 ) * cp

def thermo_curves():
    # (label, Cv(T), S(T)) per mol of atoms of the VDOS candidates.
    return [ ( lbl, lambda T, f = f: compare.cv_file( f, T ),
               lambda T, f = f: compare.entropy_file( f, T ) )
             for lbl, f in vdos_files() ]

def mp_total_cv( T ):
    # Cv per mol of atoms of the total phonon DOS of the Materials Project
    # (its own, not from the force constants).
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    return np.array( [ compare.cv( Em, gm, t ) for t in T ] )

def above( T, ratio, tmax = 60 ):
    # Range of temperatures (up to tmax) where a Cv/Cp-1 exceeds the
    # uncertainty of the measurement, and its largest value there: (tlo,
    # thi, max, T of max), or None.
    sel = ( tmax >= T ) & ( ratio > np.where( T < 10, 0.02, 0.01 ) )
    if not sel.any():
        return None
    i = np.argmax( np.where( sel, ratio, -np.inf ) )
    return T[sel].min(), T[sel].max(), ratio[i], T[i]

def thermo_numbers():
    # Cv/Cp-1 at the measured points (Table 6), and S/S(measured)-1 and
    # Cv/Cp(smoothed)-1 at those of Table 13, per curve: {label: (dcp, ds,
    # dcp13)}, with T6 and T13.
    T6, cp6, _ = measured_cp()
    t13 = schliesser( 13 )
    T13, S13 = t13['T_K'], t13['S_J_per_K_mol']
    out = { lbl : ( cv( T6 ) * NATOMS / cp6 - 1,
                    s( T13 ) * NATOMS / S13 - 1,
                    cv( T13 ) * NATOMS / t13['Cp_J_per_K_mol'] - 1 )
            for lbl, cv, s in thermo_curves() }
    return T6, T13, out

def plot_heatcapacity():
    plt = plots.plt()
    _, cp6, _ = measured_cp()
    T6, T13, dev = thermo_numbers()
    t13 = schliesser( 13 )
    Tc = np.geomspace( 1.5, 310, 150 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ), sharex = True,
                             layout = 'constrained' )
    curves = thermo_curves()
    for ( lbl, cv, _ ), st in zip( curves, compare.styles(
            [ c[0] for c in curves ] ), strict = True ):
        axs[0].plot( Tc, cv( Tc ), label = f'Cv, {lbl}', **st )
        axs[1].plot( T6, 100 * dev[lbl][0], marker = 'o', ms = 2, **st )
        axs[2].plot( T13, 100 * dev[lbl][1], marker = 'o', ms = 2, **st )
    axs[0].plot( T6, cp6 / NATOMS, 'ko', ms = 2.5, mfc = 'none',
                 label = f'Cp, {SCHLIESSER}' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_title( 'Sodalite, measured values per atom of'
                      ' Na8Al6Si6O24Cl2 (water not counted)', fontsize = 9 )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].set_ylabel( 'Cv / Cp(measured) - 1 [%]' )
    axs[1].set_ylim( -90, 100 )
    axs[2].set_ylabel( 'S / S(measured) - 1 [%]' )
    axs[2].set_ylim( -100, 60 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 1.5, 310 )
    plots.save( fig, 'heatcapacity.svg' )
    print( 'Schliesser et al. 2017, S(298.15K) '
           f'{t13["S_J_per_K_mol"][np.isclose( T13, 298.15 )][0]} J/(K mol)' )
    for lbl, ( dc, ds, _ ) in dev.items():
        a = above( T6, dc )
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T6, dc, strict = True )
            if t in ( 1.9248, 4.0263, 8.1859, 9.6652, 14.728, 20.267,
                      31.011, 99.873, 302.77 ) )
               + ( f'; above the measured Cp from {a[0]:g} to {a[1]:g} K,'
                   f' by up to {100 * a[2]:.1f}% at {a[3]:g} K' if a else
                   '; nowhere above the measured Cp' ) )
        print( f'{lbl}: S/S-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T13, ds, strict = True )
            if t in ( 5, 10, 20, 40, 60, 100, 200, 298.15 ) ) )
    _, cp6, _ = measured_cp()
    dm = mp_total_cv( T6 ) * NATOMS / cp6 - 1
    a = above( T6, dm )
    print( f'Total DOS of the Materials Project mp-{mpid}: Cv/Cp-1 '
           + ', '.join( f'{t:g}K {100 * x:+.1f}%' for t, x in zip(
               T6, dm, strict = True ) if t in ( 1.9248, 4.0263, 9.6652,
                                                 20.267, 99.873 ) )
           + ( f'; above the measured Cp from {a[0]:g} to {a[1]:g} K' if a
               else '; nowhere above the measured Cp' ) )

def files():
    # The file of NCrystal 4.4.6, that of results/ (representative sites, uij,
    # VDOS curves of NCrystal 4.4.6), the proposed one (VDOS curves of
    # phonondb) and the candidate with the VDOS curves from the force
    # constants of the Materials Project.
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'results/ (uij, VDOS of NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (uij, VDOS of phonondb)',
               matutils.subdir( 'output' ) / fn ),
             ( 'alternative (uij, VDOS of the Materials Project)',
               matutils.subdir( 'output' ) / fn_mp ) )

def vdos_files():
    # The VDOS candidates, with the structure and uij of results/.
    f = files()
    return ( ( OLD, f[1][1] ), ( PROP, f[2][1] ), ( MPFC, f[3][1] ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( name = 'vdos_phonondb.txt' ):
    f = matutils.subdir( 'output' ) / name
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb( name = 'phonons.json' ):
    return json.loads( ( matutils.subdir( 'output' ) / name ).read_text() )

def without_uij():
    res = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 218 )
    c.set_atomsites( site_list( uij_of = () ) )
    c.transfer_dyninfo_objects( res, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    res = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, res.info ) # noqa: E731
    structs = [ ( 'results/ (uij of phonondb)', res, '-' ),
                ( 'NCrystal 4.4.6 (no uij)', load( inp / fn, ';comp=bragg' ),
                  '--' ),
                ( 'COD 9013320 (Antao et al. 2008)',
                  cif( 'cod_9013320.cif' ), ':' ),
                ( 'COD 2101556 (McMullan et al. 1996, neutron)',
                  cif( 'cod_2101556.cif' ), '--' ),
                ( 'COD 1000028 (Hassan and Grundy 1984)',
                  cif( 'cod_1000028.cif' ), '--' ),
                ( 'COD 9003318 (Hassan et al. 2004, 301K)',
                  cif( 'cod_9003318.cif' ), '--' ),
                ( 'COD 9003323 (Hassan et al. 2004, 543K)',
                  cif( 'cod_9003323.cif' ), '-.' ),
                ( 'COD 1011185 (Pauling 1930)', cif( 'cod_1011185.cif' ),
                  '-.' ),
                ( 'mp-23145 (DFT)', cif( 'mp-23145.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[2][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != 2:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to COD '
                   f'9013320 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Sodalite at 293.15 K, structures compared '
                      '(dynamics of results/)' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 9013320 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    res = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = res.scatter.xsect( wl = wl )
    xs = without_uij().scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'results/ (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'Sodalite at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to results/ [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to results/'
           f' {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )

def check_uij():
    # Structure factors of the file in results/ against an independent sum
    # over the listed sites and uij (operations of P-43n of spglib, hall
    # number 514), also with the off-diagonal uij of O negated (to show that
    # the check is sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, tuple( p[:3] ), p[3] if len( p ) > 3 else [ 1, 1, 1, 0, 0, 0 ] )
          for el, *p in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 514, dcutoff = 0.6 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.6Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    E2, mp = read_curves( 'vdos_mp.txt' )
    f = matutils.subdir( 'input' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    Em, gm, am = compare.mp_phonon_dos( mpid )
    alt = compare.candidate( f'Materials Project mp-{mpid} (pheasy, '
                             f'a={am:.4f}Aa, its total DOS)' )
    so, sp, sm, sa = compare.styles( [ OLD, PROP, MPFC, alt ] )
    tot_file, tot_ph, tot_mp = 0.0, 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, label = OLD, **so )
        ax.plot( 1e3 * E, ph[e] / 1e3, label = PROP, **sp )
        ax.plot( 1e3 * E2, mp[e] / 1e3, label = MPFC, **sm )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        tot_mp = tot_mp + fractions[e] * mp[e]
        ax.set_title( e, loc = 'left' )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, label = OLD, **so )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, label = PROP, **sp )
    axs[-1].plot( 1e3 * E2, tot_mp / 1e3, label = MPFC, **sm )
    axs[-1].plot( 1e3 * Em, gm / 1e3, label = alt, **sa )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[-1].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 140 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd():
    ph = phonondb()['elements']
    mc = { e : v[0] for e, v in mcmullan().items() }
    review.plot_msd(
        vdos_files(), elements,
        [ ( compare.measured( 'McMullan et al. 1996 (neutron, Ueq)' ), 295.0,
            mc ),
          ( compare.measured( 'Hassan and Grundy 1984 (X-ray, Ueq)' ), 293.0,
            hassan1984() ),
          ( compare.measured( 'Antao et al. 2008, COD 9013320 (Ueq)' ),
            refinements['cod_9013320.cif'], measured['COD 9013320'] ),
          ( compare.measured( 'Hassan et al. 2004, COD 9003318 (Uiso)' ),
            refinements['cod_9003318.cif'], measured['COD 9003318'] ) ],
        [ ( 'phonondb (phonopy)', 293,
            { e : v['msd'] for e, v in ph.items() } ),
          ( 'Materials Project force constants (phonopy)', 293,
            { e : v['msd'] for e, v in
              phonondb( 'phonons_mp.json' )['elements'].items() } ) ],
        tmin = 10, tmax = 1500 )

def print_msd():
    # msd of the curves against the measured Ueq at room temperature.
    sets = ( ( 'McMullan et al. 1996', 295.0,
               { e : v[0] for e, v in mcmullan().items() } ),
             ( 'Hassan and Grundy 1984', 293.0, hassan1984() ),
             ( 'Antao et al. 2008', 293.0, cif_uiso( 'cod_9013320.cif' ) ) )
    for lbl, f in vdos_files():
        for name, t, u in sets:
            m = msd_at( f, t )
            print( f'{lbl}, msd at {t:g} K against {name}: ' + ', '.join(
                f'{e} {m[e]:.5f} ({rel( m[e], u[e] )})' for e in elements ) )
    print( 'McMullan et al. 1996, Ueq at 295 K: ' + ', '.join(
        f'{e} {v:.4f}({1e4 * ev:.0f})' for e, ( v, ev ) in
        mcmullan().items() ) )

def fit_line( T, U ):
    # Least-squares line U = A + B T: B, A and the standard error of B.
    # (nan with 3 points or fewer).
    T, U = np.asarray( T, dtype = float ), np.asarray( U, dtype = float )
    if len( T ) <= 3:
        b, a = np.polyfit( T, U, 1 )
        return b, a, float( 'nan' )
    ( b, a ), cov = np.polyfit( T, U, 1, cov = True )
    return b, a, float( np.sqrt( cov[0, 0] ) )

HASSAN_TMAX = 700.0

def slope_numbers():
    # Rise of the msd with temperature: slopes of the measured Ueq of
    # McMullan et al. 1996 from 295 to 700 K (crystal S1, without the
    # doubtful values), of the Uiso of Na and Cl of Hassan et al. 2004 up
    # to HASSAN_TMAX, from Table 7(b) (Al, Si, O, all temperatures), and of
    # the msd of the curves at the same temperatures, and the ratio of the
    # measured Ueq of McMullan et al. to the msd of the curves at each
    # temperature.
    mc = mcmullan_series( keep_doubtful = True )
    h = hassan()
    b7 = mcmullan_7b_slopes()
    out = {}
    for e in elements:
        t, u, _ = mc[e]
        s1 = [ k for k, x in enumerate( t ) if x in MC_S1
               and ( e, x ) not in MC_DOUBTFUL ]
        d = { 'mc' : fit_line( [ t[k] for k in s1 ], [ u[k] for k in s1 ] ),
              'mc_T' : [ t[k] for k in s1 ], 'b7' : b7.get( e ),
              'curves' : {}, 'ratio' : {} }
        if e in h:
            th, uh, _ = h[e]
            sel = [ k for k, x in enumerate( th ) if x <= HASSAN_TMAX ]
            d['h'] = fit_line( [ th[k] for k in sel ], [ uh[k] for k in sel ] )
            d['h_T'] = [ th[k] for k in sel ]
        for lbl, f in vdos_files():
            m = { x : msd_at( f, x )[e] for x in t }
            c = { 'mc' : fit_line( d['mc_T'], [ m[x] for x in d['mc_T'] ] ) }
            if 'h' in d:
                c['h'] = fit_line( d['h_T'], [ msd_at( f, x )[e]
                                               for x in d['h_T'] ] )
            d['curves'][lbl] = c
            d['ratio'][lbl] = [ ( x, v / m[x], ( e, x ) in MC_DOUBTFUL )
                                for x, v in zip( t, u, strict = True ) ]
        out[e] = d
    return out

def print_slopes():
    n = slope_numbers()
    ueq3, ueq7 = mcmullan_all(), mcmullan_7a_ueq()
    def pair( t, e ):
        return f'{e} {ueq3[t][e][0]:.4f}/{ueq7[t][e]:.4f}'
    print( 'McMullan et al. 1996, Ueq of Table 3 against Table 7(a): '
           + '; '.join( f'{t} K ' + ', '.join( pair( t, e )
                                               for e in elements )
                        for t in MC_T ) )
    for e, d in n.items():
        b, a, eb = d['mc']
        line = ( f'{e}: slope of Ueq, McMullan et al. 1996 at'
                 f' {d["mc_T"]} K: {1e5 * b:.2f}({1e5 * eb:.2f})e-5 Aa^2/K,'
                 f' intercept {a:.4f} Aa^2' )
        if d['b7'] is not None:
            line += f', from Table 7(b) (all T) {1e5 * d["b7"]:.2f}e-5'
        if 'h' in d:
            line += ( f'; Hassan et al. 2004 at {d["h_T"][0]:.0f} to'
                      f' {d["h_T"][-1]:.0f} K: {1e5 * d["h"][0]:.2f}'
                      f'({1e5 * d["h"][2]:.2f})e-5, intercept'
                      f' {d["h"][1]:.4f}' )
        print( line )
        for lbl, c in d['curves'].items():
            print( f'  {lbl}: slope {1e5 * c["mc"][0]:.2f}e-5 (measured/'
                   f'curve {b / c["mc"][0]:.2f}), intercept {c["mc"][1]:.4f}'
                   + ( f'; at the temperatures of Hassan et al.'
                       f' {1e5 * c["h"][0]:.2f}e-5 (measured/curve'
                       f' {d["h"][0] / c["h"][0]:.2f})' if 'h' in c else '' )
                   + '; Ueq/msd at ' + ', '.join(
                       f'{x} K {r:.2f}' + ( ' (doubtful)' if q else '' )
                       for x, r, q in d['ratio'][lbl] ) )

def plot_msd_temperature():
    # msd of the curves from 5 to 1300 K against the Ueq of McMullan et al.
    # 1996 (295 to 1200 K, doubtful values open grey) and the Uiso of Na
    # and Cl of Hassan et al. 2004 (301 to 1255 K).
    plt = plots.plt()
    T = np.linspace( 5, 1300, 60 )
    fig, axs = plt.subplots( 2, 3, figsize = ( 6.4, 5.2 ),
                             layout = 'constrained' )
    axs = axs.ravel()
    mc = mcmullan_series( keep_doubtful = True )
    h = hassan()
    files_ = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in files_ ]
    mmc = compare.measured( 'McMullan et al. 1996 (neutron, Ueq)' )
    mh = compare.measured( 'Hassan et al. 2004 (X-ray powder, Uiso)' )
    for ax, e in zip( axs, elements, strict = False ):
        for ( lbl, _ ), m, st in zip( files_, msd, compare.styles(
                [ lb_ for lb_, _ in files_ ] ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        t, u, eu = mc[e]
        ok = [ ( e, x ) not in MC_DOUBTFUL for x in t ]
        ax.errorbar( [ x for x, k in zip( t, ok, strict = True ) if k ],
                     [ x for x, k in zip( u, ok, strict = True ) if k ],
                     [ x for x, k in zip( eu, ok, strict = True ) if k ],
                     fmt = 'o', ms = 4, mfc = 'none', color = 'k',
                     label = mmc )
        bad = [ k for k, x in enumerate( ok ) if not x ]
        if bad:
            ax.plot( [ t[k] for k in bad ], [ u[k] for k in bad ], 'o',
                     ms = 4, mfc = 'none', color = '0.6',
                     label = 'McMullan et al. 1996, doubtful (see README)' )
        if e in h:
            ax.errorbar( h[e][0], h[e][1], h[e][2], fmt = 'd', ms = 3.5,
                         mfc = 'none', color = 'k', label = mh )
        ax.set_title( e, loc = 'left' )
        ax.set_xlim( 0, 1300 )
        ax.set_ylim( 0, None )
        ax.set_xlabel( 'Temperature [K]' )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[3].set_ylabel( 'msd [Aa^2]' )
    hs, ls = [], []
    for ax in axs[:5]:
        for hh, ll in zip( *ax.get_legend_handles_labels(), strict = True ):
            if ll not in ls:
                hs.append( hh )
                ls.append( ll )
    axs[5].axis( 'off' )
    axs[5].legend( hs, ls, loc = 'center', frameon = False, fontsize = 6 )
    plots.save( fig, 'msd_temperature.svg' )

def plot_xs():
    # Total cross sections of the file of NCrystal 4.4.6, that of results/,
    # the proposed one and the candidate of the Materials Project, at 293.15
    # and 77 K.
    review.plot_xs( [ ( lbl, f, ls ) for ( lbl, f ), ls in zip(
        files(), ( '-', '--', ':', '-.' ), strict = True ) ], ( 293.15, 77 ) )

def print_xs():
    # Changes of the cross sections at 293.15 K against results/ (same
    # structure and uij, VDOS curves of NCrystal 4.4.6) and against the
    # proposed file: Bragg (mean |difference|, 0.5-7 Aa), total of the
    # polycrystal (largest |difference|, 1-8 Aa) and without Bragg
    # scattering (at 1 and 4 Aa), absorption included.
    f = files()
    wb, wt = np.linspace( 0.5, 7.0, 2601 ), np.linspace( 1.0, 8.0, 701 )
    def xs( p ):
        b = load( p, ';comp=bragg' ).scatter.xsect( wl = wb )
        t = compare.total_xs( load( p ), wt )
        n = compare.total_xs( load( p, ';bragg=0' ), np.array( [ 1.0, 4.0 ] ) )
        return b, t, n
    for ( rl, rf ), others in ( ( f[1], ( f[2], f[3] ) ),
                                ( f[2], ( f[3], ) ) ):
        b0, t0, n0 = xs( rf )
        for lbl, p in others:
            b, t, n = xs( p )
            print( f'Cross sections at 293.15 K, {lbl} against {rl}: Bragg'
                   f' {np.abs( b - b0 ).mean() / b0.mean():.1%} (0.5-7 Aa),'
                   f' total at most {np.abs( t / t0 - 1 ).max():.1%} (1-8 Aa),'
                   f' without Bragg {n[0] / n0[0] - 1:+.1%} at 1 Aa and'
                   f' {n[1] / n0[1] - 1:+.1%} at 4 Aa' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def rel( x, y ):
    # x against y, as a signed percentage.
    v = round( 100 * ( x / y - 1 ) )
    return f'{v:+d}%' if v else '0%'

def validation():
    # The validation plots of ncrystal-datalib, for the proposed file (VDOS
    # curves of phonondb) as the data file.
    f = files()[2][1]
    antao = cif_uiso( 'cod_9013320.cif' )
    h = hassan()
    h301 = cif_uiso( 'cod_9003318.cif' )
    h543 = cif_uiso( 'cod_9003323.cif' )
    z = msd_at( f, 1 )
    def at( t ):
        return msd_at( f, t )
    mc = mcmullan()
    hg = hassan1984()
    sl = slope_numbers()
    def ratios( e ):
        return ', '.join( f'{r:.2f} at {x} K' for x, r, q in
                          sl[e]['ratio'][PROP] if x > 700 and not q )
    def single( e ):
        d = sl[e]
        b = d['mc'][0]
        c = d['curves'][PROP]['mc'][0]
        b7 = ( '' if d['b7'] is None else ' (the fits of Table 7(b) over'
               f' all temperatures give {1e5 * d["b7"]:.2f}e-5)' )
        return (
            'Ueq from single crystal neutron diffraction at 295 K, McMullan'
            f' et al. 1996 (Table 3): {mc[e][0]:.4f}({1e4 * mc[e][1]:.0f})'
            f' Aa^2, {fn} gives {at( 295 )[e]:.4f} Aa^2'
            f' ({rel( at( 295 )[e], mc[e][0] )}), the VDOS curves from the'
            ' force constants of the Materials Project'
            f' {msd_at( files()[3][1], 295 )[e]:.4f} Aa^2'
            f' ({rel( msd_at( files()[3][1], 295 )[e], mc[e][0] )}). The'
            ' same study from 500'
            ' to 1200 K (crystal S1 to 700 K, S2 above): the Ueq rise by'
            f' {1e5 * b:.2f}e-5 Aa^2/K from {d["mc_T"][0]} to'
            f' {d["mc_T"][-1]} K{b7}, the msd of {fn} by {1e5 * c:.2f}e-5'
            f' ({rel( b, c )} measured against calculated), those of the'
            ' curves of the Materials Project by'
            f' {1e5 * d["curves"][MPFC]["mc"][0]:.2f}e-5. Above 700 K the'
            f' measured over the calculated values are {ratios( e )}:'
            ' anharmonicity and thermal expansion, which the harmonic msd'
            ' leaves out, raise the measured values.'
            + { 'Cl' : ' Left out: U11(Cl) at 700 K, printed 0.0690(5)'
                ' Aa^2 in Table 3 but 0.0590(10) in Table 7(a).',
                'Na' : ' Left out: Na at 1200 K, whose principal values'
                ' from Table 3 differ from those of Table 7(a).' }.get(
                    e, '' )
            + ' Ueq from single crystal X-ray diffraction at room temperature'
            ' (not stated, taken as 293 K), Hassan and Grundy 1984 (Table 1):'
            f' {hg[e]:.4f} Aa^2 ({rel( at( 293 )[e], hg[e] )}). ' )
    intro = ( 'Further Ueq or Uiso from Rietveld refinements of synchrotron'
              ' X-ray powder diffraction: Antao et al. 2008 (COD 9013320,'
              ' sodalite from Bancroft, Ontario, room temperature, taken as'
              ' 293 K)' )
    def antao_text( e ):
        return ( f' {antao[e]:.4f} Aa^2. {fn} gives {at( 293 )[e]:.4f} Aa^2'
                 f' at 293 K ({rel( at( 293 )[e], antao[e] )}).' )
    def hassan_text( e ):
        t, u, _ = h[e]
        d = sl[e]
        return (
            f'{intro}:' + antao_text( e ) + ' Hassan et al. 2004 (Table 2,'
            f' {t[0]:.0f} to {t[-1]:.0f} K):'
            f' {u[0]:.4f} Aa^2 at {t[0]:.0f} K, {fn} gives'
            f' {at( t[0] )[e]:.4f} ({rel( at( t[0] )[e], u[0] )}). Their'
            f' values rise by {1e5 * d["h"][0]:.2f}e-5 Aa^2/K from'
            f' {d["h_T"][0]:.0f} to {d["h_T"][-1]:.0f} K, the msd of {fn} by'
            f' {1e5 * d["curves"][PROP]["h"][0]:.2f}e-5, and at'
            f' {t[-1]:.0f} K they are {u[-1] / at( t[-1] )[e]:.2f} times'
            ' the msd.' )
    msd_comment = {
        'Na' : hassan_text( 'Na' ), 'Cl' : hassan_text( 'Cl' ),
        'O' : ( f'{intro}:' + antao_text( 'O' ) + ' The Uiso of O of Hassan'
                f' et al. 2004 at 301 K, {h301["O"]:.4f} Aa^2, is below the'
                f' zero-point motion of O in the phonon spectrum'
                f' ({z["O"]:.4f} Aa^2), so the values of O of that study are'
                ' left out.' ) }
    for e in ( 'Al', 'Si' ):
        msd_comment[e] = (
            f'{intro}:' + antao_text( e ) + ' The values of Hassan et al.'
            ' 2004 are left out: Al and Si have the same Uiso in each of its'
            f' refinements ({h301[e]:.4f} Aa^2 at 301 K and {h543[e]:.4f}'
            ' Aa^2 at 543 K), as imposed.' )
        assert h301['Al'] == h301['Si'] and h543['Al'] == h543['Si']
    msd_comment = { e : single( e ) + c for e, c in msd_comment.items() }
    def data( e ):
        out = ''.join(
            f'[[plot.data]]\nliterature = "{k}_sodalite_{e.lower()}"\n'
            f'element = "{e}"\n\n' for k in ( 'mcmullan1996', 'hassan1984',
                                              'antao2008' ) )
        if e in h:
            out += ( f'[[plot.data]]\nliterature = "hassan2004_sodalite_'
                     f'{e.lower()}"\nelement = "{e}"\n\n' )
        return out
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 1300

{data( e )}''' for e in elements )
    return f'''\
# Validation of {fn} against the displacements of
# its atoms from single crystal neutron and X-ray diffraction and from
# synchrotron X-ray diffraction on powders, the heat capacity and entropy of
# a natural anhydrous sample, and those of a hydrous synthetic sample.

{datafile_text()}
{komada_text()}
{thermo_text()}
{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of sodalite was found."
'''

def pc( x ):
    # A relative difference as a signed percentage, to 2 digits.
    v = 100 * x
    return f'{v:+.1f}%' if abs( v ) < 10 else f'{v:+.0f}%'

def thermo_parts():
    # Numbers of the heat capacity and entropy of the proposed file (PROP)
    # and the OCLIMAX curves (OLD) against Schliesser et al. 2017.
    T6, T13, dev = thermo_numbers()
    # At the temperatures of Table 13 (Cp smoothed there).
    def cp_at( lbl, t ):
        return pc( dev[lbl][2][np.isclose( T13, t )][0] )
    def s_at( lbl, t ):
        return pc( dev[lbl][1][np.isclose( T13, t )][0] )
    return T6, T13, dev, cp_at, s_at

def datafile_text():
    # The [[datafile]] of the VDOS curves made with OCLIMAX and of those from
    # the force constants of the Materials Project.
    _, _, dev, _, _ = thermo_parts()
    T6 = measured_cp()[0]
    a = above( T6, dev[OLD][0] )
    mc = { e : v[0] for e, v in mcmullan().items() }
    T1, T5, kdev = komada_numbers()
    kr, kp, km = ( komada_ranges( T1, kdev[lbl][0] )
                   for lbl in ( OLD, PROP, MPFC ) )
    sl = slope_numbers()
    def msd_rel( f ):
        m = msd_at( f, 295 )
        return ', '.join( f'{rel( m[e], mc[e] )} ({e})' for e in elements )
    def s_at( lbl, t ):
        return pc( kdev[lbl][2][np.isclose( T5, t )][0] )
    def ratio700( lbl ):
        r = [ x for e in ( 'Al', 'Si', 'O' ) for t, x, _ in sl[e]['ratio'][lbl]
              if 500 <= t <= 700 ]
        return f'{min( r ):.2f} to {max( r ):.2f}'
    reason = (
        'VDOS curves calculated by K. Ramic with OCLIMAX from the files of'
        ' the phonondb calculation of mp-23145 (PBEsol) of its version of'
        ' 2018. Their grid starts at 4.5 meV, and NCrystal extends them below'
        ' as E^2, so they have more weight at low energies. Their harmonic'
        ' heat capacity is above the measured one of Schliesser et al. 2017'
        f' from {a[0]:.1f} to {a[1]:.0f} K, by up to {100 * a[2]:.0f}% at'
        f' {a[3]:.0f} K, which a harmonic heat capacity can not be (that of'
        f' {fn} is below it at all temperatures). Against the heat capacity'
        ' of the natural anhydrous sample of Komada et al. 1995 their Cv is'
        f' {pc( kr[0][2] )} on average from 15 to 30 K and {pc( kr[2][2] )}'
        f' from 60 to 120 K ({fn}: {pc( kp[0][2] )} and {pc( kp[2][2] )}).'
        ' Their mean squared displacements at 295 K are off from the single'
        f' crystal neutron Ueq of McMullan et al. 1996 by'
        f' {msd_rel( matutils.subdir( "output" ) / fn_oclimax )} ({fn}:'
        f' {msd_rel( files()[2][1] )}), but from 500 to 700 K the measured'
        f' Ueq of Al, Si and O are {ratio700( OLD )} times their msd'
        f' ({fn}: {ratio700( PROP )}).' )
    reason_mp = (
        'VDOS curves calculated with phonopy from the force constants of the'
        ' PBEsol phonon calculation of mp-23145 of the Materials Project'
        ' (VASP and pheasy, 2x2x2 supercell), with its Born effective'
        ' charges. Against the heat capacity of Komada et al. 1995 their Cv'
        f' is {pc( km[0][2] )} on average from 15 to 30 K,'
        f' {pc( km[1][2] )} from 30 to 60 K and {pc( km[2][2] )} from 60 to'
        f' 120 K ({fn}: {pc( kp[0][2] )}, {pc( kp[1][2] )} and'
        f' {pc( kp[2][2] )}), and the entropy at 20 K {s_at( MPFC, 20 )}'
        f' ({fn}: {s_at( PROP, 20 )}): closer at the lowest temperatures, but'
        ' both are above the measured Cp over much of the range. Their mean'
        ' squared displacements at 295 K are off from the Ueq of McMullan et'
        f' al. 1996 by {msd_rel( files()[3][1] )}, but from 500 to 700 K the'
        f' measured Ueq of Al, Si and O are {ratio700( MPFC )} times their'
        f' msd ({fn}: {ratio700( PROP )}). Their extra weight at low energies'
        ' comes from the Born charges: with them the longitudinal acoustic'
        ' branch along [100] lies below the transverse ones near Gamma, and'
        ' without them the curves are close to those of phonondb.' )
    return f'''\
[[datafile]]
file = "{fn_oclimax}"
label = "phonondb 2018 (PBEsol), OCLIMAX"
reason = {q( reason )}
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project mp-23145 (PBEsol, pheasy)"
reason = {q( reason_mp )}
extra = true
'''

def komada_text():
    # The heat capacity and entropy plots against Komada et al. 1995.
    T1, T5, dev = komada_numbers()
    rng = { lbl : komada_ranges( T1, d[0] ) for lbl, d in dev.items() }
    def ranges( lbl ):
        return ', '.join( f'{pc( m )} from {lo} to {hi} K'
                          for lo, hi, m, _, _ in rng[lbl] )
    def s_at( lbl, t ):
        return pc( dev[lbl][2][np.isclose( T5, t )][0] )
    sample = (
        'natural sodalite from Mont Saint-Hilaire of Komada et al. 1995'
        ' (Na7.99K0.01Al6.00Si5.96Fe0.04O23.98Cl1.96(SO4)0.02, M = 970.67'
        ' g/mol, with about 1e-3 by volume of NaCl(aq) fluid inclusions),'
        ' per atom (the values per formula divided by 46)' )
    def top( lbl ):
        d = dev[lbl][0]
        i = np.argmax( d )
        sel = d > 0
        return ( f'above them at {sel.sum()} of {len( d )} points, from'
                 f' {T1[sel].min():.0f} to {T1[sel].max():.0f} K, by up to'
                 f' {pc( d[i] )} at {T1[i]:.0f} K' )
    cp_comment = (
        'Heat capacity Cp of ' + sample + ', measured by adiabatic'
        ' calorimetry from 15.8 to 345 K (Table 1), without the points from'
        f' {ANOMALY[0]} to {ANOMALY[1]} K, where the melting of the'
        ' inclusions adds to them. No uncertainty is stated. Cp - Cv, not'
        ' subtracted, is positive, so a harmonic Cv above the measured Cp is'
        f' wrong by at least the excess. The harmonic Cv of {fn} is on'
        f' average {ranges( PROP )} from them, {top( PROP )}: somewhat too'
        ' soft at the energies that count there. The VDOS curves'
        ' calculated with OCLIMAX from phonondb of 2018 (grid from 4.5 meV)'
        f' are {ranges( OLD )}: far too much weight at low energies. Those'
        ' from the force constants of the Materials Project are'
        f' {ranges( MPFC )}, {top( MPFC )}. So none of the three agrees with'
        ' the measurement.' )
    s_comment = (
        'Entropy S(T) - S(0) of ' + sample + ', smoothed values with the'
        ' contribution of the inclusions subtracted (Table 5). The harmonic'
        f' entropy of {fn} is {s_at( PROP, 20 )} from them at 20 K,'
        f' {s_at( PROP, 50 )} at 50 K, {s_at( PROP, 298.15 )} at 298.15 K'
        f' and {s_at( PROP, 1000 )} at 1000 K. That of the VDOS curves'
        f' calculated with OCLIMAX is {s_at( OLD, 20 )} at 20 K,'
        f' {s_at( OLD, 50 )} at 50 K and {s_at( OLD, 298.15 )} at'
        ' 298.15 K, that of the curves from the force constants of the'
        f' Materials Project {s_at( MPFC, 20 )}, {s_at( MPFC, 50 )} and'
        f' {s_at( MPFC, 298.15 )}.' )
    data = '''
[[plot.data]]
literature = "{}"
divide_by = 46
gamma = [0, 0]
'''
    return f'''\
[[plot]]
kind = "heat_capacity"
title = "heat capacity (anhydrous natural sample)"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = 350
{data.format( 'komada1995_sodalite' )}
[[plot]]
kind = "entropy"
title = "entropy (anhydrous natural sample)"
cfg = [""]
comment = {q( s_comment )}
xmin = 10
xmax = 1000
{data.format( 'komada1995_sodalite_entropy' )}'''

def export_komada():
    ref = { 'authors' : [ 'N.Komada', 'E.F.Westrum', 'B.S.Hemingway',
                          'M.Yu.Zolotov', 'Y.V.Semenov', 'I.L.Khodakovsky',
                          'L.M.Anovitz' ],
            'title' : 'Thermodynamic properties of sodalite at temperatures'
            ' from 15 K to 1000 K', 'publication' : 'The Journal of Chemical'
            ' Thermodynamics 27 (1995) 1119-1132', 'year' : 1995,
            'doi' : '10.1006/jcht.1995.0116' }
    sample = (
        ' of natural sodalite from Mont Saint-Hilaire per mol of'
        ' Na7.99K0.01Al6.00Si5.96Fe0.04O23.98Cl1.96(SO4)0.02 (M = 970.67'
        ' g/mol, 46 atoms), with NaCl(aq) fluid inclusions (about 1e-3 by'
        ' volume) and acmite (3e-3).' )
    T1, c1 = komada_points()
    compare.export_literature(
        'komada1995_sodalite', ref, 'Heat capacity Cp' + sample
        + ' Measured by adiabatic calorimetry from 15.83 to 344.85 K, Table 1'
        ' of the publication (massic values times 970.67 g/mol), without'
        f' the points from {ANOMALY[0]} to {ANOMALY[1]} K, where the melting'
        ' of the inclusions adds to the values.', 'heat_capacity',
        [ { 'temperatures_K' : list( T1 ),
            'cp_J_per_K_mol' : [ float( f'{x:.5g}' ) for x in c1 ] } ] )
    T5, _, s5 = komada_smoothed()
    compare.export_literature(
        'komada1995_sodalite_entropy', ref, 'Entropy S(T) - S(0)' + sample
        + ' Smoothed values from the measured heat capacity with the'
        ' contribution of the inclusions subtracted, from 15 to 1000 K,'
        ' Table 5 of the publication (S/R times R = 8.31451 J/(K mol)).',
        'entropy', [ { 'temperatures_K' : list( T5 ),
                       's_J_per_K_mol' : [ float( f'{x:.5g}' )
                                           for x in s5 ] } ] )

def thermo_text():
    # The heat capacity and entropy plots.
    T6, T13, dev, cp_at, s_at = thermo_parts()
    a = above( T6, dev[OLD][0] )
    assert above( T6, dev[PROP][0] ) is None
    assert above( T6, dev[MPFC][0] ) is None
    t13 = schliesser( 13 )
    s298 = t13['S_J_per_K_mol'][np.isclose( T13, 298.15 )][0]
    b = above( T13, dev[OLD][1] )
    sample = (
        'synthetic Cl-sodalite (Na8.04Al6.06Si5.94O24Cl1.92, a = 8.8816 Aa)'
        ' of Schliesser et al. 2017, per atom of Na8Al6Si6O24Cl2 (the values'
        ' per formula unit divided by 46). The sample held 7.33 H2O per'
        ' formula unit (12 wt%, by thermogravimetry), which adds an unknown'
        ' part to the measured values: they are upper bounds of those of'
        ' anhydrous sodalite' )
    cp_comment = (
        'Heat capacity Cp of ' + sample + ', and a harmonic Cv above them is'
        ' wrong. Measured by relaxation calorimetry from 1.9 to 303 K, with'
        ' uncertainties of 2% below 10 K and 1% above (95% confidence).'
        f' The harmonic Cv of {fn} is below them at all temperatures:'
        f' {cp_at( PROP, 10 )} at 10 K, {cp_at( PROP, 20 )} at 20 K,'
        f' {cp_at( PROP, 100 )} at 100 K and {cp_at( PROP, 300 )} at 300 K.'
        ' The VDOS curves calculated with OCLIMAX from phonondb of 2018'
        f' (grid from 4.5 meV) give a Cv above them from {a[0]:.1f} to'
        f' {a[1]:.0f} K, by up to {100 * a[2]:.0f}% at {a[3]:.0f} K: too'
        ' much weight at the lowest phonon energies. Those from the force'
        ' constants of the Materials Project are below them at all'
        f' temperatures ({cp_at( MPFC, 10 )} at 10 K, {cp_at( MPFC, 20 )} at'
        ' 20 K), which the water allows. At low temperatures'
        ' Cp - Cv is negligible. Above about 40 K the water, thermal'
        ' expansion, anharmonicity and a broad transition of the sample'
        ' from 188 to 303 K (peak at 229 K, not characterised) add'
        ' more and more to the measured values, so the plot ends at 60 K.' )
    s_comment = (
        'Entropy S(T) - S(0) from the measured heat capacity (smoothed'
        ' values, uncertainties 2% below 10 K and 1% above) of ' + sample
        + f'. The harmonic entropy of {fn} is below them:'
        f' {s_at( PROP, 10 )} at 10 K, {s_at( PROP, 20 )} at 20 K and'
        f' {s_at( PROP, 298.15 )} at 298.15 K (measured {s298:g} J/(K mol)'
        ' per formula unit). That of the VDOS curves calculated with OCLIMAX'
        f' from phonondb of 2018 is above them from {b[0]:.0f} to'
        f' {b[1]:.0f} K, by {s_at( OLD, 10 )} at 10 K and {s_at( OLD, 20 )}'
        ' at 20 K.' )
    data = '''
[[plot.data]]
literature = "{}"
divide_by = 46
gamma = [0, 0]
'''
    return f'''\
[[plot]]
kind = "heat_capacity"
title = "heat capacity (hydrous synthetic sample)"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = 60
{data.format( 'schliesser2017_cl_sodalite' )}
[[plot]]
kind = "entropy"
title = "entropy (hydrous synthetic sample)"
cfg = [""]
comment = {q( s_comment )}
xmin = 2
xmax = 60
{data.format( 'schliesser2017_cl_sodalite_entropy' )}'''

def export_schliesser():
    ref = { 'authors' : [ 'J.Schliesser', 'K.Lilova', 'E.M.Pierce', 'L.Wu',
                          'D.M.Missimer', 'B.F.Woodfield', 'A.Navrotsky' ],
            'title' : 'Low temperature heat capacity and thermodynamic'
            ' functions of anion bearing sodalites Na8Al6Si6O24X2 (X = SO4,'
            ' ReO4, Cl, I)', 'publication' : 'The Journal of Chemical'
            ' Thermodynamics 114 (2017) 14-24', 'year' : 2017,
            'doi' : '10.1016/j.jct.2017.05.035' }
    sample = (
        ' of synthetic Cl-sodalite per mol of'
        ' Na8.04Al6.06Si5.94O24Cl1.92.7.33H2O (M = 1099.28 g/mol), the water'
        ' included (12 wt%, by thermogravimetry in molten lead borate). The'
        ' sample was made hydrothermally from zeolite 4A with NaOH and NaCl,'
        ' with a = 8.8816 Aa. A broad transition from 188 to 303 K (peak at'
        ' 229 K) adds to the values there.' )
    T, cp, u = measured_cp()
    compare.export_literature(
        'schliesser2017_cl_sodalite', ref, 'Heat capacity Cp' + sample
        + ' Measured by relaxation calorimetry (PPMS) at 1.2 mPa on 10.96 mg'
        ' of powder pressed with copper, from 1.9 to 303 K, Table 6 of the'
        ' publication (runs 1 and 2) as printed in its accepted manuscript,'
        ' with the expanded uncertainties (95% confidence) given: 2% below'
        ' 10 K and 1% above.', 'heat_capacity',
        [ { 'temperatures_K' : list( T ), 'cp_J_per_K_mol' : list( cp ),
            'cp_err_J_per_K_mol' : [ float( f'{x:.4g}' ) for x in u ] } ] )
    d = schliesser( 13 )
    S = d['S_J_per_K_mol']
    compare.export_literature(
        'schliesser2017_cl_sodalite_entropy', ref, 'Entropy S(T) - S(0)'
        + sample + ' From fits to the measured heat capacity, Table 13 of'
        ' the publication as printed in its accepted manuscript, from 2 to'
        ' 300 K, with the expanded uncertainties (95% confidence) given: 2%'
        ' below 10 K and 1% above.', 'entropy',
        [ { 'temperatures_K' : list( d['T_K'] ), 's_J_per_K_mol' : list( S ),
            's_err_J_per_K_mol' : [ float( f'{x:.4g}' ) for x in np.where(
                d['T_K'] < 10, 0.02, 0.01 ) * S ] } ] )

def datalib():
    # Files for ncrystal-datalib: validation plots, the curves made with
    # OCLIMAX as a further data file, the displacements of Antao et al.
    # 2008 and Hassan et al. 2004, and the heat capacity and entropy of
    # Schliesser et al. 2017.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_oclimax )
    compare.export_datafile( fn_mp )
    export_schliesser()
    export_komada()
    mref = { 'authors' : [ 'R.K.McMullan', 'S.Ghose', 'N.Haga',
                           'V.Schomaker' ], 'title' : 'Sodalite,'
             ' Na4Si3Al3O12Cl: structure and ionic mobility at high'
             ' temperatures by neutron diffraction', 'publication' : 'Acta'
             ' Crystallographica B 52 (1996) 616-627', 'year' : 1996,
             'doi' : '10.1107/S0108768196004132' }
    left_out = {
        'Cl' : ' The value at 700 K is left out: U11(Cl) is 0.0690(5) Aa^2'
        ' in Table 3 but 0.0590(10) in Table 7(a).',
        'Na' : ' The value at 1200 K is left out: the principal values of'
        ' Na from Table 3 (0.0796 and 0.2206 Aa^2) differ from those of'
        ' Table 7(a) (0.0867 and 0.2267).' }
    for e, ( t, u, ue ) in mcmullan_series().items():
        compare.export_literature(
            f'mcmullan1996_sodalite_{e.lower()}', mref, 'Mean squared'
            f' displacement (Ueq, one third of the trace of U) of {e} in'
            ' natural sodalite (Litchfield, Maine), from single crystal'
            ' neutron diffraction at 295 to 1200 K (crystal S1 to 700 K,'
            ' S2 above), Table 3 of the publication.' + left_out.get( e, '' )
            + ' The authors read some static disorder of Na and Cl from the'
            ' temperature dependence.', 'msd',
            [ { 'temperatures_K' : [ float( x ) for x in t ],
                'msd_AA2' : [ round( x, 5 ) for x in u ],
                'msd_err_AA2' : [ round( x, 5 ) for x in ue ] } ] )
    gref = { 'authors' : [ 'I.Hassan', 'H.D.Grundy' ], 'title' : 'The'
             ' crystal structures of sodalite-group minerals',
             'publication' : 'Acta Crystallographica B 40 (1984) 6-13',
             'year' : 1984, 'doi' : '10.1107/S0108768184001683' }
    for e, u in hassan1984().items():
        compare.export_literature(
            f'hassan1984_sodalite_{e.lower()}', gref, 'Mean squared'
            f' displacement (Ueq) of {e} in natural sodalite (Princess Mine,'
            ' Bancroft, Ontario), from single crystal X-ray diffraction'
            ' (Mo K-alpha, 157 observed reflections, R = 0.017) at room'
            ' temperature (not stated, taken as 293 K), Table 1 of the'
            ' publication (no uncertainties given).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( u, 5 ) ] } ] )
    aref = { 'authors' : [ 'S.M.Antao', 'I.Hassan', 'J.Wang', 'P.L.Lee',
                           'B.H.Toby' ], 'title' : 'State-of-the-art'
             ' high-resolution powder X-ray diffraction (HRPXRD) illustrated'
             ' with Rietveld structure refinement of quartz, sodalite,'
             ' tremolite, and meionite', 'publication' : 'The Canadian'
             ' Mineralogist 46 (2008) 1501-1509', 'year' : 2008,
             'doi' : '10.3749/canmin.46.5.1501' }
    href = { 'authors' : [ 'I.Hassan', 'S.M.Antao', 'J.B.Parise' ],
             'title' : 'Sodalite: High-temperature structures obtained from'
             ' synchrotron radiation and Rietveld refinements',
             'publication' : 'American Mineralogist 89 (2004) 359-364',
             'year' : 2004, 'doi' : '10.2138/am-2004-2-315' }
    for e, u in cif_uiso( 'cod_9013320.cif' ).items():
        kind = 'Ueq' if e != 'Cl' else 'Uiso'
        compare.export_literature(
            f'antao2008_sodalite_{e.lower()}', aref, 'Mean squared'
            f' displacement ({kind}) of {e} in sodalite (Bancroft, Ontario),'
            ' from the Rietveld refinement of high-resolution synchrotron'
            ' X-ray powder diffraction at room temperature (not stated in the'
            ' CIF file, taken as 293 K), as given in COD entry 9013320'
            ' (without uncertainties).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ u ] } ] )
    for e, ( t, u, ue ) in hassan().items():
        compare.export_literature(
            f'hassan2004_sodalite_{e.lower()}', href, 'Mean squared'
            f' displacement (Uiso) of {e} in natural sodalite (Bancroft,'
            ' Ontario), from Rietveld refinements of synchrotron X-ray powder'
            ' diffraction (0.92007 Aa) at 28 to 982 C (301 to 1255 K) during'
            ' heating at about 9.5 C/min, Table 2 of the publication.',
            'msd', [ { 'temperatures_K' : [ round( x, 2 ) for x in t ],
                       'msd_AA2' : [ round( x, 6 ) for x in u ],
                       'msd_err_AA2' : [ round( x, 6 ) for x in ue ] } ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    for name, src in ( ( 'phonons.json', 'phonondb' ),
                       ( 'phonons_mp.json', 'Materials Project' ) ):
        d = phonondb( name )
        print( f'{src}: a {d["a"]} Aa, mesh {d["mesh"]}, {d["n_imaginary"]}'
               f' imaginary frequencies (lowest {d["min_frequency_THz"]:.3f}'
               ' THz)' )
        for e, v in d['elements'].items():
            print( f'{src} (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2,'
                   f' mean energy {1e3 * v["mean_energy"]:.2f} meV' )
        for lbl, s in d['sites'].items():
            u = s['uij']
            print( f'{src}, {lbl}: uij anisotropy '
                   f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
                   ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                                 for v in s['axes'] )
                   + ', U12/U11 U13/U11 U23/U11 ' + ' '.join(
                       f'{x / u[0]:.3f}' for x in u[3:] )
                   + f', U22/U11 {u[1] / u[0]:.3f}' )
    low_energy()

def low_energy():
    # Acoustic branches near Gamma of the force constants of the Materials
    # Project, with and without its Born charges, and of phonondb (THz), and
    # how well the VDOS curves follow E^2 below 2 meV (g/E^2 from 1 to 2 meV,
    # lowest over highest) with the share of the classical msd (mean 1/E^2)
    # below 2 meV.
    from ncdataprep import phonons
    inp = matutils.subdir( 'input' )
    qs = ( ( 0.05, 0, 0 ), ( 0.02, 0.02, 0 ), ( 0.02, 0.02, 0.02 ) )
    for lbl, ph in (
            ( 'Materials Project, with Born charges', phonons.load_mp(
                inp / 'mp-23145_force_constants.json.xz' ) ),
            ( 'Materials Project, without Born charges', phonons.load_mp(
                inp / 'mp-23145_force_constants.json.xz', nac = False ) ),
            ( 'phonondb', phonons.load(
                inp / 'phonondb_mp-23145_phonopy_params.yaml.xz' ) ) ):
        ph.run_qpoints( [ [ 0, 0, 0 ], *qs ] )
        fr = [ np.sort( x )[:3] for x in ph.qpoints.frequencies ]
        # msd per element at 293 K on a mesh of 9x9x9 (Aa^2)
        ph.run_mesh( [ 9, 9, 9 ], with_eigenvectors = True,
                     is_mesh_symmetry = False, is_gamma_center = True )
        ph.run_thermal_displacements( temperatures = [ 293.0 ],
                                      freq_min = 0.05 )
        u = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).sum( axis = 1 )
        m = { e : np.mean( [ x for x, s in zip( u, ph.primitive.symbols,
                                                  strict = True ) if s == e ] )
              for e in elements }
        print( f'{lbl}: acoustic at Gamma up to {np.abs( fr[0] ).max():.1e},'
               + ', '.join( f' at q={q} ' + ' '.join( f'{x:.3f}' for x in r )
                            for q, r in zip( qs, fr[1:], strict = True ) )
               + ' THz; msd at 293 K (mesh 9x9x9) ' + ', '.join(
                   f'{e} {v / 3:.5f}' for e, v in m.items() ) )
    for name in ( 'vdos_phonondb.txt', 'vdos_mp.txt' ):
        E, g = read_curves( name )
        sel = ( E >= 0.001 ) & ( E <= 0.002 )
        r = { e : g[e][sel] / E[sel]**2 for e in elements }
        print( f'{name}: g/E^2 from 1 to 2 meV, lowest/highest ' + ', '.join(
            f'{e} {v.min() / v.max():.2f}' for e, v in r.items() ) )
    for lbl, f in vdos_files():
        share = []
        for e in elements:
            E, g = compare.full_vdos( f, e )
            w = np.where( E > 0, g / np.where( E > 0, E, 1 )**2, 0.0 )
            x = np.trapezoid( w * ( E <= 0.002 ), E ) / np.trapezoid( w, E )
            share.append( f'{e} {x:.1%}' )
        print( f'{lbl}: share of the classical msd below 2 meV '
               + ', '.join( share ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd()
    plot_heatcapacity()
    plot_komada()
    print_msd()
    plot_msd_temperature()
    print_slopes()
    plot_xs()
    print_xs()
    datalib()
    summary()

if __name__ == '__main__':
    main()
