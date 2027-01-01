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
# curves (of the file of NCrystal 4.4.6, the Materials Project and phonondb),
# the spectrum of H on TOSCA calculated from each against the one measured by
# Colognesi et al. 2007, msd of Sr (and of D in SrD2) against diffraction,
# and total cross sections. Also the files for ncrystal-datalib: validation
# plots, the measured spectrum and displacements, and the data file with the
# VDOS curves of phonondb.

import csv
import itertools
import json

import NCrystal as NC
import numpy as np
import produce
from produce import cell, fn, fn_phonondb, positions
from scipy.signal import find_peaks

from ncdataprep import compare, matutils, plots, review

elements = ( 'H', 'Sr' )
OLD = compare.old( 'Sichla and Jacobs 1996, phonondb of 2018 with OCLIMAX' )
NEW = compare.proposed( 'Verbraeken et al. 2009, Materials Project mp-23714' )
ALT = compare.candidate( 'phonondb mp-23714 (PBEsol)' )
# The energy range of the optical bands of H (meV), where the measured
# spectrum is mostly one-phonon scattering (Colognesi et al. 2007, Sec. 5).
BANDS = ( 63.0, 137.0 )
# Kinematics of TOSCA-II in back-scattering (final energy 3.35 meV,
# scattering angle 135 degrees) and its resolution (FWHM, fraction of E),
# for the spectra calculated from the VDOS curves.
EF, ANGLE, RES = 3.35, 135.0, 0.02

def path( where, f ):
    return matutils.subdir( where ) / f

def files():
    return ( ( OLD, path( 'input', fn ) ), ( NEW, path( 'output', fn ) ),
             ( ALT, path( 'output', fn_phonondb ) ) )

def cif_uij( f ):
    # {label: ([U11, U22, U33, U12, U13, U23], [errors])} of a CIF file.
    lines = path( 'input', f ).read_text().splitlines()
    i = next( k for k, ln in enumerate( lines )
              if ln.strip() == '_atom_site_aniso_U_11' )
    while lines[i].strip().startswith( '_' ):
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and \
            not lines[i].startswith( ( 'loop_', '_' ) ):
        w = lines[i].split()
        vals, errs = [], []
        for x in w[1:7]:
            v, _, e = x.partition( '(' )
            vals.append( float( v ) )
            dec = len( v.partition( '.' )[2] )
            errs.append( float( e.rstrip( ')' ) ) * 10**-dec if e else 0.0 )
        out[w[0]] = ( vals, errs )
        i += 1
    return out

def ueq( u ):
    # Ueq and its error (orthorhombic cell: the mean of U11, U22, U33).
    v, e = u
    return sum( v[:3] ) / 3, float( np.sqrt( sum( x * x for x in e[:3] ) ) / 3 )

def measured_displacements():
    # Sr in SrD2: single crystal X-ray at 293 K (Sichla and Jacobs 1996, COD
    # 4030810) and neutron powder at 298 K (Verbraeken et al. 2009, COD
    # 7200688), and D (mean of its two sites, equal multiplicities) of the
    # latter.
    s, v = cif_uij( 'cod_4030810.cif' ), cif_uij( 'cod_7200688.cif' )
    d1, d2 = ueq( v['D1'] ), ueq( v['D2'] )
    return { 'sichla_sr' : ( 293.0, *ueq( s['Sr'] ) ),
             'verbraeken_sr' : ( 298.0, *ueq( v['Sr'] ) ),
             'verbraeken_d' : ( 298.0, 0.5 * ( d1[0] + d2[0] ),
                                0.5 * np.hypot( d1[1], d2[1] ) ),
             'uij' : { 'sichla' : s, 'verbraeken' : v } }

def brese():
    # Table II of Brese et al. 1990 (SrD2, neutron powder, room temperature
    # taken as 298 K): {site: ([U11, U22, U33, U12, U13, U23], [errors])}
    # in the setting of COD 7200688 (sites Sr, D1, D2).
    with path( 'input', 'brese1990_tableII.csv' ).open() as fh:
        rows = { r['quantity'] : r for r in csv.DictReader(
            ln for ln in fh if not ln.startswith( '#' ) ) }
    out = {}
    for site, col in ( ( 'Sr', 'Sr' ), ( 'D1', 'D(1)' ), ( 'D2', 'D(2)' ) ):
        u = { k : ( float( rows[k][col] ), float( rows[k][f'{col}_sd'] ) )
              for k in ( 'U11', 'U22', 'U33', 'U13' ) }
        z = ( 0.0, 0.0 )
        out[site] = tuple( list( x ) for x in zip(
            u['U11'], u['U22'], u['U33'], z, u['U13'], z, strict = True ) )
    return out

def phonopy( key ):
    return review.read_curves( path( 'output', f'vdos_{key}.txt' ) )

def colognesi():
    d = np.loadtxt( path( 'input', 'colognesi2007_fig3b.txt' ) )
    return d[:, 0], d[:, 1]

def msd_at( f, t ):
    return review.msd_at( f, t )

def tosca( f, E ):
    # The one-phonon spectrum of H on TOSCA at 16 K from the VDOS curve of H
    # of a data file, at energies E (meV): Q^2 exp(-Q^2 u^2) g(E)/E along the
    # trajectory of the instrument (u^2 the msd of H at 16 K), broadened by
    # the resolution.
    Ev, g = compare.full_vdos( f, 'H' )
    gg = np.interp( E, 1e3 * Ev, g, left = 0.0, right = 0.0 )
    ki2, kf2 = ( E + EF ) / 2.0721, EF / 2.0721
    Q2 = ki2 + kf2 - 2 * np.sqrt( ki2 * kf2 ) * np.cos( np.radians( ANGLE ) )
    S = Q2 * np.exp( -Q2 * msd_at( f, 16 )['H'] ) * gg / E
    s = RES * E / 2.3548
    K = np.exp( -0.5 * ( ( E[None, :] - E[:, None] ) / s[None, :] )**2 ) \
        / s[None, :]
    return K @ S

def normalised( E, S ):
    s = ( BANDS[0] < E ) & ( BANDS[1] > E )
    return S / np.trapezoid( S[s], E[s] )

def peaks( E, S, prominence ):
    s = ( BANDS[0] < E ) & ( BANDS[1] > E )
    i, _ = find_peaks( S[s], prominence = prominence * S[s].max() )
    return E[s][i]

def ins_numbers():
    # Main peaks of the measured spectrum, and for each file its peaks
    # nearest to them, the deviations, the rms of the normalised spectra
    # against the measured one, and the rigid shift of the energies of the
    # file which minimises that rms.
    Em, Sm = colognesi()
    pm = peaks( Em, Sm, 0.12 )
    sel = ( BANDS[0] < Em ) & ( BANDS[1] > Em )
    ref = normalised( Em, Sm )[sel]
    E = np.linspace( 20.0, 160.0, 1401 )
    out = { 'measured' : [ round( float( x ), 1 ) for x in pm ] }
    for lbl, f in files():
        S = tosca( f, E )
        pf = peaks( E, S, 0.12 )
        near = [ float( pf[np.argmin( np.abs( pf - x ) )] ) for x in pm ]
        def rms( shift, S = S ):
            n = normalised( E + shift, S )
            return float( np.sqrt( np.mean( ( np.interp( Em[sel], E + shift, n )
                                              - ref )**2 ) ) / ref.mean() )
        shifts = np.arange( -6.0, 6.01, 0.1 )
        r = [ rms( x ) for x in shifts ]
        out[lbl] = { 'peaks' : [ round( x, 1 ) for x in near ],
                     'dev' : [ round( x - y, 1 ) for x, y
                               in zip( near, pm, strict = True ) ],
                     'rms' : rms( 0.0 ),
                     'best_shift' : round( float( shifts[np.argmin( r )] ),
                                           1 ) + 0.0,
                     'rms_shifted' : min( r ) }
    return out

def read_table( f ):
    # {first column: row} of a table of input/ (comment lines skipped).
    with path( 'input', f ).open() as fh:
        rows = list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )
    k = next( iter( rows[0] ) )
    return { r[k] : r for r in rows }

# The symmetry operations of Pnma (standard setting) and its origin shifts.
_OPS = [ ( np.diag( r ), np.array( t ) ) for r, t in (
    ( ( 1, 1, 1 ), ( 0, 0, 0 ) ), ( ( -1, -1, 1 ), ( .5, 0, .5 ) ),
    ( ( -1, 1, -1 ), ( 0, .5, 0 ) ), ( ( 1, -1, -1 ), ( .5, .5, .5 ) ) ) ]
_OPS += [ ( -r, -t ) for r, t in _OPS ]
_SHIFTS = [ np.array( s ) for s in itertools.product( ( 0, .5 ), repeat = 3 ) ]

def site_offsets( abc, sites ):
    # Distances (Aa) of sites {label: (x, y, z)} of a refinement in another
    # setting, in its own cell abc, from the proposed positions (produce.py),
    # after the one operation and origin shift of Pnma which brings all of
    # them closest.
    ref = { lbl : np.array( p ) for lbl, _, p in positions }
    best = None
    for ( r, t ), sh in itertools.product( _OPS, _SHIFTS ):
        d = {}
        for lbl, p in sites.items():
            q = r @ np.array( p ) + t + sh
            d[lbl] = min( float( np.linalg.norm(
                ( ( r2 @ q + t2 - ref[lbl] + 0.5 ) % 1 - 0.5 ) * abc ) )
                          for r2, t2 in _OPS )
        if best is None or sum( v * v for v in d.values() ) \
                < sum( v * v for v in best.values() ):
            best = d
    return best

def structure_numbers():
    # Cells and positions of Ting et al. 2010 (SrH2 and SrD2 at 2 K) and
    # Brese et al. 1990 (SrD2, room temperature) against the proposed ones:
    # volumes, distances of the sites, and the isotope effect at 2 K.
    t = read_table( 'ting2010_table1.csv' )
    out = {}
    for name, col in ( ( 'Ting SrH2 2K', 'SrH2_2K' ),
                       ( 'Ting SrD2 2K', 'SrD2_2K' ) ):
        v = lambda k, col = col: float( t[k][col] ) # noqa: E731
        abc = np.array( [ v( 'a (A)' ), v( 'b (A)' ), v( 'c (A)' ) ] )
        sites = { 'Sr' : ( v( '(Sr,Ba) x' ), 0.25, v( '(Sr,Ba) z' ) ),
                  'H1' : ( v( 'H1 x' ), 0.25, v( 'H1 z' ) ),
                  'H2' : ( v( 'H2 x' ), 0.25, v( 'H2 z' ) ) }
        out[name] = ( abc, v( 'Cell volume (A^3)' ), sites )
    b, bc = read_table( 'brese1990_tableII.csv' ), read_table(
        'brese1990_cell.csv' )['SrD2']
    abc = np.array( [ float( bc[k] ) for k in ( 'a (A)', 'b (A)', 'c (A)' ) ] )
    out['Brese SrD2 RT'] = ( abc, None, {
        lbl : ( float( b['x'][col] ), 0.25, float( b['z'][col] ) )
        for lbl, col in ( ( 'Sr', 'Sr' ), ( 'H1', 'D(1)' ),
                          ( 'H2', 'D(2)' ) ) } )
    for name, ( abc, vol, sites ) in out.items():
        print( f'{name}: a b c {abc.tolist()}, V printed {vol}, a b c'
               f' {np.prod( abc ):.3f}, offsets from the proposed sites (Aa)',
               { k : round( x, 4 ) for k, x
                 in site_offsets( abc, sites ).items() } )
    ( h, vh, sh ), ( d, vd, sd ) = out['Ting SrH2 2K'], out['Ting SrD2 2K']
    print( 'Ting et al. 2010, SrH2 over SrD2 at 2K (%): a b c',
           ( 100 * ( h / d - 1 ) ).round( 2 ).tolist(), 'V from a b c',
           round( 100 * ( np.prod( h ) / np.prod( d ) - 1 ), 2 ),
           'V printed', round( 100 * ( vh / vd - 1 ), 2 ),
           'H2 x shift (Aa)', round( ( sd['H2'][0] - sh['H2'][0] ) * h[0], 4 ) )

def plot_structures():
    inp = matutils.subdir( 'input' )
    old = review.load( inp / fn, ';comp=bragg' )
    new = review.load( path( 'output', fn ), ';comp=bragg' )
    cif = lambda n, **kw: plots.bragg_from_cif( # noqa: E731
        inp / n, new.info, **kw )
    structs = [
        ( 'proposed (COD 7200688, D sites full)', new, '-' ),
        ( 'NCrystal 4.4.6 (COD 4030810, X-ray)', old, '-' ),
        ( 'COD 7200688 (D->H, occupancies as refined)', cif(
            'cod_7200688.cif', remap = [ ( 'D', 'H' ) ] ), ':' ),
        ( 'COD 4030810 (D->H) with the proposed VDOS', cif(
            'cod_4030810.cif', remap = [ ( 'D', 'H' ) ] ), '-.' ),
        ( 'mp-23714 (DFT)', cif( 'mp-23714.cif' ), '--' ) ]
    review.print_distances( structs, [ ( 'Sr', 'H', 9 ) ] )
    review.plot_structures( structs, 0, 'SrH2',
                            wl = np.linspace( 0.5, 7.0, 2601 ) )

def plot_vdos( plt ):
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    curves = [ ( OLD, { el : compare.full_vdos( path( 'input', fn ), el )
                        for el in elements } ) ]
    for lbl, key in ( ( NEW, 'mp' ), ( ALT, 'phonondb' ) ):
        E, c = phonopy( key )
        curves.append( ( lbl, { el : ( E, c[el] ) for el in elements } ) )
    for ( lbl, c ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        for ax, el in zip( axs, elements, strict = True ):
            E, g = c[el]
            g = np.asarray( g ) / np.trapezoid( g, E )
            ax.plot( 1e3 * np.asarray( E ), g / 1e3, label = lbl, **st )
    for ax, el, xmax in zip( axs, elements, ( 150, 40 ), strict = True ):
        ax.set_title( el, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'Energy [meV]' )
    axs[0].legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'vdos.svg' )

def plot_ins( plt ):
    Em, Sm = colognesi()
    E = np.linspace( 20.0, 160.0, 1401 )
    fig, ax = plt.subplots( figsize = ( 6.4, 4.2 ), layout = 'constrained' )
    ax.plot( Em, normalised( Em, Sm ), 'k-', lw = 1, label = compare.measured(
        'SrH2 at 16 K, TOSCA (Colognesi et al. 2007, Fig. 3b)' ) )
    for ( lbl, f ), st in zip( files(), compare.styles(
            [ lb for lb, _ in files() ] ), strict = True ):
        ax.plot( E, normalised( E, tosca( f, E ) ), label = lbl, **st )
    for x in BANDS:
        ax.axvline( x, color = 'k', ls = ':', lw = 0.5 )
    ax.set_xlim( 55, 150 )
    ax.set_ylim( 0, None )
    ax.set_xlabel( 'Energy transfer [meV]' )
    ax.set_ylabel( 'Spectrum of H, one-phonon\n(area 1 from 63 to 137 meV)' )
    ax.set_title( 'Calculated: Q^2 exp(-Q^2 u^2) g(E)/E on the TOSCA '
                  'trajectory, 2% resolution', loc = 'left', fontsize = 8 )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'ins.svg' )

def d_files():
    # Composers of SrD2 (structure of the proposed file, D for H) with the
    # VDOS curves of the phonon calculations with the mass of D.
    out = []
    for lbl, key in ( ( NEW, 'mp' ), ( ALT, 'phonondb' ) ):
        c = NC.NCMATComposer()
        c.set_cellsg( **cell, spacegroup = '62:abc' )
        c.set_atomsites( [ ( 'Sr', 0.2399, 0.25, 0.11074 ),
                           ( 'D', 0.3542, 0.25, 0.4265 ),
                           ( 'D', 0.9742, 0.25, 0.678 ) ] )
        review.with_curves( c, review.ncmat_curves(
            path( 'output', f'vdos_{key}_D.txt' ), ( 'Sr', 'D' ) ) )
        out.append( ( lbl, c ) )
    return out

def d_msd( c, t ):
    info = c.load( f'temp={t}K;comp=bragg' ).info
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_msd( plt ):
    m = measured_displacements()
    T = np.linspace( 5, 400, 80 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.9 ),
                             layout = 'constrained' )
    styles = compare.styles( [ lb for lb, _ in files() ] )
    for ( lbl, f ), st in zip( files(), styles, strict = True ):
        axs[0].plot( T, [ msd_at( f, t )['Sr'] for t in T ], label = lbl,
                     **st )
    for ( _, c ), st in zip( d_files(), styles[1:], strict = True ):
        axs[1].plot( T, [ d_msd( c, t )['D'] for t in T ], **st )
    for key, mk, ax, txt in (
            ( 'sichla_sr', 'o', axs[0], 'Sr in SrD2, single crystal X-ray'
              ' (Sichla and Jacobs 1996)' ),
            ( 'verbraeken_sr', 's', axs[0], 'Sr in SrD2, neutron powder'
              ' (Verbraeken et al. 2009)' ),
            ( 'verbraeken_d', 'd', axs[1], 'D in SrD2, mean of its sites,'
              ' neutron powder (Verbraeken et al. 2009)' ) ):
        t, u, e = m[key]
        ax.errorbar( [ t ], [ u ], [ e ], fmt = mk, ms = 5, mfc = 'none',
                     color = 'k', label = compare.measured( txt ) )
    b = brese()
    ( u1, e1 ), ( u2, e2 ) = ueq( b['D1'] ), ueq( b['D2'] )
    axs[1].errorbar( [ 298 ], [ 0.5 * ( u1 + u2 ) ],
                     [ 0.5 * np.hypot( e1, e2 ) ], fmt = '^', ms = 5,
                     mfc = 'none', color = 'grey',
                     label = 'D in SrD2, mean of its sites, neutron powder'
                     ' (Brese et al. 1990, room temperature)' )
    axs[0].set_title( 'Sr in SrH2 (in SrD2 for the phonon curves: the'
                      ' same within 0.3%)', loc = 'left', fontsize = 6 )
    axs[1].set_title( 'D in SrD2 (phonon calculations with the mass of D)',
                      loc = 'left', fontsize = 6 )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 400 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 1, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs():
    review.plot_xs( [ ( 'NCrystal 4.4.6', path( 'input', fn ), ':' ),
                      ( 'proposed', path( 'output', fn ), '-' ),
                      ( 'phonondb', path( 'output', fn_phonondb ), '--' ) ],
                    ( 20, 293.15 ) )

def xs_differences():
    # Mean and largest relative difference of the total cross sections of
    # the files from those of NCrystal 4.4.6, from 1 meV to 1 eV.
    E = np.geomspace( 1e-3, 1.0, 300 )
    out = {}
    for t in ( 20, 293.15 ):
        ref = NC.load( f'{path( "input", fn )};temp={t}K' )
        r = ref.scatter.xsect( E ) + ref.absorption.xsect( E )
        for lbl, f in files()[1:]:
            m = NC.load( f'{f};temp={t}K' )
            d = ( m.scatter.xsect( E ) + m.absorption.xsect( E ) ) / r - 1
            out[( lbl, t )] = ( float( np.mean( d ) ),
                                float( d[np.argmax( np.abs( d ) )] ) )
    return out

def h_sites():
    # The two H sites share one msd in the data file (one VDOS per element).
    # Their Ueq from the uij of the Materials Project at 293K, what the
    # shared msd does to each, and the proposed file with one VDOS curve per
    # H site (produce.per_site) against it.
    ph = review.phonopy_results( 'mp' )['sites']
    ue = { k : sum( ph[k]['uij'][:3] ) / 3 for k in ( 'H1', 'H2' ) }
    mean = 0.5 * ( ue['H1'] + ue['H2'] )
    print( 'H sites, Ueq at 293K (MP):', { k : round( v, 5 )
                                           for k, v in ue.items() },
           f'H2/H1 {ue["H2"] / ue["H1"]:.3f}; the shared msd gives H1'
           f' {mean / ue["H1"] - 1:+.1%} and H2 {mean / ue["H2"] - 1:+.1%}'
           ' against the calculation (same mean)' )
    msd = review.msd_at( path( 'output', fn ), 293 )['H']
    q2 = ( 2 * np.pi )**2 # d = 1 Aa
    print( 'Debye-Waller factors at d = 1 Aa against the calculation (same'
           ' mean): ' + ', '.join(
               f'{k} {np.exp( -q2 * ( msd - ue[k] * msd / mean ) ) - 1:+.1%}'
               for k in ( 'H1', 'H2' ) ) )
    c = produce.per_site( 'mp' )
    f = path( 'output', fn )
    for t in ( 20, 293.15 ):
        info = c.load( f'temp={t}K' ).info
        print( f'one curve per H site, msd at {t}K:',
               [ ( a.atomData.displayLabel(), round( a.msd, 5 ) )
                 for a in info.atominfos ] )
    bragg, xs, rms = produce.differences(
        NC.NCMATComposer( f ), c )
    print( f'one curve per H site against {fn}: Bragg largest'
           f' {bragg:.2%}, rms {rms:.2%}, total xs 1 meV-1 eV at 20 and'
           f' 293.15K largest {xs:.2%}' )

def sr_shapes():
    # Anisotropy of the uij of Sr, calculated and measured in SrD2, and the
    # Bragg cross sections of the proposed file with the measured shapes.
    c = NC.NCMATComposer( path( 'output', fn ) )
    v = produce.cif_uij( 'cod_7200688.cif' )['Sr']
    x = produce.cif_uij( 'cod_4030810.cif' )['Sr']
    for k, u in ( ( 'MP', produce.sites( 'mp' )[0][4] ),
                  ( 'phonondb', produce.sites( 'phonondb' )[0][4] ),
                  ( 'Sichla and Jacobs', x ), ( 'Verbraeken et al.', v ) ):
        bragg, _, rms = produce.differences( c, produce.with_sr_uij(
            c, 'mp', u ) )
        print( f'Sr uij of {k}: anisotropy {produce.anisotropy( u ):.3f},'
               f' U22/U11 {u[1] / u[0]:.2f}, U33/U11 {u[2] / u[0]:.2f};'
               f' Bragg against {fn}: largest {bragg:.2%}, rms {rms:.2%}' )

def verbraeken_sites():
    # Ueq of the sites of Verbraeken et al. (COD 7200688) against phonopy
    # with the mass of D at 298K.
    v = measured_displacements()['uij']['verbraeken']
    ph = json.loads( path( 'output', 'phonons.json' ).read_text() )
    for site in ( 'Sr', 'D1', 'D2' ):
        u = ueq( v[site] )[0]
        calc = { k : sum( ph[k]['deuterated']['298']['sites'][
            site.replace( 'D', 'H' )][:3] ) / 3 for k in ( 'mp', 'phonondb' ) }
        print( f'Verbraeken et al. {site}: Ueq {u:.5f}, against phonopy (D,'
               ' 298K) ' + ', '.join( f'{k} {c:.5f} ({u / c - 1:+.1%})'
                                      for k, c in calc.items() ) )

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def fmt_list( v ):
    return ', '.join( f'{x:g}' for x in v )

def validation():
    ins = ins_numbers()
    md = measured_displacements()
    f, fp = path( 'output', fn ), path( 'output', fn_phonondb )
    m = { k : msd_at( g, 293 ) for k, g in ( ( 'f', f ), ( 'p', fp ) ) }
    ts, us, _ = md['sichla_sr']
    tv, uv, _ = md['verbraeken_sr']
    us11, us22 = md['uij']['sichla']['Sr'][0][:2]
    uf = review.phonopy_results( 'mp' )['sites']['Sr']['uij']
    ux = produce.cif_uij( 'cod_4030810.cif' )['Sr']
    uvv = produce.cif_uij( 'cod_7200688.cif' )['Sr']
    comp = NC.NCMATComposer( f )
    sr_rms = max( produce.differences( comp, produce.with_sr_uij(
        comp, 'mp', u ) )[2] for u in ( ux, uvv ) )
    dev = lambda lbl: max( abs( x ) for x in ins[lbl]['dev'] ) # noqa: E731
    reason = (
        'VDOS and uij from the PBEsol phonon calculation of SrH2 in phonondb'
        ' (mp-23714, with Born charges), made at a volume 6.2% below that of'
        ' the neutron refinement. The peaks of the spectrum of H calculated'
        ' from it for the inelastic neutron scattering measurement of'
        ' Colognesi et al. 2007 (TOSCA, 16 K) lie up to'
        f' {dev( ALT ):.1f} meV from the measured ones, which they fit best'
        f' when moved by {ins[ALT]["best_shift"]:+.1f} meV ({fn}:'
        f' {dev( NEW ):.1f} meV and {ins[NEW]["best_shift"]:+.1f} meV). The'
        f' mean squared displacements at 293 K are {m["p"]["H"]:.4f} Aa^2'
        f' (H) and {m["p"]["Sr"]:.4f} Aa^2 (Sr), against {m["f"]["H"]:.4f}'
        f' and {m["f"]["Sr"]:.4f} Aa^2 for {fn}.' )
    vdos_comment = (
        'Spectrum of SrH2 powder measured at 16 K on TOSCA (ISIS) by'
        ' Colognesi et al. 2007, from 63 to 137 meV, where it is the'
        ' one-phonon scattering of H (Sr scatters little and hardly moves'
        ' there). It is the generalised self-inelastic structure factor along'
        ' the trajectory of the instrument, not the VDOS: its peak heights'
        ' are weighted by Q^2 exp(-Q^2 u^2)/E, so only the energies of the'
        ' peaks compare directly. Its main peaks are at'
        f' {fmt_list( ins["measured"] )} meV. Spectra calculated for the'
        ' instrument from the VDOS of H have'
        f' them at {fmt_list( ins[NEW]["peaks"] )} meV for {fn} and at'
        f' {fmt_list( ins[ALT]["peaks"] )} meV for phonondb. The VDOS of Sr'
        ' is tested by the displacements of Sr.' )
    msd_comment = (
        'Displacements of Sr measured in SrD2, whose Sr displacements differ'
        ' from those in SrH2 by less than 0.3% in the phonon calculations.'
        f' Single crystal X-ray diffraction at {ts:g} K (Sichla and Jacobs'
        f' 1996) gives {us:.5f} Aa^2, against {msd_at( f, ts )["Sr"]:.5f}'
        f' Aa^2 for {fn} and {msd_at( fp, ts )["Sr"]:.5f} Aa^2 for'
        f' phonondb. Neutron powder diffraction at {tv:g} K (Verbraeken et al.'
        f' 2009) gives {uv:.4f} Aa^2: values from powder refinements are'
        ' often low, and the D sites of the same refinement are also 30%'
        ' below the phonon calculations made with the mass of D. No'
        ' displacements of H in SrH2 have been measured.' )
    uij_comment = (
        'Anisotropic displacements of Sr measured in SrD2 by single crystal'
        f' X-ray diffraction at {ts:g} K (Sichla and Jacobs 1996) and, on'
        f' request, by neutron powder diffraction at {tv:g} K (Verbraeken et'
        f' al. 2009), whose Ueq is {1 - uv / us:.0%} smaller. Both have'
        f' U22 smallest, as {fn} and phonondb, but the X-ray U22 is'
        f' {1 - us22 / us11:.0%} below U11, against'
        f' {1 - uf[1] / uf[0]:.0%} in {fn}. Both measured shapes are more'
        f' anisotropic (spread of the principal values over the mean'
        f' {produce.anisotropy( ux ):.2f} and {produce.anisotropy( uvv ):.2f},'
        f' against {produce.anisotropy( uf ):.2f}) but differ in form (U33/U11'
        f' {ux[2] / ux[0]:.2f} and {uvv[2] / uvv[0]:.2f}), so the calculated'
        ' shape is used: with either measured shape the Bragg cross sections'
        f' change by {sr_rms:.2%} rms. Displacements of H in SrH2 have'
        ' not been measured, those of D in SrD2 only in powder refinements.' )
    return f'''\
# Validation of {fn} against the
# spectrum of H measured by inelastic neutron scattering (Colognesi et al.
# 2007) and the displacements of Sr measured in SrD2.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
comment = {q( vdos_comment )}

[[plot.data]]
literature = "colognesi2007_srh2_ins"
element = "H"

[[plot]]
kind = "msd"
title = "displacements of Sr"
cfg = [""]
comment = {q( msd_comment )}
xmin = 5
xmax = 400

[[plot.data]]
literature = "sichla1996_srd2_sr"
element = "Sr"

[[plot.data]]
literature = "verbraeken2009_srd2_sr"
element = "Sr"

[[plot]]
kind = "uij"
title = "anisotropic displacements of Sr"
cfg = [""]
comment = {q( uij_comment )}
max_shown = 8
max_shown_reason = "The four uij components of the one Sr site, each \
with its measurement."
xmin = 5
xmax = 400

[[plot.data]]
literature = "sichla1996_srd2_sr_uij"

[[plot.data]]
literature = "verbraeken2009_srd2_sr_uij"
extra = true
'''

def datalib():
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    md = measured_displacements()
    cref = { 'authors' : [ 'D.Colognesi', 'G.Barrera', 'A.J.Ramirez-Cuesta',
                           'M.Zoppi' ],
             'title' : 'Hydrogen self-dynamics in orthorhombic alkaline'
             ' earth hydrides through incoherent inelastic neutron'
             ' scattering', 'publication' : 'Journal of Alloys and'
             ' Compounds 427 (2007) 18-24', 'year' : 2007,
             'doi' : '10.1016/j.jallcom.2006.03.031' }
    Em, Sm = colognesi()
    s = ( BANDS[0] <= Em ) & ( BANDS[1] >= Em )
    compare.export_literature(
        'colognesi2007_srh2_ins', cref, 'Inelastic neutron scattering'
        ' spectrum of SrH2 powder (99.5%, Chemos) at 16 K, measured on'
        ' TOSCA-II (ISIS) in back-scattering, corrected for the empty cell,'
        ' self-absorption and multiple scattering: the generalised'
        ' self-inelastic structure factor Sigma(Q,E) of Fig. 3(b) of the'
        ' publication, traced from the raster image of the figure in its'
        ' open copy (CONICET repository) by a script, with the axes'
        ' calibrated on their tick marks. Only from 63 to 137 meV, the'
        ' optical bands of H, where it is mostly one-phonon scattering of'
        ' H. It is not a VDOS: along the trajectory of TOSCA the momentum'
        ' transfer Q grows with the energy E, and the intensities are'
        ' weighted by about Q^2 exp(-Q^2 u^2)/E, so the energies of the'
        ' peaks compare with a VDOS, their heights only roughly.', 'dos',
        [ { 'temperature_K' : 16.0, 'energy_meV' : Em[s].round( 2 ),
            'dos' : Sm[s].round( 3 ) } ] )
    sref = { 'authors' : [ 'T.Sichla', 'H.Jacobs' ],
             'title' : 'Single crystal X-ray structure determinations on'
             ' calcium and strontium deuteride, CaD2 and SrD2',
             'publication' : 'European Journal of Solid State and Inorganic'
             ' Chemistry 33 (1996) 453-461', 'year' : 1996,
             'url' : 'https://www.crystallography.net/cod/4030810.html' }
    vref = { 'authors' : [ 'M.C.Verbraeken', 'E.Suard', 'J.T.S.Irvine' ],
             'title' : 'Structural and electrical properties of calcium and'
             ' strontium hydrides', 'publication' : 'Journal of Materials'
             ' Chemistry 19 (2009) 2766-2770', 'year' : 2009,
             'doi' : '10.1039/b820173k' }
    sorig = ( ' of Sr in SrD2 at 293 K from single crystal X-ray diffraction,'
              ' as in Crystallography Open Database entry 4030810 of the'
              ' publication' )
    vorig = ( ' of Sr in SrD2 at 298 K from neutron powder diffraction (D1A,'
              ' ILL), as in Crystallography Open Database entry 7200688 of'
              ' the publication (the publication itself gives Biso 0.45(4)'
              ' Aa^2)' )
    for ident, ref, orig, key in (
            ( 'sichla1996_srd2_sr', sref, sorig, 'sichla_sr' ),
            ( 'verbraeken2009_srd2_sr', vref, vorig, 'verbraeken_sr' ) ):
        t, u, e = md[key]
        compare.export_literature(
            ident, ref, 'Mean squared displacement (Ueq, the mean of U11,'
            ' U22 and U33)' + orig + '.', 'msd', [ {
                'temperatures_K' : [ t ], 'msd_AA2' : [ round( u, 6 ) ],
                'msd_err_AA2' : [ round( e, 6 ) ] } ] )
    comps = ( 'U11', 'U22', 'U33', 'U13' )
    idx = { 'U11' : 0, 'U22' : 1, 'U33' : 2, 'U13' : 4 }
    for ident, ref, orig, key, t, note in (
            ( 'sichla1996_srd2_sr_uij', sref, sorig, 'sichla', 293.0,
              ' The site is given there at (0.2607, 1/4, 0.8895), in a'
              ' setting whose origin is moved by (1/2, 1/2, 0) from the'
              ' standard one of Pnma (a pure translation, so the uij are the'
              ' same in both).' ),
            ( 'verbraeken2009_srd2_sr_uij', vref, vorig, 'verbraeken', 298.0,
              '' ) ):
        vals, errs = md['uij'][key]['Sr']
        compare.export_literature(
            ident, ref, 'Anisotropic displacements (U12 = U23 = 0 by the'
            ' site symmetry)' + orig + '.' + note, 'uij', [ {
                'site' : 'Sr', 'component' : c,
                'temperatures_K' : [ t ], 'uij_AA2' : [ vals[idx[c]] ],
                'uij_err_AA2' : [ round( errs[idx[c]], 6 ) ] }
                for c in comps ] )

def summary():
    structure_numbers()
    review.summary( [ ( lbl, f ) for lbl, f in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    print( 'INS:', json.dumps( ins_numbers() ) )
    md = measured_displacements()
    print( 'measured:', { k : v for k, v in md.items() if k != 'uij' } )
    ph = json.loads( path( 'output', 'phonons.json' ).read_text() )
    for site, u in brese().items():
        cs = { k : ph[k]['deuterated']['298']['sites'][
            site.replace( 'D', 'H' )] for k in ( 'mp', 'phonondb' ) }
        calc = ' '.join( f'{k} {c[0]:.4f}/{sum( c[:3] ) / 3:.4f}'
                         for k, c in cs.items() )
        print( f'Brese et al. {site}: U11 U22 U33 U13 {u[0][0]} {u[0][1]}'
               f' {u[0][2]} {u[0][4]}, Ueq {ueq( u )[0]:.4f}; calculated'
               f' (D, 298K) U11/Ueq {calc}' )
    for t in ( 16, 293, 298 ):
        for lbl, f in files():
            print( f'msd at {t} K, {lbl}:', { k : round( v, 5 ) for k, v
                                              in msd_at( f, t ).items() } )
        for lbl, c in d_files():
            print( f'SrD2 msd at {t} K, {lbl}:',
                   { k : round( v, 5 ) for k, v in d_msd( c, t ).items() } )
    T = np.array( [ 20.0, 50.0, 100.0, 200.0, 298.15 ] )
    for lbl, f in files():
        print( f'Cv per mol SrH2 at {T.tolist()} K, {lbl}:',
               ( 3 * compare.cv_file( f, T ) ).round( 2 ).tolist(),
               'S(298.15K):',
               round( 3 * compare.entropy_file( f, [ 298.15 ] )[0], 2 ) )
    h_sites()
    sr_shapes()
    verbraeken_sites()
    for k, v in xs_differences().items():
        print( 'total xs against NCrystal 4.4.6, 1 meV-1 eV', k,
               f'mean {v[0]:+.4f} largest {v[1]:+.4f}' )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    plot_ins( plt )
    plot_msd( plt )
    plot_xs()
    datalib()
    summary()

if __name__ == '__main__':
    main()
