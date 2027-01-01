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
# curves (of the file, of phonondb with and without the non-analytic term, of
# the shell model fitted to the measured phonon frequencies), msd against
# measured Debye-Waller factors, heat capacity and entropy against NIST-JANAF
# and against the calorimetry of Berg and Morrison 1957 down to 3 K, phonon
# dispersion against the frequencies measured by Woods et al. 1963, total
# cross sections, and the cross sections of the free elements against EXFOR.
# Also the files for ncrystal-datalib: validation plots, the data they show,
# and the two candidate data files.

import csv
import functools
import json

import NCrystal as NC
import numpy as np
import shellmodel as sm
from produce import cell_phonondb, fn, fn_shellmodel, phonondb_url
from scipy.optimize import brentq

from ncdataprep import compare, matutils, phonons, plots, review

janaf_table = 'Br-015'
elements = ( 'K', 'Br' )
B2MSD = 1 / ( 8 * np.pi**2 )
CAL = 4.184 # J per thermochemical calorie
INVCM = 0.0299792458 # THz per cm^-1
TROOM = 293.0 # room temperature of the Debye-Waller factors

def table( name ):
    # Rows (dicts of text) of a csv file in input/, comments left out.
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def num( s ):
    return float( s ) if s else None

def butt_table():
    # The measured values of Table 1 of Butt et al. 1976: {reference: row},
    # B in Aa^2 (the calculated rows left out).
    return { r['reference'] : r for r in table( 'butt1976_table1.csv' )
             if not r['method'].startswith( 'calculated' ) }

def butt():
    # B (Aa^2) and its uncertainty of Butt et al. 1976 (mean of K and Br).
    r = butt_table()['present work']
    return float( r['B_K'] ), float( r['err_K'] )

def butt1993():
    return table( 'butt1993_table1_kbr.csv' )[0]

def measured_b():
    # Measured room temperature B (Aa^2) of K and Br: [(label, {element:
    # (B, err)}, tds corrected)], from Table 1 of Butt et al. 1976 (the
    # calculated rows left out) and the recommended values of Butt et al.
    # 1993.
    out = []
    for k, r in butt_table().items():
        lbl = ( f'Butt et al. 1976, {r["method"]}' if k == 'present work'
                else f'{k}, {r["method"]}' )
        # Table 1 marks no TDS correction for the present work, but its
        # structure factors are corrected for a calculated TDS (Table 2,
        # 0.4 to 4.8%, changing B by 0.08 Aa^2, p. 675).
        out.append( ( lbl, { 'K' : ( float( r['B_K'] ), num( r['err_K'] ) ),
                             'Br' : ( float( r['B_Br'] ),
                                      num( r['err_Br'] ) ) },
                      r['tds'] == '1' or k == 'present work' ) )
    b = butt1993()
    out.append( ( 'Butt et al. 1993, recommended (weighted mean)',
                  { 'K' : ( float( b['B_plus'] ), float( b['err_plus'] ) ),
                    'Br' : ( float( b['B_minus'] ),
                             float( b['err_minus'] ) ) }, False ) )
    return out

def berg():
    # Berg and Morrison 1957, Table 2: T (K), Cp and Cv (J/(K mol KBr)),
    # and whether the value is extrapolated.
    rows = table( 'berg1957_table2.csv' )
    T = np.array( [ float( r['T_K'] ) for r in rows ] )
    cp = CAL * np.array( [ float( r['Cp_cal_per_K_mol'] ) for r in rows ] )
    d = CAL * np.array( [ num( r['CpmCv_cal_per_K_mol'] ) or 0.0
                          for r in rows ] )
    ex = np.array( [ r['extrapolated'] == '1' for r in rows ] )
    return T, cp, cp - d, ex

def lowndes():
    return { int( r['T_K'] ) : r for r in table( 'lowndes1969_kbr.csv' ) }

def lowndes_modes():
    # {T: (TO, LO)} in THz from Lowndes and Martin, LO from the
    # Lyddane-Sachs-Teller relation, omega_LO = omega_TO sqrt(eps0/eps_inf).
    return { t : ( float( r['omega_TO_invcm'] ) * INVCM,
                   float( r['omega_TO_invcm'] ) * INVCM * np.sqrt(
                       float( r['eps0'] ) / float( r['eps_inf'] ) ) )
             for t, r in lowndes().items() }

def gamma_modes():
    # {key: (TO, LO)} in THz of the calculations at the zone centre (LO as
    # the limit along [001]), and the top of the curves of the file (no
    # LO-TO splitting).
    out = { k : tuple( float( x ) for x in sorted( m( np.array( [ [
        0, 0, 1e-3 ] ] ) )[0][0] )[3::2] ) for k, _, m in calcs() }
    out['file top'] = float( compare.full_vdos( stdlib(), 'K' )[0][-1]
                             / 4.135667696e-3 )
    return out

def stdlib():
    return matutils.subdir( 'results' ) / fn

def proposed():
    return matutils.subdir( 'output' ) / fn

def shell():
    return matutils.subdir( 'output' ) / fn_shellmodel

def vdos_files():
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ), stdlib() ),
             ( compare.proposed( 'phonondb mp-23251 (PBEsol, with NAC)' ),
               proposed() ),
             ( compare.candidate( 'shell model fitted to the frequencies'
                                  ' at 90 K' ), shell() ) )

def short( lbl ):
    return { 0 : 'file', 1 : 'phonondb', 2 : 'shell' }[
        [ x for x, _ in vdos_files() ].index( lbl ) ]

def plot_structures():
    inp = matutils.subdir( 'input' )
    s = review.structures( proposed(), stdlib(),
                           'KBr_sg225_PotassiumBromide.ncmat, NCrystal 4.4.6',
                           [ ( 'COD 9008650 (Wyckoff 1963, a=6.6000)',
                               inp / 'cod_9008650.cif', None ),
                             ( 'COD 1010046 (Ott 1926, a=6.585 kX)',
                               inp / 'cod_1010046.cif', None ),
                             ( 'COD 9009734 (Ahtee 1969, a=6.5847)',
                               inp / 'cod_9009734.cif', None ),
                             ( 'mp-23251 (DFT, a=6.589)',
                               inp / 'mp-23251.cif', None ) ] )
    s[0] = ( 'proposed file (a=6.6000)', *s[0][1:] )
    review.print_distances( s, [ ( 'K', 'Br', 6 ) ] )
    review.plot_structures( s, 0, 'KBr' )

def plot_vdos():
    E, nonac = review.read_curves( matutils.subdir( 'output' )
                                   / 'vdos_phonondb_nonac.txt' )
    curves = [ ( lbl, { e : compare.full_vdos( f, e ) for e in elements } )
               for lbl, f in vdos_files() ]
    curves.append( ( compare.candidate( 'phonondb mp-23251 (PBEsol, without'
                                        ' NAC, as the file)' ),
                     { e : ( E, nonac[e] ) for e in elements } ) )
    review.plot_vdos( curves, { 'K' : 0.5, 'Br' : 0.5 }, 0.024 )
    Em, gm, am = compare.mp_phonon_dos( 23251 )
    for lbl, f in vdos_files():
        tot = sum( 0.5 * np.trapezoid( x * g, x ) for x, g in (
            compare.full_vdos( f, e ) for e in elements ) )
        print( f'{lbl}: mean energy of the total VDOS {1e3 * tot:.2f} meV' )
    print( f'Materials Project mp-23251 (a={am:.4f}): mean energy of the'
           f' total phonon DOS {1e3 * np.trapezoid( Em * gm, Em ):.2f} meV,'
           f' DOS below 0: {np.trapezoid( gm[Em <= 0], Em[Em <= 0] ):.4f}' )

def low_energy():
    # Weight below 5meV, the Debye temperature of the E^2 part below the
    # grid, and mean energies, per element, of the curves (printed).
    for lbl, f in vdos_files():
        grid = { e : tuple( v[0] ) for e, v in review.old_curves( f ).items() }
        inv = 0.0
        for e in elements:
            E, g = compare.full_vdos( f, e )
            e0 = grid[e][0]
            i = np.searchsorted( E, e0 )
            inv += 0.5 * g[i] / E[i]**2 / 3
            sel = E <= 0.005
            print( f'{lbl}, {e}: weight below 5 meV '
                   f'{np.trapezoid( g[sel], E[sel] ):.3f}, mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV, grid from '
                   f'{1e3 * e0:.2f} meV' )
        print( f'{lbl}: Debye temperature of the E^2 part below the grid '
               f'(KBr) {inv**( -1 / 3 ) / compare.KB:.1f} K' )

def plot_msd():
    b, eb = butt()
    bac = butt_table()['Bacon et al. 1973']
    review.plot_msd(
        vdos_files(), elements,
        [ ( compare.measured( f'B={b}({eb*100:.0f}) Aa^2 (mean of K and Br),'
                              ' Butt et al. 1976' ), TROOM,
            dict.fromkeys( elements, b * B2MSD ) ),
          ( compare.measured( 'Bacon et al. 1973 (single crystal)' ), TROOM,
            { 'K' : float( bac['B_K'] ) * B2MSD,
              'Br' : float( bac['B_Br'] ) * B2MSD } ) ],
        [ ( 'phonopy, phonondb mp-23251 (53^3 mesh)', TROOM,
            { e : v['msd'] for e, v in review.phonopy_results(
                'elements' ).items() } ) ], tmax = 1000 )

def msd_room():
    # msd at room temperature of the candidates: {short label: {element:
    # msd}}.
    return { short( lbl ) : review.msd_at( f, TROOM )
             for lbl, f in vdos_files() }

def plot_msd_room():
    # Measured room temperature msd of K and Br, each with its uncertainty,
    # against the candidates at 293K.
    plt = plots.plt()
    meas = measured_b()
    cand = msd_room()
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.4 ), sharey = True,
                             layout = 'constrained' )
    for ax, e in zip( axs, elements, strict = True ):
        for i, ( _, v, tds ) in enumerate( meas ):
            b, eb = v[e]
            ax.errorbar( [ b * B2MSD ], [ i ], xerr = [ ( eb or 0 ) * B2MSD ],
                         fmt = 'o' if tds else 's', color = 'k',
                         mfc = 'k' if tds else 'none', ms = 4, capsize = 2 )
        for ( lbl, _ ), st in zip( vdos_files(), compare.styles(
                [ x for x, _ in vdos_files() ] ), strict = True ):
            ax.axvline( cand[short( lbl )][e], label = lbl, **st )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( f'msd at {TROOM:g} K [Aa^2]' )
    axs[0].set_yticks( range( len( meas ) ) )
    axs[0].set_yticklabels( [ x for x, _, _ in meas ], fontsize = 6 )
    axs[0].invert_yaxis()
    fig.legend( *axs[1].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'msd_room.svg' )
    for lbl, v, tds in meas:
        print( f'{lbl}{" (TDS corrected)" if tds else ""}: ' + ', '.join(
            f'{e} B={v[e][0]}({v[e][1]}) msd {v[e][0] * B2MSD:.5f}: '
            + ' '.join( f'{k} {100 * ( c[e] / ( v[e][0] * B2MSD ) - 1 ):+.1f}%'
                        for k, c in cand.items() ) for e in elements ) )

def thermo():
    return review.plot_thermo( vdos_files(), janaf_table, 2, 1000,
                               ( 100, 200, 298.15, 400, 500, 1000 ) )

def debye_cv( cvm, t ):
    # Debye temperature of the Debye model with the heat capacity cvm (J/(K
    # mol atoms)) at temperature t.
    return brentq( lambda th: compare.cv( *compare.debye_vdos( th ), t )
                   - cvm, 10, 2000 )

def berg_numbers():
    # Cv of the candidates against the Cv of Berg and Morrison (per mol of
    # atoms) at their temperatures (the extrapolated value left out):
    # T, measured Cv, {short label: Cv}.
    T, _, cv, ex = berg()
    T, cv = T[~ex], cv[~ex] / 2
    return T, cv, { short( lbl ) : compare.cv_file( f, T )
                    for lbl, f in vdos_files() }

def plot_berg():
    # Debye temperatures from Cv, of the measurements of Berg and Morrison
    # (Cp less Cp-Cv) and of the curves, and Cv of the curves against the
    # measured Cv.
    plt = plots.plt()
    T, cv, calc = berg_numbers()
    Tc = np.geomspace( 2.5, 300, 80 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vdos_files(), compare.styles(
            [ x for x, _ in vdos_files() ] ), strict = True ):
        c = compare.cv_file( f, Tc )
        axs[0].plot( Tc, [ debye_cv( x, t ) for x, t in zip(
            c, Tc, strict = True ) ], label = lbl, **st )
        axs[1].plot( T, 100 * ( calc[short( lbl )] / cv - 1 ), marker = 'o',
                     ms = 3, label = lbl, **st )
    th = [ debye_cv( x, t ) for x, t in zip( cv, T, strict = True ) ]
    axs[0].plot( T, th, 'ko', ms = 3, mfc = 'none', label = compare.measured(
        'Berg and Morrison 1957, Cv = Cp - (Cp-Cv)' ) )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    axs[1].set_ylabel( 'Cv / Cv(measured) - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 2.5, 300 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity_low.svg' )
    for t, x, d in zip( T, cv, th, strict = True ):
        print( f'T={t:g}K: Cv {x:.4g} J/(K mol atoms), Debye temperature'
               f' {d:.1f} K; Cv/Cv(measured)-1 ' + ', '.join(
                   f'{k} {100 * ( v[list( T ).index( t )] / x - 1 ):+.1f}%'
                   for k, v in calc.items() ) )

# The directions of the dispersion: name in the plots, direction of
# shellmodel.py, wave vector at xi=1 and the largest xi.
paths = { 'Gamma-X' : ( '00z', ( 0, 0, 1 ), 1.0 ),
          'Gamma-K-X' : ( 'zz0', ( 1, 1, 0 ), 1.0 ),
          'Gamma-L' : ( 'zzz', ( 1, 1, 1 ), 0.5 ) }
# Branches drawn (the transverse ones along [00z] and [zzz] are degenerate).
branch_names = { '00z' : ( 'LA', 'TA', 'LO', 'TO' ),
                 'zz0' : ( 'LA', 'TA', 'TA2', 'LO', 'TO', 'TO2' ),
                 'zzz' : ( 'LA', 'TA', 'LO', 'TO' ) }

@functools.cache
def phonondb( nac = True ):
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-23251_phonopy_params.yaml.xz' )
    if not nac:
        ph.nac_params = None
    return ph

def phonondb_modes( nac = True ):
    # Frequencies (THz) and eigenvectors of phonondb at wave vectors hs
    # (units of 2pi/a of its cubic cell).
    ph = phonondb( nac )
    def f( hs ):
        ph.run_qpoints( hs @ ph.primitive.cell.T
                        / ( 2 * ph.primitive.cell[0][1] ),
                        with_eigenvectors = True )
        return ph.qpoints.frequencies, ph.qpoints.eigenvectors
    return f

@functools.cache
def shell_model():
    return json.loads( ( matutils.subdir( 'output' )
                         / 'shellmodel_fit.json' ).read_text() )

def calcs():
    # The calculations compared with the measured frequencies: key, label,
    # modes.
    return ( ( 'phonondb', 'phonondb mp-23251 (PBEsol, with NAC)',
               phonondb_modes() ),
             ( 'nonac', 'phonondb without NAC (force constants of the file)',
               phonondb_modes( False ) ),
             ( 'shell', 'shell model fitted to the frequencies at 90 K',
               sm.model_modes( shell_model()['model'] ) ) )

def bands( fmodes ):
    # Branches (THz) along the paths at xi in steps of 0.01 (1e-3 for xi=0,
    # with the LO-TO splitting): {path: (xi, {branch: frequencies})}.
    out = {}
    for name, ( dn, h, xmax ) in paths.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        hs = np.outer( np.maximum( xi, 1e-3 ), h )
        f, v = fmodes( hs )
        lab = [ sm.label( dn, f[i], v[i] ) for i in range( len( xi ) ) ]
        out[name] = ( xi, { b : np.array( [ f[i][lab[i][b]] for i in range(
            len( xi ) ) ] ) for b in branch_names[dn] } )
    return out

def deviations():
    # Relative differences of each calculation to the measured frequencies
    # (each mode once): {key: array}, and the points.
    pts = sm.unique( sm.woods() )
    pts = [ p for p, m in zip( pts, distinct( pts ), strict = True ) if m ]
    meas = np.array( [ p['frequency'] for p in pts ] )
    return pts, { k : sm.at_points( m, pts ) / meas - 1
                  for k, _, m in calcs() }

def stats( d ):
    return ( f'mean {100 * d.mean():+.1f}%, rms '
             f'{100 * np.sqrt( np.mean( d**2 ) ):.1f}%, at most '
             f'{100 * d[np.argmax( np.abs( d ) )]:+.1f}%' )

def offby( d ):
    return ( f'{pc( d.mean() )} on average (rms'
             f' {100 * np.sqrt( np.mean( d**2 ) ):.1f}%, at most'
             f' {pc( d[np.argmax( np.abs( d ) )] )})' )

def plot_dispersion( b ):
    plt = plots.plt()
    pts = sm.woods()
    widths = [ np.linalg.norm( h ) * xm for _, h, xm in paths.values() ]
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.8 ), sharey = True,
                             width_ratios = widths, layout = 'constrained' )
    st = { 'phonondb' : { 'color' : 'C3', 'lw' : 1.4 },
           'nonac' : { 'color' : '0.55', 'lw' : 1.0, 'ls' : ':' },
           'shell' : { 'color' : 'C0', 'lw' : 1.0, 'ls' : '--' } }
    for ax, ( name, ( dn, h, _ ) ) in zip( axs, paths.items(), strict = True ):
        s = np.linalg.norm( h )
        for k, lbl, _ in calcs():
            xi, br = b[k][name]
            for j, f in enumerate( br.values() ):
                ax.plot( xi * s, f, label = lbl if j == 0 else None,
                         **st[k] )
        p = [ x for x in pts if x['direction'] == dn ]
        ax.errorbar( [ x['s'] for x in p ], [ x['frequency'] for x in p ],
                     yerr = [ x['err'] for x in p ], fmt = 'o', ms = 3,
                     color = 'k', mfc = 'none', capsize = 1.5, lw = 0.8,
                     label = compare.measured( 'Woods et al. 1963, 90 K' ) )
        ax.set_title( name.replace( 'Gamma', 'G' ), loc = 'left',
                      fontsize = 8 )
        ax.set_xlim( 0, s * paths[name][2] )
        ax.set_xlabel( 'aq/2pi', fontsize = 7 )
    lw = lowndes_modes()
    for t, mk in ( ( 2, 's' ), ( 290, 'D' ) ):
        axs[0].plot( [ 0.0 ], [ lw[t][0] ], mk, ms = 4, color = 'k',
                     clip_on = False, label = compare.measured(
                         f'TO, infrared, {t} K (Lowndes and Martin 1969)' ) )
        axs[0].plot( [ 0.0 ], [ lw[t][1] ], mk, ms = 4, color = 'k',
                     mfc = 'none', clip_on = False, label = compare.measured(
                         f'LO, Lyddane-Sachs-Teller, {t} K (Lowndes and'
                         ' Martin 1969)' ) )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 5.5 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def dispersion_numbers():
    pts, dev = deviations()
    ac = np.array( [ p['branch'] in ( 'LA', 'TA' ) for p in pts ] )
    for k, lbl, _ in calcs():
        d = dev[k]
        print( f'{lbl}: against Woods et al. ({len( d )} modes) {stats( d )};'
               f' acoustic {stats( d[ac] )}; optic {stats( d[~ac] )}' )
    sel = { ( '00z', 'TO', 0.0 ) : 'TO(Gamma)', ( '00z', 'LO', 0.0 ) :
            'LO(Gamma)', ( '00z', 'TA', 1.0 ) : 'TA(X)', ( '00z', 'LA', 1.0 ) :
            'LA(X)', ( '00z', 'TO', 1.0 ) : 'TO(X)', ( '00z', 'LO', 1.0 ) :
            'LO(X)', ( 'zzz', 'TA', 0.87 ) : 'TA(L)', ( 'zzz', 'LA', 0.87 ) :
            'LA(L)', ( 'zzz', 'TO', 0.87 ) : 'TO(L)', ( 'zzz', 'LO', 0.87 ) :
            'LO(L)' }
    out = {}
    for i, p in enumerate( pts ):
        k = ( p['direction'], p['branch'], p['s'] )
        if k in sel:
            out[sel[k]] = ( p['frequency'], { c : float( dev[c][i] )
                                              for c in dev } )
    for k, ( f, v ) in out.items():
        print( f'{k}: measured {f} THz, ' + ', '.join(
            f'{c} {100 * x:+.1f}%' for c, x in v.items() ) )
    lw, g = lowndes_modes(), gamma_modes()
    for t, ( to, lo ) in lw.items():
        print( f'Lowndes and Martin, {t} K: TO {to:.3f} THz, LO'
               f' (Lyddane-Sachs-Teller) {lo:.3f} THz. ' + ', '.join(
                   f'{k} TO {v[0]:.3f} ({100 * ( v[0] / to - 1 ):+.1f}%) LO'
                   f' {v[1]:.3f} ({100 * ( v[1] / lo - 1 ):+.1f}%)'
                   for k, v in g.items() if k != 'file top' )
               + f'; top of the curves of {fn} {g["file top"]:.3f} THz'
               f' ({100 * ( g["file top"] / lo - 1 ):+.1f}%)' )
    return dev, out

def distinct( pts ):
    # Mask of the points of shellmodel.unique() without the modes at X listed
    # again under [zz0] (X is (1,1,0) there, equivalent to (0,0,1)).
    seen, out = set(), []
    for p in pts:
        x = abs( p['z'] - 1 ) < 1e-6 and p['direction'] in ( '00z', 'zz0' )
        k = ( 'X', p['frequency'] ) if x else ( p['direction'], p['branch'],
                                               p['s'] )
        out.append( k not in seen )
        seen.add( k )
    return np.array( out )

def berg_accuracy( T ):
    # Accuracy of Cp stated by Berg and Morrison (p. 474).
    return np.where( T < 10, 0.02, np.where( T <= 20, 0.005, 0.002 ) )

def over_cp():
    # Harmonic Cv of the curves against the Cp of Berg and Morrison (a
    # harmonic Cv can not exceed Cp), the extrapolated value left out:
    # {short label: (T, Cv/Cp - 1)} where Cv exceeds Cp by more than the
    # stated accuracy.
    T, cp, _, ex = berg()
    T, cp = T[~ex], cp[~ex] / 2
    out = {}
    for lbl, f in vdos_files():
        r = compare.cv_file( f, T ) / cp - 1
        sel = r > berg_accuracy( T )
        out[short( lbl )] = ( T[sel], r[sel] )
    return out

def berg_cp_numbers():
    for k, ( T, r ) in over_cp().items():
        print( f'{k}: Cv above Cp of Berg and Morrison by more than the'
               ' stated accuracy at ' + ', '.join(
                   f'{t:g} K {100 * x:+.1f}%' for t, x in zip(
                       T, r, strict = True ) ) )

def nac_numbers():
    # msd at 293 K of phonopy on the phonondb force constants with and
    # without the LO-TO splitting, against the curves of the file.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )
    w, wo = ph['elements'], ph['phonondb_2018']['elements_without_nac']
    f = review.msd_at( stdlib(), TROOM )
    for e in elements:
        print( f'{e}: phonopy msd at {ph["temperature"]} K with NAC'
               f' {w[e]["msd"]:.5f}, without {wo[e]["msd"]:.5f} Aa^2'
               f' ({100 * ( wo[e]["msd"] / w[e]["msd"] - 1 ):+.1f}%), curves'
               f' of NCrystal 4.4.6 at {TROOM:g} K {f[e]:.5f}'
               f' ({100 * ( f[e] / wo[e]["msd"] - 1 ):+.1f}% over without)' )

def branch_numbers():
    # Deviations from the frequencies of Woods et al. branch by branch (as
    # labelled there, each mode once: the points at Gamma and X count on the
    # [00z] branch that lists them first), mean and rms in per cent.
    pts, dev = deviations()
    keys = list( dict.fromkeys( ( p['direction'], p['branch'] )
                                for p in pts ) )
    out = {}
    for dn, br in keys:
        k = np.array( [ ( p['direction'], p['branch'] ) == ( dn, br )
                        for p in pts ] )
        out[( dn, br )] = ( int( k.sum() ), { c : (
            100 * float( d[k].mean() ),
            100 * float( np.sqrt( np.mean( d[k]**2 ) ) ) )
            for c, d in dev.items() } )
        print( f'[{dn}] {br} ({k.sum()} modes): ' + ', '.join(
            f'{c} mean {m:+.1f}% rms {r:.1f}%'
            for c, ( m, r ) in out[( dn, br )][1].items() ) )
    return out

def plot_xs():
    review.plot_xs( [ ( 'NCrystal 4.4.6', stdlib(), '-' ),
                      ( 'proposed (phonondb)', proposed(), '--' ),
                      ( 'shell model', shell(), ':' ) ], ( 293.15, 77 ) )
    wl = np.array( [ 0.6, 0.8, 1.0, 1.5, 2.0, 4.0 ] )
    for f, k in ( ( proposed(), 'proposed' ), ( shell(), 'shell model' ) ):
        for t in ( 293.15, 77 ):
            a, b = ( review.load( x, ';comp=bragg', t ).scatter.xsect(
                wl = wl ) for x in ( f, stdlib() ) )
            print( f'Bragg at {t:g}K, {k}/NCrystal 4.4.6 - 1 at '
                   + ', '.join( f'{w:g}' for w in wl ) + ' Aa: '
                   + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%' for x, y in
                               zip( a, b, strict = True ) )
                   + ' (NCrystal 4.4.6/' + k + ' - 1: '
                   + ' '.join( f'{100 * ( y / x - 1 ):+.1f}%' for x, y in
                               zip( a, b, strict = True ) ) + ')' )
            wlt = np.geomspace( 0.3, 10, 60 )
            a, b = ( compare.total_xs( review.load( x, '', t ), wlt )
                     for x in ( f, stdlib() ) )
            print( f'total at {t:g}K: {k}/NCrystal 4.4.6 - 1 at most '
                   f'{100 * np.abs( a / b - 1 ).max():.2f}% (0.3 to 10 Aa)' )

def plot_elements():
    # Cross sections of free K and Br atoms (NCrystal element data, as a free
    # gas at 293K) against EXFOR: Br of liquid bromine (Egelstaff and Taylor
    # 1950) and Koester et al. 1981, K of potassium metal (Joki et al. 1955).
    plt = plots.plt()
    sets = { 'Br' : ( ( '21376002', 'Egelstaff and Taylor 1950, liquid Br2' ),
                      ( '21842019', 'Koester et al. 1981' ) ),
             'K' : ( ( '11443003', 'Joki et al. 1955, K metal' ), ) }
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    E = np.geomspace( 0.03, 12, 300 )
    for ax, ( el, ss ) in zip( axs, sets.items(), strict = True ):
        m = NC.load( f'freegas::{el}/1gcm3/{el}_is_{el}' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), 'C3', lw = 1.2,
                 label = f'NCrystal element data, free {el} atoms' )
        for ( s, lbl ), mk in zip( ss, 'os', strict = False ):
            x, y, _ = compare.exfor( s )
            y = np.asarray( y, float )
            sel = ( x >= 0.03 ) & ( x <= 12 )
            ax.plot( x[sel], y[sel], mk, ms = 3, mfc = 'none', color = 'k',
                     label = compare.measured( f'EXFOR {s}, {lbl}' ) )
            xs = m.scatter.xsect( ekin = x ) + m.absorption.xsect( ekin = x )
            r = xs / y
            for lo, hi in ( ( 0.03, 0.3 ), ( 0.3, 3 ), ( 1, 12 ) ):
                k = ( x >= lo ) & ( x < hi )
                if k.any():
                    print( f'{el}, EXFOR {s}: NCrystal/measured {lo:g} to'
                           f' {hi:g} eV: mean {r[k].mean():.3f}, from'
                           f' {r[k].min():.3f} to {r[k].max():.3f}'
                           f' ({k.sum()} points)' )
        ax.set_xscale( 'log' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    plots.save( fig, 'elements.svg' )

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def pc( x ):
    return f'{round( 100 * x, 1 ) + 0.0:+.1f}%'

def listed( xs ):
    t = list( xs )
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (softening_file), of each candidate, at the temperatures of
    # NIST-JANAF from 100 to 1000K (per mol of atoms): T, {short label: (dc,
    # ds)}.
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    return list( T ), { short( lbl ) : (
        compare.cv_file( f, T ) / ( cp / 2 ) - 1,
        compare.softening_file( f, T, S / 2 ) )
                        for lbl, f in vdos_files() }

def ref( authors, title, publication, year, doi = None, url = None ):
    out = { 'authors' : authors, 'title' : title,
            'publication' : publication, 'year' : year }
    if doi:
        out['doi'] = doi
    if url:
        out['url'] = url
    return out

# The original publications of the B values of Table 1 of Butt et al. 1976:
# (literature id, reference, how it was measured).
b_sources = {
    'Bacon et al. 1973' : ( 'bacon1973_kbr', ref(
        [ 'G.E.Bacon', 'D.H.Titterton', 'C.R.Walker' ], 'A neutron'
        '-diffraction study of potassium bromide', 'Zeitschrift fuer'
        ' Kristallographie 137 (1973) 240-245', 1973,
        '10.1524/zkri.1973.137.16.240' ), 'neutron diffraction on a single'
        ' crystal, corrected for thermal diffuse scattering' ),
    'Meisalo and Inkinen 1967' : ( 'meisalo1967_kbr', ref(
        [ 'V.Meisalo', 'O.Inkinen' ], 'An X-ray diffraction analysis of'
        ' potassium bromide', 'Acta Crystallographica 22 (1967) 58-65', 1967,
        '10.1107/S0365110X67000118' ), 'X-ray powder diffraction, corrected'
        ' for thermal diffuse scattering' ),
    'Pryor 1966' : ( 'pryor1966_kbr', ref(
        [ 'A.W.Pryor' ], 'Debye-Waller factors in crystals of the sodium'
        ' chloride structure', 'Acta Crystallographica 20 (1966) 138-140',
        1966, '10.1107/S0365110X66000252' ), 'neutron powder diffraction,'
        ' corrected for thermal diffuse scattering' ),
    'Atoji 1972' : ( 'atoji1972_kbr', ref(
        [ 'M.Atoji' ], 'Coherent neutron scattering amplitudes of Br and'
        ' 127I', 'Acta Crystallographica A28 (1972) 663', 1972,
        '10.1107/S056773947200169X' ), 'neutron powder diffraction' ) }
butt1976_ref = ref( [ 'N.M.Butt', 'N.Ahmed', 'M.M.Beg', 'M.A.Atta',
                      'J.Aslam', 'Q.H.Khan' ], 'The Debye-Waller factor of'
                    ' KBr by powder elastic neutron diffraction',
                    'Acta Crystallographica A32 (1976) 674-675', 1976,
                    '10.1107/S0567739476001435' )
woods_ref = ref( [ 'A.D.B.Woods', 'B.N.Brockhouse', 'R.A.Cowley',
                   'W.Cochran' ], 'Lattice dynamics of alkali halide crystals.'
                 ' II. Experimental studies of KBr and NaI', 'Physical Review'
                 ' 131 (1963) 1025-1029', 1963, '10.1103/PhysRev.131.1025' )

def validation( dev, sel ):
    T, th = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 400 ) }
    tb, cvb, calc = berg_numbers()
    ib = { t : list( tb ).index( t ) for t in ( 5, 10, 20, 50, 100 ) }
    msd = msd_room()
    b, eb = butt()
    mb = b * B2MSD
    rel = lambda x: f'{100 * ( x / mb - 1 ):+.1f}%' # noqa: E731
    bac = butt_table()['Bacon et al. 1973']
    fit = shell_model()['fit']
    def lowt( k ):
        return listed( pc( calc[k][ib[t]] / cvb[ib[t]] - 1 )
                       for t in ( 5, 10, 20, 50, 100 ) )
    oc = over_cp()
    def over( k ):
        t, r = oc[k]
        return ( f'from {t[0]:g} to {t[-1]:g} K (by up to'
                 f' {pc( r[np.argmax( r )] )}, at {t[np.argmax( r )]:g} K)' )
    def ent( k, ts = ( 100, 298.15 ) ):
        return listed( pc( th[k][1][at[t]] ) for t in ts )
    reason_sm = (
        'VDOS of a shell model (both ions polarisable, nine parameters)'
        ' fitted to the phonon frequencies of KBr measured at 90 K by Woods'
        f' et al. 1963 (rms deviation {100 * fit["rms_deviation"]:.1f}%) and'
        ' to the high frequency dielectric constant at 2 K of Lowndes and'
        ' Martin 1969. Its harmonic Cv is'
        f' {lowt( "shell" )} from the Cv of Berg and Morrison 1957 at 5, 10,'
        f' 20, 50 and 100 K ({fn}: {lowt( "phonondb" )}). At room'
        ' temperature the frequencies are lower than at 90 K: its mean'
        f' squared displacements at {TROOM:g} K are'
        f' {rel( msd["shell"]["K"] )} (K) and {rel( msd["shell"]["Br"] )}'
        f' (Br) from Butt et al. 1976 ({fn}: {rel( msd["phonondb"]["K"] )}'
        f' and {rel( msd["phonondb"]["Br"] )}).' )
    cp_comment = (
        'Calorimetry of Berg and Morrison 1957 (adiabatic, accuracy 2% at'
        ' 3 K, 0.5% from 10 to 20 K, 0.2% above) and NIST-JANAF table Br-015'
        ' (which takes their values below 272 K). Cv of the curves against'
        ' the measured Cv (Cp less the Cp-Cv of the publication) at 5, 10,'
        f' 20, 50 and 100 K: {fn} {lowt( "phonondb" )}, shell model'
        f' {lowt( "shell" )}. The phonon frequencies of phonondb (PBEsol)'
        f' are {-100 * np.mean( dev["phonondb"] ):.1f}% below those measured'
        ' at 90 K on average, which raises Cv at low temperatures. The shell'
        ' model, fitted to the measured frequencies, matches best there,'
        ' but no curve stays within the stated accuracy: Cv exceeds the'
        f' measured Cp by more than it {over( "phonondb" )} for {fn} and'
        f' {over( "shell" )} for the shell model. Above 100 K Cp exceeds the'
        ' harmonic Cv more and more (thermal expansion and anharmonicity).' )
    s_comment = (
        'NIST-JANAF table Br-015 (melting point 1007 K). The entropy implies'
        ' phonon energies which differ from those of'
        f' {fn} by {ent( "phonondb", ( 100, 200, 298.15 ) )} at 100, 200 and'
        ' 298.15 K, and from those of the shell model by'
        f' {ent( "shell", ( 100, 200, 298.15 ) )}, positive where the curves'
        ' have the lower phonon energies. The measured entropy also holds'
        ' thermal expansion and anharmonicity, which lower the phonon'
        ' energies as the temperature rises.' )
    def msd_comment( el ):
        return (
            f'Room temperature Debye-Waller factors of {el} in KBr, shown at'
            f' {TROOM:g} K: Butt et al. 1976 (neutron powder diffraction on a'
            ' triple-axis spectrometer, corrected for a calculated thermal'
            ' diffuse scattering, which changes B by 0.08 Aa^2,'
            f' B = {b}({eb * 100:.0f}) Aa^2, the mean of K and Br) and Bacon'
            ' et al. 1973 (single crystal neutron diffraction, corrected for'
            f' thermal diffuse scattering, B = {bac[f"B_{el}"]}'
            f'({float( bac[f"err_{el}"] ) * 100:.0f}) Aa^2), and on request'
            ' the other values of Table 1 of Butt et al. 1976 and the'
            ' recommended value of Butt et al. 1993. The mean squared'
            f' displacements at {TROOM:g} K are'
            f' {rel( msd["phonondb"][el] )} ({fn}) and'
            f' {rel( msd["shell"][el] )} (shell model) from Butt et al.'
            ' 1976.' )
    def msd_plot( el ):
        extra = ''.join( f'''
[[plot.data]]
literature = "{v[0]}_{el.lower()}"
element = "{el}"
extra = true
''' for v in list( b_sources.values() )[1:] )
        return f'''[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "butt1976_kbr"
element = "{el}"
note = "mean of K and Br"

[[plot.data]]
literature = "bacon1973_kbr_{el.lower()}"
element = "{el}"
{extra}
[[plot.data]]
literature = "butt1993_kbr_{el.lower()}"
element = "{el}"
extra = true

'''
    lwm, gm = lowndes_modes(), gamma_modes()
    lw = lowndes()
    to_change = ( float( lw[290]['omega_TO_invcm'] )
                  / float( lw[2]['omega_TO_invcm'] ) - 1 )
    disp_comment = (
        'Phonon frequencies of KBr measured at 90 K by inelastic neutron'
        ' scattering on a single crystal (Woods et al. 1963, Table III, with'
        ' the branch labels as published, the transverse branches along'
        ' [zz0] polarised along [001]) and the transverse optic frequency at'
        ' 2 and 290 K from infrared transmission (Lowndes and Martin 1969),'
        ' against the branches of phonondb mp-23251 (PBEsol, with the LO-TO'
        f' splitting, at its relaxed cell a = {cell_phonondb():.4f} Aa), from'
        f' which the VDOS of {fn} was calculated, and of the shell model'
        ' fitted to the measured frequencies. Over the'
        f' {len( dev["phonondb"] )} distinct measured modes the'
        f' frequencies of phonondb are off by {offby( dev["phonondb"] )},'
        f' those of the shell model by {offby( dev["shell"] )}. The'
        f' transverse optic frequency changes by {pc( to_change )} from 2 to'
        ' 290 K: phonondb is closer to room temperature. Without the LO-TO'
        ' splitting (on request) the LO mode of phonondb at the zone centre'
        f' is {pc( sel["LO(Gamma)"][1]["nonac"] )} off. The LO frequency from'
        ' the Lyddane-Sachs-Teller relation with the dielectric constants of'
        f' Lowndes and Martin is {lwm[290][1]:.2f} THz at 290 K and'
        f' {lwm[2][1]:.2f} THz at 2 K: at 290 K phonondb is'
        f' {pc( gm["phonondb"][1] / lwm[290][1] - 1 )} off, the shell model'
        f' {pc( gm["shell"][1] / lwm[290][1] - 1 )}.' )
    branch_reason = (
        'Each mode is named by its polarisation, which is pure along these'
        ' directions: along the wave vector (L) or across it (T, where along'
        ' [zz0] T is polarised along [001], as measured, and T2 along'
        ' [1-10]), the lower of each pair acoustic (A), the higher optic'
        ' (O).' )
    line_reason = ( 'Branches computed at steps of 0.01 in xi, smooth' )
    plots_msd = ''.join( msd_plot( el ) for el in elements )
    return f'''\
# Validation of {fn} against the calorimetry of Berg and
# Morrison and NIST-JANAF, the measured Debye-Waller factors and the phonon
# frequencies of Woods et al.

[[datafile]]
file = "{fn_shellmodel}"
label = "shell model (fit at 90 K)"
reason = {q( reason_sm )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 3
xmax = 300

[[plot.data]]
literature = "berg1957_kbr"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_br015_kbr"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "janaf_br015_kbr_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "woods1963_kbr"

[[plot.data]]
literature = "lowndes1969_kbr"

[[plot.data]]
literature = "togo_phonondb_mp23251_kbr"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""
branch_reason = {q( branch_reason )}

[[plot.data]]
literature = "ncrystal_dataprep_shellmodel_kbr"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_shellmodel}"
branch_reason = {q( branch_reason )}

[[plot.data]]
literature = "togo_phonondb_mp23251_kbr_nonac"
line = true
line_reason = {q( line_reason )}
branch_reason = {q( branch_reason )}
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of KBr was found. The'
                     ' measured phonon frequencies are in the plot of the'
                     ' phonon dispersion.' )}
'''

def bands_series( x ):
    return [ { 'direction' : name, 'branch' : br, 'xi' : xi.tolist(),
               'frequency_THz' : [ round( float( y ), 3 ) + 0.0 for y in f ] }
             for name, ( xi, d ) in x.items() for br, f in d.items() ]

def datalib( b, dev, sel ):
    compare.export_validation( fn, validation( dev, sel ) )
    compare.export_datafile( fn_shellmodel )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Br-015 (potassium bromide)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    origin = ( ' of crystalline KBr per mol of KBr, from 100 to'
               f' {T[-1]:g} K, from table Br-015 of NIST-JANAF (melting point'
               ' 1007 K). An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_br015_kbr', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_br015_kbr_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    tb, cpb, _, ex = berg()
    err = berg_accuracy( tb )
    compare.export_literature(
        'berg1957_kbr', ref(
            [ 'W.T.Berg', 'J.A.Morrison' ], 'The thermal properties of alkali'
            ' halide crystals. I. The heat capacity of potassium chloride,'
            ' potassium bromide, potassium iodide and sodium iodide between'
            ' 2.8 and 270 K', 'Proceedings of the Royal Society of London A'
            ' 242 (1957) 467-477', 1957, '10.1098/rspa.1957.0189' ),
        'Heat capacity Cp of KBr per mol of KBr from 3 to 270 K, measured'
        ' by adiabatic calorimetry with two calorimeters, smoothed values of'
        ' Table 2 of the publication (converted from thermochemical calories,'
        ' 4.184 J, the extrapolated value at 2.5 K left out), with'
        ' the accuracy the authors estimate: 2% at 3 K (taken up to 10 K),'
        ' 0.5% from 10 to 20 K and 0.2% above.', 'heat_capacity', [ {
            'temperatures_K' : tb[~ex].tolist(),
            'cp_J_per_K_mol' : [ round( float( x ), 6 ) for x in cpb[~ex] ],
            'cp_err_J_per_K_mol' : [ round( float( x ), 6 ) for x in (
                cpb * err )[~ex] ] } ] )
    compare.export_literature(
        'butt1976_kbr', butt1976_ref,
        'Debye-Waller factor B of KBr at room temperature (taken as 293 K),'
        ' the mean of K and Br, from neutron powder diffraction on a'
        ' triple-axis spectrometer (PINSTECH, 1.07 Aa, 11 reflections up to'
        ' 620, least squares fit, R = 2.6%), with the structure factors'
        ' corrected for a calculated thermal diffuse scattering (0.4 to 4.8%'
        ' per reflection, Table 2), which changes B by 0.08 Aa^2, within the'
        ' error (p. 675).',
        'debye_waller_b', [ { 'temperatures_K' : [ TROOM ],
                              'b_AA2' : [ butt()[0] ],
                              'b_err_AA2' : [ butt()[1] ] } ] )
    rows = butt_table()
    for k, ( ident, r, how ) in b_sources.items():
        for el in elements:
            e = num( rows[k][f'err_{el}'] )
            compare.export_literature(
                f'{ident}_{el.lower()}', r,
                f'Isotropic temperature factor B of {el} in KBr at room'
                f' temperature (taken as 293 K), from {how}, as listed in'
                ' Table 1 of N. M. Butt et al., Acta Crystallographica A32'
                ' (1976) 674, https://doi.org/10.1107/S0567739476001435'
                + ( '' if e else ' (no uncertainty given there)' ) + '.',
                'debye_waller_b', [ { 'temperatures_K' : [ TROOM ],
                                      'b_AA2' : [ float( rows[k][
                                          f'B_{el}'] ) ],
                                      **( { 'b_err_AA2' : [ e ] } if e
                                          else {} ) } ] )
    b9 = butt1993()
    for el, x in ( ( 'K', 'plus' ), ( 'Br', 'minus' ) ):
        compare.export_literature(
            f'butt1993_kbr_{el.lower()}', ref(
                [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation of'
                ' temperature factors of cubic compounds', 'Acta'
                ' Crystallographica A49 (1993) 171-174', 1993,
                '10.1107/S0108767392006974' ),
            f'Recommended temperature factor B of {el} in KBr at room'
            ' temperature (293 K), the mean of nine literature values'
            ' weighted by 1/sigma^2, with and without corrections for thermal'
            ' diffuse scattering (Table 1 of the publication). It includes'
            ' some of the values shown separately.', 'debye_waller_b', [ {
                'temperatures_K' : [ TROOM ],
                'b_AA2' : [ float( b9[f'B_{x}'] ) ],
                'b_err_AA2' : [ float( b9[f'err_{x}'] ) ] } ] )
    series = []
    for p in sm.woods():
        if p['z'] < 1e-6:
            continue
        name = next( k for k, v in paths.items() if v[0] == p['direction'] )
        s = next( ( s for s in series if s['direction'] == name
                    and s['branch'] == p['branch'] ), None )
        if s is None:
            s = { 'temperature_K' : 90.0, 'direction' : name,
                  'branch' : p['branch'], 'xi' : [], 'frequency_THz' : [],
                  'frequency_err_THz' : [] }
            series.append( s )
        s['xi'].append( p['z'] )
        s['frequency_THz'].append( p['frequency'] )
        s['frequency_err_THz'].append( p['err'] )
    g = { p['branch'] : p for p in sm.woods() if p['z'] < 1e-6 }
    series += [ { 'temperature_K' : 90.0, 'direction' : 'Gamma',
                  'branch' : br, 'xi' : [ 0.0 ],
                  'frequency_THz' : [ g[br]['frequency'] ],
                  'frequency_err_THz' : [ g[br]['err'] ],
                  'method' : 'neutron' } for br in ( 'TO', 'LO' ) ]
    compare.export_literature(
        'woods1963_kbr', woods_ref,
        'Phonon frequencies of a single crystal of KBr at 90 K measured by'
        ' coherent inelastic neutron scattering (triple-axis, Chalk River),'
        ' with their uncertainties, Table III of the publication, along'
        ' [00z] (Gamma-X), [zz0] (Gamma-K-X) and [zzz] (Gamma-L), with the'
        ' branch labels as published (along [zz0] the transverse modes'
        ' polarised along [001]). The table gives the length of the wave'
        ' vector aq/2pi: xi = aq/2pi along [00z], divided by sqrt(2) along'
        ' [zz0] and by sqrt(3) along [zzz], with the printed 1.41 taken as X'
        ' (xi = 1) and 0.87 as L (xi = 0.5). The frequencies at the zone'
        ' centre (direction Gamma), and those at X, are on more than one'
        ' branch in the table.', 'dispersion', series )
    lw = lowndes()
    compare.export_literature(
        'lowndes1969_kbr', ref(
            [ 'R.P.Lowndes', 'D.H.Martin' ], 'Dielectric dispersion and the'
            ' structures of ionic lattices', 'Proceedings of the Royal'
            ' Society of London A 308 (1969) 473-496', 1969,
            '10.1098/rspa.1969.0021' ),
        'Optic frequencies of KBr at the zone centre at 2 and 290 K: TO from'
        ' the minimum of the infrared transmission of thin films (Table 3 of'
        ' the publication, uncertainty about 0.5%), LO from the'
        ' Lyddane-Sachs-Teller relation omega_LO = omega_TO'
        ' sqrt(eps0/eps_inf), with the static dielectric constant eps0 of'
        ' single crystals (Table 2, better than 0.5%) and the high frequency'
        ' one eps_inf from refractive indices (Table 6), uncertainty about'
        ' 0.6%.', 'dispersion', [ s for t, r in lw.items() for s in ( {
            'temperature_K' : float( t ), 'direction' : 'Gamma',
            'branch' : 'TO', 'xi' : [ 0.0 ],
            'wavenumber_invcm' : [ float( r['omega_TO_invcm'] ) ],
            'wavenumber_err_invcm' : [ round( 0.005 * float(
                r['omega_TO_invcm'] ), 2 ) ], 'method' : 'IR' }, {
            'temperature_K' : float( t ), 'direction' : 'Gamma',
            'branch' : 'LO', 'xi' : [ 0.0 ], 'wavenumber_invcm' : [ round(
                float( r['omega_TO_invcm'] ) * np.sqrt( float( r['eps0'] )
                                                        / float(
                                                            r['eps_inf'] ) ),
                1 ) ], 'wavenumber_err_invcm' : [ round(
                    0.006 * float( r['omega_TO_invcm'] ) * np.sqrt( float(
                        r['eps0'] ) / float( r['eps_inf'] ) ), 2 ) ] } ) ] )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell, xi'
              ' in steps of 0.01 (1e-3 for xi = 0, with the LO-TO splitting'
              ' where there is one), the modes named by their polarisation'
              ' (L along the wave vector, T across it, along (xi,xi,0) T along'
              ' [001] and T2 along [1,-1,0], A the lower and O the higher of'
              ' each pair), one series per branch (one of the two degenerate'
              ' transverse branches along Gamma-X and Gamma-L).' )
    uuid = phonondb_url.rsplit( '/', 1 )[1]
    togo = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
    compare.export_literature(
        'togo_phonondb_mp23251_kbr', togo,
        'Phonon branches of KBr calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-23251, {phonondb_url}, the same'
        f' calculation as the phonon spectra of {fn}, at its relaxed cell'
        ' (a ='
        f' {cell_phonondb():.4f} Aa)' + along, 'dispersion',
        bands_series( b['phonondb'] ), terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )
    compare.export_literature(
        'togo_phonondb_mp23251_kbr_nonac', togo,
        'Phonon branches of KBr calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol), entry mp-23251,'
        f' {phonondb_url}, without the non-analytic term (no LO-TO'
        ' splitting, as in the version of phonondb of 2018, which has the'
        ' same force constants), at its relaxed cell (a ='
        f' {cell_phonondb():.4f} Aa)' + along, 'dispersion',
        bands_series( b['nonac'] ), terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )
    fit = shell_model()
    own = ref( [ 'NCrystal developers' ], 'Shell model of KBr fitted to'
               ' measured phonon frequencies, for'
               f' {fn_shellmodel}', 'ncrystal-dataprep'
               ' (materials/KBr_sg225_PotassiumBromide)', 2026,
               url = 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
               'materials/KBr_sg225_PotassiumBromide/README.md'
               '#own-calculation' )
    compare.export_literature(
        'ncrystal_dataprep_shellmodel_kbr', own,
        'Phonon branches of KBr from a shell model of the form of Cowley et'
        ' al., Physical Review 131 (1963) 1030 (both ions polarisable,'
        ' nearest neighbour and Br-Br short range forces, nine parameters),'
        ' fitted to the phonon frequencies measured at 90 K by Woods et al.'
        ' 1963 (Table III, rms deviation'
        f' {100 * fit["fit"]["rms_deviation"]:.1f}%) and to the high'
        ' frequency dielectric constant at 2 K of Lowndes and Martin 1969,'
        f' at a = {fit["model"]["a"]} Aa, the model behind the VDOS of'
        f' {fn_shellmodel}' + along + ' How it was done: the section Own'
        ' calculation of the reference.', 'dispersion',
        bands_series( b['shell'] ), calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )

def main():
    plot_structures()
    plot_vdos()
    low_energy()
    plot_msd()
    plot_msd_room()
    thermo()
    plot_berg()
    b = { k : bands( m ) for k, _, m in calcs() }
    plot_dispersion( b )
    dev, sel = dispersion_numbers()
    branch_numbers()
    berg_cp_numbers()
    nac_numbers()
    plot_xs()
    plot_elements()
    datalib( b, dev, sel )
    review.summary( [ ( 'NCrystal 4.4.6', stdlib() ),
                      ( 'proposed', proposed() ),
                      ( 'shell model', shell() ) ], elements )

if __name__ == '__main__':
    main()
