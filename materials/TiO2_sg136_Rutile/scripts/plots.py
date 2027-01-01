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

# Plots for the README: Bragg cross sections of the structures compared (also
# without uij), Ti-O distances, VDOS curves (of the file, of the proposed own
# DFPT, of phonondb with and without scaling, of the Materials Project), heat
# capacity against Shomate 1947, Mitsuhashi and Takahashi 1980 and NIST-JANAF,
# entropy against Shomate 1947 and NIST-JANAF, msd against the measured
# displacements (15 to 1280K), phonon dispersion against inelastic neutron and
# X-ray scattering, and total cross sections of the old, new and proposed
# file, neutron-weighted DOS against the measured ones of Lan et al. 2015.
# Also a check of the uij orientation with independent structure factors, and
# the validation data for ncrystal-datalib. The curves of the molecular
# dynamics (scripts/mlip.py) are compared too, and the harmonic phonons of the
# potentials with phonondb.

import json
import math
import re

import NCrystal as NC
import numpy as np
import phonons as rutile
import produce
from produce import fn

from ncdataprep import compare, matutils, plots

name = 'Rutile'
mpid = 2657
uuid = '52c93f4e-c19d-4dec-8d63-616f19207388'
janaf_table = 'O-043'
elements = ( 'Ti', 'O' )
hall = 419
cifs = ( ( 'COD 9004141 (Meagher 1979, X-ray)', 'cod_9004141.cif' ),
         ( 'COD 9015662 (Howard 1991, neutron, uij fixed)',
           'cod_9015662.cif' ),
         ( 'COD 9001681 (Swope 1995, X-ray)', 'cod_9001681.cif' ),
         ( 'COD 9007531 (Baur 1971, X-ray)', 'cod_9007531.cif' ),
         ( 'COD 1534781 (Seki 1984, high temperature)', 'cod_1534781.cif' ),
         ( 'mp-2657 (relaxed)', 'mp-2657.cif' ) )
ref_index = 3
bonds = ( ( 'Ti', 'O', 6 ), )
# Ueq (Aa^2) of the CIF file of Meagher and Lager (1979), for the README
# only (its O is 50% above the other studies):
meagher = ( 'Meagher 1979 (X-ray, COD 9004141)', 298,
            { 'Ti' : 0.00532, 'O' : 0.0076 } )

def rows( f ):
    # Rows (dicts of strings) of a CSV table of input/ (# lines skipped).
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / f ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

def num( v, scale = 1.0 ):
    # Value and esd of a printed number like -0.00747(7) (esd None if not
    # printed), times scale.
    m = re.fullmatch( r'(-?\d*\.?(\d*))(?:\((\d+)\))?', v )
    e = m.group( 3 ) and int( m.group( 3 ) ) * 10.0**-len( m.group( 2 ) )
    return float( m.group( 1 ) ) * scale, e and e * scale

def ueq( u11, u33 ):
    # Ueq = (2 U11 + U33)/3 of a tetragonal site and its esd, from (value,
    # esd) of U11 and U33.
    return ( ( 2 * u11[0] + u33[0] ) / 3,
             math.hypot( 2 * u11[1], u33[1] ) / 3 )

def measured_msd():
    # Measured Ueq (Aa^2): [(key, label, temperatures, {element: [(Ueq,
    # esd)]})].
    out = []
    h = { r['site'] : ueq( num( r['U11'], 1e-3 ), num( r['U33'], 1e-3 ) )
          for r in rows( 'howard1991_table3.csv' ) }
    out.append( ( 'howard1991', 'Howard 1991 (neutron powder)', [ 295.0 ],
                  { e : [ h[e] ] for e in elements } ) )
    b = sorted( rows( 'burdett1987_table2.csv' ),
                key = lambda r: float( r['T_K'] ) )
    out.append( ( 'burdett1987', 'Burdett 1987 (neutron powder)',
                  sorted( { float( r['T_K'] ) for r in b } ),
                  { e : [ ueq( num( r['U11'], 1e-3 ), num( r['U33'], 1e-3 ) )
                          for r in b if r['site'] == e ]
                    for e in elements } ) )
    sw = { r['site'] : num( r['Uiso'] )
           for r in rows( 'swope1995_table2.csv' ) }
    out.append( ( 'swope1995', 'Swope 1995 (X-ray)', [ 300.0 ],
                  { e : [ sw[e] ] for e in elements } ) )
    sk = rows( 'seki1984_table3.csv' )
    out.append( ( 'seki1984', 'Seki 1984 (X-ray)',
                  [ float( r['T_K'] ) for r in sk ],
                  { e : [ ueq( num( r[f'{e}_U11'] ), num( r[f'{e}_U33'] ) )
                          for r in sk ] for e in elements } ) )
    return out

# uij tables (input/, their unit in Aa^2, temperature if not in the table),
# all for Ti at 0,0,0 and O at x,x,0 with U22=U11, U13=U23=0.
uij_tables = ( ( 'howard1991', 'howard1991_table3.csv', 1e-3, 295.0 ),
               ( 'burdett1987', 'burdett1987_table2.csv', 1e-3, None ),
               ( 'swope1995', 'swope1995_table2.csv', 1.0, 300.0 ),
               ( 'seki1984', 'seki1984_table3.csv', 1.0, None ) )
uij_shown = ( 'U11', 'U33', 'U12' )

def listed_position( el ):
    # Position of the site of el as listed in the data file (that of the
    # publications: 0,0,0 or x,x,0).
    return [ float( x ) for e, *p, _ in produce.site_list() if e == el
             for x in p ]

def measured_uij():
    # Measured U11, U33, U12 (Aa^2, with esd) at the listed positions:
    # [(key, {element: (position, temperatures, {component: [(value,
    # esd)]})})].
    out = []
    for key, f, scale, t in uij_tables:
        rs = rows( f )
        if 'site' not in rs[0]:
            # (one row per temperature, columns per element)
            rs = [ { 'T_K' : r['T_K'], 'site' : e,
                     **{ c : r[f'{e}_{c}'] for c in uij_shown } }
                   for r in rs for e in elements ]
        d = {}
        for e in elements:
            sel = sorted( ( r for r in rs if r['site'] == e ),
                          key = lambda r: float( r.get( 'T_K', t ) ) )
            d[e] = ( listed_position( e ),
                     [ float( r.get( 'T_K', t ) ) for r in sel ],
                     { c : [ num( r[c], scale ) for r in sel ]
                       for c in uij_shown } )
        out.append( ( key, d ) )
    return out

def model_uij( f, el, ts ):
    # uij (U11, U22, U33, U12, U13, U23) of the site of el at its listed
    # position and at temperatures, as NCrystal makes them from the data
    # file f (NCrystal gives them at its own representative position p:
    # U = R^-1 U_p R^-T, with the operation (R, t) taking the listed
    # position to p, which acts directly on the CIF uij here as a = b).
    import spglib
    p0 = np.array( listed_position( el ) )
    sym = spglib.get_symmetry_from_database( hall )
    out = []
    for t in ts:
        info = NC.createInfo( f'{f};temp={t}K' )
        s, = next( a.sites for a in info.atominfos
                   if a.atomData.displayLabel() == el )
        if s['uij'] is None:
            out.append( None )
            continue
        p = np.array( s['position'] )
        R = next( R for R, tr in zip( sym['rotations'], sym['translations'],
                                      strict = True )
                  if np.allclose( ( d := R @ p0 + tr - p ), np.round( d ),
                                  atol = 1e-6 ) )
        u = s['uij']
        U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                        [ u[4], u[5], u[2] ] ] )
        Ri = np.linalg.inv( R )
        U = Ri @ U @ Ri.T
        out.append( [ float( U[i, j] ) + 0.0 for i, j in
                      ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ),
                        ( 1, 2 ) ) ] )
    return out

def print_uij():
    # Measured U11, U33, U12 against those of the data files compared (those
    # with uij).
    idx = { 'U11' : 0, 'U33' : 2, 'U12' : 3 }
    for key, d in measured_uij():
        for e, ( p, ts, comps ) in d.items():
            for k, t in enumerate( ts ):
                calc = [ ( lbl.split( ': ' )[-1][:14], u ) for lbl, f in dyn()
                         for u in model_uij( f, e, [ t ] ) if u ]
                print( f'uij of {e} at {p}, {key} {t:g}K: measured '
                       + ' '.join( f'{v[k][0]:.5f}' for v in comps.values() )
                       + ''.join( f'; {lbl} ' + ' '.join(
                           f'{u[idx[c]]:.5f}' for c in uij_shown )
                                  for lbl, u in calc ) )

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX' )
NEW = compare.proposed( 'own DFPT (Quantum ESPRESSO, LDA)' )
SCALED = compare.candidate( 'phonondb, TA modes scaled x1.5' )
ALT1 = compare.candidate( 'phonondb (PBEsol), unscaled' )
ALT2 = compare.candidate( 'Materials Project (mp-2657, pheasy)' )
MD = compare.candidate( 'MD at 300K (MACE-MP-0b3), effective harmonic' )
MDV = compare.candidate( 'MD at 300K (MACE-MP-0b3), velocity autocorrelation' )

def files():
    # (label, file) of the data files compared.
    out = matutils.subdir( 'output' )
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'delivered file (old VDOS)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (own DFPT, LDA)', out / fn ),
             ( 'phonondb, TA scaled x1.5',
               out / fn.replace( '.ncmat', '_tascaled.ncmat' ) ),
             ( 'phonondb not scaled',
               out / fn.replace( '.ncmat', '_unscaled.ncmat' ) ),
             ( 'MD at 300K', out / fn.replace( '.ncmat', '_md300K.ncmat' ) ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, out / fn ),
             ( SCALED, out / fn.replace( '.ncmat', '_tascaled.ncmat' ) ),
             ( ALT1, out / fn.replace( '.ncmat', '_unscaled.ncmat' ) ),
             ( MD, out / fn.replace( '.ncmat', '_md300K.ncmat' ) ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def without_uij():
    # The new file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def cif( f ):
    # A CIF file, as text. The uij columns of COD 9015662 are in the order
    # 11 12 13 22 23 33, but labelled 11 22 33 12 13 23 (see
    # UPSTREAM_ERRORS.md): relabelled.
    t = ( matutils.subdir( 'input' ) / f ).read_text()
    if f == 'cod_9015662.cif':
        old = '\n'.join( f'_atom_site_aniso_U_{ij}'
                         for ij in ( 11, 22, 33, 12, 13, 23 ) )
        assert old in t
        t = t.replace( old, '\n'.join( f'_atom_site_aniso_U_{ij}' for ij
                                       in ( 11, 12, 13, 22, 23, 33 ) ) )
    return t

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( 'new file without uij', without_uij(), '-.' ),
            ( 'old file (Meagher 1979)', load( inp / fn, ';comp=bragg' ),
              '-' ) ]
    for lbl, f in cifs:
        out.append( ( lbl, plots.bragg_from_cif( cif( f ), new.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    return out

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        si = i.structure_info
        txt = ', '.join(
            f'{a}-{b} {d.min():.3f}-{d.max():.3f} (mean {d.mean():.4f})'
            for a, b, n in bonds for d in [ compare.neighbours( i, a, b,
                                                                 n ) ] )
        print( f'{lbl}: a={si["a"]:.5g} c={si["c"]:.5g} V='
               f'{si["volume"]:.3f}Aa^3, density {i.density:.4f}, {txt} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 6.0, 551 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[ref_index][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != ref_index:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to '
                   f'{structs[ref_index][0]} '
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-6Aa)' )
    a, b = ( m.scatter.xsect( wl = wl ) for _, m, _ in structs[:2] )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( b - a ).mean() / a.mean():.2%} (0.5-6Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of spglib), also with U12 of O
    # negated (to show that the check is sensitive to it).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, p, u ) for el, *p, u in produce.site_list(
        res = produce.dfpt_results() ) ]
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ), ( 'U12 of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, hall, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves( 'phonondb' )
    Em, mp = read_curves( 'mp' )
    Et, td = read_curves( 'mlip_tdep300K' )
    Ev, va = read_curves( 'mlip_md300K' )
    old = matutils.subdir( 'input' ) / fn
    prop = files()[2][1]
    scaled = files()[3][1]
    fr = produce.fractions
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot = {}
    for ax, e in zip( axs, elements, strict = False ):
        curves = (
                ( OLD,
                  compare.full_vdos( old, e ) ),
                ( ALT1, ( E, ph[e] ) ),
                ( NEW,
                  compare.full_vdos( prop, e ) ),
                ( SCALED,
                  compare.full_vdos( scaled, e ) ),
                ( ALT2,
                  ( Em, mp[e] ) ),
                ( MD, ( Et, td[e] ) ),
                ( MDV, ( Ev, va[e] ) ) )
        for ( lbl, ( x, g ) ), st in zip( curves, compare.styles(
                [ lb for lb, _ in curves ] ), strict = True ):
            ax.plot( 1e3 * x, g / 1e3, label = lbl, **st )
            tot[lbl] = tot.get( lbl, 0.0 ) + fr[e] * np.interp(
                E, x, g, right = 0.0 )
        ax.set_title( e, loc = 'left' )
    for ( lbl, g ), st in zip( tot.items(), compare.styles( tot ),
                               strict = True ):
        axs[-1].plot( 1e3 * E, g / 1e3, label = lbl, **st )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 110 )
    plots.save( fig, 'vdos.svg' )

def mlip_results():
    return produce.json.loads( ( matutils.subdir( 'output' )
                                 / 'mlip.json' ).read_text() )

def plot_mlip( plt ):
    # Harmonic VDOS of the potentials (at the measured cell) against
    # phonondb, and their lowest energies at the zone boundary.
    d = mlip_results()
    E, ph = read_curves( 'phonondb' )
    curves = [ ( ALT1, E, ph ) ]
    for k, m in d['models'].items():
        curves.append( ( compare.candidate( f'{m["name"]}, harmonic' ),
                         *read_curves( f'mlip_harmonic_{k}' ) ) )
    fig, axs = plt.subplots( len( elements ), 1, figsize = ( 6.4, 4.4 ),
                             sharex = True, layout = 'constrained' )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, x, g ), st in zip( curves, compare.styles(
                [ c[0] for c in curves ] ), strict = True ):
            ax.plot( 1e3 * x, g[e] / 1e3, label = lbl, **st )
        ax.set_title( e, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 110 )
    plots.save( fig, 'mlip_harmonic.svg' )
    zb = produce.phonopy_results()['zone_boundary_meV']
    print( 'Lowest energies at the zone boundary [meV]: phonondb '
           + ', '.join( f'{k} {v[0]:g}' for k, v in zb.items() ) )
    for k, r in ( *d['harmonic'].items(), ( 'MD 300K', d['md_300K'] ) ):
        print( f'  {k}: ' + ', '.join(
            f'{p} {v[0]:g} ({v[0] / zb[p][0] - 1:+.0%})'
            for p, v in r['zone_boundary_meV'].items() )
               + f'; {r["n_imaginary"]} imaginary (lowest '
               f'{r["min_frequency_THz"]:.2f} THz), msd at 293K ' + ', '.join(
                   f'{e} {v["msd"]:.4f}' for e, v in r['elements'].items() )
               + ', mean energy ' + ', '.join(
                   f'{e} {1e3 * v["mean_energy"]:.1f}'
                   for e, v in r['elements'].items() ) + ' meV' )
    m = d['md_300K']['md']
    print( f'MD: {m["atoms"]} atoms, {m["production_ps"]:g} ps, mean T '
           f'{m["mean_temperature"]:.1f}K, drift of the conserved energy '
           f'{m["conserved_energy_drift_meV_per_atom_per_ps"]:.2g} '
           'meV/atom/ps, classical msd ' + ', '.join(
               f'{e} {v:.4f}' for e, v in m['classical_msd'].items() )
           + f', force residual of the fit '
           f'{m["fit_relative_rms_force_residual"]:.2f}' )
    for lbl, s in d['md_300K']['sites'].items():
        print( f'MD (effective harmonic), {lbl}: uij '
               f'{[ round( x, 5 ) for x in s["uij"] ]}, msd per axis '
               + ' '.join( f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    # msd of the candidates against the measured Ueq, and the deviations
    # printed at each measured temperature.
    T = np.linspace( 5, 1300, 80 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in dyn() }
    ph = produce.phonopy_results()['elements']
    meas = measured_msd()
    fig, axs = plt.subplots( 1, len( elements ), figsize = ( 6.4, 3.4 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'x', color = 'k', ms = 5,
                 label = 'phonopy msd from phonondb force constants' )
        for ( _, lbl, ts, u ), mk in zip( meas, 'osdv', strict = True ):
            ax.errorbar( ts, [ v for v, _ in u[e] ],
                         yerr = [ x or 0.0 for _, x in u[e] ], fmt = mk,
                         ms = 4, mfc = 'none', color = 'k', lw = 0.8,
                         label = compare.measured( lbl ) )
        lbl, t, u = meagher
        ax.plot( [ t ], [ u[e] ], '^', ms = 4, mfc = 'none', color = '0.5',
                 label = compare.measured( lbl ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, 0.035 )
    axs[0].legend( frameon = False, fontsize = 5.5 )
    plots.save( fig, 'msd.svg' )
    for key, _, ts, u in meas:
        for e in elements:
            print( f'msd of {e}, {key}: ' + '; '.join(
                f'{t:g}K {v:.5f}: ' + ', '.join(
                    f'{lbl.split( ": " )[-1][:14]} '
                    f'{msd_at( f, t )[e] / v - 1:+.0%}' for lbl, f in dyn() )
                for t, ( v, _ ) in zip( ts, u[e], strict = True ) ) )

def mitsuhashi():
    # T (K) and Cp (J/(K mol TiO2)) of Mitsuhashi and Takahashi 1980.
    r = rows( 'mitsuhashi1980_table1.csv' )
    return ( np.array( [ float( x['T'] ) for x in r ] ),
             np.array( [ float( x['Cp'] ) for x in r ] ) )

def shomate():
    # T (K) and Cp (J/(K mol TiO2)) measured by Shomate 1947 (Table I, the
    # smooth value at 298.16 K left out), and S(298.16 K) with its
    # uncertainty (Table II), from defined calories (4.1840 J).
    r = [ x for x in rows( 'shomate1947_table1_rutile.csv' )
          if x['smooth'] == '0' ]
    s = rows( 'shomate1947_table2_rutile.csv' )[-1]
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             4.184 * np.array( [ float( x['Cp_cal_per_K_mol'] ) for x in r ] ),
             4.184 * float( s['S_cal_per_K_mol'] ),
             4.184 * float( s['err_cal_per_K_mol'] ) )

# Ranges (K) of the measured points of Shomate 1947 averaged.
shomate_ranges = ( ( 52, 70 ), ( 70, 100 ), ( 100, 150 ), ( 150, 200 ),
                   ( 200, 250 ), ( 250, 300 ) )

def print_shomate():
    # Cv/Cp-1 of the candidates against Shomate 1947, mean over
    # shomate_ranges, with the Cp - Cv expected from Kirby 1967 (rows from
    # 110 K, interpolated, 0 at 0 K), S(298.15 K)/S-1, and the Debye
    # temperatures at 0 K and at the first measured point.
    T, cp, s298, u298 = shomate()
    Tk, dk = cp_minus_cv()
    e = np.interp( T, np.concatenate( ( [ 0 ], Tk ) ),
                   np.concatenate( ( [ 0 ], dk ) ) )
    print( f'Shomate 1947: S(298.16K) {s298:.2f}({u298:.2f}) J/(K mol), Debye'
           f' temperature of Cp at {T[0]:g} K'
           f' {compare.debye_from_cv( T[:1], cp[:1] / 3 )[0]:.0f} K,'
           ' expected Cv/Cp-1 from Kirby 1967 per range ' + ', '.join(
               f'{-e[m].mean():+.4f}' for m in compare.in_ranges(
                   T, shomate_ranges, closed = True ) ) )
    T0, cp0 = mitsuhashi()
    sel = T >= 80
    print( 'Mitsuhashi 1980 / Shomate 1947 - 1 from 80 K: ' + ', '.join(
        f'{t:g}K {np.interp( t, T0, cp0 ) / c - 1:+.3f}'
        for t, c in zip( T[sel], cp[sel], strict = True )
        if round( t ) % 30 < 11 ) )
    for lbl, f in dyn():
        d = compare.cv_file( f, T ) / ( cp / 3 ) - 1
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        th0 = compare.debye_from_t3( compare.cv_file( f, [ 1.0 ] )[0] )
        th1 = compare.debye_from_cv( T[:1], compare.cv_file( f, T[:1] ) )[0]
        print( f'{lbl}: mean Cv/Cp-1 against Shomate 1947 ' + ', '.join(
            f'{lo}-{hi}K {d[m].mean():+.3f}' for ( lo, hi ), m in zip(
                shomate_ranges, compare.in_ranges( T, shomate_ranges,
                                                   closed = True ),
                strict = True ) )
               + f'. S(298.15K)/S-1 {s / ( s298 / 3 ) - 1:+.3f},'
               f' Debye temperature at 0 K {th0:.0f} K, at {T[0]:g} K'
               f' {th1:.0f} K' )

def cp_minus_cv():
    # T (K) and (Cp - Cv)/Cp = T V beta^2 / (K_T Cp) from Table 4 of Kirby
    # 1967 (K_T = K_S + T V beta^2 / Cp).
    r = rows( 'kirby1967_table4.csv' )
    T = np.array( [ float( x['T'] ) for x in r ] )
    v = np.array( [ float( x['V'] ) for x in r ] ) * 1e-6
    b = np.array( [ float( x['beta'] ) for x in r ] ) * 1e-6
    ks = np.array( [ float( x['Ks'] ) for x in r ] ) * 1e-12
    cp = np.array( [ float( x['Cp'] ) for x in r ] ) * 4.184
    d = T * v * b**2 / ( ks + T * v * b**2 / cp )
    return T, d / cp

def plot_cp( plt ):
    # Cv of the candidates against the Cp of Mitsuhashi and Takahashi 1980
    # and of NIST-JANAF, with the Cp - Cv of Kirby 1967.
    T, cp = mitsuhashi()
    Ts, cps, _, _ = shomate()
    Tj, cpj, _ = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    Tk, dk = cp_minus_cv()
    Tc = np.linspace( 20, 1100, 200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles( [ lb for lb, _
                                                        in dyn() ] ),
                               strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        d = compare.cv_file( f, T ) / ( cp / 3 ) - 1
        axs[1].plot( T, d, marker = 'o', ms = 2.5, **st )
        axs[1].plot( Ts, compare.cv_file( f, Ts ) / ( cps / 3 ) - 1,
                     marker = 'D', ms = 2.5, ls = 'none', mfc = 'none',
                     color = st['color'] )
        print( f'{lbl}: Cv/Cp-1 (Mitsuhashi) ' + ', '.join(
            f'{t:g}K {x:+.3f}' for t, x in zip( T, d, strict = True )
            if t in ( 80, 100, 120, 160, 200, 298.15, 400, 500, 700,
                      1000 ) ) )
    axs[0].plot( T, cp / 3, 'ko', ms = 3, label = compare.measured(
        'Cp, Mitsuhashi 1980' ) )
    axs[0].plot( Ts, cps / 3, 'kD', ms = 3, mfc = 'none',
                 label = compare.measured( 'Cp, Shomate 1947' ) )
    axs[0].plot( Tj, cpj / 3, 's', ms = 3, mfc = 'none', color = 'k',
                 label = 'Cp, NIST-JANAF O-043 (evaluation)' )
    axs[1].plot( Tk, -dk, 'k-', lw = 1.2, label = 'Cv/Cp - 1 expected from'
                 ' the thermal expansion (Kirby 1967)' )
    axs[1].plot( Tj, cpj / np.interp( Tj, T, cp ) - 1, 's', ms = 3,
                 mfc = 'none', color = 'k',
                 label = 'Cp of NIST-JANAF / Cp of Mitsuhashi - 1' )
    axs[1].plot( [], [], 'D', ms = 2.5, mfc = 'none', color = 'k',
                 label = 'Cv / Cp(Shomate) - 1, same colours' )
    for t, x in zip( Tk, dk, strict = True ):
        if t in ( 110, 300, 550 ):
            print( f'(Cp-Cv)/Cp at {t:g}K: {x:.4f} (Kirby 1967)' )
    for t, c in zip( Tj, cpj, strict = True ):
        print( f'NIST-JANAF/Mitsuhashi-1 at {t:g}K: '
               f'{c / np.interp( t, T, cp ) - 1:+.3f}' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp - 1' )
    axs[1].set_ylim( -0.15, 0.25 )
    axs[1].legend( frameon = False, fontsize = 6.5 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 1100 )
    plots.save( fig, 'heatcapacity.svg' )

def dfpt_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'dfpt.json'
                        ).read_text() )

def mapped_energy():
    # The map of phonon energies (meV) of phonondb to those of the proposed
    # VDOS curves (produce.stretch).
    s = produce.ta_scale()
    lo, hi = 1e3 * produce.e1, 1e3 * produce.taper( s )
    def f( e ):
        # negative (imaginary) energies kept
        return np.where( ( e > 0 ) & ( e < hi ), np.interp(
            e, ( 0, lo, hi ), ( 0, s * lo, hi ) ), e )
    return f

def calculated_bands():
    # {label: bands (see phonons.bands)}: the own DFPT (proposed), phonondb
    # with its branches mapped as the scaled curves, phonondb, the MD at
    # 300K.
    pdb = produce.phonopy_results()['bands']
    f = mapped_energy()
    mapped = { k : { **v, 'branches' : [ [ round( float( x ), 3 )
                                           for x in f( np.array( b ) ) ]
                                         for b in v['branches'] ] }
               for k, v in pdb.items() }
    out = { NEW : dfpt_results()['bands'], SCALED : mapped, ALT1 : pdb }
    md = json.loads( ( matutils.subdir( 'output' ) / 'mlip.json'
                     ).read_text() )['md_300K']
    if 'bands' in md:
        out[MD] = md['bands']
    return out

def measured_dispersion():
    # Measured phonon energies (meV): [(label, {direction: (xi, E)})].
    r1 = rows( 'wehinger2016_fig1.csv' )
    r5 = rows( 'wehinger2016_fig5.csv' )
    def sel( rs, src ):
        out = {}
        for r in rs:
            if r['source'].startswith( src ):
                x, y = out.setdefault( r['direction'], ( [], [] ) )
                x.append( float( r['xi'] ) )
                y.append( float( r['energy_meV'] ) )
        return out
    t100 = [ r for r in r5 if r['panel'] == 'b' and r['temperature_K']
             == '100' ]
    # Fig. 5a at 20K: Z, (1/2,1/2,1/4) on M-A, (0,1/4,0) on Gamma-X
    where = { 'Z' : ( 'Gamma-Z', 0.5 ), '1/2 1/2 1/4' : ( 'M-A', 0.25 ),
              '0 1/4 0' : ( 'Gamma-X', 0.25 ) }
    t20 = {}
    for r in r5:
        if r['panel'] == 'a' and float( r['temperature_K'] ) < 21:
            d, x = where[r['q']]
            t20[d] = ( [ x ], [ float( r['energy_meV'] ) ] )
    return [ ( 'Traylor 1971, INS 300K', sel( r1, 'INS' ) ),
             ( 'Wehinger 2016, IXS 295K', sel( r1, 'IXS' ) ),
             ( 'Wehinger 2016, IXS 100K', { 'Gamma-Z' : (
                 [ float( r['xi'] ) for r in t100 ],
                 [ float( r['energy_meV'] ) for r in t100 ] ) } ),
             ( 'Wehinger 2016, IXS 20K', t20 ) ]

def plot_dispersion( plt ):
    # Branches of the own DFPT (proposed), of phonondb and its scaled
    # mapping, of the MD at 300K (effective harmonic) against the measured
    # ones,
    # all energies (top) and the low ones (bottom).
    calc = calculated_bands()
    meas = measured_dispersion()
    dirs = list( rutile.directions )
    fig, axs = plt.subplots( 2, len( dirs ), figsize = ( 9.0, 7.0 ),
                             sharey = 'row', layout = 'constrained' )
    sts = compare.styles( list( calc ) )
    for row, ymax in ( ( 0, 110 ), ( 1, 30 ) ):
        for ax, d in zip( axs[row], dirs, strict = True ):
            for ( lbl, b ), st in zip( calc.items(), sts, strict = True ):
                for i, br in enumerate( b[d]['branches'] ):
                    ax.plot( b[d]['xi'], br, label = lbl if i == 0 else None,
                             **st )
            for ( lbl, m ), mk in zip( meas, '^osD', strict = True ):
                if d in m:
                    ax.plot( *m[d], mk, ms = 3, mfc = 'none', color = 'k',
                             lw = 0, label = compare.measured( lbl ) )
            ax.set_xlim( 0, 0.5 )
            ax.set_ylim( 0, ymax )
            ax.set_title( d, loc = 'left', fontsize = 9 )
            ax.set_xlabel( 'xi' )
        axs[row][0].set_ylabel( 'Energy [meV]' )
    h, lab = axs[1][2].get_legend_handles_labels()
    uniq = dict( zip( lab, h, strict = True ) )
    axs[1][0].legend( uniq.values(), uniq.keys(), frameon = False,
                      fontsize = 6, loc = 'upper left' )
    plots.save( fig, 'dispersion.svg' )
    # elastic constants (rho v^2, GPa) of the acoustic modes near Gamma
    el = { NEW : dfpt_results()['elastic_GPa']['0.01'],
           SCALED : { k : [ x * produce.ta_scale()**2 for x in v ] for k, v
                      in produce.phonopy_results()['elastic_GPa']['0.01']
                      .items() },
           ALT1 : produce.phonopy_results()['elastic_GPa']['0.01'] }
    md = json.loads( ( matutils.subdir( 'output' ) / 'mlip.json'
                     ).read_text() )['md_300K']
    if 'elastic_GPa' in md:
        el[MD] = md['elastic_GPa']['0.01']
    for d, m in rutile.elastic_measured.items():
        print( f'rho v^2 [{d}] (GPa): measured ' + '/'.join(
            f'{x:.0f}' for x in m ) + '; ' + ', '.join(
                f'{lbl.split( ": " )[-1][:12]} ' + '/'.join(
                    f'{x:.0f}' for x in v[d] ) for lbl, v in el.items() ) )
    # lowest energies at the measured wave vectors of the TA modes
    for lbl, m in meas:
        for d, ( xs, es ) in m.items():
            if lbl.startswith( 'Traylor' ):
                continue
            for x, e in zip( xs, es, strict = True ):
                print( f'TA {d} xi={x:g}, {lbl}: {e:.2f} meV; ' + ', '.join(
                    f'{c.split( ": " )[-1][:12]} {lowest( b[d], x ):.2f}'
                    for c, b in calc.items() ) )

def lowest( band, x ):
    # Lowest energy of the branches of band (see phonons.bands) at xi=x.
    return min( float( np.interp( x, band['xi'], br ) )
                for br in band['branches'] )

def plot_xs( plt ):
    # Total cross sections of the old, new and proposed file, at 293.15 and
    # 77 K.
    wl = np.linspace( 0.3, 8.0, 386 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:3], ( '--', '-', ':' ),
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

def bragg_check():
    # Polycrystal Bragg cross sections at 293.15K against those of a file
    # with the mean measured msd at room temperature (and O +-10%).
    wl = np.array( [ 0.5, 0.8, 1.0, 1.4, 1.8 ] )
    rt = [ ( u, ts ) for _, _, ts, u in measured_msd() ]
    mean = { e : float( np.mean( [ next( v for ( v, _ ), t in zip(
        u[e], ts, strict = True ) if t > 290 ) for u, ts in rt ] ) )
             for e in elements }
    def bragg( m ):
        c = produce.composer( '' )
        for e in elements:
            c.set_dyninfo_msd( e, m[e], temperature = 293.15 )
        return NC.createScatter( c.register_as( 'tio2_msd_ref.ncmat' )
                                 + ';temp=293.15K;comp=bragg' ).xsect(
                                     wl = wl )
    ref = bragg( mean )
    print( 'Bragg at ' + ', '.join( f'{x:g}' for x in wl ) + ' Aa against'
           ' the mean measured msd (' + ', '.join(
               f'{e} {v:.5f}' for e, v in mean.items() ) + '):' )
    for lbl, f in [ *files()[:1], *files()[2:] ]:
        b = NC.createScatter( f'{f};temp=293.15K;comp=bragg' ).xsect(
            wl = wl )
        print( f'  {lbl}: ' + ' '.join( f'{x / y - 1:+.3f}'
                                        for x, y in zip( b, ref,
                                                         strict = True ) ) )
    for k in ( 0.9, 1.1 ):
        b = bragg( { 'Ti' : mean['Ti'], 'O' : k * mean['O'] } )
        print( f'  measured, O x{k:g}: ' + ' '.join(
            f'{x / y - 1:+.3f}' for x, y in zip( b, ref, strict = True ) ) )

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
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms)' )
    for key in ( 'phonondb', 'mp' ):
        d = produce.phonopy_results() if key == 'phonondb' else \
            produce.json.loads( ( matutils.subdir( 'output' )
                                  / 'phonons.json' ).read_text() )['mp']
        print( f'{key}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
               f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
        for e, v in d['elements'].items():
            print( f'{key} (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
                   f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    d = produce.phonopy_results()
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}, '
               'anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join(
                   f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )
    zb = d['zone_boundary_meV']
    print( 'phonondb, lowest energies at the zone boundary [meV]: '
           + ', '.join( f'{k} {v[0]:g}' for k, v in zb.items() ) )
    s = produce.ta_scale()
    e2 = produce.taper( s )
    f = lambda x: float( np.interp( x, ( 0, produce.e1, e2 ),  # noqa: E731
                                    ( 0, s * produce.e1, e2 ) ) )
    print( f'TA scale {s} (measured/phonondb: ' + ', '.join(
        f'{k} {v / zb[k][0]:.3f}' for k, v in produce.ta_measured.items() )
           + f'), taper to {1e3 * e2:.1f} meV; mapped TA energies: '
           + ', '.join( f'{k} {1e3 * f( 1e-3 * v[0] ):.2f}'
                        for k, v in zb.items() ) )
    gamma_modes()

def traylor_gamma():
    # Energies at Gamma measured at 300K by inelastic neutron scattering
    # (Table V of Traylor et al. 1971): [(label as printed, THz, esd)], the
    # second B1u mode (printed B1u with superscript 2) as "B1u 2".
    out = []
    for r in rows( 'traylor1971_tables1-5.csv' ):
        m = re.fullmatch( r'([\d.]+)\+-([\d.]+)', r['neutron'] )
        if m:
            out.append( ( r['mulliken'].replace( 'B1u2', 'B1u 2' ),
                          float( m.group( 1 ) ), float( m.group( 2 ) ) ) )
    return out

def porto_raman():
    # Raman-active modes at Gamma of TiO2 (1/cm), measured at room
    # temperature (Table I of Porto, Fleury and Damen 1967): {label: value}.
    return { r['symmetry'] : int( r['TiO2'] )
             for r in rows( 'porto1967_table1.csv' ) }

def dfpt_gamma():
    # Optical modes at Gamma of the own DFPT (TO, without the non-analytic
    # term): [(label, meV)], from the force constants in output/.
    import pathlib
    import tarfile
    import tempfile

    import dft

    from ncdataprep import phonons
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path( tmp )
        ( d / 'nonac' ).mkdir()
        with tarfile.open( matutils.subdir( 'output' ) / 'dfpt_fc.tar.xz'
                           ) as tf:
            for m, dest in ( ( 'x.fc', 'x.fc' ), ( 'x_nonac.fc',
                                                   'nonac/x.fc' ),
                             ( 'scf.in', 'scf.in' ) ):
                ( d / dest ).write_bytes( tf.extractfile( m ).read() )
        ph, _ = dft.load( d )
    ph.nac_params = None
    ph.run_irreps( [ 0, 0, 0 ] )
    ir = ph.irreps
    return [ ( lbl, 1e3 * phonons.THZ2EV * float( ir.frequencies[b[0]] ) )
             for b, lbl in zip( ir.band_indices, ir._ir_labels, strict = True )
             if lbl ]

def gamma_modes():
    # The optical modes at Gamma of the own DFPT and of phonondb (TO, no
    # LO-TO splitting at q=0), also as mapped by the scaled curves, and the
    # measured ones.
    from ncdataprep import phonons
    print( 'Gamma, own DFPT [meV]: ' + ', '.join(
        f'{lbl} {e:.2f}' for lbl, e in dfpt_gamma() ) )
    mapped = mapped_energy()
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-2657_phonopy_params.yaml.xz' )
    ph.run_irreps( [ 0, 0, 0 ] )
    ir = ph.irreps
    for b, lbl in zip( ir.band_indices, ir._ir_labels, strict = True ):
        if lbl:
            e = 1e3 * phonons.THZ2EV * float( ir.frequencies[b[0]] )
            print( f'Gamma {lbl}: phonondb {e:.2f} meV, mapped '
                   f'{mapped( e ):.2f} meV' )
    print( 'Gamma, measured (Traylor 1971, neutrons) [meV]: ' + ', '.join(
        f'{lbl} {1e3 * phonons.THZ2EV * v:.2f}'
        for lbl, v, _ in traylor_gamma() ) )
    print( 'Gamma, measured (Porto 1967, Raman) [meV]: ' + ', '.join(
        f'{lbl} {1e3 * phonons.THZ2EV * 0.0299792458 * v:.2f}'
        for lbl, v in porto_raman().items() ) )

# Density (g/cm3) used by Wachtman et al. 1962 (p. 468, from Swanson and
# Tatge), also for the sound velocities from their elastic constants.
wachtman_density = 4.250

def elastic_constants():
    # Elastic constants (GPa, with standard deviations) at room temperature
    # of Wachtman et al. 1962 ("present work" of their Table 5, printed in
    # 1e12 dyn/cm2 = 100 GPa), as {'C11': (value, esd), ...}.
    out = {}
    for r in rows( 'wachtman1962_table5.csv' ):
        if re.fullmatch( 'c[1-6][1-6]', r['parameter'] ):
            v, e = r['present_work_e'].split( '±' )
            out['C' + r['parameter'][1:]] = ( 100 * float( v ),
                                              100 * float( e ) )
    return out

# Acoustic modes near Gamma: direction, branch (u: polarisation), rho v^2 as
# a sum of elastic constants with weights (tetragonal 4/mmm).
acoustic_modes = (
    ( 'Gamma-X', 'LA', { 'C11' : 1 } ),
    ( 'Gamma-X', 'TA, u along [010]', { 'C66' : 1 } ),
    ( 'Gamma-X', 'TA, u along [001]', { 'C44' : 1 } ),
    ( 'Gamma-M', 'LA', { 'C11' : 0.5, 'C12' : 0.5, 'C66' : 1 } ),
    ( 'Gamma-M', 'TA, u along [1-10]', { 'C11' : 0.5, 'C12' : -0.5 } ),
    ( 'Gamma-M', 'TA, u along [001]', { 'C44' : 1 } ),
    ( 'Gamma-Z', 'LA', { 'C33' : 1 } ),
    ( 'Gamma-Z', 'TA (doubly degenerate)', { 'C44' : 1 } ) )

# Wave vectors at xi = 1 of the directions from Gamma (reciprocal lattice
# units: xi runs to 0.5 at X, M and Z).
direction_vectors = { 'Gamma-X' : ( 1, 0, 0 ), 'Gamma-M' : ( 1, 1, 0 ),
                      'Gamma-Z' : ( 0, 0, 1 ) }

def sound_velocities():
    # Sound velocities (m/s, with esd) from the elastic constants and the
    # density of Wachtman et al.: [(direction, branch, v, esd, rho v^2 in
    # GPa)].
    C = elastic_constants()
    rho = 1e3 * wachtman_density
    out = []
    for d, b, w in acoustic_modes:
        c = sum( x * C[k][0] for k, x in w.items() )
        e = math.hypot( *( x * C[k][1] for k, x in w.items() ) )
        v = math.sqrt( 1e9 * c / rho )
        out.append( ( d, b, v, v * e / ( 2 * c ), c ) )
    return out

def print_velocities():
    # Measured sound velocities against those of the acoustic branches of
    # the own DFPT and phonondb near Gamma (rho v^2 at xi=0.01, sorted per
    # direction), also with the energy map of the scaled curves (x1.5
    # there).
    el = produce.phonopy_results()['elastic_GPa']['0.01']
    ed = dfpt_results()['elastic_GPa']['0.01']
    s = produce.ta_scale()
    keys = { 'Gamma-X' : '100', 'Gamma-M' : '110', 'Gamma-Z' : '001' }
    vs = sound_velocities()
    for d, k in keys.items():
        meas = sorted( ( c, v, b ) for dd, b, v, _, c in vs if dd == d )
        calc = sorted( el[k] )
        if d == 'Gamma-Z':
            meas.insert( 0, meas[0] )
        print( f'Sound velocities along {d}: ' + ', '.join(
            f'{b} {v:.0f} m/s (DFPT {math.sqrt( y / c ):.2f}, phonondb '
            f'{math.sqrt( x / c ):.2f}, mapped {s * math.sqrt( x / c ):.2f}'
            ' times)' for ( c, v, b ), x, y in zip(
                meas, calc, sorted( ed[k] ), strict = True ) ) )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100 )
    sel = T <= 1500
    dev = compare.plot_thermo( dyn(), T[sel], cp[sel] / 3, S[sel] / 3,
                               'NIST-JANAF', 1500 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000, 1500 ) ) )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

refs = {
    'howard1991' : ref( [ 'C.J.Howard', 'T.M.Sabine', 'F.Dickson' ],
                        'Structural and thermal parameters for rutile and'
                        ' anatase', 'Acta Crystallographica B47 (1991)'
                        ' 462-468', 1991, '10.1107/S010876819100335X' ),
    'burdett1987' : ref( [ 'J.K.Burdett', 'T.Hughbanks', 'G.J.Miller',
                           'J.W.Richardson', 'J.V.Smith' ],
                         'Structural-electronic relationships in inorganic'
                         ' solids: powder neutron diffraction studies of the'
                         ' rutile and anatase polymorphs of titanium dioxide'
                         ' at 15 and 295 K', 'Journal of the American'
                         ' Chemical Society 109 (1987) 3639-3646', 1987,
                         '10.1021/ja00246a021' ),
    'swope1995' : ref( [ 'R.J.Swope', 'J.R.Smyth', 'A.C.Larson' ],
                       'H in rutile-type compounds: I. Single-crystal neutron'
                       ' and X-ray diffraction study of H in rutile',
                       'American Mineralogist 80 (1995) 448-453', 1995,
                       '10.2138/am-1995-5-604' ),
    'seki1984' : ref( [ 'H.Seki', 'N.Ishizawa', 'N.Mizutani', 'M.Kato' ],
                      'High temperature structures of the rutile-type'
                      ' oxides, TiO2 and SnO2', 'Journal of the Ceramic'
                      ' Association, Japan 92 (1984) 219-223', 1984,
                      '10.2109/jcersj1950.92.1064_219' ),
    'shomate1947' : ref( [ 'C.H.Shomate' ], 'Heat capacities at low'
                         ' temperatures of titanium dioxide (rutile and'
                         ' anatase)', 'Journal of the American Chemical'
                         ' Society 69 (1947) 218-219', 1947,
                         '10.1021/ja01194a008' ),
    'mitsuhashi1980' : ref( [ 'T.Mitsuhashi', 'Y.Takahashi' ],
                            'Measurement and analysis of high-temperature'
                            ' heat capacity of rutile', 'Journal of the'
                            ' Ceramic Association, Japan 88 (1980) 305-311',
                            1980, '10.2109/jcersj1950.88.1018_305' ),
    'janaf' : ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables,'
                   ' Fourth Edition, table O-043 (titanium oxide, rutile)',
                   'Journal of Physical and Chemical Reference Data,'
                   ' Monograph 9 (1998)', 1998, '10.18434/T42S31' ),
    'traylor1971' : ref( [ 'J.G.Traylor', 'H.G.Smith', 'R.M.Nicklow',
                           'M.K.Wilkinson' ], 'Lattice dynamics of rutile',
                         'Physical Review B 3 (1971) 3457-3472', 1971,
                         '10.1103/PhysRevB.3.3457' ),
    'wehinger2016' : ref( [ 'B.Wehinger', 'A.Bosak', 'P.T.Jochym' ],
                          'Soft phonon modes in rutile TiO2', 'Physical'
                          ' Review B 93 (2016) 014303', 2016,
                          '10.1103/PhysRevB.93.014303' ),
    'porto1967' : ref( [ 'S.P.S.Porto', 'P.A.Fleury', 'T.C.Damen' ],
                       'Raman spectra of TiO2, MgF2, ZnF2, FeF2, and MnF2',
                       'Physical Review 154 (1967) 522-526', 1967,
                       '10.1103/PhysRev.154.522' ),
    'wachtman1962' : ref( [ 'J.B.Wachtman', 'W.E.Tefft', 'D.G.Lam' ],
                          'Elastic constants of rutile (TiO2)', 'Journal of'
                          ' Research of the National Bureau of Standards'
                          ' 66A (1962) 465', 1962, '10.6028/jres.066A.047' ),
    'togo' : ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                  ' phonopy and phono3py', 'Journal of the Physical Society'
                  ' of Japan 92 (2023) 012001', 2023,
                  '10.7566/JPSJ.92.012001' ) }

msd_origin = {
    'howard1991' : 'neutron powder diffraction at room temperature (taken'
    ' as 295 K), their own refinement in Table 3 of the publication (the'
    ' other rows of that table quote earlier studies).',
    'burdett1987' : 'neutron time-of-flight powder diffraction at 15 and'
    ' 295 K, Table II of the publication. Ti scatters'
    ' neutrons weakly (b = -3.4 fm), so its value at 15 K, below the'
    ' zero-point motion of any of the calculations, is uncertain beyond its'
    ' stated error.',
    'swope1995' : 'single crystal X-ray diffraction of synthetic rutile at'
    ' 300 K (Uiso of Table 2 of the publication). Left out: the natural'
    ' crystal (Al, Nb and Cr on the Ti site) and its neutron refinement at'
    ' 24 K, whose Ti values are smaller than their errors.',
    'seki1984' : 'single crystal X-ray diffraction (Mo Ka, sphere of 0.25'
    ' mm, absorption and isotropic extinction corrected) of a Verneuil'
    ' crystal from 300 to 1280 K, Table 3 of the publication (no correction'
    ' for thermal diffuse scattering mentioned). X-ray values of O next to'
    ' Ti are less reliable than neutron ones: at 300 K O is 17% above'
    ' Howard et al. 1991.' }

def export_msd():
    for key, _, ts, u in measured_msd():
        for e in elements:
            compare.export_literature(
                f'{key}_tio2_{e.lower()}', refs[key],
                f'Mean squared displacement (Ueq, from U11 and U33) of {e} in'
                f' rutile, from {msd_origin[key]}', 'msd', [ {
                    'temperatures_K' : ts,
                    'msd_AA2' : [ round( v, 6 ) for v, _ in u[e] ],
                    'msd_err_AA2' : [ round( x, 6 ) for _, x in u[e] ] } ] )

uij_origin = {
    'howard1991' : 'neutron powder diffraction at room temperature (taken'
    ' as 295 K), their own refinement in Table 3 of the publication.',
    'burdett1987' : 'neutron time-of-flight powder diffraction at 15 and'
    ' 295 K, Table II of the publication. Ti scatters neutrons weakly (b ='
    ' -3.4 fm), so its values are less certain than those of O.',
    'swope1995' : 'single crystal X-ray diffraction of synthetic rutile at'
    ' 300 K, Table 2 of the publication. Left out: the natural crystal (Al,'
    ' Nb and Cr on the Ti site) and its neutron refinement at 24 K, whose'
    ' Ti values are smaller than their errors.',
    'seki1984' : 'single crystal X-ray diffraction (Mo Ka, sphere of 0.25'
    ' mm, absorption and isotropic extinction corrected) of a Verneuil'
    ' crystal from 300 to 1280 K, Table 3 of the publication (no correction'
    ' for thermal diffuse scattering mentioned). X-ray values of O next to'
    ' Ti are less reliable than neutron ones: at 300 K U11 and U33 of O are'
    ' 15 and 23% above Howard et al. 1991.' }

def export_uij():
    for key, d in measured_uij():
        for e, ( p, ts, comps ) in d.items():
            where = 'Ti at 0,0,0' if e == 'Ti' else 'O at x,x,0'
            compare.export_literature(
                f'{key}_tio2_{e.lower()}_uij', refs[key],
                f'Anisotropic displacements U11 (= U22), U33 and U12 (U13 ='
                f' U23 = 0) of {e} in rutile, for {where}, from'
                f' {uij_origin[key]}', 'uij', [ {
                    'site' : e, 'position' : p, 'component' : c,
                    'temperatures_K' : ts,
                    'uij_AA2' : [ round( v, 6 ) + 0.0 for v, _ in u ],
                    'uij_err_AA2' : [ round( x, 6 ) for _, x in u ] }
                                                   for c, u in comps.items() ] )

def export_zone_centre():
    compare.export_literature(
        'porto1967_tio2', refs['porto1967'], 'Energies of the four'
        ' Raman-active phonon modes at the zone centre of a single crystal'
        ' of rutile at room temperature, by polarised Raman scattering,'
        ' Table I of the publication (instrumental width about 5 1/cm).',
        'dispersion', [ { 'direction' : 'Gamma', 'branch' : lbl,
                          'method' : 'Raman', 'xi' : [ 0 ],
                          'wavenumber_invcm' : [ v ] }
                        for lbl, v in porto_raman().items() ] )
    C = elastic_constants()
    compare.export_literature(
        'wachtman1962_tio2', refs['wachtman1962'], 'Sound velocities of'
        ' rutile at room temperature along [100] (Gamma-X), [110] (Gamma-M)'
        ' and [001] (Gamma-Z), from the elastic constants of a single'
        ' crystal (from resonance frequencies) in Table 5 of the'
        ' publication (' + ', '.join(
            f'{k} {C[k][0]:.1f}({10 * C[k][1]:.0f})' for k in
            ( 'C11', 'C12', 'C33', 'C44', 'C66' ) ) + ' GPa, with standard'
        f' deviations), and the density it used ({wachtman_density:.3f}'
        ' g/cm3): rho v^2 = C11, C66 and C44 along [100],'
        ' (C11+C12)/2+C66, (C11-C12)/2 and C44 along [110], C33 and C44'
        ' along [001]. u is the polarisation of the transverse modes.',
        'sound_velocity', [ { 'direction' : d, 'branch' : b,
                              'velocity_m_per_s' : round( v ),
                              'velocity_err_m_per_s' : round( e ),
                              'method' : 'elastic constants' }
                            for d, b, v, e, _ in sound_velocities() ] )

def export_thermo():
    Ts, cps, s298, u298 = shomate()
    how = ( ' of rutile (99.7% TiO2, a powder) per mol of TiO2, by adiabatic'
            ' calorimetry, converted from defined calories (4.1833'
            ' international joules, the unit of 4.1840 J) to J.' )
    compare.export_literature(
        'shomate1947_tio2', refs['shomate1947'], 'Heat capacity Cp' + how
        + f' All measured points of Table I, {Ts[0]:g} to {Ts[-1]:g} K (the'
        ' value at 298.16 K, read from a smooth curve, left out). Stated'
        ' maximum precision uncertainty 0.3%.', 'heat_capacity',
        [ { 'temperatures_K' : Ts.tolist(),
            'cp_J_per_K_mol' : [ round( x, 4 ) for x in cps ] } ] )
    compare.export_literature(
        'shomate1947_tio2_entropy', refs['shomate1947'], 'Entropy S(298.16'
        ' K)' + how + ' Table II: from the measured points above 52 K, and'
        ' extrapolated below with a sum of Debye and Einstein functions'
        ' fitted to them (0.60 of 12.01 cal/(K mol)).', 'entropy',
        [ { 'temperatures_K' : [ 298.16 ],
            's_J_per_K_mol' : [ round( s298, 2 ) ],
            's_err_J_per_K_mol' : [ round( u298, 2 ) ] } ] )
    T, cp = mitsuhashi()
    compare.export_literature(
        'mitsuhashi1980_tio2', refs['mitsuhashi1980'],
        'Heat capacity of a Verneuil single crystal of rutile (99.99%), per'
        ' mol of TiO2, by laser-flash calorimetry from 80 to 1100 K, smoothed'
        ' values of Table 1 of the publication. Stated reproducibility 0.5%'
        ' below 800 K and 1% above. Below 130 K the values are 1 to 2% above'
        ' the earlier adiabatic calorimetry (as stated in the publication).',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ] )
    jT, jcp, jS = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    behind = ( ' An evaluation of calorimetry (adiabatic below room'
               ' temperature, drop calorimetry above), so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_o043_tio2', refs['janaf'], 'Heat capacity of rutile per mol'
        ' of TiO2, from 100 to 1500 K, from table O-043 of NIST-JANAF.'
        + behind, 'heat_capacity', [ { 'temperatures_K' : jT.tolist(),
                                       'cp_J_per_K_mol' : jcp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_o043_tio2_entropy', refs['janaf'], 'Entropy of rutile per'
        ' mol of TiO2, from 100 to 1500 K, from table O-043 of NIST-JANAF.'
        + behind, 'entropy', [ { 'temperatures_K' : jT.tolist(),
                                 's_J_per_K_mol' : jS.tolist() } ],
        calculated = True )

def export_dispersion():
    meas = measured_dispersion()
    temps = ( 300.0, 295.0, 100.0, 20.0 )
    series = { 'traylor1971' : [], 'wehinger2016' : [] }
    for ( lbl, m ), t in zip( meas, temps, strict = True ):
        key = 'traylor1971' if lbl.startswith( 'Traylor' ) else 'wehinger2016'
        for d, ( x, y ) in m.items():
            series[key].append( { 'temperature_K' : t, 'direction' : d,
                                  'xi' : x, 'energy_meV' : y } )
    series['traylor1971'] += [
        { 'temperature_K' : 300.0, 'direction' : 'Gamma', 'branch' : lbl,
          'method' : 'neutron', 'xi' : [ 0 ], 'frequency_THz' : [ v ],
          'frequency_err_THz' : [ e ] } for lbl, v, e in traylor_gamma() ]
    compare.export_literature(
        'traylor1971_tio2', refs['traylor1971'], 'Phonon energies of a'
        ' single crystal of rutile at 300 K by inelastic neutron scattering,'
        ' along Gamma-X [xi,0,0],'
        ' Gamma-M [xi,xi,0] and Gamma-Z [0,0,xi] in reciprocal units of the'
        ' tetragonal cell, all branches as points. The publication shows'
        ' them only in figures (Figs. 5 and 6, values at the zone boundary in'
        ' Table V): read from the vector drawing of Fig. 1 of Wehinger,'
        ' Bosak and Jochym, Phys. Rev. B 93 (2016) 014303, which replots'
        ' them (marker centres, not by eye). At X and M they agree with'
        ' Table V within 0.6%. The energies at Gamma, labelled with their'
        ' symmetry, are those of Table V (the second B1u mode, printed'
        ' with a superscript 2, as "B1u 2").', 'dispersion',
        series['traylor1971'] )
    compare.export_literature(
        'wehinger2016_tio2', refs['wehinger2016'], 'Energies of the'
        ' transverse acoustic (TA) phonons of a single crystal of rutile by'
        ' inelastic X-ray scattering (ID28 at the ESRF, 3 meV resolution):'
        ' at 295 K along Gamma-Z [0,0,xi] and M-A [1/2,1/2,xi] (Fig. 1 of'
        ' the publication, read from its vector drawing), at 100 K along'
        ' Gamma-Z (Fig. 5b) and at 20 K at Z, (1/2,1/2,1/4) and (0,1/4,0)'
        ' (Fig. 5a), both digitised from the image by a script, not by eye.'
        ' Other temperatures of Fig. 5a (50 to 250 K) are left out: the TA'
        ' energies rise almost linearly with temperature in between.',
        'dispersion', series['wehinger2016'] )
    series = []
    for d, b in produce.phonopy_results()['bands'].items():
        series += [ { 'direction' : d, 'xi' : b['xi'],
                      'energy_meV' : [ x + 0.0 for x in br ] }
                    for br in b['branches'] ]
    compare.export_literature(
        f'togo_phonondb_mp{mpid}_tio2', refs['togo'], 'Phonon branches of'
        ' rutile calculated with phonopy from the force constants of'
        ' phonondb (A. Togo, PBEsol, 2x2x4 supercell, with the non-analytic'
        f' term from Born charges), entry mp-{mpid},'
        f' https://mdr.nims.go.jp/datasets/{uuid}, the calculation behind'
        ' the phonon spectra of TiO2_sg136_Rutile_unscaled.ncmat (imaginary'
        ' energies given as negative), along'
        ' Gamma-X, Gamma-M, Gamma-Z and M-A (reciprocal units of the'
        ' tetragonal cell), xi in steps of 0.01, one series per branch,'
        ' followed through crossings by the overlap of the eigenvectors at'
        ' neighbouring wave vectors.', 'dispersion', series,
        terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )

OWN = { 'authors' : [ 'NCrystal developers' ], 'title' : 'Phonons of rutile,'
        f' DFPT calculation for {fn}', 'publication' : 'ncrystal-dataprep'
        ' (materials/TiO2_sg136_Rutile)', 'year' : 2026,
        'url' : 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
        'materials/TiO2_sg136_Rutile/README.md#own-calculation' }

def export_dfpt():
    # The branches of the own DFPT, behind the proposed curves.
    d = dfpt_results()
    s = d['dft']
    series = []
    for name, b in d['bands'].items():
        series += [ { 'direction' : name, 'xi' : b['xi'],
                      'energy_meV' : [ x + 0.0 for x in br ] }
                    for br in b['branches'] ]
    compare.export_literature(
        'ncrystal_dataprep_dfpt_tio2', OWN, 'Phonon branches of rutile'
        ' calculated with phonopy from the force constants of a DFPT'
        f' calculation (Quantum ESPRESSO, {s["functional"]}, GBRV ultrasoft'
        f' pseudopotentials, cell relaxed in {s["functional"]}: a ='
        f' {s["a"]:.4f}, c = {s["c"]:.4f} Aa, force constants from a'
        f' {"x".join( str( n ) for n in s["qgrid"] )} q-point grid, with the'
        ' non-analytic term from the calculated Born charges and dielectric'
        f' tensor), the calculation behind the VDOS of {fn}. How it was'
        ' done: the section Own calculation of the reference. Along'
        ' Gamma-X, Gamma-M, Gamma-Z and M-A (reciprocal units of the'
        ' tetragonal cell), xi in steps of 0.01, one series per branch,'
        ' followed through crossings by the overlap of the eigenvectors at'
        ' neighbouring wave vectors.', 'dispersion', series,
        terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep',
        calculated = True )

def export_mapped():
    # The branches of phonondb with the energy map of the scaled curves.
    series = []
    for d, b in calculated_bands()[SCALED].items():
        series += [ { 'direction' : d, 'xi' : b['xi'],
                      'energy_meV' : [ x + 0.0 for x in br ] }
                    for br in b['branches'] ]
    s = produce.ta_scale()
    e2 = 1e3 * produce.taper( s )
    compare.export_literature(
        f'togo_phonondb_mp{mpid}_tio2_ta_scaled', refs['togo'], 'The'
        f' phonon branches of togo_phonondb_mp{mpid}_tio2 (phonondb,'
        ' PBEsol) with the map of phonon energies which turns the phonon'
        ' spectra of phonondb into those of TiO2_sg136_Rutile_tascaled.ncmat:'
        ' energies'
        f' E below {1e3 * produce.e1:g} meV become {s:g} E, linearly to no'
        f' change at {e2:.1f} meV, and higher ones are kept (as are the'
        ' imaginary ones, given as negative). The factor is the mean ratio'
        ' of the measured to the calculated transverse acoustic energies at'
        ' X and Z (Traylor et al. 1971), and the upper end was fitted to'
        ' the entropy of NIST-JANAF at 298.15 K.', 'dispersion', series,
        terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the data files of the other
    # candidates.
    compare.export_validation( fn, validation )
    for f in ( '_tascaled', '_unscaled', '_md300K' ):
        compare.export_datafile( fn.replace( '.ncmat', f'{f}.ncmat' ) )
    export_msd()
    export_uij()
    export_thermo()
    export_dispersion()
    export_zone_centre()
    export_mapped()
    export_dfpt()

ends = ', '.join( f'"{d}" = [{", ".join( f"{x:g}" for x in e )}]'
                  for d, e in direction_vectors.items() )

validation = f"""\
# Validation of {fn} against the measured heat capacity,
# entropy, displacements from diffraction, phonon dispersion, energies at
# the zone centre and sound velocities. There are no measured total cross
# sections of rutile (EXFOR).

[[datafile]]
file = "{fn.replace( '.ncmat', '_tascaled.ncmat' )}"
label = "phonondb, TA x1.5"
reason = "The phonon spectra of phonondb (PBEsol, mp-{mpid}) with the \
transverse acoustic energies scaled up by 1.50, to the energies measured at \
X and Z, and the scaling tapered to fit the measured entropy at 298.15K: \
the displacements of Ti agree with the measured ones, but those of O are 2 \
to 25% below them, and the sound velocities are 1.45 to 2.4 times those \
from the elastic constants."
extra = true

[[datafile]]
file = "{fn.replace( '.ncmat', '_unscaled.ncmat' )}"
label = "phonondb, unscaled"
reason = "The phonon spectra of phonondb (PBEsol, mp-{mpid}): the \
transverse acoustic modes are too soft, so the displacements of Ti are \
twice those measured, and the heat capacity is 10% above the measured one \
at 100K."
extra = true

[[datafile]]
file = "{fn.replace( '.ncmat', '_md300K.ncmat' )}"
label = "MD at 300K"
reason = "Effective harmonic phonon spectra of molecular dynamics at 300K \
with the machine-learned potential MACE-MP-0b3: the transverse acoustic \
energies and the displacements of Ti agree with the measured ones without \
a fit, but the optical modes are 4% too soft, so the displacements of O \
are 10 to 26% above the measured ones and the heat capacity 5 to 10% \
above the Cp of Mitsuhashi and Takahashi 1980 from 100 to 300K (5 to 12% \
above that of Shomate 1947)."
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Cv of the phonon spectra against the measured Cp. Cv should lie \
below Cp by the thermal expansion term, 0.4% at 110K and 1.1% at 300K (Kirby \
1967). Against the adiabatic calorimetry of Shomate 1947 (52 to 298K, \
precision 0.3%), {fn} is 5.6%, 5.4% and 4.0% above the measured Cp on \
average from 52 to 70, 70 to 100 and 100 to 150K, and 1.5% from 250 to \
300K: its transverse acoustic modes are too soft (Cv can not exceed Cp). \
Against the laser-flash calorimetry of Mitsuhashi and Takahashi 1980 \
(reproducibility 0.5%, 1 to 2% above Shomate below 130K) it is 3.7% above \
at 80K, 3.1% at 100K and 1.4% at 300K, and 0.9% below at 550K, where the \
expected Cv is 2.1% below Cp (so 1.3% above the expected Cv). NIST-JANAF \
agrees with \
Mitsuhashi and Takahashi within 0.7% from 200 to 1100K."
xmin = 20
xmax = 600

[[plot.data]]
literature = "shomate1947_tio2"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "mitsuhashi1980_tio2"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "janaf_o043_tio2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy of Shomate 1947 at 298.16K (50.25 J/(K mol), \
uncertainty 0.21, of which 5% extrapolated below 52K) and of NIST-JANAF \
(from calorimetry). {fn} is 3.6% above Shomate 1947 at 298.15K. Against \
NIST-JANAF it is 7.7% above at 100K, 3.5% at 298.15K and within 2.2% from \
500 to 1500K: the entropy implies phonon energies 1.2 to 4.2% above those \
of {fn} from 100 to 1000K."
xmin = 50
xmax = 1500

[[plot.data]]
literature = "shomate1947_tio2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "janaf_o043_tio2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Ti"
cfg = [""]
comment = "Ueq of Ti from diffraction, 0.0052 (Burdett et al.) to 0.0066 \
Aa^2 (Seki et al.) at room temperature. {fn} is 20% above Howard et al. \
and Swope et al., and 24 to 31% above Seki et al. from 520 to 1280K: its \
transverse acoustic energies are 10% (X) and 21% (Z) below those \
measured at 300K at the zone boundary, and up to 27% along M-A at 295K (phonon \
dispersion), and these modes set the displacements of Ti (raising \
them by 1.5 in the phonondb curves halves them). The value of Burdett et al. \
at 15K is below the zero-point motion of all calculations (0.0018 Aa^2 or \
more): Ti scatters neutrons weakly. The PBEsol calculation of phonondb gives \
about twice the measured values."
xmin = 5
xmax = 1300

[[plot.data]]
literature = "howard1991_tio2_ti"
element = "Ti"

[[plot.data]]
literature = "burdett1987_tio2_ti"
element = "Ti"

[[plot.data]]
literature = "swope1995_tio2_ti"
element = "Ti"

[[plot.data]]
literature = "seki1984_tio2_ti"
element = "Ti"

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = "Ueq of O from diffraction, 0.0046 (Howard et al.) to 0.0054 Aa^2 \
(Seki et al.) at room temperature. {fn} is between these (11% above Howard \
et al., 4% below Seki et al.), equal to Burdett et al. at 15K, and 3 to 12% \
below Seki et al. from 520 to 1280K. O gives most of the Bragg intensities \
at short wavelengths: those of {fn} are 2.0% below those of the mean \
measured displacements at 0.5 Aa and 1.2% below at 1 Aa, while the spread \
of the measured values of O, about 10%, makes them uncertain by about 7% at \
0.5 Aa."
xmin = 5
xmax = 1300

[[plot.data]]
literature = "howard1991_tio2_o"
element = "O"

[[plot.data]]
literature = "burdett1987_tio2_o"
element = "O"

[[plot.data]]
literature = "swope1995_tio2_o"
element = "O"

[[plot.data]]
literature = "seki1984_tio2_o"
element = "O"

[[plot]]
kind = "uij"
title = "anisotropic displacements of Ti"
cfg = [""]
comment = "U11 (= U22), U33 and U12 of Ti at 0,0,0 from diffraction. {fn} \
takes the shape from the calculation of its phonon spectrum (U33/U11 = \
0.65): at 295K it gives U11, U33, U12 = 0.0083, 0.0054, -0.0004 Aa^2, \
against 0.0055 to 0.0075, 0.0045 to 0.0050 and -0.0001 to -0.0004 measured \
(U33/U11 from 0.66 to 0.82), and at 1280K 0.0348, 0.0224 against 0.0266, \
0.0184 (Seki et al.)."
xmin = 5
xmax = 1300
max_shown = 15
max_shown_reason = "The three components of each of the four measurements: \
their spread at room temperature is the main uncertainty."

[[plot.data]]
literature = "howard1991_tio2_ti_uij"

[[plot.data]]
literature = "burdett1987_tio2_ti_uij"

[[plot.data]]
literature = "swope1995_tio2_ti_uij"

[[plot.data]]
literature = "seki1984_tio2_ti_uij"

[[plot]]
kind = "uij"
title = "anisotropic displacements of O"
cfg = [""]
comment = "U11 (= U22), U33 and U12 of O at x,x,0 from diffraction. At 295K \
{fn} gives U11, U33, U12 = 0.0056, 0.0044, -0.0023 Aa^2, against 0.0052 to \
0.0060, 0.0035 to 0.0047 and -0.0016 to -0.0020 measured, and at 1280K \
0.0206, 0.0162, -0.0087 against 0.0237, 0.0182, -0.0086 (Seki et al., \
X-ray)."
xmin = 5
xmax = 1300
max_shown = 15
max_shown_reason = "The three components of each of the four measurements: \
their spread at room temperature is the main uncertainty."

[[plot.data]]
literature = "howard1991_tio2_o_uij"

[[plot.data]]
literature = "burdett1987_tio2_o_uij"

[[plot.data]]
literature = "swope1995_tio2_o_uij"

[[plot.data]]
literature = "seki1984_tio2_o_uij"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The measured spectrum of rutile (Lan et al. 2015, 300 and \
1373K) is neutron-weighted, which these plots cannot show for a compound."
comment = "The measured neutron-weighted spectrum (Lan et al. 2015, 300K) \
has its first peak, of the transverse acoustic modes, at 14 meV. {fn} puts \
it at 12 meV, the PBEsol calculation of phonondb at 10.5 meV. The measured \
branches are in the phonon dispersion plot."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-M", "Gamma-Z", "M-A"]
direction_vectors = {{ {ends} }}
comment = "Measured at 300K (neutrons, all branches) and at 295, 100 and 20K \
(X-rays, the transverse acoustic modes), against the branches of the DFPT \
calculation behind {fn}, of phonondb (mp-{mpid}, PBEsol) and of phonondb \
with the map of energies of {fn.replace( '.ncmat', '_tascaled.ncmat' )}. \
The transverse acoustic energies of {fn} are too low: at the zone boundary \
10% (X) and 21% (Z) below the neutron energies at 300K, and 7% at Z and 6% \
at (1/2,1/2,1/4) (M-A at xi 0.25) below the X-ray energies at 20K. LDA \
was chosen over PBEsol by this soft mode (PBEsol 2.8 meV), and the \
agreement there is partly by chance: the DFPT at that wave vector gives 7.8 \
meV (the interpolation lifts it by 0.8 meV), 6.8 meV with a denser \
k-grid, and the relaxed LDA cell is 2.7% smaller than the measured one. These \
modes are anharmonic and stiffen with temperature, which a harmonic \
calculation cannot follow. At the zone centre (start of the path) the \
Raman-active modes are within 6% (B1g, Eg, A1g, B2g at 16.6, 57.6, 75.9 \
and 101.6 meV against 17.7, 55.4, 75.9 and 102.4), while the polar modes \
A2u (TO) and Eu (TO) are 25 and 30% low (16.0 and 16.5 meV against 21.4 \
and 23.4) and B1u 12% low (12.3 against 14.0). Sound velocities from the \
elastic constants (short lines): those of {fn} are 1 to 8% faster, except \
two transverse modes polarised in the plane, 15% (along [100]) and 29% \
(along [110]) faster. xi is along the reciprocal vectors of the tetragonal \
cell, from Gamma (from M along M-A)."

[[plot.data]]
literature = "traylor1971_tio2"

[[plot.data]]
literature = "wehinger2016_tio2"
extra_temperatures = [100]

[[plot.data]]
literature = "porto1967_tio2"

[[plot.data]]
literature = "wachtman1962_tio2"

[[plot.data]]
literature = "ncrystal_dataprep_dfpt_tio2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap: the largest second difference along a \
branch is 0.31 meV, and the curves were checked by eye."
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp{mpid}_tio2_ta_scaled"
line = true
line_reason = "The branches of togo_phonondb_mp{mpid}_tio2 with the map \
of energies, whose kinks give second differences along a branch of up to \
0.9 meV (2.0 meV along M-A, at the dip), and the curves were checked by \
eye."
vdos_of_datafile = "{fn.replace( '.ncmat', '_tascaled.ncmat' )}"

[[plot.data]]
literature = "togo_phonondb_mp{mpid}_tio2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap: the largest second difference along a \
branch is 0.45 meV, except 1.5 meV along M-A, where the lowest branch dips \
to imaginary energies near xi 0.3, and the curves were checked by eye."
vdos_of_datafile = "{fn.replace( '.ncmat', '_unscaled.ncmat' )}"
extra = true
"""

def plot_ins( plt ):
    # Neutron-weighted DOS of the curves against those measured at 300K by
    # Lan et al. 2015 (digitised), all with area 1 in the range shown.
    # Calculated ones broadened by an assumed resolution (2.5 meV FWHM at
    # Ei=75meV, 1.0 meV at Ei=30meV).
    E1, ph = read_curves( 'phonondb' )
    Em, mp = read_curves( 'mp' )
    inp, out = matutils.subdir( 'input' ), matutils.subdir( 'output' )
    cs = ( ( OLD, { e : compare.full_vdos( inp / fn, e ) for e in elements } ),
           ( NEW, { e : compare.full_vdos( out / fn, e ) for e in elements } ),
           ( SCALED, { e : compare.full_vdos(
               out / fn.replace( '.ncmat', '_tascaled.ncmat' ), e )
                       for e in elements } ),
           ( ALT1, { e : ( E1, ph[e] ) for e in elements } ),
           ( ALT2, { e : ( Em, mp[e] ) for e in elements } ),
           *( ( lb, { e : ( E, g[e] ) for e in elements } ) for lb, ( E, g )
              in ( ( MD, read_curves( 'mlip_tdep300K' ) ),
                   ( MDV, read_curves( 'mlip_md300K' ) ) ) ) )
    sts = compare.styles( [ lb for lb, _ in cs ] )
    Eg = np.arange( 0.0, 70.0, 0.05 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 7.0 ),
                             layout = 'constrained' )
    def area1( en, y, hi ):
        s = en <= hi
        return y / np.trapezoid( y[s], en[s] )
    def first_peak( en, y ):
        # Energy of the maximum between 6 and 20 meV (the TA band).
        s = ( en >= 6.0 ) & ( en <= 20.0 )
        return en[s][np.argmax( y[s] )]
    for ax, f, hi, fwhm, what in (
            ( axs[0], 'lan2015_fig2a_300K.txt', 65.0, 2.5, 'Ei=75meV' ),
            ( axs[1], 'lan2015_fig3a_300K.txt', 26.0, 1.0, 'Ei=30meV' ) ):
        Ed, yd = np.loadtxt( inp / f ).T
        yd = area1( Ed, yd, hi )
        s = Ed <= hi
        print( f'Neutron-weighted DOS, {what} (0-{hi:g} meV): measured first '
               f'peak at {first_peak( Ed, yd ):.1f} meV' )
        for ( lbl, c ), st in zip( cs, sts, strict = True ):
            y = area1( Eg, compare.neutron_weighted(
                c, produce.fractions, Eg, fwhm ), hi )
            ax.plot( Eg, y, label = lbl, **st )
            dif = np.trapezoid( np.abs( np.interp( Ed[s], Eg, y ) - yd[s] ),
                                Ed[s] )
            print( f'  {lbl}: first peak {first_peak( Eg, y ):.1f} meV, area '
                   f'of |difference| {dif:.2f}' )
        if hi > 30:
            Ea, ya = np.loadtxt( inp / 'lan2015_fig2b_300K_aimd.txt' ).T
            ax.plot( Ea, area1( Ea, ya, hi ), ':', color = 'C5', lw = 1,
                     label = compare.candidate(
                         'Lan 2015, AIMD (LDA) at 300K' ) )
        ax.plot( Ed, yd, 'k', lw = 1.6, label = compare.measured(
            f'Lan 2015, 300K, {what} (digitised)' ) )
        ax.set_xlim( 0, hi )
        ax.set_ylim( 0, 1.25 * max( ln.get_ydata()[ln.get_xdata() <= hi]
                                    .max() for ln in ax.get_lines() ) )
        ax.set_ylabel( 'Neutron-weighted DOS' )
        ax.set_title( f'Calculated curves broadened by {fwhm} meV FWHM',
                      loc = 'left', fontsize = 9 )
        ax.legend( frameon = False, fontsize = 6.5 )
    axs[1].set_xlabel( 'Energy [meV]' )
    plots.save( fig, 'ins.svg' )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo()
    plot_cp( plt )
    print_shomate()
    plot_msd( plt )
    plot_dispersion( plt )
    plot_ins( plt )
    plot_mlip( plt )
    plot_xs( plt )
    bragg_check()
    print_uij()
    print_velocities()
    summary()
    datalib()

if __name__ == '__main__':
    main()
