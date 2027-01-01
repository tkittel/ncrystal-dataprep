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
# with and without uij, VDOS curves (of the file, of phonondb and of the
# Materials Project), msd against the measured displacements, heat capacity
# against Klemme and Ahrens 2007 (4 to 305 K), King 1955 (54 to 296 K) and
# NIST-JANAF, zone centre frequencies of phonondb against the measured
# infrared and Raman frequencies quoted by Ishii et al. 1982, and total
# cross sections of the file of NCrystal 4.4.6 and of the files of results/
# and output/. Also a check of the uij orientation with independent
# structure factors, and the files for ncrystal-datalib, for the proposed
# data file as final: validation plots, the data of Klemme and Ahrens, King,
# NIST-JANAF and of two refinements, and the file with the curves of
# NCrystal 4.4.6.

import csv
import json

import NCrystal as NC
import numpy as np
from phonons import a
from produce import fn, fn_oclimax, klemme, site_list

from ncdataprep import compare, matutils, plots

mpid = 3536
uuid = '3ea18722-a4c2-4189-a560-cef0d58f4d0f'
janaf_table = 'Al-089'
elements = ( 'Mg', 'Al', 'O' )
fractions = { 'Mg' : 1 / 7, 'Al' : 2 / 7, 'O' : 4 / 7 }
# CIF files with the Uiso of the tetrahedral (mostly Mg), octahedral (mostly
# Al) and O sites of Carbonin et al. 2002 (X-ray, single crystal, 298K,
# inversion 0.24) and Peterson et al. 1991 (neutron, powder, 293K, inversion
# 0.32), and their temperatures (K):
refinements = { 'cod_9007115.cif' : 298.15, 'cod_9001364.cif' : 293.0 }

def cif_uiso( name ):
    # {element: Uiso (Aa^2)} of a CIF file in input/: of the tetrahedral site
    # (8a) for Mg, of the octahedral site (16d) for Al, and of O, checked to
    # be the same for both elements on a site of mixed occupancy.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( '_atom_site_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_' ) )
        i += 1
    rows = []
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        rows.append( dict( zip( cols, lines[i].split(), strict = True ) ) )
        i += 1
    def site( x ):
        u = { r['U_iso_or_equiv'] for r in rows if r['fract_x'] == x }
        assert len( u ) == 1
        return float( u.pop() )
    o = [ float( r['U_iso_or_equiv'] ) for r in rows if r['label'] == 'O' ]
    return { 'Mg' : site( '0.12500' ), 'Al' : site( '0.50000' ),
             'O' : o[0] }

measured = { 'COD ' + n.removeprefix( 'cod_' ).removesuffix( '.cif' ) :
             cif_uiso( n ) for n in refinements }
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-3536 (PBEsol)' )
MP = compare.candidate( f'Materials Project mp-{mpid} (total DOS)' )
KLEMME = 'Klemme and Ahrens 2007'
KING = 'King 1955'
# Stated uncertainty of the Cp of Klemme and Ahrens 2007 (p. 69).
klemme_unc = 0.005
# Ranges (K) of the measured points of Klemme and Ahrens 2007 averaged
# (below 8 K the points lie above a T^3 law, see README.md).
klemme_ranges = ( ( 4.3, 8 ), ( 8, 20 ), ( 20, 30 ), ( 30, 50 ),
                  ( 50, 70 ), ( 70, 100 ), ( 100, 150 ), ( 150, 200 ),
                  ( 200, 250 ), ( 250, 306 ) )
# Ranges (K) of the means of Cp/T^3 of Klemme and Ahrens 2007 for the
# measured Debye temperatures at low temperature.
t3_ranges = ( ( 4.3, 6 ), ( 6, 8 ), ( 8, 10 ), ( 10, 12 ), ( 12, 16 ),
              ( 16, 20 ), ( 20, 25 ), ( 25, 30 ) )

def files():
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'delivered file (VDOS of NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (VDOS of phonondb mp-3536)',
               matutils.subdir( 'output' ) / fn ) )

def dyn():
    # (label, file) of the VDOS curves compared (the delivered file keeps
    # those of NCrystal 4.4.6).
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ) )

def rows( name ):
    # Rows (lists of strings) of a CSV table of input/, without the comment
    # lines and the header.
    return [ ln.split( ',' ) for ln in ( matutils.subdir( 'input' ) / name )
             .read_text().splitlines()
             if ln and not ln.startswith( '#' ) ][1:]

def king():
    # T (K) and Cp (J/(K mol MgAl2O4)) measured by King 1955 (Table I, the
    # value at 298.16 K in parentheses left out), from defined calories
    # (4.1840 J), and S(298.16 K) with its uncertainty (Table II).
    r = [ x for x in rows( 'king1955_table1_mgal2o4.csv' ) if x[2] == '0' ]
    s = rows( 'king1955_table2_mgal2o4.csv' )[-1]
    return ( np.array( [ float( x[0] ) for x in r ] ),
             4.184 * np.array( [ float( x[1] ) for x in r ] ),
             4.184 * float( s[1] ), 4.184 * float( s[2] ) )

def klemme_s298():
    # S298 and its uncertainty (J/(K mol MgAl2O4)) of Klemme and Ahrens 2007.
    r = rows( 'klemme2007_s298_mgal2o4.csv' )[0]
    return float( r[1] ), float( r[2] )

def mp_curve():
    E, g, _ = compare.mp_phonon_dos( mpid )
    return E, g / np.trapezoid( g, E )

def cv_only( T ):
    # {label: Cv} per mol of atoms at temperatures T of the curves of dyn()
    # and of the total DOS of the Materials Project.
    out = { lbl : compare.cv_file( f, T ) for lbl, f in dyn() }
    E, g = mp_curve()
    out[MP] = np.array( [ compare.cv( E, g, t ) for t in T ] )
    return out

def s298_all():
    # {label: S(298.15 K)} per mol of atoms of the curves of cv_only().
    out = { lbl : compare.entropy_file( f, [ 298.15 ] )[0]
            for lbl, f in dyn() }
    out[MP] = compare.entropy( *mp_curve(), 298.15 )
    return out

def debye_measured():
    # Debye temperatures of the means of Cp/T^3 of Klemme and Ahrens 2007
    # over t3_ranges.
    T, cp = klemme()
    return [ compare.debye_from_t3( ( cp[m] / 7 / T[m]**3 ).mean() )
             for m in compare.in_ranges( T, t3_ranges ) ]

def klemme_numbers():
    # Per curve: Cv/Cp-1 at the points of Klemme and Ahrens 2007 and of King
    # 1955, the means over klemme_ranges, S(298.15 K)/S-1 against Klemme and
    # Ahrens, and Debye temperatures (at 0 K, and of the harmonic Cv at 10,
    # 20 and 50 K).
    T, cp = klemme()
    Tk, cpk, _, _ = king()
    s0, _ = klemme_s298()
    c, ck, c1 = cv_only( T ), cv_only( Tk ), cv_only( [ 1.0 ] )
    tt = np.array( [ 10.0, 20.0, 50.0 ] )
    ct = cv_only( tt )
    s = s298_all()
    out = {}
    for lbl in c:
        dev = c[lbl] / ( cp / 7 ) - 1
        out[lbl] = { 'dev' : dev, 'king' : ck[lbl] / ( cpk / 7 ) - 1,
                     'raw' : [ dev[m].mean() for m in compare.in_ranges(
                         T, klemme_ranges, closed = True ) ],
                     's298' : s[lbl] / ( s0 / 7 ) - 1,
                     'theta0' : compare.debye_from_t3( c1[lbl][0] ),
                     'theta' : compare.debye_from_cv( tt, ct[lbl] ) }
    return T, cp, Tk, cpk, out

def plot_klemme( plt ):
    # Cv of the curves against the Cp measured by Klemme and Ahrens 2007 and
    # King 1955, and Cv/Cp-1 at the measured points with the stated
    # uncertainty of Klemme and Ahrens (band), per mol of atoms.
    T, cp, Tk, cpk, n = klemme_numbers()
    Tc = np.linspace( 2, 310, 400 )
    curves = cv_only( Tc )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ),
                             layout = 'constrained' )
    labels = list( n )
    for lbl, st in zip( labels, compare.styles( labels ), strict = True ):
        for ax in axs[:2]:
            ax.plot( Tc, curves[lbl], label = f'Cv, {lbl}', **st )
        axs[2].plot( T, 100 * n[lbl]['dev'], marker = 'o', ms = 1.5,
                     label = lbl, **st )
        axs[2].plot( Tk, 100 * n[lbl]['king'], 'D', ms = 2.5, mfc = 'none',
                     color = st['color'] )
    mk = compare.measured( f'{KLEMME} (adiabatic calorimetry)' )
    mg = compare.measured( f'{KING} (adiabatic calorimetry)' )
    for ax in axs[:2]:
        ax.plot( T, cp / 7, 'o', ms = 1.5, label = f'Cp, {mk}',
                 **compare.style( mk ) )
        ax.plot( Tk, cpk / 7, 'D', ms = 3, mfc = 'none', color = 'k',
                 label = f'Cp, {mg}' )
    axs[2].plot( [], [], 'D', ms = 2.5, mfc = 'none', color = 'k',
                 label = f'against {KING}, same colours' )
    axs[2].axhspan( -100 * klemme_unc, 100 * klemme_unc, color = '0.85',
                    label = f'uncertainty of {KLEMME} (0.5%)' )
    axs[0].set_xlim( 0, 60 )
    axs[0].set_ylim( 0, 0.6 )
    axs[1].set_xlim( 0, 310 )
    axs[1].set_ylim( 0, None )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 4, 320 )
    axs[2].set_ylim( -60, 50 )
    axs[2].axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs[:2]:
        ax.set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[2].set_ylabel( 'Cv / Cp - 1 [%]' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[2].legend( frameon = False, fontsize = 6.5 )
    plots.save( fig, 'klemme.svg' )

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x + 0:+.1f}%'

def print_klemme():
    T, cp, Tk, cpk, n = klemme_numbers()
    s0, u0 = klemme_s298()
    _, _, sk, uk = king()
    print( f'{KLEMME}: S298 {s0}({u0}), integrated from its points'
           f' {7 * compare.entropy_of_cp( T, cp / 7 )( 298.15 ):.2f} J/(K mol);'
           f' {KING}: S298.16 {sk:.2f}({uk:.2f}) J/(K mol)' )
    print( f'{KLEMME}: Debye temperatures of the mean Cp/T^3 ' + ', '.join(
        f'{lo:g}-{hi:g} K {th:.0f} K' for ( lo, hi ), th in zip(
            t3_ranges, debye_measured(), strict = True ) ) )
    for t, c in zip( Tk, cpk, strict = True ):
        m = abs( T - t ) < 2.5
        if t < 100 or round( t ) % 50 < 11:
            d = c / cp[m].mean() - 1
            print( f'{KING}/{KLEMME} - 1 at {t:g} K: {d:+.3f}'
                   f' (mean of {m.sum()} points within 2.5 K)' )
    for lbl, d in n.items():
        print( f'{lbl}: mean Cv/Cp-1 against {KLEMME} ' + ', '.join(
            f'{lo:g}-{hi:g} K {spct( x )}' for ( lo, hi ), x in zip(
                klemme_ranges, d['raw'], strict = True ) ) )
        print( f'  against {KING}: ' + ', '.join(
            f'{t:g} K {spct( x )}' for t, x in zip( Tk, d['king'],
                                                    strict = True )
            if t < 70 or round( t ) % 50 < 11 ) )
        print( f'  S(298.15K)/S-1 {spct( d["s298"] )} ({KLEMME}), Debye'
               f' temperature at 0 K {d["theta0"]:.0f} K, of Cv at 10, 20, 50'
               ' K ' + ', '.join( f'{x:.0f}' for x in d['theta'] ) + ' K' )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def without_uij():
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = '227:1' )
    c.set_atomsites( site_list( with_uij = False ) )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( fn, new, '-' ),
                ( 'NCrystal 4.4.6', load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 9005767 (Ishii et al. 1982)',
                  cif( 'cod_9005767.cif' ), ':' ),
                ( 'COD 9007115 (Carbonin et al. 2002, 298K)',
                  cif( 'cod_9007115.cif' ), '--' ),
                ( 'COD 9001364 (Peterson et al. 1991, 293K)',
                  cif( 'cod_9001364.cif' ), '--' ),
                ( 'COD 5000120 (Yamanaka 1983, a=8.2065)',
                  cif( 'cod_5000120.cif' ), '-.' ),
                ( 'mp-3536 (DFT)', cif( 'mp-3536.cif' ), '--' ) ]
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
                   f'9005767 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'MgAl2O4 at 293.15 K, structures compared '
                      f'(dynamics of {fn})' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 9005767 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    xs = without_uij().scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = f'{fn} (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'MgAl2O4 at 293.15 K, uij compared' )
    axs[1].set_ylabel( f'Difference to {fn} [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to '
           f'{fn} {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )

def check_uij():
    # Structure factors of the file of results/ against an independent sum
    # over the listed sites and uij (operations of Fd-3m, origin choice 1, of
    # spglib, hall number 525), also with the off-diagonal uij of O negated
    # (to show that the check is sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, tuple( p[:3] ), p[3] if len( p ) > 3 else [ 1, 1, 1, 0, 0, 0 ] )
          for el, *p in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 525, dcutoff = 0.6 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.6Aa)' )

# cm^-1 per meV.
CM_MEV = 8.0655439

def ishii( name ):
    # Rows of a table of Ishii et al. 1982 (input/ishii1982_<name>.csv).
    f = matutils.subdir( 'input' ) / f'ishii1982_{name}.csv'
    with f.open() as fh:
        return list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )

def gamma_modes():
    # [(row, measured MgO.Al2O3, measured MgO.3Al2O3, phonondb, weak)] in
    # cm^-1: Raman (Table 4, 180 K) and infrared TO frequencies (Table 3) of
    # stoichiometric MgAl2O4 as quoted by Ishii et al. 1982 (from O'Horo et
    # al. 1973), with those Ishii et al. measured on MgO.3Al2O3, against the
    # zone centre modes of phonondb (output/gamma.json) of the same symmetry,
    # in order of frequency (of MgO.3Al2O3 for the TO). weak: very weak
    # peaks of MgAl2O4 (pp. 66 and 68).
    modes = json.loads( ( matutils.subdir( 'output' ) / 'gamma.json' )
                        .read_text() )['modes']
    calc = { k : sorted( m['cm-1'] for m in modes if m['irrep'] == k
                         and m['cm-1'] > 1 )
             for k in ( 'A1g', 'Eg', 'T2g', 'T1u' ) }
    out = []
    raman = [ r for r in ishii( 'table4' ) if r['assignment'] in ( 'A1g',
                                                                  'Eg',
                                                                  'F2g' ) ]
    for sp, k in ( ( 'A1g', 'A1g' ), ( 'Eg', 'Eg' ), ( 'F2g', 'T2g' ) ):
        rs = sorted( ( r for r in raman if r['assignment'] == sp ),
                     key = lambda r: float( r['MgO.Al2O3(a)_cm-1'] ) )
        assert len( rs ) == len( calc[k] )
        for r, c in zip( rs, calc[k], strict = True ):
            m = float( r['MgO.Al2O3(a)_cm-1'] )
            out.append( ( f'{sp} (Raman)', m, float( r['MgO.3Al2O3_cm-1'] ),
                          c, m == 492 ) )
    # The TO of MgO.3Al2O3 in order against those of phonondb (all four
    # within 5%). Those of MgAl2O4 paired with them as the text of Ishii et
    # al. pairs them (p. 66: 485 with 494, the very weak 428 with the very
    # weak 569), which swaps the rows v2 and v3 of Table 3.
    t3 = { r['mode'] : r for r in ishii( 'table3' ) }
    pairs = { 'v1' : 'v1', 'v2' : 'v3', 'v3' : 'v2', 'v4' : 'v4' }
    assert len( pairs ) == len( calc['T1u'] )
    for ( v, w ), c in zip( pairs.items(), calc['T1u'], strict = True ):
        m = float( t3[w]['MgO.Al2O3_TO(a)'] )
        out.append( ( 'F1u (TO)', m, float( t3[v]['MgO.3Al2O3_TO'] ), c,
                      m == 428 ) )
    assert [ r[2] for r in out[-4:] ] == sorted( r[2] for r in out[-4:] )
    return out

def gamma_numbers():
    # Prints the comparison of gamma_modes(), and returns the relative
    # differences of phonondb from the strong measured peaks.
    rows = gamma_modes()
    for sp, m, m3, c, weak in rows:
        print( f'{sp}: MgAl2O4 {m:.0f} cm^-1{" (very weak)" if weak else ""},'
               f' MgO.3Al2O3 {m3:.0f}, phonondb {c:.1f} cm^-1 ='
               f' {c / CM_MEV:.1f} meV ({100 * ( c / m - 1 ):+.1f}%, against'
               f' MgO.3Al2O3 {100 * ( c / m3 - 1 ):+.1f}%)' )
    d = np.array( [ c / m - 1 for _, m, _, c, weak in rows if not weak ] )
    print( f'phonondb against the {len( d )} strong peaks of MgAl2O4:'
           f' {100 * d.mean():+.1f}% on average, from {100 * d.min():+.1f}'
           f' to {100 * d.max():+.1f}%' )
    lo = [ r for r in ishii( 'table5_frequencies' )
           if r['species'] == 'F1u(LO)' ]
    print( 'LO of MgAl2O4 measured (Grimes et al. 1978, as quoted):',
           ', '.join( r['obs'] for r in lo if r['measured'] == '1' ),
           'cm^-1, assumed or from a model:',
           ', '.join( r['obs'] for r in lo if r['measured'] == '0' ),
           'cm^-1, not computed (phonondb has no Born charges)' )
    return d

YONEDA = 'Yoneda 1990'
YAMANAKA = 'Yamanaka 1983'

def yoneda():
    # Adiabatic elastic constants C11, C12, C44 (GPa) of MgAl2O4 at room
    # temperature (Table 10), density (kg/m3) and cell (Aa) of the sample
    # (p. 22), and the volume expansion coefficient (1/K) and isothermal bulk
    # modulus (GPa) used by Yoneda 1990 (Table 2).
    r = next( x for x in rows( 'yoneda1990_table10.csv' )
              if x[0] == 'Present work' and x[2].startswith( 'C0' ) )
    c = tuple( float( r[i] ) for i in ( 9, 11, 7 ) )
    d = next( x for x in rows( 'yoneda1990_density.csv' )
              if x[0] == 'MgAl2O4' )
    t2 = { x[0] : float( x[3] ) for x in rows( 'yoneda1990_table2.csv' ) }
    return c, float( d[2] ), 0.01 * float( d[1] ), t2['beta (K^-1)'], \
        t2['KT (GPa)']

def elastic():
    # Sound velocities (km/s) along [100], [110], [111] of the elastic
    # constants of Yoneda 1990, and the Debye temperature of the T^3 law
    # they give (from the sound velocities in 4000 directions).
    c, rho, a_s, _, _ = yoneda()
    c = compare.elastic_cubic( *( 1e9 * x for x in c ) )
    v = { k : compare.christoffel( c, rho, np.array( d ) / np.linalg.norm( d ) )
          / 1e3 for k, d in ( ( '[100]', ( 1, 0, 0 ) ),
                              ( '[110]', ( 1, 1, 0 ) ),
                              ( '[111]', ( 1, 1, 1 ) ) ) }
    th = compare.debye_from_sound( compare.christoffel(
        c, rho, compare.sphere_directions( 4000 ) ), 56e30 / a_s**3 )
    return v, th

def gamma_sound():
    # Sound velocities and Debye temperature of the acoustic branches of
    # phonondb (scripts/gamma.py).
    g = json.loads( ( matutils.subdir( 'output' ) / 'gamma.json' )
                    .read_text() )
    return g['sound_km_per_s'], g['debye_temperature_acoustic_K']

def low_energy_debye( E, g, Es ):
    # Debye temperatures (K) of g/E^2 at the energies Es (eV): those of the
    # Debye models with the same VDOS there.
    return ( 3 * Es**2 / np.interp( Es, E, g ) )**( 1 / 3 ) / compare.KB

def total_curve( f, E ):
    # Total VDOS (per atom) of a data file on the grid E.
    return sum( fractions[e] * np.interp( E, *compare.full_vdos( f, e ),
                                          right = 0.0 ) for e in elements )

def plot_lowenergy( plt ):
    # Debye temperature of VDOS/E^2 of the curves at low energies, against
    # the elastic constants of Yoneda 1990 and the acoustic branches of
    # phonondb.
    Es = np.linspace( 0.001, 0.025, 241 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for lbl, f in dyn():
        ax.plot( 1e3 * Es, low_energy_debye( Es, total_curve( f, Es ), Es ),
                 label = lbl, **compare.style( lbl ) )
    Em, gm = mp_curve()
    sel = Es >= Em[np.argmax( gm > 0 )]
    ax.plot( 1e3 * Es[sel], low_energy_debye( Em, gm, Es[sel] ), label = MP,
             **compare.style( MP ) )
    _, th = elastic()
    _, thp = gamma_sound()
    ax.axhline( th, color = 'k', lw = 1.2, label = 'MEASURED: elastic'
                f' constants at room temperature ({YONEDA}), {th:.0f} K' )
    ax.axhline( thp, color = 'k', ls = ':', lw = 1, label = 'acoustic'
                f' branches of phonondb mp-3536 (phonopy), {thp:.0f} K' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'Debye temperature of\nVDOS/E^2 [K]' )
    ax.set_xlim( 0, 25 )
    ax.set_ylim( 500, 1000 )
    ax.legend( frameon = False, fontsize = 6.5 )
    plots.save( fig, 'lowenergy.svg' )

def elastic_numbers():
    # Debye temperatures of the elastic constants, of the acoustic branches
    # of phonondb and of VDOS/E^2 of the curves at 3 to 8 meV, and Cp - Cv
    # at 298.15 K.
    v, th = elastic()
    vp, thp = gamma_sound()
    c, rho, a_s, beta, kt = yoneda()
    print( f'{YONEDA}: C11, C12, C44 {c} GPa, rho {rho:g} kg/m3, a {a_s} Aa:'
           ' sound velocities (km/s) ' + ', '.join(
               f'{k} ' + ' '.join( f'{x:.3f}' for x in x3 )
               for k, x3 in v.items() ) + f'; Debye temperature {th:.1f} K' )
    print( 'phonondb acoustic branches: ' + ', '.join(
        f'{k} ' + ' '.join( f'{x:.3f} ({x / y - 1:+.1%})' for x, y in zip(
            vp[k], v[k], strict = True ) ) for k in v )
           + f'; Debye temperature {thp:.1f} K ({thp / th - 1:+.1%})' )
    Es = np.array( [ 0.002, 0.003, 0.004, 0.006, 0.008, 0.012 ] )
    for lbl, f in dyn():
        d = low_energy_debye( Es, total_curve( f, Es ), Es )
        print( f'{lbl}: Debye temperature of VDOS/E^2 at ' + ', '.join(
            f'{1e3 * e:g} meV {x:.0f} K' for e, x in zip( Es, d,
                                                          strict = True ) )
               + f'; Cv at 1 K (T^3 law) x{( th / d[0] )**3:.2f} of that of'
               f' the elastic constants, x{( thp / d[0] )**3:.2f} of that of'
               ' the acoustic branches of phonondb' )
    f = matutils.subdir( 'output' ) / fn
    T, cp = klemme()
    dc = cp_cv( f, [ 298.15 ] )[0]
    m = T >= 250
    print( f'Cp - Cv at 298.15 K (beta {beta:g}/K, KT {kt:g} GPa, {YONEDA}'
           f' Table 2): {dc:.3f} J/(K mol atoms),'
           f' {dc / ( cp[m][-1] / 7 ):.2%} of Cp at {T[m][-1]:g} K; reaches'
           f' the difference between the two sets of curves at {tplot():.0f}'
           ' K' )
    return th, thp, dc

def cp_cv( f, T ):
    # Cp - Cv = T V beta^2 KT (J/(K mol atoms)) of data file f at
    # temperatures T, with the volume expansion beta and KT used by Yoneda
    # 1990 (Table 2) at room temperature, and beta proportional to the Cv
    # of f (a constant Grueneisen parameter) at other temperatures.
    T = np.asarray( T, dtype = float )
    *_, beta, kt = yoneda()
    b = beta * compare.cv_file( f, T ) / compare.cv_file( f, [ 298.15 ] )[0]
    return compare.cp_minus_cv( f, T, b, 1e9 * kt )

def tplot():
    # The temperature (to 10 K) where Cp - Cv reaches the difference between
    # the Cv of the two sets of curves, for the end of the heat capacity
    # plot.
    T = np.arange( 100.0, 401.0, 5.0 )
    ( _, fo ), ( _, f ) = dyn()
    cv, cvo = compare.cv_file( f, T ), compare.cv_file( fo, T )
    return round( crossing( T, abs( cvo - cv ) - cp_cv( f, T ) ), -1 )

def yamanaka():
    # Temperatures (K) of Yamanaka 1983 and {element: Ueq (Aa^2)} of the
    # TDS corrected harmonic refinements (Table 1) and of the anharmonic
    # ones (Table 2, their harmonic part), U11 = beta11 a^2 / (2 pi^2) (the
    # off-diagonal beta of the 16d and 32e sites do not change the trace).
    t1 = { x[0] : x for x in rows( 'yamanaka1983_table1.csv' ) }
    t2 = { x[0] : x for x in rows( 'yamanaka1983_table2.csv' ) }
    a_t = np.array( [ float( t1['a (A)'][i] ) for i in ( 1, 5, 9, 13 ) ] )
    T = np.array( [ 20.0, 1230.0, 1390.0, 1660.0 ] ) + 273.15
    key = { 'Mg' : 'A', 'Al' : 'B', 'O' : 'Oxy' }
    def u( row, cols ):
        return 1e-5 * np.array( [ float( row[i] ) for i in cols ] ) \
            * a_t**2 / ( 2 * np.pi**2 )
    return T, { e : u( t1[f'beta11({k}) x10^5'], ( 3, 7, 11, 15 ) )
                for e, k in key.items() }, \
        { e : u( t2[f'beta11({k}) x10^5'], ( 1, 3, 5, 7 ) )
          for e, k in key.items() }

def yamanaka_numbers():
    # Ueq of Yamanaka 1983 against the msd of the curves at the same
    # temperatures: ratios, and ratios of the rises from 20 C and from 1230
    # to 1660 C, per element and for the mean of the cations (Mg + 2 Al)/3,
    # which Mg-Al exchange between the sites does not change.
    T, u, u2 = yamanaka()
    out = {}
    for lbl, f in dyn():
        m = [ msd_at( f, t ) for t in T ]
        c = { e : np.array( [ x[e] for x in m ] ) for e in elements }
        c['cations'] = ( c['Mg'] + 2 * c['Al'] ) / 3
        um = dict( u, cations = ( u['Mg'] + 2 * u['Al'] ) / 3 )
        out[lbl] = { e : { 'ratio' : um[e] / c[e],
                           'rise' : ( um[e][1:] - um[e][0] )
                           / ( c[e][1:] - c[e][0] ),
                           'slope' : ( um[e][3] - um[e][1] )
                           / ( c[e][3] - c[e][1] ) } for e in c }
    for e in elements:
        print( f'{YAMANAKA} Ueq of {e} at 20, 1230, 1390, 1660 C (TDS'
               ' corrected, Table 1): ' + ' '.join( f'{x:.5f}' for x in u[e] )
               + '; Table 2: ' + ' '.join( f'{x:.5f}' for x in u2[e] ) )
    for lbl, d in out.items():
        for e, x in d.items():
            print( f'  {lbl}, {e}: Ueq/msd ' + ' '.join(
                f'{v:.2f}' for v in x['ratio'] ) + ', rise from 20 C'
                ' measured/calculated ' + ' '.join(
                    f'{v:.2f}' for v in x['rise'] )
                   + f', 1230 to 1660 C {x["slope"]:.2f}' )
    return out

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, label = OLD, **compare.style( OLD ) )
        ax.plot( 1e3 * E, ph[e] / 1e3, label = NEW, **compare.style( NEW ) )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, am = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, label = OLD,
                  **compare.style( OLD ) )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, label = NEW, **compare.style( NEW ) )
    axs[-1].plot( 1e3 * Em, gm / 1e3, label = f'{MP}, pheasy, a={am:.4f}Aa',
                  **compare.style( MP ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    top = 1.05 * max( tot_file.max(), tot_ph.max(), gm.max() ) / 1e3
    for i, ( _, m, _, _, weak ) in enumerate( gamma_modes() ):
        axs[-1].plot( [ m / CM_MEV ] * 2, [ 0, 0.08 * top ],
                      color = 'k', lw = 0.5 if weak else 1.2,
                      label = 'MEASURED: zone centre, infrared TO and'
                      ' Raman (O\'Horo et al. 1973)' if i == 0 else None )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 110 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 2000, 80 )
    Ty, uy, _ = yamanaka()
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in dyn() }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        for ( lbl, d ), mk in zip( measured.items(), ( 'C2o', 'C3^' ),
                                   strict = True ):
            ax.plot( [ 293 ], [ d[e] ], mk, ms = 4, label = f'{lbl} (Uiso)' )
        ax.plot( Ty, uy[e], 'kD', ms = 3, mfc = 'none', label = 'MEASURED:'
                 f' {YAMANAKA}, X-ray, TDS corrected (Ueq)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 2000 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_cv():
    _, dev = compare.plot_cv( dyn(), janaf_table, 2408, natoms = 7 )
    for lbl, d in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15K:',
               ' '.join( f'{x:+.3f}' for x in d[:3] ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', ':', '-' ),
                                   strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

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

def cv_numbers():
    # Temperatures of NIST-JANAF (from 100 K) and Cv/Cp-1 of the data file
    # and of the phonondb variant there (per mol of atoms).
    T, cp, _ = compare.janaf( janaf_table, tmin = 100 )
    return T, [ compare.cv_file( f, T ) / ( cp / 7 ) - 1
                for _, f in files()[1:] ]

def crossing( T, d ):
    # The temperature where Cv/Cp-1 (d) first changes from positive to
    # negative, interpolated linearly.
    i = int( np.argmax( d < 0 ) )
    return T[i - 1] + ( T[i] - T[i - 1] ) * d[i - 1] / ( d[i - 1] - d[i] )

def validation():
    T, ( c, cpd ) = cv_numbers()
    f, fpd = ( f for _, f in files()[1:] )
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    t0 = crossing( T, cpd )
    sel = ( t0 < T ) & ( T <= 1000 )
    Tm, _, Tk, _, n = klemme_numbers()
    new, old, mp = n[NEW], n[OLD], n[MP]
    th = debye_measured()
    s0, u0 = klemme_s298()
    _, _, sk, uk = king()
    oclimax = ( 'the curves made with OCLIMAX from the 2018 version of'
                ' phonondb mp-3536' )
    dg = gamma_numbers()
    r = lambda d, i: spct( d['raw'][i] ) # noqa: E731
    th_el, th_pdb, dcv = elastic_numbers()
    tmax = tplot()
    Tj, cpj = klemme()
    cpj298 = float( np.interp( 298.15, Tj, cpj ) )
    reason = (
        'The structure and uij of the data file with the VDOS curves of the'
        ' file in NCrystal 4.4.6 (made with OCLIMAX from the phonondb files'
        f' of 2018), the curves replaced by {fn}. Against {KLEMME} its mean'
        f' Cv/Cp-1 is {r( old, 1 )}, {r( old, 2 )}, {r( old, 3 )},'
        f' {r( old, 4 )} and {r( old, 5 )} from 8 to 20, 20 to 30, 30 to 50,'
        f' 50 to 70 and 70 to 100 K ({fn}: {r( new, 1 )}, {r( new, 2 )},'
        f' {r( new, 3 )}, {r( new, 4 )} and {r( new, 5 )}), its entropy at'
        f' 298.15 K {spct( old["s298"] )} ({fn}: {spct( new["s298"] )}). Its'
        f' Debye temperature at 0 K is {old["theta0"]:.0f} K ({fn}:'
        f' {new["theta0"]:.0f} K, elastic constants of {YONEDA}:'
        f' {th_el:.0f} K). Its mean squared displacements at 293 K are'
        f' {pct( min( m[e] / mpd[e] - 1 for e in elements ) )} to'
        f' {pct( max( m[e] / mpd[e] - 1 for e in elements ) )} larger than'
        f' those of {fn}.' )
    vdos_reason = (
        'No measured phonon spectrum of MgAl2O4 was found. The zone centre'
        ' modes of the force constants of phonondb mp-3536 are'
        f' {-100 * dg.max():.1f} to {-100 * dg.min():.1f}% below the'
        f' {len( dg )} strong infrared TO and Raman peaks of MgAl2O4 (O\'Horo'
        ' et al. 1973, as quoted by Ishii et al. 1982, Tables 3 and 4), a'
        ' test of the optic modes only.' )
    cp_comment = (
        f'{KLEMME} (adiabatic calorimetry of a synthetic powder, all'
        f' {len( Tm )} points from {Tm[0]:g} to {Tm[-1]:g} K, uncertainty'
        f' 0.5%), {KING} (adiabatic calorimetry, {Tk[0]:g} to {Tk[-1]:g} K)'
        ' and NIST-JANAF table Al-089 (an evaluation, from 100 K). Both'
        ' samples have some Mg and Al exchanged (not measured), which'
        ' according to Klemme and'
        ' Ahrens (after Chamberlin et al. 1995) does not change Cp and S298'
        f' significantly. The harmonic Cv of {fn} (phonondb mp-3536) is'
        f' {r( new, 1 )} from the Cp of {KLEMME} on average from 8 to 20 K'
        f' (too stiff: Debye temperature at 0 K {new["theta0"]:.0f} K, measured'
        f' {min( th[2:5] ):.0f} to {max( th[2:5] ):.0f} K from 8 to 16 K), and'
        f' {r( new, 3 )}, {r( new, 4 )} and {r( new, 5 )} from 30 to 50, 50 to'
        ' 70 and 70 to 100 K (too soft, Cv can not exceed Cp). Below 8 K the'
        ' measured points lie above a T^3 law. The elastic constants measured'
        f' by {YONEDA} (ultrasonic, room temperature) give a Debye temperature'
        f' of {th_el:.0f} K at low temperatures, the acoustic branches of'
        f' phonondb mp-3536 {th_pdb:.0f} K (too stiff), so the measured Cp from'
        f' 8 to 20 K is {pct( ( th_el / max( th[2:6] ) )**3 - 1 )} to'
        f' {pct( ( th_el / min( th[2:6] ) )**3 - 1 )} above the T^3 law of'
        ' the elastic constants, and part of it may not come from the'
        ' phonons (the inversion of the powder is not measured).'
        ' {oc} are softer: {a}, {b}, {c2}'
        ' and {d} over the same ranges (Debye temperature at 0 K {t} K). The'
        ' total phonon DOS of the Materials Project (no data file) is closer:'
        ' {e}, {f2}, {g} and {h}. King agrees with Klemme and Ahrens within'
        ' 2.1% from 62 to 206 K, is 1.4 to 3.6% below them from 216 to 296 K'
        ' and 5 to 9% above at 54 and 58 K.'
        ' Cp exceeds the harmonic Cv by thermal expansion and anharmonicity:'
        f' Cp - Cv = T V beta^2 KT (with beta and KT of {YONEDA}, Table 2, and'
        ' beta proportional to Cv) is'
        f' {pct( dcv / ( cpj298 / 7 ) )} of Cp at 298.15 K, and reaches the'
        f' difference between the two sets of curves at {tmax:.0f} K, where'
        f' the plot ends. Against NIST-JANAF Cv falls below Cp above'
        f' {t0:.0f} K, and the two sets of curves differ by at most'
        f' {pct( abs( c[sel] - cpd[sel] ).max() )} from there up to 1000'
        ' K.' ).format(
            oc = oclimax[0].upper() + oclimax[1:], a = r( old, 1 ),
            b = r( old, 3 ), c2 = r( old, 4 ), d = r( old, 5 ),
            t = f'{old["theta0"]:.0f}', e = r( mp, 1 ), f2 = r( mp, 3 ),
            g = r( mp, 4 ), h = r( mp, 5 ) )
    s_comment = (
        f'Entropy at 298.15 K from the calorimetry of {KLEMME}'
        f' ({s0:g} J/(K mol), uncertainty {u0:g}) and {KING} ({sk:.2f},'
        f' uncertainty {uk:.2f}, of which 1.7% extrapolated below 51 K). The'
        f' harmonic entropy of {fn} is {spct( new["s298"] )} from that of'
        f' {KLEMME}, {oclimax} {spct( old["s298"] )}, the total phonon DOS of'
        f' the Materials Project {spct( mp["s298"] )}. The entropy of'
        ' NIST-JANAF is not shown: it includes 8.075 J/(K mol) at 0 K'
        ' (cation disorder), which phonon spectra do not have.' )
    def meas( e ):
        return ' and '.join( f'{n} {d[e]:.4f}' for n, d in measured.items() )
    site = { 'Mg' : 'tetrahedral site (8a)', 'Al' : 'octahedral site (16d)',
             'O' : 'O site' }
    msd_comment = { e : (
        f'Uiso of the {site[e]} in two refinements of spinels with some Mg'
        ' and Al exchanged (inversion 0.24 and 0.32), so with mixed'
        ' occupancy of the cation sites: Carbonin et al. 2002 (COD 9007115,'
        ' X-ray, single crystal, 298 K) and Peterson et al. 1991 (COD'
        ' 9001364, neutron time-of-flight, powder, 293 K), uncertainties not'
        f' in the CIF files: {meas( e )} Aa^2. {fn} gives {mpd[e]:.4f} Aa^2'
        ' at 293 K (' + ' and '.join( rel( mpd[e], d[e] )
                                      for d in measured.values() )
        + f'), {oclimax} {m[e]:.4f} Aa^2 (' + ' and '.join(
            rel( m[e], d[e] ) for d in measured.values() ) + ').'
        f' Not shown: the X-ray Ueq of {YAMANAKA} from 20 to 1660 C, which'
        ' are 1.7 to 2.8 times the msd of the curves and about twice these'
        ' Uiso at 20 C.' )
        for e in elements }
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "carbonin2002_mgal2o4_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "peterson1991_mgal2o4_{e.lower()}"
element = "{e}"

''' for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity measured
# by Klemme and Ahrens 2007 and King 1955, that of NIST-JANAF, the measured
# entropy, and the displacements of two refinements of inverted spinels.

[[datafile]]
file = "{fn_oclimax}"
label = "curves of NCrystal 4.4.6"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 4
xmax = {tmax:.0f}

[[plot.data]]
literature = "klemme2007_mgal2o4"
divide_by = 7
gamma = [0, 0]

[[plot.data]]
literature = "king1955_mgal2o4"
divide_by = 7
gamma = [0, 0]

[[plot.data]]
literature = "janaf_al089_mgal2o4"
divide_by = 7
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 310

[[plot.data]]
literature = "klemme2007_mgal2o4_entropy"
divide_by = 7
gamma = [0, 0]

[[plot.data]]
literature = "king1955_mgal2o4_entropy"
divide_by = 7
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( vdos_reason )}
'''

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, the data of Klemme and Ahrens 2007, King 1955,
    # NIST-JANAF and of two refinements, and the data file with the curves
    # of NCrystal 4.4.6.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_oclimax )
    kref = { 'authors' : [ 'S.Klemme', 'M.Ahrens' ], 'title' :
             'Low-temperature heat capacities of MgAl2O4 and spinels of the'
             ' MgCr2O4-MgAl2O4 solid solution', 'publication' : 'Physics and'
             ' Chemistry of Minerals 34 (2007) 59-72', 'year' : 2007,
             'doi' : '10.1007/s00269-006-0128-4' }
    gref = { 'authors' : [ 'E.G.King' ], 'title' : 'Heat capacities at low'
             ' temperatures and entropies at 298.16 K of crystalline calcium'
             ' and magnesium aluminates', 'publication' : 'The Journal of'
             ' Physical Chemistry 59 (1955) 218-219', 'year' : 1955,
             'doi' : '10.1021/j150525a005' }
    T, cp = klemme()
    s0, u0 = klemme_s298()
    ksample = ( ' of synthetic polycrystalline MgAl2O4 (annealed at 973 K and'
                ' quenched, degree of Mg-Al inversion not measured) per mol of'
                ' MgAl2O4, by quasi-adiabatic step-heating calorimetry' )
    compare.export_literature(
        'klemme2007_mgal2o4', kref, 'Heat capacity Cp' + ksample + ', all'
        f' points of the MgAl2O4 columns of Table 1, {T[0]:g} to {T[-1]:g} K,'
        ' in the order printed. Stated uncertainty 0.5%. About a smooth curve'
        ' the points scatter by 7% (rms) below 8 K, where they lie above a'
        ' T^3 law, 2% from 8 to 16 K and up to 1.5% above 90 K.',
        'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : cp.tolist() } ] )
    compare.export_literature(
        'klemme2007_mgal2o4_entropy', kref, 'Entropy S298' + ksample + ','
        ' from the integrated Cp/T with a T^3 law below the data (Table 3).',
        'entropy', [ { 'temperatures_K' : [ 298.15 ],
                       's_J_per_K_mol' : [ s0 ],
                       's_err_J_per_K_mol' : [ u0 ] } ] )
    Tk, cpk, sk, uk = king()
    gsample = ( ' of synthetic MgAl2O4 (heated at 1480-1500 C, degree of Mg-Al'
                ' inversion not measured) per mol of MgAl2O4, by adiabatic'
                ' calorimetry, converted from defined calories (4.1840 J) to'
                ' J' )
    compare.export_literature(
        'king1955_mgal2o4', gref, 'Heat capacity Cp' + gsample + ', all'
        f' measured points of Table I, {Tk[0]:g} to {Tk[-1]:g} K (the value'
        ' at 298.16 K in parentheses left out).', 'heat_capacity',
        [ { 'temperatures_K' : Tk.tolist(),
            'cp_J_per_K_mol' : [ round( x, 3 ) for x in cpk ] } ] )
    compare.export_literature(
        'king1955_mgal2o4_entropy', gref, 'Entropy S(298.16 K)' + gsample
        + ', from the measured points above 51 K and extrapolated below with'
        ' a sum of Debye and Einstein functions fitted to them (0.32 of 19.26'
        ' cal/(K mol), Table II).', 'entropy',
        [ { 'temperatures_K' : [ 298.16 ],
            's_J_per_K_mol' : [ round( sk, 2 ) ],
            's_err_J_per_K_mol' : [ round( uk, 2 ) ] } ] )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table Al-089 (magnesium'
             ' aluminum oxide)', 'publication' : 'Journal of Physical and'
             ' Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, _ = compare.janaf( janaf_table, tmin = 100 )
    sel = T <= 1000
    compare.export_literature(
        'janaf_al089_mgal2o4', jref, 'Heat capacity Cp of crystalline'
        f' MgAl2O4 per mol of MgAl2O4, from 100 to {T[sel][-1]:g} K, from'
        ' table Al-089 of NIST-JANAF. An evaluation of calorimetry, so shown'
        ' as calculated.', 'heat_capacity',
        [ { 'temperatures_K' : T[sel].tolist(),
            'cp_J_per_K_mol' : cp[sel].tolist() } ], calculated = True )
    refs = {
        'cod_9007115.cif' : ( 'carbonin2002_mgal2o4', {
            'authors' : [ 'S.Carbonin', 'F.Martignago', 'G.Menegazzo',
                          'A.Dal Negro' ], 'title' : 'X-ray single-crystal'
            ' study of spinels: in situ heating', 'publication' : 'Physics'
            ' and Chemistry of Minerals 29 (2002) 503-514', 'year' : 2002,
            'doi' : '10.1007/s00269-002-0262-6' },
            ' from X-ray diffraction on a single crystal of synthetic spinel'
            ' at 298 K (the first step of a heating run), with inversion 0.24'
            ' (occupancy of the tetrahedral site Mg 0.757, Al 0.243), as'
            ' given in COD entry 9007115 (without uncertainties).' ),
        'cod_9001364.cif' : ( 'peterson1991_mgal2o4', {
            'authors' : [ 'R.C.Peterson', 'G.A.Lager', 'R.L.Hitterman' ],
            'title' : 'A time-of-flight neutron powder diffraction study of'
            ' MgAl2O4 at temperatures up to 1273 K', 'publication' :
            'American Mineralogist 76 (1991) 1455-1458', 'year' : 1991,
            'url' : 'http://www.minsocam.org/ammin/AM76/AM76_1455.pdf' },
            ' from the Rietveld refinement of time-of-flight neutron powder'
            ' diffraction on spinel (sample W) at 293 K, with inversion 0.32'
            ' (occupancy of the tetrahedral site Mg 0.68, Al 0.32), as given'
            ' in COD entry 9001364 (without uncertainties).' ) }
    what = { 'Mg' : 'the tetrahedral site (8a, mostly Mg)',
             'Al' : 'the octahedral site (16d, mostly Al)', 'O' : 'O' }
    for name, ( ident, r, how ) in refs.items():
        u = cif_uiso( name )
        for e in elements:
            compare.export_literature(
                f'{ident}_{e.lower()}', r, 'Mean squared displacement'
                f' (Uiso) of {what[e]} in MgAl2O4' + how, 'msd',
                [ { 'temperatures_K' : [ refinements[name] ],
                    'msd_AA2' : [ u[e] ] } ] )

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
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
    for e, v in d['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd( plt )
    plot_lowenergy( plt )
    elastic_numbers()
    yamanaka_numbers()
    plot_cv()
    plot_klemme( plt )
    print_klemme()
    gamma_numbers()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
