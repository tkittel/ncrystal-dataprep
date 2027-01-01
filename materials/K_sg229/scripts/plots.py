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
# VDOS curves, heat capacity against NIST-JANAF, heat capacity and entropy
# against the tables of Alcock et al. 1994 and the lattice heat capacity of
# Schouten and Swenson 1974 (less Cp - Cv from their Table I, with the
# phonon softening at higher temperatures the entropy implies, and the msd
# it gives), the branches of the force constant models against the phonons
# measured by Cowley et al. 1966, and total cross sections (old and new
# file, and against EXFOR). Also the files for ncrystal-datalib: validation
# plots, data from publications and the data files of the candidates.

import csv

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import bvk, compare, matutils, plots

fn = 'K_sg229.ncmat'
el = 'K'
janaf_table = 'K-002'
tmelt = 336.6
exfor_joki = '11443003'
lbl_cowley = 'force constants at 9K of Cowley et al. 1966 (model A)'
lbl_dolling = ( 'force constants at 9K of Dolling and Meyer 1977'
                ' (Landolt-Boernstein)' )

# Molar volume of K at 9K, 43.213 cm^3/mol (D. R. Schouten and C. A.
# Swenson, Phys. Rev. B 10 (1974) 2175, Table I), and its cubic cell
# a = (2 V / N_A)^(1/3) (Aa), for the elastic constants of model A.
a_9k = ( 2 * 43.213e-6 / 6.02214076e23 )**( 1 / 3 ) * 1e10

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385, Table 4.5
# (adopted Cp and S of K, J/(K mol)) and Table 4.1 (adopted electronic heat
# capacity coefficient gamma).
alcock = { 'doi' : '10.1063/1.555945',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555945.pdf',
           'table' : 'Table 4.5', 'gamma' : 1.83e-3 }
alcock_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
             110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230,
             240, 250, 260, 270, 280, 290, 298.15 ]
alcock_cp = [ 0.4463, 2.7711, 6.2370, 9.794, 12.956, 15.391, 17.300,
              18.799, 19.970, 20.883, 22.174, 23.131, 23.760, 24.246, 24.645,
              24.984, 25.278, 25.539, 25.774, 25.991, 26.193, 26.387, 26.575,
              26.762, 26.950, 27.143, 27.343, 27.554, 27.778, 28.018, 28.277,
              28.558, 28.862, 29.193, 29.485 ]
alcock_S = [ 0.1356, 1.0630, 2.8209, 5.1126, 7.6541, 10.241, 12.762, 15.174,
             17.459, 19.612, 23.542, 27.034, 30.166, 32.994, 35.570, 37.935,
             40.122, 42.156, 44.057, 45.843, 47.527, 49.120, 50.634, 52.076,
             53.453, 54.773, 56.040, 57.260, 58.438, 59.576, 60.680, 61.753,
             62.797, 63.815, 64.628 ]

def schouten():
    # D. R. Schouten and C. A. Swenson, Phys. Rev. B 10 (1974) 2175, Table I
    # (input/): T (K), linear expansion alpha (1/K), molar volume V (m^3/mol),
    # adiabatic bulk modulus B_S (Pa), lattice heat capacity C_P^lat = C_P -
    # a1 T (J/(K mol)), with a1 = 2.08e-3 J/(K^2 mol) (footnote b), and the
    # lattice Grueneisen parameter, from 2K (the 0K row left out).
    f = matutils.subdir( 'input' ) / 'schouten1974_table1.csv'
    with f.open() as fh:
        rows = [ r for r in csv.DictReader( ln for ln in fh
                                            if not ln.startswith( '#' ) )
                 if float( r['T_K'] ) > 0 ]
    c = lambda k, s = 1.0: np.array( [ s * float( r[k] ) # noqa: E731
                                       for r in rows ] )
    return { 'T' : c( 'T_K' ), 'alpha' : c( 'alpha_per_K' ),
             'V' : c( 'V_cm3_per_mol', 1e-6 ), 'B' : c( 'BS_kbar', 1e8 ),
             'cp' : c( 'Cp_lat_J_per_K_mol' ), 'gamma' : c( 'gamma_lat' ),
             'a1' : 2.08e-3 }

def cp_minus_cv( T ):
    # Cp - Cv (J/(K mol)) at temperatures T (up to 320K) from Table I of
    # Schouten and Swenson, as in their eq. 6: Cv = Cp/(1 + beta^2 B_S V T/Cp),
    # beta = 3 alpha, with Cp = C_P^lat + a1 T, interpolated in T (0 at 0K).
    s = schouten()
    cp = s['cp'] + s['a1'] * s['T']
    x = ( 3 * s['alpha'] )**2 * s['B'] * s['V'] * s['T']
    return np.interp( T, np.concatenate( ( [ 0.0 ], s['T'] ) ),
                      np.concatenate( ( [ 0.0 ], x * cp / ( cp + x ) ) ) )

# Isothermal bulk modulus of K at 297K and zero pressure, 29.63(4) kbar, of
# M. S. Anderson and C. A. Swenson, Phys. Rev. B 28 (1983) 5395, Table III
# (Cp - Cv compared at 298.15K only).
bulk_anderson = 2.963e9

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended B of K at 293K and its uncertainty
# (Aa^2), the mean of Krishna Kumar and Viswamitra 1971 and Bednarz and
# Field 1982 (by the latter, p. 9, the high alpha of the former probably
# reflects inadequate extinction estimates).
butt = ( 12, 2 )

def bednarz():
    # B. Bednarz and D. W. Field, Acta Cryst. A38 (1982) 3: harmonic B of K
    # at 293K and its error (Aa^2, p. 9, from the mean alpha at 293K of
    # their two crystals).
    f = matutils.subdir( 'input' ) / 'bednarz1982_text_values.csv'
    with f.open() as fh:
        r = { x['quantity'] : x for x in csv.DictReader(
            ln for ln in fh if not ln.startswith( '#' ) ) }
    b = r['B (harmonic)']
    assert b['unit'] == 'nm^2'
    return ( 100 * float( b['value'] ), 100 * float( b['sd'] ) )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file, COD 9011970 (Liu 1986, a=5.328)', new, '-' ),
               ( 'old file, COD 9008540 (Wyckoff 1963, 78K, a=5.247)',
                 cif( 'cod_9008540.cif' ), '-' ),
               ( 'COD 9011005 (Barrett 1956, 5K, a=5.225)',
                 cif( 'cod_9011005.cif' ), ':' ),
               ( 'mp-58 (DFT, a=5.395)', cif( 'mp-58.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 8.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'K at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def vdos_curves():
    # VDOS curves compared (label, (E, g)): kept, candidates.
    old = compare.full_vdos( matutils.subdir( 'input' ) / fn )
    new = compare.full_vdos( matutils.subdir( 'output' ) / produce.fn_scaled )
    s_ent = 1 + float( compare.softening( *old, [ 298.15 ], [ alcock_S[-1] ],
                                          alcock['gamma'] )[0] )
    cow = compare.full_vdos( matutils.subdir( 'output' ) / produce.fn_cowley )
    dol = compare.full_vdos( matutils.subdir( 'output' )
                             / produce.fn_dolling )
    return ( ( compare.old( 'Landolt-Boernstein, kept' ), old ),
             ( compare.candidate( f'kept curve, energies x{produce.scale:g} '
                                  '(phonons measured at 299K)' ), new ),
             ( compare.candidate( f'kept curve, energies x{s_ent:.3f} '
                                  '(entropy at 298.15K)' ),
               ( old[0] * s_ent, old[1] / s_ent ) ),
             ( compare.candidate( lbl_cowley ), cow ),
             ( compare.candidate( lbl_dolling ), dol ) )

def table5k():
    # Landolt-Boernstein III/13a, Table 5 K (input/): the spectrum of the
    # force constants of Dolling and Meyer, nu (THz) and g (1/THz).
    f = matutils.subdir( 'input' ) / 'lb1981_table5k.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( ln for ln in fh
                                     if not ln.startswith( '#' ) ) )
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'nu_THz', 'g_per_THz' ) )

def table5k_check():
    # Printed: the curve of the data file (NCrystal 4.4.6) against Table 5 K
    # of Landolt-Boernstein, interpolated linearly (from 0 at nu=0) at the
    # energies of the file less a shift (0, or half a step of the table),
    # scaled to the file by least squares: mean ratio, rms and largest
    # deviation (relative to the largest value of the table), and the mean
    # phonon energy of both. Returns the rms with the shift.
    nu, g = table5k()
    x, y = np.concatenate( ( [ 0.0 ], nu ) ), np.concatenate( ( [ 0.0 ], g ) )
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = info.dyninfos[0]
    d = np.asarray( di.vdosOrigDensity() )
    f = 1e3 * np.linspace( *di.vdosOrigEgrid(), len( d ) ) / produce.THZ
    for shift in ( 0.0, 0.0125 ):
        t = np.interp( f - shift, x, y )
        k = ( t * d ).sum() / ( d * d ).sum()
        r = k * d - t
        i = np.argmax( abs( r ) )
        rms = np.sqrt( ( r**2 ).mean() ) / g.max()
        print( f'NCrystal 4.4.6 against Table 5 K shifted by {shift:g} THz:'
               f' rms {rms:.4f}, largest'
               f' {r[i] / g.max():+.4f} at {f[i]:.3f} THz (of the largest'
               ' value of the table)' )
    E, gf = compare.full_vdos( matutils.subdir( 'input' ) / fn )
    m = 1e3 * np.trapezoid( E * gf, E ) / produce.THZ
    t5 = ( 1e-3 * produce.THZ * x, y / np.trapezoid( y, 1e-3 * produce.THZ
                                                      * x ) )
    print( f'  mean phonon energy: file {m:.4f} THz, Table 5 K'
           f' {( nu * g ).sum() / g.sum():.4f} THz; sum of g * 0.025 THz'
           f' {0.025 * g.sum():.4f}; msd at 293.15K: file'
           f' {msd_of( ( E, gf ), 293.15 ):.4f}, Table 5 K (linear from 0)'
           f' {msd_of( t5, 293.15 ):.4f} Aa^2' )
    return rms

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
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (K: nu_m 2.38 THz, T_m
    # 114K, f_-2 4.818, f_2 0.474), above T=0.2 T_m.
    y = np.asarray( T ) / 114
    J = 2 * 4.818 * y + 1 / ( 6 * y ) - 0.474 / ( 360 * y**3 )
    return 39.904 * J / ( 39.098 * 2.38 ) / ( 8 * np.pi**2 )

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.3f} meV, cut-off '
               f'{1e3 * E[g > 0][-1]:.2f} meV' )
    nu, g = table5k()
    ax.plot( nu * produce.THZ, g / produce.THZ / ( 0.025 * g.sum() ), 'o',
             ms = 2.5, mfc = 'none', mew = 0.6, color = 'C4',
             label = 'Landolt-Boernstein Table 5 K (Dolling and Meyer 1977)' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo( plt, cs ):
    # Cv of the curves against Cp - gamma T - (Cp - Cv) of Alcock et al. and
    # C_P^lat - (Cp - Cv) of Schouten and Swenson, and the mean shift of the
    # phonon energies implied by the evaluated entropy.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T - cp_minus_cv( T )
    s = schouten()
    ts, cps = s['T'], s['cp'] - cp_minus_cv( s['T'] )
    tc = np.geomspace( 1.5, 320, 200 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        cvs = np.array( [ compare.cv( E, g, t ) for t in ts ] )
        d = compare.softening( E, g, T, alcock_S, alcock['gamma'] )
        axs[0].plot( tc, [ compare.cv( E, g, t ) for t in tc ], label = lbl,
                     **st )
        axs[1].plot( T, cv / cpl - 1, marker = 'o', ms = 2, **st )
        axs[1].plot( ts, cvs / cps - 1, marker = 's', ms = 2, mfc = 'none',
                     **{ **st, 'ls' : 'none' } )
        axs[2].plot( T, 100 * d, marker = 'o', ms = 2, **st )
        print( f'{lbl}:' )
        for t, x, y, z in zip( T, cv, cpl, d, strict = True ):
            if t in ( 10, 20, 30, 50, 100, 200, 298.15 ):
                print( f'  T={t:g}K: Cv/(Cp-gamma T-(Cp-Cv))-1'
                       f' {x / y - 1:+.3f}, energies from entropy'
                       f' {100 * z:+.1f}%' )
    axs[0].plot( T, cpl, 'ko', ms = 3, label = compare.measured(
        'Cp - gamma T - (Cp - Cv), Alcock et al. 1994' ) )
    axs[0].plot( ts, cps, 'ks', ms = 3, mfc = 'none', label = compare.measured(
        'C_P^lat - (Cp - Cv), Schouten and Swenson 1974' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 0.01, 40 )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T\n- (Cp - Cv)) - 1' )
    axs[1].set_ylim( -0.35, 0.4 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1.5, 320 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'thermo.svg' )

def plot_msd( plt, cs ):
    # msd of the curves against the measured B of Bednarz and Field (1982)
    # and Butt et al. (1988) at 293K, and the model of Sears and Shelley
    # (fitted to the 9K VDOS of Cowley et al.).
    T = np.linspace( 5, 340, 68 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, c ), st in zip( cs, compare.styles( [ lb for lb, _ in cs ] ),
                               strict = True ):
        ax.plot( T, [ msd_of( c, t ) for t in T ], label = lbl, **st )
        print( f'{lbl}: msd at 293.15K {msd_of( c, 293.15 ):.4f} Aa^2' )
    ts = np.array( [ 50, 100, 150, 200, 250, 293 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (9K VDOS)' )
    b, bb = 8 * np.pi**2, bednarz()
    ax.errorbar( [ 293 ], [ bb[0] / b ], [ bb[1] / b ], fmt = 'o',
                 ms = 5, color = 'k', capsize = 3,
                 label = compare.measured( f'B={bb[0]:g}({bb[1]:g})Aa^2,'
                                           ' Bednarz and Field 1982' ) )
    ax.errorbar( [ 296 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o',
                 ms = 4, mfc = 'none', color = 'grey', capsize = 3,
                 label = f'B={butt[0]:g}({butt[1]:g})Aa^2, Butt et al. 1988'
                 ' (mean with a value probably affected by extinction)' )
    print( f'Sears and Shelley: msd at 293K {sears_msd( 293 ):.4f}, Bednarz '
           f'and Field {bb[0] / b:.4f}({bb[1] / b:.4f}), Butt et al. '
           f'{butt[0] / b:.4f}({butt[1] / b:.4f}) Aa^2' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 340 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

# Branches of model A drawn along the paths of Table I of Cowley et al.
# (names as in ncrystal-datalib, the largest xi): label (as printed for the
# measured ones, else by polarisation), polarisation (as in
# produce.table1_polarisations) and range of xi.
paths = {
    'Gamma-H' : ( '[00zeta]', 1.0, (
        ( 'Delta1', ( 0, 0, 1 ), 0.0, 1.0 ),
        ( 'Delta5', ( 1, 0, 0 ), 0.0, 1.0 ) ) ),
    'Gamma-P-H' : ( '[zetazetazeta]', 1.0, (
        ( 'Lambda1', ( 1, 1, 1 ), 0.0, 0.5 ),
        ( 'F1', ( 1, 1, 1 ), 0.5, 1.0 ),
        ( 'Lambda3_F3', ( 1, -1, 0 ), 0.0, 1.0 ) ) ),
    'Gamma-N' : ( '[zetazeta0]', 0.5, (
        ( 'Sigma1', ( 1, 1, 0 ), 0.0, 0.5 ),
        ( 'Sigma3', ( 0, 0, 1 ), 0.0, 0.5 ),
        ( 'Sigma along [1,-1,0] (not measured)', ( 1, -1, 0 ), 0.0, 0.5 ) ) ),
    'N-P' : ( '[1/2 1/2 zeta]', 0.5, (
        ( 'D1', 0, 0.0, 0.5 ), ( 'D3', 1, 0.0, 0.5 ),
        ( 'D4', ( 1, -1, 0 ), 0.0, 0.5 ) ) ),
    'H-N' : ( '[zetazeta1]', 0.5, (
        ( 'G1', 0, 0.0, 0.5 ), ( 'G3', 1, 0.0, 0.5 ),
        ( 'G along [1,-1,0] (not measured)', ( 1, -1, 0 ), 0.0, 0.5 ) ) ) }

paths_of = { d : name for name, ( d, _, _ ) in paths.items() }

def model_branches( sh, step ):
    # Branches of the force constants sh along the paths: {path: [(label,
    # xi, meV)]}, xi at multiples of step.
    out = {}
    for name, ( d, _, brs ) in paths.items():
        out[name] = []
        for lbl, pol, x0, x1 in brs:
            xi = np.round( np.arange( round( x0 / step ), round( x1 / step )
                                      + 1 ) * step, 6 )
            out[name].append( ( lbl, xi, produce.branch_energies(
                sh, d, xi, pol ) ) )
    return out

def plot_dispersion( plt ):
    # The force constant models against Table I of Cowley et al. Printed:
    # calculated minus measured frequencies by branch (rms in THz and
    # relative, mean, chi^2 per point with the printed errors, largest).
    meas = produce.table1()
    models = [ ( lbl, sh, model_branches( sh, 0.005 ), st )
               for ( lbl, sh, _ ), st in zip( bvk_models(), (
                   { 'ls' : '--', 'color' : 'C1' },
                   { 'ls' : '-', 'color' : 'C4' } ), strict = True ) ]
    fig, axs = plt.subplots( 1, 5, figsize = ( 7.6, 3.8 ), sharey = True,
                             layout = 'constrained', width_ratios = [
                                 p[1] for p in paths.values() ] )
    for ax, ( name, ( d, xmax, _ ) ) in zip( axs, paths.items(),
                                            strict = True ):
        for lbl_m, _, br, st in models:
            for lbl, xi, e in br[name]:
                ax.plot( xi, e / produce.THZ, lw = 0.8, **st,
                         label = lbl_m if name == 'Gamma-H'
                         and lbl == 'Delta1' else None )
        first = True
        for ( dd, _ ), ( x, y, dy ) in meas.items():
            if dd == d:
                ax.errorbar( x, y, dy, fmt = 'o', ms = 2.5, color = 'k',
                             mfc = 'none', mew = 0.7, elinewidth = 0.6,
                             label = compare.measured(
                                 'Cowley et al. 1966, 9K' )
                             if first and name == 'Gamma-H' else None )
                first = False
        ax.set_title( name, loc = 'left', fontsize = 8 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi', fontsize = 8 )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 2.6 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    y = np.concatenate( [ v[1] for v in meas.values() ] )
    dy = np.concatenate( [ v[2] for v in meas.values() ] )
    for lbl_m, sh, _, _ in models:
        res = produce.dispersion_residuals( sh )
        print( f'{lbl_m}, calculated - measured (Table I):' )
        for ( d, b ), r in res.items():
            x, yb, dyb = meas[d, b]
            i = np.argmax( abs( r ) )
            print( f'  {d} {b}: {len( r )} points, rms'
                   f' {np.sqrt( ( r**2 ).mean() ):.3f} THz'
                   f' ({100 * np.sqrt( ( ( r / yb )**2 ).mean() ):.1f}%),'
                   f' mean {r.mean():+.3f} THz, chi2/n'
                   f' {( ( r / dyb )**2 ).mean():.2f}, largest'
                   f' {r[i]:+.3f} THz at xi={x[i]:g}' )
        r = np.concatenate( list( res.values() ) )
        print( f'  all: {len( r )} points, rms'
               f' {np.sqrt( ( r**2 ).mean() ):.3f} THz'
               f' ({100 * np.sqrt( ( ( r / y )**2 ).mean() ):.1f}%), chi2/n'
               f' {( ( r / dy )**2 ).mean():.2f}' )

def bvk_models():
    # Force constant models: label, shells, data file in output/.
    return ( ( lbl_cowley, produce.cowley_shells(), produce.fn_cowley ),
             ( lbl_dolling, produce.dolling_shells(), produce.fn_dolling ) )

def elastic( sh ):
    # Elastic constants c11, c44, c' (GPa) and bulk modulus (kbar) of the
    # force constants sh at the cell of 9K, from the slopes of the branches.
    rho = 2 * produce.mass * bvk.AMU / ( a_9k * 1e-10 )**3
    def c( q, b ):
        q = 1e-4 * np.asarray( q, dtype = float )
        E = bvk.energies( sh, produce.mass, [ q ] )[0][b] * bvk.MEV
        k = 2 * np.pi * np.linalg.norm( q ) / ( a_9k * 1e-10 )
        return rho * ( E / bvk.HBAR / k )**2 / 1e9
    c11, c44 = c( ( 0, 0, 1 ), 2 ), c( ( 0, 0, 1 ), 0 )
    cp = c( ( 1, 1, 0 ), 0 )
    return c11, c44, cp, 10 * ( c11 - 4 * cp / 3 )

def low_temperature( cs ):
    # Printed: Debye temperatures at 0K of the curves, from the E^2 law at
    # the first point of the curve of the data file and from Cv/T^3 at 1K
    # (E^2 below the first point), and of the force constant models from
    # their sound velocities (the elastic limit), with their elastic
    # constants and bulk modulus at the cell of 9K. Then Debye temperatures
    # of the measured and harmonic heat capacities from 2 to 15K.
    out = matutils.subdir( 'output' )
    for lbl, f in ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
                    ( f'x{produce.scale:g}', out / produce.fn_scaled ),
                    *( ( m[0], out / m[2] ) for m in bvk_models() ) ):
        print( f'{lbl}: Debye temperature at 0K from the E^2 law at the'
               f' first point {compare.theta0_e2( f ):.1f}K, from Cv/T^3 at'
               f' 1K {compare.theta0( *compare.full_vdos( f ) ):.1f}K' )
    for lbl, sh, _ in bvk_models():
        c11, c44, cp, b = elastic( sh )
        print( f'{lbl}: Debye temperature at 0K from the sound velocities'
               f' {produce.sound_theta0( sh ):.1f}K; at a={a_9k:.4f}Aa c11'
               f' {c11:.3f}, c44 {c44:.3f}, c\' {cp:.3f}, c12'
               f' {c11 - 2 * cp:.3f} GPa, bulk modulus {b:.1f} kbar' )
    s = schouten()
    T = np.array( [ 2, 3, 4, 5, 10, 15 ] )
    ms = np.isin( s['T'], T )
    print( 'Schouten and Swenson, C_P^lat at', ', '.join(
        f'{t:g}' for t in s['T'][ms] ), 'K as Debye temperatures:', ' '.join(
            f'{v:.1f}' for v in compare.debye_from_cv( s['T'][ms],
                                                       s['cp'][ms] ) ), 'K' )
    ta = np.asarray( alcock_T[:3], dtype = float )
    cpl = np.asarray( alcock_cp[:3] ) - alcock['gamma'] * ta
    print( 'Alcock et al., Cp - gamma T at 5, 10, 15K as Debye temperatures:',
           ' '.join( f'{v:.1f}' for v in compare.debye_from_cv( ta, cpl ) ),
           'K' )
    for lbl, ( E, g ) in cs:
        print( f'  {lbl}: Debye temperatures of Cv at', ', '.join(
            f'{t:g}' for t in T ), 'K:', ' '.join(
                f'{v:.1f}' for v in compare.debye_from_cv(
                    T, [ compare.cv( E, g, t ) for t in T ] ) ), 'K' )

def cv_ranges( cs ):
    # Printed: mean of Cv/(Cp - gamma T - (Cp - Cv)) - 1 by range of
    # temperature, against Alcock et al. (also without Cp - Cv, and at
    # 298.15K) and against C_P^lat of Schouten and Swenson (also its rows
    # at 2, 3 and 4K), with Cp - Cv of cp_minus_cv at each row.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    d = cp_minus_cv( T )
    ranges = ( ( 5, 10 ), ( 10, 20 ), ( 20, 50 ), ( 50, 100 ), ( 100, 200 ),
               ( 200, 298.15 ) )
    masks = compare.in_ranges( T, ranges )
    s = schouten()
    ds = cp_minus_cv( s['T'] )
    sranges = ( ( 2, 5 ), ( 5, 10 ), ( 10, 20 ), ( 20, 50 ), ( 50, 100 ),
                ( 100, 200 ), ( 200, 320 ) )
    smasks = compare.in_ranges( s['T'], sranges )
    for lbl, ( E, g ) in cs:
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        r, r0 = cv / ( cpl - d ) - 1, cv / cpl - 1
        rs = np.array( [ compare.cv( E, g, t ) for t in s['T'] ] ) / (
            s['cp'] - ds ) - 1
        print( f'{lbl}: mean Cv/(Cp-gamma T-(Cp-Cv))-1, Alcock et al.:',
               ', '.join( f'{a:g}-{b:g}K {100 * r[m].mean():+.1f}%'
                          for ( a, b ), m in zip( ranges, masks,
                                                  strict = True ) ),
               f'(298.15K {100 * r[-1]:+.1f}%); without Cp-Cv:', ' '.join(
                   f'{100 * r0[m].mean():+.1f}%' for m in masks ) )
        print( '  Schouten and Swenson:', ', '.join(
            f'{a:g}-{b:g}K {100 * rs[m].mean():+.1f}%'
            for ( a, b ), m in zip( sranges, smasks, strict = True ) ),
            '; at 2, 3, 4K', ' '.join( f'{100 * v:+.1f}%' for v in rs[:3] ) )

def tradeoff():
    # Printed: msd, and Bragg cross sections at 1 and 2Aa, of the file and
    # of the candidate x0.88 against the kept curve with its energies
    # scaled to the entropy of Alcock et al. at each temperature (an
    # estimate of the phonons at that temperature).
    old = compare.full_vdos( matutils.subdir( 'input' ) / fn )
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = info.dyninfos[0]
    ( e0, e1 ), dens = di.vdosOrigEgrid(), list( di.vdosOrigDensity() )
    wl = np.array( [ 1.0, 2.0 ] )
    def load( s, t ):
        c = produce.composer( '' )
        c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), dens )
        return NC.directMultiCreate( c.create_ncmat(),
                                     f'temp={t}K;comp=bragg' )
    for t in ( 20, 80, 150, 200, 250, 298.15 ):
        S = np.interp( t, alcock_T, alcock_S )
        se = 1 + float( compare.softening( *old, [ t ], [ S ],
                                           alcock['gamma'] )[0] )
        ms = { k : load( s, t ) for k, s in ( ( 'file', 1.0 ),
                                             ( 'x0.88', produce.scale ),
                                             ( 'entropy', se ) ) }
        ref = ms['entropy'].scatter.xsect( wl = wl )
        print( f'T={t:g}K: energies from entropy x{se:.3f}; msd file'
               f' {ms["file"].info.atominfos[0].msd:.4f}, x0.88'
               f' {ms["x0.88"].info.atominfos[0].msd:.4f}, from entropy'
               f' {ms["entropy"].info.atominfos[0].msd:.4f} Aa^2; Bragg at 1,'
               ' 2Aa against the curve from entropy:', ' '.join(
                   f'{k} ' + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%'
                                       for x, y in zip(
                                           ms[k].scatter.xsect( wl = wl ),
                                           ref, strict = True ) )
                   for k in ( 'file', 'x0.88' ) ) )

def bednarz_models():
    # Printed: msd at 293K (u_rms^2/3, Aa^2) of the four models of Tables 2
    # and 3 of Bednarz and Field (input/), crystals 1 and 2. Returns the
    # msd of model 2 (judged best, with the quartic term gamma).
    out = []
    for t in ( 'table2', 'table3' ):
        f = matutils.subdir( 'input' ) / f'bednarz1982_{t}.csv'
        with f.open() as fh:
            r = { x['quantity'] : x for x in csv.DictReader(
                ln for ln in fh if not ln.startswith( '#' ) ) }
        u = r['u_rms at 293 K (nm)']
        m = [ 100 * float( u[f'model{i}'] )**2 / 3 for i in range( 1, 5 ) ]
        # Model 2: kT/alpha_293 and the term in gamma of eq. 2,
        # -20 (kT)^2 gamma / alpha^3 (Aa^2).
        kt = compare.KB * 293
        al, ga = ( float( r[k]['model2'] ) for k in (
            'alpha_293 (eV nm^-2)', 'gamma (eV nm^-4)' ) )
        print( f'Bednarz and Field, {t}: msd at 293K of models 1 to 4',
               ' '.join( f'{v:.4f}' for v in m ), 'Aa^2; model 2: kT/alpha'
               f' {100 * kt / al:.4f}, term in gamma'
               f' {-2000 * kt**2 * ga / al**3:+.4f} Aa^2' )
        out.append( m[1] )
    return out

def room_temperature_variants( m2 ):
    # Printed: msd at 293.15K of the three curves from phonons at 9K with
    # their energies scaled by 1, 0.898 and 0.88. For model A scaled by 0.88
    # its Cv against the measured one at 10, 30 and 50K and the energies
    # from the entropy at 298.15K. Bragg cross sections at 1 and 2Aa of the
    # file and of x0.88 at 293.15K against the kept curve scaled to the msd
    # of the harmonic B of Bednarz and Field and of their model 2 (m2).
    out = matutils.subdir( 'output' )
    for lbl, f in ( ( 'file', matutils.subdir( 'input' ) / fn ),
                    ( 'model A', out / produce.fn_cowley ),
                    ( 'Dolling and Meyer', out / produce.fn_dolling ) ):
        print( f'{lbl}: msd at 293.15K with energies x1, x0.898, x0.88:',
               ' '.join( f'{v:.4f}' for v in compare.scaled_msd(
                   f, [ 293.15 ] * 3, [ 1.0, 0.898, produce.scale ] ) ),
               'Aa^2' )
    E, g = compare.full_vdos( out / produce.fn_cowley )
    E, g = produce.scale * E, g / produce.scale
    T = np.array( [ 10.0, 30.0, 50.0 ] )
    ta = np.asarray( alcock_T, dtype = float )
    cpl = np.interp( T, ta, np.asarray( alcock_cp ) - alcock['gamma'] * ta
                     ) - cp_minus_cv( T )
    d = compare.softening( E, g, [ 298.15 ], [ alcock_S[-1] ],
                           alcock['gamma'] )[0]
    print( f'model A x{produce.scale:g}: Cv/(Cp-gamma T-(Cp-Cv))-1 at 10, 30,'
           ' 50K', ' '.join( f'{100 * ( compare.cv( E, g, t ) / c - 1 ):+.1f}%'
                             for t, c in zip( T, cpl, strict = True ) ),
           f'; energies from entropy at 298.15K {100 * d:+.1f}%' )
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = info.dyninfos[0]
    ( e0, e1 ), dens = di.vdosOrigEgrid(), list( di.vdosOrigDensity() )
    wl = np.array( [ 1.0, 2.0 ] )
    def load( s ):
        c = produce.composer( '' )
        c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), dens )
        return NC.directMultiCreate( c.create_ncmat(),
                                     'temp=293.15K;comp=bragg' )
    def bragg( s ):
        return load( s ).scatter.xsect( wl = wl )
    bf, bs = bragg( 1.0 ), bragg( produce.scale )
    for m in ( bednarz()[0] / ( 8 * np.pi**2 ), *m2 ):
        lo, hi = 0.7, 1.0
        for _ in range( 40 ):
            s = 0.5 * ( lo + hi )
            if load( s ).info.atominfos[0].msd > m:
                lo = s
            else:
                hi = s
        b = bragg( s )
        print( f'  kept curve scaled to msd {m:.4f} Aa^2 (x{s:.4f}): Bragg'
               ' at 1, 2Aa, file', ' '.join( f'{100 * ( x / y - 1 ):+.1f}%'
                                        for x, y in zip( bf, b,
                                                         strict = True ) ),
               f', x{produce.scale:g}', ' '.join(
                   f'{100 * ( x / y - 1 ):+.1f}%'
                   for x, y in zip( bs, b, strict = True ) ) )

def total_xs_change():
    # Printed: largest change of the total cross section (scattering and
    # absorption) of a polycrystal from the kept curve to x0.88, at 293.15
    # and 77K, from 0.5 to 7.5Aa and beyond the last Bragg edge (7.535Aa),
    # there also of the scattering cross section alone, and of both at 1
    # and 2Aa.
    fs = ( matutils.subdir( 'results' ) / fn,
           matutils.subdir( 'output' ) / produce.fn_scaled )
    w1, w2 = np.linspace( 0.5, 7.5, 7001 ), np.linspace( 7.6, 12.0, 221 )
    for t in ( 293.15, 77 ):
        ms = [ NC.load( f'{f};temp={t}K' ) for f in fs ]
        def tot( m, w ):
            return m.scatter.xsect( wl = w ) + m.absorption.xsect( wl = w )
        d1 = tot( ms[1], w1 ) / tot( ms[0], w1 ) - 1
        d2 = tot( ms[1], w2 ) / tot( ms[0], w2 ) - 1
        ds = ms[1].scatter.xsect( wl = w2 ) / ms[0].scatter.xsect( wl = w2 ) - 1
        i = np.argmax( abs( d1 ) )
        print( f'T={t:g}K: total cross section, x{produce.scale:g} against the'
               f' kept curve: largest {100 * d1[i]:+.2f}% at {w1[i]:.2f}Aa'
               f' (0.5 to 7.5Aa), at 4.34Aa'
               f' {100 * np.interp( 4.34, w1, d1 ):+.2f}%; from 7.6 to 12Aa'
               f' {100 * d2.min():+.2f} to {100 * d2.max():+.2f}% (scattering'
               f' alone {100 * ds.min():+.1f} to {100 * ds.max():+.1f}%)' )

def plot_cv():
    _, dev = compare.plot_cv( ( ( 'file', files()[1][1] ), (
        f'candidate (energies x{produce.scale:g})', matutils.subdir(
            'output' ) / produce.fn_scaled ) ), janaf_table, tmelt )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 250, 298.15K:',
               ' '.join( f'{v:+.3f}' for v in x[:4] ) )

def print_cp_minus_cv():
    # Printed: Cp - Cv from Table I of Schouten and Swenson at some
    # temperatures, against T V beta^2 K_T with the isothermal bulk modulus
    # of Anderson and Swenson at 298.15K, and Cp/Cv at 320K (1.0993 in the
    # publication, p. 2184), and a check of the printed gamma: 3 (alpha -
    # A(1) T) B_S V / C_P^lat, with A(1) = 3.370e-9/K^2 (p. 2180).
    s = schouten()
    T = np.array( [ 10, 20, 50, 100, 150, 200, 250, 298.15, 320 ] )
    d = cp_minus_cv( T )
    print( 'Cp - Cv (Schouten and Swenson, Table I):', ', '.join(
        f'{t:g}K {x:.3f}' for t, x in zip( T, d, strict = True ) ),
        'J/(K mol)' )
    a, V = ( np.interp( 298.15, s['T'], s[k] ) for k in ( 'alpha', 'V' ) )
    print( f'  at 298.15K {100 * d[-2] / alcock_cp[-1]:.1f}% of the Cp of'
           ' Alcock et al., with K_T of Anderson and Swenson instead'
           f' {298.15 * V * ( 3 * a )**2 * bulk_anderson:.3f} J/(K mol)' )
    cp = s['cp'][-1] + s['a1'] * 320
    print( f'  Cp/Cv at 320K: {cp / ( cp - d[-1] ):.4f}' )
    g = 3 * ( s['alpha'] - 3.370e-9 * s['T'] ) * s['B'] * s['V'] / s['cp']
    print( '  gamma from alpha, B_S, V and C_P^lat minus printed:', ' '.join(
        f'{t:g}K {x - y:+.3f}' for t, x, y in zip(
            s['T'], g, s['gamma'], strict = True ) if t <= 8 ),
        '; C_P^lat at 4K which fits the printed gamma'
        f' {s["cp"][2] * g[2] / s["gamma"][2]:.4f}' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 12.0, 2400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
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
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def plot_xs_exfor( plt ):
    # Joki et al. 1955 (no sample details or temperature in EXFOR).
    E, xs, _ = compare.exfor( exfor_joki )
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    Em = np.geomspace( 0.01, 12, 600 )
    model = m.scatter.xsect( ekin = Em ) + m.absorption.xsect( ekin = Em )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( E, xs, 'o', ms = 2, color = 'C1',
                 label = f'Joki et al. 1955 (EXFOR {exfor_joki})' )
    axs[0].plot( Em, model, lw = 1, color = 'k', label = 'new file, 293.15K' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 8 )
    r = xs / ( m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E ) )
    axs[1].plot( E, r, 'o', ms = 2, color = 'C1' )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / new file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    sel = E < 1.0
    print( f'Joki et al.: data/model below 1 eV: mean {r[sel].mean():.3f},'
           f' std {r[sel].std():.3f} ({sel.sum()} points)' )

validation = """
# Validation of K_sg229.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

[[datafile]]
file = "K_sg229_scaled.ncmat"
label = "phonon energies x0.88"
reason = "The phonon spectrum of K_sg229.ncmat with all energies scaled by \
0.88, the mean ratio of the phonon energies Buyers and Cowley 1969 measured at \
299 K and 9 K: entropy within 0.8% of the evaluated one at 298 K \
(K_sg229.ncmat 4.2% below), mean squared displacement at 293 K 0.168 Aa^2 \
(K_sg229.ncmat 0.130 Aa^2, measured by Bednarz and Field 1982 0.167(4) Aa^2 \
from the harmonic term of their fit and 0.177 and 0.189 Aa^2 with its quartic \
term), and Bragg cross sections 26% below those of K_sg229.ncmat at 1 and 2 Aa \
wavelength at 293 K (23% and 14% at 77 K). But entropy 12% too high at 50 K \
and heat capacity 29% too high at 10 K. Scaled to the evaluated entropy at \
each temperature, the spectrum of K_sg229.ncmat suggests Bragg cross sections \
at 1 Aa wavelength 5% above this spectrum at 298 K and 24% above at 80 K. The \
shifts of the measured phonons range from 2 to 24%, so the shape of the \
spectrum at room temperature is not known."

[[datafile]]
file = "K_sg229_cowley.ncmat"
label = "force constants of Cowley et al. 1966"
extra = true
reason = "The phonon spectrum of the force constants (model A) that Cowley et \
al. 1966 fitted to the phonons they measured at 9 K, which they reproduce \
with an rms deviation of {rms:.3f} THz ({n} phonons). Debye temperature at 0 \
K {th_cow:.1f} K (K_sg229.ncmat {th_file:.1f} K, whose curve starts at \
0.65 meV): within 2.3% of the lattice heat capacity from 2 to 4 K tabulated \
by Schouten and Swenson 1974, where K_sg229.ncmat is 12 to 30% below. Like \
K_sg229.ncmat it describes the phonons at 9 K: mean squared displacement at \
293 K {msd_cow:.3f} Aa^2 (K_sg229.ncmat 0.130 Aa^2, measured 0.167(4) Aa^2, \
Bednarz and Field 1982)."

[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0", "temp=77K"]
comment = "The only measured total cross sections of potassium in the thermal \
range, Joki et al. 1955 (EXFOR has no sample description or temperature), are \
9% above K_sg229.ncmat from 0.02 to 10 eV (mean ratio 1.089 below 1 eV, \
scatter 1.6%). The offset is the same where absorption is 45% and 7% of the \
total, and the phonon spectrum changes the curve by less than 0.1% there \
(energies scaled by 0.88), so it is probably from the sample: Na and Rb \
measured in the same work are 7.5% above and 13% below (7% with the \
incoherent cross section of Rb measured by Koester et al. 1981). The Bragg \
edges (the \
last one at 7.535 Aa, 1.44 meV) are below the energies measured."
xmin = 1e-3
xmax = 12

[[plot.data]]
exfor = "11443003"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The values adopted by Alcock et al. 1994 from the calorimetry of \
potassium, less the electronic part, and the lattice heat capacities \
tabulated from 2 K by Schouten and Swenson 1974 from the same calorimetry. \
K_sg229.ncmat is within 3.2% from 10 to 100 K, but 12% below at 5 K and 30% \
at 2 K: its curve, which starts at 0.65 meV, has too few phonons of low \
energy (Debye temperature at 0 K {th_file:.1f} K). The force constants of \
Cowley et al. 1966 (on request, {th_cow:.1f} K) are within 2.3% from 2 to 30 \
K. Those of Dolling and Meyer 1977, behind the curve of K_sg229.ncmat, \
give {th_dol:.1f} K and are 7 to 13% below from 2 to 4 K (see the \
dispersion plot). Above 100 K, Cp exceeds the harmonic Cv by \
thermal expansion and anharmonicity (Cp - Cv from Table I of Schouten and \
Swenson is {d100:.1f} J/(K mol) at 100 K and {d298:.1f} J/(K mol) at 298 K, \
8% of Cp), so the heat capacity can not test the phonon spectra near room \
temperature: the entropy plot does."
xmin = 2
xmax = 300

[[plot.data]]
literature = "alcock1994_k"
gamma = [1.68e-03, 1.98e-03]
gamma_reference = "10.1063/1.555945"

[[plot.data]]
literature = "schouten1974_k"
gamma_reason = "The values are lattice heat capacities: the publication \
subtracted 2.08e-3 T J/(K mol) from the measured Cp."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
K_sg229.ncmat, from phonons measured at 9 K, is within 2.5% of the evaluated \
entropy from 20 to 100 K, but 2.9% below at 200 K and 4.2% at 298 K: the \
phonons of potassium soften on heating, by 10% in energy at 298 K by the \
entropy, by 12% on average in the phonons Buyers and Cowley 1969 measured at \
299 K. The entropy of the spectrum scaled by 0.88 is 0.8% above at 298 K \
(phonon energies 2% too low) but 12% above at 50 K (energies 12% too low). \
Near 200 K both are 6 to 7% off in phonon \
energy by the entropy, in opposite directions."
xmin = 5
xmax = 300

[[plot.data]]
literature = "alcock1994_k_entropy"
gamma = [1.68e-03, 1.98e-03]
gamma_reference = "10.1063/1.555945"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Bednarz and Field 1982 measured B = 13.2(3) Aa^2 at 293 K by \
single crystal X-ray diffraction, a mean squared displacement of 0.167(4) \
Aa^2 from the harmonic term of their fit. With the quartic term of the \
model they judge best, their two crystals give 0.177 and 0.189 Aa^2 (fits \
without it 0.166 to 0.169 Aa^2). K_sg229.ncmat, from phonons measured at 9 \
K, gives 0.130 Aa^2, 22 to 31% less, and so Bragg cross sections 34 to 56% \
too high at 1 and 2 Aa wavelength at 293 K. The spectrum scaled by 0.88 \
gives 0.168 Aa^2 (Bragg cross sections 0 to 16% too high). The value of \
12(2) Aa^2 that Butt et al. 1988 recommend is a mean with an earlier X-ray \
study whose high force constant, by Bednarz and Field, probably reflects \
inadequate extinction estimates. No measured value at lower \
temperatures was found: there the entropy favours K_sg229.ncmat (at 80 K \
its Bragg cross sections are 4% too high by the entropy, those of the \
scaled spectrum 19% too low)."
xmin = 2
xmax = 337

[[plot.data]]
literature = "bednarz1982_k"
element = "K"

[[plot]]
kind = "dispersion"
title = "phonon dispersion at 9 K"
directions = ["Gamma-H", "Gamma-P-H", "Gamma-N", "N-P", "H-N"]
comment = "Phonons measured on single crystals at 9 K by Cowley et al. 1966, \
against the branches of two sets of force constants fitted to them: model A \
of Cowley et al. (rms deviation {rms:.3f} THz, largest for the longitudinal \
branch along [0,0,xi] at small xi, where the fit also had to match the \
measured elastic constants), and those of Dolling and Meyer 1977 listed by \
Landolt-Boernstein (rms {rms_dol:.3f} THz), whose spectrum is the curve of \
K_sg229.ncmat. The second are stiffer near Gamma: bulk modulus {b_dol:.1f} \
kbar at 9 K, against {b_cow:.1f} kbar for model A and 37.3(5) kbar at 0 K \
adopted by Schouten and Swenson 1974 from other measurements, hence fewer \
phonons of low energy (see the heat capacity plot). xi as printed, in \
reciprocal units of the cubic cell: along [0,0,xi] (H at 1), [xi,xi,xi] (P \
at 0.5, H at 1), [xi,xi,0] (N at 0.5), [1/2,1/2,xi] from N (P at 0.5) and \
[xi,xi,1] from H (N at 0.5). Buyers and Cowley 1969 measured 29 phonons at \
299 K, on average 12% below those at 9 K, but give no force constants for \
them."

[[plot.data]]
literature = "cowley1966_k"

[[plot.data]]
literature = "cowley1966_k_model_a"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.01 in xi, smooth by construction."
branch_reason = "Branches are named as the measured ones in Table I of the \
publication, by their polarisation: pure by symmetry (checked as \
eigenvectors of the dynamical matrix), or the lower (D1, G1) and upper (D3, \
G3) of the two modes polarised in the plane of [1,1,0] and [0,0,1]. The \
branches not measured are named by their polarisation."
vdos_of_datafile = "K_sg229_cowley.ncmat"

[[plot.data]]
literature = "lb1981_k_dolling"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.01 in xi, smooth by construction."
branch_reason = "Branches are named as the measured ones in Table I of \
Cowley et al. 1966, by their polarisation: pure by symmetry (checked as \
eigenvectors of the dynamical matrix), or the lower (D1, G1) and upper (D3, \
G3) of the two modes polarised in the plane of [1,1,0] and [0,0,1]. The \
branches not measured are named by their polarisation."
vdos_of_cfg = ""

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
comment = "No measured phonon spectrum of potassium was found: those in the \
literature are calculated from force constants fitted to phonons measured by \
neutron scattering. Shown is the source of the curve of K_sg229.ncmat, the \
spectrum of the force constants of Dolling and Meyer 1977 tabulated by \
Landolt-Boernstein in steps of 0.025 THz. The curve follows the table (rms \
deviation {t5_rms:.1f}% of its largest value), but at frequencies 0.0125 \
THz (0.05 meV, half a step) higher, and starts at 0.65 meV (NCrystal \
extends it as E^2 below)."

[[plot.data]]
literature = "lb1981_k_table5"
element = "K"
"""

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def datalib( t5_rms ):
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data files of the candidates shown (t5_rms: rms deviation of
    # the curve of the file from Table 5 K, from table5k_check).
    out = matutils.subdir( 'output' )
    sh, sd = produce.cowley_shells(), produce.dolling_shells()
    fc = out / produce.fn_cowley
    d = cp_minus_cv( [ 100, 298.15 ] )
    compare.export_validation( fn, validation.lstrip( '\n' ).format(
        rms = produce.dispersion_rms( sh ), n = sum(
            len( v[0] ) for v in produce.table1().values() ),
        rms_dol = produce.dispersion_rms( sd ),
        th_cow = compare.theta0( *compare.full_vdos( fc ) ),
        th_dol = compare.theta0( *compare.full_vdos(
            out / produce.fn_dolling ) ),
        th_file = compare.theta0( *compare.full_vdos(
            matutils.subdir( 'input' ) / fn ) ),
        msd_cow = NC.createInfo( f'{fc};temp=293.15K' ).atominfos[0].msd,
        b_cow = elastic( sh )[3], b_dol = elastic( sd )[3],
        d100 = d[0], d298 = d[1], t5_rms = 100 * t5_rms ) )
    compare.export_datafile( produce.fn_scaled )
    compare.export_datafile( produce.fn_cowley )
    cref = ref( [ 'R.A.Cowley', 'A.D.B.Woods', 'G.Dolling' ], 'Crystal'
                ' dynamics of potassium. I. Pseudopotential analysis of phonon'
                ' dispersion curves at 0 K', 'Physical Review 150 (1966)'
                ' 487-496', 1966, '10.1103/PhysRev.150.487' )
    compare.export_literature(
        'cowley1966_k', cref, 'Phonon frequencies of potassium single'
        ' crystals at 9 K, measured by inelastic neutron scattering'
        ' (triple-axis spectrometer, constant Q), from Table I of the'
        ' publication, with its branch labels (Lambda3_F3 is one column, F1'
        ' continues Lambda1 beyond the P point). xi is the reduced wave'
        ' vector zeta of the table in units of 2pi/a (the caption says'
        ' a/2pi).', 'dispersion',
        [ { 'temperature_K' : 9.0, 'direction' : paths_of[d], 'branch' : b,
            'xi' : x, 'frequency_THz' : y, 'frequency_err_THz' : dy }
          for ( d, b ), ( x, y, dy ) in produce.table1().items() ] )
    compare.export_literature(
        'cowley1966_k_model_a', cref, 'Phonon branches of potassium'
        ' calculated from the force constants of model A of the publication'
        ' (axially symmetric, five neighbour shells, Table II, fitted to the'
        ' phonons measured at 9 K and the measured elastic constants), along'
        ' the paths of the measurements, at steps of 0.01 in xi.',
        'dispersion',
        [ { 'temperature_K' : 9.0, 'direction' : name, 'branch' : lbl,
            'xi' : [ float( v ) for v in xi ],
            'energy_meV' : [ float( f'{v:.4g}' ) for v in e ] }
          for name, brs in model_branches( sh, 0.01 ).items()
          for lbl, xi, e in brs ], calculated = True )
    lref = ref( [ 'H.R.Schober', 'P.H.Dederichs' ], 'Phonon dispersion,'
                ' frequency spectra, and related properties of metallic'
                ' elements', 'Landolt-Boernstein, Group III, Volume 13a'
                ' (Springer, 1981) 1', 1981, '10.1007/b19988' )
    compare.export_literature(
        'lb1981_k_dolling', lref, 'Phonon branches of potassium calculated'
        ' from the force constants of G. Dolling and J. Meyer, J. Phys. F 7'
        ' (1977) 775, as listed in Table 3 K of the publication (axially'
        ' symmetric, five neighbour shells, 9 K), along the paths of the'
        ' measurements of Cowley et al. 1966, at steps of 0.01 in xi.',
        'dispersion',
        [ { 'temperature_K' : 9.0, 'direction' : name, 'branch' : lbl,
            'xi' : [ float( v ) for v in xi ],
            'energy_meV' : [ float( f'{v:.4g}' ) for v in e ] }
          for name, brs in model_branches( sd, 0.01 ).items()
          for lbl, xi, e in brs ], calculated = True )
    nu, g = table5k()
    compare.export_literature(
        'lb1981_k_table5', lref, 'Phonon spectrum of potassium at 9 K'
        ' calculated from the force constants of Dolling and Meyer 1977'
        ' (Table 5 K of the publication, in steps of 0.025 THz), with the'
        ' frequencies converted to energies (1 THz = 4.135668 meV).', 'dos',
        [ { 'temperature_K' : 9.0,
            'energy_meV' : [ round( float( v ) * produce.THZ, 4 )
                             for v in nu ],
            'dos' : [ float( v ) for v in g ] } ], calculated = True )
    s = schouten()
    ms = s['T'] <= 300
    compare.export_literature(
        'schouten1974_k', ref( [ 'D.R.Schouten', 'C.A.Swenson' ],
                               'Linear-thermal-expansion measurements on'
                               ' potassium metal from 2 to 320 K',
                               'Physical Review B 10 (1974) 2175-2185', 1974,
                               '10.1103/PhysRevB.10.2175' ),
        'Lattice heat capacity of potassium from 2 to 300 K, C_P less the'
        ' electronic part 2.08e-3 T J/(K mol), smoothed values of Table I of'
        ' the publication from the calorimetry of Filby and Martin 1965 and'
        ' Krier et al. 1957. Shown as calculated, as an evaluation. The'
        ' value at 4 K, 2.06e-1 J/(K mol), fits the expansion and Grueneisen'
        ' parameter of the same row less well than the others (2.10e-1'
        ' would).', 'heat_capacity',
        [ { 'temperatures_K' : [ float( t ) for t in s['T'][ms] ],
            'cp_J_per_K_mol' : [ float( v ) for v in s['cp'][ms] ] } ],
        calculated = True )
    aref = ref( [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ], 'Thermodynamic'
                ' properties of the group IA elements', 'Journal of Physical'
                ' and Chemical Reference Data 23 (1994) 385', 1994,
                alcock['doi'], alcock['url'] )
    origin = ( ' of crystalline potassium from 5 to 298.15 K, the values'
               f' adopted in {alcock["table"]} of the publication from the'
               ' calorimetry of Filby and Martin 1965 below 20 K, of Krier,'
               ' Craig and Wallace 1957 from 20 to 70 K and of Douglas et al.'
               ' 1952 above, including the electronic part (gamma ='
               ' 1.83(15) mJ/(K^2 mol), section 4.6 there). An evaluation,'
               ' so shown as calculated.' )
    compare.export_literature(
        'alcock1994_k', aref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : alcock_T, 'cp_J_per_K_mol' : alcock_cp } ],
        calculated = True )
    compare.export_literature(
        'alcock1994_k_entropy', aref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : alcock_T, 's_J_per_K_mol' : alcock_S } ],
        calculated = True )
    bb = bednarz()
    compare.export_literature(
        'bednarz1982_k', ref( [ 'B.Bednarz', 'D.W.Field' ], 'An X-ray'
                              ' diffraction study of potassium', 'Acta'
                              ' Crystallographica A38 (1982) 3-10', 1982,
                              '10.1107/S0567739482000023' ),
        'Debye-Waller factor of potassium at 293 K from single crystal X-ray'
        ' diffraction (Mo Ka, two crystals of 99.97% K, 207 to 337 K, one'
        ' with a measured absolute scale, corrected for thermal diffuse'
        ' scattering): the harmonic B of the mean force constant at 293 K of'
        ' the two crystals (p. 9), from a fit of a one-particle potential'
        ' with anharmonic terms. The anharmonic fits of the publication'
        ' (model 2, judged best) give mean squared displacements 6 to 13%'
        ' larger.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ round( bb[0], 6 ) ],
                              'b_err_AA2' : [ round( bb[1], 6 ) ] } ] )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K '
                   f'{a.msd:.5f} Aa^2, Debye temperature '
                   f'{a.debyeTemperature:.1f}K' )
    E, g = compare.full_vdos( files()[1][1] )
    print( f'mean phonon energy {1e3 * np.trapezoid( E * g, E ):.3f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    cs = vdos_curves()
    plot_vdos( plt, cs )
    plot_thermo( plt, cs )
    plot_msd( plt, cs )
    plot_dispersion( plt )
    t5 = table5k_check()
    low_temperature( cs )
    cv_ranges( cs )
    tradeoff()
    room_temperature_variants( bednarz_models() )
    total_xs_change()
    plot_cv()
    print_cp_minus_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    datalib( t5 )
    summary()

if __name__ == '__main__':
    main()
