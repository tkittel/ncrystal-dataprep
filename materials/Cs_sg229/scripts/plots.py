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
# VDOS curves of the candidates, their heat capacity and entropy against the
# tables of Alcock et al. 1994 (with the phonon softening the entropy
# implies), their msd and moments against the model of Sears and Shelley
# 1991 (from the phonons measured by Nuecker and Buchenau 1985), heat
# capacity against NIST-JANAF, phonon branches of the candidates, and total
# cross sections (against EXFOR). Also the files for ncrystal-datalib:
# validation plots, data from publications and the data files of the other
# candidates.

import candidates
import NCrystal as NC
import numpy as np
import produce
from measured import (
    alcock,
    alcock_cp,
    alcock_entropy,
    alcock_T,
    peng_B,
    peng_T,
    sears,
)

from ncdataprep import bvk, compare, matutils, plots

fn = produce.fn
el = 'Cs'
mass = candidates.MASS
janaf_table = 'Cs-002'
tmelt = 301.6
exfor_sets = { '12004002' : 'Hickman 1965', '12087002' : 'Brazos 1966' }
THZ = candidates.THZ

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley, eqs. 14 and 15.
    y = np.asarray( T, dtype = float ) / sears['T_m']
    J = np.where( y < 0.2, sears['f_m1'] + np.pi**2 / 3 * sears['alpha']
                  * y**2, 2 * sears['f_m2'] * y + 1 / ( 6 * y )
                  - sears['f_2'] / ( 360 * y**3 ) )
    return 39.904 * J / ( mass * sears['nu_m'] ) / ( 8 * np.pi**2 )

def sears_moments():
    # The moments of Sears and Shelley as in candidates.stats (meV).
    em = sears['nu_m'] * THZ
    return { 'emax' : em, 'inv1' : sears['f_m1'] / em,
             'inv2' : sears['f_m2'] / em**2, 'sq' : sears['f_2'] * em**2,
             'alpha' : sears['alpha'] }

def low_alpha( Ew ):
    # alpha of f(x) = alpha x^2 at low x (x = E/Emax) of mesh energies: from
    # the number of modes below 0.15 Emax (N = alpha x^3 / 3).
    E, w = Ew
    em = E.max()
    x = 0.15
    n = ( np.repeat( w[:, None], 3, 1 )[x * em > E] ).sum() / 3
    return 3 * n / x**3

def debye0( alpha, emax ):
    # Debye temperature (K) of the T^3 limit of the heat capacity, from
    # f(x) = alpha x^2 (x = E/emax, emax in meV): g(E) = 3 E^2 / E_D^3.
    return emax * ( 3 / alpha )**( 1 / 3 ) / 8.617333262e-2

def files():
    return [ ( produce.CANDS[k][0], produce.path( k ) )
             for k in produce.CANDS ]

def labels():
    # Labels of the candidates in plots: the proposed one first.
    out = {}
    for k, ( lbl, *_ ) in produce.CANDS.items():
        out[k] = ( compare.proposed( lbl ) if k == produce.PROPOSED
                   else compare.candidate( lbl ) )
    return out

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'Cs_sg229.ncmat, COD 9011011 (Barrett 1956, 78K, a=6.067)',
                 new, '-' ),
               ( 'COD 9011010 (Barrett 1956, 5K, a=6.045)',
                 cif( 'cod_9011010.cif' ), ':' ),
               ( 'mp-1 (Materials Project, PBE, a=6.257)',
                 cif( 'mp-1.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 9.5, 3601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Cs at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def curves():
    # VDOS curves of the candidates as in their data files (label, (E, g)).
    lb = labels()
    return [ ( lb[k], compare.full_vdos( produce.path( k ) ) )
             for k in produce.CANDS ]

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
    em = sears['nu_m'] * THZ
    ax.axvline( em, color = 'k', lw = 0.6, ls = ':', label = 'largest phonon'
                ' energy, Nuecker and Buchenau 1985 (Sears and Shelley 1991)' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def moments():
    # Printed: the numbers of each candidate (also those not stable at some
    # cell) against the moments of Sears and Shelley.
    sm = sears_moments()
    print( 'Sears and Shelley (Nuecker and Buchenau 1985): Emax'
           f' {sm["emax"]:.3f} meV, <1/E> {sm["inv1"]:.4f}, <1/E^2>'
           f' {sm["inv2"]:.4f}, <E^2> {sm["sq"]:.3f}, alpha {sm["alpha"]:.3f},'
           f' msd at 293.15K {float( sears_msd( 293.15 ) ):.4f} Aa^2, Debye'
           f' temperature at 0K {debye0( sm["alpha"], sm["emax"] ):.1f}K' )
    rows = [ ( m, a ) for m in ( 'dfpt', 'sevennet-omat', 'mace-mpa-0',
                                 'mace-omat-0' )
             for a in candidates.CELLS ] + [ ( 'mp', 0.0 ) ]
    for src, a in rows:
        Ew = candidates.mesh_energies( src, a )
        s = candidates.stats( Ew )
        if s['imaginary_fraction'] > 0:
            print( f'{src} a={a}: {100 * s["imaginary_fraction"]:.1f}% of'
                   ' the modes imaginary' )
            continue
        r = { q : s[q] / sm[q] - 1 for q in ( 'emax', 'inv1', 'inv2', 'sq' ) }
        print( f'{src} a={a}: Emax {s["emax"]:.3f} ({r["emax"]:+.1%}),'
               f' <1/E> {s["inv1"]:.4f} ({r["inv1"]:+.1%}), <1/E^2>'
               f' {s["inv2"]:.4f} ({r["inv2"]:+.1%}), <E^2> {s["sq"]:.3f}'
               f' ({r["sq"]:+.1%}), alpha {low_alpha( Ew ):.3f}, mean'
               f' {s["mean"]:.3f} meV, exp<lnE> {np.exp( s["mean_ln"] ):.3f}'
               f' meV, msd at 293.15K {s["msd"]:.4f} Aa^2, Debye temperature at'
               f' 0K {debye0( low_alpha( Ew ), s["emax"] ):.1f}K' )

def entropy_energy( T, S ):
    # Geometric mean phonon energy (meV) implied by the entropy S (J/(K mol),
    # electronic part removed) at high temperature, where S = 3R (1 +
    # ln(kT/E)) + R/24 <E^2>/(kT)^2 + ...: printed for the README.
    R = 8.314462618
    kT = 8.617333262e-2 * T
    return kT * np.exp( 1 - S / ( 3 * R ) )

def plot_thermo( plt, cs ):
    # Cv of the curves against Cp-gamma*T of Alcock et al., and the mean
    # shift of the phonon energies implied by the evaluated entropy.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    Ts, Ss = alcock_entropy()
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        d = compare.softening( E, g, Ts, Ss, alcock['gamma'] )
        axs[0].plot( T, cv, label = lbl, **st )
        axs[1].plot( T, cv / cpl - 1, marker = 'o', ms = 2, **st )
        axs[2].plot( Ts, 100 * d, marker = 'o', ms = 2, **st )
        print( f'{lbl}:' )
        for t, a, b in zip( T, cv, cpl, strict = True ):
            if t in ( 5, 10, 20, 30, 40, 50, 100, 150, 200, 250, 298.15 ):
                es = ( f', energies from entropy'
                       f' {100 * d[list( Ts ).index( t )]:+.1f}%'
                       if t in Ts else '' )
                print( f'  T={t:g}K: Cv/(Cp-gamma T)-1 {a / b - 1:+.3f}{es}' )
    axs[0].plot( T, cpl, 'ko', ms = 3, label = compare.measured(
        'Cp - gamma T, Alcock et al. 1994' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1' )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 300 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'thermo.svg' )
    sl = Ss - alcock['gamma'] * Ts
    for t in ( 100, 200, 298.15 ):
        print( f'entropy at {t}K: geometric mean phonon energy'
               f' {entropy_energy( t, np.interp( t, Ts, sl ) ):.3f} meV' )

def msd_of( c, T ):
    # msd (Aa^2) of a VDOS curve (E in eV from 0, g normalised) at
    # temperature T: hbar^2/(2M) <coth(E/2kT)/E> (2.0901e-3 Aa^2 eV amu).
    E, g = c[0][1:], c[1][1:]
    f = g / E / np.tanh( E / ( 2 * compare.KB * T ) )
    return 2.0901e-3 / mass * np.trapezoid( np.concatenate(
        ( [ 2 * compare.KB * T * g[0] / E[0]**2 ], f ) ),
        np.concatenate( ( [ 0.0 ], E ) ) )

def plot_msd( plt, cs ):
    T = np.linspace( 5, 300, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, c ), st in zip( cs, compare.styles( [ lb for lb, _ in cs ] ),
                               strict = True ):
        ax.plot( T, [ msd_of( c, t ) for t in T ], label = lbl, **st )
        print( f'{lbl}: msd at 20, 78, 150, 293.15K', ' '.join(
            f'{msd_of( c, t ):.4f}' for t in ( 20, 78, 150, 293.15 ) ) )
    ts = np.array( [ 10, 25, 50 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'k', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (phonons of Nuecker'
             ' and Buchenau 1985)' )
    ax.plot( peng_T, np.array( peng_B ) / ( 8 * np.pi**2 ), 'o', ms = 4,
             color = 'k', mfc = 'none', label = 'Peng et al. 1996 (phonons'
             ' of Nuecker and Buchenau 1985)' )
    print( 'Sears and Shelley: msd at 20, 78, 150, 293K', ' '.join(
        f'{float( sears_msd( t ) ):.4f}' for t in ( 20, 78, 150, 293 ) ) )
    print( 'Peng et al.: msd at 77, 150, 293K', ' '.join(
        f'{b / ( 8 * np.pi**2 ):.4f}' for t, b in zip( peng_T, peng_B,
                                                        strict = True )
        if t in ( 77, 150, 293 ) ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 300 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

# Directions for the branches, as in materials/Rb_sg229 (start and step in
# units of 2pi/a, largest zeta, polarisations fixed by symmetry).
directions = {
    'Gamma-H' : ( ( 0, 0, 0 ), ( 0, 0, 1 ), 1.0,
                  ( ( 'L', ( 0, 0, 1 ) ), ( 'T', ( 1, 0, 0 ) ) ) ),
    'Gamma-N' : ( ( 0, 0, 0 ), ( 1, 1, 0 ), 0.5,
                  ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                    ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-P-H' : ( ( 0, 0, 0 ), ( 1, 1, 1 ), 1.0,
                    ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ) }

def branches( key, name, xi ):
    # Energies (meV) of the branches of a candidate along a direction:
    # {label: array}, from the mesh-free force constants (energies at q
    # sorted, matched to the polarisations by their order along each line:
    # T below L, T1 below T2 along [xi,xi,0] for these force constants,
    # checked at the zone boundary).
    _, src, c, _ = produce.CANDS[key]
    q0, v, _, pol = directions[name]
    qc = np.asarray( q0, dtype = float ) + np.outer( xi, v )
    B = 2 * np.linalg.inv( bvk.PRIMITIVE['bcc'] ).T
    F = qc @ np.linalg.inv( B )
    E = candidates.energies( src, c, F ) * ( produce.scale_298K()
                                             if key == '298K' else 1.0 )
    if len( pol ) == 2:
        return { 'T' : E[:, 0], 'L' : E[:, 2] }
    return { 'T1' : E[:, 0], 'T2' : E[:, 1], 'L' : E[:, 2] }

def plot_dispersion( plt ):
    names = list( directions )
    fig, axs = plt.subplots( 1, len( names ), figsize = ( 8.0, 3.8 ),
                             sharey = True, layout = 'constrained',
                             width_ratios = [ directions[n][2] for n in
                                              names ] )
    lb = labels()
    sts = compare.styles( list( lb.values() ) )
    for ax, name in zip( axs, names, strict = True ):
        xmax = directions[name][2]
        xi = np.linspace( 0.005, xmax, 200 )
        for ( k, lbl ), st in zip( lb.items(), sts, strict = True ):
            for i, y in enumerate( branches( k, name, xi ).values() ):
                ax.plot( xi, y / THZ, label = lbl if i == 0 else None,
                         **{ **st, 'lw' : min( st.get( 'lw', 1 ), 1.2 ) } )
        ax.axhline( sears['nu_m'], color = 'k', lw = 0.6, ls = ':' )
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'zeta' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, None )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for k in lb:
        H = branches( k, 'Gamma-H', np.array( [ 1.0 ] ) )
        N = branches( k, 'Gamma-N', np.array( [ 0.5 ] ) )
        print( f'{k}: H {H["L"][0] / THZ:.3f} THz, N', ' '.join(
            f'{N[b][0] / THZ:.3f}' for b in ( 'T1', 'T2', 'L' ) ), 'THz' )

def tradeoff():
    # Printed: msd, and Bragg cross sections at 1 and 2Aa, of each candidate
    # against the proposed curve with its energies scaled to the entropy of
    # Alcock et al. at each temperature (an estimate of the phonons at that
    # temperature), and against the msd of Peng et al. 1996.
    f = produce.path( produce.PROPOSED )
    prop = compare.full_vdos( f )
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    ( e0, e1 ), dens = di.vdosOrigEgrid(), list( di.vdosOrigDensity() )
    wl = np.array( [ 1.0, 2.0 ] )
    Ts, Ss = alcock_entropy()
    def scaled( s, t ):
        c = produce.composer( produce.PROPOSED )
        c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), dens )
        return NC.directMultiCreate( c.create_ncmat(),
                                     f'temp={t}K;comp=bragg' )
    for t in ( 20, 80, 150, 200, 240, 298.15 ):
        S = np.interp( t, Ts, Ss )
        se = float( np.exp( compare.softening( *prop, [ t ], [ S ],
                                               alcock['gamma'] )[0] ) )
        ref = scaled( se, t )
        rx = ref.scatter.xsect( wl = wl )
        out = [ f'T={t:g}K: energies from entropy x{se:.3f}, msd'
                f' {ref.info.atominfos[0].msd:.4f}' ]
        if t > 70:
            b = np.interp( t, peng_T, peng_B )
            out.append( f'Peng et al. {b / ( 8 * np.pi**2 ):.4f}' )
        for k in produce.CANDS:
            m = NC.load( f'{produce.path( k )};temp={t}K;comp=bragg' )
            out.append( f'{k} {m.info.atominfos[0].msd:.4f} ' + ' '.join(
                f'{100 * ( x / y - 1 ):+.1f}%' for x, y in zip(
                    m.scatter.xsect( wl = wl ), rx, strict = True ) ) )
        print( '; '.join( out ) )

def plot_cv():
    _, dev = compare.plot_cv( files(), janaf_table, tmelt )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 250, 298.15K:',
               ' '.join( f'{v:+.3f}' for v in x[:4] ) )

def plot_xs( plt ):
    # Total cross sections of the proposed file and of the unscaled DFPT, at
    # 293.15 and 20 K, with and without Bragg scattering.
    wl = np.linspace( 0.3, 12.0, 2400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '20K' ) ):
        for k, ls in ( ( produce.PROPOSED, '-' ), ( 'dfpt', '--' ) ):
            f = produce.path( k )
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{f.name}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def plot_xs_exfor( plt ):
    # Hickman 1965 and Brazos 1966 (no sample details or temperature in
    # EXFOR) against the proposed file at 293.15K.
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    tot = lambda e: m.scatter.xsect( ekin = e ) + m.absorption.xsect( # noqa: E731
        ekin = e )
    Em = np.geomspace( 0.005, 6, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, tot( Em ), lw = 1, color = 'k', label = f'{fn}, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets.items() ):
        E, xs, _ = compare.exfor( s )
        r = xs / tot( E )
        axs[0].plot( E, xs, 'os'[i], ms = 2.5, color = f'C{i + 1}',
                     label = f'{lbl} (EXFOR {s})' )
        axs[1].plot( E, r, 'os'[i], ms = 2.5, color = f'C{i + 1}' )
        for lo, hi in ( ( 0, 0.1 ), ( 0.1, 0.85 ), ( 0.85, 3 ), ( 3, 10 ) ):
            sel = ( lo <= E ) & ( hi > E )
            if sel.any():
                print( f'{lbl}: data/file from {lo} to {hi} eV: mean'
                       f' {r[sel].mean():.3f}, std {r[sel].std():.3f}'
                       f' ({sel.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    for e in ( 0.0253, 1.0 ):
        print( f'file at {e} eV: scattering {m.scatter.xsect( ekin = e ):.3f}'
               f' b, absorption {m.absorption.xsect( ekin = e ):.3f} b' )

def summary():
    f = matutils.subdir( 'results' ) / fn
    for t in ( 293.15, 78, 20 ):
        info = NC.createInfo( f'{f};temp={t}K' )
        a = info.atominfos[0]
        print( f'{fn}: density {info.density:.4f} g/cm3, msd at {t}K '
               f'{a.msd:.5f} Aa^2, Debye temperature '
               f'{a.debyeTemperature:.1f}K' )

validation = """
# Validation of Cs_sg229.ncmat against measured total cross sections,
# evaluated heat capacities and entropies, and displacements calculated
# from measured phonons.

DATAFILES
[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0", "temp=20K"]
comment = "XS_COMMENT"
xmin = 1e-3
xmax = 5

[[plot.data]]
exfor = "12004002"

[[plot.data]]
exfor = "12087002"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "CP_COMMENT"
xmin = 2
xmax = 300

[[plot.data]]
literature = "alcock1994_cs"
gamma = [3.50e-03, 3.70e-03]
gamma_reference = "10.1063/1.555945"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "S_COMMENT"
xmin = 5
xmax = 300

[[plot.data]]
literature = "alcock1994_cs_entropy"
gamma = [3.50e-03, 3.70e-03]
gamma_reference = "10.1063/1.555945"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "MSD_COMMENT"
xmin = 2
xmax = 300

[[plot.data]]
literature = "peng1996_cs"
element = "Cs"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "VDOS_REASON"
"""

# Comments of the validation plots, and the candidates shown there (numbers
# from the output of this script). Only the unscaled DFPT is shown by
# default, the others on request.
datafiles = {
    'dfpt' : ( 'DFPT unscaled', 'The own DFPT phonons (PBE) at a=6.160 \
Aa, where PBE gives zero pressure, without the scaling of Cs_sg229.ncmat: \
heat capacity within 3.6% of the measured one from 5 to 100 K, phonon \
energies within 1.2% of those the entropy implies up to 100 K, and largest \
phonon energy 4.44 meV (4.51 meV from Nuecker and Buchenau 1985). But 9.9% \
too stiff at 298 K by the entropy, and msd 16 to 19% below that calculated \
from the measured phonons (Peng et al. 1996) from 77 to 295 K. Bragg cross \
sections at 1 Aa wavelength 15%, 23% and 26% above Cs_sg229.ncmat at 20, \
80 and 293 K.' ),
    'dfpt_5K' : ( 'DFPT at the cell at 5K', 'The same calculation at the \
measured cell at 5 K (a=6.045 Aa), where PBE gives 0.11 GPa: phonon \
energies 4% above those the entropy implies at 20 K and 17% at 298 K, msd \
at 293 K 0.163 Aa^2.' ),
    'sevennet' : ( 'SevenNet-omat', 'Harmonic phonons of the \
machine-learned potential SevenNet-omat (7net-mf-ompa) at a=6.160 Aa: \
phonon energies 10% above those the entropy implies at 20 K and 24% at 298 \
K, largest phonon energy 4.89 meV, msd at 293 K 0.152 Aa^2.' ),
    'mace' : ( 'MACE-MPA-0', 'Harmonic phonons of the machine-learned \
potential MACE-MPA-0 at a=6.045 Aa (it has imaginary modes at 6.160 Aa): \
phonon energies 6.5% above those the entropy implies at 20 K and 20% at \
298 K, but more soft modes, so its msd is close to Peng et al. 1996 (0.200 \
Aa^2 at 293 K, 10% below). Largest phonon energy 4.94 meV, 10% above that \
of Nuecker and Buchenau 1985.' ) }
comments = {
    'XS_COMMENT' : 'Absorption (29.0 b at 25.3 meV, 1/v) is 88% of the \
total at thermal energies, so the phonon spectra change the total by less \
than 0.1% above 1 meV. Hickman 1965 is 2.6% above Cs_sg229.ncmat up to \
0.73 eV (scatter 4.5%, 55 points), Brazos 1966 2% below from 28 to 90 meV \
and 0.2% and 7% above at 0.16 and 0.3 eV (EXFOR gives neither sample nor \
temperature). From 0.9 eV Hickman is 12 to 30% above the file and 2.4 \
times at 4.4 eV: the tail of the resonance of Cs-133 at 5.9 eV, which the \
1/v absorption of NCrystal leaves \
out. The last Bragg edge (8.58 Aa, 1.1 meV) is below the energies \
measured.',
    'CP_COMMENT' : 'The values adopted by Alcock et al. 1994 from the \
calorimetry of caesium, less the electronic part. Cs_sg229.ncmat, scaled \
to the entropy at 298 K, is 23% above at 5 K, 16% at 10 K and 5% at 20 K, \
within 3% from 30 to 100 K. The unscaled DFPT curve is within 3.6% from 5 \
to 100 K. Above 100 K Cp exceeds the harmonic Cv by thermal expansion and \
anharmonicity \
(20% at 298 K for all spectra, Cs melts at 301.6 K), so the heat capacity \
can not test the spectra there: the entropy plot does.',
    'S_COMMENT' : 'The entropy at a temperature tests the phonon energies \
there. Cs_sg229.ncmat is scaled to fit at 298.15 K. Below, the phonons are \
stiffer: the entropy implies energies 9 to 10% above those of the file \
from 30 to 100 K and 5.6% at 200 K. The unscaled DFPT curve fits within \
1.2% up to 100 K, but is 4% too stiff at 200 K and 10% at 298 K. All \
calculated spectra are too stiff near room temperature.',
    'MSD_COMMENT' : 'No measured Debye-Waller factor of caesium was found. \
Peng et al. 1996 calculated B from the phonon spectrum of Sears and Shelley \
1991, which rests on the phonons Nuecker and Buchenau 1985 measured on \
polycrystals (temperature of the spectrum not stated). Cs_sg229.ncmat is \
within 2.2% of it from 77 to 295 K, the unscaled DFPT curve 16 to 19% \
below.',
    'VDOS_REASON' : 'Nuecker and Buchenau 1985 derived phonon spectra of \
caesium from time-of-flight spectra of polycrystals at 50, 100 and 290 K, \
but the publication is not held (closed access). Only the moments of one \
spectrum, compiled by Sears and Shelley 1991, are used (displacements \
plot).' }

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data files of the other candidates.
    text = validation.lstrip( '\n' ).replace( 'DATAFILES\n', ''.join(
        f'[[datafile]]\nfile = "{produce.CANDS[k][3]}"\nlabel = "{lbl}"\n'
        f'reason = "{r}"\n' + ( 'extra = true\n' if k != 'dfpt' else '' )
        + '\n' for k, ( lbl, r ) in datafiles.items() ) )
    for k, v in comments.items():
        text = text.replace( k, v )
    compare.export_validation( fn, text )
    for k in datafiles:
        compare.export_datafile( produce.CANDS[k][3] )
    aref = ref( [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ], 'Thermodynamic'
                ' properties of the group IA elements', 'Journal of Physical'
                ' and Chemical Reference Data 23 (1994) 385', 1994,
                alcock['doi'], alcock['url'] )
    origin = ( ' of crystalline caesium from 5 to 298.15 K, the values'
               f' adopted in {alcock["table"]} of the publication from the'
               ' calorimetry of Lien and Phillips 1964 and Martin 1970 at'
               ' low temperatures and of Filby and Martin 1965 above,'
               ' including the electronic part (gamma = 3.60(10) mJ/(K^2'
               ' mol), Table 6.1 there). An evaluation, so shown as'
               ' calculated.' )
    compare.export_literature(
        'alcock1994_cs', aref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : alcock_T, 'cp_J_per_K_mol' : alcock_cp } ],
        calculated = True )
    Ts, Ss = alcock_entropy()
    compare.export_literature(
        'alcock1994_cs_entropy', aref, 'Entropy' + origin + ' The value'
        ' printed at 250 K (79.552) is left out: S at 240 K plus the'
        ' integral of Cp/T gives 79.73.', 'entropy',
        [ { 'temperatures_K' : [ float( t ) for t in Ts ],
            's_J_per_K_mol' : [ float( v ) for v in Ss ] } ],
        calculated = True )
    compare.export_literature(
        'peng1996_cs', ref( [ 'L.-M.Peng', 'G.Ren', 'S.L.Dudarev',
                              'M.J.Whelan' ], 'Debye-Waller factors and'
                            ' absorptive scattering factors of elemental'
                            ' crystals', 'Acta Crystallographica A52 (1996)'
                            ' 456-470', 1996, '10.1107/S010876739600089X' ),
        'Debye-Waller factor B of caesium, calculated from the phonon'
        ' density of states of Sears and Shelley 1991 (from the force'
        ' constants Nuecker and Buchenau 1985 fitted to time-of-flight'
        ' spectra of polycrystals), from Table 36 of the publication.',
        'debye_waller_b', [ { 'temperatures_K' : peng_T,
                              'b_AA2' : peng_B } ], calculated = True )

def main():
    plt = plots.plt()
    plot_structures( plt )
    cs = curves()
    plot_vdos( plt, cs )
    moments()
    plot_thermo( plt, cs )
    plot_msd( plt, cs )
    plot_dispersion( plt )
    tradeoff()
    plot_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
