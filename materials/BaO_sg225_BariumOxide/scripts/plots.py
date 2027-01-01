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



# VDOS curves of the candidates (the file of NCrystal 4.4.6 with the
# lattice parameter of Zollweg 1955, the proposed shell model fitted to
# the phonons measured by Chang et al. 1975, the Materials Project and
# phonondb), heat capacity against Gmelin 1969 and NIST-JANAF, apparent
# Debye temperatures against those of the measured heat capacity and of
# the elastic constants of Vetter and Bartels 1973, entropy, msd against
# the X-ray Debye-Waller factors of Vidal-Valat et al. 1978, total cross
# sections, and the phonon dispersion and sound velocities against Chang
# et al. and Vetter and Bartels. Printed: the numbers of the README and of
# the comments of the validation plots. Also the files for
# ncrystal-datalib.

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fn_mp, fn_pdb, fractions
from scipy.optimize import brentq

from ncdataprep import compare, matutils, plots, review

elements = ( 'Ba', 'O' )
OLD = compare.old( 'phonondb 2018 and OCLIMAX, no Born charges' )
NEW = compare.proposed( 'shell model fitted to Chang et al. 1975' )
MP = compare.candidate( 'Materials Project mp-1342 (pheasy, Born charges)' )
PDB = compare.candidate( 'phonondb mp-1342 (PBEsol, Born charges)' )
NONAC = compare.candidate( 'phonondb mp-1342 without Born charges' )
phonondb_uuid = '0ffa73a5-793e-4941-be48-cb69d52f141e'
janaf_table = produce.janaf_table
THETA0 = produce.THETA0
B2U = 1 / ( 8 * np.pi**2 )
R = 8.314462618
cifs = ( ( 'COD 9008599 (Wyckoff 1963)', 'cod_9008599.cif' ),
         ( 'COD 1011362 (Gerlach 1922)', 'cod_1011362.cif' ),
         ( 'COD 5910030 (Wyckoff 1931)', 'cod_5910030.cif' ),
         ( 'mp-1342 (relaxed)', 'mp-1342.cif' ) )
# Directions of the dispersion plot: direction of Chang et al. and wave
# vector at xi=1 (units of 2 pi/a).
directions = { 'Gamma-X' : ( '[100]', ( 1, 0, 0 ) ),
               'Gamma-K-X' : ( '[110]', ( 1, 1, 0 ) ),
               'Gamma-L' : ( '[111]', ( 1, 1, 1 ) ) }

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ), ( PDB, out( fn_pdb ) ) )

KEYS = ( 'old', 'new', 'mp', 'pdb' )

def files():
    return dict( zip( KEYS, ( f for _, f in dyn() ), strict = True ) )

def phonopy( key ):
    return review.phonopy_results( key )

def shell():
    return produce.shell()['O-O']

def debye( f, t = 2.0 ):
    # Apparent Debye temperature (K) of a data file at t.
    return t * ( 12 * np.pi**4 / 5 * R / compare.cv_file( f, [ t ] )[0]
                 )**( 1 / 3 )

def debye_cv( x ):
    # Debye heat capacity per mol of atoms at T/theta = x.
    y = np.linspace( 1e-6, 1 / x, 2000 )
    return 9 * R * x**3 * np.trapezoid( y**4 * np.exp( -y )
                                        / ( -np.expm1( -y ) )**2, y )

def theta_of_cv( cv, t ):
    # Debye temperature (K) of a heat capacity cv per mol of atoms at t.
    return t / brentq( lambda x: debye_cv( x ) - cv, 1e-3, 20.0 )

def measured_u():
    # {element: (U, dU)} (Aa^2) of Vidal-Valat et al. at 293K.
    return { el : ( B2U * b, B2U * db )
             for el, ( b, db ) in produce.vidal().items() }

def elastic_velocities( rho = None ):
    # Sound velocities (km/s) of the elastic constants of Vetter and Bartels
    # (density of the data file): [(direction, polarisation, v, dv)].
    c = produce.vetter()
    rho = rho or 1e3 * NC.createInfo( str( out( fn ) ) ).density
    c11, c12, c44 = ( c[k][0] for k in ( 'C11', 'C12', 'C44' ) )
    e11, e44 = c['C11'][1], c['C44'][1]
    v = { ( '[100]', '[100]' ) : ( c11, e11 ),
          ( '[100]', '[010]' ) : ( c44, e44 ),
          ( '[110]', '[110]' ) : ( ( c11 + c12 + 2 * c44 ) / 2, 6.0 ),
          ( '[110]', '[1-10]' ) : ( ( c11 - c12 ) / 2, 5.0 ),
          ( '[110]', '[001]' ) : ( c44, e44 ),
          ( '[111]', '[111]' ) : ( ( c11 + 2 * c12 + 4 * c44 ) / 3,
                                   np.hypot( 7.0, 4 * e44 / 3 ) ),
          ( '[111]', '[1-10]' ) : ( ( c11 - c12 + c44 ) / 3,
                                    np.hypot( 10.0, e44 ) / 3 ) }
    # (C'11 6 GPa and C' 5 GPa are the measured uncertainties, Bs 7 GPa)
    return [ ( d, p, np.sqrt( 1e9 * x / rho ) / 1e3,
               0.5 * np.sqrt( 1e9 * x / rho ) / 1e3 * dx / x )
             for ( d, p ), ( x, dx ) in v.items() ]

def chang():
    # Points of Table 1 of Chang et al.: (direction, branch, xi, nu, dnu,
    # scan).
    return [ ( r['direction'], r['branch'], float( r['xi'] ),
               float( r['nu_THz'] ),
               float( r['dnu_THz'] ) if r['dnu_THz'] else None, r['scan'] )
             for r in produce.rows( 'chang1975_table1.csv' ) ]

def calc_bands():
    # {key: bands} of the shell model, the Materials Project and phonondb.
    res = { 'new' : shell()['bands'] }
    res.update( { k : phonopy( p )['bands'] for k, p in
                  ( ( 'mp', 'mp' ), ( 'pdb', 'phonondb' ) ) } )
    return res

def nearest_deviation( bands ):
    # Calculated minus measured frequencies (THz) of the points of Chang et
    # al., with the calculated branch nearest to each point (a lower limit
    # of the deviation where branches are close).
    dirs = { v[0] : k for k, v in directions.items() }
    res = []
    for d, _, x, nu, _, _ in chang():
        b = bands[dirs[d]]
        res.append( min( ( np.interp( x, b['xi'], y ) - nu
                           for y in b['branches'] ), key = abs ) )
    return np.array( res )

def matched_deviation():
    # Shell model minus measured (THz), with the branches matched by
    # polarisation (scripts/shellmodel.py).
    return np.array( [ p[4] - p[3] for p in shell()['points'] ] )

def chord_velocities():
    # Velocities (km/s) of the acoustic phonons of Chang et al. at the
    # smallest xi of each branch along [100] and [111] (frequency over wave
    # vector, a lower limit of the slope at Gamma as the branches bend
    # down), and their ratios to those of the elastic constants:
    # [(direction, branch, xi, v, ratio)].
    ev = { ( d, p ) : v for d, p, v, _ in elastic_velocities() }
    pol = { ( '[100]', 'TA' ) : '[010]', ( '[100]', 'LA' ) : '[100]',
            ( '[111]', 'TA' ) : '[1-10]', ( '[111]', 'LA' ) : '[111]' }
    hn = { '[100]' : 1.0, '[111]' : 3**0.5 }
    res = []
    for ( d, br ), p in pol.items():
        x = min( ( r for r in chang() if r[0] == d and r[1] == br ),
                 key = lambda r: r[2] )
        v = 1e12 * x[3] * produce.a * 1e-10 / ( x[2] * hn[d] ) / 1e3
        res.append( ( d, br, x[2], v, v / ev[( d, p )] - 1 ) )
    return res

def sound_all():
    # {key: [(direction, polarisation, v)]} of the calculations.
    return { 'new' : shell()['sound'], 'mp' : phonopy( 'mp' )['sound'],
             'pdb' : phonopy( 'phonondb' )['sound'] }

def sound_deviation( s ):
    ev = elastic_velocities()
    return [ x[2] / v - 1 for x, ( _, _, v, _ ) in zip( s, ev,
                                                       strict = True ) ]

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 file (a=5.523Aa)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Ba', 'O', 6 ), ) )
    review.plot_structures( s, 0, 'BaO' )

def plot_vdos():
    curves = [ ( lbl, { el : compare.full_vdos( f, el ) for el in elements } )
               for lbl, f in dyn() ]
    E, c = review.read_curves( out( 'vdos_phonondb_nonac.txt' ) )
    curves.append( ( NONAC, { el : ( E, c[el] ) for el in elements } ) )
    review.plot_vdos( curves, fractions, 0.06 )
    # Mean energies, VDOS/E^2 of Ba at 3 and 5.25meV (the start of the
    # curves of the file), and the part of <coth(E/2kT)/E> (msd at 293K)
    # of Ba below 8meV.
    kt = 8.617333262e-5 * 293.0
    for lbl, cc in curves:
        x, g = cc['Ba']
        x, g = np.asarray( x ), np.asarray( g ) / np.trapezoid( g, x )
        s = x > 0
        y = np.where( s, g / np.where( s, x, 1 ) / np.tanh(
            np.where( s, x, 1 ) / ( 2 * kt ) ), 0.0 )
        low = x <= 0.008
        print( f'{lbl}: mean energies ' + ', '.join(
            f'{el} {1e3 * np.trapezoid( e * v, e ) / np.trapezoid( v, e ):.2f}'
            for el, ( e, v ) in cc.items() ) + ' meV; Ba: VDOS/E^2 at 3 and'
            f' 5.25meV {np.interp( 0.003, x, g ) / 0.003**2:.3g},'
            f' {np.interp( 0.00525, x, g ) / 0.00525**2:.3g} 1/eV^3,'
            f' <coth/E> below 8meV {np.trapezoid( y[low], x[low] ):.0f} of'
            f' {np.trapezoid( y, x ):.0f} 1/eV' )

def plot_heatcapacity():
    # Cv of the candidates per mol of atoms from 2 to 320K against Cp of
    # Gmelin and of NIST-JANAF, Cv/Cp(Gmelin)-1, and apparent Debye
    # temperatures against those of Gmelin's Cp and of the elastic
    # constants. Printed: the ratios and Debye temperatures.
    plt = plots.plt()
    Tj, cpj, _ = compare.janaf( janaf_table, tmin = 50, tmax = 400 )
    Tg, cpg = produce.gmelin()
    Tc = np.linspace( 2, 320, 319 )
    Tt = np.linspace( 2, 320, 80 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        r = 2 * compare.cv_file( f, Tg ) / cpg - 1
        axs[1].plot( Tg, 100 * r, **{ **st, 'marker' : 'o', 'ms' : 2 } )
        axs[2].plot( Tt, [ theta_of_cv( c, t ) for t, c in zip(
            Tt, compare.cv_file( f, Tt ), strict = True ) ], **st )
        rj = 2 * compare.cv_file( f, Tj ) / cpj - 1
        print( f'{lbl}: Cv/Cp(Gmelin)-1 ' + ', '.join(
            f'{t:g}K {x:+.1%}' for t, x in zip( Tg, r, strict = True )
            if t in ( 5, 10, 20, 30, 50, 100, 200, 290 ) )
            + '; Cv/Cp(NIST-JANAF)-1 ' + ', '.join(
                f'{t:g}K {x:+.1%}' for t, x in zip( Tj, rj, strict = True ) )
            + f'; Debye temperature at 2K {debye( f ):.0f}K, at 10K'
            f' {debye( f, 10.0 ):.0f}K' )
    tg = [ theta_of_cv( c / 2, t ) for t, c in zip( Tg, cpg, strict = True ) ]
    print( '(Cp-Cv)/Cp: ' + ', '.join(
        f'{t:g}K {produce.cp_minus_cv( t ):.2%}' for t in Tg
        if t in ( 50, 100, 150, 200, 250, 290 ) ) )
    print( 'Debye temperatures of the Cp of Gmelin: ' + ', '.join(
        f'{t:g}K {x:.0f}K' for t, x in zip( Tg, tg, strict = True )
        if t <= 50 ) )
    te, dte, te0 = produce.theta_elastic()
    print( f'Debye temperature of the elastic constants of Vetter and'
           f' Bartels: {te:.0f}({dte:.0f})K at room temperature, {te0:.0f}K'
           ' extrapolated to 0K' )
    m = { 'ms' : 3, 'mfc' : 'none', 'ls' : 'none' }
    axs[0].plot( Tg, cpg / 2, 'ks', label = compare.measured(
        'Cp, Gmelin 1969 (pressed powder)' ), **m )
    axs[0].plot( Tj, cpj / 2, 'ko', label = compare.measured(
        'Cp, NIST-JANAF Ba-034' ), **m )
    axs[2].plot( Tg, tg, 'ks', label = compare.measured(
        'from Cp, Gmelin 1969' ), **m )
    axs[2].plot( [ 0 ], [ THETA0 ], 'kD', label = compare.measured(
        'Gmelin 1969, 0K' ), **m )
    axs[2].errorbar( [ 3 ], [ te ], [ dte ], fmt = 'k^', ms = 4, mfc = 'none',
                     label = compare.measured(
                         'elastic constants, Vetter and Bartels 1973' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(Gmelin) - 1 [%]' )
    axs[1].set_ylim( -60, 20 )
    axs[2].set_ylabel( 'Apparent Debye\ntemperature [K]' )
    axs[2].legend( frameon = False, fontsize = 7 )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 320 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_thermo():
    review.plot_thermo( dyn(), janaf_table, 2, 2200,
                        ( 100, 200, 298.15, 500, 1000, 2000 ) )

def plot_msd():
    x = phonopy( 'phonondb' )['msd_extrapolated']
    pdb = { el : x[el]['extrapolated'] for el in elements }
    u = measured_u()
    meas = [ ( compare.measured( 'Vidal-Valat et al. 1978, X-ray' ), 293.0,
               { el : v[0] for el, v in u.items() } ) ]
    calc = [ ( 'phonopy, phonondb (dense mesh limit)', x['temperature'],
               pdb ) ]
    review.plot_msd( dyn(), elements, meas, calc, tmax = 1000 )
    for t in ( 0.01, 100, 293.0 ):
        print( f'msd at {t:g}K: ' + ', '.join(
            f'{lbl}: ' + ', '.join( f'{el} {v:.5f}' for el, v in
                                     review.msd_at( f, t ).items() )
            for lbl, f in dyn() ) )
    print( f'phonopy msd (dense mesh limit) at {x["temperature"]:g}K: {pdb}' )
    print( 'measured (Vidal-Valat et al.): ' + ', '.join(
        f'{el} {v[0]:.5f}({v[1]:.5f})' for el, v in u.items() ) )
    sp = shell()['spread']
    print( f'spread of the shell model msd over {sp["samples"]} parameter'
           f' sets at {sp["temperatures"]}K: Ba {sp["Ba"]}, O {sp["O"]}' )

def plot_xs():
    review.plot_xs( ( ( 'NCrystal 4.4.6 file', inp( fn ), '--' ),
                      ( OLD, matutils.subdir( 'results' ) / fn, '-' ),
                      ( NEW, out( fn ), ':' ) ), ( 20.0, 293.15 ) )
    wl = np.linspace( 0.5, 8.0, 76 )
    for t in ( 20.0, 293.15 ):
        for cfg in ( '', ';bragg=0' ):
            ref = compare.total_xs( NC.load( f'{inp( fn )};temp={t}K{cfg}' ),
                                    wl )
            for lbl, f in dyn():
                r = compare.total_xs( NC.load( f'{f};temp={t}K{cfg}' ),
                                      wl ) / ref - 1
                print( f'{lbl} / NCrystal 4.4.6 file - 1 at {t:g}K{cfg},'
                       f' 0.5 to 8Aa: {r.min():+.1%} to {r.max():+.1%}' )

def plot_dispersion():
    # Branches of the shell model, the Materials Project and phonondb
    # against the phonons measured by Chang et al., with the sound
    # velocities of the elastic constants of Vetter and Bartels as lines
    # from Gamma. Printed: deviations and sound velocities.
    plt = plots.plt()
    calc = calc_bands()
    lbl = { 'new' : NEW, 'mp' : MP, 'pdb' : PDB }
    sts = dict( zip( lbl.values(), compare.styles( list( lbl.values() ) ),
                     strict = True ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.6 ), sharey = True,
                             layout = 'constrained',
                             gridspec_kw = { 'width_ratios' : [ 2, 2, 1 ] } )
    pts = chang()
    ev = elastic_velocities()
    a = produce.a
    for ax, ( dn, ( cd, h ) ) in zip( axs, directions.items(),
                                      strict = True ):
        for k, b in calc.items():
            st = sts[lbl[k]]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], f, color = st['color'], lw = st['lw'],
                         ls = st.get( 'ls', '-' ), label = lbl[k]
                         if i == 0 and dn == 'Gamma-X' else None )
        p = [ x for x in pts if x[0] == cd ]
        ax.errorbar( [ x[2] for x in p if x[4] ],
                     [ x[3] for x in p if x[4] ],
                     [ x[4] / 2 for x in p if x[4] ], fmt = 'o', ms = 3,
                     mfc = 'none', color = 'k', label = compare.measured(
                         'Chang et al. 1975 (neutrons)' )
                     if dn == 'Gamma-X' else None )
        q = [ x for x in p if not x[4] ]
        if q:
            ax.plot( [ x[2] for x in q ], [ x[3] for x in q ], 'k^', ms = 4,
                     mfc = 'none', label = compare.measured(
                         'Chang et al., constant E scans' ) )
        # sound velocities: E = hbar v q, q = 2 pi xi |h| / a
        hn = np.linalg.norm( h )
        for d, pol, v, _ in ev:
            if d == cd:
                xi = np.array( [ 0, 0.15 ] )
                ax.plot( xi, v * 1e3 * xi * hn / ( a * 1e-10 ) / 1e12, 'k--',
                         lw = 0.8, label = compare.measured(
                             'sound velocities, Vetter and Bartels 1973' )
                         if dn == 'Gamma-X' and pol == '[100]' else None )
        ax.set_title( dn, loc = 'left' )
        ax.set_xlabel( 'xi [2 pi/a]' )
        ax.set_xlim( 0, max( calc['new'][dn]['xi'] ) )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 14 )
    fig.legend( loc = 'outside lower center', ncols = 3, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    sh = shell()
    print( f'shell model (matched by polarisation): rms'
           f' {sh["rms_THz"]} THz, chi2/dof {sh["chi2_reduced"]}, max'
           f' |dev| {np.abs( matched_deviation() ).max():.2f} THz, Gamma'
           f' {sh["gamma"]}, elastic {sh["elastic_GPa"]} GPa, parameters'
           f' {sh["parameters"]}, errors {sh["errors"]}' )
    for k, b in calc.items():
        d = nearest_deviation( b )
        print( f'{k}: nearest branch rms {np.sqrt( np.mean( d**2 ) ):.2f}'
               f' THz, max |dev| {np.abs( d ).max():.2f} THz' )
    print( 'chord velocities of Chang et al. (km/s, /elastic-1): ' + ', '.join(
        f'{br}{d} xi={x:g} {v:.3f} ({r:+.1%})'
        for d, br, x, v, r in chord_velocities() ) )
    print( 'Vetter and Bartels velocities: ' + ', '.join(
        f'{d}{p} {v:.3f}({dv:.3f})' for d, p, v, dv in ev ) )
    for k, s in sound_all().items():
        print( f'{k} sound velocities, /measured-1: ' + ', '.join(
            f'{x[0]}{x[1]} {x[2]:.3f} ({r:+.1%})' for x, r in zip(
                s, sound_deviation( s ), strict = True ) ) )
    for k in ( 'mp', 'phonondb', 'phonondb_nonac' ):
        p = phonopy( k )
        print( f'{k}: a {p["a"]} Aa, Gamma {p["gamma"]}' )
    other = produce.shell()
    for k, v in other.items():
        print( f'shell model {k}: chi2/dof {v["chi2_reduced"]}, rms'
               f' {v["rms_THz"]} THz, Gamma {v["gamma"]}, msd at 300K Ba'
               f' {v["msd"]["Ba"][v["msd"]["temperatures"].index( 300 )]}'
               f' O {v["msd"]["O"][v["msd"]["temperatures"].index( 300 )]}' )

def summary():
    for k in KEYS:
        print( f'{k}: entropy minus that of the Cp of Gmelin at 20, 50, 100,'
               ' 200, 290K: ' + ', '.join(
                   f'{entropy_deficit( k, t ):+.3f}' for t in
                   ( 20.0, 50.0, 100.0, 200.0, 290.0 ) )
               + ' J/(K mol BaO); S(Gmelin, 290K)'
               f' {entropy_gmelin( 290.0 ):.2f}' )
    review.summary( [ ( 'NCrystal 4.4.6 file', inp( fn ) ), *dyn() ],
                    elements )
    for k in ( 'phonondb', 'phonondb_nonac', 'mp' ):
        p = phonopy( k )
        print( f'{k} (phonopy, mesh {p["mesh"]}, {p["n_imaginary"]}'
               ' imaginary frequencies): ' + ', '.join(
                   f'{e} msd {v["msd"]:.5f} Aa^2, mean energy'
                   f' {1e3 * v["mean_energy"]:.2f} meV'
                   for e, v in p['elements'].items() ) )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

CHANG = ref( [ 'S.S.Chang', 'C.W.Tompson', 'E.Gurmen', 'L.D.Muhlestein' ],
             'Lattice dynamics of BaO', 'Journal of Physics and Chemistry of'
             ' Solids 36 (1975) 769-773', 1975,
             '10.1016/0022-3697(75)90100-6' )
JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
             ' Edition, table Ba-034 (barium oxide)', 'Journal of'
             ' Physical and Chemical Reference Data, Monograph 9 (1998)',
             1998, '10.18434/T42S31' )
GMELIN = ref( [ 'E.Gmelin' ], 'Thermal Properties of Alcaline-Earth-Oxides'
              ' I. Specific heat measurements', 'Zeitschrift fur'
              ' Naturforschung A 24 (1969) 1794-1800', 1969,
              '10.1515/zna-1969-1120' )
VIDAL = ref( [ 'G.Vidal-Valat', 'J.P.Vidal', 'K.Kurki-Suonio' ], 'X-ray'
             ' study of the atomic charge densities in MgO, CaO, SrO and BaO',
             'Acta Crystallographica A 34 (1978) 594-602', 1978,
             '10.1107/S0567739478001254' )
VETTER = ref( [ 'V.H.Vetter', 'R.A.Bartels' ], 'BaO single crystal elastic'
              ' constants and their temperature dependence', 'Journal of'
              ' Physics and Chemistry of Solids 34 (1973) 1448-1449', 1973,
              '10.1016/S0022-3697(73)80046-0' )

def export_janaf():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 2200 )
    for ident, q, k, v, what in (
            ( 'janaf_ba034_bao', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_ba034_bao_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of crystalline BaO per mol of BaO, from'
            ' 100 to 2200 K, from table Ba-034 of NIST-JANAF. An evaluation'
            ' of calorimetry (below 300 K the measurements of Gmelin 1969),'
            ' so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def export_gmelin():
    T, cp = produce.gmelin()
    compare.export_literature(
        'gmelin1969_bao', GMELIN, 'Heat capacity Cp of BaO per mol of BaO,'
        ' measured by adiabatic calorimetry on a pressed powder (0.3149 mol,'
        ' impurities below 3000 ppm), smoothed values from 5 to 290 K from'
        ' the heat capacity table of the publication (Table 4 of its text,'
        ' p. 1799), converted from mJ/(K mol). Left out as misprints: 4 K'
        ' (printed "1 936", above the values at 5 to 10 K), 130 K (35 980,'
        ' 300 below the mean of 120 and 140 K, where the table is smooth'
        ' within 30) and 300 K (47 500, 810 above 290 K, where the steps'
        ' are 300 to 360 per 10 K). The publication gives a Debye'
        ' temperature of 232(0.5) K at 0 K from the measurements at 1.2 to'
        ' 4.2 K.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : [ float( f'{x:.6g}' ) for x in cp ] } ] )

def export_msd():
    b = produce.vidal()
    for el, sign in ( ( 'Ba', '+' ), ( 'O', '-' ) ):
        compare.export_literature(
            f'vidalvalat1978_bao_{el.lower()}', VIDAL,
            f'Debye-Waller factor B{sign} of {el} in BaO at 293 K from X-ray'
            ' diffraction (Mo Ka) on a single crystal, Fourier refined,'
            ' corrected for thermal diffuse scattering, Table 2 of the'
            ' publication. Not corrected for extinction (1 to 2% in the'
            ' first reflections, an analysis with it corrected gave no'
            ' significant change) and with a strong absorption (214.8'
            ' 1/cm), and B varies by 5 to 7% with the cut-off of the'
            ' reflections used, as random oscillations (text, p. 596).',
            'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b[el][0] ],
                'b_err_AA2' : [ b[el][1] ] } ] )

def export_dispersion():
    dirs = { v[0] : k for k, v in directions.items() }
    pts = chang()
    series = []
    for cd, dn in dirs.items():
        for br in dict.fromkeys( x[1] for x in pts if x[0] == cd ):
            p = [ x for x in pts if x[0] == cd and x[1] == br and x[4] ]
            if p:
                series.append( {
                    'temperature_K' : 293.0, 'direction' : dn,
                    'branch' : br, 'xi' : [ x[2] for x in p ],
                    'frequency_THz' : [ x[3] for x in p ],
                    'frequency_err_THz' : [ x[4] / 2 for x in p ] } )
            q = [ x for x in pts if x[0] == cd and x[1] == br and not x[4] ]
            if q:
                series.append( {
                    'temperature_K' : 293.0, 'direction' : dn,
                    'branch' : f'{br} (constant E)',
                    'xi' : [ x[2] for x in q ],
                    'frequency_THz' : [ x[3] for x in q ] } )
    compare.export_literature(
        'chang1975_bao', CHANG,
        'Phonon frequencies of a single crystal of BaO (about 1 cm^3)'
        ' measured at room temperature (taken as 293 K) by inelastic'
        ' neutron scattering (triple-axis spectrometer at the Missouri'
        ' University Research Reactor), Table 1 of the publication (all 99'
        ' phonons), along (xi,0,0), (xi,xi,0) and (xi,xi,xi) in units of'
        ' 2 pi/a, one series per printed branch. The uncertainties are half'
        ' those printed (twice the standard deviation of the fitted peak).'
        ' Along (xi,xi,0), TA and TO are polarised along [001] and TA1 and'
        ' TO1 along [1-10]. Three phonons of LA along (xi,xi,0) were'
        ' measured at constant energy, without uncertainty (own series).',
        'dispersion', series )
    sdir = { v[0] : k for k, v in directions.items() }
    c = produce.vetter()
    compare.export_literature(
        'vetter1973_bao_sound', VETTER,
        'Sound velocities of BaO at room temperature (taken as 293 K) from'
        ' the adiabatic elastic constants measured by ultrasonic pulse echo'
        ' on a single crystal, Table 1 of the publication (C44 = 34(4),'
        ' C\' = (C11-C12)/2 = 38(5), Bs = (C11+2C12)/3 = 61(7) GPa, so'
        f' C11 = {c["C11"][0]:.1f} and C12 = {c["C12"][0]:.1f} GPa), as'
        ' v = sqrt(C/rho) with the density 5.9925 g/cm^3 of a = 5.5391 Aa,'
        ' along [100], [110] and [111], one series per wave, with the'
        ' polarisation of the transverse waves (TA) in its label.',
        'sound_velocity', [ {
            'temperature_K' : 293.0, 'direction' : sdir[d],
            'branch' : 'LA' if p == d else f'TA {p}',
            'velocity_m_per_s' : round( 1e3 * v ),
            'velocity_err_m_per_s' : round( 1e3 * dv ),
            'method' : 'elastic constants' }
            for d, p, v, dv in elastic_velocities() ] )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell,'
              ' xi in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors.' )
    def bands_series( bands ):
        return [ { 'direction' : dn, 'xi' : b['xi'],
                   'frequency_THz' : [ x + 0.0 for x in f ] }
                 for dn, b in bands.items() for f in b['branches'] ]
    sh = shell()
    compare.export_literature(
        'chang1975_bao_shell_fit', CHANG,
        'Phonon branches of BaO calculated from a shell model (short-range'
        ' forces between nearest neighbours and between O second neighbours,'
        ' both ions polarisable) fitted to the 99 phonons of Table 1 of the'
        f' publication (rms deviation {sh["rms_THz"]:.2f} THz) and to the sound'
        ' velocities of Vetter and Bartels (1973), at a = 5.5391 Aa, the'
        f' calculation behind the phonon spectra of {fn}. At xi = 0 the'
        ' limit along the direction (LO split from TO)' + along,
        'dispersion', bands_series( sh['bands'] ), calculated = True )
    for key, ident, reference, origin, terms, stated_at in (
            ( 'phonondb', 'togo_phonondb_mp1342_bao', ref(
                [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
              'Phonon branches of BaO calculated with phonopy from the force'
              ' constants of phonondb (A. Togo, PBEsol, with the non-analytic'
              ' term from Born charges), entry mp-1342,'
              f' https://mdr.nims.go.jp/datasets/{phonondb_uuid}, the same'
              f' calculation as the phonon spectra of {fn_pdb}. At xi = 0'
              ' the limit along the direction (LO split from TO)',
              'CC-BY-4.0',
              f'https://mdr.nims.go.jp/datasets/{phonondb_uuid}' ),
            ( 'mp', 'materialsproject_mp1342_bao', ref(
                [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                  'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                  'K.A.Persson' ], 'Commentary: The Materials Project: A'
                ' materials genome approach to accelerating materials'
                ' innovation', 'APL Materials 1 (2013) 011002', 2013,
                '10.1063/1.4812323' ),
              'Phonon branches of BaO calculated with phonopy from the force'
              ' constants of the Materials Project (pheasy, with the'
              ' non-analytic term from its Born charges), entry mp-1342,'
              ' https://www.materialsproject.org/materials/mp-1342, the same'
              f' calculation as the phonon spectra of {fn_mp}',
              'CC-BY-4.0', 'https://next-gen.materialsproject.org/about/terms'
              ) ):
        compare.export_literature(
            ident, reference, origin + along, 'dispersion',
            bands_series( phonopy( key )['bands'] ), terms = terms,
            stated_at = stated_at, calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    compare.export_datafile( fn_pdb )
    export_janaf()
    export_gmelin()
    export_msd()
    export_dispersion()

def pc( x, digits = 0 ):
    return f'{100 * x:+.{digits}f}%'

def numbers():
    # Numbers of the comments of the validation plots, per candidate (old,
    # new, mp, pdb).
    f = files()
    tj, cpj, sj = compare.janaf( janaf_table )
    tg, cpg = produce.gmelin()
    def gr( k, t ):
        return 2 * compare.cv_file( f[k], [ t ] )[0] / cpg[tg == t][0] - 1
    def jr( k, t ):
        i = int( np.argmin( abs( tj - t ) ) )
        return 2 * compare.cv_file( f[k], [ tj[i] ] )[0] / cpj[i] - 1
    def sr( k, t ):
        i = int( np.argmin( abs( tj - t ) ) )
        return 2 * compare.entropy_file( f[k], [ tj[i] ] )[0] / sj[i] - 1
    te, dte, te0 = produce.theta_elastic()
    u = measured_u()
    sv = sound_all()
    gam = { 'new' : shell()['gamma'], 'mp' : phonopy( 'mp' )['gamma'],
            'pdb' : phonopy( 'phonondb' )['gamma'] }
    bands = calc_bands()
    return {
        'g' : { k : { t : gr( k, t ) for t in ( 10.0, 20.0, 50.0, 100.0,
                                                200.0, 290.0 ) } for k in f },
        'j' : { k : jr( k, 298.15 ) for k in f },
        's' : { k : [ sr( k, t ) for t in ( 100, 298.15, 1000 ) ]
                for k in f },
        'theta' : { k : debye( f[k] ) for k in f },
        'tg' : { t : theta_of_cv( c / 2, t ) for t, c in zip(
            tg, cpg, strict = True ) if t in ( 5.0, 10.0, 20.0 ) },
        'te' : te, 'dte' : dte, 'te0' : te0,
        'msd' : { k : { el : review.msd_at( f[k], 293 )[el] / u[el][0] - 1
                        for el in elements } for k in f },
        'u' : u,
        'sound' : { k : ( min( sound_deviation( s ) ),
                          max( sound_deviation( s ) ) )
                    for k, s in sv.items() },
        'to' : { k : g['TO'] / produce.TO_MEASURED - 1
                 for k, g in gam.items() },
        'lo' : { k : g['LO'] / produce.LO_MEASURED - 1
                 for k, g in gam.items() if 'LO' in g },
        'rms' : { k : float( np.sqrt( np.mean( nearest_deviation( b )**2 ) ) )
                  for k, b in bands.items() },
        'd2' : { k : max( x['max_second_difference'] for x in b.values() )
                 for k, b in bands.items() },
        'a' : { 'mp' : phonopy( 'mp' )['a'],
                'pdb' : phonopy( 'phonondb' )['a'] },
        'sh' : shell(),
        'xmax' : xmax_cp(),
        'cpcv' : { t : produce.cp_minus_cv( t ) for t in ( 200.0, 290.0 ) } }

def xmax_cp():
    # Highest temperature of Gmelin (1969) up to which Cp - Cv stays below
    # the spread of Cv/Cp-1 of the candidates (the end of the heat capacity
    # plot).
    f = files()
    T, cp = produce.gmelin()
    ok = []
    for t, c in zip( T, cp, strict = True ):
        r = [ 2 * compare.cv_file( f[k], [ t ] )[0] / c - 1
              for k in ( 'new', 'mp', 'pdb' ) ]
        ok.append( produce.cp_minus_cv( t ) < max( r ) - min( r ) )
    i = ok.index( False, int( np.argmax( T >= 100 ) ) )
    return float( T[i - 1] )

def entropy_gmelin( t ):
    # Entropy (J/(K mol BaO)) at t from the Cp of Gmelin, with the Debye
    # law of THETA0 below 5 K as in the publication.
    T, cp = produce.gmelin()
    tl = np.linspace( 0.02, T[0], 250 )
    cl = np.array( [ 2 * debye_cv( x ) for x in tl / THETA0 ] )
    x, y = np.concatenate( [ tl, T[1:] ] ), np.concatenate( [ cl, cp[1:] ] )
    m = x <= t
    return float( np.trapezoid( y[m] / x[m], x[m] ) )

def entropy_cpcv( t = 298.15 ):
    # Entropy (J/(K mol BaO)) at t of the thermal expansion term Cp - Cv,
    # integrated over T with Cp - Cv as produce.cp_minus_cv: with the
    # expansion scaled with the Cp of Gmelin (Grueneisen) and constant (an
    # upper limit).
    T, cp = produce.gmelin()
    k = produce.cp_minus_cv( T[-1] ) * cp[-1] / T[-1]
    tt = np.linspace( 0.5, t, 3000 )
    cc = np.interp( tt, T, cp )
    return ( float( np.trapezoid( k * ( cc / cp[-1] )**2, tt ) ),
             float( k * t ) )

def ta_deviation():
    # Mean deviation of the shell model from the transverse acoustic
    # phonons of Chang et al. (calculated / measured - 1).
    return float( np.mean( [ x[4] / x[3] - 1 for x in shell()['points']
                             if x[1] in ( 'TA', 'TA1' ) ] ) )

def entropy_deficit( k, t ):
    # Entropy of the candidate k minus that of the Cp of Gmelin at t.
    return ( 2 * compare.entropy_file( files()[k], [ t ] )[0]
             - entropy_gmelin( t ) )

def comments():
    # Texts of the validation file (for the proposed data file as final:
    # no mention of the curves of NCrystal 4.4.6).
    n = numbers()
    g, th, ms, sd = n['g'], n['theta'], n['msd'], n['sound']
    sh, s = n['sh'], n['s']
    tg = n['tg']
    def gl( k ):
        return ( f'{pc( g[k][10.0] )} at 10 K, {pc( g[k][20.0] )} at 20 K,'
                 f' {pc( g[k][50.0], 1 )} at 50 K, {pc( g[k][100.0], 1 )} at'
                 f' 100 K and {pc( g[k][200.0], 1 )} at 200 K' )
    def rng( k ):
        return f'{pc( sd[k][0], 1 )} to {pc( sd[k][1], 1 )}'
    def m( k ):
        return f'{pc( ms[k]["Ba"] )} (Ba) and {pc( ms[k]["O"] )} (O)'
    def alt( k ):
        # Common part of the reasons of the alternatives, against fn.
        return (
            f' Its phonons deviate by {n["rms"][k]:.2f} THz (rms, nearest'
            ' branch) from those measured by neutrons'
            f' ({fn} {n["rms"]["new"]:.2f} THz), and its sound velocities by'
            f' {rng( k )} from those of the elastic constants ({rng( "new" )}).'
            f' Heat capacity {pc( g[k][100.0], 1 )} at 100 K and'
            f' {pc( g[k][200.0], 1 )} at 200 K from Gmelin (1969)'
            f' ({pc( g["new"][100.0], 1 )} and {pc( g["new"][200.0], 1 )}),'
            f' entropy at 298.15 K {pc( s[k][1], 1 )} from NIST-JANAF'
            f' ({pc( s["new"][1], 1 )}), displacements at 293 K {m( k )} from'
            f' X-ray diffraction ({pc( ms["new"]["Ba"] )} and'
            f' {pc( ms["new"]["O"] )}).' )
    reason_pdb = (
        'VDOS from the force constants of phonondb (mp-1342, PBEsol, with'
        f' Born charges, a = {n["a"]["pdb"]:.3f} Aa), made with phonopy. Its'
        ' transverse and longitudinal optical phonons at the zone centre are'
        f' {pc( n["to"]["pdb"] )} and {pc( n["lo"]["pdb"] )} from the'
        f' measured ones ({fn} {pc( n["to"]["new"], 1 )} and'
        f' {pc( n["lo"]["new"], 1 )}).' + alt( 'pdb' ) )
    reason_mp = (
        'VDOS from the force constants of the Materials Project (mp-1342,'
        f' pheasy, with Born charges, a = {n["a"]["mp"]:.3f} Aa), made with'
        ' phonopy. Its transverse and longitudinal optical phonons at the'
        f' zone centre are {pc( n["to"]["mp"] )} and {pc( n["lo"]["mp"] )}'
        f' from the measured ones ({fn} {pc( n["to"]["new"], 1 )} and'
        f' {pc( n["lo"]["new"], 1 )}).' + alt( 'mp' ) )
    c_cp = (
        'Heat capacity of a pressed powder from 5 to 290 K (Gmelin 1969,'
        ' smoothed values) and NIST-JANAF (an evaluation, from Gmelin below'
        f' 300 K). {fn} is {gl( "new" )} from Gmelin. Below 30 K the'
        ' measured heat capacity is far above that of every calculation: its'
        f' apparent Debye temperature is {tg[5.0]:.0f} K at 5 K and'
        f' {tg[10.0]:.0f} K at 10 K, and Gmelin gives {THETA0:.0f} K at 0 K'
        ' from his measurements at 1.2 to 4.2 K, while the elastic constants'
        ' of a single crystal at room temperature (Vetter and Bartels 1973)'
        f' give {n["te"]:.0f}({n["dte"]:.0f}) K, or {n["te0"]:.0f} K'
        ' extrapolated to 0 K with their measured temperature derivatives.'
        f' {fn}, fitted to the phonons measured by neutrons on a single'
        f' crystal (Chang et al. 1975), gives {th["new"]:.0f} K at 2 K. The'
        f' calculation of phonondb gives {gl( "pdb" )} ({th["pdb"]:.0f} K at'
        ' 2 K), that of the Materials Project'
        f' {gl( "mp" )} ({th["mp"]:.0f} K). Cp exceeds the harmonic Cv by'
        ' the thermal expansion term (from the expansion coefficient of'
        ' Zollweg 1955 and the bulk modulus of Vetter and Bartels),'
        f' {n["cpcv"][200.0]:.1%} at 200 K and {n["cpcv"][290.0]:.1%} at'
        f' 290 K. Above {n["xmax"]:.0f} K it is larger than the differences'
        ' between the calculations, so the plot ends there.' )
    d50, d290 = entropy_deficit( 'new', 50.0 ), entropy_deficit( 'new',
                                                                 290.0 )
    dsc = entropy_cpcv()
    sj = compare.janaf( janaf_table )[2]
    s298 = sj[int( np.argmin( abs( compare.janaf( janaf_table )[0]
                                   - 298.15 ) ) )]

    def sc( k ):
        return ( f'{pc( s[k][1] + dsc[0] / s298, 1 )} to'
                 f' {pc( s[k][1] + dsc[1] / s298, 1 )}' )
    c_s = (
        f'Entropy of NIST-JANAF (from calorimetry). {fn} is'
        f' {pc( s["new"][0], 1 )} from it at 100 K, {pc( s["new"][1], 1 )}'
        f' at 298.15 K and {pc( s["new"][2], 1 )} at 1000 K. Against the'
        ' entropy integrated from the heat capacity of Gmelin (1969) its'
        f' deficit at 290 K is {-d290:.2f} J/(K mol BaO), of which'
        f' {-d50:.2f} J/(K mol BaO) accrue below 50 K, where the measured'
        ' heat capacity of the powder is above that of every calculation.'
        f' phonondb gives {pc( s["pdb"][0], 1 )}, {pc( s["pdb"][1], 1 )}'
        f' and {pc( s["pdb"][2], 1 )} from NIST-JANAF, the Materials Project'
        f' {pc( s["mp"][0], 1 )}, {pc( s["mp"][1], 1 )} and'
        f' {pc( s["mp"][2], 1 )}. The harmonic entropy lacks the part of'
        ' thermal expansion, at 298.15 K'
        f' {dsc[0]:.2f} to {dsc[1]:.2f} J/(K mol BaO) (expansion scaled with'
        ' Cp, or constant): with it, the differences from NIST-JANAF at'
        f' 298.15 K are {sc( "new" )} ({fn}), {sc( "pdb" )} (phonondb) and'
        f' {sc( "mp" )} (Materials Project). Above room temperature the'
        ' harmonic'
        ' entropy falls below NIST-JANAF, as the phonons soften with thermal'
        ' expansion.' )
    def c_msd( el, other = '' ):
        u, du = n['u'][el]
        return (
            f'Single crystal X-ray diffraction at 293 K (Vidal-Valat et al.'
            f' 1978, B = {u / B2U:.2f}({du / B2U:.2f}) Aa^2, U ='
            f' {u:.4f} Aa^2). {fn} is {pc( ms["new"][el] )} from it, phonondb'
            f' {pc( ms["pdb"][el] )} and the Materials Project'
            f' {pc( ms["mp"][el] )}.' + other )
    ta = ta_deviation()
    soft = ( 1 + ms['new']['Ba'] )**0.5 - 1
    sp = sh['spread']
    sba = sp['Ba'][-1] / review.msd_at( files()['new'], 293 )['Ba']
    c_ba = c_msd( 'Ba', (
        ' Over the parameter sets of the shell model allowed by the'
        ' uncertainties of its fit, the displacements of Ba at 293 K vary by'
        f' {sba:.1%}'
        ' (standard deviation). B varies by 5 to 7% with the cut-off of the'
        ' reflections used, as random oscillations around its mean'
        ' (Vidal-Valat et al.). Extinction (1 to 2% in the first'
        ' reflections) was not corrected, which lowers B if anything, and'
        ' their analysis with it corrected gave no significant change. The'
        ' transverse acoustic phonons measured by'
        ' neutrons at room temperature (Chang et al. 1975), which carry'
        f' most of the displacements of Ba, are {-100 * ta:.1f}% above those'
        f' of the shell model on average, while the X-ray value of Ba'
        f' needs phonons {-100 * soft:.1f}% softer than the shell model.' ) )
    c_o = c_msd( 'O' )
    dev = matched_deviation()
    c_disp = (
        'Phonon frequencies measured by inelastic neutron scattering at room'
        ' temperature (Chang et al. 1975, 99 phonons) and sound velocities'
        ' of the elastic constants at room temperature (Vetter and Bartels'
        ' 1973), against the branches of the shell model fitted to both,'
        f' from which the phonon spectra of {fn} come, and of phonondb and'
        f' the Materials Project. The shell model deviates by'
        f' {sh["rms_THz"]:.2f} THz (rms, at most {np.abs( dev ).max():.2f}'
        ' THz) from the measured phonons, and gives the transverse and'
        ' longitudinal optical phonons at the zone centre'
        f' {pc( n["to"]["new"], 1 )} and {pc( n["lo"]["new"], 1 )} from the'
        f' measured ones, and sound velocities {rng( "new" )} from those of'
        f' the elastic constants. phonondb gives {pc( n["to"]["pdb"] )} and'
        f' {pc( n["lo"]["pdb"] )} at the zone centre and sound velocities'
        f' {rng( "pdb" )}, the Materials Project {pc( n["to"]["mp"] )} and'
        f' {pc( n["lo"]["mp"] )} at the zone centre and sound velocities'
        f' {rng( "mp" )}. With the nearest calculated'
        ' branch to each measured phonon, the deviations are'
        f' {n["rms"]["new"]:.2f} THz (shell model), {n["rms"]["pdb"]:.2f} THz'
        f' (phonondb) and {n["rms"]["mp"]:.2f} THz (Materials Project). The'
        ' acoustic phonons measured by Chang et al. nearest to the zone'
        ' centre move faster than the sound of the elastic constants: '
        + ', '.join( f'{br} along {d} by {pc( r )} at xi = {x:g}'
                     for d, br, x, v, r in chord_velocities() )
        + ' (frequency over wave vector, less than the slope at the zone'
        ' centre as the branches bend down), so the shell model, which'
        ' fits both, lies below the measured phonons there.' )
    def line_reason( k, what ):
        return ( f'Branches {what} at steps of 0.01 in xi, followed through'
                 ' crossings by eigenvector overlap: the largest second'
                 f' difference along a branch is {n["d2"][k]:.2f} THz, and'
                 ' the curves were checked by eye.' )
    return { 'xmax' : n['xmax'],
             'reason_mp' : reason_mp, 'reason_pdb' : reason_pdb,
             'c_cp' : c_cp, 'c_s' : c_s, 'c_ba' : c_ba, 'c_o' : c_o,
             'c_disp' : c_disp,
             'lr_new' : line_reason( 'new', 'of the shell model' ),
             'lr_mp' : line_reason( 'mp', 'calculated with phonopy' ),
             'lr_pdb' : line_reason( 'pdb', 'calculated with phonopy' ) }

VALIDATION = """\
# Validation of {fn}
# against the heat capacity and entropy, the displacements from X-ray
# diffraction, and the phonons measured by inelastic neutron scattering
# and sound velocities of the elastic constants.

[[datafile]]
file = "{fn_pdb}"
label = "phonondb (PBEsol, Born charges)"
reason = "{reason_pdb}"
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project (pheasy)"
reason = "{reason_mp}"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{c_cp}"
xmin = 5
xmax = {xmax:.0f}

[[plot.data]]
literature = "gmelin1969_bao"
divide_by = 2
gamma = [0, 0]
note = "pressed powder"

[[plot.data]]
literature = "janaf_ba034_bao"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "{c_s}"
xmin = 100
xmax = 2200

[[plot.data]]
literature = "janaf_ba034_bao_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Ba"
cfg = [""]
comment = "{c_ba}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "vidalvalat1978_bao_ba"
element = "Ba"

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = "{c_o}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "vidalvalat1978_bao_o"
element = "O"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of BaO was found."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "{c_disp}"

[[plot.data]]
literature = "chang1975_bao"

[[plot.data]]
literature = "vetter1973_bao_sound"

[[plot.data]]
literature = "chang1975_bao_shell_fit"
line = true
line_reason = "{lr_new}"
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp1342_bao"
line = true
line_reason = "{lr_pdb}"
vdos_of_datafile = "{fn_pdb}"

[[plot.data]]
literature = "materialsproject_mp1342_bao"
line = true
line_reason = "{lr_mp}"
vdos_of_datafile = "{fn_mp}"
"""

def validation():
    return VALIDATION.format( fn = fn, fn_mp = fn_mp, fn_pdb = fn_pdb,
                              **comments() )

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_msd()
    plot_xs()
    plot_dispersion()
    summary()
    datalib()

if __name__ == '__main__':
    main()
