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
# VDOS curves (of the data file, of phonondb and of the Materials Project),
# VDOS of O along the principal axes of its displacements, msd against the
# temperature factors refined from neutron diffraction (Igawa et al. 1993,
# Igawa and Ishii 2001) and others, principal msd of O, entropy against
# NIST-JANAF (tetragonal phase), phonon branches against the Raman and
# infrared frequencies quoted by Kuwabara et al. 2005, and cross sections of
# the data file and of the proposed one (uij of O). Also the files for
# ncrystal-datalib: validation plots, the data behind them and the candidate
# data files.

import csv
import functools
import json

import NCrystal as NC
import numpy as np
from produce import fn, mp_cell, phonondb_cell, phonondb_url, uij_O, variants

from ncdataprep import compare, matutils, phonons, plots

elements = ( 'Zr', 'O' )
INVCM = 0.12398419843320026 # meV per cm-1
THZ = 4.135667696 # meV per THz
janaf_table = 'O-052'
t_janaf = ( 1500.0, 2600.0 ) # tetragonal range of NIST-JANAF O-052 used
calcs = { 'phonondb' : 'phonondb_mp-2574_phonopy_params.yaml.xz',
          'mp' : 'mp-2574_force_constants.json.xz' }

def out( name ):
    return matutils.subdir( 'output' ) / name

def files():
    return ( ( f'NCrystal {matutils.release_version()}',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (uij of O added)', out( fn ) ) )

def vdos_files():
    # The VDOS candidates: the proposed file keeps the curves of NCrystal
    # 4.4.6 (the same msd, Cv and entropy).
    return ( ( compare.proposed( 'phonondb 2018, OCLIMAX (Ramic), as NCrystal'
                                 f' {matutils.release_version()}' ),
               out( fn ) ),
             ( compare.candidate( 'phonondb mp-2574 (PBEsol, with LO-TO)' ),
               out( variants['phonondb'] ) ),
             ( compare.candidate( 'Materials Project mp-2574 (pheasy, with'
                                  ' LO-TO)' ),
               out( variants['mp'] ) ) )

def read_csv( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    return list( csv.DictReader( lines ) )

def num( v ):
    return float( v ) if v.strip() else None

@functools.cache
def ph_results():
    return json.loads( out( 'phonons.json' ).read_text() )

def igawa1993():
    # Igawa et al. 1993, model with anisotropic temperature factors
    # (neutron powder diffraction at room temperature): {quantity: (value,
    # error or None)}.
    return { r['quantity'] : ( float( r['value'] ), num( r['err'] ) )
             for r in read_csv( 'igawa1993_table1.csv' ) }

def igawa1993_uij( err = False ):
    # U (Aa^2, CIF convention) from the betas of Igawa et al. 1993,
    # U_ij = beta_ij / (2 pi^2 a*_i a*_j), for Zr and O (err: their
    # uncertainties, from those of the betas, read as absolute).
    d = igawa1993()
    a, c = 10 * d['a_nm'][0], 10 * d['c_nm'][0]
    L = { 1 : a, 2 : a, 3 : c }
    k = 1 if err else 0
    res = {}
    for el in elements:
        res[el] = { f'U{i}{j}' : d[f'{el}_b{i}{j}'][k] * L[i] * L[j]
                    / ( 2 * np.pi**2 ) for i, j in ( ( 1, 1 ), ( 2, 2 ),
                                                     ( 3, 3 ), ( 1, 3 ) )
                    if f'{el}_b{i}{j}' in d }
    return res

def igawa2001():
    return [ { k : num( v ) for k, v in r.items() }
             for r in read_csv( 'igawa2001_table1.csv' ) ]

def measured_b( el ):
    # Temperature factors B (Aa^2) of el refined from neutron powder
    # diffraction: Igawa et al. 1993 (room temperature, as 298 K) and Igawa
    # and Ishii 2001: (T, B, error or None).
    d = igawa1993()[f'{el}_B']
    return ( ( 298.0, *d ), *( ( r['T_K'], r[f'{el}_B'],
                                  r.get( f'{el}_B_err' ) )
                                for r in igawa2001() ) )

T_BOYSEN_MIN = 1190 # lowest temperature used of Boysen et al. 1991 (see boysen)

def boysen():
    # Tetragonal ZrO2 of Boysen et al. 1991 (neutron powder diffraction on
    # cooling, deposited supplement): {el: [(T, U, U_err, B, B_err)]}, U the
    # displacements (Aa^2) along a, b and c of the primitive cell (a = A /
    # sqrt(2), the cell of the data file, the same axes for O at
    # (0,1/2,0.203)) from the beta_ij, B the isotropic temperature factor
    # (Aa^2). Not below 1190 K: at 1150 and 1100 K the tetragonal phase is
    # the minority, with large uncertainties and a negative B22 of O.
    lat = { r['T'] : ( float( r['a'] ) / np.sqrt( 2 ), float( r['c'] ) )
            for r in read_csv( 'boysen1991_lattice_tetragonal.csv' ) }
    b = { ( r['site'], r['T'] ) : ( float( r['B'] ), float( r['B_sd'] ) )
          for r in read_csv( 'boysen1991_positions_tetragonal.csv' ) }
    res = { el : [] for el in elements }
    for r in read_csv( 'boysen1991_tempfactors_tetragonal.csv' ):
        if int( r['T'] ) < T_BOYSEN_MIN:
            continue
        a, c = lat[r['T']]
        L2 = np.array( [ a * a, a * a, c * c ] ) / ( 2 * np.pi**2 )
        U = L2 * [ float( r[f'B{i}{i}'] ) for i in ( 1, 2, 3 ) ]
        E = L2 * [ float( r[f'B{i}{i}_sd'] ) for i in ( 1, 2, 3 ) ]
        res[r['site']].append( ( float( r['T'] ), U, E,
                                 *b[( r['site'], r['T'] )] ) )
    return { el : sorted( v, key = lambda x : x[0] ) for el, v in res.items() }

@functools.cache
def zr_uij_effect():
    # Largest change of the coherent elastic cross section at 293.15 K below
    # 6 Aa when the proposed file gets a uij of Zr of the mean shape of
    # Boysen et al. 1991 (U33/U11), that ratio, and the changes of F^2 of
    # single reflections: {dmin: largest |change|} and [(hkl, d, change)]
    # of those with d > 0.55 Aa changed by more than 20%.
    k = float( np.mean( [ r[1][2] / r[1][0] for r in boysen()['Zr'] ] ) )
    text = out( fn ).read_text().replace(
        '\n  Zr 0 0 0\n', f'\n  Zr 0 0 0 uij 1 1 {k:.3f} 0 0 0\n' )
    assert 'Zr 0 0 0 uij' in text
    NC.registerInMemoryFileData( 'zr_uij.ncmat', text )
    wl = np.linspace( 0.3, 6.0, 1141 )
    x0, x1 = ( NC.load( f'{f};temp=293.15K;comp=coh_elas' ).scatter.xsect(
        wl = wl ) for f in ( out( fn ), 'zr_uij.ncmat' ) )
    sel = x0 > 0
    f2 = [ { tuple( h.hkl_label ) : ( h.d, h.f2 ) for h in NC.createInfo(
        f'{f};temp=293.15K' ).hklObjects() }
           for f in ( out( fn ), 'zr_uij.ncmat' ) ]
    ch = [ ( h, d, f2[1][h][1] / f - 1 ) for h, ( d, f ) in f2[0].items()
           if h in f2[1] and f > 0 ]
    dmax = { dmin : max( abs( c ) for _, d, c in ch if d > dmin )
             for dmin in ( 1.0, 0.75 ) }
    big = sorted( ( x for x in ch if x[1] > 0.55 and abs( x[2] ) > 0.2 ),
                  key = lambda x : -x[1] )
    return float( np.abs( x1[sel] / x0[sel] - 1 ).max() ), k, dmax, big

def frey_ratios():
    # U33/U11 of Zr and U11 : U22 : U33 of O of the tetragonal phase in
    # Frey et al. 1990 (neutron powder diffraction on heating, deposited
    # supplement), from 1545 K, with the cell of the nearest temperature of
    # its lattice table (the labels of its tables differ): {el: [(T, ratios)]}.
    lat = [ ( float( r['T_K'] ), float( r['a'] ) / np.sqrt( 2 ),
              float( r['c'] ) )
            for r in read_csv( 'frey1990_lattice_tetragonal.csv' ) ]
    def cell( t ):
        return min( lat, key = lambda x : abs( x[0] - t ) )[1:]
    res = { 'Zr' : [], 'O' : [] }
    for el, tk in ( ( 'O', 'T_label_K' ), ( 'Zr', 'T_K' ) ):
        for r in read_csv( f'frey1990_tempfactors_tetragonal_{el}.csv' ):
            t = float( r[tk] )
            if t < 1545:
                continue
            a, c = cell( t )
            U = [ float( r['b11'] ) * a * a, float( r['b22'] ) * a * a,
                  float( r['b33'] ) * c * c ]
            res[el].append( ( t, [ x / U[1 if el == 'O' else 0]
                                   for x in U ] ) )
    return res

def cif_b( name ):
    # B (or 8 pi^2 Uiso) of the sites of a CIF file of input/, by element.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = next( i for i, ln in enumerate( lines )
              if ln.strip() == '_atom_site_label' )
    keys = []
    while lines[i].strip().startswith( '_atom_site' ):
        keys.append( lines[i].strip() )
        i += 1
    res = {}
    while i < len( lines ) and lines[i].strip() and not lines[i].startswith(
            ( 'loop_', '_' ) ):
        v = dict( zip( keys, lines[i].split(), strict = True ) )
        el = v.get( '_atom_site_type_symbol', v['_atom_site_label'] )
        el = el.rstrip( '0123456789+-' )
        if '_atom_site_B_iso_or_equiv' in v:
            res[el] = float( v['_atom_site_B_iso_or_equiv'].split( '(' )[0] )
        else:
            res[el] = 8 * np.pi**2 * float( v['_atom_site_U_iso_or_equiv'] )
        i += 1
    return res

def quoted( entry, sym ):
    # A frequency as quoted by Kuwabara et al. (e.g. "269 (Eg)" or "232
    # (LO)"): (assignment, cm-1), the assignment that of the row unless one
    # is in brackets.
    v = entry.split()
    return ( v[1].strip( '()' ) if len( v ) > 1 else sym ), float( v[0] )

raman_sources = { 'c' : 'Merle et al. 2002', 'd' : 'Bouvier and Lucazeau'
                  ' 2000', 'e' : 'Kjerulf-Jensen et al. 1996' }
raman_original = {
    'c' : 'Merle et al., Phys. Rev. B 65 (2002) 144302',
    'd' : 'Bouvier and Lucazeau, J. Phys. Chem. Solids 61 (2000) 569',
    'e' : 'Kjerulf-Jensen et al., Proceedings of the Second European Solid'
          ' Oxide Fuel Cell Forum (1996), vol. 2, p. 647' }

def raman():
    # Raman frequencies (cm-1) of tetragonal ZrO2 as quoted by Kuwabara et
    # al. 2005 (Table III, experimental columns c, d and e): {column:
    # [(assignment, cm-1)]}.
    res = { k : [] for k in raman_sources }
    for r in read_csv( 'kuwabara2005_table3.csv' ):
        for k, v in res.items():
            v.append( quoted( r[f'expt_{k}'], r['present_sym'] ) )
    return res

def infrared():
    # Infrared frequencies (cm-1) of tetragonal ZrO2 of Pecharroman et al.
    # 1996 as quoted by Kuwabara et al. 2005 (Table II, column d): [(TO
    # assignment, TO, LO)], the LO of the row after each TO.
    rows = read_csv( 'kuwabara2005_table2.csv' )
    res = []
    for r, nxt in zip( rows[::2], rows[1::2], strict = True ):
        sym, to = quoted( r['expt_d'], r['present_sym'] )
        lab, lo = quoted( nxt['expt_d'], '' )
        assert lab == 'LO'
        res.append( ( sym, to, lo ) )
    return res

@functools.cache
def phonopy_obj( name, nac = True ):
    f = matutils.subdir( 'input' ) / calcs[name]
    ph = phonons.load( f ) if name == 'phonondb' else phonons.load_mp( f )
    if not nac:
        ph.nac_params = None
    return ph

@functools.cache
def gamma_modes( name ):
    # Modes at Gamma (cm-1) by irreducible representation, without the
    # non-analytic term: [(label, cm-1)] in order of frequency, acoustic
    # modes left out.
    ph = phonopy_obj( name, nac = False )
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-3 )
    ir = ph.irreps
    return [ ( lab, float( ir.frequencies[b[0]] ) * THZ / INVCM )
             for b, lab in zip( ir.band_indices, ir._ir_labels, strict = True )
             if lab is not None ]

def in_order( modes, ref ):
    # Pairs of calculated and measured modes [(label, cm-1)] in order of
    # frequency, of the symmetries of ref (the assignments of the measured
    # modes differ between sources): (calculated label, cm-1, measured
    # label, cm-1).
    syms = { s for s, _ in ref }
    a = sorted( ( m for m in modes if m[0] in syms ), key = lambda m: m[1] )
    b = sorted( ref, key = lambda m: m[1] )
    return [ ( *x, *y ) for x, y in zip( a, b, strict = True ) ]

def lo_modes( name = 'phonondb' ):
    # LO frequencies (cm-1) of the Eu modes of a calculation with the
    # non-analytic term: the limits at Gamma along a which are not among the
    # frequencies at q=0.
    g = ph_results()[name]['gamma_THz']
    f0 = np.array( g[0] )
    return [ f * THZ / INVCM for f in g[1] if np.abs( f0 - f ).min() > 0.02 ]

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{files()[0][1]};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    mu = NC.load( f'{files()[1][1]};temp=293.15K;comp=bragg' )
    curves = [ ( 'data file, COD 2300612 (Lutterotti and Scardi 1990)', m,
                 '-' ),
               ( 'proposed file (uij of O)', mu, '-' ),
               ( 'COD 1539831 (Bondars et al. 1995)',
                 cif( 'cod_1539831.cif' ), ':' ),
               ( 'COD 1526427 (Igawa and Ishii 2001, 773 K)',
                 cif( 'cod_1526427.cif' ), ':' ),
               ( 'COD 9015117 (Howard et al. 1988, Y-doped)',
                 plots.bragg_from_cif( inp / 'cod_9015117.cif', m.info,
                                       permissive = True ), '-.' ),
               ( 'mp-2574 (DFT)', cif( 'mp-2574.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.5, 2401 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = m.scatter.xsect( wl = wl )
    for lbl, x, ls in curves:
        y = x.scatter.xsect( wl = wl )
        axs[0].plot( wl, y, ls, lw = 1, label = lbl )
        axs[1].plot( wl, y - ref, ls, lw = 1 )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[1].set_ylabel( 'minus data file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[0].set_title( 'ZrO2 (tetragonal) at 293.15 K, structures compared' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    vf = vdos_files()
    E_mp, g_mp, _ = compare.mp_phonon_dos( 2574 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    sty = compare.styles( [ lb for lb, _ in vf ] )
    E = np.linspace( 0, 0.095, 951 )
    for ( lbl, f ), st in zip( vf, sty, strict = True ):
        g = {}
        for ax, el in zip( axs[:2], elements, strict = True ):
            Ee, ge = compare.full_vdos( f, el )
            ax.plot( 1e3 * Ee, ge / 1e3, label = lbl, **st )
            g[el] = np.interp( E, Ee, ge, right = 0 )
        axs[2].plot( 1e3 * E, ( g['Zr'] + 2 * g['O'] ) / 3e3, **st )
    axs[2].plot( 1e3 * E_mp, g_mp / 1e3, 'k:', lw = 1,
                 label = 'total DOS given by the Materials Project' )
    for ax, t in zip( axs, ( *elements, 'total (1/3 Zr + 2/3 O)' ),
                      strict = True ):
        ax.set_title( t, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[2].legend( frameon = False, fontsize = 7 )
    axs[2].set_xlabel( 'Energy [meV]' )
    axs[2].set_xlim( 0, 95 )
    plots.save( fig, 'vdos.svg' )

def axis_curves( name ):
    # VDOS of O along the principal axes of its displacements (columns
    # O[...] of output/vdos_<name>.txt): {axis: (E in eV, density)}.
    f = out( f'vdos_{name}.txt' )
    keys = next( ln for ln in f.read_text().splitlines()
                 if ln.startswith( '# Columns:' ) ).split()[3:]
    data = np.loadtxt( f )
    return { k : ( data[:, 0], data[:, i + 1] )
             for i, k in enumerate( keys ) if k.startswith( 'O[' ) }

def plot_axes( plt ):
    # VDOS of O along the principal axes of its displacements (a, b and c of
    # the cell of the data file for the site at (0,1/2,0.203)), and the
    # principal msd of O against the temperature.
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.4 ),
                             layout = 'constrained' )
    for name, ls in ( ( 'phonondb', '-' ), ( 'mp', '--' ) ):
        res = ph_results()[name]
        U = { a['name'] : a['U'] for a in res['sites']['O']['axes'] }
        for i, ( k, ( E, g ) ) in enumerate( sorted(
                axis_curves( name ).items() ) ):
            axs[0].plot( 1e3 * E, g / 1e3, ls, color = f'C{i}', lw = 1,
                         label = f'{k}, {name} (U = {U[k]:.5f} Aa^2 at'
                         ' 293 K)' )
            pm = res['principal_msd']
            T = [ float( t ) for t in pm ]
            axs[1].plot( T, [ pm[t]['axes']['O'][k] for t in pm ], ls,
                         marker = 'o', ms = 3, color = f'C{i}', lw = 1,
                         label = f'{k}, {name}' )
    s = 8 * np.pi**2
    for el, mk in ( ( 'O', 'ko' ), ):
        tb = np.array( [ x[:2] for x in measured_b( el ) ] )
        axs[1].plot( tb[:, 0], tb[:, 1] / s, mk, mfc = 'none', ms = 5,
                     label = compare.measured( 'B/(8 pi^2) of O, Igawa et'
                                               ' al. 1993 and 2001' ) )
    rows = boysen()['O']
    for i, ( k, j ) in enumerate( ( ( 'O[001]', 2 ), ( 'O[010]', 1 ),
                                    ( 'O[100]', 0 ) ) ):
        axs[1].errorbar( [ r[0] for r in rows ], [ r[1][j] for r in rows ],
                         [ r[2][j] for r in rows ], fmt = 's',
                         color = f'C{i}', mfc = 'none', ms = 4,
                         label = compare.measured( f'{k}, Boysen et al.'
                                                   ' 1991' ) )
    axs[0].set_xlabel( 'Energy [meV]' )
    axs[0].set_ylabel( 'VDOS of O along the axis [1/meV]' )
    axs[0].set_xlim( 0, 95 )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylabel( 'msd of O along the axis [Aa^2]' )
    axs[1].set_xlim( 0, 2000 )
    axs[1].set_ylim( 0, None )
    axs[1].legend( frameon = False, fontsize = 6, ncols = 2 )
    plots.save( fig, 'uij.svg' )

def plot_msd( plt ):
    T = np.linspace( 10, 2000, 100 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    others = { 'COD 2300612 (Lutterotti and Scardi 1990, X-ray, 9 nm)' :
               ( 293.0, cif_b( 'cod_2300612.cif' ), 's' ),
               'COD 9015117 (Howard et al. 1988, Y-doped)' :
               ( 295.0, cif_b( 'cod_9015117.cif' ), 'D' ) }
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    sty = compare.styles( [ lb for lb, _ in vf ] )
    s = 8 * np.pi**2
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        first = k == 0
        for ( lbl, _ ), m, st in zip( vf, msd, sty, strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if first
                     else None, **st )
        mb = measured_b( el )
        for sel, mk, src in ( ( mb[:1], 'o', 'Igawa et al. 1993 (neutron)' ),
                              ( mb[1:], '^', 'Igawa and Ishii 2001'
                                ' (neutron)' ) ):
            t = [ x[0] for x in sel ]
            b = np.array( [ x[1] for x in sel ] ) / s
            e = [ ( x[2] or 0.0 ) / s for x in sel ]
            ax.errorbar( t, b, e, fmt = mk, color = 'k', ms = 4,
                         label = compare.measured( src ) if first else None )
        rows = boysen()[el]
        ax.errorbar( [ r[0] for r in rows ], [ r[3] / s for r in rows ],
                     [ r[4] / s for r in rows ], fmt = 's', color = 'k',
                     mfc = 'none', ms = 4, label = compare.measured(
                         'Boysen et al. 1991 (neutron)' ) if first else None )
        for lbl, ( t, b, mk ) in others.items():
            ax.plot( [ t ], [ b[el] / s ], mk, color = '0.4', mfc = 'none',
                     ms = 4, label = compare.measured( lbl ) if first
                     else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 2000 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def janaf_tetragonal():
    # Temperatures, Cp and S (per mol ZrO2) of NIST-JANAF O-052 for the
    # tetragonal phase (phase II).
    return compare.janaf( janaf_table, tmin = t_janaf[0], tmax = t_janaf[1] )

def entropy_dev( f ):
    # Entropies of a data file (J/(K mol ZrO2)) at the temperatures of
    # janaf_tetragonal, and the relative change of the phonon energies
    # implied by the NIST-JANAF entropies (compare.softening_file), positive
    # where those are lower.
    T, _, S = janaf_tetragonal()
    return ( 3 * compare.entropy_file( f, T ),
             compare.softening_file( f, T, S / 3 ) )

def plot_entropy( plt ):
    T, _, S = janaf_tetragonal()
    vf = vdos_files()
    Tc = np.linspace( 1000, 2700, 86 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _ in vf ] ),
                               strict = True ):
        axs[0].plot( Tc, 3 * compare.entropy_file( f, Tc ), label = lbl,
                     **st )
        axs[1].plot( T, 100 * entropy_dev( f )[1], marker = 'o', ms = 3,
                     **st )
    axs[0].plot( T, S, 'ko', ms = 3, label = compare.measured(
        'NIST-JANAF O-052, tetragonal phase' ) )
    axs[0].set_ylabel( 'Entropy [J/(K mol ZrO2)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( Tc[0], Tc[-1] )
    plots.save( fig, 'entropy.svg' )

# Directions of the dispersion plots: wave vector at xi=1 (reciprocal
# lattice units of the tetragonal cell) and the largest xi. The cells of
# phonondb and the Materials Project have the axes of the data file but for
# a and b swapped and c reversed, which leaves these directions equivalent.
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), 0.5 ),
               'Gamma-M' : ( ( 1, 1, 0 ), 0.5 ),
               'Gamma-Z' : ( ( 0, 0, 1 ), 0.5 ) }

@functools.cache
def bands( name ):
    # Branches (THz) along the directions, xi in steps of 0.01, followed
    # through crossings by phonopy's band connection (eigenvector overlap).
    # At xi=0 the limit along the direction (LO split from TO with the
    # non-analytic term, which both calculations have).
    ph = phonopy_obj( name )
    res = {}
    for dn, ( h, xmax ) in directions.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        q = np.outer( np.maximum( xi, 1e-4 ), h )
        ph.run_band_structure( [ q ], is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        res[dn] = { 'xi' : xi.tolist(), 'branches' : f.T,
                    'max_second_difference' : float( np.abs( np.diff(
                        f, 2, axis = 0 ) ).max() ) }
    return res

calc_labels = { 'phonondb' : 'phonondb mp-2574 (PBEsol, with LO-TO)',
                'mp' : 'Materials Project mp-2574 (pheasy, with LO-TO)' }

def plot_dispersion( plt ):
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 4.4 ), sharey = True,
                             layout = 'constrained' )
    for name, st in ( ( 'phonondb', { 'color' : 'C3', 'lw' : 1.0 } ),
                      ( 'mp', { 'color' : 'C0', 'lw' : 0.8,
                                'ls' : '--' } ) ):
        lbl = compare.candidate( calc_labels[name] )
        for ax, ( dn, d ) in zip( axs, bands( name ).items(), strict = True ):
            for i, br in enumerate( d['branches'] ):
                ax.plot( d['xi'], THZ * np.asarray( br ),
                         label = lbl if i == 0 and dn == 'Gamma-X' else None,
                         **st )
            ax.set_title( dn, loc = 'left' )
            ax.set_xlim( 0, d['xi'][-1] )
            ax.set_xlabel( 'xi' )
    for k, mk in zip( raman_sources, 'osD', strict = True ):
        f = [ x for _, x in raman()[k] ]
        axs[0].plot( [ 0 ] * len( f ), INVCM * np.array( f ), mk, color = 'k',
                     mfc = 'none', ms = 5, clip_on = False,
                     label = compare.measured(
                         f'Raman, {raman_sources[k]}' ) )
    ir = infrared()
    axs[0].plot( [ 0 ] * len( ir ), [ INVCM * to for _, to, _ in ir ], 'kx',
                 ms = 5, clip_on = False, label = compare.measured(
                     'infrared TO, Pecharroman et al. 1996' ) )
    axs[0].plot( [ 0 ] * len( ir ), [ INVCM * lo for _, _, lo in ir ], 'k+',
                 ms = 6, clip_on = False, label = compare.measured(
                     'infrared LO, Pecharroman et al. 1996' ) )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 95 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def xs_numbers( t ):
    # Coherent elastic and total cross sections of the data file and the
    # proposed one at temperature t (text, e.g. '293.15K'), below 6 Aa.
    wl = np.linspace( 0.3, 6.0, 1141 )
    el = [ NC.load( f'{f};temp={t};comp=coh_elas' ).scatter.xsect( wl = wl )
           for _, f in files() ]
    xs = [ compare.total_xs( NC.load( f'{f};temp={t}' ), wl )
           for _, f in files() ]
    sel = el[0] > 0
    r, rt = el[1][sel] / el[0][sel] - 1, xs[1] / xs[0] - 1
    return { 'el_min' : r.min(), 'el_max' : r.max(),
             'el_rms' : float( np.sqrt( np.mean( r**2 ) ) ),
             'tot_min' : rt.min(), 'tot_max' : rt.max() }

def plot_xs( plt ):
    # Total and coherent elastic cross sections of the data file and the
    # proposed one, at 293.15 and 20 K, and their ratios.
    wl = np.linspace( 0.3, 8.0, 1541 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '20K' ) ):
        xs, el = [], []
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
            xs.append( compare.total_xs( NC.load( f'{f};temp={t}' ), wl ) )
            el.append( NC.load( f'{f};temp={t};comp=coh_elas' )
                       .scatter.xsect( wl = wl ) )
            axs[0].plot( wl, xs[-1], ls, color = f'C{i}', lw = 1,
                         label = f'{lbl}, {t}' )
        sel = el[0] > 0
        axs[1].plot( wl[sel], el[1][sel] / el[0][sel] - 1, color = f'C{i}',
                     lw = 1, label = t )
        axs[2].plot( wl, xs[1] / xs[0] - 1, color = f'C{i}', lw = 1,
                     label = t )
        n = xs_numbers( t )
        print( f'{t}: proposed/NCrystal 4.4.6 - 1 below 6 Aa: coherent elastic'
               f' {n["el_min"]:+.4f} to {n["el_max"]:+.4f} (rms'
               f' {n["el_rms"]:.4f}), total {n["tot_min"]:+.4f} to'
               f' {n["tot_max"]:+.4f}' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Coherent elastic,\nproposed / NCrystal 4.4.6 - 1' )
    axs[2].set_ylabel( 'Total,\nproposed / NCrystal 4.4.6 - 1' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.legend( frameon = False, fontsize = 7 )
    axs[2].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[2].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'xs.svg' )

def low_share( f, el, e0 = 0.0115, t = 293.15 ):
    # Share of the msd of el at t from phonons below e0 (eV) for the VDOS of
    # a data file (weight g(E)/E coth(E/2kT)).
    E, g = compare.full_vdos( f, el )
    E, g = E[1:], g[1:]
    w = g / E / np.tanh( E / ( 2 * compare.KB * t ) )
    return float( np.trapezoid( np.where( e0 > E, w, 0 ), E )
                  / np.trapezoid( w, E ) )

def zr_element_data():
    # Free-atom cross sections of Zr in NCrystal against those measured by
    # Koester et al. 1981 at 1.26 and 5.19 eV (EXFOR 21842023, 21842032).
    zr = NC.atomDB( 'Zr' )
    res = []
    for sub, kind in ( ( '21842032', 'scattering' ), ( '21842023',
                                                       'total' ) ):
        E, y, _ = compare.exfor( sub )
        for e, v in zip( E, y, strict = True ):
            nc = zr.freeScatteringXS() + ( zr.captureXS() * np.sqrt(
                0.0253 / e ) if kind == 'total' else 0.0 )
            res.append( ( kind, float( e ), float( v ), nc ) )
    return res

def check_uij():
    # Structure factors of the proposed file against an independent sum
    # with the uij of O (operations of spglib's Hall number 420, P4_2/nmc
    # origin choice 1).
    dev, n = compare.check_uij( out( fn ), [
        ( 'O', ( 0, 0.5, 0.203 ), uij_O() ),
        ( 'Zr', ( 0, 0, 0 ), [ 1, 1, 1, 0, 0, 0 ] ) ], 420 )
    print( f'check of the uij of O: largest relative deviation of F^2'
           f' {dev:.1e} ({n} reflections)' )
    assert dev < 1e-6

def summary():
    pr = ph_results()
    for lbl, f in ( *files(), *vdos_files()[1:] ):
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = msd_at( f, 293.15 )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: ' + ', '.join( f'{k} {v:.5f}'
                                         for k, v in msd.items() ) )
        for el in elements:
            E, g = compare.full_vdos( f, el )
            print( f'  {el}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   f' meV, top {1e3 * E[-1]:.2f} meV, share of the msd'
                   f' below 11.5 meV {100 * low_share( f, el ):.1f}%, below'
                   ' 20.3 meV (the lowest Eu mode measured)'
                   f' {100 * low_share( f, el, 0.0203 ):.1f}%' )
        T = ( 20, 50, 100, 200, 298.15 )
        print( '  Cv [J/(K mol ZrO2)] at ' + ', '.join(
            f'{t:g}K {3 * c:.3f}' for t, c in zip(
                T, compare.cv_file( f, T ), strict = True ) ) )
        for t in ( 298, 773, 1473 ):
            m = msd_at( f, t )
            print( f'  msd at {t}K: Zr {m["Zr"]:.5f}, O {m["O"]:.5f}' )
    for k in calcs:
        c = pr[k]['msd_meshes']
        print( f'phonopy {k} (extrapolated): Zr {c["Zr_extrapolated"]:.5f},'
               f' O {c["O_extrapolated"]:.5f}' )
        for s, v in pr[k]['sites'].items():
            ev = sorted( a['U'] for a in v['axes'] )
            print( f'  {s}: principal msd at 293K'
                   f' {" ".join( f"{x:.5f}" for x in ev )}, anisotropy'
                   f' {matutils.anisotropy( ev ):.3f}, uij'
                   f' {[ round( x, 6 ) for x in v["uij"][:3] ]}' )
    print( 'uij of O in the proposed file:', uij_O() )
    for el, u in igawa1993_uij().items():
        print( f'Igawa et al. 1993, {el}: ' + ', '.join(
            f'{k} {v:.5f}({igawa1993_uij( True )[el][k]:.5f})'
            for k, v in u.items() ) )
    for el in elements:
        print( f'measured B of {el}: ' + ', '.join(
            f'{t:g}K {b:.3f} (msd {b / ( 8 * np.pi**2 ):.5f})'
            for t, b, _ in measured_b( el ) ) )
    f0 = out( fn )
    for el, rows in boysen().items():
        for t, U, E, b, _ in rows:
            m = msd_at( f0, t )[el]
            ue = ' '.join( f'{u:.4f}({e:.4f})'
                           for u, e in zip( U, E, strict = True ) )
            print( f'Boysen et al. 1991, {el} at {t:g} K: U11, U22, U33'
                   f' {ue}, Ueq {U.mean():.5f} (B/(8 pi^2)'
                   f' {b / ( 8 * np.pi**2 ):.5f}),'
                   f' {fn} {m:.5f} ({100 * ( U.mean() / m - 1 ):+.0f}%),'
                   f' U11 : U22 : U33 = {U[0] / U[1]:.2f} : 1 :'
                   f' {U[2] / U[1]:.2f}, U33/U11 {U[2] / U[0]:.3f},'
                   f' anisotropy {matutils.anisotropy( U ):.3f}' )
    for el, rows in frey_ratios().items():
        print( f'Frey et al. 1990, {el} ratios: ' + ', '.join(
            f'{t:g} K {":".join( f"{x:.2f}" for x in r )}' for t, r in rows ) )
    ze = zr_uij_effect()
    print( 'largest change of the coherent elastic cross section with a uij'
           f' of Zr (U33/U11 = {ze[1]:.3f}): {ze[0]:.4f}, of F^2 of single'
           ' reflections: ' + ', '.join(
               f'd > {d:g} Aa {100 * c:.1f}%' for d, c in ze[2].items() )
           + ', above 20% (d > 0.55 Aa): ' + ', '.join(
               f'{h} d = {d:.3f} Aa {100 * c:+.0f}%' for h, d, c in ze[3] ) )
    for k in calcs:
        pm = ph_results()[k]['principal_msd']
        print( f'phonopy {k}, O U11 : U22 : U33 (anisotropy): ' + ', '.join(
            f'{t} K {o[0] / o[1]:.2f} : 1 : {o[2] / o[1]:.2f}'
            f' ({matutils.anisotropy( o ):.2f})' for t, o in (
                ( t, [ pm[t]['axes']['O'][f'O[{a}]']
                       for a in ( '100', '010', '001' ) ] ) for t in pm ) ) )
    for k in calcs:
        pm = ph_results()[k]['principal_msd']['1473']['axes']
        print( f'phonopy {k} at 1473 K: ' + ', '.join(
            f'{a} {v:.5f}' for d in pm.values() for a, v in d.items() ) )
    print( 'B of COD 2300612:', cif_b( 'cod_2300612.cif' ),
           'COD 9015117:', cif_b( 'cod_9015117.cif' ) )
    for k in calcs:
        print( f'{k} modes at Gamma [cm-1]: ' + ', '.join(
            f'{s} {f:.1f}' for s, f in gamma_modes( k ) ) )
        for src, ref in raman().items():
            print( f'  against Raman {raman_sources[src]}: ' + ', '.join(
                f'{s} {x:.1f}/{t} {y:g} ({100 * ( x / y - 1 ):+.1f}%)'
                for s, x, t, y in in_order( gamma_modes( k ), ref ) ) )
        ir = [ ( s, to ) for s, to, _ in infrared() ]
        print( '  against infrared TO of Pecharroman et al.: ' + ', '.join(
            f'{s} {x:.1f}/{t} {y:g} ({100 * ( x / y - 1 ):+.1f}%)'
            for s, x, t, y in in_order( gamma_modes( k ), ir ) ) )
    for k in calcs:
        print( f'Eu LO of {k} [cm-1]:',
               [ round( x, 1 ) for x in lo_modes( k ) ],
               'measured LO:', [ lo for *_, lo in infrared() ] )
    T, _, S = janaf_tetragonal()
    for lbl, f in vdos_files():
        s, d = entropy_dev( f )
        print( f'{lbl}: S at {T[0]:g}, {T[5]:g}, {T[-1]:g} K:'
               f' {s[0]:.2f}, {s[5]:.2f}, {s[-1]:.2f} (NIST-JANAF {S[0]:.2f},'
               f' {S[5]:.2f}, {S[-1]:.2f}), phonon energies from entropy'
               f' {100 * d[0]:+.2f}%, {100 * d[5]:+.2f}%, {100 * d[-1]:+.2f}%' )
    for kind, e, v, nc in zr_element_data():
        print( f'Zr {kind} at {e:g} eV: Koester et al. {v:.3f} b, NCrystal'
               f' free atom {nc:.3f} b ({100 * ( nc / v - 1 ):+.2f}%)' )
    print( 'bands, largest second difference [THz]:', {
        k : max( d['max_second_difference'] for d in bands( k ).values() )
        for k in calcs } )

def pct( x ):
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

refs = {
    'janaf' : ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables,'
                   ' Fourth Edition, table O-052 (zirconium oxide)',
                   'Journal of Physical and Chemical Reference Data,'
                   ' Monograph 9 (1998)', 1998, '10.18434/T42S31' ),
    'igawa1993' : ref( [ 'N.Igawa', 'Y.Ishii', 'T.Nagasaki', 'Y.Morii',
                         'S.Funahashi', 'H.Ohno' ], 'Crystal structure of'
                       ' metastable tetragonal zirconia by neutron powder'
                       ' diffraction study', 'Journal of the American Ceramic'
                       ' Society 76 (1993) 2673-2676', 1993,
                       '10.1111/j.1151-2916.1993.tb03999.x' ),
    'igawa2001' : ref( [ 'N.Igawa', 'Y.Ishii' ], 'Crystal structure of'
                       ' metastable tetragonal zirconia up to 1473 K',
                       'Journal of the American Ceramic Society 84 (2001)'
                       ' 1169-1171', 2001,
                       '10.1111/j.1151-2916.2001.tb00808.x' ),
    'lutterotti1990' : ref( [ 'L.Lutterotti', 'P.Scardi' ], 'Simultaneous'
                            ' structure and size-strain refinement by the'
                            ' Rietveld method', 'Journal of Applied'
                            ' Crystallography 23 (1990) 246-252', 1990,
                            '10.1107/S0021889890002382' ),
    'boysen1991' : ref( [ 'H.Boysen', 'F.Frey', 'T.Vogt' ], 'Neutron powder'
                        ' investigation of the tetragonal to monoclinic phase'
                        ' transformation in undoped zirconia', 'Acta'
                        ' Crystallographica B47 (1991) 881-886', 1991,
                        '10.1107/S010876819100856X' ),
    'kuwabara2005' : ref( [ 'A.Kuwabara', 'T.Tohei', 'T.Yamamoto',
                            'I.Tanaka' ], 'Ab initio lattice dynamics and'
                          ' phase transformations of ZrO2', 'Physical Review'
                          ' B 71 (2005) 064301', 2005,
                          '10.1103/PhysRevB.71.064301' ),
    'togo' : ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                  ' phonopy and phono3py', 'Journal of the Physical Society'
                  ' of Japan 92 (2023) 012001', 2023,
                  '10.7566/JPSJ.92.012001' ),
}

def export_data():
    T, cp, S = janaf_tetragonal()
    compare.export_literature(
        'janaf_o052_zro2_tetragonal_entropy', refs['janaf'],
        f'Entropy of tetragonal ZrO2 per mol of ZrO2, from {T[0]:g} to'
        f' {T[-1]:g} K, from table O-052 of NIST-JANAF (phase II above the'
        ' transition from the monoclinic phase at 1478 K, with a constant'
        f' Cp of {cp[0]:g} J/(K mol)). An evaluation of calorimetry, so'
        ' shown as calculated.', 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    d = igawa1993()
    for el in elements:
        b, e = d[f'{el}_B']
        s = { 'temperatures_K' : [ 298.0 ], 'b_AA2' : [ b ] }
        if e is not None:
            s['b_err_AA2'] = [ e ]
        compare.export_literature(
            f'igawa1993_zro2_{el.lower()}', refs['igawa1993'],
            f'Equivalent isotropic temperature factor B of {el} in undoped'
            ' tetragonal ZrO2 (crystallites of about 16 nm, kept tetragonal'
            ' at room temperature, 298 K in Table II), from Rietveld'
            ' refinement of high-resolution neutron powder diffraction with'
            ' anisotropic temperature factors (Table I, model 2).',
            'debye_waller_b', [ s ] )
        rows = igawa2001()
        temps = ', '.join( f'{r["T_K"]:g}' for r in rows )
        s = { 'temperatures_K' : [ r['T_K'] for r in rows ],
              'b_AA2' : [ r[f'{el}_B'] for r in rows ] }
        if all( r.get( f'{el}_B_err' ) is not None for r in rows ):
            s['b_err_AA2'] = [ r[f'{el}_B_err'] for r in rows ]
        compare.export_literature(
            f'igawa2001_zro2_{el.lower()}', refs['igawa2001'],
            f'Isotropic temperature factor B of {el} in undoped tetragonal'
            ' ZrO2 (kept tetragonal below the transition temperature by its'
            ' small crystallites), from Rietveld refinement of neutron powder'
            f' diffraction at {temps} K'
            ' (Table I).', 'debye_waller_b', [ s ] )
        compare.export_literature(
            f'lutterotti1990_zro2_{el.lower()}', refs['lutterotti1990'],
            f'Isotropic temperature factor B of {el} in undoped tetragonal'
            ' ZrO2 (crystallites of about 9 nm, kept tetragonal at room'
            ' temperature, taken as 293 K), from Rietveld refinement of'
            ' X-ray powder diffraction, as given in Crystallography Open'
            ' Database entry 2300612 (the structure of the data file).',
            'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [
                cif_b( 'cod_2300612.cif' )[el] ] } ] )
    boy = boysen()
    boy_origin = (
        ' in undoped ZrO2 (stable tetragonal above about 1440 K, metastable'
        ' below on cooling), from Rietveld refinement of high-resolution'
        ' neutron powder diffraction (D2B, ILL) with anisotropic temperature'
        f' factors on cooling from {boy["O"][0][0]:g} to'
        f' {boy["O"][-1][0]:g} K (deposited supplement SUP 54414, pp. 3 and'
        ' 5). Below 1190 K the tetragonal phase is the minority (left out).' )
    for el in elements:
        rows = boy[el]
        compare.export_literature(
            f'boysen1991_zro2_{el.lower()}', refs['boysen1991'],
            f'Isotropic temperature factor B of {el}' + boy_origin
            + ' The refinement gives O/Zr = 1.06 at all temperatures.',
            'debye_waller_b', [ {
                'temperatures_K' : [ r[0] for r in rows ],
                'b_AA2' : [ r[3] for r in rows ],
                'b_err_AA2' : [ r[4] for r in rows ] } ] )
    rows = boy['O']
    compare.export_literature(
        'boysen1991_zro2_o_uij', refs['boysen1991'], 'Anisotropic'
        ' displacements of O at (0,1/2,z) (in the setting of the data file)'
        + boy_origin + ' Converted as U_ii = beta_ii a_i^2 / (2 pi^2) with'
        ' the primitive cell (a = A/sqrt(2) of the printed C-centred cell),'
        ' which reproduces the printed isotropic B.', 'uij',
        [ { 'site' : 'O', 'component' : f'U{i + 1}{i + 1}',
            'temperatures_K' : [ r[0] for r in rows ],
            'uij_AA2' : [ round( float( r[1][i] ), 5 ) for r in rows ],
            'uij_err_AA2' : [ round( float( r[2][i] ), 5 ) for r in rows ] }
          for i in range( 3 ) ] )
    iu, ie = igawa1993_uij()['O'], igawa1993_uij( err = True )['O']
    compare.export_literature(
        'igawa1993_zro2_o_uij', refs['igawa1993'], 'Anisotropic'
        ' displacements of O at (0,1/2,z) in undoped tetragonal ZrO2'
        ' (crystallites of about 16 nm, kept tetragonal at room temperature,'
        ' 298 K in Table II), from the anisotropic temperature factors beta_ij'
        ' of a Rietveld refinement of high-resolution neutron powder'
        ' diffraction (Table I, model 2), converted as U_ij = beta_ij /'
        ' (2 pi^2 a*_i a*_j) with the refined cell, uncertainties from'
        ' those printed for beta_ij (taken as absolute). The refinement'
        ' also gave U13 ='
        f' {iu["U13"]:.4f}({round( 1e4 * ie["U13"] ):.0f}) Aa^2, which the'
        ' symmetry of the site (mm2) does not allow (left out here).', 'uij',
        [ { 'site' : 'O', 'component' : k, 'temperatures_K' : [ 298.0 ],
            'uij_AA2' : [ round( v, 5 ) ],
            'uij_err_AA2' : [ round( ie[k], 5 ) ] } for k, v in iu.items()
          if k != 'U13' ] )
    origin = ( ' of tetragonal ZrO2 measured at room temperature, as'
               ' collected in Table {} of the publication, with the'
               ' assignments given there: {}.' )
    for k in raman_sources:
        compare.export_literature(
            f'kuwabara2005_zro2_raman_{k}', refs['kuwabara2005'],
            'Raman frequencies' + origin.format( 'III',
                                                 raman_original[k] ),
            'dispersion', [ { 'direction' : 'Gamma', 'branch' : sym,
                              'method' : 'Raman', 'xi' : [ 0 ],
                              'wavenumber_invcm' : [ f ] }
                            for sym, f in raman()[k] ] )
    series = []
    for sym, to, lo in infrared():
        for br, f in ( ( f'{sym} TO', to ), ( f'{sym} LO', lo ) ):
            series.append( { 'direction' : 'Gamma', 'branch' : br,
                             'method' : 'IR', 'xi' : [ 0 ],
                             'wavenumber_invcm' : [ f ] } )
    compare.export_literature(
        'kuwabara2005_zro2_ir', refs['kuwabara2005'], 'TO and LO'
        ' frequencies from infrared spectra' + origin.format(
            'II', 'Pecharroman et al., J. Appl. Phys. 80 (1996) 3479' ),
        'dispersion', series )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-M) and (0,0,xi)'
              ' (Gamma-Z) in reciprocal lattice units of the tetragonal cell,'
              ' xi in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors.' )
    def bands_series( name ):
        return [ { 'direction' : dn, 'xi' : d['xi'],
                   'frequency_THz' : [ round( float( y ), 3 ) + 0.0
                                       for y in br ] }
                 for dn, d in bands( name ).items() for br in d['branches'] ]
    pc, mc = phonondb_cell(), mp_cell()
    compare.export_literature(
        'togo_phonondb_mp2574_zro2', refs['togo'], 'Phonon branches of'
        ' tetragonal ZrO2 calculated with phonopy from the force constants'
        ' of phonondb (A. Togo, PBEsol), entry mp-2574, at its relaxed cell'
        f' (a = {pc["a"]:.4f} Aa, c = {pc["c"]:.4f} Aa), with the'
        ' non-analytic term from its Born charges and dielectric constant,'
        ' the same calculation as the phonon spectra of'
        f' {variants["phonondb"]}' + along + ' At xi = 0 the limit along the'
        ' direction (LO split from TO).', 'dispersion',
        bands_series( 'phonondb' ), terms = 'CC-BY-4.0',
        stated_at = phonondb_url, calculated = True )
    mp_url = 'https://next-gen.materialsproject.org/materials/mp-2574'
    compare.export_literature(
        'mp_mp2574_zro2', ref( [ 'A.Jain' ], 'Commentary: The Materials'
                               ' Project: A materials genome approach to'
                               ' accelerating materials innovation', 'APL'
                               ' Materials 1 (2013) 011002', 2013,
                               '10.1063/1.4812323' ),
        'Phonon branches of tetragonal ZrO2 calculated with phonopy from the'
        ' force constants of the Materials Project (pheasy), entry mp-2574,'
        f' at its relaxed cell (a = {mc["a"]:.4f} Aa, c = {mc["c"]:.4f}'
        ' Aa), with the non-analytic term from the Born charges and'
        ' dielectric constant of the same calculation, the same calculation'
        f' as the phonon spectra of {variants["mp"]}' + along + ' At xi = 0'
        ' the limit along the direction (LO split from TO).', 'dispersion',
        bands_series( 'mp' ), terms = 'CC-BY-4.0', stated_at = mp_url,
        calculated = True )

def validation():
    f0, fp, fm = ( out( fn ), out( variants['phonondb'] ),
                   out( variants['mp'] ) )
    T, cp, S = janaf_tetragonal()
    sd = { k : entropy_dev( f ) for k, f in ( ( 'f', f0 ), ( 'p', fp ),
                                              ( 'm', fm ) ) }
    i2 = list( T ).index( 2000.0 )
    msd = { k : msd_at( f, 298 ) for k, f in ( ( 'f', f0 ), ( 'p', fp ),
                                               ( 'm', fm ) ) }
    mb = { el : measured_b( el ) for el in elements }
    s8 = 8 * np.pi**2
    def rel( x, y ):
        return f'{100 * ( x / y - 1 ):+.0f}%'
    pr = ph_results()
    ua = { k : { a['name'] : a['U'] for a in pr[k]['sites']['O']['axes'] }
           for k in calcs }
    zr_an = { k : 100 * matutils.anisotropy(
        [ a['U'] for a in pr[k]['sites']['Zr']['axes'] ] ) for k in calcs }
    u = uij_O()
    mp_dev = max( abs( ua['mp'][k] / ua['phonondb'][k] - 1 ) for k in ua['mp'] )
    bonds = compare.neighbours( NC.createInfo( str( f0 ) ), 'O', 'Zr', 4 )[0]
    iu, ie = igawa1993_uij(), igawa1993_uij( err = True )
    bo = boysen()['O']
    bo_r = [ f'{r[1][0] / r[1][1]:.2f} : 1 : {r[1][2] / r[1][1]:.2f}'
             for r in bo ]
    bo_a = [ matutils.anisotropy( r[1] ) for r in bo ]
    bz = [ r[1][2] / r[1][0] for r in boysen()['Zr'] ]
    zr_eff, _, zr_f2, _ = zr_uij_effect()
    pm = pr['phonondb']['principal_msd']
    r12 = { t : pm[t]['axes']['O']['O[100]'] / pm[t]['axes']['O']['O[010]']
            for t in ( '20', '1473' ) }
    def ue( el, k ):
        return f'{iu[el][k]:.4f}({round( 1e4 * ie[el][k] ):.0f})'
    uij_comment = (
        f'The shape of the anisotropic displacements of O in {fn} (on its'
        ' site of symmetry mm2 at (0,1/2,0.203)) is that of the PBEsol'
        ' phonon calculation of phonondb (mp-2574) at 293 K, U11 :'
        f' U22 : U33 = {u[0]} : {u[1]} : {u[2]} Aa^2, largest along a, in'
        f' the plane of the two longer Zr-O bonds ({bonds[-1]:.2f} Aa),'
        ' smallest along b, in the plane of the two shorter ones'
        f' ({bonds[0]:.2f} Aa). NCrystal scales it to the msd of the phonon'
        ' spectrum, with this shape at all temperatures (the calculated'
        f' U11/U22 is {r12["20"]:.2f} at 20 K and {r12["1473"]:.2f} at'
        ' 1473 K). The force constants of the Materials Project give'
        f' principal displacements within {pct( mp_dev )}'
        ' of these. Zr has no uij: its largest and smallest msd differ by'
        f' {zr_an["phonondb"]:.1f}% (phonondb) and {zr_an["mp"]:.1f}%'
        ' (Materials Project). The only anisotropic displacements measured'
        ' at room temperature, by neutron powder diffraction of crystallites'
        ' of about 16 nm (Igawa et al. 1993), are largest along c'
        f' for O (U11, U22, U33 = {ue( "O", "U11" )}, {ue( "O", "U22" )},'
        f' {ue( "O", "U33" )} Aa^2) and for Zr (U11 = {ue( "Zr", "U11" )},'
        f' U33 = {ue( "Zr", "U33" )} Aa^2), and give O a U13 of'
        f' {ue( "O", "U13" )} Aa^2, which the symmetry of its site does'
        ' not allow. Neutron powder diffraction of undoped ZrO2 from'
        f' {bo[0][0]:g} to {bo[-1][0]:g} K (Boysen et al. 1991) gives the'
        ' calculated order of the axes for O, largest along a and smallest'
        f' along b, U11 : U22 : U33 = {bo_r[0]} at {bo[0][0]:g} K to'
        f' {bo_r[-1]} at {bo[-1][0]:g} K (anisotropy'
        f' {min( bo_a ):.2f} to {max( bo_a ):.2f}, phonondb'
        f' {u[0] / u[1]:.2f} : 1 : {u[2] / u[1]:.2f} at 293 K), and Zr'
        f' elongated along c, U33/U11 = {min( bz ):.2f} to'
        f' {max( bz ):.2f}. A uij of Zr with that shape changes the coherent'
        f' elastic cross section at 293 K by at most {pct( zr_eff )}, and'
        ' F^2 of single reflections with d > 1 Aa by up to'
        f' {pct( zr_f2[1.0] )}.' )
    def reason_vdos( name, k ):
        c = phonondb_cell() if name == 'phonondb' else mp_cell()
        what = ( 'the PBEsol phonon calculation of phonondb (mp-2574) in its'
                 ' version in the NIMS Materials Data Repository, with the'
                 ' non-analytic term from Born charges (LO-TO splitting)'
                 if name == 'phonondb' else 'the force constants of the'
                 ' Materials Project for mp-2574 (pheasy), with the'
                 ' non-analytic term from its Born charges (LO-TO'
                 ' splitting)' )
        return (
            f'Phonon spectra from {what}, at its relaxed cell (a ='
            f' {c["a"]:.4f} Aa, c = {c["c"]:.4f} Aa), with the structure'
            f' and uij of {fn}. Its harmonic entropy at 2000 K is'
            f' {sd[k][0][i2]:.2f} J/(K mol ZrO2) against {S[i2]:.2f} from'
            f' NIST-JANAF ({fn}: {sd["f"][0][i2]:.2f}), and its mean'
            ' squared displacements at 298 K are'
            f' {msd[k]["Zr"]:.5f} (Zr) and {msd[k]["O"]:.5f} Aa^2 (O)'
            f' ({fn}: {msd["f"]["Zr"]:.5f} and {msd["f"]["O"]:.5f}).' )
    s_comment = (
        'NIST-JANAF table O-052, for the tetragonal phase (phase II) above'
        ' the transition from the monoclinic phase at 1478 K, with a'
        f' constant Cp of {cp[0]:g} J/(K mol ZrO2), up to {T[-1]:g} K (the'
        ' tetragonal phase turns cubic at about 2640 K). The harmonic'
        f' entropy of {fn} at 2000 K is {sd["f"][0][i2]:.2f} J/(K mol ZrO2)'
        f' against {S[i2]:.2f}, so the entropy implies phonon energies'
        f' {pct( sd["f"][1][i2] )} lower than those of {fn}'
        f' ({pct( sd["p"][1][i2] )} for the phonondb calculation with LO-TO'
        f' splitting, {pct( sd["m"][1][i2] )} for the force constants of the'
        ' Materials Project), as expected from thermal expansion and'
        ' anharmonicity at these temperatures.' )
    def msd_comment( el ):
        b0 = mb[el][0][1]
        rows = ', '.join( f'{b:.2f} Aa^2 at {t:g} K' for t, b, _ in
                          mb[el][1:] )
        r = [ b / s8 / msd_at( f0, t )[el] - 1 for t, b, _ in mb[el][1:] ]
        lut = cif_b( 'cod_2300612.cif' )[el]
        bo_el = boysen()[el]
        rb = [ x[3] / s8 / msd_at( f0, x[0] )[el] - 1 for x in bo_el ]
        return (
            f'Temperature factors B = 8 pi^2 msd of {el} in undoped'
            ' tetragonal ZrO2 from neutron powder diffraction: Igawa et al.'
            f' 1993 at room temperature, B = {b0:.2f} Aa^2 (msd'
            f' {b0 / s8:.4f} Aa^2, against {msd["f"][el]:.4f} Aa^2 at 298 K'
            f' from {fn}, {rel( msd["f"][el], b0 / s8 )}), and Igawa and'
            f' Ishii 2001, {rows}, which differ from the msd of {fn} by'
            f' {100 * min( r ):+.0f}% to {100 * max( r ):+.0f}%. Both'
            ' samples were made by the alkoxide method, which gives'
            ' crystallites small enough (about 16 nm at room temperature)'
            ' to stay tetragonal below the transition, and refined'
            ' temperature factors of such samples also take up static'
            f' disorder. Boysen et al. 1991 (coarse powder, on cooling from'
            f' {bo_el[-1][0]:g} K) give B = {bo_el[0][3]:.2f} Aa^2 at'
            f' {bo_el[0][0]:g} K to {bo_el[-1][3]:.2f} Aa^2 at'
            f' {bo_el[-1][0]:g} K, {100 * min( rb ):+.0f}% to'
            f' {100 * max( rb ):+.0f}% from the msd of {fn}, close to Igawa'
            f' and Ishii where they overlap. On request: B = {lut:.2f} Aa^2'
            ' of the X-ray'
            ' refinement of Lutterotti and Scardi 1990 behind the structure'
            f' of {fn}.' )
    lo = { k : lo_modes( k ) for k in calcs }
    gm = { k : gamma_modes( k ) for k in calcs }
    eg = { k : min( f for s, f in gm[k] if s == 'Eg' ) for k in calcs }
    eu = { k : min( f for s, f in gm[k] if s == 'Eu' ) for k in calcs }
    r_eg = [ min( f for s, f in raman()[c] if s == 'Eg' )
             for c in raman_sources ]
    ir = infrared()
    msd2 = max( d['max_second_difference'] for k in calcs
                for d in bands( k ).values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {msd2:.2f} THz, and the curves were checked by eye.' )
    disp_comment = (
        'Frequencies at Gamma measured at room temperature, as collected by'
        ' Kuwabara et al. 2005: the six Raman active modes (A1g + 2B1g + 3Eg)'
        ' of Merle et al. 2002, Bouvier and Lucazeau 2000 and Kjerulf-Jensen'
        ' et al. 1996, and the infrared TO and LO frequencies of Pecharroman'
        ' et al. 1996. The lowest Eg mode, measured at'
        f' {min( r_eg ):g} to {max( r_eg ):g} cm-1, is at'
        f' {eg["phonondb"]:.0f} cm-1 in phonondb and {eg["mp"]:.0f} cm-1 in'
        ' the Materials Project, the lowest infrared mode (Eu, measured at'
        f' {ir[0][1]:g} cm-1) at {eu["phonondb"]:.0f} and'
        f' {eu["mp"]:.0f} cm-1. With the non-analytic term, phonondb gives'
        ' Eu LO modes at'
        f' {" and ".join( f"{x:.0f}" for x in lo["phonondb"] )} cm-1 and'
        ' the Materials Project at'
        f' {" and ".join( f"{x:.0f}" for x in lo["mp"] )} cm-1 (measured'
        f' {ir[0][2]:g} and {ir[2][2]:g} cm-1). Both calculations are made at'
        ' their relaxed cells, close to the measured one.' )
    return f'''\
# Validation of {fn} against the entropy of NIST-JANAF, the
# displacements from neutron powder diffraction and the frequencies at
# Gamma from Raman and infrared spectra.

[[datafile]]
file = "{variants['phonondb']}"
label = "phonondb (PBEsol, with LO-TO splitting)"
reason = {q( reason_vdos( 'phonondb', 'p' ) )}
extra = true

[[datafile]]
file = "{variants['mp']}"
label = "Materials Project (pheasy, with LO-TO splitting)"
reason = {q( reason_vdos( 'mp', 'm' ) )}
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 1000
xmax = 2700

[[plot.data]]
literature = "janaf_o052_zro2_tetragonal_entropy"
divide_by = 3
gamma = [0, 0]
''' + ''.join( f'''
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 2000

[[plot.data]]
literature = "igawa1993_zro2_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "boysen1991_zro2_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "igawa2001_zro2_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "lutterotti1990_zro2_{el.lower()}"
element = "{el}"
extra = true
''' for el in elements ) + f'''
[[plot]]
kind = "uij"
title = "anisotropic displacements of O"
cfg = [""]
comment = {q( uij_comment )}
xmin = 5
xmax = 2000

[[plot.data]]
literature = "igawa1993_zro2_o_uij"

[[plot.data]]
literature = "boysen1991_zro2_o_uij"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-M", "Gamma-Z"]
comment = {q( disp_comment )}

{"".join( f"""[[plot.data]]
literature = "kuwabara2005_zro2_raman_{k}"
note = "Raman, {v}"

""" for k, v in raman_sources.items() )}[[plot.data]]
literature = "kuwabara2005_zro2_ir"
note = "infrared, Pecharroman et al. 1996"

[[plot.data]]
literature = "togo_phonondb_mp2574_zro2"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{variants['phonondb']}"

[[plot.data]]
literature = "mp_mp2574_zro2"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{variants['mp']}"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of tetragonal ZrO2 was'
                     ' found. The frequencies at Gamma are in the plot of'
                     ' the phonon dispersion.' )}
'''

def datalib():
    export_data()
    compare.export_validation( fn, validation() )
    for v in variants.values():
        compare.export_datafile( v )

def main():
    plt = plots.plt()
    check_uij()
    plot_structures( plt )
    plot_vdos( plt )
    plot_axes( plt )
    plot_msd( plt )
    plot_entropy( plt )
    plot_dispersion( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
