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
# the VDOS curve against the phonons of the Materials Project, msd, heat
# capacity and entropy against NIST-JANAF and against Corruccini and
# Gniewek 1960 (with the Debye temperatures of Cv down to 0K), and total
# cross sections against EXFOR, for the file, the phonons of the Materials
# Project and the VDOS calculated from the force constants of Stassis et
# al. 1979 (output/Ti_sg194_bvk_stassis1979.ncmat, not adopted), and that
# model against the dispersion and the elastic constants measured. Also
# the files for ncrystal-datalib.

import functools
import json

import bvkmodel
import NCrystal as NC
import numpy as np
from produce import fn, fn_bvk, theta0_first

from ncdataprep import bvk, compare, matutils, phonons, plots

THZ_MEV = 4.135667696   # meV per THz

el = 'Ti'
mpid = 46
janaf_table = 'Ti-002'
tmax = 1166
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Ti:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the phonon spectrum of Stassis
# et al. 1979 (the source of the VDOS curve, so not independent).
sears = ( 47.88, 8.74, 419, 3.772, 0.453 )
# N. Gopi Krishna and D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513,
# Table 1: B 1.00(21) Aa^2 at 295(3) K, from Spreadborough and Christian
# 1959, not corrected for thermal diffuse scattering.
krishna = ( 295, 1.00, 0.21 )
mass = NC.atomDB( el ).averageMassAMU()

# Heat capacity of Corruccini and Gniewek 1960 (Table 4, in input/), and from
# their Table 3 the electronic heat capacity coefficient gamma (J/(K^2 mol),
# range used: the rounding of the table, also for NIST-JANAF) and the Debye
# temperature at 0K (K) of Cp = gamma T + alpha T^3 below m21_tmax (K). The
# rows are compared from m21_tmin (K), where the lattice is a fifth of Cp
# (below, the rounding of the table exceeds the lattice part), in the
# temperature ranges (K) below, and the entropy at the temperatures (K)
# below.
m21_doi = '10.6028/NBS.MONO.21'
m21_file = 'corruccini1960_titanium.csv'
gamma_m21 = 3.4e-3
gamma_m21_range = [ 3.35e-3, 3.45e-3 ]
th0_m21 = 420.0
m21_tmax = 10.0
m21_tmin = 6.0
m21_ranges = ( ( 6, 15 ), ( 15, 30 ), ( 30, 60 ), ( 60, 100 ), ( 100, 200 ),
               ( 200, 300 ) )
m21_s_at = ( 10, 20, 50, 100, 200, 298.15 )
m21_ylim = ( -30, 30 )

# Cp - Cv. alpha_m29: linear thermal expansion coefficient (1e-6/K) of
# titanium (polycrystal mean, one third parallel and two thirds
# perpendicular to the c axis) at 100, 200 and 300K, from R. J. Corruccini
# and J. J. Gniewek, NBS Monograph 29 (1961), doi 10.6028/NBS.MONO.29,
# Table 2.1 (p. 8, data of Altman, Rubin and Johnston 1954 and Erfling
# 1942). elastic_gpa: measured elastic constants c11, c12, c13, c33 (GPa)
# of alpha-Ti at 4K (Simmons and Wang) as given by R. G. Hennig, T. J.
# Lenosky, D. R. Trinkle, S. P. Rudin and J. W. Wilkins, Phys. Rev. B 78
# (2008) 054121, arXiv 0706.1764, Table III ("Exp."). bulk_gpa: their
# Voigt average (the Reuss average is the same within 0.1 GPa).
alpha_m29 = ( ( 100, 4.5 ), ( 200, 7.3 ), ( 300, 8.4 ) )
elastic_gpa = { 'c11': 176.0, 'c12': 87.0, 'c13': 68.0, 'c33': 191.0 }
bulk_gpa = ( 2 * ( elastic_gpa['c11'] + elastic_gpa['c12'] )
             + elastic_gpa['c33'] + 4 * elastic_gpa['c13'] ) / 9

exfor_sets = ( ( '11635004', 'Joki et al. 1961' ),
               ( '22241011', 'Koester et al. 1993' ),
               ( '11634002', 'Schmunk et al. 1960' ),
               ( '31581003', 'Kim et al. 2003' ),
               ( '12747002', 'Gabriel and Robson 1982' ) )

def data_file():
    return matutils.subdir( 'results' ) / fn

def kept():
    return compare.old( 'Stassis et al. 1979, Fig. 5 digitised' )

def bvk_file():
    return matutils.subdir( 'output' ) / fn_bvk

def bvk_label():
    return compare.candidate( 'Stassis et al. 1979, Table II, calculated' )

def sears_b( T ):
    # Model B (Aa^2) of Sears and Shelley (eqs. 14 and 15), above 0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu )

def mp():
    d = json.loads( ( matutils.subdir( 'output' ) / 'phonons_mp.json'
                      ).read_text() )
    E, g = np.loadtxt( matutils.subdir( 'output' ) / 'vdos_mp.txt',
                       unpack = True )
    return d, E, g

def mp_label( d ):
    return compare.candidate(
        f'Materials Project mp-{mpid} (DFT, pheasy, phonopy, '
        f'{d["n_imaginary"]} imaginary modes on the mesh)' )

def curves():
    # The VDOS curves compared with calorimetry, as data files hold them (E^2
    # below the grid): (label, (E, g)).
    d, _, _ = mp()
    return ( ( kept(), compare.full_vdos( data_file() ) ),
             ( bvk_label(), compare.full_vdos( bvk_file() ) ),
             ( mp_label( d ), compare.full_curve( *phonons.ncmat_vdos(
                 matutils.subdir( 'output' ) / 'vdos_mp.txt' ) ) ) )

def corruccini():
    # Table 4 of Corruccini and Gniewek: T (K), Cp (J/(K mol)) and H - H0
    # (J/mol).
    return compare.mono21( m21_file, mass )

def corruccini_lattice():
    # Rows from m21_tmin: T and Cp - gamma T (J/(K mol)).
    T, cp, _ = corruccini()
    k = m21_tmin <= T
    return T[k], cp[k] - gamma_m21 * T[k]

@functools.cache
def corruccini_entropy():
    # Entropy of the lattice (J/(K mol)) from the Cp of Corruccini and
    # Gniewek less gamma T, from m21_tmin (T^3 below), as a function of T.
    # Also printed: the check of the table against its enthalpy.
    compare.mono21_check( *corruccini() )
    return compare.entropy_of_cp( *corruccini_lattice() )

def cp_minus_cv():
    # Cp - Cv = T V beta^2 K (J/(K mol)), beta = 3 alpha, at the rows of
    # alpha_m29, V per atom from the cell of data_file(), printed against the Cp
    # of Corruccini and Gniewek 1960 at the same temperatures.
    T, cp = corruccini()[:2]
    out = []
    for t, a in alpha_m29:
        d = compare.cp_minus_cv( data_file(), t, 3e-6 * a, 1e9 * bulk_gpa )
        out.append( ( t, d, d / np.interp( t, T, cp ) ) )
    print( f'Cp - Cv (alpha of NBS Monograph 29, K = {bulk_gpa:.1f} GPa):',
           ', '.join( f'{t:g}K {d:.3f} J/(K mol) ({100 * r:.2f}% of Cp)'
                      for t, d, r in out ) )
    return out

def m21_numbers( cs ):
    # Per curve (label, VDOS): theta0, the mean of Cv/(Cp - gamma T) - 1
    # over the rows in each of m21_ranges, and S/(S - gamma T) - 1 at
    # m21_s_at. Printed as rows of a table in markdown, with Cv/(Cp - gamma
    # T) - 1 at each row and the Debye temperatures from Cv.
    T, cl = corruccini_lattice()
    sm = corruccini_entropy()
    at = np.asarray( m21_s_at )
    print( '| VDOS | theta0 [K] | ' + ' | '.join(
        f'Cv {lo}-{hi}K' for lo, hi in m21_ranges ) + ' | ' + ' | '.join(
            f'S {t:g}K' for t in m21_s_at ) + ' |' )
    print( f'| Corruccini and Gniewek 1960 | {th0_m21:g} |' + ' |' * (
        len( m21_ranges ) + len( at ) ) )
    k = T <= 100
    print( 'Corruccini and Gniewek: Debye temperatures from Cp - gamma T at',
           ' '.join( f'{t:g}K {x:.0f}K' for t, x in zip(
               T[k], compare.debye_from_cv( T[k], cl[k] ), strict = True ) ) )
    for lbl, c in cs:
        cv = np.array( [ compare.cv( *c, t ) for t in T ] )
        r = cv / cl - 1
        rr = [ r[m].mean() for m in compare.in_ranges( T, m21_ranges ) ]
        rs = np.array( [ compare.entropy( *c, t ) for t in at ] ) / sm( at ) - 1
        print( f'| {lbl} | {theta0_first( c ):.0f} | ' + ' | '.join(
            f'{100 * x:+.1f}%' for x in ( *rr, *rs ) ) + ' |' )
        print( f'{lbl}: Cv/(Cp-gamma T)-1 at', ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True ) ),
               '; Debye temperatures from Cv', ' '.join(
                   f'{t:g}K {x:.0f}K' for t, x in zip(
                       T[k], compare.debye_from_cv( T[k], cv[k] ),
                       strict = True ) ) )

def plot_lowtemp( plt, cs ):
    # Against Corruccini and Gniewek: the Debye temperatures of Cv of the
    # curves (label, VDOS) and of Cp - gamma T (with that of the T^3 term at
    # 0K), Cv against Cp - gamma T, and the entropy against that of Cp -
    # gamma T.
    T, cl = corruccini_lattice()
    sm = corruccini_entropy()
    Tc = np.geomspace( 1, 100, 60 )
    Ts = np.geomspace( T[0], 300, 60 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, c ), st in zip( cs, compare.styles( [ lb for lb, _ in cs ] ),
                               strict = True ):
        axs[0].plot( Tc, compare.debye_from_cv(
            Tc, [ compare.cv( *c, t ) for t in Tc ] ), label = lbl, **st )
        axs[1].plot( T, 100 * ( np.array( [ compare.cv( *c, t ) for t in T ] )
                                / cl - 1 ), marker = 'o', ms = 2.5, **st )
        axs[2].plot( Ts, 100 * ( np.array( [ compare.entropy( *c, t )
                                             for t in Ts ] ) / sm( Ts ) - 1 ),
                     **st )
    k = T <= 100
    axs[0].plot( T[k], compare.debye_from_cv( T[k], cl[k] ), 'ko', ms = 3,
                 mfc = 'none', label = compare.measured(
                     'Corruccini and Gniewek 1960, Cp - gamma T' ) )
    axs[0].plot( [ 1, m21_tmax ], [ th0_m21 ] * 2, 'k', lw = 2.5,
                 label = compare.measured( 'Corruccini and Gniewek 1960, T^3'
                                           ' term at 0 K' ) )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 1, frameon = False, fontsize = 6.5 )
    axs[1].set_ylabel( 'Cv against\nCp - gamma T [%]' )
    axs[1].set_ylim( *m21_ylim )
    axs[2].set_ylabel( 'S against S of\nCp - gamma T [%]' )
    axs[2].set_ylim( *m21_ylim )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 300 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'lowtemp.svg' )

def msd_at( f, T ):
    return NC.createInfo( f'{f};temp={T}K' ).atominfos[0].msd

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'Ti_sg194.ncmat, COD 9008517 (a=2.950, c=4.686)', new, '-' ),
               ( 'COD 9016190 (natural, a=2.95, c=4.68)',
                 cif( 'cod_9016190.cif' ), ':' ),
               ( 'COD 9017383 (natural)', cif( 'cod_9017383.cif' ), ':' ),
               ( 'mp-46 (DFT, a=2.935, c=4.639)', cif( 'mp-46.cif' ),
                 '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        xs = m.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| to the '
               f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} '
               '(0.5-7Aa)' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ti at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    d, Em, gm = mp()
    curves = ( ( kept(), compare.full_vdos( data_file() ) ),
               ( bvk_label(), compare.full_vdos( bvk_file() ) ),
               ( mp_label( d ), ( Em, gm ) ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.2f} meV, Cv at 100, 200,'
               ' 298.15K [J/(K mol)]: ' + ', '.join(
                   f'{compare.cv( E, g, t ):.2f}' for t in ( 100, 200,
                                                           298.15 ) ) )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    d, _, _ = mp()
    T = np.linspace( 5, tmax, 80 )
    b = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, [ msd_at( data_file(), t ) for t in T ], label = kept(),
             **compare.style( kept() ) )
    ax.plot( T, [ msd_at( bvk_file(), t ) for t in T ], label = bvk_label(),
             **compare.style( bvk_label() ) )
    ts = np.linspace( 100, tmax, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Stassis et al. 1979)' )
    tm = [ float( t ) for t in d['temperatures'] ]
    ax.plot( tm, [ v['msd'] for v in d['temperatures'].values() ], 's',
             ms = 4, mfc = 'none', color = 'C2',
             label = f'Materials Project mp-{mpid} (phonopy)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, tmax )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    bf = b * msd_at( data_file(), 293.15 )
    print( f'B at 293.15K: Table II calculated '
           f'{b * msd_at( bvk_file(), 293.15 ):.4f} Aa^2' )
    print( f'B at 293.15K: file {bf:.4f}, Sears and Shelley '
           f'{sears_b( 293.15 ):.4f} Aa^2; at {krishna[0]}K file '
           f'{b * msd_at( data_file(), krishna[0] ):.4f}, Gopi Krishna and '
           f'Sirdeshmukh {krishna[1]}({krishna[2]}) Aa^2' )
    for t, v in d['temperatures'].items():
        print( f'mp-{mpid} at {t}K: msd {v["msd"]:.5f}, U_plane '
               f'{v["U_plane"]:.5f}, U_c {v["U_c"]:.5f} Aa^2, anisotropy '
               f'{v["anisotropy"]:.3f}; file msd '
               f'{msd_at( data_file(), float( t ) ):.5f} Aa^2' )
    print( f'mp-{mpid}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz), cell '
           f'a={d["a"]:.4f} c={d["c"]:.4f} Aa' )

def plot_cv():
    _, dev = compare.plot_cv( ( ( 'Ti_sg194.ncmat', data_file() ), ),
                              janaf_table, tmax )
    T, cp, S = compare.janaf( janaf_table )
    E, g = compare.full_vdos( data_file() )
    sm = corruccini_entropy()
    for t, c, s, x in zip( T, cp, S, dev['Ti_sg194.ncmat'], strict = True ):
        if t in ( 100, 200, 298.15, 400, 600 ):
            cv, se = compare.cv( E, g, t ), compare.entropy( E, g, t )
            print( f'T={t:g}K: Cv {cv:.2f}, Cp(JANAF) {c:.3f}, Cv/Cp-1'
                   f' {x:+.3f}, Cv/(Cp-gamma T)-1'
                   f' {cv / ( c - gamma_m21 * t ) - 1:+.3f}; S {se:.2f},'
                   f' S(JANAF) {s:.3f}, S/(S-gamma T)-1'
                   f' {se / ( s - gamma_m21 * t ) - 1:+.3f}' )
    print( 'Corruccini and Gniewek: S(298.15K) integrated'
           f' {sm( 298.15 ) + gamma_m21 * 298.15:.2f} J/(K mol), NIST-JANAF'
           f' {S[T == 298.15][0]:.3f}' )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    Em = np.geomspace( 1e-7, 50, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'Ti_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = compare.exfor( s )[:2]
        sel = E < 50
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, 1e-5 ), ( 1e-3, 3.1e-3 ), ( 3.1e-3, 0.1 ),
                        ( 0.02, 0.1 ), ( 0.1, 1 ), ( 1, 10 ), ( 10, 50 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.4 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

# Directions of Table I of Stassis et al. 1979, as in bvk.hcp_q, and their
# names in ncrystal-datalib (xi in reciprocal lattice units along (0,0,xi),
# (xi,0,0) and (xi,xi,0)).
directions = { '[00xi]' : 'Gamma-A', '[xi00]' : 'Gamma-M',
               '[xixi0]' : 'Gamma-K-M' }
stassis_temps = ( '295', '773', '1054' )

def stassis_points( T ):
    # Measured points of Table I at T (one of stassis_temps): (direction,
    # branch as in bvk.hcp_match, xi, energy, error), energies in meV.
    out = []
    for r in bvkmodel.table( 'stassis1979_table1.csv' ):
        b, d = r['branch'].split()
        if r[f'nu_{T}K_THz']:
            out.append( ( d, b.replace( '_par', '(par)' ).replace(
                '_perp', '(perp)' ), float( r['xi'] ),
                          THZ_MEV * float( r[f'nu_{T}K_THz'] ),
                          THZ_MEV * float( r[f'sd_{T}K'] ) ) )
    return out

def sound_velocities( model ):
    # Sound velocities (m/s) of the model along [001] and [100], from the
    # slope of the acoustic branches at xi = 0.002, against those of the
    # measured elastic constants (elastic_gpa, density of the cell): LA
    # along [001] sqrt(c33/rho), along [100] LA sqrt(c11/rho) and TA(par)
    # sqrt((c11 - c12)/(2 rho)). Printed.
    a, c = bvkmodel.cell
    rho = 2 * mass * 1.66053906660e-27 / ( np.sqrt( 3 ) / 2 * a * a * c
                                           * 1e-30 )
    e = elastic_gpa
    meas = { ( '[00xi]', 'LA' ) : e['c33'], ( '[xi00]', 'LA' ) : e['c11'],
             ( '[xi00]', 'TA(par)' ) : ( e['c11'] - e['c12'] ) / 2 }
    for d in ( '[00xi]', '[xi00]' ):
        xi = np.array( [ 0.001, 0.002 ] )
        q = np.linalg.norm( bvk.hcp_q( model, d, xi[1:] ) ) * 1e10
        for b, E in bvk.hcp_bands( model, mass, d, xi ).items():
            if b[1] != 'A':
                continue
            v = E[1] * bvk.MEV / bvk.HBAR / q
            txt = ''
            if ( d, b ) in meas:
                vm = np.sqrt( 1e9 * meas[( d, b )] / rho )
                txt = ( f', from the elastic constants {vm:.0f} m/s '
                        f'({v / vm - 1:+.1%})' )
            print( f'Sound velocity {b} {d}: model {v:.0f} m/s{txt}' )

def plot_dispersion( plt ):
    # The model of Table II against Table I: rms per branch at 295 K and
    # overall at each temperature (printed), branches and points at 295 K
    # (plotted), and the sound velocities.
    model, m = bvkmodel.stassis_model(), bvkmodel.mass()
    pts = {}
    for T in stassis_temps:
        p = stassis_points( T )
        pts[T] = p
        E = np.array( [ q[3] for q in p ] )
        x = bvk.hcp_match( model, m, [ q[:4] for q in p ] ) / E - 1
        print( f'Stassis et al. 1979 at {T}K: model/measured-1 rms '
               f'{np.sqrt( ( x**2 ).mean() ):.2%}, mean {x.mean():+.2%} '
               f'({len( p )} points)' )
        if T != '295':
            continue
        for b in dict.fromkeys( ( q[0], q[1] ) for q in p ):
            k = np.array( [ ( q[0], q[1] ) == b for q in p ] )
            print( f'  {b[1]} {b[0]}: rms {np.sqrt( ( x[k]**2 ).mean() ):.1%},'
                   f' mean {x[k].mean():+.1%} ({k.sum()} points), largest '
                   f'{x[k][np.argmax( np.abs( x[k] ) )]:+.1%}' )
    sound_velocities( model )
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 3.8 ), sharey = True,
                             layout = 'constrained' )
    for ax, d in zip( axs, directions, strict = True ):
        xi = np.linspace( 0.005, 0.5, 100 )
        for i, ( b, E ) in enumerate( bvk.hcp_bands( model, m, d, xi
                                                     ).items() ):
            ax.plot( xi, E, color = f'C{i}', lw = 1, label = b )
        p = [ q for q in pts['295'] if q[0] == d ]
        ax.errorbar( [ q[2] for q in p ], [ q[3] for q in p ],
                     [ q[4] for q in p ], fmt = 'o', ms = 3, color = 'k',
                     lw = 0.5, label = compare.measured(
                         'Stassis et al. 1979, 295 K' ) )
        ax.set_title( f'{directions[d]} {d.replace( "xi", "ξ" )}' )
        ax.set_xlabel( 'ξ [r.l.u.]' )
        ax.set_xlim( 0, 0.5 )
        ax.legend( frameon = False, fontsize = 5.5 )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, None )
    fig.suptitle( 'Lines: model of Stassis et al. 1979, Table II (fitted at '
                  '295 K, not adopted)', fontsize = 8 )
    plots.save( fig, 'dispersion.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth '
             'Edition, table Ti-002 (titanium, alpha)', 'Journal of Physical '
             'and Chemical Reference Data, Monograph 9 (1998)', 1998,
             '10.18434/T42S31' )

validation = """
# Validation of Ti_sg194.ncmat against measured total cross sections, heat
# capacities, entropies and phonon dispersion.

[[datafile]]
file = "Ti_sg194_bvk_stassis1979.ncmat"
label = "Stassis et al. 1979, Table II, calculated"
reason = "The VDOS calculated from the force constants that Stassis et al. \
1979 fitted to the dispersion at 295 K (Table II), the model whose \
frequency distribution (their Fig. 5) Ti_sg194.ncmat holds, digitised. It \
is within 3.1% (rms) of the 79 frequencies measured at 295 K, but its \
sound velocities are about 10% off those of the measured elastic \
constants, and it is up to 15% above Cp - gamma T of Corruccini and Gniewek \
1960 below 100 K, 10% on average from 30 to 60 K (Debye temperature at 0 \
K 407 K against 420 K). The \
digitised curve fits better from 25 to 100 K and worse below 20 K. msd at \
293 K 0.00703 Aa^2, 5% above Ti_sg194.ncmat."
extra = true

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Schmunk et al. 1960 show the Bragg edges, and are 4 to 6% above \
Ti_sg194.ncmat below 0.1 eV, where absorption is a large part of the total. \
Joki et al. 1961 agree below 0.1 eV and are 2 to 4% below from 0.1 to 50 \
eV, Koester et al. 1993 (degassed metal, uncertainties 0.006 barn) 6 to 7% \
below at 1.26 to 18.6 eV. Far above the phonon energies, structure and \
phonons hardly matter. Kim et al. 2003 (shown on request) scatter from 12% \
below to 3 times above."
xmin = 1e-3
xmax = 50

[[plot.data]]
exfor = "11634002"

[[plot.data]]
exfor = "11635004"

[[plot.data]]
exfor = "22241011"

[[plot.data]]
exfor = "31581003"
extra = true

# EXFOR data which is not used:
# - 12747002 (Gabriel and Robson 1982): three points with ultracold neutrons
#   (0.2 to 0.3 micro-eV), 2 to 32% above with about 20% errors.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Corruccini and Gniewek 1960 smoothed the measurements of Aven \
et al. 1956, Kothen and Johnston 1953 and Wolcott 1955, with gamma = 3.4 \
mJ/(K^2 mol) and a Debye temperature at 0 K of 420 K. NIST-JANAF from 100 K \
(its studies scatter by up to 2.5% below 360 K). Ti_sg194.ncmat, from \
phonons at 295 K, is 2 to 6% above Cp - gamma T from 25 to 90 K: the curve is \
somewhat soft at low temperatures. Below 20 K it is 5 to 19% below (Debye \
temperature from Cv 445 K at 0 K against 420 K measured), from the part below \
5 meV, where the curve is extended as E^2. The phonons of Materials Project \
mp-46 (shown in the README) have imaginary modes and are 30 to 110% above from \
6 to 60 K. Towards room temperature the curve falls below Cp - gamma T (3.1% \
at 300 K), of which Cp - Cv explains 0.9% (expansion of NBS Monograph 29, bulk \
modulus 110 GPa, see the README)."
xmin = 6
xmax = 600

[[plot.data]]
literature = "corruccini1960_ti"
gamma = [{g0:.2e}, {g1:.2e}]
gamma_reference = "{m21_doi}"

[[plot.data]]
literature = "janaf_ti002_ti"
gamma = [{g0:.2e}, {g1:.2e}]
gamma_reference = "{m21_doi}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
Ti_sg194.ncmat is 15% below the entropy integrated from the heat capacity of \
Corruccini and Gniewek 1960 at 20 K, 3.6% above at 50 K, 2.9% at 100 K and \
0.3% at 298 K. NIST-JANAF at 298 K is 0.4% above the integrated entropy."
xmin = 10
xmax = 600

[[plot.data]]
literature = "corruccini1960_ti_entropy"
gamma = [{g0:.2e}, {g1:.2e}]
gamma_reference = "{m21_doi}"

[[plot.data]]
literature = "janaf_ti002_ti_entropy"
gamma = [{g0:.2e}, {g1:.2e}]
gamma_reference = "{m21_doi}"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-A", "Gamma-M", "Gamma-K-M"]
direction_vectors = {{ "Gamma-A" = [0, 0, 1], "Gamma-M" = [1, 0, 0], \
"Gamma-K-M" = [1, 1, 0] }}
comment = "Phonon frequencies measured by inelastic neutron scattering at \
295 K (shown) and at 773 and 1054 K (on request) by Stassis et al. 1979, \
along (0,0,xi), (xi,0,0) and (xi,xi,0) (K at xi=1/3), and the branches of \
their Born-von Karman model fitted at 295 K (Table II), whose frequency \
distribution Ti_sg194.ncmat holds, digitised from their Fig. 5. The model \
is within 3.1% (rms) of the 79 frequencies at 295 K, but the LA branches \
at small xi are 4 to 6% high along Gamma-A and up to 10% low in the basal \
plane: its sound velocities are 9.8% above (LA along c), 9.3% below (LA in \
the plane) and 11.7% below (TA polarised in the plane) those of the \
elastic constants measured at 4 K."

[[plot.data]]
literature = "stassis1979_ti_295k"

[[plot.data]]
literature = "stassis1979_ti_773k"
extra = true

[[plot.data]]
literature = "stassis1979_ti_1054k"
extra = true

[[plot.data]]
literature = "stassis1979_ti_model"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.005 in xi, smooth by construction."
branch_reason = "Branches are followed through crossings by the overlap of \
the eigenvectors at successive xi and named by their polarisation near \
Gamma, checked as eigenvectors of the dynamical matrix: L along the wave \
vector, T across it (two equal branches along Gamma-A), T(par) across it \
in the basal plane and T(perp) along c, A the lower and O the upper of \
each pair, as in the publication."
vdos_of_datafile = "Ti_sg194_bvk_stassis1979.ncmat"
"""

STASSIS = ref( [ 'C.Stassis', 'D.Arch', 'B.N.Harmon', 'N.Wakabayashi' ],
               'Lattice dynamics of hcp Ti', 'Physical Review B 19 (1979) '
               '181-188', 1979, '10.1103/PhysRevB.19.181' )

def datalib_dispersion():
    for T in stassis_temps:
        pts = stassis_points( T )
        series = []
        for d, b in dict.fromkeys( ( p[0], p[1] ) for p in pts ):
            p = [ q for q in pts if ( q[0], q[1] ) == ( d, b ) ]
            series.append( { 'temperature_K' : float( T ),
                             'direction' : directions[d], 'branch' : b,
                             'xi' : [ q[2] for q in p ], 'frequency_THz' : [
                                 round( q[3] / THZ_MEV, 3 ) for q in p ],
                             'frequency_err_THz' : [
                                 round( q[4] / THZ_MEV, 3 ) for q in p ] } )
        compare.export_literature(
            f'stassis1979_ti_{T}k', STASSIS, 'Phonon frequencies of hcp '
            f'titanium at {T} K measured by inelastic neutron scattering '
            '(triple axis) on single crystals of 3 to 4 cm3, with the errors '
            'printed, Table I of the publication, along (0,0,xi) (Gamma-A), '
            '(xi,0,0) (Gamma-M) and (xi,xi,0) (Gamma-K-M), xi in reciprocal '
            'lattice units, branch labels as published (perp: polarised '
            'along c, par: in the basal plane).', 'dispersion', series )
    model, m = bvkmodel.stassis_model(), bvkmodel.mass()
    xi = np.round( np.arange( 0, 0.5 + 1e-9, 0.005 ), 3 )
    series = []
    for d, name in directions.items():
        B = bvk.hcp_bands( model, m, d, np.r_[1e-4, xi[1:]] )
        series += [ { 'temperature_K' : 295.0, 'direction' : name,
                      'branch' : b, 'xi' : xi, 'frequency_THz' : np.round(
                          np.r_[0 if b[1] == 'A' else E[0], E[1:]] / THZ_MEV,
                          4 ) } for b, E in B.items() ]
    compare.export_literature(
        'stassis1979_ti_model', STASSIS, 'Phonon branches of hcp titanium '
        'calculated from the sixth neighbour modified axially symmetric '
        'force constants (Table II of the publication, the row printed '
        'C_BZ(6,1-2) taken as C_BZ(5,1-2)) fitted to the phonons measured at '
        '295 K, for a=2.95 and c=4.686 Aa and the natural mass, along '
        'Gamma-A, Gamma-M and Gamma-K-M, at steps of 0.005 in xi.',
        'dispersion', series, calculated = True )

def datalib():
    compare.export_validation( fn, validation.format(
        g0 = gamma_m21_range[0], g1 = gamma_m21_range[1], m21_doi = m21_doi ) )
    compare.export_datafile( fn_bvk )
    datalib_dispersion()
    m21_ref = ref( [ 'R.J.Corruccini', 'J.J.Gniewek' ], 'Specific heats and'
                   ' enthalpies of technical solids at low temperatures: a'
                   ' compilation from the literature', 'NBS Monograph 21'
                   ' (1960)', 1960, m21_doi )
    Tm, cpm, _ = corruccini()
    k = m21_tmin <= Tm
    compare.export_literature(
        'corruccini1960_ti', m21_ref,
        'Heat capacity of alpha-titanium from 6 to 300 K, smoothed values of'
        ' Table 4 of the publication (J/(g K), multiplied by'
        f' {mass:.3f} g/mol) from the measurements of Aven, Craig, Waite and'
        ' Wallace 1956, Kothen and Johnston 1953 and Wolcott 1955. Stated'
        ' accuracy at best about 1% up to 20 K and 0.2% above 40 K. The rows'
        ' below 6 K (Cp = gamma T + alpha T^3 of Table 3, the lattice less'
        ' than a fifth of Cp) are left out.', 'heat_capacity',
        [ { 'temperatures_K' : Tm[k].tolist(), 'cp_J_per_K_mol' : [
            float( f'{v:.4g}' ) for v in cpm[k] ] } ] )
    sm = corruccini_entropy()
    k = Tm >= 10
    compare.export_literature(
        'corruccini1960_ti_entropy', m21_ref,
        'Entropy of alpha-titanium from 10 to 300 K, integrated from the heat'
        ' capacities of Table 4 of the publication from 6 K (Cp - gamma T'
        ' divided by T, interpolated in ln T by monotone cubic splines, gamma'
        ' = 3.4 mJ/(K^2 mol) of Table 3, and as T^3 below 6 K), plus gamma T.'
        f' S(298.15 K) = {sm( 298.15 ) + gamma_m21 * 298.15:.2f} J/(K mol).',
        'entropy', [ { 'temperatures_K' : Tm[k].tolist(), 's_J_per_K_mol' : [
            float( f'{v:.4g}' ) for v in sm( Tm[k] ) + gamma_m21 * Tm[k] ] } ],
        calculated = True )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    for ident, q, k, v, what in (
            ( 'janaf_ti002_ti', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_ti002_ti_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of alpha-titanium from 100 to 1100 K, '
            'from table Ti-002 of NIST-JANAF. An evaluation of calorimetry, '
            'so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( f'Ti_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
           f'293.15K {info.atominfos[0].msd:.5f} Aa^2' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_cv()
    cs = curves()
    m21_numbers( cs )
    cp_minus_cv()
    plot_lowtemp( plt, cs )
    plot_dispersion( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
