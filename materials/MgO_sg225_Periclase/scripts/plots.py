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
# VDOS curves of the candidates (the file of NCrystal 4.4.6, the shell
# model D of Sangster et al. 1970, the Materials Project and phonondb),
# heat capacity and entropy against NIST-JANAF, msd against diffraction on
# single crystals, total cross sections against EXFOR, and the phonon
# dispersion and sound velocities against Sangster et al. Printed: the
# numbers of the README and of the comments of the validation plots. Also
# the files for ncrystal-datalib.

import csv
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fractions

from ncdataprep import compare, matutils, plots, review

elements = ( 'Mg', 'O' )
OLD = compare.old( 'phonondb 2018 and OCLIMAX' )
NEW = compare.proposed( 'shell model D, Sangster et al. 1970' )
MP = compare.candidate( 'Materials Project mp-1265 (pheasy, Born charges)' )
PDB = compare.candidate( 'phonondb mp-1265 (PBEsol)' )
SG = compare.candidate( 'shell model G, Sangster et al. 1970' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fn_g = fn.replace( '.ncmat', '_shellG.ncmat' )
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
phonondb_uuid = 'ff262e33-6acb-4d33-b084-7764a54eca35'
janaf_table = 'Mg-008'
cifs = ( ( 'COD 1011117 (Wyckoff 1925)', 'cod_1011117.cif' ),
         ( 'COD 9005513 (Boiocchi et al. 2001)', 'cod_9005513.cif' ),
         ( 'COD 9007058 (Merli et al. 2002)', 'cod_9007058.cif' ),
         ( 'COD 9000493 (Hazen 1976, 300C)', 'cod_9000493.cif' ),
         ( 'COD 9000500 (Hazen 1976, 77K)', 'cod_9000500.cif' ),
         ( 'mp-1265 (relaxed)', 'mp-1265.cif' ) )
# Directions of the dispersion plot: label of Sangster et al., wave vector
# at xi=1 (units of 2 pi/a), and the directions of the sound velocities.
directions = { 'Gamma-X' : ( '(q00)', ( 1, 0, 0 ), '[100]' ),
               'Gamma-K-X' : ( '(qq0)', ( 1, 1, 0 ), '[110]' ),
               'Gamma-L' : ( '(qqq)', ( 1, 1, 1 ), '[111]' ) }
B2U = 1 / ( 8 * np.pi**2 )
shell_keys = 'ABCDEFG'

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ), ( PDB, out( fn_pdb ) ), ( SG, out( fn_g ) ) )

# Keys of the candidates of dyn(), in its order.
dyn_keys = ( 'old', 'new', 'mp', 'pdb', 'g' )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader( line for line in inp( f ).read_text()
                                 .splitlines() if not line.startswith( '#' ) ) )

def value( s ):
    # Value and uncertainty of a number as printed, e.g. '0.305(2)'.
    if '(' not in s:
        return float( s ), None
    v, e = s.rstrip( ')' ).split( '(' )
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e ) * 10.0**-d

def shell():
    return json.loads( out( 'shellmodel.json' ).read_text() )['models']

def phonopy( key ):
    return review.phonopy_results( key )

def measured_msd():
    # (label, T, {element: (msd, err)}) of the diffraction measurements on
    # single crystals used (room temperature taken as 293K).
    z = rows( 'zuo1997.csv' )[0]
    t = { r['where'] : r for r in rows( 'tsirelson1998.csv' ) }
    s = rows( 'sasaki1979.csv' )[0]
    def b( r, k ):
        return { el : tuple( x * B2U if x else x for x in value(
            r[f'{k}_{el}_AA2'] ) ) for el in elements }
    def u( r ):
        return { el : value( r[f'U_{el}_AA2'] ) for el in elements }
    return ( ( 'Zuo et al. 1997, electron and X-ray', 293.0, b( z, 'B' ) ),
             ( 'Tsirelson et al. 1998, X-ray', 293.0,
               u( t['Table 2 Experiment'] ) ),
             ( 'Tsirelson et al. 1998, electron', 293.0,
               u( t['text p. 11'] ) ),
             ( 'Sasaki et al. 1979, X-ray', 296.65, b( s, 'B' ) ) )

def elastic_velocities( c = None ):
    # Sound velocities (km/s) of measured elastic constants (by default those
    # of Table 4 of Sangster et al.), with the density of the data file:
    # [(direction, polarisation, v)].
    return produce.elastic_velocities(
        1e3 * NC.createInfo( str( out( fn ) ) ).density, c )

def produce_c():
    # C11, C12, C44 (Pa) of Table 4 of Sangster et al.
    r = rows( 'sangster1970_table4.csv' )[0]
    return tuple( 100e9 * float( r[k] ) for k in ( 'C11', 'C12', 'C44' ) )

def sound_all():
    # {key: [(direction, polarisation, v)]} of the calculations.
    res = { k : phonopy( k )['sound'] for k in ( 'phonondb', 'mp' ) }
    res.update( { f'shell{k}' : v['sound'] for k, v in shell().items() } )
    return res

def lo_points():
    # (direction, xi, f, err, f of model D) of Table 1 of Sangster et al.
    return [ ( r['direction'], float( r['q'] ),
               float( r['experiment_THz'] ),
               float( r['experiment_err_THz'] ), float( r['D'] ) )
             for r in rows( 'sangster1970_table1.csv' ) ]

def calc_bands():
    # {key: bands} of shell models D and G, phonondb and the Materials
    # Project.
    res = { 'shellD' : shell()['D']['bands'],
            'shellG' : shell()['G']['bands'] }
    res.update( { k : phonopy( k )['bands'] for k in ( 'phonondb', 'mp' ) } )
    return res

def lo_deviation( bands ):
    # Calculated minus measured LO frequencies (THz) of Table 1: at the xi
    # of each point, the calculated branch nearest to the frequency printed
    # for model D (which identifies the LO branch, also beyond K along
    # (qq0), where it is not the highest).
    dirs = { v[0] : k for k, v in directions.items() }
    out_ = []
    for d, x, f, _, fd in lo_points():
        b = bands[dirs[d]]
        fc = min( ( np.interp( x, b['xi'], y ) for y in b['branches'] ),
                  key = lambda v: abs( v - fd ) )
        out_.append( fc - f )
    return np.array( out_ )

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 file (O at 0,0,1/2)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Mg', 'O', 6 ), ) )
    review.plot_structures( s, 0, 'MgO' )

def plot_vdos():
    curves = [ ( lbl, { el : compare.full_vdos( f, el ) for el in elements } )
               for lbl, f in dyn() ]
    review.plot_vdos( curves, fractions, 0.095 )

CAL = 4.184 # J per thermochemical calorie

def barron():
    # Measured T (K) and Cp (J/(K mol MgO)) of the Appendix of Barron et al.
    r = rows( 'barron1959_appendix.csv' )
    return ( np.array( [ float( x['T'] ) for x in r ] ),
             CAL * np.array( [ float( x['Cp'] ) for x in r ] ) )

def barron_cv():
    # {T: Cv (J/(K mol MgO))} of Table 2 of Barron et al., Cp minus Cp-Cv
    # (not printed below 75K, where it is below 0.1%).
    return { float( x['T'] ) : CAL * ( float( x['Cp'].strip( '()' ) )
                                       - float( x['CpCv'] or 0 ) )
             for x in rows( 'barron1959_table2.csv' ) }

def gmelin():
    # T (K) and Cp (J/(K mol MgO)) of the heat capacity table of Gmelin 1969
    # (smoothed, sintered powder), flagged rows left out.
    r = [ x for x in rows( 'gmelin1969_cp.csv' ) if not x['flag'] ]
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             1e-3 * np.array( [ float( x['Cp_mJ_per_K_mol'] ) for x in r ] ) )

def gmelin_numbers():
    # Cv of the candidates against Gmelin's Cp, his Cp against Barron et al.
    # (Table 2, Cp), and the entropy at 273.15 K.
    Tg, cpg = gmelin()
    cpb = { float( x['T'] ) : CAL * float( x['Cp'].strip( '()' ) )
            for x in rows( 'barron1959_table2.csv' ) }
    common = [ t for t in Tg if t in cpb and t >= 10 ]
    print( 'Cp(Gmelin)/Cp(Barron et al., Table 2)-1: ' + ', '.join(
        f'{t:g}K {cpg[Tg == t][0] / cpb[t] - 1:+.1%}' for t in common ) )
    sel = [ 4, 10, 20, 30, 50, 70, 90, 100, 200, 270, 300, 320 ]
    txt = { r['quantity'] : float( r['value'] )
            for r in rows( 'gmelin1969_text.csv' ) }
    # Entropy of the Cp table (T^3 law below 4 K, Cp/T interpolated
    # linearly), at 273.15 K, where Gmelin prints 27.2 J/(K mol), and
    # 298.15 K.
    x = np.linspace( Tg[0], 298.15, 30000 )
    y = np.interp( x, Tg, cpg / Tg )
    sg = { t : cpg[0] / 3 + np.trapezoid( y[x <= t], x[x <= t] )
           for t in ( 273.15, 298.15 ) }
    print( f'entropy of the Cp of Gmelin: {sg[273.15]:.2f} at 273.15K,'
           f' {sg[298.15]:.2f} J/(K mol) at 298.15K (printed'
           f' {txt["S_273.15K"]:g} for 273.15K)' )
    out = {}
    for lbl, f in dyn():
        d = 2 * compare.cv_file( f, Tg ) / cpg - 1
        out[lbl] = dict( zip( Tg, d, strict = True ) )
        s298 = 2 * compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: Cv/Cp(Gmelin)-1 ' + ', '.join(
            f'{t:g}K {out[lbl][t]:+.1%}' for t in sel ) + f'; S(298.15K)'
            f' {s298:.2f} J/(K mol)' )
    return out

def barron_ratio( f, t ):
    # Harmonic Cv of data file f over Cv of Table 2 of Barron et al. - 1.
    return 2 * compare.cv_file( f, [ t ] )[0] / barron_cv()[t] - 1

def plot_heatcapacity():
    # Cv of the candidates per mol of atoms from 5 to 320K against the
    # measured Cp of Barron et al. and Cp of NIST-JANAF, and Cv/Cp-1 at the
    # measured points. Printed: Cv/Cv(Barron et al., Table 2)-1 at its
    # temperatures, Cv/Cp(NIST-JANAF)-1, and apparent Debye temperatures at
    # 2K (Barron et al.: 946(4)K at 0K).
    plt = plots.plt()
    T, cp, _ = compare.janaf( janaf_table, tmin = 50, tmax = 400 )
    cp = cp / 2
    Tb, cpb = barron()
    cpb = cpb / 2
    Tc = np.linspace( 5, 320, 316 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    t2 = [ t for t in barron_cv() if t >= 10 ]
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        axs[1].plot( Tb, 100 * ( compare.cv_file( f, Tb ) / cpb - 1 ),
                     **{ **st, 'ls' : 'none', 'marker' : 'o', 'ms' : 2 } )
        r = compare.cv_file( f, T ) / cp - 1
        theta = 2 * ( 12 * np.pi**4 / 5 * 8.314462618
                      / compare.cv_file( f, [ 2.0 ] )[0] )**( 1 / 3 )
        print( f'{lbl}: Cv/Cv(Barron et al.)-1 ' + ', '.join(
            f'{t:g}K {barron_ratio( f, t ):+.1%}' for t in t2 )
            + '; Cv/Cp(NIST-JANAF)-1 ' + ', '.join(
                f'{t:g}K {x:+.1%}' for t, x in zip( T, r, strict = True ) )
            + f'; Debye temperature at 2K {theta:.0f}K' )
    axs[0].plot( Tb, cpb, 'ks', ms = 2.5, mfc = 'none',
                 label = compare.measured( 'Cp, Barron et al. 1959' ) )
    Tg, cpg = gmelin()
    axs[0].plot( Tg, cpg / 2, 'k^', ms = 3, mfc = 'none',
                 label = compare.measured( 'Cp, Gmelin 1969 (smoothed)' ) )
    axs[0].plot( T, cp, 'ko', ms = 3, label = compare.measured(
        'Cp, NIST-JANAF Mg-008 (evaluation of calorimetry)' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(Barron et al.) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 320 )
    axs[1].set_ylim( -5, 20 )
    plots.save( fig, 'heatcapacity.svg' )

def shell_table():
    # Numbers of the shell models of Sangster et al. (VDOS of
    # output/vdos_sangster<key>.txt) and of the other calculations for the
    # README: msd at 300K, Cv/Cp-1 and S/S-1 against NIST-JANAF, and Cv
    # against that of Barron et al. at 20 and 50K (mesh sums, so not lower,
    # where the meshes of A to C and E to G are too coarse).
    T, cp, S = compare.janaf( janaf_table )
    cvb = barron_cv()
    def at( arr, t ):
        return arr[np.argmin( np.abs( T - t ) )]
    sh = shell()
    for key, f in ( *( ( f'shell {k}', f'sangster{k}' ) for k in shell_keys ),
                    ( 'phonondb', 'phonondb' ), ( 'mp', 'mp' ) ):
        E, c = review.read_curves( out( f'vdos_{f}.txt' ) )
        g = { el : c[el] / np.trapezoid( c[el], E ) for el in elements }
        def tot( fun, t, E = E, g = g ):
            return sum( fun( E, g[el], t ) for el in elements )
        if key.startswith( 'shell' ):
            m = sh[key[-1]]['msd']
            i = m['temperatures'].index( 300 )
            msd = f'{m["Mg"][i]:.5f}/{m["O"][i]:.5f}'
        else:
            e = phonopy( key )['elements']
            msd = f'{e["Mg"]["msd"]:.5f}/{e["O"]["msd"]:.5f} (293K)'
        print( f'{key}: msd(300K) Mg/O {msd}, Cv/Cp-1 ' + ' '.join(
            f'{t:g}K {tot( compare.cv, t ) / at( cp, t ) - 1:+.1%}'
            for t in ( 100, 200, 298.15 ) ) + ', S/S-1 ' + ' '.join(
                f'{t:g}K {tot( compare.entropy, t ) / at( S, t ) - 1:+.1%}'
                for t in ( 100, 298.15 ) )
              + ', Cv/Cv(Barron et al.)-1 ' + ' '.join(
                  f'{t:g}K {tot( compare.cv, t ) / cvb[t] - 1:+.1%}'
                  for t in ( 20.0, 50.0 ) ) )

def plot_thermo():
    review.plot_thermo( dyn(), janaf_table, 2, 1500,
                        ( 100, 200, 298.15, 500, 1000, 1500 ) )

def butt():
    # msd (Aa^2) and error of Mg and O from the B recommended at 293K by
    # Butt et al. 1993 (Table 1, combined from ten studies, not in the mean
    # of measured_msd).
    r = { x['quantity'] : ( float( x['value'] ), float( x['esd'] ) )
          for x in rows( 'butt1993_table1_mgo.csv' ) }
    return { 'Mg' : tuple( B2U * x for x in r['B+ (Mg)'] ),
             'O' : tuple( B2U * x for x in r['B- (O)'] ) }

def plot_msd():
    meas = [ ( compare.measured( lbl ), t, { e : u[0] for e, u in v.items() } )
             for lbl, t, v in measured_msd() ]
    meas.append( ( compare.measured( 'Butt et al. 1993, recommended' ), 293.0,
                   { e : u[0] for e, u in butt().items() } ) )
    review.plot_msd( dyn(), elements, meas, tmax = 1000 )
    for lbl, t, u in meas:
        print( f'{lbl}: ' + ', '.join(
            f'{e} {u[e]:.5f} ' + ' '.join(
                f'{v[e] / u[e] - 1:+.1%}' for v in
                ( review.msd_at( f, t ) for _, f in dyn() ) )
            for e in elements ) + ' (curves in the order of dyn() / data'
               ' - 1)' )
    for lbl, f in dyn():
        print( f'{lbl}: msd at 0, 77 and 293K ' + ', '.join(
            f'{t:g}K ' + '/'.join( f'{x:.5f}' for x in review.msd_at(
                f, max( t, 0.01 ) ).values() ) for t in ( 0, 77, 293 ) ) )

def plot_xs():
    # Total cross sections of the NCrystal 4.4.6 file and the proposed one,
    # polycrystal and without Bragg scattering, at 293.15 and 77K, and,
    # printed, the ratios of the candidates to the NCrystal 4.4.6 file below
    # the Bragg cut-off (4.86Aa).
    review.plot_xs( ( ( 'NCrystal 4.4.6 file', inp( fn ), '--' ),
                      ( 'proposed file', out( fn ), '-' ) ), ( 293.15, 77 ) )
    wl = np.array( [ 5.0, 6.0, 8.0, 10.0 ] )
    for t in ( 293.15, 77 ):
        ref = compare.total_xs( NC.load( f'{inp( fn )};temp={t}K' ), wl )
        for lbl, f in dyn()[1:]:
            r = compare.total_xs( NC.load( f'{f};temp={t}K' ), wl ) / ref
            print( f'{lbl} / NCrystal 4.4.6 at {t:g}K: ' + ', '.join(
                f'{w:g}Aa {x - 1:+.1%}' for w, x in zip( wl, r,
                                                         strict = True ) ) )

def plot_exfor():
    # Total cross sections of the candidates (polycrystal and without Bragg
    # scattering) at 293K against Harvey and Smith (single crystal, EXFOR
    # 13761005) and Rayburn and Wollan (1.44eV), per atom. Printed: mean
    # ratios over ranges of energy.
    plt = plots.plt()
    E = np.geomspace( 1e-3, 100, 700 )
    fig, ax = plt.subplots( figsize = ( 6.4, 4.0 ), layout = 'constrained' )
    lbls = [ lb for lb, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( lbls ), strict = True ):
        for cfg, ls in ( ( '', '-' ), ( ';bragg=0', ':' ) ):
            m = NC.load( f'{f};temp=293.15K{cfg}' )
            ax.plot( E, compare.total_xs( m, NC.ekin2wl( E ) ),
                     label = f'{lbl}{", no Bragg" if cfg else ""}',
                     **{ **st, 'ls' : ls } )
    e, xs, _ = compare.exfor( '13761005' )
    e, xs = np.asarray( e ), np.asarray( xs ) / 2
    sel = e <= 100
    ax.plot( e[sel], xs[sel], '.', ms = 1.5, color = 'k',
             label = compare.measured( 'Harvey and Smith 1977, single crystal'
                                       ' (EXFOR 13761005), /2' ) )
    er, xr, cr = compare.exfor( '11026035' )
    ax.errorbar( er, np.asarray( xr ) / 2, np.asarray( cr['DATA-ERR'] ) / 2,
                 fmt = 's', ms = 4, mfc = 'none', color = 'k',
                 label = compare.measured( 'Rayburn and Wollan 1965 (EXFOR'
                                           ' 11026035), /2' ) )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn/atom]' )
    ax.set_xlim( E[0], E[-1] )
    ax.set_ylim( 0, 5 )
    ax.legend( frameon = False, fontsize = 5, ncols = 2 )
    plots.save( fig, 'xs_exfor.svg' )
    for lbl, f in dyn():
        for cfg in ( '', ';bragg=0' ):
            m = NC.load( f'{f};temp=293.15K{cfg}' )
            r = xs / compare.total_xs( m, NC.ekin2wl( e ) )
            rr = xr[0] / 2 / compare.total_xs( m, NC.ekin2wl( er[0] ) )
            print( f'EXFOR 13761005 / {lbl}{cfg}: ' + ', '.join(
                f'{lo:g}-{hi:g}eV {np.mean( r[( e >= lo ) & ( e < hi )] ):.3f}'
                for lo, hi in ( ( 0.017, 0.05 ), ( 0.05, 0.2 ), ( 0.2, 1 ),
                                ( 1, 10 ), ( 10, 100 ) ) )
                   + f'; EXFOR 11026035 {rr:.3f}' )

def thiyagarajan( wl_nm ):
    # Total cross section (b per MgO) of a single crystal of MgO at 77K, of
    # the fit of Thiyagarajan et al. (1998) quoted by Barker et al. (2008),
    # and the part of its linear term that absorption gives.
    r = { k : value( v )[0] for k, v in rows( 'barker2008_table3.csv' )[0]
          .items() if k != 'material' }
    lam = np.asarray( wl_nm )
    sig = ( r['A'] * lam + r['Sigma_fa'] * ( 1 - np.exp(
        -r['B'] * 1e-3 / lam**2 - r['D'] * 1e-5 / lam**4 ) ) )
    return sig / r['N'], r['A_abs'] * lam / r['N']

cold_wl = np.array( [ 0.5, 0.6, 0.8, 1.0, 1.2, 1.4 ] )

def cold_ratios():
    # {key: fit/curve - 1 at cold_wl} for the curves without Bragg
    # scattering at 77K, and the largest difference of the candidates to
    # the NCrystal 4.4.6 file there, at 77 and 293.15K.
    fit, _ = thiyagarajan( cold_wl )
    files = dict( zip( dyn_keys, ( x for _, x in dyn() ), strict = True ) )
    def xs( f, t ):
        return 2 * compare.total_xs( NC.load( f'{f};temp={t}K;bragg=0' ),
                                     10 * cold_wl )
    res = { k : fit / xs( f, 77 ) - 1 for k, f in files.items() }
    res['spread'] = { t : max( np.abs( xs( f, t ) / xs( files['old'], t )
                                       - 1 ).max() for f in files.values() )
                      for t in ( 77, 293.15 ) }
    res['abs'] = { k : np.min( 2 * NC.load( f'{f};temp=77K;bragg=0' )
                               .absorption.xsect( wl = 10 * cold_wl )
                               / xs( f, 77 ) ) for k, f in files.items() }
    # Ratio of the cross sections at 293.15 and 77K (0.5nm), which cancels a
    # constant excess such as absorption by impurities, and shell model G
    # over D - 1 at 0.5 and 1nm at both temperatures.
    res['ratio'] = { k : xs( f, 293.15 )[0] / xs( f, 77 )[0]
                     for k, f in files.items() }
    res['g_d'] = { t : ( xs( files['g'], t ) / xs( files['new'], t ) - 1 )[
        [ 0, 3 ] ] for t in ( 77, 293.15 ) }
    return res

def plot_cold():
    # Total cross sections at 77K without Bragg scattering, per MgO, from
    # 0.2 to 1.5 nm, against the fit of Thiyagarajan et al. (1998). Printed:
    # the ratios at cold_wl.
    plt = plots.plt()
    wl = np.linspace( 0.2, 1.5, 300 )
    fig, ax = plt.subplots( figsize = ( 6.4, 4.0 ), layout = 'constrained' )
    lbls = [ lb for lb, _ in dyn() ]
    for i, ( ( lbl, f ), st ) in enumerate( zip( dyn(), compare.styles(
            lbls ), strict = True ) ):
        for t, ls in ( ( 77, '-' ), ( 293.15, ':' ) )[:2 if i < 2 else 1]:
            m = NC.load( f'{f};temp={t}K;bragg=0' )
            ax.plot( wl, 2 * compare.total_xs( m, 10 * wl ),
                     label = f'{lbl}, {t:g}K', **{ **st, 'ls' : ls } )
    fit, absorb = thiyagarajan( wl )
    ax.plot( wl, fit, color = 'k', ls = '--', label = compare.measured(
        'fit of Thiyagarajan et al. 1998, single crystal at 77K (range of the'
        ' data not known)' ) )
    ax.plot( wl, absorb, color = 'grey', ls = '-.',
             label = 'absorption (Barker et al. 2008, Table 2)' )
    ax.axvline( 0.486, color = 'grey', lw = 0.5 )
    ax.set_xlabel( 'Wavelength [nm]' )
    ax.set_ylabel( 'Total cross section [barn per MgO]' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.set_ylim( 0, 2 )
    ax.legend( frameon = False, fontsize = 5, ncols = 2 )
    plots.save( fig, 'xs_cold.svg' )
    r = cold_ratios()
    for k, lbl in zip( dyn_keys, lbls, strict = True ):
        print( f'Thiyagarajan fit / {lbl} (bragg=0, 77K) - 1: ' + ', '.join(
            f'{w:g}nm {x:+.1%}' for w, x in zip( cold_wl, r[k],
                                                  strict = True ) ) )
    print( 'largest difference of the candidates to NCrystal 4.4.6 at 0.5 to'
           ' 1.4nm (bragg=0): ' + ', '.join(
               f'{t:g}K {x:.1%}' for t, x in r['spread'].items() ) )
    print( 'cross section at 293.15K over 77K (0.5nm, bragg=0): ' + ', '.join(
        f'{lbl} {r["ratio"][k]:.3f}' for k, lbl in zip( dyn_keys, lbls,
                                                         strict = True ) ) )
    print( 'shell model G over D - 1 (bragg=0) at 0.5 and 1nm: ' + ', '.join(
        f'{t:g}K ' + ' '.join( f'{x:+.2%}' for x in v )
        for t, v in r['g_d'].items() ) )

def plot_dispersion():
    # Branches of shell models D and G, the Materials Project and phonondb
    # against the LO frequencies of Table 1 of Sangster et al., with the sound
    # velocities of the measured elastic constants as lines from Gamma.
    # Printed: LO deviations of all models, sound velocities.
    plt = plots.plt()
    calc = calc_bands()
    lbl = { 'shellD' : NEW, 'mp' : MP, 'phonondb' : PDB, 'shellG' : SG }
    sts = dict( zip( lbl.values(), compare.styles( list( lbl.values() ) ),
                     strict = True ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.2 ), sharey = True,
                             layout = 'constrained',
                             gridspec_kw = { 'width_ratios' : [ 2, 2, 1 ] } )
    lo = lo_points()
    ev = elastic_velocities()
    ey = elastic_velocities( produce.yoneda_c() )
    a = produce.cell['a']
    for ax, ( dn, ( sd, h, sdir ) ) in zip( axs, directions.items(),
                                            strict = True ):
        for k, b in calc.items():
            st = sts[lbl[k]]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], f, color = st['color'],
                         lw = st['lw'], ls = st.get( 'ls', '-' ),
                         label = lbl[k] if i == 0 and dn == 'Gamma-X'
                         else None )
        p = [ x for x in lo if x[0] == sd ]
        ax.errorbar( [ x[1] for x in p ], [ x[2] for x in p ],
                     [ x[3] for x in p ], fmt = 'o', ms = 4, mfc = 'none',
                     color = 'k', label = compare.measured(
                         'LO, Sangster et al. 1970 (neutrons)' )
                     if dn == 'Gamma-X' else None )
        qn = 2 * np.pi / a * np.linalg.norm( h ) # 1/Aa at xi=1
        for ( d, pol, v ), ( _, _, vy ) in zip( ev, ey, strict = True ):
            if d == sdir:
                x = np.array( [ 0, 0.15 ] )
                ax.plot( x, v * 10 * qn * x / ( 2 * np.pi ), 'k:', lw = 1.5,
                         zorder = 5, label = compare.measured(
                             'sound velocities, elastic constants of'
                             ' Sangster et al. 1970' )
                         if dn == 'Gamma-X' and pol == '[100]' else None )
                ax.plot( x, vy * 10 * qn * x / ( 2 * np.pi ), 'k--', lw = 1,
                         zorder = 5, label = compare.measured(
                             'sound velocities, elastic constants of'
                             ' Yoneda 1990 (ultrasonic)' )
                         if dn == 'Gamma-X' and pol == '[100]' else None )
        ax.set_title( f'{dn} {sd}', fontsize = 9 )
        ax.set_xlim( 0, h and max( calc['shellD'][dn]['xi'] ) )
        ax.set_xlabel( 'xi [2 pi/a]' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 23 )
    fig.legend( loc = 'outside lower center', ncols = 3, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )
    sh = shell()
    for k in shell_keys:
        d = lo_deviation( sh[k]['bands'] )
        rms = np.sqrt( np.mean( d**2 ) )
        print( f'LO, shell {k}: calc-measured rms {rms:.2f}'
               f' THz, max {d[np.abs( d ).argmax()]:+.2f}' )
    for k in ( 'mp', 'phonondb' ):
        d = lo_deviation( calc[k] )
        print( f'LO, {k}: calc-measured rms {np.sqrt( np.mean( d**2 ) ):.2f}'
               f' THz, max {d[np.abs( d ).argmax()]:+.2f}, mean'
               f' {d.mean():+.2f}' )
    sv = sound_all()
    for i, ( d, p, v ) in enumerate( ev ):
        print( f'sound {d} {p}: elastic constants {v:.3f} km/s, ' + ', '.join(
            f'{k} {x[i][2] / v - 1:+.1%}' for k, x in sv.items()
            if k in ( 'shellD', 'shellG', 'mp', 'phonondb' ) ) )
    for k, x in sv.items():
        dv = [ x[i][2] / v - 1 for i, ( _, _, v ) in enumerate( ev ) ]
        dy = [ x[i][2] / v - 1 for i, ( _, _, v ) in enumerate( ey ) ]
        print( f'sound {k}: max deviation {max( dv, key = abs ):+.1%},'
               f' against Yoneda 1990 {max( dy, key = abs ):+.1%} (' +
               ' '.join( f'{v:+.1%}' for v in dy ) + ')' )
    for ( d, p, v ), ( _, _, vy ) in zip( ev, ey, strict = True ):
        print( f'sound {d} {p}: Yoneda 1990 {vy:.3f} km/s, Sangster et al.'
               f' {v / vy - 1:+.1%}' )
    for lbl, c in ( ( 'Sangster et al. 1970',
                      tuple( 1e-9 * x for x in produce_c() ) ),
                    ( 'Yoneda 1990', produce.yoneda_c() ) ):
        print( f'Debye temperature of the elastic constants of {lbl} ('
               + ', '.join( f'{x:.2f}' for x in c ) + ' GPa):'
               f' {produce.elastic_debye( c ):.1f} K' )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6 file', inp( fn ) ), *dyn() ],
                    elements )
    sh = shell()
    print( 'breathing.py against rocksalt.py (max |df|, THz): ' + ', '.join(
        f'{k} {v["check_rocksalt_THz"]:.1e}' for k, v in sh.items()
        if 'check_rocksalt_THz' in v ) )
    for k in ( 'phonondb', 'mp' ):
        p = phonopy( k )
        print( f'{k}: a {p["a"]} Aa, Gamma {p["gamma"]}' )
    for k, v in sh.items():
        print( f'shell {k}: Gamma {v["gamma"]}' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

SANGSTER = ref( [ 'M.J.L.Sangster', 'G.Peckham', 'D.H.Saunderson' ],
                'Lattice dynamics of magnesium oxide', 'Journal of Physics C'
                ' 3 (1970) 1026-1036', 1970, '10.1088/0022-3719/3/5/017' )
YONEDA = ref( [ 'A.Yoneda' ], 'Pressure derivatives of elastic constants of'
              ' single crystal MgO and MgAl2O4', 'Journal of Physics of the'
              ' Earth 38 (1990) 19-55', 1990, '10.4294/jpe1952.38.19' )
JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
             ' Edition, table Mg-008 (magnesium oxide)', 'Journal of'
             ' Physical and Chemical Reference Data, Monograph 9 (1998)',
             1998, '10.18434/T42S31' )
ZUO = ref( [ 'J.M.Zuo', 'M.O\'Keeffe', 'P.Rez', 'J.C.H.Spence' ], 'Charge'
           ' density of MgO: implications of precise new measurements for'
           ' theory', 'Physical Review Letters 78 (1997) 4777-4780', 1997,
           '10.1103/PhysRevLett.78.4777' )
TSIRELSON = ref( [ 'V.G.Tsirelson', 'A.S.Avilov', 'Yu.A.Abramov',
                   'E.L.Belokoneva', 'R.Kitaneh', 'D.Feil' ], 'X-ray and'
                 ' electron diffraction study of MgO', 'Acta'
                 ' Crystallographica B54 (1998) 8-17', 1998,
                 '10.1107/S0108768197008963' )
SASAKI = ref( [ 'S.Sasaki', 'K.Fujino', 'Y.Takeuchi' ], 'X-ray'
              ' determination of electron-density distributions in oxides,'
              ' MgO, MnO, CoO, and NiO, and atomic scattering factors of'
              ' their constituent atoms', 'Proceedings of the Japan Academy,'
              ' Series B 55 (1979) 43-48', 1979, '10.2183/pjab.55.43' )

def export_msd():
    # Displacements of Mg and O, one data set per measurement and element.
    t = { r['where'] : r for r in rows( 'tsirelson1998.csv' ) }
    z = rows( 'zuo1997.csv' )[0]
    s = rows( 'sasaki1979.csv' )[0]
    for el in elements:
        b, db = value( z[f'B_{el}_AA2'] )
        compare.export_literature(
            f'zuo1997_mgo_{el.lower()}', ZUO,
            f'Debye-Waller factor B of {el} in MgO at room temperature'
            ' (taken as 293 K), from convergent beam electron diffraction'
            ' on a single crystal (low-order reflections) together with the'
            ' X-ray structure factors of Lawrence (1973) from (511) up, text'
            ' of p. 4777 of the publication (Table II gives the same within'
            ' 0.001 Aa^2).', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b ],
                'b_err_AA2' : [ db ] } ] )
        u, du = value( t['Table 2 Experiment'][f'U_{el}_AA2'] )
        compare.export_literature(
            f'tsirelson1998_mgo_{el.lower()}', TSIRELSON,
            f'Mean squared displacement U of {el} in MgO at 293 K from X-ray'
            ' diffraction on a single crystal (Mo Ka), refined over the'
            ' high-order reflections, Table 2 of the publication (kappa'
            ' model; Table 1 gives the same with larger uncertainties).',
            'msd', [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ u ],
                       'msd_err_AA2' : [ du ] } ] )
        u, du = value( t['text p. 11'][f'U_{el}_AA2'] )
        compare.export_literature(
            f'tsirelson1998_mgo_electron_{el.lower()}', TSIRELSON,
            f'Mean squared displacement U of {el} in MgO from electron'
            ' diffraction on thin films, refined over the high-order'
            ' reflections, text of p. 11 of the publication. Room'
            ' temperature taken as 293 K.', 'msd',
            [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ u ],
                'msd_err_AA2' : [ du ] } ] )
        b, db = value( s[f'B_{el}_AA2'] )
        compare.export_literature(
            f'sasaki1979_mgo_{el.lower()}', SASAKI,
            f'Debye-Waller factor B of {el} in MgO at 23.5 C from X-ray'
            ' diffraction (Mo Ka) on a sphere of a synthetic single crystal,'
            ' p. 44 of the publication. Not corrected for thermal diffuse'
            ' scattering, which lowers B.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 296.65 ], 'b_AA2' : [ b ],
                'b_err_AA2' : [ db ] } ] )

BUTT = ref( [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation of'
           ' temperature factors of cubic compounds', 'Acta'
           ' Crystallographica A49 (1993) 171-174', 1993,
           '10.1107/S0108767392006974' )

def export_butt():
    for el, sign in ( ( 'Mg', 'B+' ), ( 'O', 'B-' ) ):
        u, du = butt()[el]
        compare.export_literature(
            f'butt1993_mgo_{el.lower()}', BUTT,
            f'Recommended temperature factor B of {el} in MgO at room'
            f' temperature (293 K), {sign} of Table 1 of the publication,'
            ' weighted mean of the diffraction values of ten studies from'
            ' 1964 to 1988 (with and without correction for thermal diffuse'
            ' scattering), with its esd.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ],
                'b_AA2' : [ round( u / B2U, 4 ) ],
                'b_err_AA2' : [ round( du / B2U, 4 ) ] } ] )

BOIOCCHI = ref( [ 'M.Boiocchi', 'F.Caucia', 'M.Merli', 'D.Prella',
                  'L.Ungaretti' ], 'Crystal-chemical reasons for the'
                ' immiscibility of periclase and wustite under lithospheric'
                ' P,T conditions', 'European Journal of Mineralogy 13 (2001)'
                ' 871-881', 2001, '10.1127/0935-1221/2001/0013/0871' )
MERLI = ref( [ 'M.Merli', 'A.Pavese', 'M.Ranzini' ], 'Study of the electron'
             ' density in MgO, (Mg0.963Fe0.037)O and Cu2O by the maximum'
             ' entropy method and multipole refinements: comparison between'
             ' methods', 'Physics and Chemistry of Minerals 29 (2002)'
             ' 455-464', 2002, '10.1007/s00269-002-0253-7' )
cod_uiso_sources = ( ( 'boiocchi2001', BOIOCCHI, 9005513 ),
                     ( 'merli2002', MERLI, 9007058 ) )

def cod_uiso( code ):
    # {element: Uiso} of the site loop of a COD CIF (rows: label, x, y, z,
    # Uiso).
    res = {}
    for line in inp( f'cod_{code}.cif' ).read_text().splitlines():
        w = line.split()
        if len( w ) == 5 and w[0] in elements:
            res[w[0]] = float( w[4] )
    return res

def export_cod_msd():
    # Uiso of COD entries of X-ray refinements whose publications were not
    # checked (temperature and uncertainties not given in the CIFs).
    for key, reference, code in cod_uiso_sources:
        u = cod_uiso( code )
        for el in elements:
            compare.export_literature(
                f'{key}_mgo_{el.lower()}', reference,
                f'Mean squared displacement Uiso of {el} in MgO from a'
                ' refinement of X-ray diffraction data on a single crystal,'
                f' as given in COD {code}. The CIF gives neither the'
                ' temperature (taken as room temperature, 293 K) nor'
                ' uncertainties.', 'msd',
                [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ u[el] ] } ] )

def export_dispersion():
    # LO frequencies and sound velocities measured, and the branches of the
    # three calculations.
    dirs = { v[0] : k for k, v in directions.items() }
    series = []
    for sd, dn in dirs.items():
        p = sorted( ( x for x in lo_points() if x[0] == sd ),
                    key = lambda x: x[1] )
        series.append( { 'temperature_K' : 293.0, 'direction' : dn,
                         'branch' : 'LO', 'xi' : [ x[1] for x in p ],
                         'frequency_THz' : [ x[2] for x in p ],
                         'frequency_err_THz' : [ x[3] for x in p ] } )
    compare.export_literature(
        'sangster1970_mgo_lo', SANGSTER,
        'Frequencies of the longitudinal optical (LO) phonons of a single'
        ' crystal of MgO (28 cm^3) measured at room temperature (taken as'
        ' 293 K) by inelastic neutron scattering (triple-axis spectrometer'
        ' at DIDO, Harwell, with a hot source), Table 1 of the publication,'
        ' along (xi,0,0), (xi,xi,0) and (xi,xi,xi) in units of 2 pi/a, one'
        ' series per direction. The other branches, measured by Peckham'
        ' (1967), are not tabulated there.', 'dispersion', series )
    sdir = { v[2] : k for k, v in directions.items() }
    compare.export_literature(
        'sangster1970_mgo_sound', SANGSTER,
        'Sound velocities of MgO at room temperature (taken as 293 K) from'
        ' the measured elastic constants given in Table 4 of the'
        ' publication (C11 = 289.17, C12 = 87.96, C44 = 154.61 GPa), as'
        ' v = sqrt(C/rho) with the density 3.585 g/cm^3 of a = 4.211 Aa,'
        ' along [100], [110] and [111], one series per wave, with the'
        ' polarisation of the transverse waves (TA) in its label.',
        'sound_velocity', [ {
            'temperature_K' : 293.0, 'direction' : sdir[d],
            'branch' : 'LA' if p == d else f'TA {p}',
            'velocity_m_per_s' : round( 1e3 * v ),
            'method' : 'elastic constants' } for d, p, v in
                            elastic_velocities() ] )
    c = produce.yoneda_c()
    compare.export_literature(
        'yoneda1990_mgo_sound', YONEDA,
        'Sound velocities of MgO at room temperature (taken as 293 K) from'
        ' the adiabatic elastic constants measured by ultrasonic pulse echo'
        ' on a single crystal (Table 4 of the publication, C11 = {}, C12 = {},'
        ' C44 = {} GPa, within 1.2 GPa of four earlier ultrasonic studies'
        ' listed there), as v = sqrt(C/rho) with the density 3.585 g/cm^3 of'
        ' a = 4.211 Aa (the sample: 3.584), along [100], [110] and [111], one'
        ' series per wave, with the polarisation of the transverse waves (TA)'
        ' in its label.'.format( *c ),
        'sound_velocity', [ {
            'temperature_K' : 293.0, 'direction' : sdir[d],
            'branch' : 'LA' if p == d else f'TA {p}',
            'velocity_m_per_s' : round( 1e3 * v ),
            'method' : 'elastic constants' } for d, p, v in
                            elastic_velocities( c ) ] )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell,'
              ' xi in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors.' )
    def bands_series( bands ):
        return [ { 'direction' : dn, 'xi' : b['xi'],
                   'frequency_THz' : [ x + 0.0 for x in f ] }
                 for dn, b in bands.items() for f in b['branches'] ]
    compare.export_literature(
        'sangster1970_mgo_model_d', SANGSTER,
        'Phonon branches of MgO calculated in ncrystal-dataprep'
        ' (materials/MgO_sg225_Periclase, scripts/breathing.py) from the'
        ' parameters of the breathing shell model D of Table 3 of the'
        ' publication at a = 4.211 Aa, the calculation behind the phonon'
        f' spectra of {fn}. At xi = 0 the limit along the direction (LO'
        ' split from TO)' + along, 'dispersion',
        bands_series( shell()['D']['bands'] ), calculated = True )
    compare.export_literature(
        'sangster1970_mgo_model_g', SANGSTER,
        'Phonon branches of MgO calculated in ncrystal-dataprep'
        ' (materials/MgO_sg225_Periclase, scripts/breathing.py) from the'
        ' parameters of the breathing shell model G of Table 3 of the'
        ' publication (all nine fitted to the phonons measured by neutrons)'
        ' at a = 4.211 Aa, the calculation behind the phonon spectra of'
        f' {fn_g}. At xi = 0 the limit along the direction (LO split from'
        ' TO)' + along, 'dispersion',
        bands_series( shell()['G']['bands'] ), calculated = True )
    for key, ident, reference, origin, terms, stated_at in (
            ( 'phonondb', 'togo_phonondb_mp1265_mgo', ref(
                [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
              'Phonon branches of MgO calculated with phonopy from the force'
              ' constants of phonondb (A. Togo, PBEsol, with the non-analytic'
              ' term from Born charges), entry mp-1265,'
              f' https://mdr.nims.go.jp/datasets/{phonondb_uuid}, the same'
              f' calculation as the phonon spectra of {fn_pdb}',
              'CC-BY-4.0', f'https://mdr.nims.go.jp/datasets/{phonondb_uuid}'
              ),
            ( 'mp', 'materialsproject_mp1265_mgo', ref(
                [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                  'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                  'K.A.Persson' ], 'Commentary: The Materials Project: A'
                ' materials genome approach to accelerating materials'
                ' innovation', 'APL Materials 1 (2013) 011002', 2013,
                '10.1063/1.4812323' ),
              'Phonon branches of MgO calculated with phonopy from the force'
              ' constants of the Materials Project (pheasy, with the'
              ' non-analytic term from its Born charges), entry mp-1265,'
              ' https://www.materialsproject.org/materials/mp-1265, the same'
              f' calculation as the phonon spectra of {fn_mp}',
              'CC-BY-4.0', 'https://next-gen.materialsproject.org/about/terms'
              ) ):
        compare.export_literature(
            ident, reference, origin + along, 'dispersion',
            bands_series( phonopy( key )['bands'] ), terms = terms,
            stated_at = stated_at, calculated = True )

def export_janaf():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    for ident, q, k, v, what in (
            ( 'janaf_mg008_mgo', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_mg008_mgo_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of periclase per mol of MgO, from 100 to'
            ' 1500 K, from table Mg-008 of NIST-JANAF. An evaluation of'
            ' calorimetry, so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

BARRON = ref( [ 'T.H.K.Barron', 'W.T.Berg', 'J.A.Morrison' ], 'On the heat'
              ' capacity of crystalline magnesium oxide', 'Proceedings of the'
              ' Royal Society of London A 250 (1959) 70-83', 1959,
              '10.1098/rspa.1959.0051' )

GMELIN = ref( [ 'E.Gmelin' ], 'Thermal properties of alcaline-earth-oxides.'
              ' I. Specific heat measurements', 'Zeitschrift fuer'
              ' Naturforschung A 24 (1969) 1794-1800', 1969,
              '10.1515/zna-1969-1120' )

def export_gmelin():
    T, cp = gmelin()
    compare.export_literature(
        'gmelin1969_mgo', GMELIN, 'Heat capacity Cp of sintered MgO powder'
        ' (adiabatic calorimetry) from 4 to 320 K, per mol of MgO, smoothed'
        ' values of the table printed on p. 1799 (with the caption of Table'
        ' 5, the captions of Tables 4 and 5 being interchanged), uncertainty'
        ' below 0.8%. Left out: 150 K (printed 1820 for 18200), 180 and'
        ' 210 K (steps that break the smooth curve), and the second of the'
        ' two rows of 6 K.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : [
            float( f'{x:.5g}' ) for x in cp ] } ] )

def export_barron():
    T, cp = barron()
    compare.export_literature(
        'barron1959_mgo', BARRON, 'Heat capacity Cp of a single crystal of'
        ' MgO (adiabatic calorimetry) from 9.8 to 270 K, per mol of MgO,'
        ' Appendix of the publication (all 125 measured points, in printed'
        ' order), converted from cal/(K mol) with the thermochemical calorie'
        ' of 4.184 J.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : [
            float( f'{x:.5g}' ) for x in cp ] } ] )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    compare.export_datafile( fn_pdb )
    compare.export_datafile( fn_g )
    export_janaf()
    export_barron()
    export_gmelin()
    export_msd()
    export_butt()
    export_cod_msd()
    export_dispersion()

def numbers():
    # Numbers of the comments of the validation plots.
    temps, cp, S = compare.janaf( janaf_table )
    f = dict( zip( dyn_keys, ( x for _, x in dyn() ), strict = True ) )
    def cvr( k, t ):
        return 2 * compare.cv_file( f[k], [ t ] )[0] / cp[temps == t][0] - 1
    def sr( k, t ):
        return ( 2 * compare.entropy_file( f[k], [ t ] )[0]
                 / S[temps == t][0] - 1 )
    meas = measured_msd()
    msd = { k : review.msd_at( f[k], 293 ) for k in f }
    mean_meas = { el : np.mean( [ v[el][0] for _, _, v in meas ] )
                  for el in elements }
    ev = elastic_velocities()
    sv = sound_all()
    ey = elastic_velocities( produce.yoneda_c() )
    def svdev( k, e = ev ):
        return max( ( x[2] / v - 1 for x, ( _, _, v ) in zip(
            sv[k], e, strict = True ) ), key = abs )
    lo = { k : lo_deviation( b ) for k, b in calc_bands().items() }
    e, xs, _ = compare.exfor( '13761005' )
    e, xs = np.asarray( e ), np.asarray( xs ) / 2
    sel = ( e >= 1 ) & ( e < 10 )
    poly = NC.load( f'{f["new"]};temp=293.15K' )
    er, xr, _ = compare.exfor( '11026035' )
    zp = min( review.msd_at( f[k], 0.01 )['Mg'] for k in f )
    return { 'harvey' : np.mean( xs[sel] / compare.total_xs(
                 poly, NC.ekin2wl( e[sel] ) ) ) - 1,
             'rayburn' : xr[0] / 2 / compare.total_xs(
                 poly, NC.ekin2wl( er[0] ) ) - 1, 'zp' : zp,
             'cv': { k : ( cvr( k, 100 ), cvr( k, 298.15 ) ) for k in f },
             'cvb' : { k : tuple( barron_ratio( f[k], t )
                                  for t in ( 20.0, 50.0, 100.0 ) )
                       for k in f },
             'cvg' : { k : tuple( 2 * compare.cv_file( f[k], [ t ] )[0]
                                  / gmelin()[1][gmelin()[0] == t][0] - 1
                                  for t in ( 4.0, 10.0, 90.0, 100.0 ) )
                       for k in f },
             'theta' : 2 * ( 12 * np.pi**4 / 5 * 8.314462618 / compare.cv_file(
                 f['new'], [ 2.0 ] )[0] )**( 1 / 3 ),
             's' : { k : ( sr( k, 100 ), sr( k, 298.15 ) ) for k in f },
             'msd' : msd, 'meas' : mean_meas, 'sound' : {
                 k : svdev( k ) for k in ( 'shellD', 'shellG', 'mp',
                                           'phonondb' ) },
             'sound_y' : { k : svdev( k, ey ) for k in
                           ( 'shellD', 'shellG', 'mp', 'phonondb' ) },
             'ratio_meas' : [ v['O'][0] / v['Mg'][0] for _, _, v in meas ],
             'c44' : { k : sv[k][1][2] / ev[1][2] - 1
                       for k in ( 'mp', 'phonondb' ) },
             'lo' : { k : np.abs( v ).max() for k, v in lo.items() },
             'cold' : cold_ratios() }

def validation():
    n = numbers()
    msd = n['msd']
    cod = { k : cod_uiso( c ) for k, _, c in cod_uiso_sources }
    bt = butt()
    b = n['cvb']
    d2 = { k : max( b['max_second_difference'] for b in v.values() )
           for k, v in calc_bands().items() }
    def m( k, el ):
        return f'{msd[k][el]:.4f}'
    def dm( k, el ):
        return f'{msd[k][el] / n["meas"][el] - 1:+.0%}'
    return f'''\
# Validation of {fn} against the total cross sections of a single crystal
# and of Rayburn and Wollan, the heat capacity and entropy, the displacements
# of Mg and O from diffraction on single crystals, and the measured
# longitudinal optical phonons and sound velocities.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project (pheasy)"
reason = "VDOS from the force constants of the Materials Project (pheasy, \
mp-1265, with Born charges). Its displacements at 293K ({m( 'mp', 'Mg' )} and \
{m( 'mp', 'O' )} Aa^2 for Mg and O) are close to those of {fn}, and so is its \
heat capacity below 30K, but it is {b['mp'][1]:.1%} above the measured one at \
50K ({fn}: {b['new'][1]:+.1%}). Its shear waves set by C44 are \
{100 * abs( n['c44']['mp'] ):.1f}% \
slower than those of the measured elastic constants, and its longitudinal \
optical modes are up to {n['lo']['mp']:.1f} THz from those measured by \
neutrons ({fn}: {n['lo']['shellD']:.1f} THz)."
extra = true

[[datafile]]
file = "{fn_g}"
label = "shell model G (Sangster et al.)"
reason = "VDOS of the breathing shell model G of Sangster et al. (1970), \
all nine parameters fitted to the phonons measured by neutrons, none to the \
elastic and dielectric constants (its dielectric constants are 20% low). \
It is as good as {fn} or better on most tests: heat capacity \
{b['g'][0]:+.1%}, {b['g'][1]:+.1%} and {b['g'][2]:+.1%} from the measured \
one at 20, 50 and 100K ({fn}: {b['new'][0]:+.1%}, {b['new'][1]:+.1%}, \
{b['new'][2]:+.1%}), entropy at 298.15K {n['s']['g'][1]:+.1%} \
({n['s']['new'][1]:+.1%}), measured longitudinal optical modes within \
{n['lo']['shellG']:.2f} THz ({n['lo']['shellD']:.2f} THz), and sound \
velocities of the ultrasonic elastic constants within \
{100 * abs( n['sound_y']['shellG'] ):.1f}% \
({100 * abs( n['sound_y']['shellD'] ):.1f}%). But its displacement of O \
at 293K is {dm( 'g', 'O' )} from the mean measured one ({fn}: \
{dm( 'new', 'O' )}), and its ratio O/Mg {msd['g']['O'] / msd['g']['Mg']:.2f} \
is below the 1.05 to 1.16 measured ({fn}: \
{msd['new']['O'] / msd['new']['Mg']:.2f}). Below the Bragg cut-off its cross \
section is {100 * n['cold']['g_d'][293.15][0]:+.1f}% from that of {fn} at \
293K and {100 * n['cold']['g_d'][77][0]:+.1f}% at 77K."
extra = true

[[datafile]]
file = "{fn_pdb}"
label = "phonondb (PBEsol)"
reason = "VDOS from the phonon calculation of phonondb (PBEsol, mp-1265, with \
Born charges). Its shear waves set by C44 are \
{100 * abs( n['c44']['phonondb'] ):.1f}% slower than those of the measured \
elastic constants, so its heat capacity is {b['pdb'][1]:.1%} above the \
measured one at 50K ({fn}: {b['new'][1]:+.1%}), and Mg and O have the \
same displacements at 293K ({m( 'pdb', 'Mg' )} Aa^2), while diffraction gives \
Mg {100 * ( 1 - n['meas']['Mg'] / n['meas']['O'] ):.0f}% below O."
extra = true

[[plot]]
kind = "total_xs"
title = "single crystal and powder"
cfg = ["", "bragg=0"]
comment = "Single crystal of Harvey and Smith (time of flight at ORELA), and \
the value of Rayburn and Wollan at 1.44 eV (form of the sample not stated). \
Below 1 eV the crystal lies \
between the curves with and without Bragg scattering, as a crystal reflects \
some neutrons at all wavelengths shorter than 0.49 nm (twice the largest \
d-spacing), so it does not test the phonons. From 1 to 10 eV it agrees with \
the polycrystal curve within {n['harvey']:.1%} on average, and the value of \
Rayburn and Wollan is {n['rayburn']:.0%} above it, beyond its uncertainty of \
3%. Their values of other samples at 1.44 eV also differ from NCrystal by more \
than their uncertainties (Al2O3 and Si 7% and 9% above, SiO2 and Mg 1% and 2% \
below), so the difference does not point to the curve. No measured cross \
section of MgO at wavelengths longer than 0.49 nm (below the Bragg cut-off, \
where MgO is used as a filter) is in EXFOR. Thiyagarajan et al. (1998) \
measured a single crystal filter at 77 and 300 K. Their data are not shown, \
but the fit at 77 K that Barker et al. (2008) quote from them is \
{100 * n['cold']['new'].min():.0f} to {100 * n['cold']['new'].max():.0f}% \
above {fn} without Bragg scattering from 0.5 to 1.4 nm, and the excess grows \
with the wavelength, like absorption. At 77 K all curves are within \
{100 * n['cold']['spread'][77]:.1f}% of each other there, so this fit does \
not tell them apart. At 293 K they are within \
{100 * n['cold']['spread'][293.15]:.1f}%, and the ratio of the cross \
sections at 293 and 77 K at 0.5 nm, which cancels a constant excess such as \
absorption by impurities, is {n['cold']['ratio']['new']:.2f} for {fn} and \
{n['cold']['ratio']['old']:.2f} for NCrystal 4.4.6: the 300 K data of \
Thiyagarajan et al. would test this."
xmin = 1e-3
xmax = 100

[[plot.data]]
exfor = "13761005"
divide_by = 2
note = "single crystal"

[[plot.data]]
exfor = "11026035"
divide_by = 2
note = "form of the sample not stated"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Heat capacity of a single crystal measured by Barron et al. from \
9.8 to 270K, and of NIST-JANAF (an evaluation of calorimetry, from Barron et \
al. below 270K). {fn} is {b['new'][0]:+.1%} from the measurements at 20K, \
{b['new'][1]:+.1%} at 50K and {b['new'][2]:+.1%} at 100K, and \
{n['cv']['new'][1]:+.1%} from NIST-JANAF at 298.15K, where Cp exceeds the \
harmonic Cv by about 1%. The curves describe the phonons at room \
temperature: their Debye temperature ({n['theta']:.0f}K, that of the measured \
elastic constants at room temperature) is below the 946K that Barron et al. \
derive at 0K, so Cv is 4% high below 30K, where the elastic constants \
at room temperature of Yoneda (1990) would give 2.6%. No data file \
stays below the measured Cp (accuracy 0.2% above 20K) everywhere below \
130K. Shell model G gives {b['g'][0]:+.1%}, {b['g'][1]:+.1%} and \
{b['g'][2]:+.1%} at 20, 50 and 100K, the Materials Project \
{b['mp'][0]:+.1%}, {b['mp'][1]:+.1%} and {b['mp'][2]:+.1%}, phonondb \
{b['pdb'][0]:+.1%}, {b['pdb'][1]:+.1%} and {b['pdb'][2]:+.1%}. The last \
two have shear waves \
{100 * abs( n['c44']['mp'] ):.1f}% and \
{100 * abs( n['c44']['phonondb'] ):.1f}% slower than those of the measured \
elastic constants (see the phonon dispersion). The smoothed Cp of sintered \
powder of Gmelin 1969 extends the measurements down to 4K: {fn} is \
{n['cvg']['new'][0]:+.1%} and {n['cvg']['new'][1]:+.1%} from it at 4 and 10K. \
From 80 to 100K Gmelin's table is 5 to 7% above Barron et al. (his text says \
at most 3%), so all curves dip by about 5% against it there ({fn} \
{n['cvg']['new'][2]:+.1%} at 90K)."
xmin = 5
xmax = 320

[[plot.data]]
literature = "barron1959_mgo"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "gmelin1969_mgo"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_mg008_mgo"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy of NIST-JANAF (from calorimetry). {fn} is \
{n['s']['new'][0]:+.1%} from it at 100K and {n['s']['new'][1]:+.1%} at \
298.15K, the Materials Project {n['s']['mp'][0]:+.1%} and \
{n['s']['mp'][1]:+.1%}, phonondb {n['s']['pdb'][0]:+.1%} and \
{n['s']['pdb'][1]:+.1%}, shell model G {n['s']['g'][0]:+.1%} and \
{n['s']['g'][1]:+.1%}. Above room temperature the harmonic entropy falls \
below it, as the phonons soften with thermal expansion."
xmin = 100
xmax = 1500

[[plot.data]]
literature = "janaf_mg008_mgo_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Mg"
cfg = [""]
comment = "Diffraction on single crystals at room temperature: electron \
diffraction with X-ray structure factors (Zuo et al.), X-ray and electron \
diffraction refined over high-order reflections (Tsirelson et al.), and X-ray \
diffraction without correction for thermal diffuse scattering (Sasaki et \
al.). Their mean is {n['meas']['Mg']:.4f} Aa^2. Two X-ray refinements in COD \
without temperature and uncertainties (Boiocchi et al. \
{cod['boiocchi2001']['Mg']:.4f}, Merli et al. {cod['merli2002']['Mg']:.4f} \
Aa^2) are given as extra data. {fn} gives {m( 'new', 'Mg' )} Aa^2 at 293K \
({dm( 'new', 'Mg' )}), the Materials Project {m( 'mp', 'Mg' )} \
({dm( 'mp', 'Mg' )}), phonondb {m( 'pdb', 'Mg' )} ({dm( 'pdb', 'Mg' )}) \
and shell model G {m( 'g', 'Mg' )} ({dm( 'g', 'Mg' )}). \
Hazen (1976) also gives values at 77K, but that of Mg (0.0013 Aa^2) is below \
the zero-point motion of all calculations ({n['zp']:.4f} Aa^2 or more), so \
the values of Hazen are not shown. Butt et al. (1993) recommend \
{bt['Mg'][0]:.5f}({1e5 * bt['Mg'][1]:.0f}) Aa^2, combined from ten studies of \
1964 to 1988 (extra data), \
{( bt['Mg'][0] / n['meas']['Mg'] - 1 ) * 100:+.0f}% from the mean of the \
four studies, and with Mg above O, unlike those four. {fn} is \
{100 * ( n['msd']['new']['Mg'] / bt['Mg'][0] - 1 ):+.0f}% from it."
xmin = 5
xmax = 1000

[[plot.data]]
literature = "zuo1997_mgo_mg"
element = "Mg"

[[plot.data]]
literature = "tsirelson1998_mgo_mg"
element = "Mg"

[[plot.data]]
literature = "tsirelson1998_mgo_electron_mg"
element = "Mg"

[[plot.data]]
literature = "sasaki1979_mgo_mg"
element = "Mg"

[[plot.data]]
literature = "boiocchi2001_mgo_mg"
element = "Mg"
extra = true
note = "temperature not given"

[[plot.data]]
literature = "merli2002_mgo_mg"
element = "Mg"
extra = true
note = "temperature not given"

[[plot.data]]
literature = "butt1993_mgo_mg"
element = "Mg"
extra = true
note = "recommended, ten studies"

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = "Diffraction on single crystals at room temperature, as for Mg. \
Their mean is {n['meas']['O']:.4f} Aa^2 (Boiocchi et al. \
{cod['boiocchi2001']['O']:.4f}, Merli et al. {cod['merli2002']['O']:.4f} \
Aa^2, extra data). {fn} gives {m( 'new', 'O' )} Aa^2 at 293K \
({dm( 'new', 'O' )}), the Materials Project {m( 'mp', 'O' )} \
({dm( 'mp', 'O' )}), phonondb {m( 'pdb', 'O' )} ({dm( 'pdb', 'O' )}) \
and shell model G {m( 'g', 'O' )} ({dm( 'g', 'O' )}). The measured ratio \
O/Mg is {min( n['ratio_meas'] ):.2f} to {max( n['ratio_meas'] ):.2f}, \
{fn} gives {msd['new']['O'] / msd['new']['Mg']:.2f}, shell model G \
{msd['g']['O'] / msd['g']['Mg']:.2f}. \
Butt et al. (1993) recommend {bt['O'][0]:.5f}({1e5 * bt['O'][1]:.0f}) Aa^2 \
(extra data), {( bt['O'][0] / n['meas']['O'] - 1 ) * 100:+.0f}% from the \
mean, {fn} {100 * ( n['msd']['new']['O'] / bt['O'][0] - 1 ):+.0f}% from it."
xmin = 5
xmax = 1000

[[plot.data]]
literature = "zuo1997_mgo_o"
element = "O"

[[plot.data]]
literature = "tsirelson1998_mgo_o"
element = "O"

[[plot.data]]
literature = "tsirelson1998_mgo_electron_o"
element = "O"

[[plot.data]]
literature = "sasaki1979_mgo_o"
element = "O"

[[plot.data]]
literature = "boiocchi2001_mgo_o"
element = "O"
extra = true
note = "temperature not given"

[[plot.data]]
literature = "merli2002_mgo_o"
element = "O"
extra = true
note = "temperature not given"

[[plot.data]]
literature = "butt1993_mgo_o"
element = "O"
extra = true
note = "recommended, ten studies"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of MgO was found."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "Longitudinal optical phonons measured by neutrons at room \
temperature (Sangster et al.), against the branches of the calculations \
behind {fn} (shell model D of Sangster et al., set by the measured elastic \
and dielectric constants, with two parameters fitted to the phonons measured \
by neutrons), {fn_mp} (Materials Project) and {fn_pdb} (phonondb). The other \
branches measured by Peckham (1967) are not shown: they are not tabulated by \
Sangster et al., who plot only some of them, and the paper of Peckham was not \
available. xi is along (xi,0,0), (xi,xi,0) and \
(xi,xi,xi) in units of 2 pi/a. Lines from the zone centre: sound velocities \
of the elastic constants of Table 4 of Sangster et al., to which shell model \
D is fitted, and of the ultrasonic measurement of Yoneda (1990), whose C11 \
and C12 are 3% and 8% higher (with four earlier ultrasonic studies within \
1.2 GPa). Against Sangster et al. shell model D gives the sound velocities \
within {100 * abs( n['sound']['shellD'] ):.1f}%, the Materials Project within \
{100 * abs( n['sound']['mp'] ):.1f}% and phonondb within \
{100 * abs( n['sound']['phonondb'] ):.1f}%, against Yoneda within \
{100 * abs( n['sound_y']['shellD'] ):.1f}%, \
{100 * abs( n['sound_y']['mp'] ):.1f}% and \
{100 * abs( n['sound_y']['phonondb'] ):.1f}%. Shell model D gives the measured \
LO frequencies within {n['lo']['shellD']:.1f} THz, phonondb within \
{n['lo']['phonondb']:.1f} THz and the Materials Project within \
{n['lo']['mp']:.1f} THz. The branches of shell model G (extra data) give \
the LO frequencies within {n['lo']['shellG']:.2f} THz and the sound \
velocities of Yoneda within {100 * abs( n['sound_y']['shellG'] ):.1f}% \
({100 * abs( n['sound']['shellG'] ):.1f}% of those of Sangster et al., to \
which it is not fitted)."

[[plot.data]]
literature = "sangster1970_mgo_lo"

[[plot.data]]
literature = "sangster1970_mgo_sound"

[[plot.data]]
literature = "yoneda1990_mgo_sound"

[[plot.data]]
literature = "sangster1970_mgo_model_d"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings by \
eigenvector overlap: the largest second difference along a branch is \
{d2['shellD']:.2f} THz, and the curves were checked by eye."
vdos_of_cfg = ""

[[plot.data]]
literature = "sangster1970_mgo_model_g"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings by \
eigenvector overlap: the largest second difference along a branch is \
{d2['shellG']:.2f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_g}"
extra = true

[[plot.data]]
literature = "materialsproject_mp1265_mgo"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings by \
eigenvector overlap (phonopy): the largest second difference along a branch \
is \
{d2['mp']:.2f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_mp}"

[[plot.data]]
literature = "togo_phonondb_mp1265_mgo"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings by \
eigenvector overlap (phonopy): the largest second difference along a branch \
is \
{d2['phonondb']:.2f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_pdb}"
'''

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    gmelin_numbers()
    shell_table()
    plot_thermo()
    plot_msd()
    plot_xs()
    plot_exfor()
    plot_cold()
    plot_dispersion()
    summary()
    datalib()

if __name__ == '__main__':
    main()
