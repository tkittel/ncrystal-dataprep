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
# against measurements: zone-centre modes (Raman, infrared, neutron, as
# tabulated by Bohnen et al. 2003) assigned by the character of the
# eigenvectors, msd per site and direction against Schweiss et al. 1994 at
# 296, 90 and 45K, and the harmonic heat capacity against Robie and
# Hemingway 1994. Prints tables, writes output/candidates.json and plots for
# the README.

import itertools
import json

import numpy as np
from measured import (
    ELEMENTS,
    SCHWEISS_T,
    bohnen_character,
    element_ueq,
    odd,
    raman,
    robie,
    schweiss,
    schweiss_esd,
)

from ncdataprep import compare, matutils, plots

names = { 'mace-mp-0' : 'MACE-MP-0', 'mace-mpa-0' : 'MACE-MPA-0',
          'mace-omat-0' : 'MACE-OMAT-0', 'chgnet' : 'CHGNet 0.3.0',
          'sevennet-0' : 'SevenNet-0',
          'sevennet-ompa' : 'SevenNet-MF-ompa (MPA head)',
          'sevennet-omat' : 'SevenNet-MF-ompa (OMat24 head)',
          'mattersim-5m' : 'MatterSim v1 5M' }
MEV2CM = 8.065544
# Direction (0, 1, 2 for a, b, c) of the displacements of each irrep of Pmmm
# (D2h: B3u like x, B2u like y, B1u like z).
DIRECTION = { 'Ag' : 2, 'B1u' : 2, 'B2g' : 0, 'B3u' : 0, 'B3g' : 1,
              'B2u' : 1 }
# Irreps of the tables of Bohnen et al. 2003 in that D2h convention.
# Their Table III names the modes polarised along b B3u and those along a
# B2u (the opposite): see check_convention().
RAMAN_IRREP = { 'A1g' : 'Ag', 'B2g' : 'B2g', 'B3g' : 'B3g' }
ODD_IRREP = { 'B1u' : 'B1u', 'B2u' : 'B3u', 'B3u' : 'B2u' }
# Sommerfeld coefficient (J/(K^2 mol)), estimated by Junod et al. 1987 from
# the jump at Tc: 9 to 10 mJ/(K^2 mol Cu).
GAMMA = 0.027, 0.030

def models():
    out = {}
    for d in sorted( matutils.subdir( 'output' ).glob( 'mlip_*' ) ):
        f = d / 'phonons.json'
        if d.name.endswith( 'x2' ):
            continue  # supercell convergence check: see convergence()
        if f.exists():
            r = json.loads( ( d / 'result.json' ).read_text() )
            r.update( json.loads( f.read_text() ) )
            out[d.name.removeprefix( 'mlip_' )] = r
    return out

def score( mode, sites, phase, d ):
    # Share of the named sites in the eigenvector along direction d (zero if
    # the phase of O2 and O3 along c does not match).
    if phase and mode['o23_phase'] != phase:
        return 0.0
    return sum( mode['weights'][s][d] for s in sites )

def assign( rows, modes, irrep ):
    # The calculated modes of an irrep assigned to the rows of a table of
    # Bohnen et al. 2003 (label of the character), maximising the summed
    # share of the named sites. Returns ([mode of each row], summed share).
    cand = [ m for m in modes if m['irrep'] == irrep and abs( m['cm1'] ) > 5 ]
    d = DIRECTION[irrep]
    ch = [ bohnen_character( r['label'] ) for r in rows ]
    best = ( -1.0, None )
    for perm in itertools.permutations( range( len( cand ) ), len( rows ) ):
        s = sum( score( cand[j], *ch[i], d ) for i, j in enumerate( perm ) )
        if s > best[0]:
            best = ( s, perm )
    return [ cand[j] for j in best[1] ], best[0]

def zone_centre( modes, odd_irrep = ODD_IRREP ):
    # Rows of Tables II and III of Bohnen et al. 2003 with the assigned
    # calculated modes: (kind, irrep (D2h convention), label, measured meV,
    # calculated meV, DFT meV of the publication), and the summed shares.
    out, total = [], 0.0
    for tab, conv, kinds in ( ( raman(), RAMAN_IRREP, ( 'raman', ) ),
                              ( odd(), odd_irrep, ( 'neutron', 'ir' ) ) ):
        for irb, irrep in conv.items():
            rows = [ r for r in tab if r['irrep'] == irb ]
            ms, s = assign( rows, modes, irrep )
            total += s
            out.extend( { 'kind' : k, 'irrep' : irrep, 'label' : r['label'],
                          'measured' : r[k][0] if r[k] else None,
                          'calc' : m['cm1'] / MEV2CM, 'dft' : r['dft'] }
                        for r, m in zip( rows, ms, strict = True )
                        for k in kinds )
    return out, total

def check_convention( modes ):
    # Mean absolute difference of the assigned calculated odd modes from the
    # DFT of Bohnen et al. 2003, with the irreps of Table III read in the
    # D2h convention as printed, and swapped (as used). The characters alone
    # do not tell: B2u and B3u have the same seven labels.
    as_printed = { 'B1u' : 'B1u', 'B2u' : 'B2u', 'B3u' : 'B3u' }
    def dev( conv ):
        rows = [ r for r in zone_centre( modes, conv )[0]
                 if r['kind'] == 'neutron' and r['irrep'] != 'B1u' ]
        return float( np.mean( [ abs( r['calc'] / r['dft'] - 1 )
                                 for r in rows ] ) )
    return dev( as_printed ), dev( ODD_IRREP )

def stats( rows, kinds, key = 'calc' ):
    d = np.array( [ r[key] / r['measured'] - 1 for r in rows
                    if r['kind'] in kinds and r['measured'] ] )
    return { 'n' : len( d ), 'mean' : float( d.mean() ),
             'abs' : float( np.abs( d ).mean() ),
             'max' : float( np.abs( d ).max() ) }

def site_compare( r, t ):
    # Calculated against measured msd of Schweiss et al. 1994 at t:
    # {site: {'ab' or 'a','b','c': (calc, measured, esd)}}. For the sites
    # with U11 = U22 tied in the refinement (twinning) the mean of a and b;
    # for the plane O2 and O3 (tied to each other) the mean of the two
    # along and perpendicular to the Cu-O bond.
    m, e = schweiss()[t], schweiss_esd()[t]
    c = { s : v['uii_T'][f'{t:g}'] for s, v in r['sites'].items() }
    out = {}
    for s in ( 'Y', 'Ba', 'Cu1', 'Cu2', 'O4' ):
        out[s] = { 'ab' : ( 0.5 * ( c[s][0] + c[s][1] ), m[s][0], e[s][0] ),
                   'c' : ( c[s][2], m[s][2], e[s][2] ) }
    out['O2/O3'] = {
        'par' : ( 0.5 * ( c['O2'][0] + c['O3'][1] ), m['O2'][0], e['O2'][0] ),
        'perp' : ( 0.5 * ( c['O2'][1] + c['O3'][0] ), m['O2'][1],
                   e['O2'][1] ),
        'c' : ( 0.5 * ( c['O2'][2] + c['O3'][2] ), m['O2'][2], e['O2'][2] ) }
    out['O1'] = { k : ( c['O1'][i], m['O1'][i], e['O1'][i] )
                  for i, k in enumerate( 'abc' ) }
    return out

def calc_element_ueq( r, t ):
    return element_ueq( { s : v['uii_T'][f'{t:g}']
                          for s, v in r['sites'].items() } )

def thermo( d, oxygen = 6.9 ):
    # Cv per formula unit YBa2Cu3O<oxygen> from the element curves.
    data = np.loadtxt( d / 'vdos.txt' )
    keys = ( d / 'vdos.txt' ).read_text().splitlines()[2].split()[3:]
    E = data[:, 0]
    frac = { 'Y' : 1, 'Ba' : 2, 'Cu' : 3, 'O' : oxygen }
    def cv( T ):
        return np.array( [ sum( n * compare.cv( E, data[:, keys.index( e )
                                                         + 1], t )
                                for e, n in frac.items() ) for t in T ] )
    return cv

def cp_compare( cvf, lo, hi ):
    # Mean of Cv / (Cp - gamma T) - 1 over the points of Robie and Hemingway
    # 1994 from lo to hi, for both ends of the range of gamma, and without.
    ts, cp = robie()
    m = ( ts >= lo ) & ( ts <= hi )
    cv = cvf( ts[m] )
    return { 'no_gamma' : float( ( cv / cp[m] - 1 ).mean() ),
             **{ f'gamma_{g}' : float( ( cv / ( cp[m] - g * ts[m] ) - 1 )
                                       .mean() ) for g in GAMMA } }

def convergence():
    # The 4x4x2 supercell of MACE-OMAT-0 against the 4x4x1 one.
    out = matutils.subdir( 'output' )
    a, b = ( json.loads( ( out / f'mlip_{m}' / 'phonons.json' ).read_text() )
             for m in ( 'mace-omat-0', 'mace-omat-0_4x4x2' ) )
    print( 'MACE-OMAT-0, 4x4x2 against 4x4x1 supercell: msd 293K ' + ', '.join(
        f'{e} {b["elements"][e]["msd"] / a["elements"][e]["msd"] - 1:+.2%}'
        for e in a['elements'] ) + ', mean energies ' + ', '.join(
        f'{e} {1e3 * ( b["elements"][e]["mean_energy"] - a["elements"][e]["mean_energy"] ):+.3f} meV'  # noqa: E501
        for e in a['elements'] )
           + ', Gamma modes max |difference| ' + str( round( max(
               abs( x['cm1'] - y['cm1'] ) for x, y in zip(
                   a['gamma_modes'], b['gamma_modes'], strict = True ) ),
               3 ) ) + ' cm-1' )

def static_excess( r ):
    # Measured minus calculated msd (Aa^2) of Schweiss et al. 1994 at each
    # temperature, per site and direction.
    return { t : { s : { k : v[1] - v[0] for k, v in d.items() }
                   for s, d in site_compare( r, t ).items() }
             for t in SCHWEISS_T }

def main():
    convergence()
    ms = models()
    summary = {}
    meas_el = { t : element_ueq( schweiss()[t] ) for t in SCHWEISS_T }
    for m, r in ms.items():
        conv = check_convention( r['gamma_modes'] )
        rows, _ = zone_centre( r['gamma_modes'] )
        st = { k : stats( rows, ks ) for k, ks in (
            ( 'raman', ( 'raman', ) ), ( 'neutron', ( 'neutron', ) ),
            ( 'ir', ( 'ir', ) ), ( 'odd', ( 'neutron', 'ir' ) ),
            ( 'all', ( 'raman', 'neutron', 'ir' ) ) ) }
        vs_dft = { 'raman' : stats( [ { **x, 'measured' : x['dft'] }
                                      for x in rows ], ( 'raman', ) ),
                   'odd' : stats( [ { **x, 'measured' : x['dft'] }
                                    for x in rows if x['kind'] == 'neutron' ],
                                  ( 'neutron', ) ) }
        sites = { t : site_compare( r, t ) for t in SCHWEISS_T }
        el = { t : calc_element_ueq( r, t ) for t in SCHWEISS_T }
        cvf = thermo( matutils.subdir( 'output' ) / f'mlip_{m}' )
        summary[m] = {
            'stress_GPa' : r['stress_GPa'][:3],
            'imaginary' : r['n_imaginary'],
            'convention_vs_dft' : conv,
            'modes' : st, 'vs_bohnen_dft' : vs_dft, 'mode_rows' : rows,
            'msd_293' : { e : r['elements'][e]['msd'] for e in ELEMENTS },
            'element_ueq' : { str( t ) : el[t] for t in SCHWEISS_T },
            'element_vs_schweiss' : { str( t ) : {
                e : el[t][e] / meas_el[t][e] - 1 for e in ELEMENTS }
                                      for t in SCHWEISS_T },
            'sites' : { str( t ) : sites[t] for t in SCHWEISS_T },
            'site_msd_296' : { s : sum( v['uii_T']['296'] ) / 3
                               for s, v in r['sites'].items() },
            'cp' : { f'{lo}-{hi}' : cp_compare( cvf, lo, hi )
                     for lo, hi in ( ( 100, 300 ), ( 70, 330 ),
                                     ( 20, 50 ), ( 100, 200 ),
                                     ( 200, 330 ) ) },
            'cv_per_fu_O7' : { str( t ) : float( thermo(
                matutils.subdir( 'output' ) / f'mlip_{m}', 7 )( [ t ] )[0] )
                               for t in ( 50, 100, 200, 300 ) } }
        print( f'{names.get( m, m )}: stress {r["stress_GPa"][:3]} GPa, '
               f'{r["n_imaginary"]} imaginary; B2u and B3u modes against the '
               f'DFT of Bohnen et al., mean abs. difference {conv[0]:.1%} '
               f'(Table III as printed), {conv[1]:.1%} (swapped)' )
        print( '  modes: ' + '; '.join(
            f'{k} ({v["n"]}) mean {v["mean"]:+.1%} abs {v["abs"]:.1%}'
            for k, v in st.items() ) )
        print( '  against the DFT of Bohnen et al.: Raman mean '
               f'{vs_dft["raman"]["mean"]:+.1%} abs '
               f'{vs_dft["raman"]["abs"]:.1%}'
               f', odd mean {vs_dft["odd"]["mean"]:+.1%} abs '
               f'{vs_dft["odd"]["abs"]:.1%}' )
        for t in SCHWEISS_T:
            print( f'  {t}K element Ueq / Schweiss - 1: ' + ', '.join(
                f'{e} {summary[m]["element_vs_schweiss"][str( t )][e]:+.0%}'
                for e in ELEMENTS ) )
            print( f'  {t}K sites calc/measured - 1: ' + '; '.join(
                f'{s} ' + ' '.join( f'{k} {v[0] / v[1] - 1:+.0%}'
                                    for k, v in d.items() )
                for s, d in sites[t].items() ) )
        print( '  Cv/(Cp - gamma T) - 1 (O6.9): ' + '; '.join(
            f'{k}K ' + ' '.join( f'{x:+.1%}' for x in v.values() )
            for k, v in summary[m]['cp'].items() ) )
    dft = bohnen_dft( True )
    ( matutils.subdir( 'output' ) / 'candidates.json' ).write_text(
        json.dumps( { 'measured_element_ueq' : { str( t ) : v for t, v in
                                                 meas_el.items() },
                      'static_excess_mace-omat-0' : {
                          str( t ) : v for t, v in static_excess(
                              ms['mace-omat-0'] ).items() },
                      'models' : summary }, indent = 1 ) + '\n' )
    plot_modes( ms, summary, dft )
    plot_sites( ms, summary )
    plot_vdos( ms )

def bohnen_dft( show = False ):
    # The DFT of Bohnen et al. 2003 against the measured modes.
    rows = [ { 'kind' : 'raman', 'measured' : r['raman'][0], 'calc' : r['dft'] }
             for r in raman() ] + [
                 { 'kind' : k, 'measured' : r[k][0], 'calc' : r['dft'] }
                 for r in odd() for k in ( 'neutron', 'ir' ) if r[k] ]
    for k, ks in ( ( 'raman', ( 'raman', ) ), ( 'neutron', ( 'neutron', ) ),
                   ( 'ir', ( 'ir', ) ), ( 'odd', ( 'neutron', 'ir' ) ),
                   ( 'all', ( 'raman', 'neutron', 'ir' ) ) ):
        s = stats( rows, ks )
        if not show:
            continue
        print( f'DFT of Bohnen et al. 2003, {k} ({s["n"]}): mean '
               f'{s["mean"]:+.1%}, abs {s["abs"]:.1%}, max {s["max"]:.1%}' )
    return rows

def plot_modes( ms, summary, rows ):
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 2, figsize = ( 9.0, 4.0 ), sharey = True,
                             layout = 'constrained' )
    for ax, kinds, title in ( ( axs[0], ( 'raman', ), 'Raman (Ag, B2g, B3g)' ),
                              ( axs[1], ( 'neutron', 'ir' ),
                                'odd (B1u, B2u, B3u): neutron o, IR x' ) ):
        for i, m in enumerate( ms ):
            rows = [ x for x in summary[m]['mode_rows']
                     if x['kind'] in kinds and x['measured'] ]
            st = stats( rows, kinds )
            for k, mk in ( ( 'raman', 'o' ), ( 'neutron', 'o' ),
                           ( 'ir', 'x' ) ):
                rr = [ x for x in rows if x['kind'] == k ]
                if not rr:
                    continue
                w = np.array( [ x['measured'] for x in rr ] )
                c = np.array( [ x['calc'] for x in rr ] )
                ax.plot( w, 100 * ( c / w - 1 ), mk, ms = 3, mfc = 'none',
                         color = f'C{i}', label = (
                             f'{names.get( m, m )} ({st["mean"]:+.1%}, abs '
                             f'{st["abs"]:.1%})' ) if k != 'ir' else None )
        rr = [ x for x in rows if x['kind'] in kinds ]
        st = stats( rows, kinds )
        ax.plot( [ x['measured'] for x in rr ],
                 [ 100 * ( x['calc'] / x['measured'] - 1 ) for x in rr ],
                 'k+', ms = 5, label = f'DFT of Bohnen et al. 2003 '
                 f'({st["mean"]:+.1%}, abs {st["abs"]:.1%})' )
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.set_title( title, fontsize = 8 )
        ax.set_xlabel( 'Measured, as tabulated by Bohnen et al. 2003 [meV]' )
        ax.legend( frameon = False, fontsize = 6 )
    axs[0].set_ylabel( 'Calculated / measured - 1 [%]' )
    axs[0].set_ylim( -40, 45 )
    fig.suptitle( 'YBa2Cu3O7: zone-centre modes, assigned by the character'
                  ' of the eigenvectors', fontsize = 9 )
    plots.save( fig, 'modes.svg' )

def plot_sites( ms, summary ):
    # msd per site and direction, calculated against Schweiss et al. 1994.
    plt = plots.plt()
    fig, axs = plt.subplots( 3, 1, figsize = ( 8.0, 7.5 ), sharex = True,
                             layout = 'constrained' )
    keys = [ ( s, k ) for s, d in summary['mace-omat-0']['sites']['296']
             .items() for k in d ]
    x = np.arange( len( keys ) )
    for ax, t in zip( axs, SCHWEISS_T, strict = True ):
        meas = [ summary['mace-omat-0']['sites'][str( t )][s][k][1:]
                 for s, k in keys ]
        ax.errorbar( x, [ v[0] for v in meas ], [ v[1] for v in meas ],
                     fmt = 'ko', mfc = 'none', ms = 5, label = compare.measured(
                         f'Schweiss et al. 1994, {t}K' ) )
        for i, m in enumerate( ms ):
            ax.plot( x + 0.15, [ summary[m]['sites'][str( t )][s][k][0]
                                 for s, k in keys ], '_', ms = 9, mew = 1.5,
                     color = f'C{i}', label = names.get( m, m ) )
        ax.set_ylabel( f'msd at {t}K [Aa^2]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6, ncol = 3 )
    axs[-1].set_xticks( x, [ f'{s} {k}' for s, k in keys ], rotation = 60,
                        fontsize = 7 )
    fig.suptitle( 'YBa2Cu3O7: msd per site and direction (ab: mean of a and'
                  ' b; par, perp: along and across the Cu-O bond)',
                  fontsize = 9 )
    plots.save( fig, 'msd_sites.svg' )

def plot_vdos( ms ):
    plt = plots.plt()
    fig, axs = plt.subplots( 4, 1, figsize = ( 6.4, 8.0 ), sharex = True,
                             layout = 'constrained' )
    for i, m in enumerate( ms ):
        d = matutils.subdir( 'output' ) / f'mlip_{m}' / 'vdos.txt'
        keys = d.read_text().splitlines()[2].split()[3:]
        data = np.loadtxt( d )
        for ax, e in zip( axs, ELEMENTS, strict = True ):
            ax.plot( 1e3 * data[:, 0], data[:, keys.index( e ) + 1] / 1e3,
                     lw = 0.8, color = f'C{i}', label = names.get( m, m ) )
    for ax, e in zip( axs, ELEMENTS, strict = True ):
        ax.set_title( e, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 90 )
    plots.save( fig, 'vdos_models.svg' )

if __name__ == '__main__':
    main()
