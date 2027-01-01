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
# VDOS curves (the file of NCrystal 4.4.6 and the candidates from force
# constants), heat capacity and entropy against Desai 1986 and NIST-JANAF
# Fe-004, msd against measured and modelled Debye-Waller factors, and the
# branches of the force constants against the phonons measured by
# Abou-Helal 1967. Printed: the numbers of the README and of the headers
# (also the total cross sections against EXFOR). Also the files for
# ncrystal-datalib: validation plots and data from publications.

import csv

import NCrystal as NC
import numpy as np
import produce
from produce import fn_abou, fn_maug, fn_mink, key_maug, mass

from ncdataprep import bvk, compare, matutils, plots

fn = 'Fe_sg229_Iron-alpha.ncmat'
el = 'Fe'
a = 2.8676
vdos_label = 'Minkiewicz et al. 1967 (digitised)'
lbl_old = compare.old( vdos_label )
lbl_mink = compare.candidate( 'force constants of Minkiewicz et al. 1967 as'
                              ' quoted by Dornes et al. 2019 (room'
                              ' temperature)' )
lbl_abou = compare.candidate( 'force constants of Abou-Helal 1967 (room'
                              ' temperature)' )
lbl_maug = compare.candidate( 'force constants of Mauger et al. 2014 (30 K)' )
THZ = 4.135667696 # meV per THz
thesis_url = ( 'https://macsphere.mcmaster.ca/bitstream/11375/13146/1/'
               'fulltext.pdf' )
cifs = [
    ( 'COD 9008536 (Wyckoff 1963, 298K, a=2.8665)',
      'cod_9008536.cif' ),
    ( 'COD 9006588 (Zhang and Guyot 1999, a=2.8658)',
      'cod_9006588.cif' ),
    ( 'COD 9013414 (Davey 1925, a=2.858)',
      'cod_9013414.cif' ),
    ( 'COD 9013463 (Jette and Foote 1935, a=2.8604)',
      'cod_9013463.cif' ),
    ( 'mp-13 (DFT, a=2.8630)',
      'mp-13.cif' ) ]
janaf_table = 'Fe-004'
# P. D. Desai, J. Phys. Chem. Ref. Data 15 (1986) 967: recommended Cp of
# Table 1 (input/desai1986_table1.csv, from gamma T + beta T^3 below 5K),
# gamma (J/(K^2 mol)) and Debye temperature at 0K (K) with their
# uncertainties (p. 968), S(298.15K) (J/(K mol), table), relative
# uncertainty of Cp (p. 972).
desai_csv = 'desai1986_table1.csv'
desai_src = 'Desai 1986'
desai_id = 'desai1986_fe'
desai_title = 'Thermodynamic properties of iron and silicon'
desai_pub, desai_year, desai_doi = '15 (1986) 967', 1986, '10.1063/1.555761'
desai_where = 'Table 1 (p. 968)'
desai_note = ( 'Below 5 K from gamma T + beta T^3, with the gamma and Debye'
               ' temperature at 0 K recommended there.' )
gamma, gamma_err = 4.942e-3, 0.11e-3
theta0 = ( 465.0, 3.0 )
s298 = 27.085

def cp_unc( T ):
    return np.where( np.asarray( T ) < 10, 0.03, 0.015 )

# R. J. Corruccini and J. J. Gniewek, NBS Monograph 29 (1961), Table 2.1:
# linear thermal expansion coefficient alpha (1e-6/K) of iron from 20 to
# 300K (zero at 0K), and H. M. Ledbetter and R. P. Reed, J. Phys. Chem.
# Ref. Data 2 (1973) 531, Table 14 (p. 580): best value of the isothermal
# bulk modulus K_T of iron at room temperature, 1.649(25)e12 dyn/cm^2
# (GPa).
alpha = ( ( 0, 0.0 ), ( 20, 0.1 ), ( 30, 0.3 ), ( 40, 0.7 ), ( 50, 1.3 ),
          ( 60, 2.0 ), ( 70, 2.8 ), ( 80, 3.5 ), ( 90, 4.2 ), ( 100, 4.9 ),
          ( 120, 6.3 ), ( 140, 7.6 ), ( 160, 8.6 ), ( 180, 9.4 ),
          ( 200, 10.0 ), ( 220, 10.5 ), ( 240, 10.9 ), ( 260, 11.3 ),
          ( 273, 11.4 ), ( 280, 11.5 ), ( 293, 11.6 ), ( 300, 11.7 ) )
bulk = 164.9
# Comparisons: ranges of temperature (K) of the rows of Desai, and the
# temperatures (K) of the entropy.
cp_ranges = ( ( 1, 5 ), ( 6, 10 ), ( 15, 30 ), ( 40, 60 ), ( 70, 100 ),
              ( 110, 200 ), ( 210, 298.15 ) )
s_at = ( 10, 20, 50, 100, 200, 298.15 )
exfor = [
           '13733005', '11714002', '11714003', '11714004', '11732002',
           '11732014', '11732016', '30177002' ]
name = 'iron'
sears_dos = ( 'Minkiewicz, Shirane and Nathans, '
              'Physical Review 162 (1967) 528' )

def table( name ):
    # Rows of a CSV table in input/ (comment lines starting with #).
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def paren( v ):
    # Value and error of a number printed as 0.26(1).
    x, d = v.rstrip( ')' ).split( '(' )
    dec = len( x.split( '.' )[1] ) if '.' in x else 0
    return float( x ), float( d ) * 10.0**-dec

def butt():
    # B (Aa^2) at 293K and its error, from Table 1 of Butt et al. 1988.
    return paren( table( 'butt1988_table1.csv' )[0]['B_AA2'] )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15 with
    # their Table 1, with f_-1 + (pi^2/3) alpha y^2 below y = 0.2.
    r = table( 'sears1991_tables.csv' )[0]
    y = np.asarray( T, dtype = float ) / float( r['T_m_K'] )
    J = np.where( y < 0.2, float( r['f_m1'] ) + np.pi**2 / 3
                  * float( r['alpha'] ) * y**2,
                  2 * float( r['f_m2'] ) * y + 1 / ( 6 * y )
                  - float( r['f_2'] ) / ( 360 * y**3 ) )
    return 39.904 * J / ( float( r['M'] ) * float( r['nu_m_THz'] ) ) / (
        8 * np.pi**2 )

def files():
    # Label and path of each candidate data file, the file of NCrystal 4.4.6
    # first.
    out = matutils.subdir( 'output' )
    return ( ( lbl_old, matutils.subdir( 'input' ) / fn ),
             ( lbl_mink, out / fn_mink ), ( lbl_abou, out / fn_abou ),
             ( lbl_maug, out / fn_maug ) )

def styled():
    return zip( files(), compare.styles( [ lb for lb, _ in files() ] ),
                strict = True )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{inp / fn};temp=293.15K;comp=bragg' )
    wl = np.linspace( 0.5, 2.2 * a, 1501 )
    ref = m.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    ax.plot( wl, ref, lw = 1.4, color = '0.55',
             label = f'{fn} (NCrystal 4.4.6), a={a:g}' )
    for i, ( lbl, cif ) in enumerate( cifs ):
        x = plots.bragg_from_cif( inp / cif, m.info )
        xs = x.scatter.xsect( wl = wl )
        ax.plot( wl, xs, '--' if cif.startswith( 'mp-' ) else ':', lw = 1,
                 color = f'C{i}', label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| '
               f'{np.abs( xs - ref ).mean() / ref.mean():.2%}, density '
               f'{x.info.density:.4f} (file {m.info.density:.4f}) g/cm3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( f'{el} at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, f ), st in styled():
        E, g = compare.full_vdos( f )
        info = NC.createInfo( str( f ) )
        e0 = info.dyninfos[0].vdosOrigEgrid()[0]
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        if lbl == lbl_old:
            ax.axvline( 1e3 * e0, color = 'k', lw = 0.5, ls = ':' )
        lo = e0 >= E
        kt = 2 * compare.KB * 293.15
        w = np.where( E > 0, g / np.where( E > 0, E, 1 ) / np.tanh(
            np.where( E > 0, E, 1 ) / kt ), g[1] * kt / E[1]**2 )
        print( f'VDOS of {lbl}: mean energy'
               f' {1e3 * np.trapezoid( E * g, E ):.2f} meV, grid from'
               f' {1e3 * e0:.2f} to {1e3 * E[-1]:.2f} meV, modes below the'
               f' grid {np.trapezoid( g[lo], E[lo] ):.2%}, their part of the'
               ' msd at 293.15K'
               f' {np.trapezoid( w[lo], E[lo] ) / np.trapezoid( w, E ):.2%}' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def janaf_ref():
    # T, Cp and S (J/(K mol)) of NIST-JANAF from 100 to 300K.
    return compare.janaf( janaf_table, tmin = 100, tmax = 300 )

def desai_cp( tmin = 1.0 ):
    # T (K) and Cp (J/(K mol)) of the table of Desai, from tmin (the lattice
    # part below 1K is lost in the rounding of Cp).
    r = table( desai_csv )
    t, cp = ( np.array( [ float( x[k] ) for x in r ] )
              for k in ( 'T_K', 'Cp' ) )
    return t[t >= tmin], cp[t >= tmin]

def desai_s():
    # Entropy (J/(K mol)) integrated from the Cp of Desai (trapezoids of
    # Cp/T), from that of gamma T + beta T^3 (theta0) at the first row.
    T, cp = desai_cp( 0.0 )
    beta = compare.debye_t3( theta0[0] )
    s0 = gamma * T[0] + beta * T[0]**3 / 3
    return T, s0 + np.concatenate( ( [ 0.0 ], np.cumsum(
        0.5 * ( cp[1:] / T[1:] + cp[:-1] / T[:-1] ) * np.diff( T ) ) ) )

def cp_minus_cv( T ):
    # Cp - Cv = T V beta^2 K_T (J/(K mol)), beta = 3 alpha.
    ta, a = np.array( alpha ).T
    return compare.cp_minus_cv( files()[0][1], T, 3e-6 * np.interp( T, ta, a ),
                                1e9 * bulk )

def lattice( T, cp ):
    # Measured Cp as the harmonic Cv of the lattice (less gamma T and Cp -
    # Cv), and its relative uncertainty (from those of Cp and gamma).
    cv = cp - gamma * T - cp_minus_cv( T )
    return cv, np.hypot( cp_unc( T ) * cp, gamma_err * T ) / cv

def cv_of( E, g, T ):
    return np.array( [ compare.cv( E, g, t ) for t in np.atleast_1d( T ) ] )

# Mauger et al. 2014 measured a foil of 95% 57Fe: its phonon energies are
# those of natural iron times m57 (same force constants). A VDOS g of
# natural iron becomes g / m57 on the energies E * m57 (normalised).
m57 = np.sqrt( mass / ( 0.95 * NC.atomDB( 'Fe57' ).averageMassAMU()
                        + 0.05 * mass ) )

def mauger_s():
    # T (K) and vibrational entropy (J/(K mol)) of the phonon spectra of
    # Mauger et al. (Table I of the Supplemental Material).
    r = table( 'mauger2014_table1.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             compare.R * np.array( [ float( x['S_vib_kB'] ) for x in r ] ) )

def mauger_numbers():
    # The curves against the entropies of Mauger et al. (energies of 57Fe),
    # and the fits of Tables II and III up to 300K: Cv against the lattice
    # part of Desai, Debye temperature at 0K, their entropy (57Fe) against
    # that of the measured spectrum, msd at 293.15K and the branches against
    # the phonons of Abou-Helal.
    tm, sm = mauger_s()
    print( 'Entropy against Mauger et al. 2014 (57Fe), S/S-1 and phonon'
           ' energies implied (high temperature limit):' )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        sc = np.array( [ compare.entropy( E * m57, g / m57, t )
                         for t in tm ] )
        d = compare.softening( E * m57, g / m57, tm, sm )
        print( f'  {lbl}:', ', '.join( f'{t:g}K {100 * ( a / b - 1 ):+.1f}%'
                                      f' {100 * x:+.1f}%' for t, a, b, x in
                                      zip( tm, sc, sm, d, strict = True ) ) )
        if lbl == lbl_old:
            k = np.isin( tm, ( 510, 773, 1000, 1180 ) )
            m0 = compare.scaled_msd( f, tm[k], np.ones( k.sum() ) )
            m1 = compare.scaled_msd( f, tm[k], 1 + d[k] )
            print( '  msd (Aa^2) of the curve and with its energies scaled as'
                   ' the entropy implies:', ', '.join(
                       f'{t:g}K {a:.5f} {b:.5f} ({b / a - 1:+.0%})' for t, a, b
                       in zip( tm[k], m0, m1, strict = True ) ) )
    T, cp = desai_cp()
    cvm, _ = lattice( T, cp )
    k = ( T >= 40 ) & ( T <= 60 )
    meas = abouhelal()
    print( 'Fits of Mauger et al. 2014: table, T, Cv/Cv(Desai)-1 at 40 to 60K,'
           ' 20K, 80K, 100K, Debye temperature at 0K (elastic limit), S (57Fe)'
           ' / S(measured)'
           ' - 1, msd at 293.15K, mean energy, branches against Abou-Helal'
           ' (rms, mean):' )
    for t in ( 2, 3 ):
        for i, row in enumerate( produce.mauger_rows( t ) ):
            tt = float( row['T_K'] )
            if tt > 300:
                continue
            key = f'mauger{t}_{i}'
            Ew = produce.model( key )
            x, g = bvk.vdos( Ew, 0.1 )
            x, g = np.concatenate( ( [ 0.0 ], x ) ), np.concatenate(
                ( [ 0.0 ], g ) )
            r = cv_of( x, g, T ) / cvm - 1
            s = compare.entropy( x * m57, g / m57, tt ) / sm[i] - 1
            a = np.concatenate( [
                branches( produce.shells( key ), n, xm )[b] / THZ / y - 1
                for ( n, b ), ( xm, y, _ ) in meas.items() ] )
            print( f'  {t} {tt:g}K {100 * r[k].min():+.1f} to'
                   f' {100 * r[k].max():+.1f}%, {100 * r[T == 20][0]:+.1f}%,'
                   f' {100 * r[T == 80][0]:+.1f}%,'
                   f' {100 * r[T == 100][0]:+.1f}%,'
                   f' {sound_theta0( produce.shells( key ) ):.0f}K,'
                   f' {100 * s:+.1f}%,'
                   f' {bvk.msd( Ew, mass, 293.15 ):.5f} Aa^2,'
                   f' {1e3 * np.trapezoid( x * g, x ):.2f} meV,'
                   f' {100 * np.sqrt( ( a**2 ).mean() ):.1f}%'
                   f' {100 * a.mean():+.1f}%' )

def sound_theta0( shells ):
    # Debye temperature at 0K (K) of the sound velocities of a force
    # constant model (the elastic limit): all branches at |q| = 1e-4 (2pi/a)
    # in 20000 random directions. Velocities scale as a and the number
    # density as a^-3, so it does not depend on the cell (a = 1 here).
    u = compare.random_directions( 20000, seed = 2 )
    hv = bvk.energies( shells, mass, 1e-4 * u ) / ( 2e-4 * np.pi )
    ed3 = 36 * np.pi**2 / ( hv**-3.0 ).sum( axis = 1 ).mean()
    return float( ed3**( 1 / 3 ) * 1e-3 / compare.KB )

def softening_below_cutoff():
    # Printed: the change of the total cross section below the Bragg
    # cut-off at 1100K (4.6 to 12.4Aa, the range of Palevsky and Hughes)
    # when the energies of the curve are scaled as the entropies of Mauger
    # et al. imply there (interpolated to 1100K).
    f = matutils.subdir( 'results' ) / fn
    tm, sm = mauger_s()
    E, g = compare.full_vdos( f )
    d = compare.softening( E * m57, g / m57, tm, sm )
    s = 1 + float( np.interp( 1100, tm, d ) )
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    ( e0, e1 ), dens = di.vdosOrigEgrid(), list( di.vdosOrigDensity() )
    c = NC.NCMATComposer( str( f ) )
    c.set_dyninfo_vdos( 'Fe', ( s * e0, s * e1 ), dens )
    wl = np.array( [ 4.6, 5.0, 6.0, 8.0, 10.0, 12.4 ] )
    def tot( m ):
        return m.scatter.xsect( wl = wl ) + m.absorption.xsect( wl = wl )
    r = tot( NC.directMultiCreate( c.create_ncmat(), 'temp=1100K' ) ) / tot(
        NC.load( f'{f};temp=1100K' ) ) - 1
    print( f'At 1100K, energies x{s:.3f} (Mauger et al.): total cross section'
           ' at', ', '.join( f'{w:g}' for w in wl ), 'Aa', ' '.join(
               f'{100 * x:+.1f}%' for x in r ) )

# Elastic constants of iron at room temperature, best values of H. M.
# Ledbetter and R. P. Reed, J. Phys. Chem. Ref. Data 2 (1973) 531, Table 5
# (p. 564): c11, c12, c44 and their uncertainties (GPa).
ledbetter = { 'c11' : ( 229, 9 ), 'c12' : ( 134, 9 ), 'c44' : ( 115, 3 ) }

def elastic_constants():
    # Printed: c11, c12, c44 and c' = (c11 - c12)/2 (GPa) of the force
    # constant models at the cell of the file, from the slopes of the
    # branches along [001] and [110], against Ledbetter and Reed.
    rho = 2 * mass * bvk.AMU / ( produce.a * 1e-10 )**3
    def c( sh, q, b ):
        q = 1e-4 * np.asarray( q, dtype = float )
        E = bvk.energies( sh, mass, [ q ] )[0][b] * bvk.MEV
        k = 2 * np.pi * np.linalg.norm( q ) / ( produce.a * 1e-10 )
        return rho * ( E / bvk.HBAR / k )**2 / 1e9
    m = { k : v for k, ( v, _ ) in ledbetter.items() }
    print( "Elastic constants (GPa), c11 c12 c44 c': Ledbetter and Reed"
           f' {m["c11"]} {m["c12"]} {m["c44"]}'
           f' {( m["c11"] - m["c12"] ) / 2:g}' )
    for key in ( 'minkiewicz', 'abouhelal', produce.key_maug ):
        sh = produce.shells( key )
        c11, c44 = c( sh, ( 0, 0, 1 ), 2 ), c( sh, ( 0, 0, 1 ), 0 )
        cp = c( sh, ( 1, 1, 0 ), 0 )
        print( f'  {key}: {c11:.1f} {c11 - 2 * cp:.1f} {c44:.1f} {cp:.1f}' )

# Phonon spectra of 57Fe of Mauger et al. 2014 (Fig. 1, digitised): the
# resolution (2.3 meV FWHM, p. 2, taken as Gaussian) is not removed, and
# below 4 meV the spectra are an extrapolation (p. 6). The curves are
# compared with their energies lowered to those of 57Fe (m57), broadened by
# the resolution and normalised over 0 to 50 meV like the spectra. Series
# at room temperature and below, the rows of Table II of the Supplemental
# Material at 300K, and the windows (meV) of the three peaks.
nrixs_file = 'mauger2014_fig1.csv'
nrixs_fwhm = 2.3
nrixs_emin = 4.0
nrixs_rt = ( '298K', '299K', '300K_a', '300K_b' )
nrixs_cold = ( '30K', '50K', '130K' )
nrixs_extra = ( '773K', '1180K' )
rows300 = ( 5, 6 )
peak_windows = ( ( 19, 25 ), ( 25, 31 ), ( 31, 39 ) )

def nrixs():
    # {series: (T, E in meV, g in 1/meV)} of Fig. 1 of Mauger et al.
    out = {}
    for r in table( nrixs_file ):
        _, e, g = out.setdefault( r['series'], ( float( r['T_K'] ), [], [] ) )
        e.append( float( r['energy_meV'] ) )
        g.append( float( r['dos_per_meV'] ) )
    return { k : ( t, np.array( e ), np.array( g ) )
             for k, ( t, e, g ) in out.items() }

def nrixs_grid( Em, gm ):
    # A measured spectrum on a grid of 0.1 meV (linear between the
    # vertices, as they were drawn).
    x = np.arange( 0.0, Em[-1], 0.1 )
    return x, np.interp( x, Em, gm )

def nrixs_curve( E, g, x ):
    # A VDOS (E in eV, as from full_vdos) as Mauger et al. would measure it,
    # at the energies x (meV): energies of 57Fe, broadened, normalised over x.
    e = 1e3 * m57 * E
    s = nrixs_fwhm / np.sqrt( 8 * np.log( 2 ) )
    k = np.exp( -0.5 * ( ( e[None, :] - x[:, None] ) / s )**2 )
    y = np.trapezoid( k * g, e, axis = 1 )
    return y / np.trapezoid( y, x )

def dos_stats( x, y, ym = None ):
    # Mean energy (meV) and the energies (meV) of the highest points in the
    # peak windows of a spectrum y at x, and with a measured one ym the rms
    # of y - ym from nrixs_emin up, relative to the highest value of ym.
    m = np.trapezoid( x * y, x ) / np.trapezoid( y, x )
    pk = [ x[np.argmax( np.where( ( x >= lo ) & ( x < hi ), y, -1 ) )]
           for lo, hi in peak_windows ]
    if ym is None:
        return m, pk
    k = x >= nrixs_emin
    return m, pk, np.sqrt( np.mean( ( y[k] - ym[k] )**2 ) ) / ym.max()

def curves300():
    # Label and VDOS of the fits of Table II of Mauger et al. at 300K
    # (128^3 mesh, as a data file: E^2 below the first point).
    out = []
    for i in rows300:
        x, g = bvk.curve( produce.model( f'mauger2_{i}', 128 ) )
        out.append( ( compare.candidate(
            'force constants of Mauger et al. 2014 (300 K,'
            f' {( "first", "second" )[i - rows300[0]]} row of Table II)' ),
                     compare.full_curve( ( x[0], x[-1] ), g ) ) )
    return out

def nrixs_numbers():
    # Printed: mean energies of all spectra of Mauger et al., the rms
    # differences between the four at room temperature, and for each curve
    # (the data files and the fits at 300K) against those at room
    # temperature and below: measured/curve - 1 of the mean energy, peaks,
    # rms difference. Then for the fits at 300K against the curve of the
    # file of NCrystal 4.4.6: Debye temperature at 0K from the E^2 law at
    # the first point and from the sound velocities, mean energy, msd at
    # 293.15K and Cv against Desai at 40 to 60K.
    d = nrixs()
    print( 'Mauger et al. 2014, Fig. 1: T, mean energy (meV), harmonic entropy'
           ' (k_B) against Table I:' )
    sm = mauger_s()[1]
    for ( s, ( t, Em, gm ) ), st in zip( d.items(), sm, strict = True ):
        x, y = nrixs_grid( Em, gm )
        ds = ( compare.entropy( 1e-3 * x, 1e3 * y, t ) - st ) / compare.R
        print( f'  {s} {t:g}K {dos_stats( x, y )[0]:.2f} {ds:+.3f}' )
    rt = [ nrixs_grid( *d[s][1:] ) for s in nrixs_rt ]
    dd = []
    for i, ( xa, ya ) in enumerate( rt ):
        for xb, yb in rt[i + 1:]:
            n = min( len( xa ), len( xb ) )
            k = xa[:n] >= nrixs_emin
            dd.append( np.sqrt( np.mean( ( ya[:n] - yb[:n] )[k]**2 ) )
                       / ya.max() )
    print( f'  rms differences between the spectra at room temperature:'
           f' {100 * min( dd ):.1f} to {100 * max( dd ):.1f}%' )
    cs = [ ( lbl, compare.full_vdos( f ) ) for lbl, f in files() ]
    cs += curves300()
    for lbl, ( E, g ) in cs:
        em = 1e3 * m57 * np.trapezoid( E * g, E )
        print( f'{lbl}: mean energy (57Fe) {em:.2f} meV; against Mauger'
               ' et al.: measured/curve-1 of the mean energy, peaks'
               ' measured/curve (meV), rms difference:' )
        for s in nrixs_cold + nrixs_rt:
            x, ym = nrixs_grid( *d[s][1:] )
            y = nrixs_curve( E, g, x )
            mm, pm = dos_stats( x, ym )
            mc, pc, r = dos_stats( x, y, ym )
            print( f'  {s} {100 * ( mm / mc - 1 ):+.1f}%, ' + ' '.join(
                f'{a:.1f}/{b:.1f}' for a, b in zip( pm, pc, strict = True ) )
                   + f', {100 * r:.1f}%' )
    T, cp = desai_cp()
    cvm, _ = lattice( T, cp )
    k = ( T >= 40 ) & ( T <= 60 )
    f0 = files()[0][1]
    E0, g0 = compare.full_vdos( f0 )
    m0 = NC.createInfo( f'{f0};temp=293.15K' ).atominfos[0].msd
    print( f'{lbl_old}: Debye temperature at 0K from the E^2 law at the first'
           f' point {compare.theta0_e2( f0 ):.1f}K, mean energy'
           f' {1e3 * np.trapezoid( E0 * g0, E0 ):.2f} meV, msd at 293.15K'
           f' {m0:.5f} Aa^2' )
    for i, ( lbl, ( E, g ) ) in zip( rows300, curves300(), strict = True ):
        key = f'mauger2_{i}'
        e0 = E[E > 0][49]
        th2 = ( 3 * e0**2 / np.interp( e0, E, g ) )**( 1 / 3 ) / compare.KB
        msd = bvk.msd( produce.model( key, 128 ), mass, 293.15 )
        r = cv_of( E, g, T[k] ) / cvm[k] - 1
        print( f'{lbl}: Debye temperature at 0K from the E^2 law at the first'
               f' point ({1e3 * e0:.3f} meV) {th2:.1f}K, elastic limit'
               f' {sound_theta0( produce.shells( key ) ):.1f}K, mean energy'
               f' {1e3 * np.trapezoid( E * g, E ):.2f} meV, msd at 293.15K'
               f' {msd:.5f} Aa^2 ({msd / m0 - 1:+.1%} against the curve), Cv'
               f' against Desai at 40 to 60K {100 * r.min():+.1f} to'
               f' {100 * r.max():+.1f}%' )

def plot_nrixs( plt ):
    # The curves against the spectra of Mauger et al. at room temperature
    # and at 30K, and the mean energies of all the spectra against T.
    d = nrixs()
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 9.0 ),
                             layout = 'constrained' )
    x = np.arange( 0.0, 50.0, 0.1 )
    for ( lbl, f ), st in styled():
        E, g = compare.full_vdos( f )
        y = nrixs_curve( E, g, x )
        for ax in axs[:2]:
            ax.plot( x, y, label = lbl, **st )
        axs[2].axhline( dos_stats( x, y )[0], **st )
    for ax, ss in ( ( axs[0], nrixs_rt ), ( axs[1], ( '30K', ) ) ):
        for s, mk in zip( ss, 'os^v', strict = False ):
            _, Em, gm = d[s]
            ax.plot( Em, gm, mk, ms = 2.5, mfc = 'none', mew = 0.6,
                     color = 'k', label = compare.measured(
                         f'Mauger et al. 2014, {s} (57Fe, digitised)' ) )
        ax.set_xlim( 0, 50 )
        ax.set_ylim( 0, None )
        ax.set_xlabel( 'Energy of 57Fe [meV]' )
        ax.set_ylabel( 'DOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 6 )
    axs[0].set_title( 'broadened by 2.3 meV (FWHM), room temperature',
                      fontsize = 9 )
    axs[1].set_title( '30 K', fontsize = 9 )
    tt = [ v[0] for v in d.values() ]
    mm = [ dos_stats( *nrixs_grid( *v[1:] ) )[0] for v in d.values() ]
    axs[2].plot( tt, mm, 'ko', ms = 3, mfc = 'none', label = compare.measured(
        'mean energy of the spectra of Mauger et al. 2014 (57Fe, digitised)' ) )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_ylabel( 'Mean energy [meV]' )
    axs[2].set_xlim( 0, 1200 )
    axs[2].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'nrixs.svg' )

def thermo_numbers( f ):
    # Cv of the curve against the lattice part of the Cp of Desai: mean
    # Cv/Cv(measured)-1, its range, the mean uncertainty and the mean share
    # of Cp - Cv over the rows in cp_ranges; the entropy against that of
    # Desai less gamma T at s_at (S/S-1, and the change of the phonon
    # energies it implies), and the same against NIST-JANAF, for the data
    # file f.
    T, cp = desai_cp()
    cvm, u = lattice( T, cp )
    E, g = compare.full_vdos( f )
    r = cv_of( E, g, T ) / cvm - 1
    rows = []
    for lo, hi in cp_ranges:
        k = ( lo <= T ) & ( hi >= T )
        rows.append( ( lo, hi, r[k].mean(), r[k].min(), r[k].max(),
                       u[k].min(), u[k].max(),
                       ( cp_minus_cv( T[k] ) / cvm[k] ).mean() ) )
    ts, S = desai_s()
    at = np.asarray( s_at, dtype = float )
    sm = np.interp( at, ts, S ) - gamma * at
    sc = np.array( [ compare.entropy( E, g, t ) for t in at ] )
    # Uncertainty of the entropy, for fully correlated errors of Cp.
    w = cp_unc( T ) * cp / T
    su = w[0] * T[0] + np.concatenate( ( [ 0.0 ], np.cumsum(
        0.5 * ( w[1:] + w[:-1] ) * np.diff( T ) ) ) )
    su = np.interp( at, T, su ) + gamma_err * at
    Tj, cpj, Sj = janaf_ref()
    cvj, _ = lattice( Tj, cpj )
    return { 'rows' : rows, 's' : sc / sm - 1, 'su' : su / sm,
             'dlnE' : compare.softening( E, g, at, sm ),
             'theta0' : compare.theta0_e2( f ), 'T' : T, 'r' : r, 'u' : u,
             'janaf' : ( Tj, cv_of( E, g, Tj ) / cvj - 1,
                         compare.softening( E, g, Tj, Sj, gamma ) ) }

def plot_thermo( plt ):
    # Cv of the curve against the lattice part of the Cp of Desai and of
    # NIST-JANAF (less gamma T and Cp - Cv): Cv/T^3, Cv/Cv(measured)-1 with
    # the uncertainty of Desai, and the change of the phonon energies
    # implied by the entropies less gamma T. Printed: the numbers of the
    # README.
    T, cp = desai_cp()
    cvm, u = lattice( T, cp )
    Tj, cpj, _ = janaf_ref()
    cvj, _ = lattice( Tj, cpj )
    ts, S = desai_s()
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.geomspace( 1, 300, 200 )
    axs[1].fill_between( T, -100 * u, 100 * u, color = '0.85',
                         label = f'uncertainty of {desai_src}' )
    sel = ts >= 20
    nums = {}
    for ( lbl, f ), st in styled():
        E, g = compare.full_vdos( f )
        n = nums[lbl] = thermo_numbers( f )
        axs[0].plot( Tc, 1e3 * cv_of( E, g, Tc ) / Tc**3, label = lbl, **st )
        axs[1].plot( T, 100 * n['r'], marker = 'o', ms = 2.5,
                     label = f'{lbl}, against {desai_src}', **st )
        axs[1].plot( Tj, 100 * n['janaf'][1], 's', ms = 3, mfc = 'none',
                     color = st['color'], label = 'against NIST-JANAF'
                     if lbl == lbl_old else None )
        axs[2].plot( ts[sel], 100 * compare.softening(
            E, g, ts[sel], S[sel], gamma ), marker = 'o', ms = 2.5,
                     label = f'{lbl}, from {desai_src}', **st )
        axs[2].plot( Tj, 100 * n['janaf'][2], 's', ms = 3, mfc = 'none',
                     color = st['color'], label = 'from NIST-JANAF'
                     if lbl == lbl_old else None )
        tm, sm = mauger_s()
        k = tm <= 300
        axs[2].plot( tm[k], 100 * compare.softening( E * m57, g / m57,
                                                     tm[k], sm[k] ), 'D',
                     ms = 3,
                     mfc = 'none', color = st['color'], label = 'from Mauger'
                     ' et al. 2014 (57Fe, NRIXS)' if lbl == lbl_old else None )
    axs[0].plot( T, 1e3 * cvm / T**3, 'ko', ms = 3, label = compare.measured(
        f'{desai_src}, Cp - gamma T - (Cp - Cv)' ) )
    axs[0].plot( Tj, 1e3 * cvj / Tj**3, 'ks', ms = 3, mfc = 'none',
                 label = compare.measured( f'NIST-JANAF {janaf_table},'
                                           ' likewise' ) )
    axs[0].axhline( 1e3 * compare.debye_t3( theta0[0] ),
                    color = 'k', ls = ':', lw = 0.8, label = 'T^3 law of'
                    f' theta_D(0)={theta0[0]:g}({theta0[1]:g})K, {desai_src}' )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Cv / T^3 of the lattice\n[mJ/(K^4 mol)]' )
    axs[1].set_ylabel( 'Cv / Cv(measured) - 1 [%]' )
    axs[1].set_ylim( -30, 30 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 300 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'thermo.svg' )
    print( f'Entropy integrated from {desai_src} at 298.15K: {S[-1]:.3f}'
           f' (printed {s298:g})' )
    print( f'Entropy at 298.15K of NIST-JANAF against {desai_src}:'
           f' {janaf_ref()[2][-2] / S[-1] - 1:+.2%}' )
    print( f'Debye temperature at 0K of {desai_src}: {theta0[0]:g}'
           f'({theta0[1]:g})K' )
    for lbl, n in nums.items():
        print( f'{lbl}:' )
        print( f'Debye temperature at 0K (E^2 law at the first point)'
               f' {n["theta0"]:.1f}K' )
        print( f'| T [K] | Cv / Cv({desai_src}) - 1 | range | uncertainty |'
               ' Cp - Cv |' )
        for lo, hi, m, a, b, e0, e1, c in n['rows']:
            print( f'| {lo:g} to {hi:g} | {100 * m:+.1f}% | {100 * a:+.1f} to'
                   f' {100 * b:+.1f}% | {100 * e0:.1f} to {100 * e1:.1f}% |'
                   f' {100 * c:.2f}% |' )
        print( f'Cv/Cv({desai_src})-1 (uncertainty):', ', '.join(
            f'{t:g}K {100 * x:+.1f}% ({100 * e:.1f}%)' for t, x, e
            in zip( n['T'], n['r'], n['u'], strict = True )
            if t in ( 2, 5, 10, 15, 20, 30, 40, 50, 60, 80, 100, 150, 200,
                      298.15 ) ) )
        print( 'Entropy against Desai less gamma T, S/S-1 (uncertainty) and'
               ' phonon energies:', ', '.join(
                   f'{t:g}K {100 * s:+.1f}% ({100 * e:.1f}%) {100 * d:+.1f}%'
                   for t, s, e, d in zip( s_at, n['s'], n['su'], n['dlnE'],
                                          strict = True ) ) )
        Tj, rj, dj = n['janaf']
        print( 'Against NIST-JANAF less gamma T and Cp - Cv, Cv/Cv-1 and phonon'
               ' energies from S:', ', '.join(
                   f'{t:g}K {100 * x:+.1f}% {100 * y:+.1f}%'
                   for t, x, y in zip( Tj, rj, dj, strict = True ) ) )
    k = ( T >= 40 ) & ( T <= 60 )
    r0 = nums[lbl_old]['r']
    for lbl, n in nums.items():
        if lbl != lbl_old:
            d = ( 1 + n['r'][k] ) / ( 1 + r0[k] ) - 1
            print( f'{lbl}: Cv against {lbl_old} at 40 to 60K'
                   f' {100 * d.min():+.1f} to {100 * d.max():+.1f}%, largest'
                   f' |difference| {100 * abs( d ).max():.1f}%' )
    print( 'Debye temperatures from Cv (K), of the lattice part of'
           f' {desai_src} and of the curves:' )
    k = np.isin( T, ( 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 100, 150, 200 ) )
    th = [ compare.debye_from_cv( T[k], cvm[k] ) ] + [
        compare.debye_from_cv( T[k], cv_of( *compare.full_vdos( f ), T[k] ) )
        for _, f in files() ]
    for i, t in enumerate( T[k] ):
        print( f'  {t:g}K {th[0][i]:.0f}', ' '.join( f'{x[i]:.0f}'
                                                    for x in th[1:] ) )
    print( 'Cp - Cv at 100, 200, 298.15K:', ', '.join(
        f'{x:.3f} J/(K mol) ({x / c:.2%})' for x, c in zip(
            cp_minus_cv( [ 100, 200, 298.15 ] ),
            np.interp( [ 100, 200, 298.15 ], T, cp ), strict = True ) ) )

def plot_msd( plt ):
    T = np.linspace( 2, 600, 120 )
    b, db = butt()
    k = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, f ), st in styled():
        m = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd for t in T ]
        ax.plot( T, m, label = lbl, **st )
        m293 = NC.createInfo( f'{f};temp=293K' ).atominfos[0].msd
        m20 = NC.createInfo( f'{f};temp=20K' ).atominfos[0].msd
        print( f'{lbl}: msd at 293K {m293:.5f} Aa^2 (B {k * m293:.3f}'
               f' Aa^2): {m293 / ( b / k ) - 1:+.1%} against Butt et al.'
               f' ({b / k:.5f}, {( k * m293 - b ) / db:+.1f} sigma),'
               f' {m293 / sears_msd( 293 ) - 1:+.1%} against Sears and'
               f' Shelley ({sears_msd( 293 ):.5f}); at 20K {m20:.5f}, Sears'
               f' and Shelley {sears_msd( 20 ):.5f}'
               f' ({m20 / sears_msd( 20 ) - 1:+.1%})' )
        x = [ NC.load( f'{f};temp=293K;comp=bragg;vdoslux=3' )
              .scatter.xsect( wl = wl ) for wl in ( 1.0, 2.0 ) ]
        print( f'  Bragg cross section at 293K: {x[0]:.4f} barn (1 Aa),'
               f' {x[1]:.4f} barn (2 Aa)' )
    ts = np.array( [ 20, 50, 100, 150, 200, 293, 400, 500, 600 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C4', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (calculated)' )
    ax.errorbar( [ 293 ], [ b / k ], [ db / k ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={b:g}({db:g}) Aa^2, Butt et '
                                           'al. 1988' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 600 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

# Directions of the phonons measured by Abou-Helal (Tables 3 and 4), as
# named in ncrystal-datalib: q = start + x vector (units 2pi/a), the
# largest x, the direction as printed in the tables, and the branches.
# Along the symmetry directions from Gamma each branch has a fixed
# polarisation (an eigenvector of the dynamical matrix by symmetry,
# checked). Along H-N and N-P-N only [1,-1,0] is such: the other two
# branches are those of the dynamical matrix on [1,1,0] and [0,0,1],
# 'lower' and 'upper' (they do not cross), or along N-P-N the one that
# starts and ends with [0,0,1] at N ('sym', the lower one up to P at x=0.5,
# the upper one after it, as q and (1/2,1/2,1-x) are related by symmetry).
directions = {
    'Gamma-H' : ( ( 0, 0, 0 ), ( 1, 0, 0 ), 1.0, '[x00]',
                  ( ( 'L', ( 1, 0, 0 ) ), ( 'T', ( 0, 1, 0 ) ) ) ),
    'Gamma-N' : ( ( 0, 0, 0 ), ( 1, 1, 0 ), 0.5, '[xx0]',
                  ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                    ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-P-H' : ( ( 0, 0, 0 ), ( 1, 1, 1 ), 1.0, '[xxx]',
                    ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ),
    'H-N' : ( ( 0, 0, 1 ), ( 1, 1, 0 ), 0.5, '[xx1]',
              ( ( 'Lambda', 'lower' ), ( 'Pi2', 'upper' ),
                ( 'Pi1', ( 1, -1, 0 ) ) ) ),
    'N-P-N' : ( ( 0.5, 0.5, 0 ), ( 0, 0, 1 ), 1.0, '[1/2 1/2 x]',
                ( ( 'Lambda', 'sym' ), ( 'Pi', ( 1, -1, 0 ) ),
                  ( 'Lambda2', 'other' ) ) ) }

def abouhelal( tables = ( 'abouhelal1967_table3.csv',
                          'abouhelal1967_table4.csv' ) ):
    # Phonons measured by Abou-Helal (Tables 3 and 4, or those of tables):
    # {(direction, branch): (x, nu, err)} (THz).
    res = {}
    names = { v[3] : k for k, v in directions.items() }
    for t in tables:
        for r in table( t ):
            res.setdefault( ( names[r['direction']], r['branch'] ), [] ).append(
                [ float( r[k] ) for k in ( 'x', 'nu_THz', 'err_THz' ) ] )
    return { k : tuple( np.array( sorted( v ) ).T ) for k, v in res.items() }

def branches( shells, name, x ):
    # Energies (meV) of the branches of a force constant model along a
    # direction at x: {label: array}.
    q0, v, _, _, pol = directions[name]
    rs, phis = bvk.neighbours( shells )
    q = np.asarray( q0, dtype = float ) + np.outer( x, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    P = np.array( [ [ 1, 1, 0 ], [ 0, 0, np.sqrt( 2 ) ] ] ).T / np.sqrt( 2 )
    blk = np.linalg.eigvalsh( np.einsum( 'ia,qij,jb->qab', P, D, P ) )
    res = {}
    for lbl, p in pol:
        if isinstance( p, str ):
            if p == 'sym':
                lam = np.where( x <= 0.5, blk[:, 0], blk[:, 1] )
            elif p == 'other':
                lam = np.where( x <= 0.5, blk[:, 1], blk[:, 0] )
            else:
                lam = blk[:, int( p == 'upper' )]
        else:
            e = np.array( p, dtype = float ) / np.linalg.norm( p )
            De = D @ e
            lam = De @ e
            assert np.allclose( De, np.outer( lam, e ),
                                atol = 1e-9 * abs( D ).max() )
        res[lbl] = bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV
    return res

def models():
    # Label and key of produce.shells of each candidate with force
    # constants.
    return ( ( lbl_mink, 'minkiewicz' ), ( lbl_abou, 'abouhelal' ),
             ( lbl_maug, key_maug ) )

def plot_dispersion( plt ):
    # Branches of the force constants against the frequencies measured by
    # Abou-Helal. Printed: rms of calculated/measured-1, by branch, and the
    # largest value.
    meas = abouhelal()
    lbls = [ m[0] for m in models() ]
    fig, axs = plt.subplots( 1, 5, figsize = ( 8.4, 4.2 ), sharey = True,
                             layout = 'constrained', width_ratios = (
                                 1.0, 0.6, 1.0, 0.6, 1.0 ) )
    for ax, ( name, ( _, _, xmax, _, _ ) ) in zip( axs, directions.items(),
                                                   strict = True ):
        x = np.linspace( 0, xmax, 201 )
        for ( lbl, key ), st in zip( models(), compare.styles( lbls ),
                                     strict = True ):
            for i, y in enumerate( branches( produce.shells( key ), name,
                                             x ).values() ):
                ax.plot( x, y / THZ, label = lbl if i == 0 else None, **st )
        first = True
        for ( n, _ ), ( xm, y, dy ) in meas.items():
            if n == name:
                ax.errorbar( xm, y, dy, fmt = 'o', ms = 2.5, color = 'k',
                             mfc = 'none', mew = 0.7, elinewidth = 0.6,
                             label = compare.measured(
                                 'Abou-Helal 1967, room temperature' )
                             if first else None )
                first = False
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'x' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 10 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 1, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for lbl, key in models():
        r = { k : branches( produce.shells( key ), k[0], xm )[k[1]] / THZ
              / y - 1 for k, ( xm, y, _ ) in meas.items() }
        a = np.concatenate( list( r.values() ) )
        print( f'{lbl}: calculated/Abou-Helal-1 rms'
               f' {100 * np.sqrt( ( a**2 ).mean() ):.1f}% mean'
               f' {100 * a.mean():+.1f}% largest'
               f' {100 * a[np.argmax( abs( a ) )]:+.1f}% ({len( a )}'
               ' points);', ' '.join(
                   f'{b} {n} {100 * np.sqrt( ( v**2 ).mean() ):.1f}%'
                   for ( n, b ), v in r.items() ) )
        print( '  zone boundary (THz): H', ' '.join(
            f'{v:.2f}' for v in bvk.energies( produce.shells( key ), mass,
                                              [ ( 1, 0, 0 ) ] )[0] / THZ ),
            ', N', ' '.join( f'{v:.2f}' for v in bvk.energies(
                produce.shells( key ), mass, [ ( 0.5, 0.5, 0 ) ] )[0] / THZ ),
            ', P', ' '.join( f'{v:.2f}' for v in bvk.energies(
                produce.shells( key ), mass, [ ( 0.5, 0.5, 0.5 ) ] )[0]
                              / THZ ) )
        Ew = produce.model( key )
        print( f'  msd at 293.15K on the mesh {bvk.msd( Ew, mass, 293.15 ):.5f}'
               ' Aa^2' )
    e = np.concatenate( [ d / y for _, y, d in meas.values() ] )
    print( f'Abou-Helal: median error {100 * np.median( e ):.1f}% of the'
           ' frequency' )

def exfor_data( s ):
    # Energies (eV), cross sections (barn) and temperature (K) of an EXFOR
    # subentry in input/.
    E, xs, _ = compare.exfor( s )
    return E, xs, compare.exfor_temperature( s )

def exfor_ratios():
    # Median ratio of the EXFOR data to the file (at the temperature of the
    # data, if given), in ranges of energy.
    f = files()[0][1]
    for s in exfor:
        E, xs, t = exfor_data( s )
        m = NC.load( f'{f};temp={t}K' )
        ok = np.isfinite( xs ) & ( E > 0 )
        r = xs[ok] / ( m.scatter.xsect( ekin = E[ok] )
                       + m.absorption.xsect( ekin = E[ok] ) )
        Eo = E[ok]
        parts = []
        for lo, hi in ( ( 1e-9, 5e-3 ), ( 5e-3, 0.1 ), ( 0.1, 1.0 ),
                        ( 1.0, 10.0 ), ( 10.0, 30.0 ) ):
            k = ( Eo >= lo ) & ( Eo < hi )
            if k.any():
                parts.append( f'{lo:g}-{hi:g} eV {np.median( r[k] ):.3f} '
                              f'({k.sum()}, {r[k].min():.3f}-'
                              f'{r[k].max():.3f})' )
        print( f'EXFOR {s} ({t:g}K, {Eo.min():.3g}-{Eo.max():.3g} eV): '
               'data/file', ', '.join( parts ) )

def summary():
    f = files()[0][1]
    for t in ( 293.15, 20 ):
        info = NC.createInfo( f'{f};temp={t}K' )
        ai = info.atominfos[0]
        print( f'density {info.density:.4f} g/cm3, msd at {t}K '
               f'{ai.msd:.5f} Aa^2, Debye temperature '
               f'{ai.debyeTemperature:.1f}K' )

validation = """\
# Validation of Fe_sg229_Iron-alpha.ncmat against measured total cross
# sections, Debye-Waller factor, phonon dispersion and phonon spectra, and
# evaluated heat capacities and entropies.

[[datafile]]
file = "Fe_sg229_Iron-alpha_minkiewicz.ncmat"
label = "force constants of Minkiewicz et al."
reason = "Phonon spectrum of the fifth neighbour force constants that \
Minkiewicz et al. 1967 fitted to the phonons they measured at room \
temperature (as quoted by Dornes et al. 2019), from which the curve of \
Fe_sg229_Iron-alpha.ncmat was digitised. It confirms the curve: heat \
capacity within 0.6% at 40 to 60 K and within 1% from 30 to 298 K, mean \
squared displacement at 293 K 0.5% smaller. Its Debye temperature at 0 K is \
466 K (465(3) K of Desai 1986, 458 K of the curve, extended as E^2 below \
10.4 meV), but its heat capacity is as far above the measured one at 40 to \
60 K (14 to 19%)."
extra = true

[[datafile]]
file = "Fe_sg229_Iron-alpha_abouhelal.ncmat"
label = "force constants of Abou-Helal"
reason = "Phonon spectrum of the fifth neighbour force constants that \
Abou-Helal 1967 fitted to the phonons he measured at room temperature \
(within 1.6% rms of them, those of Minkiewicz et al. 2.2%): heat capacity \
as far above the measured one at 40 to 60 K (15 to 18%), a Debye \
temperature at 0 K of 489 K (465(3) K of Desai 1986), and a mean squared \
displacement at 293 K 2.3% smaller than that of Fe_sg229_Iron-alpha.ncmat, \
5.0% below the measured B of Butt et al. 1988."
extra = true

[[datafile]]
file = "Fe_sg229_Iron-alpha_mauger30K.ncmat"
label = "force constants of Mauger et al., 30 K"
reason = "Phonon spectrum of the force constants that Mauger et al. 2014 \
fitted to the spectrum of 57Fe they measured by nuclear resonant inelastic \
X-ray scattering at 30 K (first and second neighbours, the others fixed to \
those of Minkiewicz et al. 1967). Phonons 3.2% stiffer on average than those \
of Fe_sg229_Iron-alpha.ncmat. Its heat capacity is 2 to 6% above the \
measured one at 40 to 60 K (14 to 18% for Fe_sg229_Iron-alpha.ncmat), but \
10 to 13% below it at 15 to 30 K, and its Debye temperature at 0 K is 492 K \
(465(3) K of Desai 1986). Its branches are 3.9% above the phonons measured \
at room temperature on average, and its mean squared displacement at 293 K \
is 10.6% below the measured one, as expected for phonons of 30 K."
extra = true

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
comment = "Coherent elastic (Bragg) scattering makes up most of the cross \
section of iron below 0.1 eV (10.3 of 14.1 barn at 1.8 Aa wavelength). Below \
the Bragg cut-off at 4.06 Aa (5.0 meV) absorption, inelastic and incoherent \
scattering remain. Harvey et al. 1982 (a solid piece) are 1.4% higher from \
0.1 to 1 eV and 2.2% higher from 1 to 5.7 eV (medians). In the Bragg region \
their median is 8% lower than the curve, that of Vinhas et al. 1967 (powder \
of 1 micron grains) 3 to 7% higher, and that of Santisteban et al. 2001 \
(powder) 1.3% higher: the heights of the Bragg edges depend on texture and \
extinction in the samples. Vinhas et al. agree within 0.1% from 50 to 145 \
meV and are 1.3% higher below the cut-off. Magnetic Bragg scattering (about \
8% of the (110) peak) is not modelled. On request: Havens and Rainwater 1951 \
(read from a figure, 4.5% higher in the Bragg region), and Palevsky and \
Hughes 1953 at 300 K (within 0.7% below the cut-off, shown in the plot below \
the Bragg cut-off)."

[[plot.data]]
exfor = "13733005"

[[plot.data]]
exfor = "11714003"
extra = true

[[plot.data]]
exfor = "11732014"
extra = true

[[plot.data]]
exfor = "11732016"
extra = true

[[plot.data]]
exfor = "30177002"


[[plot.data]]
literature = "santisteban2001_fe"

[[plot]]
kind = "total_xs"
title = "below the Bragg cut-off, 100 and 300 K"
cfg = ["temp=100K", "temp=300K"]
extra_cfg = ["temp=1100K"]
comment = "Palevsky and Hughes 1953 measured iron below the Bragg cut-off at \
100, 300 and 1100 K. At 100 and 300 K they are 1.4% above and 0.7% below the \
curves (medians). At 1100 K, above the Curie point (1042 K), they lie about \
19% above the curve (11 to 23%), largely from the paramagnetic scattering, \
which is not modelled (nor the scattering by spin waves at lower \
temperatures): shown on request. The softening of the phonons measured by \
Mauger et al. 2014 at 1100 K would raise the curve by 3 to 5%."

[[plot.data]]
exfor = "11714004"

[[plot.data]]
exfor = "11714003"

[[plot.data]]
exfor = "11714002"
extra = true

[[plot]]
kind = "total_xs"
title = "293 to 973 K"
cfg = ["temp=293K", "temp=773K", "temp=973K"]
extra_cfg = ["temp=573K", "temp=673K", "temp=873K", "temp=923K", "temp=1023K",
             "temp=1073K", "temp=1143K"]
comment = "Sato et al. 2023 measured iron powder from 293 to 1143 K by \
wavelength-resolved transmission. Below the Bragg cut-off they are 4 to 9% \
higher than the curves from 293 to 973 K, and 12% at 1023 K, as the magnetic \
scattering, which is not modelled, grows towards the Curie point (1042 K). \
Above it, at 1073 and 1143 K, they lie 17 and 14% above the curves: shown on \
request, with the other temperatures. In the Bragg region they are 6 to 8% \
lower at all temperatures (medians)."
xmin = 0.002
xmax = 0.1

[[plot.data]]
literature = "sato2023_fe"
extra_temperatures = [573, 673, 873, 923, 1023, 1073, 1143]

[[plot]]
kind = "total_xs"
title = "resonances, 174 eV to 335 keV"
cfg = [""]
comment = "Above about 100 eV the resonances of iron shape the cross \
section. NCrystal does not model them: it gives the scattering of the free \
atoms and an absorption proportional to 1/v, together 11.2 barn over the \
plot range. Havens and Rainwater 1951 measured 17 energies from 174 eV to \
335 keV: within 2% of that at 174 and 225 eV, 17% lower at 197 eV, 5 to 24% \
higher at 260 to 430 eV, and 16 to 61% lower from 0.5 to 335 keV."
xmin = 100
xmax = 5e5

[[plot.data]]
exfor = "11732002"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Recommended heat capacities of Desai 1986 (an evaluation of \
calorimetry, 1 to 298 K, uncertainty 3% below 10 K and 1.5% above) and of \
NIST-JANAF (from 100 K, on request), less the electronic part (gamma = \
4.942(110) mJ/(K^2 mol), Desai 1986). The spin-wave heat capacity of iron is \
not separated in these values (below 5 K Desai gives gamma T + beta T^3) and \
is left in. Fe_sg229_Iron-alpha.ncmat is 14 to 18% above Cp - gamma T at 40 to \
60 K, 5% at 80 K and 2.6% at 100 K, beyond the uncertainty of this single \
evaluation (1.7%), which lists measurements deviating from it by up to 26% \
below 140 K. A harmonic Cv can not exceed Cp, so if the evaluation holds, the \
curve has too many phonons below about 20 meV. Its Debye temperature at 0 K is \
458 K, against 465(3) K of Desai 1986. Below 15 K the uncertainty of gamma is \
too large to judge the lattice part. At 298 K the curve is 4.2% below Cp - \
gamma T, where Cp - Cv (1.7%, from the thermal expansion and bulk modulus) and \
the magnetic part add to Cp. The spectra of the force constants fitted to the \
phonons measured at room temperature by Minkiewicz et al. 1967 and by \
Abou-Helal 1967 (on request) give the same excess at 40 to 60 K, within 0.6 \
and 0.9%. Force constants that Mauger et al. 2014 fitted to phonon spectra \
measured at 30 to 130 K give 2 to 10% at 40 to 60 K (-0.4 to +4.7% for their \
fit with four neighbour shells at 30 K), those at 298 to 300 K 9 to 17%: the \
phonons of iron are stiffer at low temperatures, which explains part of the \
excess only. The spectrum of the fit at 30 K (on request) is 2 to 6% above at \
40 to 60 K, but 10 to 13% below at 15 to 30 K."
xmin = 1
xmax = 300

[[plot.data]]
literature = "desai1986_fe"
gamma = [4.832e-3, 5.052e-3]
gamma_reference = "10.1063/1.555761"

[[plot.data]]
literature = "janaf_fe004_fe"
extra = true
gamma = [4.832e-3, 5.052e-3]
gamma_reference = "10.1063/1.555761"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropies integrated from the heat capacities of Desai 1986 \
(27.088 J/(K mol) at 298.15 K, 27.085(80) printed there) and of NIST-JANAF \
(on request, 0.9% higher at 298.15 K), less the electronic part. The \
entropy of Fe_sg229_Iron-alpha.ncmat is 12% too high at 50 K and 8% at 100 \
K (uncertainty about 2%). The entropies of Desai 1986 imply phonon energies \
3.8% higher than those of the curve at 100 K, 2.4% at 200 K and 1.0% at 298 \
K, those of NIST-JANAF 2.4% at 100 K, 1.4% at 200 K and equal at 298 K (the \
magnetic part of the entropy is not separated). The phonon spectra of 57Fe \
measured by Mauger et al. 2014 (not shown, another isotope) give entropies \
7% (50 K) and 3% (130 K) lower than the curve with the mass of 57Fe, and \
within 0.5% at 298 to 300 K. Their spectra from 510 to 1180 K imply phonon \
energies 2 to 19% below those of the curve, which is harmonic."
xmin = 2
xmax = 300

[[plot.data]]
literature = "desai1986_fe_entropy"
gamma = [4.832e-3, 5.052e-3]
gamma_reference = "10.1063/1.555761"

[[plot.data]]
literature = "janaf_fe004_fe_entropy"
extra = true
gamma = [4.832e-3, 5.052e-3]
gamma_reference = "10.1063/1.555761"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "B = 0.35(1) Aa^2 of Butt et al. 1988 at 293 K is 2.9% higher than \
that of Fe_sg229_Iron-alpha.ncmat (0.340 Aa^2), within its error. The model \
of Sears and Shelley 1991, fitted to the phonon spectrum of Minkiewicz et al. \
1967 (the source of the curve of Fe_sg229_Iron-alpha.ncmat), is 1.1% lower \
at 293 K. The force constants of Minkiewicz et al. 1967 and of Abou-Helal \
1967 (on request) give 0.5 and 2.3% less than the curve at 293 K."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_fe"
element = "Fe"

[[plot.data]]
literature = "sears1991_fe"
element = "Fe"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
comment = "Spectra of 57Fe measured by Mauger et al. 2014 (nuclear resonant \
inelastic X-ray scattering, digitised from a figure), with the energies of \
57Fe, 0.9% below those of natural iron, the resolution of 2.3 meV not \
removed, and below 4 meV an extrapolation. With its energies so lowered and \
broadened by the resolution, the curve of Fe_sg229_Iron-alpha.ncmat is \
within 1.6 to 3.6% (rms, of the highest value) of the four spectra at 298 \
to 300 K, which differ by 1.9 to 4.8% among themselves, and their mean \
energies are 0.2% below to 1.3% above that of the curve. The spectra at 30 \
to 130 K (on request) have mean energies 1.9 to 3.1% above it and the \
longitudinal peak 0.7 to 1.1 meV higher: iron is stiffer when cold. Those \
at 773 and 1180 K (on request) show the softening at high temperatures."

[[plot.data]]
literature = "mauger2014_fe"
element = "Fe"
extra_temperatures = [30, 50, 130, 773, 1180]

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-H", "Gamma-N", "Gamma-P-H", "H-N", "N-P-N"]
comment = "Measured at room temperature by Abou-Helal 1967 (triple axis \
spectrometers at Chalk River and McMaster University), against the \
branches of the force constants of Minkiewicz et al. 1967, from whose \
spectrum the curve of Fe_sg229_Iron-alpha.ncmat was digitised (within 2.2% \
rms, 4.9% for T1 along [x,x,0], too low at small x), and on request those \
Abou-Helal fitted to his data (1.6% rms). x is along [x,0,0], [x,x,0] and \
[x,x,x] from Gamma, along [x,x,1] from H and along [1/2,1/2,x] from N, in \
reciprocal units of the cubic cell (H at (1,0,0), N at (1/2,1/2,0), P at \
(1/2,1/2,1/2)). Table 3 of Abou-Helal does not label the two columns of \
[x,0,0], [x,x,0] and [x,x,x] as longitudinal or transverse: the lower one \
at small x is taken as transverse (T2 along [x,x,0], T1 being measured \
separately)."

[[plot.data]]
literature = "abouhelal1967_fe"

[[plot.data]]
literature = "minkiewicz1967_fe_bvk"
line = true
line_reason = "Each branch is computed from the force constants at steps \
of 0.01 in x, smooth by construction."
branch_reason = "Branches are labelled by their polarisation where \
symmetry fixes it (checked as eigenvectors of the dynamical matrix): L \
along the wave vector, T across it (two equal branches along [x,0,0] and \
[x,x,x]), T1 along [1,-1,0] and T2 along [0,0,1] for [x,x,0]. Along [x,x,1] \
and [1/2,1/2,x] the branch polarised along [1,-1,0] is Pi1 and Pi, and the \
other two mix [1,1,0] and [0,0,1]: Lambda and Pi2 (the lower and upper one) \
along [x,x,1], and along [1/2,1/2,x] Lambda the one polarised along [0,0,1] \
at both ends, Lambda2 the other. Lambda, Pi and Pi2 are the labels of \
Abou-Helal 1967, matched by the energies (within 1.4% rms)."
vdos_of_datafile = "Fe_sg229_Iron-alpha_minkiewicz.ncmat"

[[plot.data]]
literature = "abouhelal1967_fe_bvk"
line = true
line_reason = "Each branch is computed from the force constants at steps \
of 0.01 in x, smooth by construction."
branch_reason = "As for the force constants of Minkiewicz et al.: \
polarisations fixed by symmetry where they are, else the lower and upper \
of the two mixed branches, and the labels of Abou-Helal 1967 matched by \
the energies (within 1.3% rms)."
vdos_of_datafile = "Fe_sg229_Iron-alpha_abouhelal.ncmat"
extra = true

# EXFOR data which is not used:
# - 31794002 and 31794003 (Vinhas et al. 1981): as coded in EXFOR, a
#   factor of 9 to 12 below all other data. Read as wavelengths (Aa) in the
#   EN column and cross sections in units of 10 barn, their medians are
#   1.005 and 1.058 of the curve: coding errors, left out until corrected.
"""
def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def r4( v ):
    return [ float( f'{x:.4g}' ) for x in v ]

def export_thermo():
    # Heat capacity and entropy: the recommended values of Desai (the
    # entropy integrated from them) and NIST-JANAF from 100K.
    T, cp = desai_cp( 0.0 )
    ts, S = desai_s()
    r = ref( [ 'P.D.Desai' ], desai_title, 'Journal of Physical and Chemical'
             f' Reference Data {desai_pub}', desai_year, desai_doi )
    compare.export_literature(
        desai_id, r, f'Heat capacity Cp of {name} from {T[0]:g} to 298.15 K,'
        f' the recommended values of {desai_where} of the publication (with'
        ' the electronic part), from an evaluation of calorimetry, so shown'
        f' as calculated. {desai_note} Uncertainties as stated there: 3%'
        ' below 10 K, 1.5% from 10 to 298.15 K.', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp,
            'cp_err_J_per_K_mol' : r4( cp_unc( T ) * cp ) } ],
        calculated = True )
    compare.export_literature(
        f'{desai_id}_entropy', r, f'Entropy of {name} from {T[0]:g} to'
        f' 298.15 K, integrated from the recommended heat capacities of'
        f' {desai_where} of the publication (trapezoids of Cp/T, from gamma T'
        f' + beta T^3 at {T[0]:g} K with the gamma and Debye temperature at 0'
        f' K recommended there): {S[-1]:.3f} J/(K mol) at 298.15 K against'
        f' {s298:g} J/(K mol) printed there.', 'entropy',
        [ { 'temperatures_K' : ts, 's_J_per_K_mol' : r4( S ) } ],
        calculated = True )
    T, cp, S = janaf_ref()
    r = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
             f' Edition, table {janaf_table} ({name}, crystal)',
             'Journal of Physical and Chemical Reference Data, Monograph'
             ' 9 (1998)', 1998, '10.18434/T42S31' )
    what = ( f'of {name} from 100 to 298.15 K, from table {janaf_table}'
             ' of NIST-JANAF. An evaluation of calorimetry, so shown as'
             ' calculated.' )
    jid = f'janaf_{janaf_table.replace( "-", "" ).lower()}_{el.lower()}'
    for ident, q, k, v, w in (
            ( jid, 'heat_capacity', 'cp_J_per_K_mol', cp, 'Heat capacity' ),
            ( f'{jid}_entropy', 'entropy', 's_J_per_K_mol', S, 'Entropy' ) ):
        compare.export_literature(
            ident, r, f'{w} {what}', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def export_dw():
    # Debye-Waller factors: recommended by Butt et al. 1988, and the model
    # of Sears and Shelley 1991.
    b, db = butt()
    compare.export_literature(
        f'butt1988_{el.lower()}', ref(
            [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis', 'G.Heger' ],
            'Compilation of temperature factors of cubic elements',
            'Acta Crystallographica A44 (1988) 396-398', 1988,
            '10.1107/S0108767387011929' ),
        f'Debye-Waller factor of {name} at 293 K, the value recommended in'
        ' Table 1 of the publication, an average of the X-ray and neutron'
        ' diffraction measurements of its Table 2.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b ],
                              'b_err_AA2' : [ db ] } ] )
    s = table( 'sears1991_tables.csv' )[0]
    ts = np.array( [ 10, 20, 50, 77, 100, 150, 200, 293, 400, 600, 800,
                     1000 ], dtype = float )
    b293 = 8 * np.pi**2 * float( sears_msd( 293.0 ) )
    compare.export_literature(
        f'sears1991_{el.lower()}', ref(
            [ 'V.F.Sears', 'S.A.Shelley' ], 'Debye-Waller factor for'
            ' elemental crystals', 'Acta Crystallographica A47 (1991)'
            ' 441-446', 1991, '10.1107/S0108767391002970' ),
        f'Debye-Waller factor B of {name} from the model of the publication'
        ' (eqs. 14 and 15, with f_-1 + (pi^2/3) alpha y^2 below T = 0.2'
        f' T_m), with the coefficients of its Table 1 for {el} (nu_m'
        f' {s["nu_m_THz"]} THz, T_m {s["T_m_K"]} K, alpha {s["alpha"]},'
        f' f_-2 {s["f_m2"]}, f_-1 {s["f_m1"]}, f_2 {s["f_2"]}), fitted to'
        f' the phonon spectrum of {sears_dos}. Calculated from these'
        f' coefficients at the temperatures given (B = {b293:.3f} Aa^2 at'
        f' 293 K, {s["B293_model"]} in Table 2 of the publication).',
        'debye_waller_b', [ { 'temperatures_K' : ts, 'b_AA2' : r4(
            8 * np.pi**2 * sears_msd( ts ) ) } ], calculated = True )

def export_dispersion():
    # Phonon frequencies measured by Abou-Helal (a series for each table and
    # branch), and the branches of the force constants of Minkiewicz et al.
    # and of Abou-Helal.
    tref = ref( [ 'H.E.Abou-Helal' ], 'Neutron scattering studies of lattice'
                ' vibrations in b.c.c. metals', 'M.Sc. thesis, McMaster'
                ' University (1967)', 1967, url = thesis_url )
    series = []
    for t in ( 'abouhelal1967_table3.csv', 'abouhelal1967_table4.csv' ):
        for ( n, b ), ( x, y, dy ) in abouhelal( ( t, ) ).items():
            series.append( { 'temperature_K' : 295.0, 'direction' : n,
                             'branch' : b, 'xi' : x,
                             'frequency_THz' : y, 'frequency_err_THz' : dy } )
    compare.export_literature(
        'abouhelal1967_fe', tref, 'Phonon frequencies of bcc iron at room'
        ' temperature (taken as 295 K), measured by inelastic neutron'
        ' scattering on triple axis spectrometers at Chalk River (Table 3 of'
        ' the publication) and McMaster University (Table 4), along [x,0,0],'
        ' [x,x,0], [x,x,x], [x,x,1] and [1/2,1/2,x] in reciprocal units of'
        ' the cubic cell, with the branch labels printed there. The'
        ' longitudinal or transverse labels of the two columns of [x,0,0],'
        ' [x,x,0] and [x,x,x] of Table 3 are not printed: the lower one at'
        ' small x is taken as transverse. The series of Table 4 (T1 along'
        ' [x,x,0] and T along [x,0,0], from x=0.0625) follow those of'
        ' Table 3.', 'dispersion', series )
    mref = ref( [ 'V.J.Minkiewicz', 'G.Shirane', 'R.Nathans' ], 'Phonon'
                ' dispersion relation for iron', 'Physical Review 162 (1967)'
                ' 528-531', 1967, '10.1103/PhysRev.162.528' )
    for ident, reference, key, what in (
            ( 'minkiewicz1967_fe_bvk', mref, 'minkiewicz', 'the fifth'
              ' neighbour Born-von Karman model fitted by Minkiewicz et al.'
              ' to the phonons they measured at room temperature (force'
              ' constants as quoted in Extended Data Table 1 of C. Dornes et'
              ' al., Nature 565 (2019) 209,'
              ' https://doi.org/10.1038/s41586-018-0822-7)' ),
            ( 'abouhelal1967_fe_bvk', tref, 'abouhelal', 'the fifth'
              ' neighbour Born-von Karman model fitted by Abou-Helal to the'
              ' phonons he measured at room temperature (force constants of'
              ' Table 5 of the publication)' ) ):
        series = []
        for name, ( _, _, xmax, _, _ ) in directions.items():
            x = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100, 2 )
            br = branches( produce.shells( key ), name, x )
            series += [ { 'temperature_K' : 295.0, 'direction' : name,
                          'branch' : lbl, 'xi' : [ float( v ) for v in x ],
                          'energy_meV' : r4( y ) } for lbl, y in br.items() ]
        compare.export_literature(
            ident, reference, f'Phonon branches of bcc iron calculated from'
            f' {what}, along [x,0,0], [x,x,0] and [x,x,x] from Gamma, [x,x,1]'
            ' from H and [1/2,1/2,x] from N, in reciprocal units of the cubic'
            ' cell, at steps of 0.01 in x.', 'dispersion', series,
            calculated = True )

def export_nrixs():
    # The phonon spectra of Mauger et al. at room temperature and below, and
    # at 773 and 1180K (energies above 0, as digitised).
    d = nrixs()
    series = []
    for s in nrixs_cold + nrixs_rt + nrixs_extra:
        t, E, g = d[s]
        k = E > 0
        series.append( { 'temperature_K' : t, 'energy_meV' : r4( E[k] ),
                         'dos' : r4( g[k] ) } )
    compare.export_literature(
        'mauger2014_fe', ref(
            [ 'L.Mauger', 'M.S.Lucas', 'J.A.Munoz', 'S.J.Tracy', 'M.Kresch',
              'Y.Xiao', 'P.Chow', 'B.Fultz' ], 'Nonharmonic phonons in'
            ' alpha-iron at high temperatures', 'Physical Review B 90 (2014)'
            ' 064303', 2014, '10.1103/PhysRevB.90.064303' ),
        'Phonon density of states of bcc 57Fe (foil, 95% enriched) measured'
        ' by nuclear resonant inelastic X-ray scattering at 30, 50 and 130 K,'
        ' four times at 298 to 300 K, and at 773 and 1180 K (temperatures'
        ' within 20 K), with the energies of 57Fe: those of natural iron are'
        ' 0.9% higher. The resolution (2.3 meV FWHM) is not removed, and'
        ' below 4 meV the spectra are an extrapolation where the elastic peak'
        ' was removed. Extracted from the vector graphics of Fig. 1 of the'
        ' publication, each spectrum normalised over 0 to 50 meV. Their'
        ' harmonic entropies agree with those tabulated in the Supplemental'
        ' Material within 0.016 k_B per atom from 30 to 300 K.', 'dos',
        series,
        internal_note = 'Vertices of the curves from the PDF, see'
        ' input/mauger2014_fig1.csv of the Fe_sg229_Iron-alpha material.' )

def datalib():
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    compare.export_validation( fn, validation )
    export_thermo()
    export_nrixs()
    export_dw()
    export_dispersion()
    for f in ( fn_mink, fn_abou, fn_maug ):
        compare.export_datafile( f )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo( plt )
    plot_msd( plt )
    plot_dispersion( plt )
    plot_nrixs( plt )
    mauger_numbers()
    softening_below_cutoff()
    elastic_constants()
    nrixs_numbers()
    exfor_ratios()
    summary()
    datalib()

if __name__ == '__main__':
    main()
