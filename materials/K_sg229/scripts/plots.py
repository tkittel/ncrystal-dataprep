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
# VDOS curve, heat capacity against NIST-JANAF, heat capacity and entropy
# against the tables of Alcock et al. 1994 (with the phonon softening at
# higher temperatures they imply, and the msd it gives), and total cross
# sections (old and new file, and against EXFOR). Also the files for
# ncrystal-datalib: validation plots, data from publications and the data
# file of the scaled candidate.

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

# Cp - Cv = T V beta^2 K_T at 298.15K (printed), beta = 3 alpha: alpha and
# V at 290 and 300K from D. R. Schouten and C. A. Swenson, Phys. Rev. B 10
# (1974) 2175, Table I (alpha in 1e-5/K, V in cm^3/mol, the measured volume
# rather than the 78K cell of the file), and the isothermal bulk modulus at
# 297K and zero pressure, 29.63(4) kbar, of M. S. Anderson and C. A.
# Swenson, Phys. Rev. B 28 (1983) 5395, Table III.
schouten = { 'T' : ( 290, 300 ), 'alpha' : ( 7.818e-5, 7.964e-5 ),
             'V' : ( 45.481e-6, 45.589e-6 ) }
bulk_anderson = 2.963e9

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended B of K at 293K and its uncertainty
# (Aa^2), the mean of Krishna Kumar and Viswamitra 1971 and Bednarz and
# Field 1982 (the former spoilt by extinction by the latter, p. 9).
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
    s_ent = float( np.exp( compare.softening( *old, [ 298.15 ],
                                              [ alcock_S[-1] ],
                                              alcock['gamma'] )[0] ) )
    cow = compare.full_vdos( matutils.subdir( 'output' ) / produce.fn_cowley )
    return ( ( compare.old( 'Landolt-Boernstein, kept' ), old ),
             ( compare.candidate( f'kept curve, energies x{produce.scale:g} '
                                  '(phonons measured at 299K)' ), new ),
             ( compare.candidate( f'kept curve, energies x{s_ent:.3f} '
                                  '(entropy at 298.15K)' ),
               ( old[0] * s_ent, old[1] / s_ent ) ),
             ( compare.candidate( lbl_cowley ), cow ) )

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
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo( plt, cs ):
    # Cv of the curves against Cp-gamma*T of Alcock et al., and the mean
    # shift of the phonon energies implied by the evaluated entropy.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        d = compare.softening( E, g, T, alcock_S, alcock['gamma'] )
        axs[0].plot( T, cv, label = lbl, **st )
        axs[1].plot( T, cv / cpl - 1, marker = 'o', ms = 2, **st )
        axs[2].plot( T, 100 * d, marker = 'o', ms = 2, **st )
        print( f'{lbl}:' )
        for t, x, y, z in zip( T, cv, cpl, d, strict = True ):
            if t in ( 10, 20, 30, 50, 100, 200, 298.15 ):
                print( f'  T={t:g}K: Cv/(Cp-gamma T)-1 {x / y - 1:+.3f}, '
                       f'energies from entropy {100 * z:+.1f}%' )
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
                 ' (mean with an extinction-spoilt value)' )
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

def model_branches( step ):
    # Branches of model A along the paths: {path: [(label, xi, meV)]}, xi
    # at multiples of step.
    sh = produce.cowley_shells()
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
    # Model A against Table I of Cowley et al. Printed: calculated minus
    # measured frequencies by branch (rms in THz and relative, mean, chi^2
    # per point with the printed errors, largest).
    meas = produce.table1()
    br = model_branches( 0.005 )
    fig, axs = plt.subplots( 1, 5, figsize = ( 7.6, 3.8 ), sharey = True,
                             layout = 'constrained', width_ratios = [
                                 p[1] for p in paths.values() ] )
    for ax, ( name, ( d, xmax, _ ) ) in zip( axs, paths.items(),
                                            strict = True ):
        for lbl, xi, e in br[name]:
            ax.plot( xi, e / produce.THZ, '--', lw = 1, color = 'C0',
                     label = lbl_cowley if name == 'Gamma-H'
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
    res = produce.dispersion_residuals( produce.cowley_shells() )
    print( f'{lbl_cowley}, calculated - measured (Table I):' )
    for ( d, b ), r in res.items():
        x, y, dy = meas[d, b]
        i = np.argmax( abs( r ) )
        print( f'  {d} {b}: {len( r )} points, rms'
               f' {np.sqrt( ( r**2 ).mean() ):.3f} THz'
               f' ({100 * np.sqrt( ( ( r / y )**2 ).mean() ):.1f}%), mean'
               f' {r.mean():+.3f} THz, chi2/n {( ( r / dy )**2 ).mean():.2f},'
               f' largest {r[i]:+.3f} THz at xi={x[i]:g}' )
    r = np.concatenate( list( res.values() ) )
    y = np.concatenate( [ v[1] for v in meas.values() ] )
    dy = np.concatenate( [ v[2] for v in meas.values() ] )
    print( f'  all: {len( r )} points, rms {np.sqrt( ( r**2 ).mean() ):.3f} THz'
           f' ({100 * np.sqrt( ( ( r / y )**2 ).mean() ):.1f}%), chi2/n'
           f' {( ( r / dy )**2 ).mean():.2f}' )

def low_temperature( cs ):
    # Printed: Debye temperatures at 0K of the curves, from the E^2 law at
    # the first point of the curve of the data file and from Cv/T^3 at 1K
    # (E^2 below the first point), and of model A from its sound velocities
    # (the elastic limit), with its elastic constants at the cell of 9K.
    out = matutils.subdir( 'output' )
    for lbl, f in ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
                    ( f'x{produce.scale:g}', out / produce.fn_scaled ),
                    ( lbl_cowley, out / produce.fn_cowley ) ):
        print( f'{lbl}: Debye temperature at 0K from the E^2 law at the'
               f' first point {compare.theta0_e2( f ):.1f}K, from Cv/T^3 at'
               f' 1K {compare.theta0( *compare.full_vdos( f ) ):.1f}K' )
    sh = produce.cowley_shells()
    rho = 2 * produce.mass * bvk.AMU / ( a_9k * 1e-10 )**3
    def c( q, b ):
        q = 1e-4 * np.asarray( q, dtype = float )
        E = bvk.energies( sh, produce.mass, [ q ] )[0][b] * bvk.MEV
        k = 2 * np.pi * np.linalg.norm( q ) / ( a_9k * 1e-10 )
        return rho * ( E / bvk.HBAR / k )**2 / 1e9
    c11, c44, cp = c( ( 0, 0, 1 ), 2 ), c( ( 0, 0, 1 ), 0 ), c( ( 1, 1, 0 ), 0 )
    print( f'{lbl_cowley}: Debye temperature at 0K from the sound velocities'
           f' {produce.sound_theta0( sh ):.1f}K; at a={a_9k:.4f}Aa c11'
           f' {c11:.3f}, c44 {c44:.3f}, c\' {cp:.3f}, c12 {c11 - 2 * cp:.3f}'
           ' GPa' )
    T = np.asarray( alcock_T[:3], dtype = float )
    cpl = np.asarray( alcock_cp[:3] ) - alcock['gamma'] * T
    print( 'Alcock et al., Cp - gamma T at 5, 10, 15K as Debye temperatures:',
           ' '.join( f'{v:.1f}' for v in compare.debye_from_cv( T, cpl ) ),
           'K' )
    for lbl, ( E, g ) in cs:
        print( f'  {lbl}: Debye temperatures of Cv at 5, 10, 15K', ' '.join(
            f'{v:.1f}' for v in compare.debye_from_cv(
                T, [ compare.cv( E, g, t ) for t in T ] ) ), 'K' )

def cv_ranges( cs ):
    # Printed: mean of Cv/(Cp - gamma T) - 1 against Alcock et al. by range
    # of temperature, and at 298.15K also with Cp - Cv subtracted.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    ranges = ( ( 5, 10 ), ( 10, 20 ), ( 20, 50 ), ( 50, 100 ), ( 100, 200 ),
               ( 200, 298.15 ) )
    masks = compare.in_ranges( T, ranges )
    d = cp_minus_cv()
    for lbl, ( E, g ) in cs:
        r = np.array( [ compare.cv( E, g, t ) for t in T ] ) / cpl - 1
        r298 = compare.cv( E, g, 298.15 ) / ( cpl[-1] - d ) - 1
        print( f'{lbl}: mean Cv/(Cp-gamma T)-1', ', '.join(
            f'{a:g}-{b:g}K {100 * r[m].mean():+.1f}%'
            for ( a, b ), m in zip( ranges, masks, strict = True ) ),
            f'; at 298.15K less Cp-Cv {100 * r298:+.1f}%' )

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
        se = float( np.exp( compare.softening( *old, [ t ], [ S ],
                                               alcock['gamma'] )[0] ) )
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

def plot_cv():
    _, dev = compare.plot_cv( ( ( 'file', files()[1][1] ), (
        f'candidate (energies x{produce.scale:g})', matutils.subdir(
            'output' ) / produce.fn_scaled ) ), janaf_table, tmelt )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 250, 298.15K:',
               ' '.join( f'{v:+.3f}' for v in x[:4] ) )

def cp_minus_cv():
    T = 298.15
    a, V = ( np.interp( T, schouten['T'], schouten[k] )
             for k in ( 'alpha', 'V' ) )
    d = T * V * ( 3 * a )**2 * bulk_anderson
    print( f'Cp - Cv at {T}K: {d:.2f} J/(K mol), {100 * d / alcock_cp[-1]:.1f}%'
           ' of the Cp of Alcock et al.' )
    return d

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
(K_sg229.ncmat 0.130 Aa^2, measured 0.167(4) Aa^2, Bednarz and Field 1982), \
and Bragg cross sections 26% below those of K_sg229.ncmat at 1 and 2 Aa \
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
0.65 meV), so closer to the measured heat capacity below 10 K. Like \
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
potassium, less the electronic part. K_sg229.ncmat is within 3.2% from 10 to \
100 K (12% below at 5 K). Above, Cp exceeds the harmonic Cv by thermal \
expansion and anharmonicity (Cp - Cv is 2.3 J/(K mol) at 298 K, 8% of Cp, from \
the expansion of Schouten and Swenson 1974 and the bulk modulus of Anderson \
and Swenson 1983), so the heat capacity can not test the phonon spectra near \
room temperature: the entropy plot does. Below 10 K the curve of \
K_sg229.ncmat, which starts at 0.65 meV, has too few phonons of low energy: \
Debye temperature at 0 K {th_file:.1f} K, against {th_cow:.1f} K for the \
force constants of Cowley et al. 1966 (on request), which are 1.5% below at \
5 K and within 0.7% from 10 to 30 K."
xmin = 2
xmax = 300

[[plot.data]]
literature = "alcock1994_k"
gamma = [1.68e-03, 1.98e-03]
gamma_reference = "10.1063/1.555945"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
K_sg229.ncmat, from phonons measured at 9 K, is within 2.5% of the evaluated \
entropy from 20 to 100 K, but 2.9% below at 200 K and 4.2% at 298 K: the \
phonons of potassium soften on heating, by 10% in energy at 298 K by the \
entropy, by 12% on average in the phonons Buyers and Cowley 1969 measured at \
299 K. The spectrum scaled by 0.88 fits within 0.8% at 298 K but is too soft \
below 200 K: 12% above at 50 K. Near 200 K both are 6% off in phonon energy \
by the entropy, in opposite directions."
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
Aa^2 (their anharmonic fits give 6 to 13% more). K_sg229.ncmat, from \
phonons measured at 9 K, gives 0.130 Aa^2, 22% less, and so Bragg cross \
sections about 26% too high at 1 and 2 Aa wavelength at 293 K. The spectrum \
scaled by 0.88 gives 0.168 Aa^2. The value of 12(2) Aa^2 that Butt et al. \
1988 recommend is a mean with an earlier X-ray study which Bednarz and \
Field show to be spoilt by extinction. No measured value at lower \
temperatures was found: there the entropy favours K_sg229.ncmat (at 80 K \
its Bragg cross sections are 4% too high by the entropy, those of the \
scaled spectrum 20% too low)."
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
against the branches of the force constants they fitted to them (model A, \
rms deviation {rms:.3f} THz, largest for the longitudinal branch along \
[0,0,xi] at small xi, where the fit also had to match the measured elastic \
constants). xi as printed, in reciprocal units of the cubic cell: along \
[0,0,xi] (H at 1), [xi,xi,xi] (P at 0.5, H at 1), [xi,xi,0] (N at 0.5), \
[1/2,1/2,xi] from N (P at 0.5) and [xi,xi,1] from H (N at 0.5). Buyers and \
Cowley 1969 measured 29 phonons at 299 K, on average 12% below those at 9 K, \
but give no force constants for them."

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

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of potassium was found: those \
in the literature are calculated from force constants fitted to phonons \
measured by neutron scattering."
"""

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
    # and the data file of the scaled candidate.
    out = matutils.subdir( 'output' )
    sh = produce.cowley_shells()
    fc = out / produce.fn_cowley
    compare.export_validation( fn, validation.lstrip( '\n' ).format(
        rms = produce.dispersion_rms( sh ), n = sum(
            len( v[0] ) for v in produce.table1().values() ),
        th_cow = compare.theta0( *compare.full_vdos( fc ) ),
        th_file = compare.theta0( *compare.full_vdos(
            matutils.subdir( 'input' ) / fn ) ),
        msd_cow = NC.createInfo( f'{fc};temp=293.15K' ).atominfos[0].msd ) )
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
          for name, brs in model_branches( 0.01 ).items()
          for lbl, xi, e in brs ], calculated = True )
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
    low_temperature( cs )
    cv_ranges( cs )
    tradeoff()
    plot_cv()
    cp_minus_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
