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





# Plots for the README: Bragg cross sections of the structures compared, the
# VDOS curves at 600K (the file) and 300K of Noguere et al. 2020, msd
# against Willis 1963 (20 to 1087C) and Butt et al. 1993 (293K), heat
# capacity and entropy against Huntzicker and Westrum 1971 (and Fink 1982
# at 298K), and total cross sections against EXFOR. Also
# the files for ncrystal-datalib: validation plots, data from publications
# and the data file with the curves at 300K.

import NCrystal as NC
import numpy as np
from produce import fn, fn300

from ncdataprep import compare, matutils, plots, review

R = 8.314462618

def table( f ):
    import csv
    with ( matutils.subdir( 'input' ) / f ).open() as fh:
        return list( csv.DictReader( x for x in fh
                                     if not x.startswith( '#' ) ) )

# B. T. M. Willis, Proc. R. Soc. A 274 (1963) 134, Table 2 (crystal G,
# neutron diffraction): temperature (C), B of U and O (Aa^2), each with its
# standard deviation. From 325C the refinement also displaces O along
# <111> (relaxation parameter delta of the table).
willis_rows = table( 'willis1963_table2.csv' )
willis_C = [ float( r['temperature (C)'] ) for r in willis_rows ]
willis_B = { e : ( [ float( r[f'B_{e} (A^2)'] ) for r in willis_rows ],
                   [ float( r[f'B_{e} sd'] ) for r in willis_rows ] )
             for e in ( 'U', 'O' ) }
willis = { e : ( v[0][0], v[1][0] ) for e, v in willis_B.items() }
MASS = { 'U' : 238.0289, 'O' : 15.999 }
H, KBJ, AMU = 6.62607015e-34, 1.380649e-23, 1.66053906660e-27

def debye_theta( mB, T ):
    # Characteristic temperature (K) of eq. (3) of Willis 1963, from the
    # mean of m B over the atoms of UO2 (amu Aa^2), at temperature T (K).
    from scipy.integrate import quad
    from scipy.optimize import brentq
    def rhs( th ):
        x = th / T
        phi = quad( lambda t: t / np.expm1( t ), 0, x )[0] / x
        return 6 * H**2 * T / ( KBJ * th**2 ) * ( phi + x / 4 ) * 1e20 / AMU
    return brentq( lambda th: rhs( th ) - mB, 30, 3000 )

def mean_mB( bu, bo ):
    return ( MASS['U'] * bu + 2 * MASS['O'] * bo ) / 3

def willis_theta():
    # eq. (3) of Willis 1963 from his Table 2, with T and with the reduced
    # temperature T' = T (V/V0)^(2 gamma) of p. 136 (gamma 1.7, volume
    # expansion 3.24e-5/K, from 20C), and from the files (no expansion).
    stated = table( 'willis1963_text.csv' )[0]
    print( f'Willis 1963, p. 143: Theta {stated["Theta (K)"]}'
           f'({stated["uncertainty (+-K)"]}) K above 400C' )
    b = 8 * np.pi**2
    for tc, bu, bo in zip( willis_C, *( willis_B[e][0] for e in ( 'U', 'O' ) ),
                           strict = True ):
        T = tc + 273.15
        Tr = T * ( 1 + 3.24e-5 * ( tc - 20 ) )**( 2 * 1.7 )
        th = [ debye_theta( mean_mB( bu, bo ), t ) for t in ( T, Tr ) ]
        fl = []
        for _, f in files():
            m = review.msd_at( f, T )
            fl.append( debye_theta( mean_mB( b * m['U'], b * m['O'] ), T ) )
        print( f'  {tc:g}C: eq. (3) {th[0]:.0f} K, with T\' {th[1]:.0f} K;'
               ' files ' + ', '.join( f'{x:.0f}' for x in fl ) + ' K' )

def noguere( name ):
    # {temperature (K): (E (meV), partial DOS (1/eV))} of Table I (U) or II
    # (O) of Noguere et al. 2020.
    rows = table( name )
    E = np.array( [ float( r['energy transfer (meV)'] ) for r in rows ] )
    return { int( k.split()[0] ) : ( E, np.array( [ float( r[k] )
                                                    for r in rows ] ) )
             for k in rows[0] if k.endswith( 'K (1/eV)' ) }

def noguere_curves():
    return { 'U' : noguere( 'noguere2020_tableI.csv' ),
             'O' : noguere( 'noguere2020_tableII.csv' ) }

def msd_curve( E, g, T, m ):
    # msd (Aa^2) of a normalised VDOS (E in eV) of an atom of mass m (amu).
    hb2 = ( H / ( 2 * np.pi ) )**2 / ( 2 * AMU ) / 1.602176634e-19 * 1e20
    x, y = E[1:], g[1:]
    return hb2 / m * np.trapezoid( y / x / np.tanh( x / ( 2 * 8.617333262e-5
                                                         * T ) ), x )

def compare_noguere():
    # The curves of the data files against Tables I and II of Noguere et al.
    # 2020 at the same temperature, and the msd of the full tables.
    nc = noguere_curves()
    for ( lbl, f ), t in zip( files(), ( 600, 300 ), strict = True ):
        for e in ( 'U', 'O' ):
            Ef, gf = compare.full_vdos( f, e )
            en, g = nc[e][t]
            sel = en >= 1e3 * Ef[50]
            gi = np.interp( en[sel], 1e3 * Ef, gf )
            gt = g[sel] / np.trapezoid( g[sel], en[sel] )
            gi = gi / np.trapezoid( gi, en[sel] )
            print( f'{lbl}, {e}: against Noguere et al. {t}K from'
                   f' {en[sel][0]:g} meV, largest difference'
                   f' {abs( gi - gt ).max() / gt.max():.1e} of the maximum' )
    for t in sorted( nc['U'] ):
        out = []
        for e in ( 'U', 'O' ):
            E, g = nc[e][t]
            i = int( np.argmax( g > 0 ) )
            Eg, gg = compare.full_curve( ( 1e-3 * E[i], 1e-3 * E[-1] ), g[i:] )
            mean = np.trapezoid( Eg * gg, Eg )
            out.append( f'{e} mean energy {1e3 * mean:.2f} meV, msd at 293K'
                        f' {msd_curve( Eg, gg, 293.0, MASS[e] ):.5f}' )
        print( f'Noguere et al. {t}K (full table): ' + ', '.join( out ) )
    for lbl, f in files():
        print( f'{lbl}: msd at 293K by the same sum ' + ', '.join(
            f'{e} {msd_curve( *compare.full_vdos( f, e ), 293.0, MASS[e] ):.5f}'
            for e in ( 'U', 'O' ) ) )

def pang():
    # Rows of Tables A1 to A3 of Pang et al. 2014 (meV), without the TA
    # point at (0.8,0.8,0) at 1200K flagged as a probable misprint.
    rows = []
    for t in ( 'A1', 'A2', 'A3' ):
        rows += table( f'pang2014_table{t}.csv' )
    return rows

def pang_softening():
    # Mean E(1200K)/E(295K) - 1 per branch.
    out = {}
    for r in pang():
        if r['E295 (meV)'] and r['E1200 (meV)'] and r['unsure'] == '0':
            out.setdefault( r['branch'], [] ).append(
                float( r['E1200 (meV)'] ) / float( r['E295 (meV)'] ) - 1 )
    return out

def pang_elastic():
    # C11, C12, C44 (GPa) at 295K from the initial slopes of LA [001], TA
    # [001] and LA [110] (fits E = c1 q + c3 q^3 to the points up to 0.4
    # r.l.u.), the density of the file, and the Debye temperature at 0 K of
    # these elastic constants.
    a = 5.4682
    rho = 4 * ( MASS['U'] + 2 * MASS['O'] ) * AMU / ( a * 1e-10 )**3
    hbar_meV = 6.582119569e-13
    def slope( branch, d ):
        pts = []
        for r in pang():
            q = np.array( [ float( r[k] ) for k in ( 'qx', 'qy', 'qz' ) ] )
            if ( r['branch'] == branch and r['direction'] == d
                 and r['E295 (meV)'] and 0 < q.max() <= 0.41 ):
                pts.append( ( np.linalg.norm( q ), float( r['E295 (meV)'] ) ) )
        q, E = ( np.array( v ) for v in zip( *pts, strict = True ) )
        c = np.linalg.lstsq( np.vstack( [ q, q**3 ] ).T, E, rcond = None )[0]
        v = c[0] * a / ( 2 * np.pi ) * 1e-10 / hbar_meV
        return rho * v**2
    c11, c44 = slope( 'LA', '001' ), slope( 'TA', '001' )
    c12 = 2 * slope( 'LA', '110' ) - c11 - 2 * c44
    ta110 = slope( 'TA', '110' )
    n = np.random.default_rng( 1 ).normal( size = ( 4000, 3 ) )
    n /= np.linalg.norm( n, axis = 1 )[:, None]
    s = 0.0
    for d in n:
        G = ( c12 + c44 ) * np.outer( d, d )
        G[np.diag_indices( 3 )] = c11 * d**2 + c44 * ( 1 - d**2 )
        s += np.sum( ( np.linalg.eigvalsh( G ) / rho )**-1.5 )
    vm = ( s / len( n ) / 3 )**( -1 / 3 )
    th = ( H / ( 2 * np.pi ) * vm * ( 6 * np.pi**2 * 12 / ( a * 1e-10 )**3 )
           **( 1 / 3 ) / KBJ )
    return c11 / 1e9, c12 / 1e9, c44 / 1e9, ta110 / 1e9, vm, th

def theta_low( f, energies = ( 2, 4, 6 ) ):
    # Debye temperatures (3 E^2/g)^(1/3)/k of the VDOS per atom of a data
    # file at a few energies (meV).
    EU, gU = compare.full_vdos( f, 'U' )
    EO, gO = compare.full_vdos( f, 'O' )
    out = []
    for e in energies:
        x = 1e-3 * e
        g = ( np.interp( x, EU, gU ) + 2 * np.interp( x, EO, gO ) ) / 3
        out.append( ( 3 * x**2 / g )**( 1 / 3 ) / 8.617333262e-5 )
    return out

def print_pang():
    for b, v in pang_softening().items():
        print( f'Pang et al. 2014, {b}: E(1200K)/E(295K) - 1 mean'
               f' {np.mean( v ):+.1%} ({len( v )} points, {min( v ):+.1%} to'
               f' {max( v ):+.1%})' )
    c11, c12, c44, ta110, vm, th = pang_elastic()
    print( f'Pang et al. 2014 at 295K: C11 {c11:.0f}, C12 {c12:.0f}, C44'
           f' {c44:.0f} GPa (TA [110] {ta110:.0f}), mean sound velocity'
           f' {vm:.0f} m/s, Debye temperature at 0 K {th:.0f} K' )
    for lbl, f in files():
        print( f'{lbl}: Debye temperature of the VDOS per atom at 2, 4, 6'
               ' meV ' + ', '.join( f'{x:.0f}' for x in theta_low( f ) )
               + ' K, at 0 K (Cv) '
               f'{compare.debye_from_t3( compare.cv_file( f, [ 1 ] )[0] ):.0f}'
               ' K' )
    from scipy.signal import find_peaks
    for lbl, f in files():
        for e in ( 'U', 'O' ):
            E, g = compare.full_vdos( f, e )
            p, _ = find_peaks( g, prominence = 0.02 * g.max() )
            top = 1e3 * E[np.nonzero( g > 0.01 * g.max() )[0][-1]]
            print( f'{lbl}, {e}: peaks at ' + ', '.join(
                f'{1e3 * E[i]:.1f}' for i in p ) + f' meV, upper edge (1% of'
                f' the maximum) {top:.1f} meV' )
    nc = noguere_curves()
    for e in ( 'U', 'O' ):
        m = { t : np.trapezoid( E * g, E ) / np.trapezoid( g, E )
              for t, ( E, g ) in nc[e].items() }
        print( f'Noguere et al. 2020, {e}: mean energy ' + ', '.join(
            f'{t}K {v:.2f}' for t, v in m.items() ) + f' meV, 1200K/300K - 1'
            f' {m[1200] / m[300] - 1:+.1%}, 600K/300K - 1'
            f' {m[600] / m[300] - 1:+.1%}' )

def butt():
    # B (Aa^2) and esd of U and O recommended at 293K by Butt et al. 1993
    # (Table 1, from three diffraction studies).
    r = { x['quantity'] : ( float( x['value'] ), float( x['esd'] ) )
          for x in table( 'butt1993_table1_uo2.csv' ) }
    return { 'U' : r['B+ (U)'], 'O' : r['B- (O)'] }

def fink():
    # Cp and Cv (J/(K mol UO2)) at 298K of Fink 1982.
    r = table( 'fink1982_298K.csv' )[0]
    return float( r['Cp_J_per_K_mol'] ), float( r['Cv_J_per_K_mol'] )

# J. J. Huntzicker and E. F. Westrum, J. Chem. Thermodyn. 3 (1971) 61,
# Table 2 (smoothed, checked against the page): Cp and S of UO2 (cal/(K
# mol UO2)). The 30 K row, in the magnetic transition (Cp printed in
# parentheses, no S), is left out. Rows of 273.15 and 298.15 K (printed at
# the end) put in order.
CAL = 4.184
huntz_T = [ 5, 10, 15, 20, 25, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 120,
            130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240, 250,
            260, 270, 273.15, 280, 290, 298.15, 300, 350 ]
huntz_cp = [ 0.0059, 0.0636, 0.277, 0.807, 1.84, 2.37, 2.63, 2.93, 3.27, 3.98,
             4.71, 5.43, 6.14, 6.83, 7.51, 8.17, 8.80, 9.41, 9.98, 10.52,
             11.02, 11.49, 11.92, 12.32, 12.70, 13.05, 13.38, 13.69, 13.99,
             14.27, 14.53, 14.61, 14.79, 15.02, 15.20, 15.24, 16.23 ]
huntz_S = [ 0.0017, 0.0173, 0.0756, 0.219, 0.497, 1.953, 2.285, 2.612, 2.938,
            3.597, 4.265, 4.941, 5.622, 6.304, 6.987, 7.669, 8.348, 9.023,
            9.692, 10.353, 11.006, 11.650, 12.283, 12.904, 13.515, 14.114,
            14.701, 15.277, 15.842, 16.396, 16.940, 17.11, 17.473, 17.996,
            18.41, 18.509, 20.934 ]

# Cp of UO2 at 298.15K, 63.6 J/(K mol), recommended by J. K. Fink, M. G.
# Chasanov and L. Leibowitz, report ANL-CEN-RSD-77-1 (1977),
# https://doi.org/10.2172/5291605, and the standard entropy, 77.03(20)
# J/(K mol), of the CODATA Key Values for Thermodynamics (J. D. Cox, D. D.
# Wagman and V. A. Medvedev, Hemisphere, New York 1989).
thermo298 = { 'cp' : 63.6, 'S' : 77.03 }

def files():
    inp, out = matutils.subdir( 'input' ), matutils.subdir( 'output' )
    return ( ( compare.old( 'Noguere et al. 2020, 600K (kept)' ),
               inp / fn ),
             ( compare.candidate( 'Noguere et al. 2020, 300K' ),
               out / fn300 ) )

def plot_structures():
    inp = matutils.subdir( 'input' )
    s = review.structures(
        matutils.subdir( 'results' ) / fn, inp / fn,
        'NCrystal 4.4.6 (COD 9009049, Wyckoff 1963)',
        [ ( 'COD 1541665 (Wasserstein 1951, uraninite)',
            inp / 'cod_1541665.cif', None ),
          ( 'COD 2310001 (993K)', inp / 'cod_2310001.cif', None ),
          ( 'mp-1597 (DFT)', inp / 'mp-1597.cif', None ) ] )
    review.print_distances( s, [ ( 'U', 'O', 8 ) ] )
    review.plot_structures( s, 0, 'UO2', wl = np.linspace( 0.5, 6.5, 1201 ) )
    a = 5.4682
    print( f'Bragg cut-off: d111 {a / 3**0.5:.4f} Aa, wavelength '
           f'{2 * a / 3**0.5:.3f} Aa, energy '
           f'{1e3 * NC.wl2ekin( 2 * a / 3**0.5 ):.3f} meV' )

def plot_vdos():
    curves = [ ( lbl, { e : compare.full_vdos( f, e ) for e in ( 'U', 'O' ) } )
               for lbl, f in files() ]
    review.plot_vdos( curves, { 'U' : 1 / 3, 'O' : 2 / 3 }, 0.085 )
    for lbl, f in files():
        for e in ( 'U', 'O' ):
            E, g = compare.full_vdos( f, e )
            print( f'{lbl}, {e}: mean phonon energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )

def plot_msd( plt ):
    # msd of U and O of the files against Willis 1963 at all temperatures.
    b = 8 * np.pi**2
    T = np.linspace( 5, 1400, 60 )
    Tw = np.asarray( willis_C, dtype = float ) + 273.15
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    lbls = [ lb for lb, _ in files() ]
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in files() ]
    for ax, e in zip( axs, ( 'U', 'O' ), strict = True ):
        for lbl, m, st in zip( lbls, msd, compare.styles( lbls ),
                               strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if e == 'O'
                     else None, **st )
        B, dB = ( np.asarray( x ) for x in willis_B[e] )
        ax.errorbar( Tw, B / b, dB / b, fmt = 'o', ms = 4, mfc = 'none',
                     color = 'k', capsize = 2, label = compare.measured(
                         'Willis 1963 (neutron, single crystal)' ) if e == 'O'
                     else None )
        bt = butt()[e]
        ax.errorbar( [ 293.0 ], [ bt[0] / b ], [ bt[1] / b ], fmt = 's',
                     ms = 4, color = 'k', capsize = 2, label =
                     compare.measured( 'Butt et al. 1993 (recommended,'
                                       ' 3 studies)' ) if e == 'O' else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, f in files():
        for t in ( 20, 293.15, 600 ):
            m = review.msd_at( f, t )
            print( f'{lbl}: msd at {t}K: U {m["U"]:.5f}, O {m["O"]:.5f} Aa^2' )
        m = review.msd_at( f, 293.0 )
        print( '  against Butt et al. 1993 at 293K: ' + ', '.join(
            f'{e} {m[e]:.5f} / {x / b:.5f} - 1 = {m[e] * b / x - 1:+.1%}'
            f' ({( m[e] * b - x ) / d:+.1f} sigma)'
            for e, ( x, d ) in butt().items() ) )
        for e in ( 'U', 'O' ):
            B, dB = willis_B[e]
            r = [ ( review.msd_at( f, t )[e] * b / x, d / x ) for t, x, d
                  in zip( Tw, B, dB, strict = True ) ]
            print( f'  {e}: file/Willis 1963 at', ', '.join(
                f'{t:g}C {x:.3f}({d:.3f})' for t, ( x, d ) in zip(
                    willis_C, r, strict = True ) ) )

def thermo():
    # Harmonic Cv and entropy against Huntzicker and Westrum 1971 per mol of
    # atoms (plot, the entropy less R ln3 per mol UO2 from 120 K only), and
    # per mol UO2 (printed).
    T = np.asarray( huntz_T, dtype = float )
    cp = CAL * np.asarray( huntz_cp )
    S = CAL * np.asarray( huntz_S )
    sm = np.where( T >= 120, S - R * np.log( 3 ), np.nan )
    compare.plot_thermo( files(), T, cp / 3, sm / 3, 'Huntzicker and Westrum'
                         ' 1971 (with magnetic and crystal-field parts, S'
                         ' less R ln3 from 120 K)', 360 )
    for lbl, f in files():
        cv = 3 * compare.cv_file( f, T )
        s = 3 * compare.entropy_file( f, T )
        print( f'{lbl}: per mol UO2, Cv/Cp-1 at', ', '.join(
            f'{t:g}K {x / y - 1:+.3f}' for t, x, y in zip( T, cv, cp,
                                                         strict = True )
            if t in ( 10, 20, 25, 35, 50, 80, 120, 200, 298.15, 350 ) ) )
        print( '  (S + R ln3)/S - 1 at', ', '.join(
            f'{t:g}K {( x + R * np.log( 3 ) ) / y - 1:+.4f}' for t, x, y in
            zip( T, s, S, strict = True ) if t in ( 120, 200, 298.15,
                                                   350 ) ) )
    cpf, cvf = fink()
    for lbl, f in files():
        cv = 3 * compare.cv_file( f, [ 298.0 ] )[0]
        print( f'{lbl}: Cv at 298K {cv:.2f} J/(K mol UO2), Fink 1982 Cp'
               f' {cpf:.2f} ({cv / cpf - 1:+.2%}), Cv {cvf:.2f}'
               f' ({cv / cvf - 1:+.2%}), (Cp - Cv)/Cp of Fink'
               f' {1 - cvf / cpf:.2%}' )
    for lbl, f in files():
        s = 3 * compare.entropy_file( f, [ 298.15 ] )[0]
        cv = 3 * compare.cv_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: per mol UO2 at 298.15K: S {s:.2f}, S + R ln3 '
               f'{s + R * np.log( 3 ):.2f} against {thermo298["S"]:.2f}'
               f' J/(K mol), Cv {cv:.2f} against Cp {thermo298["cp"]:.2f}'
               ' J/(K mol); Cv at 20, 50, 100, 200K', ' '.join(
                   f'{3 * x:.2f}' for x in compare.cv_file(
                       f, [ 20, 50, 100, 200 ] ) ) )

def exfor_sets():
    # (label, energies, cross sections per UO2, temperature) of the
    # measurements of UO2.
    out = []
    for s, lbl in ( ( '30168002', 'Rodriguez et al. 1967, sintered' ),
                    ( '20161004', 'Beshai 1966, sintered' ) ):
        E, xs, _ = compare.exfor( s )
        out.append( ( f'{lbl} (EXFOR {s})', E, xs, 293.15 ) )
    E, xs, c = compare.exfor( '30636004' )
    for t in sorted( set( c['TEMP'] ) ):
        sel = np.asarray( c['TEMP'] ) == t
        out.append( ( f'Adib et al. 1982, powder, {t:g}K (EXFOR 30636004)',
                      E[sel], xs[sel], t ) )
    return out

def adib_metal():
    # Natural U metal of Adib et al. 1982 (EXFOR 30636002, 293K) against
    # free U atoms above 0.1 eV, a check of their normalisation.
    E, xs, c = compare.exfor( '30636002' )
    sel = ( np.asarray( c['TEMP'] ) == 293 ) & ( E > 0.1 )
    m = NC.load( 'freegas::U/19.1gcm3;temp=293K' )
    r = xs[sel] / compare.total_xs( m, NC.ekin2wl( E[sel] ) )
    print( f'Adib et al. 1982, U metal, 293K, above 0.1 eV: data/free U '
           f'{r.mean():.3f}, std {r.std():.3f} ({sel.sum()} points)' )

def plot_xs_exfor( plt ):
    f = matutils.subdir( 'results' ) / fn
    ecut = NC.wl2ekin( 2 * 5.4682 / 3**0.5 )
    Em = np.geomspace( 1e-3, 2.0, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for t, ls in ( ( 293.15, '-' ), ( 483, '--' ) ):
        m = NC.load( f'{f};temp={t}K' )
        axs[0].plot( Em, 3 * compare.total_xs( m, NC.ekin2wl( Em ) ), ls,
                     lw = 1, color = 'k', label = f'{fn}, {t:g}K' )
    for i, ( lbl, E, xs, t ) in enumerate( exfor_sets() ):
        m = NC.load( f'{f};temp={t}K' )
        r = xs / ( 3 * compare.total_xs( m, NC.ekin2wl( E ) ) )
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}', label = lbl )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, ecut ), ( ecut, 0.1 ), ( 0.1, 2.0 ) ):
            sel = ( lo < E ) & ( hi >= E )
            if sel.sum() > 2:
                print( f'{lbl}: data/file from {1e3 * lo:.4g} to '
                       f'{1e3 * hi:.4g} meV: mean {r[sel].mean():.3f}, '
                       f'std {r[sel].std():.3f} ({sel.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn per UO2]' )
    axs[0].set_ylim( 0, 120 )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].axvline( ecut, color = 'k', lw = 0.5, ls = ':' )
    axs[1].set_ylim( 0.5, 1.5 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    m0, m1 = ( NC.load( f'{g};temp=293.15K' ) for _, g in files() )
    E = np.array( [ 1e-3, 0.01, 0.0253, 0.1, 1.0 ] )
    print( 'Scattering cross section at 293.15K, curves at 300K over 600K at',
           ', '.join( f'{1e3 * e:g} meV {x / y - 1:+.4f}' for e, x, y in zip(
               E, m1.scatter.xsect( ekin = E ), m0.scatter.xsect( ekin = E ),
               strict = True ) ) )

validation = """
# Validation of UO2_sg225_UraniumDioxide.ncmat against measured total cross
# sections, displacements, heat capacity and entropy.

[[datafile]]
file = "UO2_sg225_UraniumDioxide_300K.ncmat"
label = "Noguere et al. 2020, 300 K"
reason = "The phonon spectra Noguere et al. 2020 derived at 300 K, instead of \
those at 600 K: the mean squared displacement of U at 293 K is 8% smaller \
(0.00249 against 0.00272 Aa^2), 11% below the 0.00279(13) Aa^2 recommended \
by Butt et al. 1993 (the curves at 600 K: 2% below) and further below the \
values of Willis 1963 (0.73 to 0.85 of them from 213 to 1087 C), that of O 1% \
smaller, the entropy at 298 K (with R ln3 for the magnetic ground state) \
1.7% below the measured one, and the scattering cross section at 293 K \
changes by less than 2%."
extra = true

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
extra_cfg = ["temp=483K"]
comment = "Sintered UO2 at room temperature. Rodriguez et al. 1967 are 1.3% \
below UO2_sg225_UraniumDioxide.ncmat on average above the Bragg cut-off \
(2.05 meV, 6.31 Aa), with a scatter of 4% and the Bragg edges at the right \
energies, and 7% above it below the cut-off. NCrystal leaves out the \
magnetic (paramagnetic) scattering of the U ions, and the sample (95% of \
the crystal density) may scatter at small angles from its pores. Beshai \
1966 (digitised from a figure, not corrected for the resolution) is 12% \
above on average, with a scatter of 20%, mostly at the Bragg edges. The \
powder of Adib et al. 1982 (on request) is 23% below above 0.1 eV, and \
erratic below, while their U metal agrees with free U atoms within 1.5% \
there: the normalisation of the powder is in doubt."
xmin = 1e-4
xmax = 2

[[plot.data]]
exfor = "30168002"
divide_by = 3
note = "sintered"

[[plot.data]]
exfor = "20161004"
divide_by = 3
note = "sintered"

[[plot.data]]
exfor = "30636004"
divide_by = 3
note = "powder"
extra = true

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "COMMENT_MSD"
xmin = 2
xmax = 1500

[[plot.data]]
literature = "willis1963_uo2_u"
element = "U"

[[plot.data]]
literature = "willis1963_uo2_o"
element = "O"

[[plot.data]]
literature = "butt1993_uo2_u"
element = "U"

[[plot.data]]
literature = "butt1993_uo2_o"
element = "O"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 5
xmax = 350

[[plot.data]]
literature = "huntzicker1971_uo2"
divide_by = 3
gamma_reason = "GAMMA_REASON"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "COMMENT_S"
xmin = 5
xmax = 350

[[plot.data]]
literature = "huntzicker1971_uo2_entropy"
divide_by = 3
gamma_reason = "GAMMA_REASON"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The phonon spectra of UO2_sg225_UraniumDioxide.ncmat are \
those Noguere et al. 2020 fitted to their inelastic neutron scattering \
spectra at 600 K (Tables I and II of the publication, identical above 4 meV \
for U and 7.2 meV for O), so they can not test it. The measured spectra of \
Pang et al. 2014 and of Noguere et al. are only in figures. The phonon \
energies Pang et al. 2014 measured at 295 K (Tables A1 to A3) give a Debye \
temperature of 386 K at 0 K from the initial slopes of the acoustic \
branches, while the curves of the file follow 432 K below 6 meV (too little \
weight at the lowest energies)."
"""

comments = {
    'COMMENT_MSD' : """Willis 1963 measured the displacements of U and O
    by neutron diffraction on a single crystal from 20 to 1087 C (293 to
    1360 K). O agrees with UO2_sg225_UraniumDioxide.ncmat within 3% from
    20 to 608 C and is 3 to 8% above it at higher temperatures. U is above
    it at all temperatures: the file gives 0.69(13) of the measured value
    at 20 C, 0.85(4) at 325 C (598 K, about the temperature of its phonon
    spectra), and 0.80 to 0.93 elsewhere (1.4 to 8 standard deviations).
    The phonon spectra at 300 K of Noguere et al. 2020 give 8% less for U.
    Butt et al. 1993 recommend B = 0.22(1) Aa^2 for U and 0.43(1) Aa^2
    for O at 293 K, combined from three later diffraction studies (Rouse,
    Willis and Pryor 1968, Faber and Lander 1976, Ahmed et al. 1977), well
    below the 0.31(4) and 0.49(6) Aa^2 of Willis 1963 at 20 C. Against
    these the file is 2% below for U (0.5 standard deviations) and 11%
    above for O (5 standard deviations), the spectra at 300 K 11% below
    for U and 10% above for O. The measurements disagree among themselves
    by more than their errors, so the U deficit against Willis 1963 alone
    is not established.
    The file uses the phonon spectra of 600 K and the cell of room
    temperature at all temperatures, so it can not follow the further
    softening and thermal expansion far above 600 K. From 325 C the
    refinement also displaces O along the body diagonals (anharmonic
    motion), so B of O is not a plain isotropic displacement there.
    Willis 1963 sums both into one characteristic temperature, from the
    mean of m B over the atoms (his eq. (3), with a reduced temperature
    for the thermal expansion): 377(10) K above 400 C. The same equation
    gives 399 K for the file at all temperatures (6% above, about 2
    standard deviations) and 400 K at 293 K, the 400(8) K of Butt et al.
    1993.""",
    'COMMENT_CP' : """Huntzicker and Westrum 1971 (smoothed, per mol of
    UO2, divided by 3). The measured heat capacity of UO2 is not all from
    phonons. Below the antiferromagnetic transition at 30.44 K (its row at
    30 K left out, peak 391 cal/(K mol)) magnons add to it. From there to
    about 120 K the publication finds a large excess, which it ascribes to
    magnetic short-range order and coupling of the U4+ ions to the lattice.
    Above, the crystal-field levels of U4+ add 0.38 cal/(K mol) at 300 K
    (2.5% of Cp). So the harmonic heat capacity of
    UO2_sg225_UraniumDioxide.ncmat is far below at low temperatures (by 71%
    at 10 to 25 K, 19% at 50 K), which says nothing about its phonons.
    Above 120 K the publication accounts for the measured Cp within 1% by
    phonons from the measured dispersion, the crystal-field part and Cp -
    Cv (about 1.6% at 300 K, 1.1% in the tables of Fink 1982): a harmonic
    heat capacity about 3.5 to 4% below Cp at 300 K.
    UO2_sg225_UraniumDioxide.ncmat is 0.2 to 0.5% below at 120 to 200 K
    and 2.9% below at 298 K, consistent within the 1 to 2% such a split
    allows. At these temperatures the heat capacity is close to its
    classical limit: the phonon spectra at 300 K of Noguere et al. 2020,
    rather than those at 600 K, give 0.4% less at 298 K.""",
    'COMMENT_S' : """Huntzicker and Westrum 1971 (per mol of UO2, divided
    by 3). The measured entropy includes that of the magnetic ground state
    of U4+, a triplet according to the publication: R ln3 per mol of UO2
    (3.0 J/(K mol) per atom) once disordered, expected to be released by the
    magnetic transition at 30.44 K and the excess heat capacity up to about
    120 K. So the harmonic entropy of the phonons is expected to be below
    the measured one by about that much. With R ln3 added,
    UO2_sg225_UraniumDioxide.ncmat is 1.9% above the measured entropy at
    120 K, 1.0% at 200 K and 0.3% at 298 K, and the phonon spectra at 300
    K of Noguere et al. 2020 1.6 to 2.0% below. The crystal-field levels
    add a little more entropy near room temperature, not subtracted.""",
    'GAMMA_REASON' : """UO2 is an insulator: its heat capacity beyond the
    phonons, from magnetic order and the crystal-field levels of U4+, is
    not of the form gamma T, so nothing is subtracted.""",
}

def datalib():
    text = validation.lstrip( '\n' )
    for k, v in comments.items():
        text = text.replace( k, ' '.join( v.split() ) )
    compare.export_validation( fn, text )
    compare.export_datafile( fn300 )
    wref = { 'authors' : [ 'B.T.M.Willis' ], 'title' : 'Neutron '
             'diffraction studies of the actinide oxides II. Thermal motions '
             'of the atoms in uranium dioxide and thorium dioxide between '
             'room temperature and 1100 C', 'publication' : 'Proceedings of '
             'the Royal Society of London A 274 (1963) 134-144', 'year' :
             1963, 'doi' : '10.1098/rspa.1963.0118' }
    T = [ t + 273.15 for t in willis_C ]
    for e, name in ( ( 'U', 'uranium' ), ( 'O', 'oxygen' ) ):
        compare.export_literature(
            f'willis1963_uo2_{e.lower()}', wref, f'Debye-Waller factor B of '
            f'the {name} atoms of UO2 from 20 to 1087 C, from neutron '
            'diffraction on a small crystal of fused UO2 (O/U 2.000(5)), '
            'Table 2 of the publication (fluorite structure with isotropic '
            'temperature factors, and from 325 C the O atoms displaced along '
            'the body diagonals), with the standard deviations of the '
            'refinement.', 'debye_waller_b', [ {
                'temperatures_K' : T, 'b_AA2' : willis_B[e][0],
                'b_err_AA2' : willis_B[e][1] } ] )
    bref = { 'authors' : [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ],
             'title' : 'Compilation of temperature factors of cubic'
             ' compounds',
             'publication' : 'Acta Crystallographica A49 (1993) 171-174',
             'year' : 1993, 'doi' : '10.1107/S0108767392006974' }
    for e, name, sign in ( ( 'U', 'uranium', 'B+' ),
                           ( 'O', 'oxygen', 'B-' ) ):
        x, d = butt()[e]
        compare.export_literature(
            f'butt1993_uo2_{e.lower()}', bref, f'Debye-Waller factor B of'
            f' the {name} atoms of UO2 recommended at room temperature (293'
            f' K), {sign} of Table 1 of the publication, combined from the'
            ' diffraction data of Ahmed et al. 1977, Faber and Lander 1976'
            ' and Rouse, Willis and Pryor 1968 (with and without correction'
            ' for thermal diffuse scattering), with its esd.',
            'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                                  'b_AA2' : [ x ], 'b_err_AA2' : [ d ] } ] )
    href = { 'authors' : [ 'J.J.Huntzicker', 'E.F.Westrum' ], 'title' :
             'The magnetic transition, heat capacity, and thermodynamic '
             'properties of uranium dioxide from 5 to 350 K', 'publication' :
             'The Journal of Chemical Thermodynamics 3 (1971) 61-76',
             'year' : 1971, 'doi' : '10.1016/S0021-9614(71)80067-8' }
    origin = ( ' of UO2 per mol of UO2, measured by adiabatic calorimetry, as'
               ' smoothed in Table 2 of the publication, converted from'
               ' cal/(K mol) with 1 cal = 4.184 J. The row at 30 K, in the'
               ' antiferromagnetic transition at 30.44 K, is left out. The'
               ' values include the magnetic part (transition, magnons and'
               ' an excess up to about 120 K) and that of the crystal-field'
               ' levels of U4+ (0.38 cal/(K mol) at 300 K).' )
    j = lambda v: [ float( f'{CAL * x:.5g}' ) for x in v ] # noqa: E731
    compare.export_literature(
        'huntzicker1971_uo2', href, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : huntz_T,
                             'cp_J_per_K_mol' : j( huntz_cp ) } ] )
    compare.export_literature(
        'huntzicker1971_uo2_entropy', href, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : huntz_T, 's_J_per_K_mol' : j( huntz_S ) } ] )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos()
    plot_msd( plt )
    willis_theta()
    compare_noguere()
    print_pang()
    thermo()
    plot_xs_exfor( plt )
    adib_metal()
    datalib()

if __name__ == '__main__':
    main()
