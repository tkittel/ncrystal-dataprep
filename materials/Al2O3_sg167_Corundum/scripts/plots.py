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
# curves, heat capacity against Ditmars et al. (1982) and NIST-JANAF, entropy
# against Furukawa et al. (1956), msd against the X-ray displacements, phonon
# dispersion against Schober et al. (1993), neutron-weighted DOS against
# Loong (1999), total cross sections against EXFOR. Also a check of the uij
# with independent structure factors, and the files for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fractions

from ncdataprep import compare, matutils, plots, review

elements = ( 'Al', 'O' )
OLD = compare.old( 'Lodziana and Parlinski 2003, Fig. 5' )
NEW = compare.proposed( 'phonondb mp-1143 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-1143 (pheasy)' )
DFPT = compare.candidate( 'own DFPT (LDA)' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fn_dfpt = fn.replace( '.ncmat', '_dfpt.ncmat' )
# U12 of O in COD 9007498 and 9007496 is U11/2, where the site symmetry
# (and the printed U11, U22) give U22/2 (see README.md): fixed here.
cod_u12 = { 'cod_9007498.cif' : ( '0.00146', '0.001625' ),
            'cod_9007496.cif' : ( '0.00163', '0.001705' ) }
cifs = ( ( 'COD 9007498 (Kirfel 1990, MULSF, U12 of O fixed)',
           'cod_9007498.cif' ),
         ( 'COD 9007496 (Lewis 1982, U12 of O fixed)', 'cod_9007496.cif' ),
         ( 'COD 2101056 (Maslen 1993, synchrotron)', 'cod_2101056.cif' ),
         ( 'COD 2300448 (powder mixture, 298K)', 'cod_2300448.cif' ),
         ( 'COD 9007634 (Ishizawa 1980, 300K)', 'cod_9007634.cif' ),
         ( 'COD 9008081 (Wyckoff)', 'cod_9008081.cif' ),
         ( 'mp-1143 (relaxed)', 'mp-1143.cif' ) )
# Ueq (Aa^2) of the measured uij (Kirfel and Eichhorn 1990, Table 6; Lewis
# et al. 1982, Table 3, room temperature taken as 293K):
ueq = ( ( 'Kirfel 1990, synchrotron (MUSY, Ueq)', 295,
          { 'Al' : 0.00243, 'O' : 0.00285 } ),
        ( 'Lewis 1982, Mo and Ag (Ueq)', 293,
          { 'Al' : 0.00285, 'O' : 0.00343 } ) )
# Rows of Ishizawa et al. (2006) used: 23C (after heating), 600 and 900C.
# Left out: 300C (called an artefact in the publication: the adhesive of the
# mount gave powder rings) and 1900C (quoted from Ishizawa et al. 1980).
ishizawa_used = ( 23, 600, 900 )

def ishizawa():
    # (T in K, {element: Uiso}) of the rows used of Ishizawa et al. (2006).
    out = []
    for line in inp( 'ishizawa2006_tables4-5.csv' ).read_text().splitlines():
        if line.startswith( ( '#', 'T_C' ) ):
            continue
        p = line.split( ',' )
        if int( p[0] ) in ishizawa_used:
            out.append( ( int( p[0] ) + 273.15, {
                'Al' : float( p[4].split( '(' )[0] ),
                'O' : float( p[11].split( '(' )[0] ) } ) )
    return out

def furukawa():
    # T, Cp and S (per mol of Al2O3) of Furukawa et al. (1956), Table 5.
    T, cp, _, S, _ = np.loadtxt( inp( 'furukawa1956_table5.csv' ),
                                 delimiter = ',', comments = '#',
                                 skiprows = 8, unpack = True )
    return T, cp, S

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ), ( DFPT, out( fn_dfpt ) ) )

def cif( f ):
    t = inp( f ).read_text()
    if f in cod_u12:
        old, new = cod_u12[f]
        lines = t.split( '\n' )
        i = next( i for i, x in enumerate( lines ) if x.startswith( 'O ' )
                  and len( x.split() ) == 7 and x.split()[4] == old )
        p = lines[i].split()
        p[4] = new
        lines[i] = ' '.join( p )
        t = '\n'.join( lines )
    return t

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'old file', [ ( lbl, cif( f ), None )
                                         for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Al', 'O', 6 ), ) )
    review.plot_structures( s, 2, 'Corundum' )

def check_uij():
    f = matutils.subdir( 'results' ) / fn
    def flip( el, u ):
        return list( u[:4] ) + [ -x for x in u[4:] ] if el == 'O' else u
    review.check_uij( f, produce.site_list(), produce.hall, flip,
                      'U13 and U23 of O negated' )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.115 )

def ditmars():
    return np.loadtxt( inp( 'ditmars1982_table2.csv' ), delimiter = ',',
                       comments = '#', skiprows = 8, unpack = True )

def plot_heatcapacity():
    # Cv of the candidates against Cp of Ditmars et al. (per mol of atoms),
    # and Cv/Cp-1, from 10K. Printed: Cv/Cp-1 and the share of Al and O in
    # Cv at a few temperatures.
    plt = plots.plt()
    T, cp = ditmars()
    cp = cp / 5
    Tc = np.geomspace( 8, 1050, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        r = compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2.5, **st )
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if t in ( 10, 20, 30, 50, 100, 150, 200, 298.15, 400, 600,
                      1000 ) ) )
        for t in ( 50, 100, 298.15 ):
            print( f'  {t:g}K, Cv per mol of atoms of each element: '
                   + ', '.join(
                f'{e} {compare.cv( *compare.full_vdos( f, e ), t ):.3f}'
                for e in elements ) )
    axs[0].plot( T, cp, 'ko', ms = 2.5, label = compare.measured(
        'Cp, Ditmars et al. 1982 (SRM 720)' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    # stated accuracy of the measurements (10% near 10K, 1% near 50K, 0.1%
    # from 100 to 350K):
    axs[1].fill_between( [ 10, 50, 100, 350 ], [ -10, -1, -0.1, -0.1 ],
                         [ 10, 1, 0.1, 0.1 ], color = '0.85', lw = 0 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_ylim( -25, 45 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 8, 1050 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_thermo():
    review.plot_thermo( dyn(), 'Al-096', 5, 1500,
                        ( 100, 200, 298.15, 500, 1000, 1500 ) )

def plot_msd():
    ph = review.phonopy_results()['elements']
    meas = [ ( compare.measured( lbl ), t, u ) for lbl, t, u in ueq ] + [
        ( compare.measured( f'Ishizawa 2006, {t:.0f}K (Uiso)' ), t, u )
        for t, u in ishizawa() ]
    review.plot_msd( dyn(), elements, meas,
                     [ ( 'phonopy, phonondb force constants', 293,
                         { e : v['msd'] for e, v in ph.items() } ) ],
                     tmax = 1200 )
    for lbl, t, u in meas:
        print( f'{lbl}: ' + ', '.join(
            f'{e} {u[e]:.5f} ' + ' '.join(
                f'{v[e] / u[e] - 1:+.0%}' for v in
                ( review.msd_at( f, t ) for _, f in dyn() ) )
            for e in elements ) + ' (curves in the order of dyn() / measured'
               ' - 1)' )

def plot_entropy():
    # Harmonic entropy of the candidates against Furukawa et al. (1956), per
    # mol of atoms, and their ratio. Printed: the ratio and the mean change
    # of the phonon energies (dln E) the measured entropy implies
    # (compare.softening, meaningful from about 200K). NIST-JANAF as a check.
    plt = plots.plt()
    T, _, S = furukawa()
    S = S / 5
    sel = T >= 20
    Tj, _, Sj = compare.janaf( 'Al-096', tmin = 100, tmax = 1200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        s = compare.entropy_file( f, T[sel] )
        axs[0].plot( T[sel], s, label = lbl, **st )
        r = s / S[sel] - 1
        axs[1].plot( T[sel], 100 * r, **st )
        c = { e : compare.full_vdos( f, e ) for e in elements }
        d = sum( fractions[e] * compare.softening(
            *c[e], T[sel], S[sel] ) for e in elements )
        print( f'{lbl}: S/S(Furukawa 1956)-1 and dlnE: ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}% {100 * y:+.1f}%'
            for t, x, y in zip( T[sel], r, d, strict = True )
            if t in ( 20, 30, 50, 100, 200, 298.16, 500, 800, 1000,
                      1200 ) ) )
    print( 'NIST-JANAF S / Furukawa 1956 S - 1: ' + ', '.join(
        f'{t:g}K {s / np.interp( t, T, 5 * S ) - 1:+.4f}'
        for t, s in zip( Tj, Sj, strict = True )
        if t in ( 100, 200, 298.15, 500, 1000, 1200 ) ) )
    axs[0].plot( T[sel], S[sel], 'ko', ms = 2, label = compare.measured(
        'Furukawa 1956 (calorimetry)' ) )
    axs[0].plot( Tj, Sj / 5, 'k+', ms = 4, label = 'NIST-JANAF (check)' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Entropy [J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'S / S(Furukawa) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( 20, 1200 )
    plots.save( fig, 'entropy.svg' )

def plot_loong():
    # Neutron-weighted DOS (compare.neutron_weighted, Gaussian FWHM 4 meV as
    # an assumed resolution) of the candidates against the generalized DOS
    # of Loong (1999, Fig. 7, digitised), each scaled to the area of the
    # data over the energies measured. Printed: mean energy over that range
    # and rms difference relative to the mean of the data.
    plt = plots.plt()
    E, g = np.loadtxt( inp( 'loong1999_fig7.csv' ), delimiter = ',',
                       comments = '#', skiprows = 12, unpack = True )
    Ef = np.linspace( 0, 130, 1301 )
    rng = ( Ef >= E.min() ) & ( Ef <= E.max() )
    area = np.trapezoid( g, E )
    mean = np.trapezoid( g * E, E ) / area
    print( f'Loong 1999: {len( E )} points, {E.min():.1f} to {E.max():.1f} '
           f'meV, mean energy {mean:.1f} meV' )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        c = { e : compare.full_vdos( f, e ) for e in elements }
        nw = compare.neutron_weighted( c, fractions, Ef, 4.0 )
        nw *= area / np.trapezoid( nw[rng], Ef[rng] )
        axs[0].plot( Ef, nw, label = lbl, **st )
        at = np.interp( E, Ef, nw )
        axs[1].plot( E, at - g, **{ **st, 'marker' : 'o', 'ms' : 2 } )
        m = np.trapezoid( nw[rng] * Ef[rng], Ef[rng] ) / area
        rms = np.sqrt( np.mean( ( at - g )**2 ) ) / np.mean( g )
        print( f'{lbl}: mean energy {m:.1f} meV ({m / mean - 1:+.1%}), rms '
               f'difference {rms:.0%} of the mean' )
    axs[0].plot( E, g, 'ko', ms = 2.5, mfc = 'none', label = compare.measured(
        'Loong 1999, 10K (digitised)' ) )
    axs[0].set_ylabel( 'Neutron-weighted DOS\n[arb. units]' )
    axs[0].set_ylim( 0, 1.6 * g.max() )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'upper left' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Calculated - measured' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 130 )
    plots.save( fig, 'loong.svg' )

def plot_dispersion():
    # Calculated branches (xi in steps of 0.01, followed through crossings)
    # along the three directions against the frequencies measured at 20K
    # (Schober et al. 1993, Tables 5-11).
    plt = plots.plt()
    d = json.loads( out( 'phonons.json' ).read_text() )
    d['dfpt'] = json.loads( out( 'dfpt.json' ).read_text() )
    meas = d['phonondb']['schober']['rows']
    cands = ( ( NEW, 'phonondb' ), ( MP, 'mp' ), ( DFPT, 'dfpt' ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 4.4 ), sharey = True,
                             layout = 'constrained' )
    for ax, ( name, tabs ) in zip( axs, dirs.items(), strict = True ):
        for ( lbl, key ), st in zip( cands, compare.styles(
                [ c[0] for c in cands ] ), strict = True ):
            b = d[key]['bands'][name]
            for i, f in enumerate( b['branches'] ):
                ax.plot( b['xi'], f, label = lbl if i == 0 else None,
                         **{ **st, 'lw' : 0.8 } )
        r = [ x for x in meas if x[0] in tabs ]
        ax.errorbar( [ x[2] for x in r ], [ x[4] for x in r ],
                     yerr = [ x[5] for x in r ], fmt = 'o', ms = 2.5,
                     mfc = 'none', color = 'k', lw = 0.6,
                     label = compare.measured( 'Schober 1993, 20K' ) )
        ax.set_title( name, loc = 'left' )
        ax.set_xlabel( 'xi (rhombohedral)' )
        ax.set_xlim( 0, 0.5 )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 28 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for _, key in cands:
        s = d[key]['schober']
        # optical: measured above 8.5 THz against the nearest mode. Acoustic:
        # weighted mean of measured/calculated, and chi^2/n about it.
        opt = np.array( [ r[6] / r[4] - 1 for r in s['rows'] if r[4] > 8.5 ] )
        ac = np.array( [ ( r[4] / r[7], r[5] / r[7] ) for r in s['rows']
                         if r[7] is not None ] )
        w = 1 / ac[:, 1]**2
        m = np.sum( w * ac[:, 0] ) / np.sum( w )
        chi2 = np.sum( w * ( ac[:, 0] - m )**2 ) / ( len( ac ) - 1 )
        print( f'{key}: optical (above 8.5 THz) {100 * opt.mean():+.1f}% (rms '
               f'{100 * np.sqrt( np.mean( opt**2 ) ):.1f}%, {len( opt )} '
               f'values), acoustic measured/calculated {m:.3f} +- '
               f'{np.sqrt( 1 / np.sum( w ) ):.3f} (chi^2/n {chi2:.2f})' )
        print( f'{key} against Schober 1993: nearest calculated frequency '
               f'{100 * s["nearest_mean_rel"]:+.1f}% (rms '
               f'{100 * s["nearest_rms_rel"]:.1f}%), acoustic branches '
               f'(xi 0.15-0.25) {100 * s["acoustic_mean_rel"]:+.1f}% '
               f'+- {100 * s["acoustic_sem_rel"]:.1f}% '
               f'({s["acoustic_n"]} values)' )
        for name, b in d[key]['bands'].items():
            print( f'{key} {name}: {len( b["branches"] )} branches of '
                   f'{len( b["xi"] )} points, largest step '
                   f'{b["max_step"]:.3f} THz, largest second difference '
                   f'{b["max_second_difference"]:.3f} THz (xi '
                   f'{b["xi_max_second_difference"]:.2f}), order changed at '
                   f'{b["reordered_steps"]} steps' )

phonondb_uuid = '085cd23e-52cd-43fa-8d44-27371dcc82d5'
# Tables of Schober et al. by direction.
dirs = { 'Gamma-Z' : ( 5, 6, 7 ), 'Gamma-A' : ( 8, 9 ),
         'Gamma-D' : ( 10, 11 ) }

exfor_sets = ( ( '31743002', 'Cantargi 2015' ),
               ( '13761006', 'Harvey 1977, thick' ),
               ( '14302002', 'Mildner 1993' ) )

def plot_exfor():
    # Total cross sections of single crystals (per atom) against the old and
    # proposed curves without Bragg scattering, at 293K. Printed: mean
    # ratios measured/old in energy ranges.
    plt = plots.plt()
    E = np.geomspace( 1e-3, 100, 400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    curves = {}
    for ( lbl, f ), st in zip( dyn()[:2], compare.styles(
            [ OLD, NEW ] ), strict = True ):
        m = NC.load( f'{f};temp=293K;bragg=0' )
        curves[lbl] = m
        axs[0].plot( E, compare.total_xs( m, NC.ekin2wl( E ) ), label = lbl,
                     **st )
    ref = curves[OLD]
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        Ed, y, _ = compare.exfor( s )
        y = y / 5
        sel = ( Ed >= 1e-3 ) & ( Ed <= 100 )
        Ed, y = Ed[sel], y[sel]
        if len( Ed ) > 400:
            # thin out for the plot only
            k = np.linspace( 0, len( Ed ) - 1, 400 ).astype( int )
            Ep, yp = Ed[k], y[k]
        else:
            Ep, yp = Ed, y
        mk = { 'marker' : 'osdv'[i], 'ms' : 2, 'mfc' : 'none', 'lw' : 0,
               'color' : ( 'C0', 'C1', 'C2', 'C4' )[i] }
        axs[0].plot( Ep, yp, label = compare.measured( f'{lbl} ({s})' ),
                     **mk )
        r = y / compare.total_xs( ref, NC.ekin2wl( Ed ) )
        axs[1].plot( Ep, yp / compare.total_xs( ref, NC.ekin2wl( Ep ) ),
                     **mk )
        print( f'EXFOR {s} ({lbl}) / old curve (bragg=0): ' + ', '.join(
            f'{lo:g}-{hi:g}eV {np.median( r[( Ed >= lo ) & ( Ed < hi )] ):.3f}'
            for lo, hi in ( ( 1e-3, 0.01 ), ( 0.01, 0.1 ), ( 0.1, 1 ),
                            ( 1, 10 ), ( 10, 100 ) )
            if ( ( Ed >= lo ) & ( Ed < hi ) ).sum() ) )
    p = compare.total_xs( curves[NEW], NC.ekin2wl( E ) ) / \
        compare.total_xs( ref, NC.ekin2wl( E ) )
    axs[1].plot( E, p, **compare.style( NEW ) )
    for lo, hi in ( ( 1e-3, 0.01 ), ( 0.01, 0.1 ), ( 0.1, 1 ) ):
        s = ( lo <= E ) & ( hi > E )
        print( f'proposed / old curve (bragg=0), {lo:g}-{hi:g}eV: '
               f'{p[s].min():.3f} to {p[s].max():.3f}' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_title( 'Single crystals at 293K, curves without Bragg '
                      'scattering', loc = 'left', fontsize = 8 )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.5, 1.5 )
    axs[1].set_ylabel( 'Ratio to the old curve' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( 1e-3, 100 )
    plots.save( fig, 'exfor.svg' )

def summary():
    review.summary( [ ( 'old file (NCrystal stdlib)', inp( fn ) ),
                      *( ( lbl, f ) for lbl, f in dyn() ) ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    for lbl, f in dyn():
        print( f'{lbl}: msd at 295K ' + ', '.join(
            f'{e} {v:.5f}' for e, v in review.msd_at( f, 295 ).items() ) )
    u = produce.uij_measured( produce.kirfel()['MUSY'] )
    for k in ( 'IAMSY', 'MUSY', 'IAMLSF', 'MULSF' ):
        v = produce.uij_measured( produce.kirfel()[k] )
        print( f'Kirfel 1990 {k}: ' + ', '.join(
            f'{e} Ueq {review.ueq( produce.cellt, v[e] ):.5f} anisotropy '
            f'{produce.anisotropy( v[e] ):.3f}' for e in elements ) )
    print( 'O uij in the file (MUSY, symmetrised):', review.symmetrised_uij(
        u['O'], produce.sites['O'], produce.cell, produce.hall ) )

validation = f"""\
# Validation of {fn} against measured total cross
# sections of single crystals, the heat capacity, the entropy and the
# displacements from X-ray diffraction.

[[datafile]]
file = "{fn_dfpt}"
label = "DFPT (LDA)"
reason = "VDOS from our own DFPT calculation (Quantum ESPRESSO, LDA, with \
the non-analytic term), for comparison: closest to the measured phonons, \
with the heat capacity within 1.3% of the measured one from 10 to 300K \
(Al2O3_sg167_Corundum.ncmat: up to 11% above it), the measured branches \
within 0.3% on average and the mean energy of the measured spectrum \
within 1.1%. But its displacements are 3 to 4% below those of \
Al2O3_sg167_Corundum.ncmat, and its single crystal cross section is 4 to \
8% below the measured one from 0.03 to 1 eV."
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project"
reason = "VDOS from the force constants of the Materials Project (PBE, \
mp-1143), for comparison: heat capacity as Al2O3_sg167_Corundum.ncmat \
from 60K on, lower from 10 to 40K, but further from the measured phonon \
dispersion (no non-analytic term, so the longitudinal optical modes near \
Gamma are too low, longitudinal acoustic branch along Gamma-Z 20 to 30% \
soft)."
extra = true

[[plot]]
kind = "total_xs"
title = "single crystals"
cfg = ["", "bragg=0"]
comment = "The measurements are on single crystals of sapphire: compare \
them with the curves without Bragg scattering (bragg=0)."

[[plot.data]]
exfor = "31743002"
divide_by = 5
note = "single crystal"

[[plot.data]]
exfor = "13761006"
divide_by = 5
note = "single crystal, noisy"
extra = true

[[plot.data]]
exfor = "14302002"
divide_by = 5
note = "single crystals, 20 to 40% below the other measurements"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "A harmonic heat capacity (Cv) can not exceed the measured Cp: \
where it does, the phonon energies are too low. Above 500K the curves \
differ by under 1.5%, and Cp exceeds them by up to 5% at 1000K (thermal \
expansion, anharmonicity), so the plot stops there."
xmin = 5
xmax = 500

[[plot.data]]
literature = "ditmars1982_al2o3"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy integrated from the measured heat capacity (Furukawa et \
al. 1956). A curve above the data has phonon energies that are too low: \
Al2O3_sg167_Corundum.ncmat is 4 to 11% high from 30 to 300K. At high \
temperature the measured entropy also holds thermal expansion and \
anharmonicity, which the harmonic curves lack (0.6 to 2.4% below the data \
at 1200K)."
xmin = 30
xmax = 1200

[[plot.data]]
literature = "furukawa1956_al2o3_entropy"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Al"
cfg = [""]
comment = "X-ray diffraction of single crystals: Kirfel and Eichhorn and \
Lewis et al. at room temperature (17% apart), and Ishizawa et al. at 296, \
873 and 1173K (isotropic). The values of Ishizawa et al. are 10 to 12% \
above Al2O3_sg167_Corundum.ncmat at all three temperatures: they show \
that the rise with temperature is harmonic up to 1173K, but not the \
scale."
xmin = 5
xmax = 1200

[[plot.data]]
literature = "kirfel1990_al2o3_al"
element = "Al"

[[plot.data]]
literature = "lewis1982_al2o3_al"
element = "Al"

[[plot.data]]
literature = "ishizawa2006_al2o3_al"
element = "Al"

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = "X-ray diffraction of single crystals: Kirfel and Eichhorn and \
Lewis et al. at room temperature (20% apart), and Ishizawa et al. at 296, \
873 and 1173K (isotropic). The values of Ishizawa et al. are 11 to 14% \
above Al2O3_sg167_Corundum.ncmat at all three temperatures, like those \
of Al."
xmin = 5
xmax = 1200

[[plot.data]]
literature = "kirfel1990_al2o3_o"
element = "O"

[[plot.data]]
literature = "lewis1982_al2o3_o"
element = "O"

[[plot.data]]
literature = "ishizawa2006_al2o3_o"
element = "O"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The measured spectrum of corundum (Loong 1999, 10K) is \
neutron-weighted, which these plots cannot show for a compound."
comment = "Weighted by the neutron cross sections, the measured spectrum \
(Loong 1999) has a mean energy 4% above that of \
Al2O3_sg167_Corundum.ncmat. The measured branches are in the phonon \
dispersion plot."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-Z", "Gamma-A", "Gamma-D"]
comment = "Measured at 20K, against the branches of the calculations \
behind the phonon spectra of Al2O3_sg167_Corundum.ncmat (phonondb, \
mp-1143) and of Al2O3_sg167_Corundum_mp.ncmat (Materials Project). xi is \
along the reciprocal vectors of the rhombohedral cell, as in the \
measurement."

[[plot.data]]
literature = "schober1993_al2o3"

[[plot.data]]
literature = "togo_phonondb_mp1143_al2o3"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap: the largest second difference along a \
branch is under 0.1 THz, and the curves were checked by eye."
branch_reason = "Each branch is labelled by the representation of the \
little group of its wave vector: the characters of phonopy's irreducible \
representations (with the phase of the glide planes removed), decomposed \
by Table 2 of Schober et al., are integers to 3e-8 at xi 0.01 to 0.49, the \
label is the same all along every branch, the counts per representation \
are those of the publication, and the mapping is confirmed by the \
polarisation of the acoustic modes and by the A1g and A2u modes named in \
the publication."
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp1143_al2o3"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap: the largest second difference along a \
branch is 0.15 THz, at an avoided crossing near 19 THz, and the curves were \
checked by eye."
branch_reason = "Each branch is labelled by the representation of the \
little group of its wave vector: the characters of phonopy's irreducible \
representations (with the phase of the glide planes removed), decomposed \
by Table 2 of Schober et al., are integers to 3e-8 at xi 0.01 to 0.49, the \
label is the same all along every branch, the counts per representation \
are those of the publication, and the mapping is confirmed by the \
polarisation of the acoustic modes and by the A1g and A2u modes named in \
the publication."
vdos_of_datafile = "{fn.replace( '.ncmat', '_mp.ncmat' )}"
"""

def export_dispersion():
    # Literature data for the dispersion plot: Schober et al. (one series
    # per table, i.e. per representation of a direction) and the dense
    # branches of phonondb and of the Materials Project (one series per
    # branch), all labelled by representation (output/branch_labels.json).
    T = 20.0
    rows = json.loads( out( 'phonons.json' ).read_text()
                       )['phonondb']['schober']['rows']
    labels = json.loads( out( 'branch_labels.json' ).read_text() )
    series = []
    for name, tabs in dirs.items():
        for t in tabs:
            r = sorted( ( x for x in rows if x[0] == t ),
                        key = lambda x: ( x[2], x[4] ) )
            series.append( { 'temperature_K' : T, 'direction' : name,
                             'branch' : r[0][1],
                             'xi' : [ x[2] for x in r ],
                             'frequency_THz' : [ x[4] for x in r ],
                             'frequency_err_THz' : [ x[5] for x in r ] } )
    compare.export_literature(
        'schober1993_al2o3', {
            'authors' : [ 'H.Schober', 'D.Strauch', 'B.Dorner' ],
            'title' : 'Lattice dynamics of sapphire (Al2O3)',
            'publication' : 'Zeitschrift fuer Physik B 92 (1993) 273-283',
            'year' : 1993, 'doi' : '10.1007/BF01308745' },
        'Phonon frequencies of a single crystal of sapphire measured at 20 K'
        ' by inelastic neutron scattering (triple-axis spectrometers IN1 and'
        ' IN3 at the ILL), all values of Tables 5 to 11 of the publication,'
        ' along Gamma-Z [xi,xi,xi], Gamma-A [0,xi,0] and Gamma-D [xi,0,xi]'
        ' in reciprocal units of the rhombohedral cell, one series per table'
        ' (representation of a direction, labelled with the names of Table 2'
        ' of the publication). Uncertainties as given in brackets,'
        ' else 0.3 THz, as stated in the publication. Nothing is left out,'
        ' but the publication notes a poor wave vector resolution, which'
        ' can raise the acoustic frequencies at the smallest xi (0.05 and'
        ' 0.1), and signals near 17.5 to 20 THz of spurious origin.',
        'dispersion', series )
    d = json.loads( out( 'phonons.json' ).read_text() )
    for key, ident, ref, origin, stated_at in (
            ( 'phonondb', 'togo_phonondb_mp1143_al2o3', {
                'authors' : [ 'A.Togo' ],
                'title' : 'First-principles phonon calculations with'
                ' phonopy and phono3py',
                'publication' : 'Journal of the Physical Society of Japan 92'
                ' (2023) 012001', 'year' : 2023,
                'doi' : '10.7566/JPSJ.92.012001' },
              'Phonon branches of corundum calculated with phonopy from the'
              ' force constants of phonondb (A. Togo, PBEsol, 2x2x1'
              ' supercell of the hexagonal cell, with the non-analytic term'
              ' from Born charges), entry mp-1143,'
              f' https://mdr.nims.go.jp/datasets/{phonondb_uuid}, the same'
              ' calculation as the phonon spectra of'
              ' Al2O3_sg167_Corundum.ncmat',
              'https://mdr.nims.go.jp/datasets/' + phonondb_uuid ),
            ( 'mp', 'materialsproject_mp1143_al2o3', {
                'authors' : [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen',
                              'W.D.Richards', 'S.Dacek', 'S.Cholia',
                              'D.Gunter', 'D.Skinner', 'G.Ceder',
                              'K.A.Persson' ],
                'title' : 'Commentary: The Materials Project: A materials'
                ' genome approach to accelerating materials innovation',
                'publication' : 'APL Materials 1 (2013) 011002',
                'year' : 2013, 'doi' : '10.1063/1.4812323' },
              'Phonon branches of corundum calculated with phonopy from the'
              ' force constants of the Materials Project (PBE, pheasy, 3x3x3'
              ' supercell of the rhombohedral cell, no non-analytic term, so'
              ' the longitudinal optical modes near Gamma are too low),'
              ' entry mp-1143, https://www.materialsproject.org/materials/'
              'mp-1143, the same calculation as the phonon spectra of the'
              ' data file Al2O3_sg167_Corundum_mp.ncmat',
              'https://next-gen.materialsproject.org/about/terms' ) ):
        series = []
        for name, b in d[key]['bands'].items():
            lab = labels[key][name]
            assert lab['same_as_phonons_json']
            series += [ { 'direction' : name, 'branch' : bl['label'],
                          'xi' : b['xi'],
                          'frequency_THz' : [ x + 0.0 for x in f ] }
                        for f, bl in zip( b['branches'], lab['branches'],
                                          strict = True ) ]
        compare.export_literature(
            ident, ref, origin + ', along the directions of Schober et al.'
            ' 1993 (reciprocal units of the rhombohedral cell), xi in steps'
            ' of 0.01, one series per branch, followed through crossings by'
            ' the overlap of the eigenvectors at neighbouring wave vectors,'
            ' each labelled by its representation as in Schober et al.',
            'dispersion', series, terms = 'CC-BY-4.0', stated_at = stated_at,
            calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the Materials Project data file.
    compare.export_validation( fn, validation )
    compare.export_datafile( fn_mp )
    compare.export_datafile( fn_dfpt )
    export_dispersion()
    def ref( authors, title, publication, year, doi ):
        return { 'authors' : authors, 'title' : title,
                 'publication' : publication, 'year' : year, 'doi' : doi }
    T, cp = ditmars()
    compare.export_literature(
        'ditmars1982_al2o3', ref(
            [ 'D.A.Ditmars', 'S.Ishihara', 'S.S.Chang', 'G.Bernstein',
              'E.D.West' ], 'Enthalpy and heat-capacity standard reference'
            ' material: synthetic sapphire (alpha-Al2O3) from 10 to 2250 K',
            'Journal of Research of the National Bureau of Standards 87'
            ' (1982) 159-163', 1982, '10.6028/jres.087.012' ),
        'Heat capacity of synthetic sapphire (NBS SRM 720), per mol of Al2O3,'
        ' from Table 2 of the publication, 10 to 1020 K (adiabatic'
        ' calorimetry below 380 K, drop calorimetry above, smoothed). Stated'
        ' accuracy: 10% near 10 K, about 1% near 50 K, better than 0.1% from'
        ' 100 to 350 K. Values above 1020 K are left out.',
        'heat_capacity', [ { 'temperatures_K' : T,
                             'cp_J_per_K_mol' : cp } ] )
    T, _, S = furukawa()
    keep = T >= 15
    compare.export_literature(
        'furukawa1956_al2o3_entropy', ref(
            [ 'G.T.Furukawa', 'T.B.Douglas', 'R.E.McCoskey',
              'D.C.Ginnings' ], 'Thermal properties of aluminum oxide from 0'
            ' to 1200 K', 'Journal of Research of the National Bureau of'
            ' Standards 57 (1956) 67-82', 1956, '10.6028/jres.057.008' ),
        'Entropy of synthetic sapphire (alpha-Al2O3), per mol of Al2O3, from'
        ' Table 5 of the publication (smoothed values, 15 to 1200 K), the'
        ' integral of Cp/T of their own adiabatic (13 to 380 K) and drop'
        ' (273 to 1173 K) calorimetry, with a Debye function below 13 K.'
        ' Rows below 15 K are left out (mostly the extrapolation). NIST-JANAF'
        ' (Al-096), based on later calorimetry of the same material, agrees'
        ' within 0.03% from 200 to 1200 K.',
        'entropy', [ { 'temperatures_K' : T[keep].tolist(),
                       's_J_per_K_mol' : S[keep].tolist() } ] )
    ish = { 'authors' : [ 'N.Ishizawa', 'S.Kondo', 'H.Hibino',
                          'S.Igarashi', 'M.Nakamura', 'R.Saho' ],
            'title' : 'Development of high-temperature single-crystal X-ray'
            ' diffraction system for electron density distribution analyses',
            'publication' : 'Annual Report of the Ceramics Research'
            ' Laboratory, Nagoya Institute of Technology 6 (2006) 12-18',
            'year' : 2006,
            'url' : 'http://www.crl.nitech.ac.jp/ar/2006/02ishizawa0319.pdf' }
    for el in elements:
        compare.export_literature(
            f'ishizawa2006_al2o3_{el.lower()}', ish,
            f'Mean squared displacement (Uiso) of {el} in a sphere of'
            ' corundum, from single crystal X-ray diffraction (Mo Ka) at'
            ' 23 C (after heating), 600 C and 900 C in a hot gas stream,'
            ' Tables 4 and 5 of the publication (no correction for thermal'
            ' diffuse scattering or extinction mentioned). The value at 23 C'
            ' is 35% (Al) and 36% (O) above Kirfel and Eichhorn 1990. Left'
            ' out: 300 C (called an artefact of poor data in the publication)'
            ' and 1900 C (quoted from Ishizawa et al. 1980).',
            'msd', [ { 'temperatures_K' : [ t for t, _ in ishizawa() ],
                       'msd_AA2' : [ u[el] for _, u in ishizawa() ] } ] )
    kirfel = ref( [ 'A.Kirfel', 'K.Eichhorn' ], 'Accurate structure analysis'
                  ' with synchrotron radiation. The electron density in Al2O3'
                  ' and Cu2O', 'Acta Crystallographica A46 (1990) 271-284',
                  1990, '10.1107/S0108767389012596' )
    lewis = ref( [ 'J.Lewis', 'D.Schwarzenbach', 'H.D.Flack' ], 'Electric'
                 ' field gradients and charge density in corundum,'
                 ' alpha-Al2O3', 'Acta Crystallographica A38 (1982) 733-739',
                 1982, '10.1107/S0567739482001478' )
    for el, uk, ul in ( ( 'Al', 0.00243, 0.00285 ),
                        ( 'O', 0.00285, 0.00343 ) ):
        compare.export_literature(
            f'kirfel1990_al2o3_{el.lower()}', kirfel,
            f'Mean squared displacement (Ueq) of {el} in sapphire at 295 K,'
            ' from the anisotropic displacements of the refinement MUSY of'
            ' synchrotron X-ray data on a single crystal sphere (Table 6 of'
            ' the publication, corrected for thermal diffuse scattering).'
            ' Left out: the refinement IAMSY of the same data (Ueq within 1%),'
            ' and refits of the data of Lewis et al. 1982 (IAMLSF, MULSF),'
            ' which is shown separately.',
            'msd', [ { 'temperatures_K' : [ 295.0 ], 'msd_AA2' : [ uk ] } ] )
        compare.export_literature(
            f'lewis1982_al2o3_{el.lower()}', lewis,
            f'Mean squared displacement (Ueq) of {el} in sapphire at room'
            ' temperature (taken as 293 K), from the anisotropic displacements'
            ' of the refinement f2 of Mo and Ag X-ray data on single crystal'
            ' spheres (Table 3 of the publication, no correction for thermal'
            ' diffuse scattering mentioned). About 15% (Al) and 20% (O) above'
            ' Kirfel and Eichhorn 1990.',
            'msd', [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ ul ] } ] )

def main():
    structures()
    check_uij()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_entropy()
    plot_msd()
    plot_dispersion()
    plot_loong()
    plot_exfor()
    summary()
    datalib()

if __name__ == '__main__':
    main()
