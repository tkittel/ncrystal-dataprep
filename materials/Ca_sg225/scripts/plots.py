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
# VDOS curves (file, proposed from force constants, candidates), the
# dispersion of the force constants against the phonons measured by Stassis
# et al. 1983 (with their elastic limit), heat capacity against NIST-JANAF,
# heat capacity (less Cp - Cv from 298.15K) and entropy against the tables
# of Alcock et al. 1993 (with the phonon energies they imply), msd against
# Peng et al. 1996 and the model of Sears and Shelley 1991, and total cross
# sections (old and new file, and against EXFOR). Also the files for
# ncrystal-datalib: validation plots, the data of Alcock et al. 1993 and
# NIST-JANAF, and the two candidates from force constants.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn_heiroth, fn_stassis

from ncdataprep import bvk, compare, matutils, plots

fn = 'Ca_sg225.ncmat'
el = 'Ca'
janaf_table = 'Ca-002'
ttrans = 716.0
exfor_ak = '30467002'
exfor_rp = '23531002'

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1, Tables 4-9
# and 4-10 (adopted Cp and S of alpha-Ca, J/(K mol), to the transition at
# 716K) and section 4.7 (adopted electronic heat capacity coefficient).
alcock = { 'doi' : '10.1063/1.555935',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555935.pdf',
           'table' : 'Tables 4-9 and 4-10', 'gamma' : 1.99e-3 }
alcock_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
             120, 140, 160, 180, 200, 220, 240, 260, 280, 298.15, 300, 400,
             500, 600, 700, 716 ]
alcock_cp = [ 0.0256, 0.1948, 0.6483, 1.5920, 2.9408, 4.5790, 6.3840,
              8.2314, 9.946, 11.227, 13.560, 15.982, 18.017, 19.327, 20.319,
              21.746, 22.730, 23.448, 23.994, 24.420, 24.761, 25.045, 25.291,
              25.518, 25.719, 25.80, 27.11, 28.73, 30.51, 32.40, 32.71 ]
alcock_S = [ 0.0151, 0.0989, 0.2467, 0.5515, 1.0451, 1.7226, 2.5627,
             3.5360, 4.6099, 5.7262, 7.9786, 10.251, 12.527, 14.729, 16.819,
             20.659, 24.089, 27.174, 29.968, 32.519, 34.863, 37.030, 39.045,
             40.928, 42.536, 42.70, 50.29, 56.51, 61.90, 66.75, 67.48 ]

# L.-M. Peng et al., Acta Cryst. A52 (1996) 456, Table 1: Debye-Waller
# factors B (Aa^2) of fcc Ca, calculated from measured phonons.
peng_T = [ 85, 90, 110, 120, 130, 140, 160, 170, 180, 190, 210, 220, 230,
           240, 260, 270, 280 ]
peng_B = [ 0.5805, 0.6146, 0.7511, 0.8194, 0.8876, 0.9558, 1.0922, 1.1603,
           1.2285, 1.2966, 1.4328, 1.5008, 1.5688, 1.6368, 1.7728, 1.8407,
           1.9086 ]

# B. T. Bernstein and J. F. Smith, Acta Cryst. 12 (1959) 419, Table 1:
# linear thermal expansion of fcc Ca, mean of five reflections measured
# from 26C to 164C (600) and up to 371C (511, 531), 22.3(2)e-6 per C.
bs_alpha = 22.3e-6
bs_tmin, bs_tmax = 298.15, 644.15

# Ranges (K) of the tables of Cv against Cp.
ranges = ( ( 5, 20 ), ( 20, 50 ), ( 50, 100 ), ( 100, 200 ), ( 200, 298.15 ),
           ( 298.15, 500 ), ( 500, 716 ) )

lbl_stassis = compare.proposed( 'force constants of Stassis et al. 1983'
                                ' (295K)' )
lbl_heiroth = compare.candidate( 'force constants of Heiroth et al. 1986'
                                 ' (293K)' )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file, COD 9011033 (Bernstein and Smith 1959, 26C, '
                 'a=5.5884)', new, '-' ),
               ( 'old file, COD 9008464 (Wyckoff 1963, a=5.576)',
                 cif( 'cod_9008464.cif' ), '-' ),
               ( 'COD 9012731 (Schottmiller et al. 1958, 25C, a=5.601)',
                 cif( 'cod_9012731.cif' ), ':' ),
               ( 'mp-45 (DFT, a=5.577)', cif( 'mp-45.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ca (fcc) at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def vdos_curves():
    # VDOS curves compared (label, (E, g)): old, proposed, candidates.
    Em, gm, am = compare.mp_phonon_dos( 45 )
    heiroth = lambda t: bvk.vdos( produce.model( t ), 0.05 ) # noqa: E731
    return ( ( compare.old( 'Stassis et al. 1983, from 7.3meV' ),
               compare.full_vdos( matutils.subdir( 'input' ) / fn ) ),
             ( lbl_stassis,
               compare.full_vdos( matutils.subdir( 'output' ) / fn_stassis ) ),
             ( lbl_heiroth, heiroth( 293 ) ),
             ( compare.candidate( 'force constants of Heiroth et al. 1986 '
                                  '(705K)' ), heiroth( 705 ) ),
             ( compare.candidate( f'Materials Project mp-45 (DFT, a={am:.3f})'
                                  ), ( Em, gm ) ) )

def msd_of( c, T ):
    # msd (Aa^2) of a VDOS curve (E in eV from 0, g normalised) at
    # temperature T: hbar^2/(2M) <coth(E/2kT)/E> (2.0901e-3 Aa^2 eV amu).
    E, g = c[0][1:], c[1][1:]
    f = g / E / np.tanh( E / ( 2 * compare.KB * T ) )
    return 2.0901e-3 / produce.mass * np.trapezoid( np.concatenate(
        ( [ 2 * compare.KB * T * g[0] / E[0]**2 ], f ) ),
        np.concatenate( ( [ 0.0 ], E ) ) )

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (fcc Ca: nu_m 4.71 THz,
    # T_m 226K, f_-2 3.568, f_2 0.539), above T=0.2 T_m.
    y = np.asarray( T ) / 226
    J = 2 * 3.568 * y + 1 / ( 6 * y ) - 0.539 / ( 360 * y**3 )
    return 39.904 * J / ( produce.mass * 4.71 ) / ( 8 * np.pi**2 )

def cp_minus_cv( T ):
    # Cp - Cv = T V beta^2 K (J/(K mol)) with the expansion of Bernstein and
    # Smith 1959 (beta = 3 alpha) and the bulk modulus (c11 + 2 c12)/3 of
    # the elastic constants of Stassis et al. 1983, from 298.15K (the
    # expansion was measured from 299K). 0 below, where the expansion is
    # smaller.
    c11, c12, _ = produce.stassis_elastic()
    T = np.asarray( T, dtype = float )
    d = compare.cp_minus_cv( matutils.subdir( 'results' ) / fn, T,
                             3 * bs_alpha, ( c11 + 2 * c12 ) / 3 )
    return np.where( bs_tmin <= T, d, 0.0 )

def cv_ranges( cs ):
    # Mean Cv/(Cp - gamma T - (Cp - Cv)) - 1 of the curves in the ranges,
    # Cp - Cv from 298.15K.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T - cp_minus_cv( T )
    masks = compare.in_ranges( T, ranges )
    print( 'Cp - Cv at 298.15, 500, 644.15 and 716K:', ' '.join(
        f'{v:.3f}' for v in cp_minus_cv( [ 298.15, 500, bs_tmax, 716 ] ) ),
        'J/(K mol) (from 298.15K, extrapolated above 644K)' )
    for lbl, ( E, g ) in cs:
        r = np.array( [ compare.cv( E, g, t ) for t in T ] ) / cpl - 1
        print( f'{lbl}: mean Cv/(Cp - gamma T - (Cp - Cv)) - 1:', ' '.join(
            f'{lo:g}-{hi:g}K {100 * r[m].mean():+.1f}%'
            for ( lo, hi ), m in zip( ranges, masks, strict = True ) ) )

def elastic( src ):
    # Elastic constants c11, c12, c44 (Pa) of a model at the cell of the
    # data file: rho v^2 of the branches at small q, from the Christoffel
    # matrix (1/2V) sum_n Phi_n (r_n.u)^2.
    rs, phis = bvk.neighbours( produce.shells( src ) )
    r = rs * produce.a / 2 * 1e-10
    vol = ( produce.a * 1e-10 )**3 / 4
    g = lambda u: np.einsum( 'nij,n->ij', phis, ( r @ u )**2 ) / ( 2 * vol ) # noqa: E731
    gx, gd = g( np.array( [ 1.0, 0, 0 ] ) ), g( np.array( [ 1.0, 1, 0 ] )
                                                 / np.sqrt( 2 ) )
    return gx[0, 0], 2 * gd[0, 1] - gx[1, 1], gx[1, 1]

def theta_elastic( c ):
    # Debye temperature at 0K of the sound velocities of elastic constants
    # c (c11, c12, c44 in Pa) at the cell of the data file.
    vol = ( produce.a * 1e-10 )**3 / 4
    v = compare.christoffel( compare.elastic_cubic( *c ), produce.mass
                             * 1.66053906660e-27 / vol,
                             compare.sphere_directions( 20000 ) )
    return compare.debye_from_sound( v.ravel(), 1 / vol )

def elastic_numbers():
    # Elastic constants of the models against those printed by Stassis et
    # al. 1983, the Debye temperatures at 0K of the elastic limit and of the
    # curves (from the E^2 law at their first point, and from Cv/T^3 at 1K),
    # and that of the heat capacity of Alcock et al. 1993 at 5K.
    cp = produce.stassis_elastic()
    print( 'Stassis et al. Table II: c11, c12, c44 ' + ' '.join(
        f'{v / 1e9:.3f}' for v in cp ) + f' GPa, theta(elastic)'
        f' {theta_elastic( cp ):.1f}K' )
    for src in ( 'stassis', 293, 705 ):
        c = elastic( src )
        print( f'{src} at a={produce.a}: c11, c12, c44 ' + ' '.join(
            f'{v / 1e9:.3f}' for v in c ) + ", c' "
            f'{( c[0] - c[1] ) / 2e9:.3f} GPa, theta(elastic)'
            f' {theta_elastic( c ):.1f}K' )
        if src == 'stassis':
            print( '  ratio to Table II ' + ' '.join(
                f'{x / y:.4f}' for x, y in zip( c, cp, strict = True ) ) )
    out = matutils.subdir( 'output' )
    for lbl, f in ( ( fn, matutils.subdir( 'input' ) / fn ),
                    ( fn_stassis, out / fn_stassis ),
                    ( fn_heiroth, out / fn_heiroth ) ):
        info = NC.createInfo( str( f ) )
        e0 = info.dyninfos[0].vdosOrigEgrid()[0]
        print( f'{lbl}: curve from {1e3 * e0:.3f} meV, theta0 from the E^2'
               f' start {compare.theta0_e2( f ):.1f}K, from Cv/T^3 at 1K'
               f' {compare.theta0( *compare.full_vdos( f ) ):.1f}K' )
    c5 = alcock_cp[0] - alcock['gamma'] * alcock_T[0]
    print( 'Alcock et al. at 5K (Cp - gamma T): theta0'
           f' {compare.debye_from_t3( c5 / alcock_T[0]**3 ):.1f}K' )

def dispersion_numbers():
    # Model minus measured frequencies against Table I of Stassis et al.
    # 1983: rms, mean, chi^2 per point with the printed errors, and rms per
    # branch (THz and %).
    data = produce.measured()
    for src in ( 'stassis', 293, 100, 705 ):
        d = produce.dispersion( src )
        a = np.concatenate( [ v[1] for v in d.values() ] )
        rel = np.concatenate( [ v[1] / data[k][1] for k, v in d.items() ] )
        chi = np.concatenate( [ v[1] / v[2] for v in d.values() ] )
        print( f'{src} against Table I: rms {np.sqrt( ( a**2 ).mean() ):.3f}'
               f' THz ({100 * np.sqrt( ( rel**2 ).mean() ):.1f}%), mean'
               f' {100 * rel.mean():+.1f}%, chi^2 per point'
               f' {( chi**2 ).mean():.2f} ({len( a )} points)' )
        for k, ( _, v, dy ) in d.items():
            r = np.sqrt( ( ( v / data[k][1] )**2 ).mean() )
            print( f'  {k[0]} {k[1]}: rms {np.sqrt( ( v**2 ).mean() ):.3f}'
                   f' THz ({100 * r:.1f}%), chi^2 per point'
                   f' {( ( v / dy )**2 ).mean():.1f}' )

def plot_dispersion( plt ):
    # Branches of the force constants of Stassis et al. and of Heiroth et al.
    # (293K) against the phonons of Table I of Stassis et al.
    lbls = [ lbl_stassis, lbl_heiroth ]
    fig, axs = plt.subplots( 1, 4, figsize = ( 8.4, 4.2 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = ( 1.0, 1.0, 0.6, 1.0 ) )
    data = produce.measured()
    for ax, ( name, ( _, _, xmax, _ ) ) in zip( axs,
                                                produce.directions.items(),
                                                strict = True ):
        x = np.linspace( 0, xmax, 201 )
        for ( lbl, src ), st in zip( ( ( lbl_stassis, 'stassis' ),
                                       ( lbl_heiroth, 293 ) ),
                                     compare.styles( lbls ), strict = True ):
            for i, y in enumerate( produce.branches( src, name,
                                                     x ).values() ):
                ax.plot( x, y, label = lbl if i == 0 else None, **st )
        first = True
        for ( n, _ ), ( xm, y, dy ) in data.items():
            if n == name:
                ax.errorbar( xm, y, dy, fmt = 'o', ms = 2.5, color = 'k',
                             mfc = 'none', mew = 0.7, elinewidth = 0.6,
                             label = compare.measured(
                                 'Stassis et al. 1983, 295 K' )
                             if first else None )
                first = False
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 5.5 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        f = np.where( E > 0, g / np.where( E > 0, E, 1 )**2, 0 )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.3f} meV, cut-off '
               f'{1e3 * E[g > 0][-1]:.2f} meV, <(E_m/E)^2> with E_m=4.71 '
               f'THz {np.trapezoid( f, E ) * ( 4.71 * 4.135667696e-3 )**2:.3f}'
               f', msd at 293.15K {msd_of( ( E, g ), 293.15 ):.5f} Aa^2' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )
    print( 'zone boundary (X, L) in THz:' )
    for src in ( 'stassis', *produce.heiroth ):
        print( f'  {src}:', ' '.join(
            f'{v:.3f}' for v in produce.zone_boundary( src ).ravel() ) )

def plot_thermo( plt, cs ):
    # Cv of the curves against Cp-gamma*T of Alcock et al., and the mean
    # shift of the phonon energies implied by the measured entropy. Returns
    # the shifts for the proposed curve.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.4 ), sharex = True,
                             layout = 'constrained' )
    out = []
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        d = compare.softening( E, g, T, alcock_S, alcock['gamma'] )
        out.append( d )
        axs[0].plot( T, cv, label = lbl, **st )
        axs[1].plot( T, cv / cpl - 1, marker = 'o', ms = 2, **st )
        axs[2].plot( T, 100 * d, marker = 'o', ms = 2, **st )
        print( f'{lbl}:' )
        for t, x, y, z in zip( T, cv, cpl, d, strict = True ):
            if t in ( 10, 20, 50, 100, 200, 298.15, 400, 500, 600, 716 ):
                print( f'  T={t:g}K: Cv/(Cp-gamma T)-1 {x / y - 1:+.3f}, '
                       f'energies from entropy {100 * z:+.1f}%' )
    axs[0].plot( T, cpl, 'ko', ms = 3, label = compare.measured(
        'Cp - gamma T, Alcock et al. 1993' ) )
    hot = bs_tmin <= T
    axs[0].plot( T[hot], ( cpl - cp_minus_cv( T ) )[hot], 'ko', ms = 3,
                 mfc = 'none', label = compare.measured(
                     'less Cp - Cv (expansion of Bernstein and Smith 1959)' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1' )
    axs[1].set_ylim( -0.3, 0.3 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, ttrans )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'thermo.svg' )
    return T, out[1]

def plot_msd( plt, cs, Ts, d ):
    # msd of the curves, of the proposed curve with its energies scaled to
    # match the entropy at each temperature, against Peng et al. (from the
    # VDOS of Stassis et al., compiled by Sears and Shelley) and the model
    # of Sears and Shelley.
    T = np.linspace( 5, ttrans, 143 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, c ), st in zip( cs, compare.styles( [ lb for lb, _ in cs ] ),
                               strict = True ):
        ax.plot( T, [ msd_of( c, t ) for t in T ], label = lbl, **st )
        print( f'{lbl}: msd at 85, 280, 293.15, 500, 705K', ' '.join(
            f'{msd_of( c, t ):.5f}' for t in ( 85, 280, 293.15, 500, 705 ) ),
            'Aa^2' )
    est = compare.scaled_msd( matutils.subdir( 'output' ) / fn_stassis, Ts,
                              np.exp( d ) )
    ax.plot( Ts, est, ':', color = 'C3', lw = 1, label = 'PROPOSED, scaled '
             'to the measured entropy at each temperature' )
    ts = np.array( [ 50, 100, 200, 300, 400, 500, 600, 700 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991' )
    pm = np.asarray( peng_B ) / ( 8 * np.pi**2 )
    ax.plot( peng_T, pm, 'o', ms = 3, color = 'k', mfc = 'none',
             label = 'Peng et al. 1996 (B/8pi^2, calculated)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, ttrans )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for t, p in zip( peng_T, pm, strict = True ):
        if t in ( 85, 140, 210, 280 ):
            print( f'msd at {t}K: Peng et al. {p:.5f}, Sears and Shelley '
                   f'{sears_msd( t ):.5f} Aa^2' )
    for t, e in zip( Ts, est, strict = True ):
        if t in ( 298.15, 500, 716 ):
            print( f'msd at {t:g}K: proposed scaled to the entropy '
                   f'{e:.5f} Aa^2' )
    print( 'msd at 705K of the 705K force constants: '
           f'{bvk.msd( produce.model( 705 ), produce.mass, 705 ):.5f} Aa^2' )

def plot_cv():
    # JANAF up to the transition (the table goes on with the metastable
    # alpha phase).
    Tj, dev = compare.plot_cv( ( files()[1], ( 'proposed', matutils.subdir(
        'output' ) / fn_stassis ) ), janaf_table, ttrans,
                               tmax = ttrans )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1:', ' '.join(
            f'{t:g}K {v:+.3f}' for t, v in zip( Tj, x, strict = True ) ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 77, 293.15 and 600K.
    wl = np.linspace( 0.3, 10.0, 2000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K', '600K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, 1.45 * ax.get_ylim()[1] )
        ax.legend( frameon = False, fontsize = 7, ncols = 3,
                   loc = 'upper left' )
    plots.save( fig, 'xs.svg' )

def exfor_ratios( subentry ):
    # {(emin, emax): (mean, std, points)} of the ratio of the measured total
    # cross sections of an EXFOR subentry to those of the data file at
    # 293.15K, in bands of neutron energy (eV) with more than 2 points.
    m = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K' )
    en, x, _ = compare.exfor( subentry )
    r = x / ( m.scatter.xsect( ekin = en ) + m.absorption.xsect( ekin = en ) )
    out = {}
    for lo, hi in ( ( 0, 0.0164 ), ( 0.0164, 0.1 ), ( 0.1, 1.0 ),
                    ( 1.0, 100 ) ):
        sel = ( en >= lo ) & ( en < hi )
        if sel.sum() > 2:
            out[ ( lo, hi ) ] = ( r[sel].mean(), r[sel].std(), sel.sum() )
    return out

def plot_xs_exfor( plt ):
    # Abdel-Kawi et al. 1972 (Ca metal, temperature not given) and
    # Rodriguez Palomino et al. 2019 (Ca from CaCO3 with water).
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    xs = lambda e: m.scatter.xsect( ekin = e ) + m.absorption.xsect( # noqa: E731
        ekin = e )
    Em = np.geomspace( 1e-3, 100, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for i, ( s, lbl ) in enumerate( ( ( exfor_ak, 'Abdel-Kawi et al. 1972' ),
                                      ( exfor_rp, 'Rodriguez Palomino et al.'
                                        ' 2019, from CaCO3' ) ) ):
        en, x, _ = compare.exfor( s )
        axs[0].plot( en, x, 'o', ms = 2, color = f'C{i+1}',
                     label = f'{lbl} (EXFOR {s})' )
        axs[1].plot( en, x / xs( en ), 'o', ms = 2, color = f'C{i+1}' )
        for ( lo, hi ), ( mean, std, n ) in exfor_ratios( s ).items():
            print( f'{lbl}: data/model {lo:g}-{hi:g} eV: mean {mean:.3f}, '
                   f'std {std:.3f} ({n} points)' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = 'new file, '
                 '293.15K' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / new file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x + 0:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def candidates():
    # (label, file) of the data file and of the two candidates in output/.
    out = matutils.subdir( 'output' )
    return ( ( fn, matutils.subdir( 'results' ) / fn ),
             ( 'force constants of Stassis et al. 1983', out / fn_stassis ),
             ( 'force constants of Heiroth et al. 1986 (293 K)',
               out / fn_heiroth ) )

def thermo_numbers():
    # Per data file (as candidates): Cv/(Cp - gamma T) - 1 and the change of
    # the phonon energies implied by the entropy (dlnE, positive where the
    # measured entropy, less the electronic part, is lower), at the
    # temperatures of Alcock et al. 1993.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    sl = np.asarray( alcock_S ) - alcock['gamma'] * T
    return list( alcock_T ), [
        ( compare.cv_file( f, T ) / cpl - 1,
          ( compare.entropy_file( f, T ) - sl ) / ( 3 * compare.R ) )
        for _, f in candidates() ]

def chi2( src ):
    # chi^2 per point of a model against Table I of Stassis et al. 1983,
    # with the printed errors.
    d = produce.dispersion( src ).values()
    return float( np.mean( np.concatenate( [ ( v / dy )**2
                                             for _, v, dy in d ] ) ) )

def msd_at( f, t = 293.0 ):
    return NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd

def validation():
    T, th = thermo_numbers()
    ( c, s ), ( cs, ss ), ( ch, sh ) = th
    dcv = float( cp_minus_cv( 298.15 ) )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * np.asarray( T )
    at = { t : T.index( t ) for t in ( 10, 20, 50, 100, 200, 298.15, 400,
                                       500, 716 ) }
    i100 = at[100]
    # The heat capacity plot ends where Cp - gamma T exceeds the harmonic Cv
    # of the data file by more than the data files differ (above 100 K).
    spread = np.max( [ abs( c - cs ), abs( c - ch ), abs( cs - ch ) ],
                     axis = 0 )
    smax = max( spread[i100:] )
    xmax = next( t for t, x in zip( T, c, strict = True )
                 if t >= 100 and -x > smax )
    m = [ msd_at( f ) for _, f in candidates() ]
    sj = compare.janaf( janaf_table, 298.15, 298.15 )[2][0]
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.1f}%' # noqa: E731
    lx = { k : produce.zone_boundary( k )[0, 2] for k in ( 'stassis', 293 ) }
    reason_stassis = (
        'VDOS calculated from the force constants that Stassis et al. 1983'
        ' fitted to the phonons they measured at 295 K (reproduced within'
        f' {produce.rms( "stassis" ):.2f} THz rms), from which the'
        f' published curve of {fn} was made. It starts at 0, while the curve'
        f' of {fn} starts at 7.3 meV and is extended below as E^2, with more'
        f' low energy modes: mean squared displacement at 293 K {m[1]:.4f}'
        f' Aa^2 ({fn}: {m[0]:.4f} Aa^2, {rel( m[1], m[0] )}). Heat capacity'
        f' {spct( cs[at[10]] )} from the measured one at 10 K'
        f' ({fn}: {spct( c[at[10]] )}). The entropy at 298.15 K implies'
        f' phonon energies {pct( ss[at[298.15]] )} above its own'
        f' ({fn}: {pct( s[at[298.15]] )}).' )
    reason_heiroth = (
        'VDOS calculated from the force constants that Heiroth et al. 1986'
        ' fitted to the phonons they measured on polycrystalline fcc Ca at'
        f' 293 K. Mean squared displacement at 293 K {m[2]:.4f} Aa^2'
        f' ({rel( m[2], m[0] )} from {fn}). The entropy at 298.15 K implies'
        f' phonon energies {pct( sh[at[298.15]] )}'
        f' {"below" if sh[at[298.15]] < 0 else "above"} its own'
        f' ({fn}: {pct( s[at[298.15]] )} above), but its longitudinal phonon'
        f' at the zone boundary X ({lx[293]:.2f} THz) is above that of the'
        f' force constants of Stassis et al. 1983 ({lx["stassis"]:.2f} THz),'
        ' which were fitted to measurements on a single crystal (4.52 THz'
        ' measured). Against the 66 phonons measured there it gives'
        f' {produce.rms( 293 ):.2f} THz rms, those force constants'
        f' {produce.rms( "stassis" ):.2f} THz.' )
    cp_comment = (
        'The values adopted by Alcock et al. 1993 from the calorimetry of'
        ' calcium, less the electronic part gamma T (gamma = 1.99 mJ/(K^2'
        f' mol) from the same review). The harmonic Cv of {fn} is'
        f' {spct( c[at[10]] )}, {spct( c[at[20]] )} and {spct( c[at[50]] )}'
        ' from it at 10, 20 and 50 K, that of the force constants of'
        f' Stassis et al. 1983 {spct( cs[at[10]] )}, {spct( cs[at[20]] )}'
        f' and {spct( cs[at[50]] )}, and of those of Heiroth et al. 1986'
        f' {spct( ch[at[10]] )}, {spct( ch[at[20]] )} and'
        f' {spct( ch[at[50]] )}: all from phonons measured at room'
        ' temperature, they give too much heat capacity at low'
        ' temperatures. From 100 K the three differ by at most'
        f' {pct( smax )}, and from {xmax:g} K Cp exceeds the'
        f' harmonic Cv by more than that ({pct( c[T.index( xmax )] )} at'
        f' {xmax:g} K, {pct( c[at[298.15]] )} at 298.15 K, by thermal'
        ' expansion and anharmonicity), so the plot ends there. At 298.15 K'
        f' Cp - Cv = T V beta^2 K is {dcv:.2f} J/(K mol) (expansion of'
        ' Bernstein and Smith 1959, bulk modulus of the elastic constants'
        f' of Stassis et al. 1983), {pct( dcv / cpl[at[298.15]] )} of Cp -'
        ' gamma T. NIST-JANAF table Ca-002 is shown on request.' )
    s_comment = (
        'The values adopted by Alcock et al. 1993, less the electronic part.'
        ' The entropy implies phonon energies'
        f' {spct( s[at[100]] )}, {spct( s[at[298.15]] )},'
        f' {spct( s[at[500]] )} and {spct( s[at[716]] )} from those of {fn}'
        ' at 100, 298.15, 500 and 716 K (where alpha-Ca turns into bcc'
        ' beta-Ca): the phonons soften on heating. The force constants'
        f' of Stassis et al. 1983 give {spct( ss[at[100]] )},'
        f' {spct( ss[at[298.15]] )}, {spct( ss[at[500]] )} and'
        f' {spct( ss[at[716]] )}, those of Heiroth et al. 1986'
        f' {spct( sh[at[100]] )}, {spct( sh[at[298.15]] )},'
        f' {spct( sh[at[500]] )} and {spct( sh[at[716]] )}. The uncertainty'
        ' of the adopted entropy at 298.15 K, 0.3 J/(K mol), is 1.2% in'
        ' phonon energy. NIST-JANAF table Ca-002, shown on request, has an'
        f' entropy {pct( sj / alcock_S[at[298.15]] - 1 )} lower at 298.15 K'
        f' ({sj:.2f} against {alcock_S[at[298.15]]:.2f} J/(K mol)).' )
    r_ak, r_rp = exfor_ratios( exfor_ak ), exfor_ratios( exfor_rp )
    xs_comment = (
        'Abdel-Kawi et al. 1972 measured Ca metal of unknown purity and'
        ' temperature. Their Bragg edges are at the energies of'
        f' {fn}, but their values are above it by a factor'
        f' {r_ak[ ( 0, 0.0164 ) ][0]:.2f} below 16.4 meV (with large'
        f' scatter), {r_ak[ ( 0.0164, 0.1 ) ][0]:.2f} from 16.4 to 100 meV'
        f' and {r_ak[ ( 0.1, 1.0 ) ][0]:.2f} from 0.1 to 1 eV: an excess'
        ' that hydrogen in the sample would explain. The data of Rodriguez'
        ' Palomino et al. 2019, derived from measurements on CaCO3 with'
        f' water, are {r_rp[ ( 0.1, 1.0 ) ][0]:.2f} times {fn} from 0.1 to'
        ' 1 eV. Their scattering length of Ca (5.83 fm) disagrees with all'
        ' direct measurements (4.6 to 4.9 fm).' )
    disp_comment = (
        'Measured by Stassis et al. 1983 on a single crystal at room'
        ' temperature (295 K), triple axis, against the branches of the'
        ' eight-neighbour force constants they fitted to these data'
        f' ({produce.rms( "stassis" ):.2f} THz rms, chi^2 per point'
        f' {chi2( "stassis" ):.1f} with the printed errors): the source of'
        f' the curve of {fn} (through a figure of the publication) and of'
        f' {fn_stassis}. The three-neighbour force'
        ' constants fitted by Heiroth et al. 1986 to spectra of a'
        ' polycrystal at 293 K (on request) give'
        f' {produce.rms( 293 ):.2f} THz rms (chi^2 per point'
        f' {chi2( 293 ):.1f}), with the longitudinal phonon at X'
        f' {lx[293]:.2f} THz against 4.52 THz measured.' )
    line_reason = ( 'Each branch is computed from the force constants at'
                    ' steps of 0.01 in xi, smooth by construction.' )
    branch_reason = (
        'Branches are labelled by their polarisation where symmetry fixes'
        ' it (checked as eigenvectors of the dynamical matrix): L along the'
        ' wave vector, T across it (two equal branches along Gamma-X and'
        ' Gamma-L), T1 along [1,-1,0] and T2 along [0,0,1] for Gamma-K-X.'
        ' Along X-W-X [0,xi,1] the branch polarised along [1,0,0] is T100,'
        ' and the other two mix [0,1,0] and [0,0,1]: Lambda the lower and'
        ' Pi the upper, the labels of Stassis et al. matched by the'
        ' energies.' )
    gamma = ( 'gamma = [1.99e-3, 1.99e-3]\n'
              f'gamma_reference = "{alcock["doi"]}"' )
    return f'''\
# Validation of {fn} against measured total cross sections and the
# evaluated heat capacities and entropies of Alcock et al. 1993 and
# NIST-JANAF.

[[datafile]]
file = "{fn_stassis}"
label = "force constants of Stassis et al. 1983"
reason = {q( reason_stassis )}
extra = true

[[datafile]]
file = "{fn_heiroth}"
label = "force constants of Heiroth et al. 1986"
reason = {q( reason_heiroth )}
extra = true

[[plot]]
kind = "total_xs"
title = "total cross sections"
cfg = [""]
comment = {q( xs_comment )}

[[plot.data]]
exfor = "{exfor_ak}"

[[plot.data]]
exfor = "{exfor_rp}"
note = "derived from CaCO3"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = {xmax:g}

[[plot.data]]
literature = "alcock1993_ca"
{gamma}

[[plot.data]]
literature = "janaf_ca002_ca"
extra = true
{gamma}

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = {ttrans:g}

[[plot.data]]
literature = "alcock1993_ca_entropy"
{gamma}

[[plot.data]]
literature = "janaf_ca002_ca_entropy"
extra = true
{gamma}

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of fcc Ca was found: the'
                     ' published spectra are calculated from force'
                     ' constants fitted to phonons measured by neutron'
                     ' scattering (see the phonon dispersion).' )}

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L", "X-W-X"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "stassis1983_ca"

[[plot.data]]
literature = "stassis1983_ca_fc"
line = true
line_reason = {q( line_reason )}
branch_reason = {q( branch_reason )}
vdos_of_datafile = "{fn_stassis}"

[[plot.data]]
literature = "heiroth1986_ca_293k"
line = true
line_reason = {q( line_reason )}
branch_reason = "As for the force constants of Stassis et al. 1983."
vdos_of_datafile = "{fn_heiroth}"
extra = true
'''

def ref( authors, title, publication, year, doi, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year, 'doi' : doi }
    if url:
        r['url'] = url
    return r

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of Alcock et
    # al. 1993 and of NIST-JANAF, and the data files of the candidates from
    # force constants.
    compare.export_validation( fn, validation() )
    for f in ( fn_stassis, fn_heiroth ):
        compare.export_datafile( f )
    export_dispersion()
    aref = ref( [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ], 'Thermodynamic'
                ' properties of the group IIA elements', 'Journal of Physical'
                ' and Chemical Reference Data 22 (1993) 1', 1993,
                alcock['doi'], alcock['url'] )
    origin = ( ' of crystalline alpha-Ca (fcc) from 5 to 716 K (the'
               ' transition to beta-Ca), the values adopted in'
               f' {alcock["table"]} of the publication from calorimetric'
               ' measurements, including the electronic part (gamma = 1.99'
               ' mJ/(K^2 mol), section 4.7 there). An evaluation, so shown as'
               ' calculated.' )
    compare.export_literature(
        'alcock1993_ca', aref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : alcock_T, 'cp_J_per_K_mol' : alcock_cp } ],
        calculated = True )
    compare.export_literature(
        'alcock1993_ca_entropy', aref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : alcock_T, 's_J_per_K_mol' : alcock_S } ],
        calculated = True )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Ca-002 (calcium, alpha)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmax = ttrans )
    origin = ( ' of crystalline alpha-Ca (fcc) from 100 to 716 K (the'
               ' transition to beta-Ca), from table Ca-002 of NIST-JANAF,'
               ' including the electronic part. An evaluation, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_ca002_ca', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_ca002_ca_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

# Names of the directions of Table I of Stassis et al. 1983 on the path.
path = { '[00xi]' : 'Gamma-X', '[xixi0]' : 'Gamma-K-X', '[xixixi]' : 'Gamma-L',
         '[0xi1]' : 'X-W-X' }

def export_dispersion():
    # Phonons of Table I of Stassis et al. 1983, and the branches of their
    # force constants and of those of Heiroth et al. 1986 at 293K.
    sref = ref( [ 'C.Stassis', 'J.Zaretsky', 'D.K.Misemer', 'H.L.Skriver',
                  'B.N.Harmon', 'R.M.Nicklow' ], 'Lattice dynamics of fcc'
                ' Ca', 'Physical Review B 27 (1983) 3303-3307', 1983,
                '10.1103/PhysRevB.27.3303' )
    href = ref( [ 'M.Heiroth', 'U.Buchenau', 'H.R.Schober', 'J.Evers' ],
                'Lattice dynamics of fcc and bcc calcium', 'Physical Review'
                ' B 34 (1986) 6681', 1986, '10.1103/PhysRevB.34.6681' )
    compare.export_literature(
        'stassis1983_ca', sref, 'Phonon frequencies of fcc Ca measured by'
        ' inelastic neutron scattering (triple axis) on a single crystal at'
        ' room temperature (295 K in the figures), Table I of the'
        ' publication, with the errors printed, along [0,0,xi], [xi,xi,0],'
        ' [xi,xi,xi] and [0,xi,1] (Gamma-X, Gamma-K-X, Gamma-L and X-W-X),'
        ' xi in units of 2 pi/a.', 'dispersion',
        [ { 'temperature_K' : 295.0, 'direction' : path[n], 'branch' : b,
            'xi' : x.tolist(), 'frequency_THz' : y.tolist(),
            'frequency_err_THz' : dy.tolist() }
          for ( n, b ), ( x, y, dy ) in produce.measured().items() ] )
    for ident, src, r, t, what in (
            ( 'stassis1983_ca_fc', 'stassis', sref, 295.0, 'of the'
              ' eight-neighbour Born-von Karman model (Table II of the'
              ' publication) fitted to the phonons measured at 295 K' ),
            ( 'heiroth1986_ca_293k', 293, href, 293.0, 'of the'
              ' three-neighbour Born-von Karman model (Table II of the'
              ' publication) fitted to spectra of polycrystalline fcc Ca'
              ' measured at 293 K' ) ):
        series = []
        for name, ( _, _, xmax, _ ) in produce.directions.items():
            x = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100, 2 )
            series += [ { 'temperature_K' : t, 'direction' : path[name],
                          'branch' : lbl, 'xi' : [ float( v ) for v in x ],
                          'frequency_THz' : [ float( f'{v:.4g}' )
                                              for v in y ] }
                        for lbl, y in produce.branches( src, name,
                                                        x ).items() ]
        compare.export_literature(
            ident, r, 'Phonon branches of fcc Ca calculated from the force'
            f' constants {what}, along [0,0,xi], [xi,xi,0], [xi,xi,xi] and'
            ' [0,xi,1], at steps of 0.01 in xi.', 'dispersion', series,
            calculated = True )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K '
                   f'{a.msd:.5f} Aa^2, Debye temperature '
                   f'{a.debyeTemperature:.1f}K' )
    for lbl, f in files():
        hkl = next( NC.createInfo( str( f ) ).hklObjects() )
        print( f'{lbl}: first Bragg edge ({hkl.h[0]}{hkl.k[0]}{hkl.l[0]}) at '
               f'{2 * hkl.d:.4f} Aa' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    cs = vdos_curves()
    plot_vdos( plt, cs )
    plot_dispersion( plt )
    dispersion_numbers()
    elastic_numbers()
    Ts, d = plot_thermo( plt, cs )
    cv_ranges( cs )
    plot_msd( plt, cs, Ts, d )
    plot_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
