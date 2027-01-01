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
# VDOS curves, heat capacity and entropy against the tables of Alcock et al.
# 1994 (with the phonon softening they imply), msd against the measured
# Debye-Waller factor, the dispersion of the force constants of Millington
# and Squires 1971 against the phonons they measured at 296K, and total
# cross sections against EXFOR. Printed: the elastic constants of those
# force constants and the Debye temperatures at 0K. Also the files for
# ncrystal-datalib: validation plots, data from publications and the data
# files of the two candidates.

import csv

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import bvk, compare, matutils, plots, review

fn = produce.fn
el = 'Na'
mass = 22.990
exfor_sets = ( ( '11443002', 'Joki et al. 1955' ),
               ( '21281003', 'Hodgson et al. 1952' ) )

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385, Table 3.9
# (adopted Cp and S of Na, J/(K mol), rows chosen here, checked against the
# page image) and section 3.6 (adopted electronic heat capacity
# coefficient gamma, 1.36(4) mJ/(K^2 mol)).
alcock = { 'doi' : '10.1063/1.555945',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555945.pdf',
           'gamma' : 1.36e-3 }
alcock_T = [ 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 120, 150,
             200, 250, 298.15 ]
alcock_cp = [ 0.0794, 0.5866, 1.8561, 3.7721, 6.032, 8.351, 12.404, 15.384,
              17.693, 19.414, 20.721, 21.717, 22.479, 23.543, 24.766,
              25.995, 27.059, 28.161 ]
alcock_S = [ 0.0290, 0.1987, 0.6519, 1.4350, 2.5147, 3.8209, 6.8022,
             10.051, 13.070, 15.933, 18.615, 21.116, 23.445, 27.644, 33.028,
             40.329, 46.243, 51.103 ]
# The same, Table 3.1 (p. 425): adopted Debye temperature at 0 K (K), from
# the calorimetry of four studies from 0.15 to 4 K, and Table 3.4 (p. 426):
# uncertainty of the adopted S at 298.15 K (J/(K mol)).
alcock_theta0 = ( 157, 2 )
alcock_S298_err = 0.3

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Na at 293K (Aa^2).
butt = ( 7.9, 0.2 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1, Na:
# nu_m (THz), T_m (K), f_-2, f_2 of their model of the Debye-Waller factor,
# fitted to a phonon density of states at 90K.
sears = ( 3.84, 184, 4.558, 0.494 )

def stdlib():
    return matutils.subdir( 'results' ) / fn

def candidate():
    return matutils.subdir( 'output' ) / produce.fn_scaled

def bvk296():
    return matutils.subdir( 'output' ) / produce.fn_bvk

def sears_msd( T ):
    nu, tm, fm2, f2 = sears
    y = np.asarray( T ) / tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( mass * nu ) / ( 8 * np.pi**2 )

def plot_structures():
    inp = matutils.subdir( 'input' )
    n = review.load( stdlib(), ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, n.info ) # noqa: E731
    review.plot_structures(
        [ ( 'Na_sg229.ncmat (293K, a=4.2906)', n, '-' ),
          ( 'COD 9008545 (Wyckoff 1963)', cif( 'cod_9008545.cif' ), ':' ),
          ( 'COD 9011002 (Barrett 1956, 78K, a=4.235)',
            cif( 'cod_9011002.cif' ), ':' ),
          ( 'mp-127 (DFT, a=4.2081)', cif( 'mp-127.cif' ), '--' ) ], 0,
        'Na', wl = np.linspace( 0.5, 7.0, 651 ) )

def files():
    return ( ( compare.old( 'Landolt-Boernstein (90 K), kept' ), stdlib() ),
             ( compare.candidate( 'force constants at 296 K (Millington and'
                                  ' Squires 1971)' ), bvk296() ),
             ( compare.candidate( f'energies x{produce.scale:g} (entropy at '
                                  '298 K)' ), candidate() ) )

def elastic( shells ):
    # Elastic constants C11, C12, C44 (1e11 dyn/cm^2) of force constants
    # (bvk shells, N/m), from the sound velocities of the long waves along
    # [100], longitudinal (C11) and transverse (C44), and of the shear wave
    # along [110] polarised along [1-10], (C11-C12)/2, with the cell of
    # Millington and Squires (4.29 Aa, their Table 2). Modes are picked by
    # polarisation, not by order: with the printed +58 the transverse waves
    # along [100] are faster than the longitudinal one.
    a = 4.29
    rho = 2 * produce.mass * bvk.AMU / ( a * 1e-10 )**3
    rs, phis = bvk.neighbours( shells )
    def rc2( h, p ):
        # rho c^2 (Pa) of the mode polarised nearest to p at a small wave
        # vector along h, negative for an unstable mode (bvk.energies does
        # not allow those).
        q = 1e-3 * np.asarray( h, float )
        d = np.einsum( 'n,nij->ij', 1 - np.cos( np.pi * rs @ q ), phis )
        w2, v = np.linalg.eigh( d / ( produce.mass * bvk.AMU ) )
        i = np.abs( np.asarray( p, float ) @ v ).argmax()
        k = 2 * np.pi * np.linalg.norm( q ) / ( a * 1e-10 )
        return rho * w2[i] / k**2
    c11, c44, cs = rc2( ( 1, 0, 0 ), ( 1, 0, 0 ) ), \
        rc2( ( 1, 0, 0 ), ( 0, 0, 1 ) ), rc2( ( 1, 1, 0 ), ( 1, -1, 0 ) )
    return np.array( [ c11, c11 - 2 * cs, c44 ] ) * 10 / 1e11

def force_constants():
    # Elastic constants of the three columns of Table 1 of Millington and
    # Squires (and of the constrained one with the printed +58), the
    # Debye temperatures at 0K of the curves, and that of the Cp of Alcock
    # et al. at 5K (less gamma T).
    sh = produce.millington_shells()
    sh[3] = bvk.shell( ( 3, 1, 1 ), xx = 0.042, yy = 0.058, yz = -0.038,
                       xz = 0.008 )
    for col, s in ( ( 'T296K_constrained', None ),
                    ( 'T296K_constrained, 4yy +58 as printed', sh ),
                    ( 'T296K_unconstrained', None ), ( 'T90K', None ) ):
        c = elastic( s or produce.millington_shells( col ) )
        print( f'Millington and Squires, {col}: C11, C12, C44 '
               + ', '.join( f'{x:.3f}' for x in c ) + ' x1e11 dyn/cm2,'
               f' C11-C12 {c[0] - c[1]:+.3f}, bulk modulus'
               f' {( c[0] + 2 * c[1] ) / 3 * 10:.2f} GPa' )
    Ew = produce.millington_model( 64, 'T90K' )
    print( f'force constants at 90 K: Emax {Ew[0].max():.2f} meV, msd at'
           f' 293K {bvk.msd( Ew, produce.mass, 293.0 ):.4f} Aa^2' )
    Ew = produce.millington_model( 64 )
    print( f'force constants at 296 K: Emax {Ew[0].max():.2f} meV' )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        print( f'{lbl}: Debye temperature at 0K {compare.theta0( E, g ):.1f}'
               f' K, Emax {1e3 * E[-1]:.2f} meV' )
    t, c = alcock_T[0], alcock_cp[0] - alcock['gamma'] * alcock_T[0]
    print( f'Alcock et al. at {t} K (less gamma T): Debye temperature'
           f' {compare.debye_from_t3( c / t**3 ):.1f} K, adopted from the'
           f' calorimetry below 4 K (their Table 3.1) {alcock_theta0[0]:g}'
           f'({alcock_theta0[1]:g}) K' )

# Phonons measured at 296K by Millington and Squires 1971, digitised from
# their Figs. 2 to 6 (input/, see its header). Per figure: the direction as
# named in ncrystal-datalib, its unit vector, the end of the axis (|q|a/2pi
# as printed), and for the directions off the axes the normal of their
# mirror plane: the mode polarised along it has no cross section in that
# plane (p. 247), so the points are those of the other two.
THZ = 4.135667696 # meV per THz
s18 = np.radians( 18 )
fig_dirs = {
    2 : ( 'Gamma-H', ( 1, 0, 0 ), 1.0, None ),
    3 : ( 'Gamma-N', ( 1, 1, 0 ), 0.5**0.5, None ),
    4 : ( 'Gamma-P-H', ( 1, 1, 1 ), 3**0.5, None ),
    5 : ( '18 deg from [1,0,0] in (001)', ( np.cos( s18 ), np.sin( s18 ), 0 ),
          0.8, ( 0, 0, 1 ) ),
    6 : ( '45 deg from [0,0,1] in (1-10)', ( 0.5, 0.5, 0.5**0.5 ), 1.4,
          ( 1, -1, 0 ) ) }

def millington_figs():
    # Measured points: {(figure, branch): (|q|a/2pi, THz)}, sorted in q.
    f = matutils.subdir( 'input' ) / 'millington1971_fig2-6.csv'
    rows = list( csv.DictReader( r for r in f.read_text().splitlines()
                                 if not r.startswith( '#' ) ) )
    out = {}
    for fg in fig_dirs:
        for b in ( 'L', 'T' ):
            p = sorted( ( float( r['qa_2pi'] ), float( r['nu_THz'] ) )
                        for r in rows if int( r['figure'] ) == fg
                        and r['branch'] == b )
            out[fg, b] = tuple( np.array( p ).T )
    return out

def branches( shells, fg, qa ):
    # Frequencies (THz) along the direction of figure fg at |q|a/2pi = qa,
    # by branch, from eigenvectors: on the axes L (along the direction) and
    # T (on [zz0] T1 along [0,0,1] and T2 along [1,-1,0]), off the axes the
    # two modes polarised in the mirror plane (T the lower, L the upper).
    _, u, _, n = fig_dirs[fg]
    u = np.asarray( u, float ) / np.linalg.norm( u )
    rs, phis = bvk.neighbours( shells )
    q = np.outer( np.asarray( qa, float ), u )
    d = np.einsum( 'qn,nij->qij', 1 - np.cos( np.pi * q @ rs.T ), phis )
    w2, v = np.linalg.eigh( d / ( produce.mass * bvk.AMU ) )
    f = bvk.HBAR * np.sqrt( np.clip( w2, 0, None ) ) / bvk.MEV / THZ
    idx = np.arange( len( q ) )
    if n is not None:
        nn = np.asarray( n, float ) / np.linalg.norm( n )
        off = np.abs( np.einsum( 'i,qij->qj', nn, v ) ).argmax( 1 )
        fi = np.sort( np.where( np.arange( 3 ) == off[:, None], np.inf, f ),
                      axis = 1 )
        return { 'T' : fi[:, 0], 'L' : fi[:, 1] }
    il = np.abs( np.einsum( 'i,qij->qj', u, v ) ).argmax( 1 )
    ft = np.sort( np.where( np.arange( 3 ) == il[:, None], np.inf, f ),
                  axis = 1 )[:, :2]
    out = { 'L' : f[idx, il] }
    if fg == 3:
        it1 = np.abs( v[:, 2, :] ).argmax( 1 )
        out['T1 [0,0,1]'] = f[idx, it1]
        out['T2 [1,-1,0]'] = ft.sum( 1 ) - f[idx, it1]
    else:
        out['T'] = ft[:, 0]
    return out

def dispersion_models():
    # Force constants of Table 1 of Millington and Squires compared with the
    # measured phonons: label, shells, scale of the frequencies.
    sh = produce.millington_shells()
    sh[3] = bvk.shell( ( 3, 1, 1 ), xx = 0.042, yy = 0.058, yz = -0.038,
                       xz = 0.008 )
    t90 = produce.millington_shells( 'T90K' )
    return ( ( '296 K, constrained, 4yy = -58', produce.millington_shells(),
               1.0 ),
             ( '296 K, constrained, 4yy = +58 as printed', sh, 1.0 ),
             ( '296 K, unconstrained',
               produce.millington_shells( 'T296K_unconstrained' ), 1.0 ),
             ( '90 K', t90, 1.0 ),
             ( f'90 K, frequencies x{produce.scale:g}', t90,
               produce.scale ) )

def dispersion_residuals( shells, scale = 1.0 ):
    # Calculated minus measured frequencies (THz), {(figure, branch): array}:
    # L points against L, T points against the nearer T branch.
    out = {}
    for ( fg, b ), ( x, y ) in millington_figs().items():
        br = { k : scale * v for k, v in branches( shells, fg, x ).items() }
        if b == 'L':
            c = br['L']
        else:
            t = np.array( [ v for k, v in br.items() if k != 'L' ] )
            c = t[ np.abs( t - y ).argmin( 0 ), np.arange( len( y ) ) ]
        out[fg, b] = c - y
    return out

def plot_dispersion( plt ):
    # The force constants at 296K (-58 and +58) and at 90K against the
    # phonons measured at 296K. Printed: rms and mean of calculated minus
    # measured frequencies by figure and branch, the scale of the
    # frequencies that fits best, and the frequencies at H and N.
    meas = millington_figs()
    models = dispersion_models()
    fig, axs = plt.subplots( 1, 5, figsize = ( 7.6, 3.8 ), sharey = True,
                             layout = 'constrained', width_ratios = [
                                 d[2] for d in fig_dirs.values() ] )
    cand = compare.candidate( 'force constants at 296 K, 4yy = -58' )
    st = [ ( cand, models[0][1], compare.style( cand ) ),
           ( '296 K, 4yy = +58 as printed', models[1][1],
             { 'color' : 'C1', 'lw' : 0.8, 'ls' : ':' } ),
           ( 'force constants at 90 K (phonons of Woods et al. 1962)',
             models[3][1], { 'color' : '0.55', 'lw' : 1.2 } ) ]
    for ax, ( fg, ( name, _, xmax, _ ) ) in zip( axs, fig_dirs.items(),
                                                strict = True ):
        x = np.linspace( 0, xmax, 281 )
        for lbl, sh, kw in st:
            for i, e in enumerate( branches( sh, fg, x ).values() ):
                ax.plot( x, e, **kw, label = lbl if fg == 2 and i == 0
                         else None )
        for b, mfc in ( ( 'L', 'k' ), ( 'T', 'none' ) ):
            ax.plot( *meas[fg, b], 'o', ms = 2.5, color = 'k', mfc = mfc,
                     mew = 0.7, label = compare.measured(
                         f'Millington and Squires 1971, 296 K, {b}'
                         ' (digitised)' ) if fg == 2 else None )
        ax.set_title( f'Fig. {fg}: ' + name.split( ' from' )[0], loc = 'left',
                      fontsize = 7 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( '|q|a/2pi', fontsize = 8 )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 4.2 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    y = np.concatenate( [ v[1] for v in meas.values() ] )
    for lbl, sh, s in models:
        res = dispersion_residuals( sh, s )
        print( f'Table 1, {lbl}, calculated - measured (THz):' )
        for ( fg, b ), r in res.items():
            print( f'  Fig. {fg} {b}: {len( r )} points, rms'
                   f' {np.sqrt( ( r**2 ).mean() ):.3f}, mean {r.mean():+.3f}'
                   f' ({100 * ( r / meas[fg, b][1] ).mean():+.1f}%)' )
        r = np.concatenate( list( res.values() ) )
        c = r + y
        print( f'  all: {len( r )} points, rms {np.sqrt( ( r**2 ).mean() ):.3f}'
               f' THz, mean {r.mean():+.3f} THz, best scale of the'
               f' frequencies {( c * y ).sum() / ( c * c ).sum():.3f}' )
        if s == 1.0:
            h = branches( sh, 2, [ 1.0 ] )['L'][0]
            nb = branches( sh, 3, [ 0.5**0.5 ] )
            print( f'  H {h:.3f} THz, N ' + ', '.join(
                f'{k} {v[0]:.3f}' for k, v in nb.items() ) + ' THz' )
            # Measured points near H ([z00] and [zzz]) and N ([zz0]), and
            # the highest one, against the calculated frequencies.
            top = max( ( y.max(), k ) for k, ( _, y ) in meas.items() )[1]
            for ( fg, b ), lo in ( ( ( 2, 'L' ), 0.9 ), ( ( 2, 'T' ), 0.9 ),
                                   ( ( 4, 'T' ), 1.55 ), ( ( 3, 'T' ), 0.6 ),
                                   ( top, 0 ) ):
                x, yy = meas[fg, b]
                k = ( x > lo ) if lo else ( yy == yy.max() )
                print( f'  Fig. {fg} {b}: ' + ', '.join(
                    f'|q|a/2pi {a:.3f} measured {m:.3f} THz calculated'
                    f' {m + d:.3f}' for a, m, d in zip(
                        x[k], yy[k], res[fg, b][k], strict = True ) ) )

def plot_vdos( plt ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    fs = files()
    for ( lbl, f ), st in zip( fs, compare.styles( [ lb for lb, _ in fs ] ),
                               strict = True ):
        E, g = compare.full_vdos( f )
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.3f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def thermo():
    T = np.asarray( alcock_T, dtype = float )
    g = alcock['gamma']
    dev = compare.plot_thermo( files(), T, np.asarray( alcock_cp ) - g * T,
                               np.asarray( alcock_S ) - g * T,
                               'Alcock et al. 1994, less gamma T', 300 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}:' )
        for t, c, s in zip( T, dc, ds, strict = True ):
            if t in ( 10, 20, 30, 50, 100, 200, 250, 298.15 ):
                print( f'  T={t:g}K: Cv/(Cp-gamma T)-1 {c:+.3f}, phonon '
                       f'energies from entropy {100 * s:+.1f}%' )
    s298 = alcock_S[-1] - g * 298.15
    for lbl, f in files():
        x = compare.softening_file( f, [ 298.15 ] * 3, [
            s298 - alcock_S298_err, s298, s298 + alcock_S298_err ] )
        print( f'{lbl}: phonon energies from the entropy at 298.15 K'
               f' {100 * x[1]:+.2f}% ({100 * x[2]:+.2f}% to'
               f' {100 * x[0]:+.2f}% with S -+{alcock_S298_err:g} J/(K mol))' )
    Tj, cpj, Sj = compare.janaf( 'Na-002', tmin = 100, tmax = 300 )
    print( 'NIST-JANAF Na-002 against Alcock et al.: Cp ' + ', '.join(
        f'{t:g}K {c / np.interp( t, T, alcock_cp ) - 1:+.4f}'
        for t, c in zip( Tj, cpj, strict = True ) ) + '; S ' + ', '.join(
        f'{t:g}K {s / np.interp( t, T, alcock_S ) - 1:+.4f}'
        for t, s in zip( Tj, Sj, strict = True ) ) )

def plot_msd():
    b = 8 * np.pi**2
    review.plot_msd( list( files() ), [ el ],
                     [ ( compare.measured( f'B={butt[0]}({butt[1]*10:.0f})'
                                           'Aa^2, Butt et al. 1988' ), 293,
                         { el : butt[0] / b } ) ],
                     [ ( 'model of Sears and Shelley 1991 (90 K DOS)', 293,
                         { el : float( sears_msd( 293 ) ) } ) ],
                     tmax = 371 )
    for lbl, f in files():
        print( f'{lbl}: msd at 293K {review.msd_at( f, 293 )[el]:.5f} Aa^2' )
    print( f'Butt et al. {butt[0] / b:.5f}({butt[1] / b:.5f}), Sears and '
           f'Shelley {sears_msd( 293 ):.5f} Aa^2' )

def scaled( s, t, cfg = '' ):
    info = NC.createInfo( str( stdlib() ) )
    di = info.dyninfos[0]
    e0, e1 = di.vdosOrigEgrid()
    c = NC.NCMATComposer( str( stdlib() ) )
    c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), di.vdosOrigDensity() )
    return NC.directMultiCreate( c.create_ncmat(), f'temp={t}K{cfg}' )

def tradeoff():
    # msd and Bragg cross sections at 1 and 2Aa of the file and of the
    # candidate against the curve of the file with its energies scaled to the
    # entropy of Alcock et al. at each temperature (an estimate of the
    # phonons there). Also the scale that matches the msd of Butt et al.
    E, g = compare.full_vdos( stdlib() )
    wl = np.array( [ 1.0, 2.0, 4.0 ] )
    for t in ( 50, 80, 150, 200, 250, 298.15 ):
        S = np.interp( t, alcock_T, alcock_S )
        se = 1 + float( compare.softening( E, g, [ t ], [ S ],
                                           alcock['gamma'] )[0] )
        ms = { k : scaled( s, t, ';comp=bragg' ) for k, s in (
            ( 'file', 1.0 ), ( 'candidate', produce.scale ),
            ( 'entropy', se ) ) }
        ms['bvk296'] = NC.directMultiCreate( bvk296().read_text(),
                                             f'temp={t}K;comp=bragg' )
        ref = ms['entropy'].scatter.xsect( wl = wl )
        print( f'T={t:g}K: energies from entropy x{se:.3f}; msd ' + ', '.join(
            f'{k} {m.info.atominfos[0].msd:.4f}' for k, m in ms.items() )
               + ' Aa^2; Bragg at 1, 2, 4Aa against the curve from entropy: '
               + ' '.join( f'{k} ' + ' '.join(
                   f'{100 * ( x / y - 1 ):+.1f}%' for x, y in zip(
                       ms[k].scatter.xsect( wl = wl ), ref, strict = True ) )
                   for k in ( 'file', 'bvk296', 'candidate' ) ) )
    target = butt[0] / ( 8 * np.pi**2 )
    lo, hi = 0.8, 1.0
    for _ in range( 30 ):
        mid = 0.5 * ( lo + hi )
        if scaled( mid, 293 ).info.atominfos[0].msd > target:
            lo = mid
        else:
            hi = mid
    print( f'energies x{mid:.4f} give the msd of Butt et al. at 293K' )
    for t in ( 80, 293.15 ):
        f0 = scaled( 1.0, t, ';comp=bragg' ).scatter.xsect( wl = wl )
        fc = scaled( produce.scale, t, ';comp=bragg' ).scatter.xsect(
            wl = wl )
        fb = NC.directMultiCreate( bvk296().read_text(),
                                   f'temp={t}K;comp=bragg'
                                   ).scatter.xsect( wl = wl )
        print( f'T={t:g}K: against file, Bragg at 1, 2, 4Aa, candidate ' +
               ' '.join( f'{100 * ( x / y - 1 ):+.1f}%'
                         for x, y in zip( fc, f0, strict = True ) )
               + ', bvk296 ' + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%'
                                         for x, y in zip( fb, f0,
                                                          strict = True ) ) )
    wlt = np.geomspace( 0.5, 20, 200 )
    a = compare.total_xs( review.load( stdlib() ), wlt )
    for lbl, f in ( ( 'candidate', candidate() ), ( 'bvk296', bvk296() ) ):
        c = compare.total_xs( review.load( f ), wlt )
        r = c / a - 1
        print( f'total cross section at 293.15K, {lbl} against file: '
               f'{100 * r[wlt < 6].min():+.2f} to'
               f' {100 * r[wlt < 6].max():+.2f}% below 6Aa,'
               f' {100 * r[wlt > 6.5].min():+.2f} to'
               f' {100 * r[wlt > 6.5].max():+.2f}% above 6.5Aa' )

def plot_exfor( plt ):
    m = review.load( stdlib() )
    Em = np.geomspace( 0.01, 12, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), 'k', lw = 1,
                 label = 'Na_sg229.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs, _ = compare.exfor( s )
        sel = E < 12
        E, xs = E[sel], xs[sel]
        r = xs / compare.total_xs( m, NC.ekin2wl( E ) )
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i+1}',
                     label = f'{lbl} (EXFOR {s})' )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i+1}' )
        for a, b in ( ( 0.01, 0.1 ), ( 0.1, 1 ), ( 1, 12 ) ):
            k = ( a <= E ) & ( b > E )
            if k.sum():
                print( f'{lbl}: data/file {a:g}-{b:g} eV mean '
                       f'{r[k].mean():.3f}, std {r[k].std():.3f} '
                       f'({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / Na_sg229.ncmat' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Na_sg229.ncmat against measured total cross sections,
# Debye-Waller factor and phonon dispersion, and evaluated heat capacities
# and entropies.

[[datafile]]
file = "Na_sg229_bvk296.ncmat"
label = "force constants at 296 K"
extra = true
reason = "Phonon spectrum of the Born-von Karman force constants to fifth \
neighbours fitted by Millington and Squires 1971 to phonons of sodium \
measured by neutron scattering at 296 K, with the elastic constants as \
constraint (Table 1 of the publication, fourth neighbour yy taken as -58 \
dyn/cm, printed without sign). The only spectrum that agrees at room \
temperature with both the measured displacement and the evaluated entropy: \
mean squared displacement at 293 K 0.104 Aa^2 (measured 0.100(3) Aa^2, \
Na_sg229.ncmat 0.081 Aa^2) and phonon energies within 0.8% of those the \
entropy of Alcock et al. 1994 implies at 298 K (its uncertainty, 0.3 J/(K \
mol), is 1.2% in energy, Na_sg229.ncmat 6.4% too high). Bragg cross \
sections 26%, 24% and 11% below those of Na_sg229.ncmat at 1, 2 and 4 Aa \
wavelength at 293 K, total cross sections within -1.3 to \
+0.8% below the Bragg cut-off. But too soft at low temperatures, where the \
phonons are stiffer: energies 4.6% too low at 200 K and 8 to 13% from 30 to \
100 K by the entropy, heat capacity 63% too high at 10 K, 27% at 20 K and \
13% at 30 K, Debye temperature at 0 K 126 K, 20% below the 157(2) K adopted \
by Alcock et al. 1994 from calorimetry between 0.15 and 4 K. It \
reproduces the phonons measured at 296 K that it was fitted to (rms 0.086 \
THz, see the dispersion plot), with the printed +58 it would not."

[[datafile]]
file = "Na_sg229_scaled.ncmat"
label = "phonon energies x0.937"
extra = true
reason = "The phonon spectrum of Na_sg229.ncmat (measured at 90 K) with all \
energies scaled by 0.937, to fit the entropy evaluated by Alcock et al. 1994 \
at 298 K (Na_sg229.ncmat 3.2% below it): mean squared displacement at 293 K \
0.092 Aa^2 (Na_sg229.ncmat 0.081 Aa^2, measured 0.100(3) Aa^2), and Bragg \
cross sections 14% and 13% below those of Na_sg229.ncmat at 1 and 2 Aa \
wavelength at 293 K (11% and 5% at 80 K). But too soft below 200 K: phonon \
energies 6.6 to 7.5% too low at 50 to 100 K by the entropy, heat capacity \
41% too high at 10 K. Scaled to the evaluated entropy at each temperature, \
the spectrum of Na_sg229.ncmat suggests Bragg cross sections at 1 Aa \
wavelength 11% above those of this spectrum at 80 K, while Na_sg229.ncmat \
is 16% too high at 298 K. Matching the measured displacement would need \
energies 10% lower. \
The force constants fitted to phonons at 90 K, which reproduce the spectrum \
of Na_sg229.ncmat, fit the phonons measured at 296 K with their frequencies \
scaled by 0.937 (rms 0.073 THz)."

[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0", "temp=77K"]
comment = "Joki et al. 1955 (EXFOR has no sample description or temperature) \
are 7.5% above Na_sg229.ncmat from 0.1 to 10 eV (mean ratio 1.076 at 0.1 to 1 \
eV, scatter 3%) and 9% above it below 0.1 eV. The offset is flat, where the \
phonon spectrum hardly matters (scaled by 0.937, it changes the curve by less \
than 0.6% below the Bragg cut-off at 6.07 Aa, 2.2 meV), so it is probably from \
the sample: K and Rb measured in the same work are 9% above and 13% below. \
Above 1.27 eV the vacuum distilled metal of Hodgson et al. 1952 agrees (mean \
ratio 0.99, scatter 8%)."
xmin = 1e-3
xmax = 12

[[plot.data]]
exfor = "11443002"

[[plot.data]]
exfor = "21281003"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The values adopted by Alcock et al. 1994 from the calorimetry of \
sodium, less the electronic part (below 50 K the samples hold some of the \
close-packed low temperature phase). Na_sg229.ncmat, from phonons at 90 K, is \
within 1.2% from 30 to 50 K (16% above at 10 K). Above 100 K, Cp exceeds the \
harmonic Cv by thermal expansion and anharmonicity (Cv 11.5% below at 298 K), \
so the heat capacity can not test the phonon spectra near room temperature: \
the entropy plot does. The spectrum of the force constants at 296 K is 63% \
above at 10 K and 13% at 30 K: the phonons at low temperatures are stiffer."
xmin = 2
xmax = 300

[[plot.data]]
literature = "alcock1994_na"
gamma = [1.32e-03, 1.40e-03]
gamma_reference = "10.1063/1.555945"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
Na_sg229.ncmat, from phonons measured at 90 K, fits the evaluated entropy \
within 0.7% in phonon energy from 50 to 100 K, but its energies are 2.9% \
too high at 200 K and 6.4% at 298 K: the phonons of sodium soften on \
heating. The uncertainty of the entropy at 298 K, 0.3 J/(K mol), is 1.2% in \
energy. The spectrum scaled by 0.937 fits at 298 K but is too soft below \
200 K (energies 6.6% too low at 100 K). The spectrum of the force constants \
measured at 296 K fits within 0.8% at 298 K, and is too soft below \
(energies 4.6% too low at 200 K, 7.8% at 100 K)."
xmin = 5
xmax = 300

[[plot.data]]
literature = "alcock1994_na_entropy"
gamma = [1.32e-03, 1.40e-03]
gamma_reference = "10.1063/1.555945"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 7.9(2) Aa^2 at 293 K from two X-ray \
studies, a mean squared displacement of 0.100(3) Aa^2. Na_sg229.ncmat gives \
0.081 Aa^2, 19% less, as expected of phonons measured at 90 K (Sears and \
Shelley 1991 found the same with a 90 K spectrum, and name anharmonicity as \
the cause). The spectrum scaled to the evaluated entropy at 298 K gives \
0.092 Aa^2, and Bragg cross sections 14% lower at 1 Aa wavelength: still 8% \
below the measurement. Scaled, matching it needs energies 10% lower. The \
spectrum of the force constants measured at 296 K by Millington and Squires \
1971 gives 0.104 Aa^2 (4% above, 1.7 times the bracket of the two \
studies, which says little about their systematic errors), with about the \
same mean phonon energy as the scaled spectrum (9.93 meV) but more weight at \
low energies, which the displacement weighs by 1/E^2."
xmin = 2
xmax = 371

[[plot.data]]
literature = "butt1988_na"
element = "Na"

[[plot]]
kind = "dispersion"
title = "phonon dispersion at 296 K"
directions = ["Gamma-H", "Gamma-N", "Gamma-P-H", \
"18 deg from [1,0,0] in (001)", "45 deg from [0,0,1] in (1-10)"]
comment = "Phonons measured on single crystals at 296 K by Millington and \
Squires 1971 (neutron time of flight, digitised from their Figs. 2 to 6), \
against the branches of the force constants they fitted to them (Table 1, \
with the elastic constants as constraint, fourth neighbour yy taken as -58 \
dyn/cm): rms deviation 0.086 THz, frequencies 1.8% low on average. With the \
printed +58 the transverse frequencies would be 27 to 65% too high. The \
force constants fitted to the phonons of Woods et al. 1962 at 90 K (extra), \
which reproduce the phonon spectrum of Na_sg229.ncmat, give frequencies 7% \
above those measured at 296 K (best fit with them scaled by 0.938). xi is \
the length of the wave vector in units of 2pi/a, as printed: H at 1 along \
[xi,0,0] and at 1.732 along [xi,xi,xi] (P at 0.866), N at 0.707 along \
[xi,xi,0]. Along the two directions off the axes, 18 deg from [1,0,0] in the \
(001) plane and 45 deg from [0,0,1] in the (1-10) plane, only the two modes \
polarised in that plane are measured and drawn (the third has no cross \
section there)."

[[plot.data]]
literature = "millington1971_na"
note = "digitised"

[[plot.data]]
literature = "millington1971_na_bvk296"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.01 in xi, smooth by construction."
branch_reason = "Branches are named by polarisation, from the eigenvectors: \
on the axes L along the wave vector and T across it (along [xi,xi,0] T1 along \
[0,0,1] and T2 along [1,-1,0]), off the axes the upper (L) and lower (T) of \
the two modes polarised in the plane. The measured T points are matched to \
the nearer T branch."
vdos_of_datafile = "Na_sg229_bvk296.ncmat"

[[plot.data]]
literature = "millington1971_na_bvk90"
extra = true
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.01 in xi, smooth by construction."
branch_reason = "Branches are named by polarisation, from the eigenvectors: \
on the axes L along the wave vector and T across it (along [xi,xi,0] T1 along \
[0,0,1] and T2 along [1,-1,0]), off the axes the upper (L) and lower (T) of \
the two modes polarised in the plane."

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of sodium was found: those in \
the literature are calculated from force constants fitted to phonons \
measured by neutron scattering."
"""

def ref( authors, title, publication, year, doi, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year, 'doi' : doi }
    if url:
        r['url'] = url
    return r

def datalib():
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    compare.export_datafile( produce.fn_bvk )
    compare.export_datafile( produce.fn_scaled )
    mref = ref( [ 'A.J.Millington', 'G.L.Squires' ], 'Measurements of the'
                ' frequencies of the normal modes in sodium', 'Journal of'
                ' Physics F: Metal Physics 1 (1971) 244-258', 1971,
                '10.1088/0305-4608/1/3/306' )
    compare.export_literature(
        'millington1971_na', mref, 'Phonon frequencies of sodium single'
        ' crystals at 296 K, measured by cold neutron time of flight and'
        ' interpolated by the authors onto these directions from about 600'
        ' phonons in the (001) and (1-10) planes, digitised by script from'
        ' Figs. 2 to 6 of the publication (two independent readings, rms'
        ' difference 0.0035 THz). Branch L: filled circles, T: open circles'
        ' (the two T branches are not told apart there). xi is the length of'
        ' the wave vector in units of 2pi/a, as printed. The directions off'
        ' the axes are 18 deg from [1,0,0] in the (001) plane (Fig. 5) and 45'
        ' deg from [0,0,1] in the (1-10) plane (Fig. 6, the caption says 45'
        ' deg to [110], the same direction).', 'dispersion',
        [ { 'temperature_K' : 296.0, 'direction' : fig_dirs[fg][0],
            'branch' : b, 'xi' : x, 'frequency_THz' : y }
          for ( fg, b ), ( x, y ) in millington_figs().items() ] )
    for ident, col, t, what in (
            ( 'millington1971_na_bvk296', 'T296K_constrained', 296.0,
              'fitted to the phonons they measured at 296 K with the elastic'
              ' constants of Daniels 1960 as constraint (fourth neighbour yy'
              ' taken as -58 dyn/cm, printed without sign)' ),
            ( 'millington1971_na_bvk90', 'T90K', 90.0, 'fitted to the'
              ' phonons measured at 90 K by Woods et al. 1962' ) ):
        sh = produce.millington_shells( col )
        series = []
        for fg, ( name, _, xmax, _ ) in fig_dirs.items():
            xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 6 )
            series += [ { 'temperature_K' : t, 'direction' : name,
                          'branch' : b, 'xi' : xi,
                          'energy_meV' : [ float( f'{THZ * v:.4g}' )
                                           for v in e ] }
                        for b, e in branches( sh, fg, xi ).items() ]
        compare.export_literature(
            ident, mref, 'Phonon branches of sodium calculated from the'
            ' Born-von Karman force constants to fifth neighbours of Table 1'
            f' of the publication, {what}, along the directions of the'
            ' measurements at steps of 0.01 in xi (the length of the wave'
            ' vector in units of 2pi/a).', 'dispersion', series,
            calculated = True )
    aref = ref( [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ], 'Thermodynamic'
                ' properties of the group IA elements', 'Journal of Physical'
                ' and Chemical Reference Data 23 (1994) 385', 1994,
                alcock['doi'], alcock['url'] )
    origin = ( ' of crystalline sodium from 5 to 298.15 K, the values'
               ' adopted in Table 3.9 of the publication (a selection of its'
               ' rows) from the calorimetry in the literature,'
               ' including the electronic part (gamma = 1.36(4) mJ/(K^2'
               ' mol), section 3.6 there). Below 50 K the samples contain a'
               ' small part of the close-packed low temperature phase. An'
               ' evaluation, so shown as calculated.' )
    compare.export_literature(
        'alcock1994_na', aref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : alcock_T, 'cp_J_per_K_mol' : alcock_cp } ],
        calculated = True )
    compare.export_literature(
        'alcock1994_na_entropy', aref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : alcock_T, 's_J_per_K_mol' : alcock_S } ],
        calculated = True )
    compare.export_literature(
        'butt1988_na', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of sodium at 293 K, the value recommended in'
        ' Table 1 of the publication from two X-ray diffraction studies'
        ' (Kumar, Valvoda and Viswamitra 1971, Field and Medlin 1974).',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    thermo()
    plot_msd()
    force_constants()
    plot_dispersion( plt )
    tradeoff()
    plot_exfor( plt )
    datalib()
    review.summary( list( files() ), [ el ] )

if __name__ == '__main__':
    main()
