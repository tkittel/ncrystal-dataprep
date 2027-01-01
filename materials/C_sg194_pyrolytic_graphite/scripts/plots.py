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
MP = compare.candidate( 'Materials Project mp-48 (pheasy)' )
cifs = ( ( 'COD 9011577 (Trucano 1975, neutron)', 'cod_9011577.cif' ),
         ( 'COD 9000046 (Fmmm setting)', 'cod_9000046.cif' ),
         ( 'COD 9008569 (Wyckoff, P6_3mc)', 'cod_9008569.cif' ),
         ( 'COD 1200017 (1924, P6_3mc)', 'cod_1200017.cif' ),
         ( 'mp-48 (relaxed)', 'mp-48.cif' ) )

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

def table( f ):
    # Rows of a CSV file of input/ (comment lines skipped), as dicts.
    return list( csv.DictReader( line for line in inp( f ).read_text()
                                 .splitlines() if not line.startswith( '#' ) ) )

MOLAR = 12.011e-3   # kg/mol

def desorbo_smooth():
    # Table II of DeSorbo and Tyler: T, Cp and S (J/(K mol)).
    r = table( 'desorbo1953_table2.csv' )
    return ( np.array( [ float( x['T'] ) for x in r ] ),
             4.184 * np.array( [ float( x['Cp'] ) for x in r ] ),
             4.184 * np.array( [ float( x['S'] ) for x in r ] ) )

def pavlov():
    # {table: (T, Cp in J/(K mol))} of Pavlov et al. (Tables A1, A2).
    r = table( 'pavlov2020_tables_a1_a2.csv' )
    return { t : tuple( np.array( v ) for v in zip( *sorted(
        ( float( x['T'] ), MOLAR * float( x['cp'] ) ) for x in r
        if x['table'] == t ), strict = True ) ) for t in ( 'A1', 'A2' ) }

def razouk():
    # T and Cp (J/(K mol)) digitised from Fig. 9 of Razouk et al.
    r = table( 'razouk2021_fig9.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             1e3 * MOLAR * np.array( [ float( x['cp_J_per_g_K'] )
                                       for x in r ] ) )

def picard():
    # T, Cp and its uncertainty (J/(K mol)) of Eq. (17) of Picard et al.,
    # at the ends and the middle of the range measured.
    r = table( 'picard2006_eq17.csv' )[0]
    a, b, t0, u, t1, t2 = ( float( r[k] ) for k in ( 'a', 'b', 'T0', 'u',
                                                       'Tmin', 'Tmax' ) )
    T = np.array( [ t1, t0, t2 ] )
    return T, MOLAR * ( a + b * ( T - t0 ) ), MOLAR * u * np.ones( 3 )

def alqasir():
    # Energies (meV) and the measured VDOS (1/meV) of Al-Qasir et al.
    r = table( 'alqasir2021_fig4.csv' )
    return ( np.array( [ float( x['E_meV'] ) for x in r ] ),
             np.array( [ float( x['pdos_per_meV'] ) for x in r ] ) )

def alqasir_curve():
    # The measured VDOS as a curve from E=0 (eV, normalised), as E^2 below
    # the first point, for heat capacities and entropies.
    E, g = alqasir()
    x = np.linspace( E[0], E[-1], 400 )
    return compare.full_curve( ( 1e-3 * E[0], 1e-3 * E[-1] ),
                               np.interp( x, E, g ) )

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
    Em, gm = alqasir()
    axs[0].plot( Em, 1e3 * gm, 'k.', ms = 2, label = compare.measured(
        'Al-Qasir et al. 2021, nuclear graphite PGA, room temperature (INS,'
        ' digitised)' ) )
    axs[0].set_ylabel( 'VDOS [1/eV]' )
    axs[0].set_xlim( 0, 210 )
    fig.legend( *axs[0].get_legend_handles_labels(), frameon = False,
                fontsize = 6.5, loc = 'outside lower center', ncol = 2 )
    ins = axs[0].inset_axes( [ 0.08, 0.45, 0.35, 0.5 ] )
    for ( _, f ), st in zip( dyn(), compare.styles( labels ),
                             strict = True ):
        E, g = compare.full_vdos( f, 'C' )
        ins.plot( 1e3 * E, g, **st )
    ins.plot( Em, 1e3 * gm, 'k.', ms = 2 )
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
    # 3000K, with the measurements above room temperature (Picard et al.,
    # Pavlov et al., Razouk et al.) against NIST-JANAF too. Printed: Cv/Cp-1
    # at a few points.
    plt = plots.plt()
    T, cp = produce.desorbo()
    cpl = cp - produce.GAMMA * T
    jT, jcp, _ = compare.janaf( 'C-002', tmax = 3000 )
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
            if t in ( 298.15, 500, 1000, 1500, 2000, 3000 ) ) )
    def jan( t ):
        return np.interp( t, jT, jcp )
    for ( t, c ), mk, lbl in (
            ( picard()[:2], 'D', 'Picard et al. 2006 (BIPM), 292-298K' ),
            ( pavlov()['A1'], 'o', 'Pavlov et al. 2020, IM1-24, Table A1' ),
            ( pavlov()['A2'], 's', 'Pavlov et al. 2020, IM1-24, Table A2' ),
            ( razouk(), '^', 'Razouk et al. 2021, IG210 (fit, digitised)' ) ):
        axs[1].plot( t, 100 * ( c / jan( t ) - 1 ), 'k' + mk, ms = 3,
                     mfc = 'none', label = compare.measured( lbl ) )
        print( f'{lbl}: measured/NIST-JANAF-1 ' + ', '.join(
            f'{x:g}K {100 * ( y / jan( x ) - 1 ):+.1f}%' for x, y in zip(
                t, c, strict = True ) ) )
    Ts, cps, _ = desorbo_smooth()
    m = Ts >= 100
    axs[1].plot( Ts[m], 100 * ( cps[m] / jan( Ts[m] ) - 1 ), 'k+', ms = 4,
                 label = compare.measured( 'DeSorbo and Tyler 1953, Table II'
                                           ' (smoothed)' ) )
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
    axs[1].set_xlim( 100, 3000 )
    axs[1].set_ylabel( 'Cv / Cp(NIST-JANAF) - 1, measured Cp / NIST-JANAF -'
                       ' 1 [%]', fontsize = 7 )
    axs[1].set_title( 'Against NIST-JANAF C-002 (evaluation, Cp - Cv not'
                      ' removed)', fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_entropy():
    # Harmonic entropy of the candidates and of the measured VDOS (Al-Qasir
    # et al.) against the calorimetric entropy of DeSorbo and Tyler (Table
    # II, from 50K) and NIST-JANAF (to 3000K), electronic part gamma T
    # removed. Printed: S/S-1 at a few temperatures.
    plt = plots.plt()
    T, _, S = desorbo_smooth()
    m = T >= 50
    T, S = T[m], S[m] - produce.GAMMA * T[m]
    jT, _, jS = compare.janaf( 'C-002', tmin = 100, tmax = 3000 )
    jS = jS - produce.GAMMA * jT
    fig, axs = plt.subplots( 1, 2, figsize = ( 7.6, 4.4 ),
                             layout = 'constrained' )
    labels = [ lbl for lbl, _ in dyn() ]
    meas = compare.measured( 'VDOS of Al-Qasir et al. 2021 (INS, PGA)' )
    curves = [ ( lbl, lambda t, f = f: compare.entropy_file( f, t ) )
               for lbl, f in dyn() ]
    curves.append( ( meas, lambda t: np.array(
        [ compare.entropy( *alqasir_curve(), x ) for x in t ] ) ) )
    for ( lbl, fs ), st in zip( curves, [ *compare.styles( labels ),
            { 'color' : 'k', 'lw' : 0.8, 'ls' : ':' } ], strict = True ):
        r = fs( T ) / S - 1
        rj = fs( jT ) / jS - 1
        axs[0].plot( T, 100 * r, marker = 'o', ms = 2, label = lbl, **st )
        axs[1].plot( jT, 100 * rj, **st )
        print( f'{lbl}: S/S-1 (DeSorbo, Table II) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if t in ( 50, 100, 200, 298.16 ) ) + '; (NIST-JANAF) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( jT, rj, strict = True )
            if t in ( 298.15, 500, 1000, 2000, 3000 ) ) )
    for ax in axs:
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.set_xlabel( 'Temperature [K]' )
    # S(298.16K) to 0.005 cal/(K mol) (0.4%), 0.004 of it extrapolated
    # below 13K:
    axs[0].fill_between( T, -100 * 0.005 * 4.184 / S, 100 * 0.005 * 4.184 / S,
                         color = '0.85', lw = 0 )
    axs[0].set_xlim( 50, 300 )
    axs[0].set_ylim( -30, 30 )
    axs[0].set_ylabel( 'S / S(measured) - 1 [%]' )
    axs[0].set_title( compare.measured( 'DeSorbo and Tyler 1953, Table II' ),
                      fontsize = 7 )
    axs[1].set_ylim( -8, 8 )
    axs[1].set_xlim( 100, 3000 )
    axs[1].set_title( 'NIST-JANAF C-002 (evaluation of calorimetry)',
                      fontsize = 7 )
    fig.legend( *axs[0].get_legend_handles_labels(), frameon = False,
                fontsize = 6, loc = 'outside lower center', ncol = 2 )
    plots.save( fig, 'entropy.svg' )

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

# Sound velocities and their uncertainties (km/s) along c (LA from C33, TA
# from C44) and in the basal plane (LA from C11, TA from C66) of the
# measured elastic constants (Table III of Nicklow et al.), for the slopes
# of the acoustic branches.
def sound( density = 2.26 ):
    rows = [ line.split( ',' ) for line in inp( 'nicklow1972_table3.csv' )
             .read_text().splitlines() if line[:1] == 'C' and line[1:2]
             .isdigit() ]
    out = {}
    for r in rows:
        v = ( float( r[3] ) * 1e10 / ( density * 1e3 ) )**0.5 * 1e-3
        out[r[0]] = ( v, 0.5 * v * float( r[4] ) / float( r[3] ) )
    return out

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

# Energies (meV) of the B2g and E2g optical modes at Gamma measured by Mohr
# et al. (2007, inelastic X-ray scattering, text of Section III).
MOHR = ( 107.6, 196.0 )
MEV_PER_THZ = 4.135667696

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
                ax.plot( xi, v[cc][0] * 1e3 * 1e10 * k * 1e-12, 'k:',
                         lw = 0.8,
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
                ax.plot( [ 0, 0 ], [ e / MEV_PER_THZ for e in MOHR ],
                         'kD', ms = 4, mfc = 'none',
                         label = compare.measured( 'Mohr 2007 (IXS): B2g, '
                                                   'E2g at Gamma' )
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
        cfg = ';bragg=0' if s in ( '13761003', '21149003' ) else ''
        for clbl, f in dyn():
            xs = ( NC.createScatter( f'{f}{cfg}' ).xsect( ekin = E )
                   + NC.createAbsorption( f ).xsect( ekin = E ) )
            r = [ f'{lo:g}-{hi:g}eV {np.median( xs[m] / y[m] ) - 1:+.1%}'
                  for lo, hi in ( ( 0.002, 0.01 ), ( 0.01, 0.1 ),
                                  ( 0.1, 1.0 ) )
                  for m in [ ( lo <= E ) & ( hi > E ) ] if m.sum() > 2 ]
            print( f'{lbl} ({s}{cfg}), {clbl}: calculated/measured - 1'
                   f' (median) ' + ', '.join( r ) )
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
    for t1, t2, d33, l33, h33, d11, l11, h11 in ludsteck():
        if t1 == 300:
            print( f'Ludsteck 300-{t2:g}K: dUeq {( 2 * d11 + d33 ) / 3:.4f}'
                   f' ({( 2 * l11 + l33 ) / 3:.4f}-'
                   f'{( 2 * h11 + h33 ) / 3:.4f})' )
    for lbl, f in dyn():
        m = { t : review.msd_at( f, t )['C'] for t in ( 300, 1150, 1750,
                                                        2150 ) }
        print( f'{lbl}: rise of Ueq (dU11 with the shape of the file) from'
               ' 300K to 1150, 1750, 2150K: ' + ', '.join(
                   f'{m[t] - m[300]:.4f}'
                   f' ({3 * ( m[t] - m[300] ) / ( 2 + r ):.4f})'
                   for t in ( 1150, 1750, 2150 ) ) )
    for lbl, f in dyn():
        m = [ review.msd_at( f, t )['C'] for t in ( 300, 1150, 2150 ) ]
        print( f'{lbl}: U33 with the shape of the file at 300, 1150, 2150K: '
               + ', '.join( f'{3 * r * x / ( 2 + r ):.4f}' for x in m ) )
    for lbl, f in dyn():
        for t in ( 293.15, 300 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            st = info.atominfos[0].sites
            print( f'{lbl}: U11, U33 of the sites at {t:g}K (NCrystal): '
                   + ', '.join( f'{x["uij"][0]:.4f} {x["uij"][2]:.4f}'
                                for x in st ) )
    print( 'Sound velocities from the measured elastic constants (km/s):',
           { k : round( x[0], 2 ) for k, x in sound().items() } )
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
# heat capacities to 3000K, entropies, displacements from diffraction, the
# VDOS and the phonons measured by inelastic neutron and X-ray scattering,
# and sound velocities.

[[datafile]]
file = "{fn.replace( '.ncmat', '_nicklow.ncmat' )}"
label = "Nicklow model"
reason = "VDOS of the force model of Nicklow et al. 1972 (fitted to their \
measured phonons), for comparison: interlayer modes as measured and heat \
capacity within 8% of the measurements at 24 to 100K (8 to 26% low at 13 \
to 23K), but 13.7% low at 300K (in-plane modes too stiff)."
extra = true

[[datafile]]
file = "{fn.replace( '.ncmat', '_mp.ncmat' )}"
label = "Materials Project"
reason = "VDOS from the force constants of mp-48 of the Materials Project \
(pheasy, no van der Waals binding, c = 7.08 Aa), for comparison: interlayer \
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
comment = "Measured minus calculated is 0.1 to 0.7 barn at all four \
temperatures (medians 0.25 to 0.47 barn), so the rise with temperature \
(inelastic scattering) is described, and the excess is not: small angle \
scattering from pores and coherent inelastic effects are candidates. Above \
1.6 meV the measurement already shows the first Bragg edge, smeared by its \
resolution."

[[plot.data]]
exfor = "11782002"
extra_temperatures = [478, 720]

[[plot]]
kind = "total_xs"
title = "polycrystalline graphites at room temperature"
cfg = [""]
xmin = 1e-4
ymin = 0.1
comment = "Below the Bragg cut-off (1.8 meV) small angle scattering on pores \
and grains adds 1 to 17 b to the 0.3 b of the curve, depending on the \
sample: only the shape of the edges and the cross section above 10 meV test \
the data file. Neill 1965 and Walton et al. 1960 are 6 and 4% above the \
curve from 2 to 30 meV (medians). The nuclear graphite IG-43 of Robledo et \
al. 2020 has small angle scattering up to 10 meV, and is within 1% of the \
curve from 30 meV to 10 eV (median). On request: Harvey et al. 1982, whose \
small angle scattering reaches 30 meV, the two other graphites of Robledo et \
al., within 0.3% of IG-43 above 30 meV (median), and Havens 1952 (0.06 to 9 \
eV)."

[[plot.data]]
exfor = "14181002"

[[plot.data]]
exfor = "13733003"
extra = true

[[plot.data]]
exfor = "11359002"

[[plot.data]]
exfor = "11361002"
extra = true

[[plot.data]]
exfor = "23721003"
note = "nuclear graphite IG-43"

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
comment = "Pyrolytic graphite has its c axes aligned and its basal planes at \
random about them. With the beam along c, each reflection is met at one \
wavelength only and shows as a peak, the 00l reflections in backscattering \
(004 at 3.36 Aa). From 6.0 to 7.0 meV, below the first peak, Harvey and \
Smith 1977 measured 0.38 b on average (0.14 b uncertainty per point), close \
to the 0.30 b of the curve without Bragg diffraction (bragg=0) and far below \
the 4 b of a powder. NCrystal's single crystal model (lcaxis) is not used in \
this plot. On request: Egelstaff 1957, an oriented sample that scatters as a \
powder (2.5% below the powder curve above 5 meV, median), and Steyerl and \
Truestedt 1974, with two points in the plot range."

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
The measurements are on polycrystalline Acheson graphite (DeSorbo and \
Tyler) and on an ultra-pure graphite near room temperature (Picard et \
al., 1.5% higher: graphites differ by about that much). {fn} is \
up to 16% below Cp at 13 to 20K, above it at 21 to 94K (by 5 to 14% at 24 \
to 70K, as its compression modes are 5 to 7% low) and within -1 to +6% \
at 100 to 300K."
xmin = 10
xmax = 300

[[plot.data]]
literature = "desorbo1953_graphite"
gamma = [2.5e-5, 2.5e-5]
gamma_reference = "10.1103/PhysRevB.5.4951"

[[plot.data]]
literature = "picard2006_graphite"
gamma = [2.5e-5, 2.5e-5]
gamma_reference = "10.1103/PhysRevB.5.4951"

[[plot.from_vdos]]
vdos = [ {{ literature = "alqasir2021_graphite", element = "C" }} ]
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity, high temperatures"
cfg = [""]
comment = "Graphite in reactors. Above about 500K phonon spectra of \
graphite from different calculations give Cv within 1% of each other, so \
these data can not tell them apart: Cp exceeds Cv by Cp - Cv (thermal \
expansion) and by anharmonic terms, and the graphites measured differ by \
more than that \
(nuclear graphites IM1-24 and IG210 3 to 11% below NIST-JANAF at 1300 \
to 2200K). NIST-JANAF is an evaluation of drop calorimetry and pulse \
heating, shown as calculated. {fn} is 1.8% below it at 500K and \
5.1% at 2000K."
xmin = 300
xmax = 3000

[[plot.data]]
literature = "janaf_c002_graphite"
gamma = [2.5e-5, 2.5e-5]
gamma_reference = "10.1103/PhysRevB.5.4951"

[[plot.data]]
literature = "pavlov2020_graphite"
gamma = [2.5e-5, 2.5e-5]
gamma_reference = "10.1103/PhysRevB.5.4951"

[[plot.data]]
literature = "razouk2021_graphite"
gamma = [2.5e-5, 2.5e-5]
gamma_reference = "10.1103/PhysRevB.5.4951"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The calorimetric entropy integrates Cp/T from 0K, so it \
tests the phonon energies up to each temperature, without a Cp - Cv \
correction near room temperature. {fn} gives 1.4 to 4.6% more \
than measured at 50 to 300K (uncertainty 0.4% at 298K)."
xmin = 50
xmax = 300

[[plot.data]]
literature = "desorbo1953_graphite_entropy"
gamma = [2.5e-5, 2.5e-5]
gamma_reference = "10.1103/PhysRevB.5.4951"

[[plot.from_vdos]]
vdos = [ {{ literature = "alqasir2021_graphite", element = "C" }} ]
extra = true

[[plot]]
kind = "entropy"
title = "entropy, high temperatures"
cfg = [""]
comment = "NIST-JANAF (an evaluation of calorimetry, shown as \
calculated). Above room temperature the harmonic entropy falls below \
the measured one as the phonons soften with thermal expansion: the \
entropies of the phonon spectra from different calculations differ by \
under 2% above 1000K. \
{fn}: +0.3% at 500K, -2.1% at 2000K."
xmin = 300
xmax = 3000

[[plot.data]]
literature = "janaf_c002_graphite_entropy"
gamma = [2.5e-5, 2.5e-5]
gamma_reference = "10.1103/PhysRevB.5.4951"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Ueq of the X-ray refinement at 293K, and on request the rise \
measured by neutron diffraction up to 2150K (Ludsteck) added to it. \
Ludsteck subtracted a background interpolated from the wings of each \
reflection, so thermal diffuse scattering is only partly removed, which \
lowers the measured rise by an unknown amount. Chen and Trucano 1978 note \
that the core scattering factors of the X-ray refinement tend to give too \
large displacements, so its Ueq may be an upper estimate. Graphite is \
very anisotropic (measured U33 about 4.5 times U11 at 293K): this plot \
shows only Ueq, U11 and U33 are in the plot of anisotropic displacements. \
C_sg194_pyrolytic_graphite.ncmat is 16% above Ueq at 293K: the phonons of \
its calculation give too large displacements along c (U33 0.020 against \
0.014 Aa^2), as its bending modes near Gamma are too low. Its rise from \
300K to 1150, 1750 and 2150K (0.0196, 0.0338, 0.0432 Aa^2) is 24 to 48% \
above the upper ends of the measured rise (0.0137, 0.0228, 0.0347 Aa^2), \
where the VDOS of ENDF/B-VIII.0 gives 0.0138, 0.0239 and 0.0307 Aa^2."
xmin = 5
xmax = 2200

[[plot.data]]
literature = "chen1978_graphite"
element = "C"

[[plot.data]]
literature = "ludsteck1972_graphite"
element = "C"
extra = true

[[plot]]
kind = "uij"
title = "anisotropic displacements"
cfg = [""]
comment = "U11 (in the basal plane) and U33 (along c) of the two sites, \
against the X-ray refinement at 293K (U11 0.0030 and 0.0033, U33 0.0140 \
Aa^2) and, on request, U33 of the neutron refinement of Trucano and Chen \
(0.016 and 0.017 Aa^2, temperature not stated, U11 not refined). \
NCrystal scales the uij shape of the file, that of the X-ray refinement, \
to the mean squared displacement of the VDOS, so at 293K both components \
are 14 to 18% above the X-ray values (U33 0.0165 and 0.0160 Aa^2). On \
request, the displacements per direction from the phonons of the DFPT \
calculation behind the VDOS: U11 0.0027, 10 to 18% below the measured \
values, but U33 0.020 Aa^2, 44% above. The \
excess is along c: the bending branch of the calculation, interpolated \
from a 12x12x2 grid of wave vectors, is 11 to 37% too low below xi = 0.1 \
(see the phonon dispersion), and modes below 1 meV give a quarter of \
its U33."
xmin = 5
xmax = 500
max_shown = 8
max_shown_reason = "Two sites with U11 and U33 each: four curves and \
the four measured values."

[[plot.data]]
literature = "chen1978_graphite_uij"

[[plot.data]]
literature = "trucano1975_graphite_uij"
extra = true

[[plot.data]]
literature = "ncrystal_dataprep_dfpt_graphite_uij"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
comment = "Measured on the nuclear graphite PGA by inelastic neutron \
scattering, with the resolution deconvolved. Its low-energy part is too \
high (its heat capacity is 20 to 30% above the measured Cp at 13 to \
50K), so the position of the first peak (interlayer modes, 15.3 meV) is \
the clearest test: 14.5 meV in {fn}."

[[plot.data]]
literature = "alqasir2021_graphite"
element = "C"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-A", "Gamma-M", "Gamma-K"]
direction_vectors = {{ "Gamma-A" = [0, 0, 1], "Gamma-M" = [1, 0, 0], \
"Gamma-K" = [1, 1, 0] }}
comment = "Phonons measured by Nicklow et al. 1972 on pyrolytic graphite \
(digitised from their Fig. 6), against the branches of the calculation \
behind the VDOS of {fn} (DFPT, LDA), of their force model and of \
mp-48. The sample is a powder in the basal plane: its in-plane phonons \
are shown on Gamma-M. TA and TO along [001] are the uncorrected maxima. \
At Gamma: the TO mode along [001] corrected for resolution (1.35 THz), \
and the B2g and E2g optical modes measured by inelastic X-ray \
scattering (Mohr et al., 107.6 and 196.0 meV, DFPT 109 to 110 and 197 \
meV, the force model of Nicklow et al. 172 meV for B2g). Lines from \
Gamma: sound velocities from the measured elastic constants. mp-48 has \
the c axis 5% too long and the interlayer modes much too soft. The DFPT \
bending branch is 11 to 37% too low near Gamma (below xi = 0.1)."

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

[[plot.data]]
literature = "mohr2007_graphite"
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
        'url' : 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
        'materials/C_sg194_pyrolytic_graphite/README.md#own-calculation' }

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
              ' LDA, PAW pseudopotential made with the pslibrary 1.0.0'
              ' recipe, cell relaxed in LDA: a = '
              f'{d["dfpt"]["cell"][0]:.4f}, c = {d["dfpt"]["cell"][2]:.4f}'
              ' Aa), the calculation behind the VDOS of the data file. How'
              ' it was done: the section Own calculation of the reference',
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
              ' force constants of the Materials Project (pheasy, c ='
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
    series.append( { 'direction' : 'Gamma', 'branch' : 'TO', 'method' :
                     'neutron', 'xi' : [ 0.0 ], 'frequency_THz' : [ 1.35 ] } )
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
        ' neutron groups in xi) and a point at M near 14 THz. At Gamma: the'
        ' TO mode along [001] (the E2g shear mode of the layers) after'
        ' correction for the resolution and the spread of the c axes, about'
        ' 1.35 THz (text and appendix of the publication).',
        'dispersion', series )
    v = sound()
    series = [ { 'direction' : n, 'branch' : br, 'velocity_m_per_s' : round(
                     1e3 * v[c][0] ), 'velocity_err_m_per_s' : round(
                     1e3 * v[c][1] ), 'method' : 'elastic constants' }
               for n, cs in ( ( 'Gamma-A', ( 'C33', 'C44' ) ),
                              ( 'Gamma-M', ( 'C11', 'C66' ) ),
                              ( 'Gamma-K', ( 'C11', 'C66' ) ) )
               for br, c in zip( ( 'LA', 'TA' ), cs, strict = True ) ]
    compare.export_literature(
        'nicklow1972_graphite_sound', NICKLOW,
        'Sound velocities of pyrolytic graphite from the elastic constants'
        ' measured by the velocity of sound (E. S. Seldin, Table III of the'
        ' publication: C11 106(2), C33 3.65(10), C44 0.40(4), C66 44(2) in'
        ' 1e11 dyn/cm2), v = (C/density)^(1/2) with a density of 2.26 g/cm3'
        ' (that of the samples measured is not given): along c LA (C33) and'
        ' TA (C44), in the basal plane LA (C11) and TA (C66, polarised in'
        ' the plane), the same along Gamma-M and Gamma-K (hexagonal'
        ' symmetry). Uncertainties from those of the elastic constants. The'
        ' bending branch in the basal plane (polarised along c) is linear'
        ' only very close to Gamma, with the velocity of C44.',
        'sound_velocity', series )
    compare.export_literature(
        'mohr2007_graphite', ref(
            [ 'M.Mohr', 'J.Maultzsch', 'E.Dobardzic', 'S.Reich',
              'I.Milosevic', 'M.Damnjanovic', 'A.Bosak', 'M.Krisch',
              'C.Thomsen' ], 'Phonon dispersion of graphite by inelastic'
            ' x-ray scattering', 'Physical Review B 76 (2007) 035439', 2007,
            '10.1103/PhysRevB.76.035439' ),
        'Energies of the optical modes at the zone centre of graphite'
        ' measured by inelastic X-ray scattering (ESRF ID28, resolution 3.0'
        ' meV) on a single crystal grain of a natural graphite flake, as'
        ' stated in the text: the in-plane E2g mode at 196.0 meV (1581'
        ' cm^-1) and the out-of-plane B2g mode at 107.6 meV (868 cm^-1).'
        ' The measured branches away from Gamma are shown in figures only.',
        'dispersion', [ { 'direction' : 'Gamma', 'branch' : b, 'xi' : [ 0.0 ],
                          'energy_meV' : [ e ] }
                        for b, e in zip( ( 'B2g', 'E2g' ), MOHR,
                                         strict = True ) ],
        internal_note = 'Values from the text of the arXiv version'
        ' (0705.2418v1), Section III.' )

def esd( x ):
    # Value and esd of a number written as 0.0140(3).
    v, _, e = x.rstrip( ')' ).partition( '(' )
    n = len( v.split( '.' )[1] )
    return float( v ), round( int( e ) * 10**-n, n )

def export_uij():
    # U11 and U33 of each site: the X-ray refinement with extinction
    # corrections at 293K (Table 1 of Chen and Trucano 1978), U33 of the
    # neutron refinement in P6_3/mmc of Trucano and Chen 1975, and those of
    # the phonons of the DFPT calculation (phonopy, up to 500K).
    pos = { s : [ float( x ) for x in p ] for s, p in produce.sites.items() }
    rows = { r['site'] : r for r in table( 'chen1978_table1.csv' )
             if r['source'] == 'Chen 1977 with extinction' }
    series = [ { 'site' : 'C', 'position' : pos[s], 'component' : c,
                 'temperatures_K' : [ 293.0 ], 'uij_AA2' : [ esd( r[c] )[0] ],
                 'uij_err_AA2' : [ esd( r[c] )[1] ] }
               for s, r in rows.items() for c in ( 'U11', 'U33' ) ]
    compare.export_literature(
        'chen1978_graphite_uij', ref(
            [ 'R.Chen', 'P.Trucano' ], 'Comparisons of atomic thermal motions'
            ' for graphite at 300 K based on X-ray, neutron, and'
            ' phonon-spectrum data', 'Acta Crystallographica A34 (1978)'
            ' 979-982', 1978, '10.1107/S0567739478002004' ),
        'Anisotropic displacements U11 (in the basal plane) and U33 (along'
        ' c) of the two sites of C in graphite, 0,0,1/4 and 1/3,2/3,1/4,'
        ' from the X-ray charge density refinement with extinction'
        ' corrections of Chen, Trucano and Stewart (Acta Cryst. A33 (1977)'
        ' 823, Mo K-alpha, natural single crystal, 293 K, no correction for'
        ' thermal diffuse scattering), as given in Table 1 of the'
        ' publication at "300 K", with their esd. U22 = U11, U12 = U11/2'
        ' and U13 = U23 = 0 by symmetry. Left out: the refinement without'
        ' extinction corrections (U33 0.0137 and 0.0138), and values'
        ' derived from Debye temperatures (Ludsteck 1972) or from a model'
        ' phonon spectrum (Young and Koppel 1965).', 'uij', series )
    t = table( 'trucano1975_table2.csv' )
    r, = [ x for x in t if x['refinement'] == 'P6_3/mmc' ]
    compare.export_literature(
        'trucano1975_graphite_uij', ref(
            [ 'P.Trucano', 'R.Chen' ], 'Structure of graphite by neutron'
            ' diffraction', 'Nature 258 (1975) 136-137', 1975,
            '10.1038/258136a0' ),
        'U33 (along c) of the two sites of C in graphite, 0,0,1/4 and'
        ' 1/3,2/3,1/4, from single crystal neutron diffraction on a natural'
        ' crystal, refinement in P6_3/mmc of Table 2 of the publication,'
        ' with their esd (the other refinements, of lower symmetry, give'
        ' 0.016 to 0.017). U11 was not refined but fixed at 0.0031 Aa2, so'
        ' it is left out. Extinction was neglected. The temperature is not'
        ' stated: the Debye temperatures given for U33 (490 and 470 K)'
        ' correspond to about 290 to 295 K in the Debye model, so the'
        ' values are shown at 293 K.', 'uij',
        [ { 'site' : 'C', 'position' : pos[s], 'component' : 'U33',
            'temperatures_K' : [ 293.0 ],
            'uij_AA2' : [ esd( r[f'U33_{s}'] )[0] ],
            'uij_err_AA2' : [ esd( r[f'U33_{s}'] )[1] ] } for s in pos ] )
    m = phon()['dfpt']['msd_axes']
    sel = [ i for i, x in enumerate( m['temperatures'] ) if x <= 500 ]
    compare.export_literature(
        'ncrystal_dataprep_dfpt_graphite_uij', OWN,
        'Anisotropic displacements U11 (in the basal plane) and U33 (along'
        ' c) of the two sites of C in graphite, 0,0,1/4 and 1/3,2/3,1/4,'
        ' calculated with phonopy from the force constants of the DFPT'
        ' calculation (Quantum ESPRESSO, LDA) behind the VDOS of the data'
        ' file, from the phonons of each direction (modes below 0.01 THz'
        ' left out), up to 500 K. How it was done: the section Own'
        ' calculation of the reference.', 'uij',
        [ { 'site' : 'C', 'position' : pos[s], 'component' : c,
            'temperatures_K' : [ float( m['temperatures'][i] )
                                 for i in sel ],
            'uij_AA2' : [ round( m[s][c][i], 5 ) for i in sel ] }
          for s in pos for c in ( 'U11', 'U33' ) ],
        calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the data files of the other
    # candidates.
    compare.export_validation( fn, validation )
    for k in ( 'nicklow', 'mp' ):
        compare.export_datafile( fn.replace( '.ncmat', f'_{k}.ncmat' ) )
    export_dispersion()
    export_uij()
    datalib_more()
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
        ' Aa2). The publication notes (Discussion) that the Hartree-Fock core'
        ' scattering factors of the refinement tend to give too large'
        ' displacements, as found for diamond. Left out: the refinement'
        ' without extinction corrections (U33'
        ' 1 to 2% lower), the neutron refinement of Trucano and Chen 1975'
        ' (U11 fixed, temperature not stated), and values derived from Debye'
        ' temperatures.',
        'msd', [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ round(
            produce.ueq(), 5 ) ] } ] )

def datalib_more():
    # Literature data added for the heat capacity above room temperature,
    # the entropy, the displacements above room temperature and the VDOS.
    def r4( x ):
        return [ float( f'{v:.4g}' ) for v in x ]
    janaf_ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
                  ' Thermochemical Tables, Fourth Edition, table C-002'
                  ' (carbon, graphite)', 'publication' : 'Journal of Physical'
                  ' and Chemical Reference Data, Monograph 9 (1998)',
                  'year' : 1998, 'doi' : '10.18434/T42S31' }
    jT, jcp, jS = compare.janaf( 'C-002', tmin = 300, tmax = 3000 )
    jT, jcp, jS = jT[1:], jcp[1:], jS[1:]   # from 350K (300K: DeSorbo)
    behind = ( ' Above 298.15 K the table rests on drop calorimetry (McDonald'
               ' 1965, 341 to 1723 K, and West and Ishihara 1965, 1191 to 2576'
               ' K) and pulse heating (Cezairliyan and Righini 1975, 1500 to'
               ' 3000 K), with a stated uncertainty of Cp of 3% to 2000 K and'
               ' 3 to 5% above. An evaluation, so shown as calculated.' )
    compare.export_literature(
        'janaf_c002_graphite', janaf_ref, 'Heat capacity of graphite from 350'
        ' to 3000 K, from table C-002 of NIST-JANAF.' + behind,
        'heat_capacity', [ { 'temperatures_K' : r4( jT ),
                             'cp_J_per_K_mol' : r4( jcp ) } ],
        calculated = True )
    compare.export_literature(
        'janaf_c002_graphite_entropy', janaf_ref, 'Entropy of graphite from'
        ' 350 to 3000 K, from table C-002 of NIST-JANAF, with S(298.15 K) ='
        ' 5.740 J/(K mol) from CODATA, based on the heat capacity of DeSorbo'
        ' and Tyler (1953) from 13 to 300 K.' + behind, 'entropy',
        [ { 'temperatures_K' : r4( jT ), 's_J_per_K_mol' : r4( jS ) } ],
        calculated = True )
    T, _, S = desorbo_smooth()
    m = T >= 50
    compare.export_literature(
        'desorbo1953_graphite_entropy', ref(
            [ 'W.DeSorbo', 'W.W.Tyler' ], 'The specific heat of graphite from'
            ' 13 to 300 K', 'Journal of Chemical Physics 21 (1953)'
            ' 1660-1663', 1953, '10.1063/1.1698640' ),
        'Entropy of high-purity polycrystalline Acheson graphite (grade CS),'
        ' from the smooth curve through the measured specific heats, as in'
        ' Table II of the publication, converted with 1 cal = 4.184 J.'
        ' S(298.16 K) = 1.372(5) cal/(K mol), of which 0.004 is extrapolated'
        ' below 13 K. Only from 50 K: below, that extrapolation is more than'
        ' 6% of the entropy.', 'entropy',
        [ { 'temperatures_K' : [ float( x ) for x in T[m] ],
            's_J_per_K_mol' : r4( S[m] ) } ] )
    t, c, u = picard()
    compare.export_literature(
        'picard2006_graphite', { 'authors' : [ 'S.Picard', 'D.T.Burns',
                                               'P.Roger' ],
                                 'title' : 'Measurement of the specific heat'
                                 ' capacity of graphite', 'publication' :
                                 'Rapport BIPM-2006/01 (2006)', 'year' : 2006,
                                 'url' : 'https://www.bipm.org/utils/common/'
                                 'pdf/rapportBIPM/RapportBIPM-2006-01.pdf' },
        'Specific heat of ultra-pure polycrystalline graphite (Carbone'
        ' Lorraine, 1.78 g/cm3) measured by adiabatic calorimetry from 292 to'
        ' 298 K, corrected for impurities: the linear fit of Eq. (17) of the'
        ' report at its ends and middle, with its standard uncertainty (0.1%).'
        ' It lies 1.5% above DeSorbo and Tyler: graphites differ by about'
        ' that much at room temperature (Table 5 of the report).',
        'heat_capacity', [ { 'temperatures_K' : [ float( x ) for x in t ],
                             'cp_J_per_K_mol' : r4( c ),
                             'cp_err_J_per_K_mol' : r4( u ) } ] )
    pv = pavlov()
    t = np.concatenate( [ pv['A1'][0], pv['A2'][0] ] )
    c = np.concatenate( [ pv['A1'][1], pv['A2'][1] ] )
    o = np.argsort( t, kind = 'stable' )
    compare.export_literature(
        'pavlov2020_graphite', ref(
            [ 'T.R.Pavlov', 'M.Lestak', 'M.R.Wenman', 'L.Vlahovic',
              'D.Robba', 'A.Cambriani', 'D.Staicu', 'E.Dahms',
              'M.Ernstberger', 'M.Brown', 'M.R.Bradford', 'R.J.M.Konings',
              'R.W.Grimes' ], 'Examining the thermal properties of'
            ' unirradiated nuclear grade graphite between 750 and 2500 K',
            'Journal of Nuclear Materials 538 (2020) 152176', 2020,
            '10.1016/j.jnucmat.2020.152176' ),
        'Specific heat of unirradiated IM1-24 nuclear graphite (Gilsocarbon'
        ' filler) measured by continuous wave laser surface heating from 1647'
        ' to 2488 K, in two orthogonal directions of the sample (Tables A1'
        ' and A2 of the publication, no difference between them), converted'
        ' from J/(kg K) with 12.011 g/mol. Uncertainty 20% at two standard'
        ' deviations (shown as 10%). Left out: the specific heats of Tables'
        ' A3 and A4, which come from a model.', 'heat_capacity',
        [ { 'temperatures_K' : [ float( x ) for x in t[o] ],
            'cp_J_per_K_mol' : r4( c[o] ),
            'cp_err_J_per_K_mol' : r4( 0.1 * c[o] ) } ] )
    t, c = razouk()
    compare.export_literature(
        'razouk2021_graphite', ref(
            [ 'R.Razouk', 'O.Beaumont', 'J.Hameury', 'B.Hay' ], 'Towards'
            ' accurate measurements of specific heat of solids by drop'
            ' calorimetry up to 3000 C', 'Thermal Science and Engineering'
            ' Progress 26 (2021) 101130', 2021, '10.1016/j.tsep.2021.101130' ),
        'Specific heat of the isotropic graphite IG210 from 1273 to 2873 K:'
        ' the derivative of a fit to enthalpy increments measured by drop'
        ' calorimetry (Table 10 of the publication), digitised from Fig. 9'
        ' (marker centres from the vector graphics), converted from J/(g K)'
        ' with 12.011 g/mol. The fit makes the points a straight line.'
        ' Stated uncertainty: below 5%, taken as 5%.', 'heat_capacity',
        [ { 'temperatures_K' : r4( t ), 'cp_J_per_K_mol' : r4( c ),
            'cp_err_J_per_K_mol' : r4( 0.05 * c ) } ],
        internal_note = 'Digitised by a script, see'
        ' input/razouk2021_fig9.csv of the C_sg194_pyrolytic_graphite'
        ' material.' )
    E, g = alqasir()
    compare.export_literature(
        'alqasir2021_graphite', ref(
            [ 'I.I.Al-Qasir', 'Y.Q.Cheng', 'J.Lin', 'A.A.Campbell', 'G.Sala',
              'K.Ramic', 'F.F.Islam', 'A.Qteish', 'B.J.Marsden',
              'D.L.Abernathy', 'M.B.Stone' ], 'Neutron thermalization in'
            ' nuclear graphite: A modern story of a classic moderator',
            'Annals of Nuclear Energy 161 (2021) 108437', 2021,
            '10.1016/j.anucene.2021.108437' ),
        'Phonon density of states of the nuclear graphite PGA (1.70 g/cm3)'
        ' at room temperature from inelastic neutron scattering (ARCS,'
        ' incident energies 30, 130 and 300 meV), corrected for multiphonon'
        ' and multiple scattering, with the instrument resolution'
        ' deconvolved, in the incoherent approximation. Graphite has one'
        ' element, so this is its VDOS. Digitised from Fig. 4 of the'
        ' publication (the PGA series, drawn on top of the G347A one, which'
        ' agrees with it except at 110 to 150 meV). Its low-energy part is'
        ' too high for a VDOS: the heat capacity it gives is 20 to 30% above'
        ' the calorimetric one at 13 to 50 K.', 'dos',
        [ { 'temperature_K' : 296.0, 'energy_meV' : r4( E ),
            'dos' : r4( g ) } ],
        internal_note = 'Digitised by a script from the page image of the'
        ' author manuscript, see input/alqasir2021_fig4.csv of the'
        ' C_sg194_pyrolytic_graphite material.' )
    x = produce.ueq()
    rows = [ r for r in ludsteck() if r[0] == 300 ]
    compare.export_literature(
        'ludsteck1972_graphite', ref(
            [ 'A.Ludsteck' ], 'Bestimmung der Aenderung der Gitterkonstanten'
            ' und des anisotropen Debye-Waller-Faktors von Graphit mittels'
            ' Neutronenbeugung im Temperaturbereich von 25 C bis 1850 C',
            'Acta Crystallographica A28 (1972) 59-65', 1972,
            '10.1107/S0567739472000130' ),
        'Mean squared displacement of C in polycrystalline Iso-AMT graphite'
        ' at 1150, 1750 and 2150 K: Ueq at 293 K of the X-ray refinement of'
        ' Chen, Trucano and Stewart (1977) plus the rise from 300 K measured'
        ' by neutron diffraction (002, 004 and 110 reflections), (2 dU11 +'
        ' dU33)/3, from the effective Debye temperatures of Table 1 of the'
        ' publication (with its Debye model), uncertainties from their'
        ' extremes. The background under each reflection was interpolated'
        ' from its wings, so the thermal diffuse scattering peaked at the'
        ' reflections is not removed, which lowers the measured rise by an'
        ' unknown amount.',
        'msd', [ { 'temperatures_K' : [ r[1] for r in rows ],
                   'msd_AA2' : r4( [ x + ( 2 * r[5] + r[2] ) / 3
                                     for r in rows ] ),
                   'msd_err_AA2' : r4( [ 0.5 * ( ( 2 * ( r[7] - r[6] )
                                                   + r[4] - r[3] ) / 3 )
                                         for r in rows ] ) } ] )

def main():
    structures()
    check_uij()
    plot_vdos()
    plot_heatcapacity()
    plot_entropy()
    plot_msd()
    plot_dispersion()
    plot_exfor()
    summary()
    datalib()

if __name__ == '__main__':
    main()
