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
# curves (also per axis), heat capacity against DeSorbo and Tyler (1953) and
# NIST-JANAF, displacements per axis against X-ray and neutron diffraction,
# phonon dispersion of the candidates with force constants against the
# phonons measured by Nicklow et al. (1972, digitised from their Fig. 6),
# total cross sections against EXFOR. Also a check of the uij with
# independent structure factors, and the files for ncrystal-datalib.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'ENDF/B-VIII.0 crystalline graphite' )
NEW = compare.proposed( 'own DFPT, LDA (Quantum ESPRESSO)' )
NICK = compare.candidate( 'force model of Nicklow et al. 1972' )
MP = compare.candidate( 'Materials Project mp-48 (PBE, pheasy)' )
cifs = ( ( 'COD 9011577 (Trucano 1975, neutron)', 'cod_9011577.cif' ),
         ( 'COD 9000046 (Fmmm setting)', 'cod_9000046.cif' ),
         ( 'COD 9008569 (Wyckoff, P6_3mc)', 'cod_9008569.cif' ),
         ( 'COD 1200017 (1924, P6_3mc)', 'cod_1200017.cif' ),
         ( 'mp-48 (relaxed, PBE)', 'mp-48.cif' ) )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( NEW, out( fn ) ),
             ( NICK, out( fn.replace( '.ncmat', '_nicklow.ncmat' ) ) ),
             ( MP, out( fn.replace( '.ncmat', '_mp.ncmat' ) ) ) )

def phon():
    return json.loads( out( 'phonons.json' ).read_text() )

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'old file', [ ( lbl, inp( f ).read_text(), None,
                                           True ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'C', 'C', 3 ), ) )
    review.plot_structures( s, 2, 'Graphite', wl = np.linspace( 0.5, 7.0,
                                                                 651 ) )

def check_uij():
    f = matutils.subdir( 'results' ) / fn
    sites = [ ( 'C', s[1:4], s[4] ) for s in produce.site_list() ]
    dev, n = compare.check_uij( f, sites, produce.hall )
    print( 'uij check: largest relative deviation of F^2 from an independent'
           f' sum over the sites: {dev:.2e} ({n} reflections)' )

def plot_vdos():
    # VDOS of the candidates, and of Nicklow and mp-48 projected on c and
    # on the basal plane.
    plt = plots.plt()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.8 ),
                             layout = 'constrained' )
    labels = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                               strict = True ):
        E, g = compare.full_vdos( f, 'C' )
        axs[0].plot( 1e3 * E, g, label = lbl, **st )
    axs[0].set_ylabel( 'VDOS [1/eV]' )
    axs[0].set_xlim( 0, 210 )
    fig.legend( *axs[0].get_legend_handles_labels(), frameon = False,
                fontsize = 6.5, loc = 'outside lower center', ncol = 2 )
    ins = axs[0].inset_axes( [ 0.08, 0.45, 0.35, 0.5 ] )
    for ( _, f ), st in zip( dyn(), compare.styles( labels ),
                             strict = True ):
        E, g = compare.full_vdos( f, 'C' )
        ins.plot( 1e3 * E, g, **st )
    ins.set_xlim( 0, 30 )
    ins.set_ylim( 0, 6 )
    ins.tick_params( labelsize = 6 )
    for key, lbl, c in ( ( 'dfpt', 'own DFPT', 'C3' ),
                         ( 'nicklow', 'force model of Nicklow et al.', 'C0' ),
                         ( 'mp', 'mp-48', 'C2' ) ):
        E, cur = review.read_curves( out( f'vdos_{key}.txt' ) )
        axs[1].plot( 1e3 * E, cur['C_c'], color = c, lw = 1,
                     label = f'{lbl}: along c' )
        axs[1].plot( 1e3 * E, cur['C_ab'], color = c, lw = 1, ls = '--',
                     label = f'{lbl}: in the basal plane' )
    axs[1].set_xlim( 0, 60 )
    axs[1].set_ylim( 0, 25 )
    axs[1].set_xlabel( 'Phonon energy [meV]' )
    axs[1].set_ylabel( 'VDOS per axis [1/eV]' )
    axs[1].set_title( 'Projected on the c axis and on the basal plane '
                      '(each normalised), below 60 meV', loc = 'left',
                      fontsize = 8 )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_heatcapacity():
    # Cv of the candidates against Cp of DeSorbo and Tyler (lattice part,
    # gamma T removed), all measured points, and against NIST-JANAF up to
    # 2500K. Printed: Cv/Cp-1 at a few points.
    plt = plots.plt()
    T, cp = produce.desorbo()
    cpl = cp - produce.GAMMA * T
    jT, jcp, _ = compare.janaf( 'C-002', tmax = 2500 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 7.6, 4.6 ),
                             layout = 'constrained' )
    labels = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                               strict = True ):
        r = compare.cv_file( f, T ) / cpl - 1
        axs[0].plot( T, 100 * r, marker = 'o', ms = 2, label = lbl, **st )
        rj = compare.cv_file( f, jT[jT >= 100] ) / jcp[jT >= 100] - 1
        axs[1].plot( jT[jT >= 100], 100 * rj, **st )
        print( f'{lbl}: Cv/Cp-1 (DeSorbo) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if t in ( 12.92, 15.15, 19.93, 30.56, 42.48, 60.2, 100.39,
                      200.81, 300.57 ) ) + '; (NIST-JANAF) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( jT[jT >= 100], rj,
                                                        strict = True )
            if t in ( 298.15, 500, 1000, 1500, 2000 ) ) )
    for ax in axs:
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.set_xlabel( 'Temperature [K]' )
    # stated accuracy: 2-3% in the hydrogen region, about 0.1% above:
    axs[0].fill_between( [ 12, 30, 60, 310 ], [ -3, -3, -0.1, -0.1 ],
                         [ 3, 3, 0.1, 0.1 ], color = '0.85', lw = 0 )
    axs[0].set_xscale( 'log' )
    axs[0].set_xticks( [ 20, 50, 100, 200 ], [ '20', '50', '100', '200' ] )
    axs[0].set_xticks( [], minor = True )
    axs[0].set_xlim( 12, 310 )
    axs[0].set_ylim( -50, 70 )
    axs[0].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[0].set_title( compare.measured( 'DeSorbo and Tyler 1953, all points,'
                                        ' gamma T removed' ), fontsize = 7 )
    fig.legend( frameon = False, fontsize = 6, loc = 'outside lower center',
                ncol = 2 )
    axs[1].set_ylim( -15, 5 )
    axs[1].set_title( 'NIST-JANAF C-002 (evaluation, Cp - Cv not removed)',
                      fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def ludsteck():
    # Changes of U33 and U11 (Aa^2) between the temperatures of Table 1 of
    # Ludsteck (1972), from his Debye temperatures (Debye model, as his Eq.
    # 7): rows (T1, T2, dU33, its low, high, dU11, its low, high).
    from scipy.integrate import quad
    hb, kb = 1.054571817e-34, 1.380649e-23
    m = NC.atomDB( 'C' ).averageMassAMU() * 1.66053906660e-27
    def u( t, th ):
        x = th / t
        phi = quad( lambda y: y / np.expm1( y ), 0, x )[0] / x
        return 1e20 * 3 * hb**2 / ( m * kb * th ) * ( phi / x + 0.25 )
    rows = [ [ float( v ) for v in line.split( ',' ) ]
             for line in inp( 'ludsteck1972_table1.csv' ).read_text(
             ).splitlines() if line[:1].isdigit() ]
    res = []
    for t1, t2, *th in rows:
        d = [ u( t2, x ) - u( t1, x ) for x in th ]
        res.append( ( t1, t2, d[0], min( d[1:3] ), max( d[1:3] ),
                      d[3], min( d[4:6] ), max( d[4:6] ) ) )
    return res

def plot_msd():
    # U11 and U33 of the force models (phonopy) and of the data files (msd
    # of the VDOS with the measured shape), against the X-ray values at 293K
    # and the changes from 300K measured by Ludsteck (added to them).
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 2, figsize = ( 7.6, 4.8 ),
                             layout = 'constrained' )
    u = produce.uij_measured()
    r = u['C1'][2] / u['C1'][0]
    T = np.linspace( 5, 2200, 80 )
    labels = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                               strict = True ):
        m = np.array( [ review.msd_at( f, t )['C'] for t in T ] )
        axs[0].plot( T, 3 * m / ( 2 + r ), **st )
        axs[1].plot( T, 3 * r * m / ( 2 + r ), label = lbl + ' (file shape)',
                     **st )
    for key, lbl, c in ( ( 'dfpt', 'own DFPT, phonopy', 'C3' ),
                         ( 'nicklow', 'Nicklow et al. model, phonopy', 'C0' ),
                         ( 'mp', 'mp-48, phonopy', 'C2' ) ):
        d = phon()[key]['msd_axes']
        for ax, k in zip( axs, ( 'U11', 'U33' ), strict = True ):
            ax.plot( d['temperatures'], d['C1'][k], color = c, lw = 0.8,
                     ls = ':', label = lbl if k == 'U33' else None )
    x11 = np.mean( [ v[0] for v in u.values() ] )
    x33 = np.mean( [ v[2] for v in u.values() ] )
    lab = compare.measured( 'X-ray 293K, Chen 1977 (as quoted in Chen 1978)' )
    axs[0].errorbar( [ 293 ], [ x11 ], [ 0.0002 ], fmt = 'ko', ms = 3 )
    axs[1].errorbar( [ 293 ], [ x33 ], [ 0.0003 ], fmt = 'ko', ms = 3,
                     label = lab )
    axs[1].errorbar( [ 293 ], [ 0.0165 ], [ 0.002 ], fmt = 'ks', ms = 3,
                     mfc = 'none', label = compare.measured(
                         'neutron, Trucano 1975 (T not stated)' ) )
    for i, ( t1, t2, d33, l33, h33, d11, l11, h11 ) in enumerate(
            ludsteck() ):
        if t1 != 300:
            continue
        axs[0].errorbar( [ t2 ], [ x11 + d11 ], [ [ d11 - l11 ],
                                                  [ h11 - d11 ] ],
                         fmt = 'k^', ms = 3, mfc = 'none' )
        axs[1].errorbar( [ t2 ], [ x33 + d33 ], [ [ d33 - l33 ],
                                                  [ h33 - d33 ] ],
                         fmt = 'k^', ms = 3, mfc = 'none',
                         label = compare.measured(
                             'X-ray at 293K + change from 300K, Ludsteck '
                             '1972' ) if i == 0 else None )
    axs[0].set_ylabel( 'U11 (in the basal plane) [Aa^2]' )
    axs[1].set_ylabel( 'U33 (along c) [Aa^2]' )
    axs[0].set_ylim( 0, 0.03 )
    axs[1].set_ylim( 0, 0.16 )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 2200 )
    fig.legend( frameon = False, fontsize = 6, loc = 'outside lower center',
                ncol = 2 )
    plots.save( fig, 'msd.svg' )

# Sound velocities (km/s) along c (LA from C33, TA from C44) and in the
# basal plane (LA from C11, TA from C66) of the measured elastic constants
# (Table III of Nicklow et al.), for the slopes of the acoustic branches.
def sound( density = 2.26 ):
    rows = [ line.split( ',' ) for line in inp( 'nicklow1972_table3.csv' )
             .read_text().splitlines() if line[:1] == 'C' and line[1:2]
             .isdigit() ]
    return { r[0] : ( float( r[3] ) * 1e10 / ( density * 1e3 ) )**0.5 * 1e-3
             for r in rows }

def fig6():
    # Points digitised from Fig. 6 of Nicklow et al. (1972): rows with
    # direction ('Gamma-A' or 'basal'), branch, marker, xi, frequency (THz)
    # and half widths (xi, THz, or None).
    f = inp( 'nicklow1972_fig6.csv' )
    rows = csv.DictReader( line for line in f.read_text().splitlines()
                           if not line.startswith( '#' ) )
    def num( x ):
        return float( x ) if x else None
    return [ dict( r, xi = float( r['xi'] ),
                   f = float( r['frequency_THz'] ),
                   dxi = num( r['xi_halfwidth'] ),
                   df = num( r['frequency_halfwidth_THz'] ) ) for r in rows ]

# Markers of the branches of Fig. 6 in the plots (as in the figure where it
# can be told: circles along [001] longitudinal, triangles transverse).
BRANCH_MARKERS = { 'LA' : 'o', 'LO' : 'o', 'LA/LO' : 'o', 'TA' : '^',
                   'TO' : '^', 'TA/TO' : '^', 'L' : 's', 'TA_perp' : 'v',
                   'TO_perp' : 'D' }
BRANCH_COLOURS = { 'LA' : 'k', 'LO' : '0.45', 'LA/LO' : 'k', 'TA' : 'k',
                   'TO' : '0.45', 'TA/TO' : 'k', 'L' : 'k', 'TA_perp' : 'k',
                   'TO_perp' : '0.45' }

def plot_dispersion():
    # Branches along Gamma-A, Gamma-M and Gamma-K of the candidates with
    # force constants, against the phonons measured by Nicklow et al.
    # (digitised from Fig. 6, those in the basal plane shown on Gamma-M),
    # the slopes of the acoustic branches from the measured elastic
    # constants, and the true TO mode along c at Gamma (about 1.35 THz).
    plt = plots.plt()
    d = phon()
    fig, axs = plt.subplots( 2, 3, figsize = ( 7.6, 6.6 ),
                             layout = 'constrained', sharey = 'row',
                             width_ratios = ( 1, 1, 2 / 3 ) )
    v = sound()
    rl = { 'Gamma-A' : 1 / 6.711, 'Gamma-M' : 2 / ( 3**0.5 * 2.464 ),
           'Gamma-K' : 2 / ( 3**0.5 * 2.464 ) * 3**0.5 }  # |hkl| in 1/Aa
    pts = fig6()
    seen = set()
    for row, ymax in enumerate( ( 52, 8 ) ):
        for ax, name in zip( axs[row], ( 'Gamma-A', 'Gamma-M',
                                         'Gamma-K' ), strict = True ):
            for key, c, lbl in ( ( 'dfpt', 'C3', 'own DFPT (LDA)' ),
                                 ( 'nicklow', 'C0', 'Nicklow et al. model' ),
                                 ( 'mp', 'C2', 'mp-48' ) ):
                b = d[key]['bands'][name]
                for i, f in enumerate( b['branches'] ):
                    ax.plot( b['xi'], f, color = c, lw = 0.8,
                             ls = '-' if key == 'dfpt' else '--',
                             label = lbl if i == 0 and name == 'Gamma-A'
                             and row == 0 else None )
            xi = np.linspace( 0, 0.15, 10 )
            k = xi * rl[name]   # 1/Aa (without 2pi)
            for cc in ( ( 'C33', 'C44' ) if name == 'Gamma-A' else
                        ( 'C11', 'C66' ) ):
                ax.plot( xi, v[cc] * 1e3 * 1e10 * k * 1e-12, 'k:', lw = 0.8,
                         label = compare.measured(
                             'sound velocities (C33, C44; C11, C66)' )
                         if cc == 'C33' and row == 0 else None )
            want = { 'Gamma-A' : 'Gamma-A', 'Gamma-M' : 'basal' }.get( name )
            for p in pts:
                if p['direction'] != want:
                    continue
                br = p['branch']
                lab = None
                if row == 0 and br not in seen:
                    seen.add( br )
                    lab = compare.measured( f'Nicklow 1972 Fig. 6: {br}' )
                ax.errorbar( [ p['xi'] ], [ p['f'] ],
                             xerr = p['dxi'] and [ p['dxi'] ],
                             yerr = p['df'] and [ p['df'] ],
                             fmt = BRANCH_MARKERS[br], ms = 3.5,
                             color = BRANCH_COLOURS[br], mfc = 'none',
                             mew = 0.8, elinewidth = 0.7, label = lab )
            if name == 'Gamma-A':
                ax.plot( [ 0 ], [ 1.35 ], 'k*', ms = 6,
                         label = compare.measured( 'TO along c at Gamma, '
                                                   'corrected (text)' )
                         if row == 0 else None )
            ax.set_ylim( 0, ymax )
            ax.set_xlim( 0, d['nicklow']['bands'][name]['xi'][-1] )
            ax.set_title( name + ( ' (measured: basal plane)'
                                   if name == 'Gamma-M' else '' ),
                          fontsize = 8 )
            ax.set_xlabel( 'xi' )
    axs[0][0].set_ylabel( 'Frequency [THz]' )
    axs[1][0].set_ylabel( 'Frequency [THz], below 8 THz' )
    fig.legend( frameon = False, fontsize = 6, loc = 'outside lower center',
                ncol = 3 )
    plots.save( fig, 'dispersion.svg' )

def exfor_xs( s, cfg = '' ):
    # Measured and calculated (each candidate) total cross sections of an
    # EXFOR subentry (rows of one temperature).
    E, y, *_ = compare.exfor( s )
    return E, y, { lbl : NC.createScatter( f'{f};{cfg}' ).xsect( ekin = E )
                   + NC.createAbsorption( f'{f};{cfg}' ).xsect( ekin = E )
                   for lbl, f in dyn() }

def palevsky():
    # Rows (T, E in eV, cross section in barn) of Palevsky (EXFOR 11782002).
    d = json.loads( inp( 'exfor_11782002.json' ).read_text() )['data']
    return [ np.array( x ) for x in d['data'] ]

def plot_exfor():
    # Below the Bragg cut-off: Palevsky at 300 to 1020K (polycrystalline),
    # with the calculated cross sections (and the rise from 300K, free of
    # temperature-independent small angle scattering), and polycrystalline
    # and pyrolytic samples at room temperature.
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 2, figsize = ( 7.6, 5.0 ),
                             layout = 'constrained' )
    T, E, y = palevsky()
    sel = E < 0.00155   # below the cut-off, as smeared by the resolution
    labels = [ lbl for lbl, _ in dyn() ]
    for j, t in enumerate( sorted( set( T ) ) ):
        m = sel & ( t == T )
        axs[0].plot( 1e3 * E[m], y[m], 'o', color = f'C{j}', ms = 3,
                     label = compare.measured( f'Palevsky, {t:g}K' ) )
        e = np.linspace( 0.0004, 0.00155, 40 )
        for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                                   strict = True ):
            xs = ( NC.createScatter( f'{f};temp={t}K' ).xsect( ekin = e )
                   + NC.createAbsorption( f'{f};temp={t}K' ).xsect(
                       ekin = e ) )
            axs[0].plot( 1e3 * e, xs, **dict( st, color = f'C{j}' ) )
            xm = ( NC.createScatter( f'{f};temp={t}K' ).xsect( ekin = E[m] )
                   + NC.createAbsorption( f'{f};temp={t}K' ).xsect(
                       ekin = E[m] ) )
            print( f'Palevsky {t:g}K, {lbl}: measured - calculated '
                   f'{np.mean( y[m] - xm ):.2f} b (mean of {m.sum()})' )
    axs[0].set_xlabel( 'Neutron energy [meV]' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_title( 'Below the Bragg cut-off (lines: candidates as in the '
                      'right panel)', fontsize = 7 )
    axs[0].legend( frameon = False, fontsize = 6 )
    for s, lbl in ( ( '14181002', 'Neill 1965, polycrystalline' ),
                    ( '13733003', 'Harvey 1982, reactor graphite' ),
                    ( '13761003', 'Harvey 1977, pyrolytic, c along beam' ),
                    ( '21149003', 'Egelstaff 1957, oriented, c along beam' ) ):
        E, y, *_ = compare.exfor( s )
        axs[1].plot( E, y, '.', ms = 2, label = compare.measured( lbl ) )
    e = np.geomspace( 1e-4, 1.0, 400 )
    for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                               strict = True ):
        for cfg, ls in ( ( '', '-' ), ( ';bragg=0', ':' ) ):
            xs = ( NC.createScatter( f'{f}{cfg}' ).xsect( ekin = e )
                   + NC.createAbsorption( f'{f}' ).xsect( ekin = e ) )
            axs[1].plot( e, xs, **dict( st, ls = ls ),
                         label = lbl if cfg == '' else None )
    axs[1].set_xscale( 'log' )
    axs[1].set_yscale( 'log' )
    axs[1].set_ylim( 0.1, 30 )
    axs[1].set_xlim( 1e-4, 1.0 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_title( 'Room temperature (dotted: bragg=0)', fontsize = 7 )
    fig.legend( *axs[1].get_legend_handles_labels(), frameon = False,
                fontsize = 6, loc = 'outside lower center', ncol = 2 )
    plots.save( fig, 'xs.svg' )

def summary():
    review.summary( [ ( 'old file (NCrystal stdlib)', inp( fn ) ),
                      *( ( lbl, f ) for lbl, f in dyn() ) ], [ 'C' ] )
    for k, r in phon().items():
        m = r['msd_axes']
        i = m['temperatures'].index( 293.15 )
        print( f'{k}: cell {r["cell"]}, imaginary modes {r["n_imaginary"]},'
               f' U11 {m["C1"]["U11"][i]:.4f}, U33 {m["C1"]["U33"][i]:.4f}'
               f' at 293.15K (C1), msd {r["elements"]["C"]["msd"]:.4f},'
               ' bands: largest second difference '
               + ', '.join( f'{n} {b["max_second_difference"]:.2f}'
                            for n, b in r['bands'].items() ) + ' THz' )
    for t1, t2, d33, l33, h33, d11, l11, h11 in ludsteck():
        line = ( f'Ludsteck {t1:g}-{t2:g}K: dU33 {d33:.4f} ({l33:.4f}-'
                 f'{h33:.4f}), dU11 {d11:.4f} ({l11:.4f}-{h11:.4f})' )
        for k, r in phon().items():
            m = r['msd_axes']
            i1, i2 = ( m['temperatures'].index( t ) for t in ( t1, t2 ) )
            line += ( f'; {k} {m["C1"]["U33"][i2] - m["C1"]["U33"][i1]:.4f},'
                      f' {m["C1"]["U11"][i2] - m["C1"]["U11"][i1]:.4f}' )
        print( line )
    u = produce.uij_measured()['C1']
    r = u[2] / u[0]
    for lbl, f in dyn():
        m = [ review.msd_at( f, t )['C'] for t in ( 300, 1150, 2150 ) ]
        print( f'{lbl}: U33 with the shape of the file at 300, 1150, 2150K: '
               + ', '.join( f'{3 * r * x / ( 2 + r ):.4f}' for x in m ) )
    print( 'Sound velocities from the measured elastic constants (km/s):',
           { k : round( x, 2 ) for k, x in sound().items() } )
    for k, r in phon().items():
        print( f'{k}: elastic constants from the acoustic branches at xi'
               ' 0.01 (1e11 dyn/cm2): ' + ', '.join(
                   f'{c} {x:.3g}' for c, x in elastic( r ).items() )
               + '; along c at Gamma and A (THz): ' + ', '.join(
                   f'{x:.3f}' for x in interlayer( r ) ) )

def elastic( r, density = 2.26 ):
    # C11, C66 (Gamma-M) and C33, C44 (Gamma-A) of a candidate, 1e11
    # dyn/cm2, from the slopes of its acoustic branches at xi 0.01 (the
    # three lowest along Gamma-A, the second and third lowest along
    # Gamma-M, the lowest being the bending branch).
    a, c = r['cell'][0], r['cell'][2]
    out = {}
    for name, b, names in ( ( 'Gamma-A', 1 / c, ( 'C44', 'C44', 'C33' ) ),
                            ( 'Gamma-M', 2 / ( 3**0.5 * a ),
                              ( None, 'C66', 'C11' ) ) ):
        d = r['bands'][name]
        i = d['xi'].index( 0.01 )
        f = sorted( br[i] for br in d['branches'] )
        for n, x in zip( names, f, strict = False ):
            if n:
                v = x * 1e12 / ( 0.01 * b * 1e10 )   # m/s
                out[n] = density * 1e3 * v**2 / 1e10
    return out

def interlayer( r ):
    # Frequencies along c (Gamma-A): at Gamma the shear (TO) and
    # compression (LO) modes, at A the two lowest distinct frequencies.
    d = r['bands']['Gamma-A']
    f0 = sorted( br[0] for br in d['branches'] )
    fa = sorted( { round( br[-1], 3 ) for br in d['branches'] } )
    return [ f0[3], f0[5], fa[0], fa[1] ]

validation = f"""\
# Validation of {fn} against measured total cross
# sections (polycrystalline graphite at 300 to 1020K, pyrolytic graphite),
# the heat capacity, the displacements from X-ray diffraction and the
# phonons measured by inelastic neutron scattering.

[[datafile]]
file = "{fn.replace( '.ncmat', '_nicklow.ncmat' )}"
label = "Nicklow model"
reason = "VDOS of the force model of Nicklow et al. 1972 (fitted to their \
measured phonons), for comparison: interlayer modes as measured and heat \
capacity within 14% of the measurements below 50K, but 13.7% low at 300K \
(in-plane modes too stiff)."
extra = true

[[datafile]]
file = "{fn.replace( '.ncmat', '_mp.ncmat' )}"
label = "Materials Project"
reason = "VDOS from the force constants of mp-48 of the Materials Project \
(PBE, no van der Waals binding, c = 7.08 Aa), for comparison: interlayer \
modes far too soft (heat capacity 40 to 70% high at 13 to 30K)."
extra = true

[[plot]]
kind = "total_xs"
title = "polycrystalline, below the Bragg cut-off, 300 to 1020K"
cfg = ["temp=300K", "temp=1020K"]
extra_cfg = ["temp=478K", "temp=720K"]
xmin = 3e-4
xmax = 3e-3
ymin = 0.2
ymax = 10
comment = "Measured minus calculated is about 0.2 to 0.5 barn at all \
temperatures, so the rise with temperature (inelastic scattering) is \
described, and the excess is not: small angle scattering from pores and \
coherent inelastic effects are candidates. Above 1.6 meV the measurement \
already shows the first Bragg edge, smeared by its resolution."

[[plot.data]]
exfor = "11782002"
extra_temperatures = [478, 720]

[[plot]]
kind = "total_xs"
title = "polycrystalline graphites at room temperature"
cfg = [""]
xmin = 1e-4
ymin = 0.1
comment = "Below the Bragg cut-off (1.8 meV) the samples differ by more \
than a factor 10, from small angle scattering on their pores and grains: \
only the shape of the edges and the cross section above 10 meV test the \
data file."

[[plot.data]]
exfor = "14181002"

[[plot.data]]
exfor = "13733003"

[[plot.data]]
exfor = "11359002"

[[plot.data]]
exfor = "11361002"
extra = true

[[plot.data]]
exfor = "23721003"
note = "nuclear graphite IG-43"
extra = true

[[plot.data]]
exfor = "23721004"
note = "isostatically pressed"
extra = true

[[plot.data]]
exfor = "23721005"
note = "nuclear graphite"
extra = true

[[plot]]
kind = "total_xs"
title = "pyrolytic and oriented samples"
cfg = ["", "bragg=0"]
xmin = 1e-4
ymin = 0.1
comment = "Pyrolytic graphite is a single crystal for c and a powder in \
the basal plane: compare with bragg=0 where no 00l reflection is met, \
and note that NCrystal's single crystal model (with lcaxis) is not used \
here."

[[plot.data]]
exfor = "13761003"
note = "pyrolytic, c along the beam"

[[plot.data]]
exfor = "21149003"
note = "oriented sample, c along the beam"
extra = true

[[plot.data]]
exfor = "21016002"
note = "pyrolytic, 2.24 g/cm3"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "A harmonic heat capacity (Cv) can not exceed the measured Cp: \
where it does, the phonon energies are too low. Below 50K Cv comes from \
the interlayer and bending modes, which set the displacements along c. \
The measurements are on polycrystalline Acheson graphite, up to 300K. \
The phonon spectrum of the data file gives a Cv 5 to 13% above the \
measured Cp from 25 to 70K and 1.5 to 5% above from 75 to 300K (where \
the points scatter by about 2%): it is somewhat too soft there."
xmin = 10
xmax = 300

[[plot.data]]
literature = "desorbo1953_graphite"
gamma = [2.5e-5, 2.5e-5]
gamma_reference = "10.1103/PhysRevB.5.4951"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
xmin = 5
xmax = 1000
comment = "Ueq of the X-ray refinement at 293K. Graphite is very \
anisotropic (U33 about 4.5 times U11 at 293K): the README of the \
material in ncrystal-dataprep compares U11 and U33 separately, also \
with changes measured up to 2150K."

[[plot.data]]
literature = "chen1978_graphite"
element = "C"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured spectrum of graphite with tabulated values \
is known to us: the dispersion plot compares the calculation behind the \
spectrum with the measured phonons."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-A", "Gamma-M", "Gamma-K"]
comment = "Phonons measured by Nicklow et al. 1972 on pyrolytic graphite \
(digitised from their Fig. 6), against the branches of the calculation \
behind the VDOS of {fn} (DFPT, LDA), of their force model and of \
mp-48. The sample is a powder in the basal plane: its in-plane phonons \
are shown on Gamma-M. TA and TO along [001] are the uncorrected maxima \
(the true TO at Gamma is about 1.35 THz). mp-48 has the c axis 5% too \
long and the interlayer modes much too soft."

[[plot.data]]
literature = "nicklow1972_graphite"

[[plot.data]]
literature = "ncrystal_dataprep_dfpt_graphite"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap, checked by eye."
vdos_of_cfg = ""

[[plot.data]]
literature = "nicklow1972_graphite_model"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap, checked by eye."
vdos_of_datafile = "{fn.replace( '.ncmat', '_nicklow.ncmat' )}"
extra = true

[[plot.data]]
literature = "materialsproject_mp48_graphite"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap, checked by eye."
vdos_of_datafile = "{fn.replace( '.ncmat', '_mp.ncmat' )}"
extra = true

[[plot.data]]
literature = "nicklow1972_graphite_sound"
"""

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

NICKLOW = ref( [ 'R.Nicklow', 'N.Wakabayashi', 'H.G.Smith' ],
               'Lattice dynamics of pyrolytic graphite',
               'Physical Review B 5 (1972) 4951-4962', 1972,
               '10.1103/PhysRevB.5.4951' )

OWN = { 'authors' : [ 'NCrystal developers' ], 'title' : 'Phonons of graphite,'
        ' DFPT calculation for C_sg194_pyrolytic_graphite.ncmat',
        'publication' : 'ncrystal-dataprep (materials/'
        'C_sg194_pyrolytic_graphite)', 'year' : 2026,
        'url' : 'https://github.com/tkittel/ncrystal-dataprep' }

def export_dispersion():
    # Branches of the candidates with force constants (one series per
    # branch, no labels), the phonons digitised from Fig. 6 of Nicklow et
    # al. (one series per branch, labelled), and lines of the measured sound
    # velocities near Gamma.
    d = phon()
    for key, ident, r, origin, extra in (
            ( 'dfpt', 'ncrystal_dataprep_dfpt_graphite', OWN,
              'Phonon branches of graphite calculated with phonopy from the'
              ' force constants of a DFPT calculation (Quantum ESPRESSO,'
              ' LDA, SG15 pseudopotential, cell relaxed in LDA: a = '
              f'{d["dfpt"]["cell"][0]:.4f}, c = {d["dfpt"]["cell"][2]:.4f}'
              ' Aa), the calculation behind the VDOS of the data file',
              { 'terms' : 'Apache-2.0', 'stated_at' :
                'https://github.com/tkittel/ncrystal-dataprep' } ),
            ( 'nicklow', 'nicklow1972_graphite_model', NICKLOW,
              'Phonon branches of graphite calculated with phonopy from the'
              ' fourth-neighbour axially symmetric force model of Table II'
              ' of the publication (fitted to their phonon frequencies of'
              ' pyrolytic graphite, a = 2.45, c = 6.70 Aa)', {} ),
            ( 'mp', 'materialsproject_mp48_graphite', ref(
                [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                  'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                  'K.A.Persson' ], 'Commentary: The Materials Project: A'
                ' materials genome approach to accelerating materials'
                ' innovation', 'APL Materials 1 (2013) 011002', 2013,
                '10.1063/1.4812323' ),
              'Phonon branches of graphite calculated with phonopy from the'
              ' force constants of the Materials Project (PBE, pheasy, c ='
              ' 7.08 Aa), entry mp-48,'
              ' https://www.materialsproject.org/materials/mp-48',
              { 'terms' : 'CC-BY-4.0', 'stated_at' :
                'https://next-gen.materialsproject.org/about/terms' } ) ):
        series = [ { 'direction' : name, 'xi' : b['xi'],
                     'frequency_THz' : [ x + 0.0 for x in f ] }
                   for name, b in d[key]['bands'].items()
                   for f in b['branches'] ]
        compare.export_literature(
            ident, r, origin + ', along Gamma-A [0,0,xi], Gamma-M [xi,0,0]'
            ' and Gamma-K [xi,xi,0] (reciprocal units of the hexagonal'
            ' cell), xi in steps of 0.01, one series per branch, followed'
            ' through crossings by the overlap of the eigenvectors at'
            ' neighbouring wave vectors.', 'dispersion', series,
            calculated = True, **extra )
    pts = fig6()
    series = []
    for direc, name in ( ( 'Gamma-A', 'Gamma-A' ), ( 'basal', 'Gamma-M' ) ):
        for br in dict.fromkeys( p['branch'] for p in pts
                                 if p['direction'] == direc ):
            sel = sorted( ( p for p in pts if p['direction'] == direc
                            and p['branch'] == br ), key = lambda p: p['xi'] )
            ser = { 'direction' : name, 'branch' : br,
                    'xi' : [ p['xi'] for p in sel ],
                    'frequency_THz' : [ p['f'] for p in sel ] }
            if any( p['df'] for p in sel ):
                ser['frequency_err_THz'] = [ p['df'] or 0.0 for p in sel ]
            series.append( ser )
    compare.export_literature(
        'nicklow1972_graphite', NICKLOW,
        'Phonon frequencies of pyrolytic graphite (c axes aligned within'
        ' about 0.4 deg, a axes random) measured by inelastic neutron'
        ' scattering, digitised from Fig. 6 of the publication (by a script'
        ' from the page scan, frequencies to about 0.02 THz). Along [001]'
        ' (Gamma-A): LA, LO, TA, TO, the TA and TO as uncorrected positions'
        ' of the intensity maxima (the true TO at Gamma is about 1.35 THz,'
        ' the point 1.49). In the basal plane (shown on Gamma-M, as plotted'
        ' in the publication; the direction in the plane is not defined'
        ' for this sample): TA_perp and TO_perp (displacements along c) and'
        ' L, the longitudinal branches (LA and LO, not separated in the'
        ' figure). Uncertainties: half the vertical bar where the figure'
        ' has one, else 0. Left out: the horizontal bars (widths of the'
        ' neutron groups in xi) and a point at M near 14 THz.',
        'dispersion', series )
    v = sound()
    rl = { 'Gamma-A' : 1 / 6.711, 'Gamma-M' : 2 / ( 3**0.5 * 2.464 ),
           'Gamma-K' : 2 / 2.464 }
    xi = [ 0.0, 0.05, 0.1 ]
    series = [ { 'direction' : n, 'xi' : xi, 'frequency_THz' : [ round(
                     v[c] * 1e3 * 1e10 * x * rl[n] * 1e-12, 4 ) for x in xi ] }
               for n, cs in ( ( 'Gamma-A', ( 'C33', 'C44' ) ),
                              ( 'Gamma-M', ( 'C11', 'C66' ) ),
                              ( 'Gamma-K', ( 'C11', 'C66' ) ) )
               for c in cs ]
    compare.export_literature(
        'nicklow1972_graphite_sound', NICKLOW,
        'Acoustic branches near Gamma from the elastic constants measured by'
        ' the velocity of sound (E. S. Seldin, Table III of the publication:'
        ' C11 106, C33 3.65, C44 0.40, C66 44 in 1e11 dyn/cm2) and a density'
        ' of 2.26 g/cm3: frequency = v xi |b|, along c LA (C33) and TA'
        ' (C44), in the basal plane LA (C11) and TA (C66). Only near'
        ' Gamma (xi up to 0.1), where the branches are linear: the bending'
        ' branch in the basal plane is not.', 'dispersion', series,
        calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the data files of the other
    # candidates.
    d = matutils.subdir( 'results' ) / 'datalib' / 'validation'
    ( d / 'datafiles' ).mkdir( parents = True, exist_ok = True )
    ( d / fn.replace( '.ncmat', '.toml' ) ).write_text( validation )
    for k in ( 'nicklow', 'mp' ):
        compare.export_datafile( fn.replace( '.ncmat', f'_{k}.ncmat' ) )
    export_dispersion()
    T, cp = produce.desorbo()
    compare.export_literature(
        'desorbo1953_graphite', ref(
            [ 'W.DeSorbo', 'W.W.Tyler' ], 'The specific heat of graphite from'
            ' 13 to 300 K', 'Journal of Chemical Physics 21 (1953)'
            ' 1660-1663', 1953, '10.1063/1.1698640' ),
        'Specific heat of high-purity polycrystalline Acheson graphite'
        ' (grade CS, crystallite size about 230 Aa along c), all measured'
        ' points of Table I of the publication, converted with 1 cal ='
        ' 4.184 J. Stated accuracy: 2 to 3% in the liquid hydrogen region,'
        ' about 0.1% above. Nothing is left out: the smoothed values of'
        ' Table II follow the points.',
        'heat_capacity', [ { 'temperatures_K' : [ float( x ) for x in T ],
                             'cp_J_per_K_mol' : [ round( float( x ), 5 )
                                                  for x in cp ] } ] )
    compare.export_literature(
        'chen1978_graphite', ref(
            [ 'R.Chen', 'P.Trucano' ], 'Comparisons of atomic thermal motions'
            ' for graphite at 300 K based on X-ray, neutron, and'
            ' phonon-spectrum data', 'Acta Crystallographica A34 (1978)'
            ' 979-982', 1978, '10.1107/S0567739478002004' ),
        'Mean squared displacement (Ueq = (2 U11 + U33)/3, mean of the two'
        ' sites) of C in graphite, from the X-ray charge density refinement'
        ' with extinction corrections of Chen, Trucano and Stewart (Acta'
        ' Cryst. A33 (1977) 823, Mo K-alpha, natural single crystal, 293 K,'
        ' no correction for thermal diffuse scattering), as given in Table 1'
        ' of the publication at "300 K" (U11 0.0030 and 0.0033, U33 0.0140'
        ' Aa2). Left out: the refinement without extinction corrections (U33'
        ' 1 to 2% lower), the neutron refinement of Trucano and Chen 1975'
        ' (U11 fixed, temperature not stated), and values derived from Debye'
        ' temperatures.',
        'msd', [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ round(
            produce.ueq(), 5 ) ] } ] )

def main():
    structures()
    check_uij()
    plot_vdos()
    plot_heatcapacity()
    plot_msd()
    plot_dispersion()
    plot_exfor()
    summary()
    datalib()

if __name__ == '__main__':
    main()
