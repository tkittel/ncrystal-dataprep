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


# The phonons of the machine-learned potentials (output/mlip_*/phonons.json)
# against measurements: msd per element and uij shapes per site against
# four refinements at room temperature, and zone-centre modes against the
# TO modes measured by Stanislavchuk et al. 2017. Prints tables and
# writes output/candidates.json, and plots for the README.

import json

import numpy as np
from measured import anisotropy, element_ueq, to_modes, to_modes_dft, uij_sets

from ncdataprep import compare, matutils, plots

AXIS = { 'a' : ( 0, 'B3u' ), 'b' : ( 1, 'B2u' ), 'c' : ( 2, 'B1u' ) }
names = { 'mace-mp-0' : 'MACE-MP-0', 'mace-mpa-0' : 'MACE-MPA-0',
          'mace-omat-0' : 'MACE-OMAT-0', 'chgnet' : 'CHGNet 0.3.0',
          'sevennet-0' : 'SevenNet-0',
          'sevennet-ompa' : 'SevenNet-MF-ompa (MPA head)',
          'sevennet-omat' : 'SevenNet-MF-ompa (OMat24 head)',
          'mattersim-5m' : 'MatterSim v1 5M' }

def models():
    out = {}
    for d in sorted( matutils.subdir( 'output' ).glob( 'mlip_*' ) ):
        f = d / 'phonons.json'
        if d.name.endswith( 'x3' ):
            continue  # supercell convergence checks: see convergence()
        if f.exists():
            r = json.loads( ( d / 'result.json' ).read_text() )
            r.update( json.loads( f.read_text() ) )
            out[d.name.removeprefix( 'mlip_' )] = r
    return out

def calc_axis_modes( r, axis ):
    # Zone-centre modes of the irrep polarised along axis, acoustic left out.
    _, irrep = AXIS[axis]
    return sorted( m['cm1'] for m in r['gamma_modes']
                   if m['irrep'] == irrep and m['cm1'] > 5 )

def check_axes( r ):
    # The dipole of formal charges of every B3u, B2u, B1u mode is along a,
    # b, c, and Raman modes have none.
    bad = 0
    for m in r['gamma_modes']:
        if m['cm1'] < 5:
            continue
        want = next( ( v[0] for v in AXIS.values() if v[1] == m['irrep'] ),
                     None )
        bad += m['axis'] != want
    return bad

def to_compare( r, ref = to_modes ):
    # Measured mode n of an axis against the n-th calculated mode of its
    # irrep (the assignment of Stanislavchuk et al., Table I), or
    # against their hybrid DFT (ref = to_modes_dft).
    rows = []
    for ax, ms in ref().items():
        c = calc_axis_modes( r, ax ) if 'gamma_modes' in r else r[ax]
        for n, w in ms:
            if n is not None:
                rows.append( ( ax, n, w, c[n - 1] ) )
    return rows

def stats( rows, wmax = None ):
    d = np.array( [ c / w - 1 for _, _, w, c in rows
                    if wmax is None or w < wmax ] )
    return { 'n' : len( d ), 'mean' : float( d.mean() ),
             'abs' : float( np.abs( d ).mean() ),
             'rms' : float( np.sqrt( ( d**2 ).mean() ) ) }

def shape_diff( uc, um ):
    # rms difference of uij normalised by their Ueq (shape only).
    a = np.asarray( uc ) / ( sum( uc[:3] ) / 3 )
    b = np.asarray( um ) / ( sum( um[:3] ) / 3 )
    return float( np.sqrt( ( ( a - b )**2 ).mean() ) )

def thermo( d ):
    # Cv and S per formula unit (7 atoms) from the element curves.
    data = np.loadtxt( d / 'vdos.txt' )
    keys = ( d / 'vdos.txt' ).read_text().splitlines()[2].split()[3:]
    E = data[:, 0]
    frac = { 'Li' : 1, 'Fe' : 1, 'P' : 1, 'O' : 4 }
    out = {}
    for t in ( 20, 50, 100, 200, 298.15 ):
        cv = sum( n * compare.cv( E, data[:, keys.index( e ) + 1], t )
                  for e, n in frac.items() )
        s = sum( n * compare.entropy( E, data[:, keys.index( e ) + 1], t )
                 for e, n in frac.items() )
        out[str( t )] = { 'cv' : float( cv ), 's' : float( s ) }
    return out

def ea( r, e ):
    return r['elements'][e]['mean_energy']

def convergence():
    # The 2x3x3 supercell of MACE-OMAT-0 against the 1x2x2 one.
    out = matutils.subdir( 'output' )
    a, b = ( json.loads( ( out / f'mlip_{m}' / 'phonons.json' ).read_text() )
             for m in ( 'mace-omat-0', 'mace-omat-0_2x3x3' ) )
    print( 'MACE-OMAT-0, 2x3x3 against 1x2x2 supercell: msd 293K ' + ', '.join(
        f'{e} {b["elements"][e]["msd"] / a["elements"][e]["msd"] - 1:+.2%}'
        for e in a['elements'] ) + ', mean energies ' + ', '.join(
        f'{e} {1e3 * ( ea( b, e ) - ea( a, e ) ):+.3f} meV'
        for e in a['elements'] )
           + ', Gamma modes max |difference| ' + str( round( max(
               abs( x['cm1'] - y['cm1'] ) for x, y in zip(
                   a['gamma_modes'], b['gamma_modes'], strict = True ) ),
               3 ) ) + ' cm-1' )
    print( '  2x3x3 msd 293K: ' + ', '.join(
        f'{e} {v["msd"]:.5f}' for e, v in b['elements'].items() ) )

def main():
    convergence()
    ms = models()
    meas = uij_sets()
    mel = { lbl : element_ueq( s ) for lbl, _, _, s in meas }
    ref = { e : 0.5 * ( mel[meas[0][0]][e] + mel[meas[1][0]][e] )
            for e in ( 'Li', 'Fe', 'P', 'O' ) }
    print( 'Measured Ueq per element [Aa^2]:' )
    for lbl, t, probe, _ in meas:
        print( f'  {lbl} ({probe}, {t}K): ' + ', '.join(
            f'{e} {v:.5f}' for e, v in mel[lbl].items() ) )
    print( '  mean of the two neutron sets: ' + ', '.join(
        f'{e} {v:.5f}' for e, v in ref.items() ) )
    dft = { ax : [ w for _, w in v ] for ax, v in to_modes_dft().items() }
    st = stats( to_compare( dft ) )
    lo = stats( to_compare( dft ), 300 )
    print( f'Hybrid DFT of Stanislavchuk et al. against measured: mean '
           f'{st["mean"]:+.1%}, abs {st["abs"]:.1%}; below 300 cm-1 mean '
           f'{lo["mean"]:+.1%}, abs {lo["abs"]:.1%}' )
    summary = {}
    for m, r in ms.items():
        rows = to_compare( r )
        sd = stats( to_compare( r, to_modes_dft ) )
        st, lo = stats( rows ), stats( rows, 300 )
        el = r['elements']
        msd = { e : el[e]['msd'] for e in ( 'Li', 'Fe', 'P', 'O' ) }
        dev = { e : msd[e] / ref[e] - 1 for e in msd }
        shp = { site : [ shape_diff( r['sites'][site]['uij'], s[site] )
                         for _, _, _, s in meas[:3] ]
                for site in r['sites'] }
        summary[m] = {
            'stress_GPa' : r['stress_GPa'][:3],
            'imaginary' : r['n_imaginary'],
            'axis_mismatches' : check_axes( r ),
            'to_all' : st, 'to_below_300' : lo, 'vs_hybrid_dft' : sd,
            'msd_293' : msd, 'msd_vs_neutron' : dev,
            'mean_energy_meV' : { e : 1e3 * el[e]['mean_energy']
                                  for e in el },
            'anisotropy' : { site : anisotropy( r['sites'][site]['uij'] )
                             for site in r['sites'] },
            'shape_rms' : shp,
            'thermo_per_fu' : thermo( matutils.subdir( 'output' )
                                      / f'mlip_{m}' ),
            'to_rows' : rows }
        print( f'{names.get( m, m )}: stress {r["stress_GPa"][:3]} GPa, '
               f'{r["n_imaginary"]} imaginary, axis check '
               f'{check_axes( r )} mismatches' )
        print( f'  TO modes ({st["n"]}): mean {st["mean"]:+.1%}, mean abs '
               f'{st["abs"]:.1%}, rms {st["rms"]:.1%}; below 300 cm-1 '
               f'({lo["n"]}): mean {lo["mean"]:+.1%}, abs {lo["abs"]:.1%}; '
               f'against hybrid DFT ({sd["n"]}) mean {sd["mean"]:+.1%}, abs '
               f'{sd["abs"]:.1%}' )
        print( '  msd 293K / neutron mean - 1: ' + ', '.join(
            f'{e} {v:+.1%}' for e, v in dev.items() ) )
        print( '  S(298.15K) per f.u. '
               f'{summary[m]["thermo_per_fu"]["298.15"]["s"]:.1f} J/(K mol)'
               ', Cv(100K) '
               f'{summary[m]["thermo_per_fu"]["100"]["cv"]:.1f}' )
    print( 'Anisotropy per site (measured: COD 4001849, Toft-Petersen, COD '
           '4001847):' )
    for site in meas[0][3]:
        print( f'  {site}: measured ' + ' '.join(
            f'{anisotropy( s[site] ):.2f}' for _, _, _, s in meas[:3] )
            + ' | ' + ' '.join(
                f'{m} {summary[m]["anisotropy"][site]:.2f}' for m in ms ) )
    print( 'Ueq per site [Aa^2] (measured: COD 4001849, Toft-Petersen, COD '
           '4001847, COD 2018541 | models):' )
    for site in meas[0][3]:
        print( f'  {site}: ' + ' '.join(
            f'{sum( s[site][:3] ) / 3:.5f}' for _, _, _, s in meas )
            + ' | ' + ' '.join(
                f'{m} {sum( ms[m]["sites"][site]["uij"][:3] ) / 3:.5f}'
                for m in ms ) )
    ( matutils.subdir( 'output' ) / 'candidates.json' ).write_text(
        json.dumps( { 'measured_ueq' : mel, 'neutron_mean' : ref,
                      'models' : summary }, indent = 1 ) + '\n' )
    plot_to( ms, summary )
    plot_msd( ms, summary, meas, mel )
    plot_vdos( ms )

def plot_to( ms, summary ):
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 8.0, 4.0 ), layout = 'constrained' )
    for i, m in enumerate( ms ):
        rows = summary[m]['to_rows']
        w = np.array( [ x[2] for x in rows ] )
        c = np.array( [ x[3] for x in rows ] )
        st = summary[m]['to_all']
        ax.plot( w, 100 * ( c / w - 1 ), 'o', ms = 3, color = f'C{i}',
                 label = f'{names.get( m, m )} (mean {st["mean"]:+.1%}, '
                 f'abs {st["abs"]:.1%})' )
    ax.axhline( 0, color = 'k', lw = 0.5 )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Measured TO mode, Stanislavchuk et al. 2017 '
                   '[cm-1]' )
    ax.set_ylabel( 'Calculated / measured - 1 [%]' )
    ax.set_title( 'LiFePO4: zone-centre IR modes (B1u, B2u, B3u) at 300K' )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left',
               bbox_to_anchor = ( 1.0, 1.0 ) )
    plots.save( fig, 'to_modes.svg' )

def plot_msd( ms, summary, meas, mel ):
    plt = plots.plt()
    els = ( 'Li', 'Fe', 'P', 'O' )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    x = np.arange( len( els ) )
    for j, ( lbl, t, probe, _ ) in enumerate( meas ):
        ax.plot( x + 0.06 * ( j - 1.5 ), [ mel[lbl][e] for e in els ],
                 'kosd^'[j % 5], mfc = 'none', ms = 6,
                 label = compare.measured( f'{lbl}, {probe}, {t}K' ) )
    for i, m in enumerate( ms ):
        ax.plot( x + 0.3, [ summary[m]['msd_293'][e] for e in els ], '_',
                 ms = 14, mew = 2, color = f'C{i}',
                 label = f'{names.get( m, m )}, 293K' )
    ax.set_xticks( x, els )
    ax.set_ylabel( 'msd (Ueq) [Aa^2]' )
    ax.set_ylim( 0, None )
    ax.set_title( 'LiFePO4: msd per element at room temperature' )
    ax.legend( frameon = False, fontsize = 6, ncol = 2 )
    plots.save( fig, 'msd_models.svg' )

def plot_vdos( ms ):
    plt = plots.plt()
    els = ( 'Li', 'Fe', 'P', 'O' )
    fig, axs = plt.subplots( 4, 1, figsize = ( 6.4, 8.0 ), sharex = True,
                             layout = 'constrained' )
    for i, m in enumerate( ms ):
        d = matutils.subdir( 'output' ) / f'mlip_{m}' / 'vdos.txt'
        keys = d.read_text().splitlines()[2].split()[3:]
        data = np.loadtxt( d )
        for ax, e in zip( axs, els, strict = True ):
            ax.plot( 1e3 * data[:, 0], data[:, keys.index( e ) + 1] / 1e3,
                     lw = 0.8, color = f'C{i}', label = names.get( m, m ) )
    for ax, e in zip( axs, els, strict = True ):
        ax.set_title( e, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 150 )
    plots.save( fig, 'vdos_models.svg' )

if __name__ == '__main__':
    main()
