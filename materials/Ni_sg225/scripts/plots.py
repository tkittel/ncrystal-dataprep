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
# VDOS curve (with the same curve with its energies scaled by 1.05, which fits
# the measured Debye-Waller factor, and the VDOS of the Born-von Karman models
# of Birgeneau et al. 1964 and of Kresch et al. 2007 at 10K), the dispersion
# of these models against the phonons Birgeneau et al. measured, the msd
# against the measured Debye-Waller factor, heat capacity and entropy
# against NIST-JANAF and against Corruccini and Gniewek 1960 (with the Debye
# temperatures of Cv down to 0K), and total cross sections against EXFOR.
# Also the files for ncrystal-datalib: validation plots and data from
# publications.

import csv
import functools

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import bvk, compare, matutils, plots

fn = 'Ni_sg225.ncmat'
el = 'Ni'
janaf_table = 'Ni-001'

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Ni at 293K and its
# uncertainty (Aa^2).
butt = ( 0.37, 0.01 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1: model
# of the Debye-Waller factor fitted to a measured phonon DOS (M, nu_m in THz,
# T_m in K, f_-2, f_2).
sears = ( 58.69, 8.97, 430, 3.364, 0.491 )

mass = NC.atomDB( el ).averageMassAMU()

# Heat capacity of Corruccini and Gniewek 1960 (Table 4, in input/), and from
# their Table 3 the electronic heat capacity coefficient gamma (J/(K^2 mol),
# range used: the rounding of the table) and the Debye temperature at 0K (K)
# of Cp = gamma T + alpha T^3 below m21_tmax (K). The rows are compared from
# m21_tmin (K), where the lattice is a quarter of Cp (below, the rounding of
# the table and of gamma exceed the lattice part), in the temperature ranges
# (K) below, and the entropy at the temperatures (K) below. Neither the
# table nor Table 3 separate the magnetic (spin-wave) part, which is left
# in Cp - gamma T (see README.md).
m21_doi = '10.6028/NBS.MONO.21'
m21_file = 'corruccini1960_nickel.csv'
gamma_m21 = 7.0e-3
gamma_m21_range = [ 6.95e-3, 7.05e-3 ]
th0_m21 = 440.0
m21_tmax = 4.0
m21_tmin = 10.0
m21_ranges = ( ( 10, 20 ), ( 20, 30 ), ( 30, 60 ), ( 60, 100 ), ( 100, 200 ),
               ( 200, 300 ) )
m21_s_at = ( 10, 20, 50, 100, 200, 298.15 )
m21_ylim = ( -20, 40 )

# Cp - Cv. alpha_m29: linear thermal expansion coefficient (1e-6/K) of
# nickel at 100, 200 and 300K, from R. J. Corruccini and J. J. Gniewek, NBS
# Monograph 29 (1961), doi 10.6028/NBS.MONO.29, Table 2.1 (p. 6, data of
# Krupkowski and de Haas 1928 and Nix and MacNair 1941). bulk_gpa: bulk
# modulus of nickel (GPa), best value 1.903e12 dyn/cm2 (uncertainty 0.127)
# of H. M. Ledbetter and R. P. Reed, J. Phys. Chem. Ref. Data 2 (1973) 531,
# doi 10.1063/1.3253127, Table 15 (p. 581).
alpha_m29 = ( ( 100, 6.1 ), ( 200, 11.0 ), ( 300, 12.6 ) )
bulk_gpa = 190.3

# R. J. Birgeneau, J. Cordes, G. Dolling and A. D. B. Woods, Phys. Rev. 136
# (1964) A1359: phonon frequencies measured at 296K (Table I, in input/),
# and the elastic constants C11, C12, C44 (GPa) at 296K of their Table III
# (de Klerk 1959), with their mass (amu) and lattice constant (Aa), for the
# sound velocities and the Debye temperature at 0K of the elastic limit.
birgeneau_elastic = ( 246.0, 150.0, 122.0 )
birgeneau_cell = ( 58.71, 3.5239 )

# Kresch et al. 2007: cell (Aa) at 10K of their Table I (input/), for the
# sound velocities of the model of their Table II at 10K.
kresch_a = 3.513
THZ = 4.135667696 # meV

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
exfor_shown = [ '11762002', '11355002', '21070002', '11468003', '21282003' ]
exfor_extra = [ '11732004', '10501015', '41323003', '30776005' ]

def data_file():
    return matutils.subdir( 'results' ) / fn

def label():
    return compare.old( 'Fig. 4 of Kresch et al. 2007, kept' )

def scaled():
    return matutils.subdir( 'output' ) / produce.fn_scaled

def scaled_label():
    return compare.candidate( f'kept curve, energies x{produce.scale:g} '
                              '(fits Butt et al. 1988 at 293K)' )

def bvk_file():
    return matutils.subdir( 'output' ) / produce.fn_bvk

def bvk_label():
    return compare.candidate( 'Born-von Karman model (a) of Birgeneau et al.'
                              ' 1964 (296K)' )

def kresch_file():
    return matutils.subdir( 'output' ) / produce.fn_kresch

def kresch_label():
    return compare.candidate( 'Born-von Karman model of Kresch et al. 2007'
                              ' (10K)' )

def files():
    # The data files compared: (label, file).
    return ( ( label(), data_file() ), ( scaled_label(), scaled() ),
             ( bvk_label(), bvk_file() ), ( kresch_label(), kresch_file() ) )

def curves():
    # The VDOS curves compared with calorimetry: (label, (E, g)).
    return tuple( ( lbl, compare.full_vdos( f ) ) for lbl, f in files() )

def birgeneau_phonons():
    # Table I of Birgeneau et al.: rows (branch, q in units of 2pi/a, nu and
    # its error in THz).
    f = matutils.subdir( 'input' ) / 'birgeneau1964_table1.csv'
    d = { '[00z]' : lambda z: ( 0, 0, z ), '[zzz]' : lambda z: ( z, z, z ),
          '[0zz]' : lambda z: ( 0, z, z ), '[0z1]' : lambda z: ( 0, z, 1 ) }
    return [ ( r['branch'], d[r['branch'][:5]]( float( r['zeta'] ) ),
               float( r['nu_THz'] ), float( r['nu_err_THz'] ) )
             for r in csv.DictReader( x for x in f.read_text().splitlines()
                                      if not x.startswith( '#' ) ) ]

def dispersion_rms():
    # Per branch of Table I: rms and mean of (measured - model)/measured for
    # models (a) and (b), and for Table II of Kresch et al. at 10 and 300K,
    # each measured frequency against the nearest branch of the model at its
    # q. Printed as a table in markdown.
    rows = birgeneau_phonons()
    models = { '(a)' : ( produce.birgeneau_shells( 'general' ),
                         produce.mass_bvk ),
               '(b)' : ( produce.birgeneau_shells( 'axial' ),
                         produce.mass_bvk ),
               'Kresch 10K' : ( produce.kresch_shells( '10 K' ), mass ),
               'Kresch 300K' : ( produce.kresch_shells( '300 K' ), mass ) }
    res = {}
    for m, ( sh, mm ) in models.items():
        for b, q, nu, _ in rows:
            E = bvk.energies( sh, mm, [ q ] )[0] / THZ
            res.setdefault( m, {} ).setdefault( b, [] ).append(
                ( nu - E[np.argmin( np.abs( E - nu ) )] ) / nu )
    print( '| branch | points | ' + ' | '.join(
        f'{m} rms | {m} mean' for m in res ) + ' |' )
    for b in [ *res['(a)'], 'all' ]:
        v = { m : np.concatenate( list( res[m].values() ) ) if b == 'all'
              else np.array( res[m][b] ) for m in res }
        print( f'| {b} | {len( v["(a)"] )} | ' + ' | '.join(
            f'{100 * np.sqrt( ( v[m]**2 ).mean() ):.1f}% | '
            f'{100 * v[m].mean():+.1f}%' for m in res ) + ' |' )

def elastic_limit():
    # Sound velocities (m/s) along [001] and [111] and the Debye temperature
    # at 0K of the elastic constants of Table III of Birgeneau et al., and the
    # same from the slopes of model (a) at q = 0.01 (2pi/a), averaged over
    # directions (Christoffel equation, 20000 random directions).
    M, a = birgeneau_cell
    rho = 4 * M * bvk.AMU / ( 1e-10 * a )**3
    c11, c12, c44 = ( 1e9 * x for x in birgeneau_elastic )
    n = np.random.default_rng( 1 ).normal( size = ( 20000, 3 ) )
    n /= np.linalg.norm( n, axis = 1 )[:, None]
    G = ( c12 + c44 ) * np.einsum( 'ni,nj->nij', n, n )
    G[:, range( 3 ), range( 3 )] = c11 * n**2 + c44 * ( 1 - n**2 )
    v_el = np.sqrt( np.linalg.eigvalsh( G ) / rho )
    dq = 0.01
    def slopes( sh, mm, aa, d ):
        return bvk.energies( sh, mm, dq * d ) * bvk.MEV / bvk.HBAR / (
            2 * np.pi * dq / ( 1e-10 * aa ) )
    def theta( v, aa = a ):
        return ( 2 * np.pi * bvk.HBAR / bvk.KB * ( 3 * 4 / ( 4 * np.pi * (
            1e-10 * aa )**3 ) )**( 1 / 3 ) * np.mean( v**-3.0 )**( -1 / 3 ) )
    v_bvk = slopes( produce.birgeneau_shells(), produce.mass_bvk, a, n )
    sk = produce.kresch_shells()
    v_kr = slopes( sk, mass, kresch_a, n )
    e = np.array( [ [ 0, 0, 1 ], [ 1, 1, 1 ] ] ) / np.array(
        [ [ 1 ], [ np.sqrt( 3 ) ] ] )
    Ge = ( c12 + c44 ) * np.einsum( 'ni,nj->nij', e, e )
    Ge[:, range( 3 ), range( 3 )] = c11 * e**2 + c44 * ( 1 - e**2 )
    ve = np.sqrt( np.linalg.eigvalsh( Ge ) / rho )
    vb = slopes( produce.birgeneau_shells(), produce.mass_bvk, a, e )
    vk = slopes( sk, mass, kresch_a, e )
    for d, x, y, z in zip( ( '[001]', '[111]' ), ve, vb, vk, strict = True ):
        print( f'Sound velocities along {d} (T, T, L) m/s: elastic constants '
               + ' '.join( f'{v:.0f}' for v in x ) + ', model (a) '
               + ' '.join( f'{v:.0f}' for v in y ) + ', Kresch et al. 10K '
               + ' '.join( f'{v:.0f}' for v in z ) )
    print( f'Debye temperature at 0K: elastic constants {theta( v_el ):.1f}K,'
           f' slopes of model (a) {theta( v_bvk ):.1f}K, slopes of Kresch et'
           f' al. 10K {theta( v_kr, kresch_a ):.1f}K' )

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
        print( f'| {lbl} | {compare.theta0( *c ):.0f} | ' + ' | '.join(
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

def plot_structures():
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    structs = [ ( f'{fn}, COD 9008476 (Wyckoff 1963, a=3.52387)', m, '-' ),
                ( 'COD 9012427 (Jette and Foote 1935, 25C, a=3.5168 kX '
                  'read as Aa)', cif( 'cod_9012427.cif' ), ':' ),
                ( 'COD 9013024 (Suh et al. 1988, 293K, a=3.524)',
                  cif( 'cod_9013024.cif' ), ':' ),
                ( 'mp-23 (DFT, a=3.475)', cif( 'mp-23.cif' ), '--' ) ]
    from ncdataprep import review
    review.plot_structures( structs, 0, el )

def plot_dispersion( plt ):
    # Model (a) of Birgeneau et al. and the 10K model of Kresch et al. along
    # [00z], [0zz] (to X through K), [zzz] and [0z1] (X to W) against Table I
    # of Birgeneau et al.
    rows = birgeneau_phonons()
    sh = produce.birgeneau_shells()
    sk = produce.kresch_shells()
    paths = ( ( '[00z]', ( 0, 0, 0 ), ( 0, 0, 1 ), 'Gamma', 'X' ),
              ( '[0z1]', ( 0, 0, 1 ), ( 0, 0.5, 1 ), 'X', 'W' ),
              ( '[0zz]', ( 0, 1, 1 ), ( 0, 0, 0 ), 'X', 'Gamma' ),
              ( '[zzz]', ( 0, 0, 0 ), ( 0.5, 0.5, 0.5 ), 'Gamma', 'L' ) )
    fig, axs = plt.subplots( 1, 4, figsize = ( 6.4, 3.4 ), sharey = True,
                             layout = 'constrained', width_ratios = [
                                 1, 0.5, 1.41, 0.87 ] )
    for ax, ( d, q0, q1, l0, l1 ) in zip( axs, paths, strict = True ):
        s = np.linspace( 0, 1, 101 )
        q = np.array( q0 ) + s[:, None] * ( np.array( q1 ) - np.array( q0 ) )
        ax.plot( s, bvk.energies( sh, produce.mass_bvk, q ) / THZ,
                 color = 'C3', lw = 1 )
        ax.plot( s, bvk.energies( sk, mass, q ) / THZ, color = 'C0',
                 lw = 0.8, ls = '--' )
        for b, qq, nu, err in rows:
            if b.startswith( d ):
                x = ( np.linalg.norm( np.array( qq ) - q0 )
                      / np.linalg.norm( np.array( q1 ) - q0 ) )
                ax.errorbar( [ x ], [ nu ], [ err ], fmt = 'o', ms = 2.5,
                             mfc = 'none', color = 'k', lw = 0.5 )
        ax.set_xticks( [ 0, 1 ], [ l0, l1 ] )
        ax.set_xlim( 0, 1 )
        ax.set_title( d, fontsize = 7 )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 10 )
    axs[0].plot( [], [], color = 'C3', label = 'Birgeneau et al. 1964, model'
                 ' (a), Table II' )
    axs[0].plot( [], [], color = 'C0', lw = 0.8, ls = '--', label = 'Kresch'
                 ' et al. 2007, Table II, 10 K' )
    axs[0].errorbar( [], [], [], fmt = 'o', ms = 2.5, mfc = 'none',
                     color = 'k', label = compare.measured(
                         'Birgeneau et al. 1964, Table I (296 K)' ) )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

def plot_vdos( plt ):
    cs = curves()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( x, y ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        ax.plot( 1e3 * x, y / 1e3, label = lbl, **st )
        Em = 1e3 * np.trapezoid( x * y, x )
        print( f'{lbl}: mean phonon energy {Em:.2f} meV, cut-off '
               f'{1e3 * x[y > 0][-1]:.2f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15,
    # above T=0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu ) / ( 8 * np.pi**2 )

def plot_msd( plt ):
    T = np.linspace( 5, 1000, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    fs = files()
    for ( lbl, f ), st in zip( fs, compare.styles( [ lb for lb, _ in fs ] ),
                               strict = True ):
        ax.plot( T, [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
                      for t in T ], label = lbl, **st )
    ts = np.array( [ 100, 200, 293, 400, 600, 800, 1000 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (from a measured DOS)' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2, '
                                           'Butt et al. 1988' ) )
    m293 = NC.createInfo( f'{data_file()};temp=293.15K' ).atominfos[0].msd
    s293 = NC.createInfo( f'{scaled()};temp=293.15K' ).atominfos[0].msd
    b293 = NC.createInfo( f'{bvk_file()};temp=293.15K' ).atominfos[0].msd
    ax_b = bvk.msd( produce.birgeneau_model( 'axial' ), produce.mass_bvk,
                    293.15 )
    print( f'msd at 293.15K: Born-von Karman (a) {b293:.6f} (B '
           f'{8 * np.pi**2 * b293:.3f}), model (b) {ax_b:.6f}' )
    print( f'msd at 293.15K: file {m293:.6f}, scaled {s293:.6f}, Sears and '
           f'Shelley (293K) {sears_msd( 293 ):.6f}, Butt et al. '
           f'{butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )
    k293 = NC.createInfo( f'{kresch_file()};temp=293.15K' ).atominfos[0].msd
    ms = [ bvk.msd( produce.kresch_model( t ), mass, 293.15 )
           for t in ( '10 K', '300 K', '575 K', '875 K', '1275 K' ) ]
    print( f'msd at 293.15K: Kresch et al. 10K {k293:.6f} (B '
           f'{8 * np.pi**2 * k293:.3f}); Table II sets at 10, 300, 575, 875, '
           '1275K (64^3 mesh): ' + ', '.join( f'{x:.6f}' for x in ms ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, T[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    # Cv and entropy of the file against Cp and S of NIST-JANAF less the
    # electronic part (gamma T), up to 500K (Ni is ferromagnetic below 631K:
    # the magnetic part is not removed).
    T, cp, S = compare.janaf( janaf_table, tmax = 500 )
    g = gamma_m21 * T
    dev = compare.plot_thermo( files(), T, cp - g,
                               S - g, 'NIST-JANAF Ni-001, less gamma T', 500 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/(Cp-gamma T)-1 and phonon energies from entropy:',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True ) ) )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 1e-6, 10, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = f'{fn}, 293.15K' )
    for i, s in enumerate( exfor_shown + exfor_extra ):
        E, y = compare.exfor( s )[:2]
        r = y / xs( E )
        mk = 'o' if s in exfor_shown else 'x'
        axs[0].plot( E, y, mk, ms = 2, color = f'C{i % 10}',
                     label = f'EXFOR {s}' )
        axs[1].plot( E, r, mk, ms = 2, color = f'C{i % 10}' )
        sel = E < 0.1
        if sel.any():
            print( f'EXFOR {s}: data/file below 0.1 eV median '
                   f'{np.median( r[sel] ):.3f} ({sel.sum()} points)' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].legend( frameon = False, fontsize = 6, ncols = 2 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.7, 1.4 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Ni_sg225.ncmat against measured total cross sections, heat
# capacities and Debye-Waller factor, and evaluated heat capacities and
# entropies.

[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = [""]
comment = "The measurements spread by about 10%. Allen et al. 1954, Palevsky \
1954 and Gatti et al. 1954 are 1 to 4% below Ni_sg225.ncmat from 0.01 to 1 \
eV, Brown and Bollinger 1958 8 to 12% below. Merrison and Wiblin 1952 is 9% \
above at 1 to 3 eV and within 1% at 3 to 10 eV, where the cross section is \
nearly the free scattering plus absorption of the element data. Magnetic \
scattering (Ni is ferromagnetic below 631 K) is not included: at most 2% of \
the nuclear Bragg intensity, less in the total cross section. Shown on \
request: Havens and Rainwater 1951 (4 to 20% below), Malik et al. 1970, \
Zhitarev et al. 1981, and the fine powder of Adib et al. 1979, up to twice \
the curve below the Bragg cut-off from small-angle scattering."
xmin = 1e-4
xmax = 10

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\n\n' for s in exfor_shown ) + \
    ''.join( f'[[plot.data]]\nexfor = "{s}"\nextra = true\n\n'
             for s in exfor_extra ) + """\
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Corruccini and Gniewek 1960 smoothed the measurements of Busey \
and Giauque 1952, Keesom and Clark 1935 and Rayne and Kemp 1956, with gamma \
= 7.0 mJ/(K^2 mol) and a Debye temperature at 0 K of 440 K. NIST-JANAF table \
Ni-001 (an evaluation) agrees with them within 0.3% from 100 to 300 K. The \
magnetic heat capacity (spin waves) is not removed: it raises Cp - gamma T. \
Cv of Ni_sg225.ncmat is 20 to 32% above Cp - gamma T from 10 to 30 K, 11% at \
50 K and 3.8% at 100 K (Debye temperature from Cv 401 K at 0 K against 440 K \
measured): its phonons are too soft, by more than these numbers as the \
magnetic part acts the other way. With the energies scaled by 1.05 (the \
curve that fits the measured displacement at 293 K, shown in the README) Cv \
is 3 to 14% above from 10 to 30 K and 1.5 to 2.3% below from 50 to 200 K, \
where Cp - Cv and the magnetic heat capacity make up the difference. The \
VDOS of the Born-von Karman model of Birgeneau et al. 1964 (fitted to \
phonons measured at 296 K, shown in the README) agrees within 0.5% at 15 and \
20 K but is 3.5 to 6.1% above from 25 to 70 K. That of the model of Kresch \
et al. 2007 (fitted to the DOS they measured at 10 K, shown in the README) is \
4% below at 15 and 20 K and 2.6 to 3.9% above from 30 to 70 K. Above, Cp \
exceeds the harmonic Cv by thermal expansion, anharmonicity and the magnetic \
heat capacity, which rises to the Curie point at 631 K (not shown)."
xmin = 10
xmax = 500

[[plot.data]]
literature = "corruccini1960_ni"
gamma = [{g0:.2e}, {g1:.2e}]
gamma_reference = "{m21_doi}"
gamma_reason = "The electronic heat capacity coefficient of Table 3 of the \
publication, with the range of its rounding. It includes a magnetic part."

[[plot.data]]
literature = "janaf_ni001_ni"
gamma = [{g0:.2e}, {g1:.2e}]
gamma_reference = "{m21_doi}"
gamma_reason = "The electronic heat capacity coefficient of nickel, 7.0 \
mJ/(K^2 mol) of Corruccini and Gniewek 1960 (NBS Monograph 21, Table 3), \
with the range of its rounding. It includes a magnetic part."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the mean phonon energies there. \
Ni_sg225.ncmat is 28% above the entropy integrated from the heat capacity of \
Corruccini and Gniewek 1960 at 20 K, 16% at 50 K, 8.0% at 100 K and 2.0% at \
298 K, which implies phonon energies 2.2% above those of the curve at 100 \
and 298 K, a lower bound, as the magnetic entropy is not removed. NIST-JANAF \
agrees with the integrated entropy within 0.1% at 298 K."
xmin = 10
xmax = 500

[[plot.data]]
literature = "corruccini1960_ni_entropy"
gamma = [{g0:.2e}, {g1:.2e}]
gamma_reference = "{m21_doi}"
gamma_reason = "The electronic heat capacity coefficient of Table 3 of the \
publication, with the range of its rounding. It includes a magnetic part."

[[plot.data]]
literature = "janaf_ni001_ni_entropy"
gamma = [{g0:.2e}, {g1:.2e}]
gamma_reference = "{m21_doi}"
gamma_reason = "The electronic heat capacity coefficient of nickel, 7.0 \
mJ/(K^2 mol) of Corruccini and Gniewek 1960 (NBS Monograph 21, Table 3), \
with the range of its rounding. It includes a magnetic part."

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.37(1) Aa^2 at 293 K, the mean of \
diffraction measurements, a mean squared displacement of 0.0047(1) Aa^2. \
Ni_sg225.ncmat gives 0.0051 Aa^2, 10% more: its phonons are too soft. With \
the energies scaled by 1.05, Bragg cross sections at 293 K would be 3.2% \
higher at 1 Aa and 1.1% at 2 Aa."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_ni"
element = "Ni"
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
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    compare.export_validation( fn, validation.lstrip( '\n' ).replace(
        '{g0:.2e}', f'{gamma_m21_range[0]:.2e}' ).replace(
            '{g1:.2e}', f'{gamma_m21_range[1]:.2e}' ).replace(
                '{m21_doi}', m21_doi ) )
    m21_ref = ref( [ 'R.J.Corruccini', 'J.J.Gniewek' ], 'Specific heats and'
                   ' enthalpies of technical solids at low temperatures: a'
                   ' compilation from the literature', 'NBS Monograph 21'
                   ' (1960)', 1960, m21_doi )
    Tm, cpm, _ = corruccini()
    k = m21_tmin <= Tm
    compare.export_literature(
        'corruccini1960_ni', m21_ref,
        'Heat capacity of nickel from 10 to 300 K, smoothed values of Table 4'
        f' of the publication (J/(g K), multiplied by {mass:.3f} g/mol) from'
        ' the measurements of Busey and Giauque 1952, Keesom and Clark 1935'
        ' and Rayne and Kemp 1956. Stated accuracy at best about 1% up to 20'
        ' K and 0.2% above 40 K. The rows below 10 K (Cp = gamma T + alpha T^3'
        ' of Table 3 below 4 K, the lattice less than a quarter of Cp) are'
        ' left out. The magnetic part is included.', 'heat_capacity',
        [ { 'temperatures_K' : Tm[k].tolist(), 'cp_J_per_K_mol' : [
            float( f'{v:.4g}' ) for v in cpm[k] ] } ] )
    sm = corruccini_entropy()
    compare.export_literature(
        'corruccini1960_ni_entropy', m21_ref,
        'Entropy of nickel from 10 to 300 K, integrated from the heat'
        ' capacities of Table 4 of the publication from 10 K (Cp - gamma T'
        ' divided by T, interpolated in ln T by monotone cubic splines, gamma'
        ' = 7.0 mJ/(K^2 mol) of Table 3, and as T^3 below 10 K), plus gamma'
        f' T. S(298.15 K) = {sm( 298.15 ) + gamma_m21 * 298.15:.2f} J/(K'
        ' mol). The magnetic part is included.',
        'entropy', [ { 'temperatures_K' : Tm[k].tolist(), 's_J_per_K_mol' : [
            float( f'{v:.4g}' ) for v in sm( Tm[k] ) + gamma_m21 * Tm[k] ] } ],
        calculated = True )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Ni-001 (nickel)', 'Journal of Physical and'
                ' Chemical Reference Data, Monograph 9 (1998)', 1998,
                '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmax = 500 )
    origin = ( ' of crystalline nickel from 100 to 500 K, from table Ni-001'
               ' of NIST-JANAF, including the electronic part. An'
               ' evaluation, so shown as calculated.' )
    compare.export_literature(
        'janaf_ni001_ni', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_ni001_ni_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    compare.export_literature(
        'butt1988_ni', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of nickel at 293 K, the value recommended in'
        ' Table 1 of the publication from diffraction measurements.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )

def summary():
    for t in ( 293.15, 100, 20 ):
        info = NC.createInfo( f'{data_file()};temp={t}K' )
        a = info.atominfos[0]
        print( f'{fn}: density {info.density:.4f} g/cm3, msd at {t}K '
               f'{a.msd:.6f} Aa^2, Debye temperature '
               f'{a.debyeTemperature:.1f}K' )
    E, g = compare.full_vdos( data_file() )
    print( f'mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_dispersion( plt )
    dispersion_rms()
    elastic_limit()
    cs = curves()
    m21_numbers( cs )
    cp_minus_cv()
    plot_lowtemp( plt, cs )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
