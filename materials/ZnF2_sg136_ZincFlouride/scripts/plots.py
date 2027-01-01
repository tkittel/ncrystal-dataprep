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



# Plots for the README: Bragg cross sections of the structures and of the
# uij compared, VDOS curves (also per principal axis of the displacements),
# heat capacity and entropy against Stout and Catalano (1955), msd against
# X-ray diffraction and 67Zn Moessbauer spectroscopy, the frequencies at
# Gamma and the sound velocities against Raman and infrared frequencies and
# elastic constants, and total cross sections. Printed: the checks behind
# the README (uij, element data against EXFOR, zone centre, Cp-Cv). Also
# the files for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import (
    BETA_300,
    elastic,
    fn,
    fn_mp,
    fn_pdb,
    fractions,
    infrared,
    ir_calc,
    ir_labels,
    reuss,
)

from ncdataprep import compare, matutils, plots, review

elements = ( 'Zn', 'F' )
OLD = compare.old( 'phonondb 2018 and OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-1873, scaled to Cp and Raman' )
PDB = compare.candidate( 'phonondb mp-1873 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-1873 (pheasy)' )
directions = ( 'Gamma-M', 'Gamma-X', 'Gamma-Z' )
# Wave vectors at xi=1 (reciprocal lattice units) of the directions, and
# the directions of the sound velocities (propagation, polarisation,
# elastic constant combination as rho v^2).
dir_vectors = { 'Gamma-M' : [ 1, 1, 0 ], 'Gamma-X' : [ 1, 0, 0 ],
                'Gamma-Z' : [ 0, 0, 1 ] }
SOUND = ( ( '[001]', '[001]', 'Gamma-Z', { 'C33' : 1 } ),
          ( '[001]', '[100]', 'Gamma-Z', { 'C44' : 1 } ),
          ( '[100]', '[100]', 'Gamma-X', { 'C11' : 1 } ),
          ( '[100]', '[001]', 'Gamma-X', { 'C44' : 1 } ),
          ( '[100]', '[010]', 'Gamma-X', { 'C66' : 1 } ),
          ( '[110]', '[110]', 'Gamma-M', { 'C11' : 0.5, 'C12' : 0.5,
                                           'C66' : 1 } ),
          ( '[110]', '[1-10]', 'Gamma-M', { 'C11' : 0.5, 'C12' : -0.5 } ),
          ( '[110]', '[001]', 'Gamma-M', { 'C44' : 1 } ) )
EV_PER_THZ = 4.135667696e-3
HBARC = 1973.269804   # eV Aa
HB2M = 2.0901e-3      # hbar^2/(2 u), eV Aa^2
KB = 8.617333262e-5   # eV/K
uij_comps = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( PDB, out( fn_pdb ) ), ( MP, out( fn_mp ) ) )

def otoole():
    # {element: (uij, Ueq, Ueq esd)} of COD 2103615 (O'Toole and Streltsov
    # 2001, synchrotron X-ray, 293K), F at (x,x,0).
    u = produce.cif_uij( 'cod_2103615.cif' )
    lines = inp( 'cod_2103615.cif' ).read_text().splitlines()
    res = {}
    for el in elements:
        p = next( x.split() for x in lines if x.startswith( f'{el} ' )
                  and x.split()[-1] == 'Uani' )
        v, e = p[4].rstrip( ')' ).split( '(' )
        res[el] = ( u[el], float( v ), float( e ) * 10**-( len(
            v.split( '.' )[1] ) ) )
    return res

K_ZN67 = 93310.0 / HBARC # 1/Aa, of the 93.31 keV gamma of 67Zn

def steiner_rows():
    return list( produce.rows( 'steiner1994_table3.csv' ) )

def steiner():
    # Mean square displacement of Zn (Aa^2) at 4.2 K from the Lamb-Moessbauer
    # factors of Steiner et al. (1994, Table III) along three orthogonal
    # axes (x along c), f = exp(-k^2 <x^2>): (per axis, mean, esd of the
    # mean).
    r = steiner_rows()[0]
    fe = [ ( float( r[f'f{a}_exp(%)'] ), 0.1 * float( r[f'f{a}_esd'] ) )
           for a in 'xyz' ]
    u = [ -np.log( 0.01 * f ) / K_ZN67**2 for f, _ in fe ]
    e = [ ef / f / K_ZN67**2 for f, ef in fe ]
    return u, float( np.mean( u ) ), float( np.sqrt( np.sum(
        np.square( e ) ) ) / 3 )

def steiner_rises():
    # Rise from 4.2 K of the msd of Zn from the Lamb-Moessbauer factor of the
    # powder, and the centre shift relative to 4.2 K (um/s), of Table III of
    # Steiner et al.: [(T, dmsd, err, -Sc, err)].
    r = steiner_rows()
    f0, e0 = float( r[0]['f_pow(%)'] ), 0.01 * float( r[0]['f_pow_esd'] )
    out = []
    for x in r[1:]:
        f, e = float( x['f_pow(%)'] ), 0.01 * float( x['f_pow_esd'] )
        out.append( ( float( x['T(K)'] ), -np.log( f / f0 ) / K_ZN67**2,
                      np.hypot( e / f, e0 / f0 ) / K_ZN67**2,
                      float( x['-Sc(um/s)'] ),
                      0.01 * float( x['-Sc_esd'] ) ) )
    return out

def kinetic_energy( f, T, el = 'Zn' ):
    # Mean kinetic energy (eV, 3D) of an element from its VDOS.
    E, g = compare.full_vdos( f, el )
    g = g / np.trapezoid( g, E )
    E, g = E[1:], g[1:]
    return 1.5 * np.trapezoid( g * 0.5 * E / np.tanh(
        E / ( 2 * 8.617333262e-5 * T ) ), E )

def print_steiner_rises():
    # Rise of the msd of Zn and second order Doppler shift (-<v^2>/(2c) of
    # 67Zn) from 4.2 K, against Steiner et al.
    mc = 66.927 * 1.66053907e-27 * 2.99792458e8 # kg m/s of 67Zn
    def dmsd( f, t ):
        return review.msd_at( f, t )['Zn'] - review.msd_at( f, 4.2 )['Zn']
    def dsod( f, t ): # um/s
        return ( ( kinetic_energy( f, t ) - kinetic_energy( f, 4.2 ) )
                 * 1.602176634e-13 / mc )
    for t, d, de, sc, se in steiner_rises():
        print( f'Steiner 1994 at {t:g} K: msd(T)-msd(4.2K) of Zn {d:.6f}'
               f'({1e6 * de:.0f}e-6) Aa^2 (powder), candidates ' + ', '.join(
                   f'{dmsd( f, t ):.6f}' for _, f in dyn() )
               + f'; -Sc {sc:.2f}({100 * se:.0f}) um/s, candidates '
               + ', '.join( f'{dsod( f, t ):.2f}' for _, f in dyn() )
               + ' (in the order of dyn())' )

def density():
    return NC.createInfo( str( matutils.subdir( 'results' ) / fn ) ).density

def sound_meas():
    # [(propagation, polarisation, direction, v (km/s))] from the elastic
    # constants of Rimai (1977) and the density of the data file.
    C, rho = elastic(), density()
    return [ ( d, p, dn, float( np.sqrt( sum( w * C[k] for k, w in
                                                comb.items() ) / rho ) ) )
             for d, p, dn, comb in SOUND ]

def scaled_sound( v ):
    # Sound velocity of the scaled phonondb curves: the energy map has slope
    # slo at low energies.
    return SLO * v

SLO, SHI = produce.scales()

def scaled_freq( f ):
    # Frequencies (THz) of phonondb mapped as the scaled curves.
    return np.asarray( produce.mapping( SLO, SHI )(
        np.asarray( f ) * EV_PER_THZ ) ) / EV_PER_THZ

def with_uij( uij ):
    # The data file of NCrystal with uij (None: isotropic), F at (x,x,0),
    # Bragg only at 293.15K.
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    c.set_atomsites( [ ( el, *p, *( [ uij[el] ] if uij else [] ) )
                       for el, p in produce.sites.items() ] )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def eig( u ):
    # Eigenvalues of uij of a site at (x,x,0) or (0,0,0) (tetragonal axes):
    # along [110], [1-10] and [001].
    return { '[110]' : u[0] + u[3], '[1-10]' : u[0] - u[3], '[001]' : u[2] }

def pdb_uij( key = 'phonondb' ):
    return { el : s['uij'] for el, s in
             review.phonopy_results( key )['sites'].items() }

def axis_msd( E, g, mass, T ):
    s = E > 0
    return float( HB2M / mass * np.trapezoid(
        g[s] / E[s] / np.tanh( E[s] / ( 2 * KB * T ) ), E[s] )
                  / np.trapezoid( g, E ) )

def scaled_axes( T = 293.0 ):
    # msd per principal axis (Aa^2) of the phonondb curves per axis,
    # unscaled and with the energy map of the scaled curves.
    E, c = review.read_curves( out( 'vdos_phonondb.txt' ) )
    m = { el : NC.atomDB( el ).averageMassAMU() for el in elements }
    f = produce.mapping( SLO, SHI )
    Ew = f( E )
    res = {}
    for k, g in c.items():
        if '[' in k:
            el = k.split( '[' )[0]
            res[k] = ( axis_msd( E, g, m[el], T ),
                       axis_msd( Ew, g / np.gradient( Ew, E ), m[el], T ) )
    return res

def structures():
    # Bragg cross sections of the data file of NCrystal, the proposed file
    # and the CIF files.
    o = review.load( out( fn ), ';comp=bragg' )
    s = [ ( "proposed file (uij of O'Toole and Streltsov)", o, '-' ),
          ( f'NCrystal {matutils.release_version()} file (COD 9007539, no'
            ' uij)', review.load( inp( fn ), ';comp=bragg' ), '-' ) ]
    for lbl, f in ( ( "COD 2103615 (O'Toole and Streltsov 2001, uij)",
                      'cod_2103615.cif' ),
                    ( 'COD 9007539 (Baur and Khan 1971, uij)',
                      'cod_9007539.cif' ),
                    ( 'COD 9009079 (Wyckoff 1963)', 'cod_9009079.cif' ),
                    ( 'mp-1873 (Materials Project, relaxed)',
                      'mp-1873.cif' ) ):
        s.append( ( lbl, plots.bragg_from_cif(
            inp( f ), o.info, cfg = 'temp=293.15K' ), ':' ) )
    review.print_distances( s, ( ( 'Zn', 'F', 6 ), ) )
    review.plot_structures( s, 0, 'ZnF2', wl = np.linspace( 0.5, 7.0, 651 ) )

def check_uij():
    def flip( el, u ):
        return [ *u[:3], -u[3], *u[4:] ] if el == 'F' else u
    review.check_uij( out( fn ), produce.site_list(), produce.hall, flip,
                      'U12 of F negated' )

def print_uij():
    # Principal msd and anisotropy of the uij of the sources, and of the
    # phonondb curves per axis (unscaled and scaled), at 293K.
    bk = produce.cif_uij( 'cod_9007539.cif' )
    ax = scaled_axes()
    srcs = [ ( "O'Toole and Streltsov 2001 (X-ray, 293K)",
               { el : v[0] for el, v in otoole().items() } ),
             ( 'Baur and Khan 1971 (X-ray film, U33 not refined)', bk ),
             ( 'Materials Project mp-1873 (phonopy, 293K)', pdb_uij( 'mp' ) ),
             ( 'phonondb (phonopy, 293K)', pdb_uij() ),
             ( 'phonondb curves per axis, 293K',
               dict.fromkeys( elements ) ),
             ( 'scaled curves per axis, 293K',
               dict.fromkeys( elements ) ) ]
    for i, ( lbl, d ) in enumerate( srcs ):
        for el in elements:
            if d[el] is not None:
                e = eig( d[el] )
            else:
                e = { k.split( el )[1] : v[i - 4] for k, v in ax.items()
                      if k.startswith( el + '[' ) }
            ueq = sum( e.values() ) / 3
            print( f'uij {lbl}, {el}: ' + ', '.join(
                f'{k} {v:.5f} ({v / ueq:.2f})' for k, v in e.items() )
                   + f', Ueq {ueq:.5f}, anisotropy '
                   f'{matutils.anisotropy( list( e.values() ) ):.2f}' )

def plot_uij():
    # Bragg cross sections with the uij of O'Toole and Streltsov (proposed
    # file), of phonondb, of Baur and Khan and without uij.
    plt = plots.plt()
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = with_uij( { el : v[0] for el, v in otoole().items() }
                    ).scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = "uij of O'Toole and Streltsov"
                 ' (X-ray, proposed file)' )
    for i, ( lbl, u ) in enumerate( (
            ( 'uij of phonondb (293K)', pdb_uij() ),
            ( 'uij of COD 9007539 (Baur and Khan)',
              produce.cif_uij( 'cod_9007539.cif' ) ),
            ( 'no uij (NCrystal 4.4.6 file)', None ) ) ):
        xs = with_uij( u ).scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i+1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i+1}' )
        print( f'Bragg, {lbl}: max |difference| to the uij of O\'Toole '
               f'{np.abs( xs - ref ).max():.3f} barn/atom, rms '
               f'{np.sqrt( np.mean( ( xs - ref )**2 ) ) / ref.mean():.1%}' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'ZnF2 at 293.15 K, uij compared (VDOS of the'
                      ' NCrystal 4.4.6 file)', fontsize = 9 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.07 )

def plot_vdos_axes():
    # VDOS of phonondb per principal axis of the displacements of each site.
    plt = plots.plt()
    E, ph = review.read_curves( out( 'vdos_phonondb.txt' ) )
    st = review.phonopy_results()['sites']
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, ( lbl, title ) in zip( axs, ( ( 'F', 'F at (x,x,0)' ),
                                          ( 'Zn', 'Zn at (0,0,0)' ) ),
                                   strict = True ):
        for a in sorted( st[lbl]['axes'], key = lambda a: -a['U'] ):
            g = ph[a['name']]
            em = 1e3 * np.trapezoid( E * g, E )
            ax.plot( 1e3 * E, g / 1e3, lw = 1, label = (
                f"{a['name']}: U={a['U']:.4f} Aa^2 at 293K, mean E "
                f'{em:.1f} meV' ) )
        ax.plot( 1e3 * E, ph[lbl] / 1e3, 'k:', lw = 1, label = 'average' )
        ax.set_ylabel( 'VDOS per axis [1/meV]' )
        ax.set_title( f'{title}, phonondb mp-1873 (unscaled)', loc = 'left' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 70 )
    plots.save( fig, 'vdos_axes.svg' )

CP_TEMPS = ( 15, 20, 30, 50, 80, 100, 150, 200, 250, 300 )

def cv_dev( f ):
    # Cv/Cp-1 at the measured points of Stout and Catalano.
    T, cp = produce.stout_cp()
    return T, compare.cv_file( f, T ) / ( cp / 3 ) - 1

def near( T, r, temps = CP_TEMPS ):
    # Values of r at the points of T nearest to temps.
    return [ ( float( T[np.argmin( np.abs( T - t ) )] ),
               float( r[np.argmin( np.abs( T - t ) )] ) ) for t in temps ]

def cp_cv( temps = ( 203, 247, 299 ) ):
    # (T, (Cp-Cv)/Cp) at the measured points nearest to temps (produce.cp_cv).
    return produce.cp_cv( out( fn ), temps )

def cv_est( f ):
    # (Cv/Cp-1, Cv/(Cp-(Cp-Cv))-1) of data file f at the points of cp_cv().
    T, r = cp_cv()
    Tm, d = cv_dev( f )
    x = [ float( d[np.argmin( np.abs( Tm - t ) )] ) for t in T ]
    return x, [ ( 1 + v ) / ( 1 - c ) - 1 for v, c in zip( x, r,
                                                          strict = True ) ]

def print_cp_cv():
    # Cp-Cv, and Cv/(Cp - (Cp-Cv)) - 1 of the candidates.
    T, r = cp_cv()
    v = 1e6 * compare.molar_volume( out( fn ) )
    print( f'Cp-Cv with beta {BETA_300:.3g}/K, Reuss bulk modulus'
           f' {reuss():.1f} GPa, V {v:.3f}'
           ' cm3/(mol atoms): ' + ', '.join(
               f'{t:g}K {100 * x:.2f}% of Cp' for t, x in zip( T, r,
                                                          strict = True ) ) )
    for lbl, f in dyn():
        x, y = cv_est( f )
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * v:+.1f}%' for t, v in zip( T, x, strict = True ) )
               + '; Cv/(Cp-(Cp-Cv))-1 ' + ', '.join(
                   f'{100 * v:+.1f}%' for v in y ) )

def plot_heatcapacity():
    # Cv of the candidates against Cp of Stout and Catalano (Table I), per
    # mol of atoms, and Cv/Cp-1 with the stated accuracy.
    plt = plots.plt()
    T, cp = produce.stout_cp()
    cp = cp / 3
    Tc = np.geomspace( 8, 320, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        _, r = cv_dev( f )
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2.5, **st )
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in near( T, r ) ) )
    axs[0].plot( T, cp, 'ko', ms = 2.5, label = compare.measured(
        'Cp, Stout and Catalano 1955' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    Ta = np.geomspace( 15, 300, 50 )
    axs[1].fill_between( Ta, -100 * produce.accuracy( Ta ),
                         100 * produce.accuracy( Ta ), color = '0.85',
                         lw = 0 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( 10, 320 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_thermo():
    # Heat capacity and phonon energies from the entropy against the
    # smoothed values of Stout and Catalano (Table II).
    T, cp, S = produce.stout_smooth()
    dev = compare.plot_thermo( dyn(), T, cp / 3, S / 3,
                               'Stout and Catalano 1955', 300 )
    for lbl, ( _, ds ) in dev.items():
        print( f'{lbl}: phonon energies from entropy ' + ', '.join(
            f'{t:g}K {100 * s:+.1f}%' for t, s in zip( T, ds, strict = True )
            if t in ( 20, 50, 100, 200, 300 ) ) )
    S0, dS = produce.stout_s298()
    for lbl, f in dyn():
        s = 3 * compare.entropy_file( f, [ 298.16 ] )[0]
        print( f'{lbl}: S(298.16K) {s:.2f} J/(K mol ZnF2), Stout and Catalano'
               f' {S0:.2f}({100 * dS:.0f}), {s / S0 - 1:+.1%}' )

def msd_measured():
    o = otoole()
    _, st, _ = steiner()
    return [ ( compare.measured( "O'Toole and Streltsov 2001, X-ray, 293K" ),
               293, { el : v[1] for el, v in o.items() } ),
             ( compare.measured( 'Steiner et al. 1994, 67Zn Moessbauer, '
                                 '4.2K' ), 4.2, { 'Zn' : st } ) ]

def plot_msd():
    meas = msd_measured()
    review.plot_msd( dyn(), elements, meas, tmin = 1, tmax = 600 )
    for lbl, t, u in meas:
        print( f'{lbl}: ' + ', '.join(
            f'{e} {u[e]:.5f} ' + ' '.join(
                f'{v[e] / u[e] - 1:+.1%}' for v in
                ( review.msd_at( f, t ) for _, f in dyn() ) )
            for e in elements if e in u ) + ' (curves in the order of dyn()'
               ' / data - 1)' )
    up, st, se = steiner()
    print( 'Steiner 1994: <x^2> per axis ' + ', '.join( f'{x:.5f}'
                                                        for x in up )
           + f' Aa^2, mean {st:.5f}({1e5 * se:.0f}e-5)' )
    print_steiner_rises()

def plot_xs():
    review.plot_xs( ( ( f'NCrystal {matutils.release_version()} file',
                        inp( fn ), '--' ),
                      ( 'proposed file', out( fn ), '-' ) ), ( 293.15, 20 ) )
    for t in ( 293.15, 20 ):
        for wl in ( 1.0, 1.8, 4.0 ):
            x = [ compare.total_xs( NC.load( f'{f};temp={t}K' ),
                                    np.array( [ wl ] ) )[0]
                  for f in ( inp( fn ), out( fn ) ) ]
            print( f'total xs at {t:g}K, {wl:g} Aa: NCrystal file {x[0]:.3f},'
                   f' proposed {x[1]:.3f} barn/atom ({x[1] / x[0] - 1:+.1%})' )

def raman():
    # {mode: wavenumber (1/cm)} of Porto et al. (1967, Table I), ZnF2.
    return { r['symmetry'] : float( r['ZnF2'] )
             for r in produce.rows( 'porto1967_table1.csv' ) }

def ir_devs( key ):
    # {'TO': [calculated / measured - 1], 'LO': [...]} in the order of
    # infrared(), key 'pdb', 'fit' (scaled phonondb) or 'mp'.
    meas = infrared()
    calc = ir_calc( 'mp' if key == 'mp' else 'phonondb' )
    res = {}
    for k in ( 'TO', 'LO' ):
        assert [ m for m, _ in meas[k] ] == [ m for m, _ in calc[k] ]
        res[k] = [ ( float( scaled_freq( f ) ) if key == 'fit' else f )
                   / ( v * produce.THZ_PER_INVCM ) - 1 for ( _, v ), ( _, f )
                   in zip( meas[k], calc[k], strict = True ) ]
    return res

def ir_range( key, k, high = None ):
    # (min, max) of ir_devs(key)[k], of the modes measured at or above 30
    # meV (high True), below it (False) or all (None).
    d = ir_devs( key )[k]
    e = [ 1e3 * EV_PER_THZ * v * produce.THZ_PER_INVCM
          for _, v in infrared()[k] ]
    x = [ v for v, y in zip( d, e, strict = True )
          if high is None or ( y >= 30 ) == high ]
    return min( x ), max( x )

def zone_centre():
    # Raman frequencies against phonondb and the scaled curves, and sound
    # velocities against the elastic constants, printed.
    g = review.phonopy_results()
    gm = review.phonopy_results( 'mp' )
    calc = dict( g['gamma']['modes'] )
    cmp_ = dict( gm['gamma']['modes'] )
    for k, v in raman().items():
        f = v * produce.THZ_PER_INVCM
        print( f'Raman {k}: {v:g} 1/cm = {f:.3f} THz; phonondb '
               f'{calc[k]:.3f} ({calc[k] / f - 1:+.1%}), scaled '
               f'{float( scaled_freq( calc[k] ) ):.3f} '
               f'({float( scaled_freq( calc[k] ) ) / f - 1:+.1%}), mp'
               f' {cmp_[k]:.3f} ({cmp_[k] / f - 1:+.1%})' )
    print( 'mp at Gamma: ' + ', '.join( f'{lbl} {f:.3f}' for lbl, f
                                         in gm['gamma']['modes'] ) )
    print( 'phonondb at Gamma: ' + ', '.join( f'{lbl} {f:.3f}' for lbl, f
                                               in g['gamma']['modes'] )
           + '; LO ' + str( g['gamma']['lo'] ) + f'; scaling: low {SLO},'
           f' high {SHI}' )
    meas = infrared()
    dev = { k : ir_devs( k ) for k in ( 'pdb', 'fit', 'mp' ) }
    for k in ( 'TO', 'LO' ):
        for i, ( m, v ) in enumerate( meas[k] ):
            f = ir_calc()[k][i][1]
            e = 1e3 * EV_PER_THZ * v * produce.THZ_PER_INVCM
            print( f'infrared {k} {m}: {v:g} 1/cm ({e:.1f} meV); phonondb'
                   f' {f / produce.THZ_PER_INVCM:.1f} 1/cm'
                   f' ({dev["pdb"][k][i]:+.1%}), scaled'
                   f' {dev["fit"][k][i]:+.1%}, mp {dev["mp"][k][i]:+.1%}' )
    pdb = { ( d, p ) : v for d, p, v in g['sound'] }
    mps = { ( d, p ) : v for d, p, v in gm['sound'] }
    for d, p, _, v in sound_meas():
        c, cm = pdb[( d, p )], mps[( d, p )]
        print( f'sound {d} pol. {p}: elastic constants {v:.3f} km/s, '
               f'phonondb {c:.3f} ({c / v - 1:+.1%}), scaled '
               f'{scaled_sound( c ):.3f} ({scaled_sound( c ) / v - 1:+.1%}),'
               f' mp {cm:.3f} ({cm / v - 1:+.1%})' )
    C, rho = elastic(), density()
    print( f'density {rho:.4f} g/cm3, elastic constants (GPa) {C}' )
    for key in ( 'pdb', 'fit', 'mp' ):
        t, lo = sound_devs( key )
        print( f'sound velocities, {key}: mean absolute deviation'
               f' {np.mean( np.abs( t + lo ) ):.1%} (all 8)' )

def calc_bands():
    # {key: bands} of phonondb, of its scaled version and of the Materials
    # Project (imaginary frequencies as negative).
    b = review.phonopy_results()['bands']
    sc = { dn : { 'xi' : v['xi'],
                  'branches' : [ [ round( float( x ), 3 ) for x in
                                   scaled_freq( br ) ] for br in
                                 v['branches'] ],
                  'max_second_difference' : float( max(
                      np.abs( np.diff( scaled_freq( br ), 2 ) ).max()
                      for br in v['branches'] ) ) }
           for dn, v in b.items() }
    return { 'phonondb' : b, 'scaled' : sc,
             'mp' : review.phonopy_results( 'mp' )['bands'] }

def plot_dispersion():
    # Branches of phonondb and of the scaled version, with the Raman
    # frequencies at Gamma and the sound velocities of the elastic
    # constants (lines from Gamma).
    plt = plots.plt()
    calc = calc_bands()
    lbl = { 'phonondb' : PDB, 'scaled' : NEW, 'mp' : MP }
    lbls = tuple( lb for lb, _ in dyn() )
    sts = dict( zip( lbls, compare.styles( lbls ), strict = True ) )
    ram = raman()
    ir = infrared()
    sv = sound_meas()
    cellp = { 'Gamma-M' : np.sqrt( 2 ) / 4.7048, 'Gamma-X' : 1 / 4.7048,
              'Gamma-Z' : 1 / 3.1338 }   # |q| (1/Aa, no 2 pi) at xi=1
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.2 ), sharey = True,
                             layout = 'constrained' )
    for ax, dn in zip( axs, directions, strict = True ):
        for k, b in calc.items():
            st = sts[lbl[k]]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], f, lw = 0.8, color = st['color'],
                         ls = st.get( 'ls', '-' ),
                         label = lbl[k] if i == 0 else None )
        ax.plot( [ 0 ] * len( ram ), [ v * produce.THZ_PER_INVCM
                                       for v in ram.values() ], 'ks',
                 mfc = 'none', ms = 5,
                 label = compare.measured( 'Raman, Porto et al. 1967' ) )
        for k, mk in ( ( 'TO', '^' ), ( 'LO', 'v' ) ):
            ax.plot( [ 0.005 ] * len( ir[k] ), [ v * produce.THZ_PER_INVCM
                                                 for _, v in ir[k] ],
                     'k' + mk, mfc = 'none', ms = 4,
                     label = compare.measured( f'infrared {k}, Barker 1964' )
                     if ax is axs[0] else None )
        for i, ( _, _, _, v ) in enumerate( x for x in sv if x[2] == dn ):
            x = np.array( [ 0, 0.12 ] )
            ax.plot( x, v * 1e3 * x * cellp[dn] * 1e10 / 1e12, 'k-', lw = 1.2,
                     label = compare.measured( 'sound, Rimai 1977' )
                     if i == 0 else None )
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, 0.5 )
        ax.set_xlabel( 'xi [r.l.u.]' )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'upper left' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( -0.5, 17 )
    plots.save( fig, 'dispersion.svg' )

def element_data():
    # Free atom cross sections of NCrystal (scattering + 1/v absorption)
    # against EXFOR: Zn (Koester et al. 1985, Dilg 1974, per Zn) and MgF2
    # (Koester et al. 1979, per MgF2).
    def free( els, E ):
        return sum( n * ( NC.atomDB( el ).freeScatteringXS()
                          + NC.atomDB( el ).captureXS()
                          * np.sqrt( 0.0253 / E ) ) for el, n in els )
    for s, els in ( ( '21980010', ( ( 'Zn', 1 ), ) ),
                    ( '20602017', ( ( 'Zn', 1 ), ) ),
                    ( '21660011', ( ( 'Mg', 1 ), ( 'F', 2 ) ) ) ):
        d = json.loads( inp( f'exfor_{s}.json' ).read_text() )['data']
        cols = dict( zip( d['heads'], d['data'], strict = True ) )
        E = cols.get( 'EN', cols.get( 'EN-MEAN' ) )
        print( f'EXFOR {s}: ' + ', '.join(
            f'{e:g}eV {x:g}({1e3 * dx:.0f}) b, NCrystal free '
            f'{free( els, e ):.3f} ({x / free( els, e ) - 1:+.1%})'
            for e, x, dx in zip( E, cols['DATA'], cols['DATA-ERR'],
                                 strict = True ) ) )

def summary():
    review.summary( [ ( lbl, f ) for lbl, f in dyn() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    d = review.phonopy_results()
    print( 'phonondb cell', d['cell'], 'positions', d['positions'] )
    print( 'phonondb uij at 52 and 900K', d['uij_other_temperatures'] )
    m = review.phonopy_results( 'mp' )
    print( 'mp cell', m['cell'], 'positions', m['positions'] )
    for lbl, f in dyn():
        m = review.msd_at( f, 4.2 )
        print( f'{lbl}: msd at 4.2K ' + ', '.join( f'{e} {m[e]:.5f}'
                                                    for e in elements ) )

# Numbers for the comments of the validation plots, for the proposed file
# (key 'fit'), phonondb ('pdb') and the Materials Project ('mp').
def nums():
    T, _ = produce.stout_cp()
    res = {}
    for key, f in ( ( 'fit', out( fn ) ), ( 'pdb', out( fn_pdb ) ),
                    ( 'mp', out( fn_mp ) ) ):
        _, r = cv_dev( f )
        sel = ( T >= 15 ) & ( T <= 150 )
        res[key] = {
            'cvn' : dict( zip( CP_TEMPS, [ v for _, v in near( T, r ) ],
                               strict = True ) ),
            'cvmax' : float( np.abs( r[sel] ).max() ),
            'cvlow' : ( float( r[T < 14].min() ), float( r[T < 14].max() ) ),
            'cvmid' : ( float( r[( T > 19 ) & ( T < 53 )].min() ),
                        float( r[( T > 19 ) & ( T < 53 )].max() ) ),
            'cvhi' : ( float( r[T >= 150].min() ),
                       float( r[T >= 150].max() ) ),
            's298' : 3 * compare.entropy_file( f, [ 298.16 ] )[0]
            / produce.stout_s298()[0] - 1,
            'm293' : review.msd_at( f, 293 ), 'm4' : review.msd_at( f, 4.2 ),
            'cvest' : cv_est( f )[1] }
    return res

def model_uij( t ):
    # {element: uij} (Aa^2) of the proposed file at t (K) for the sites as
    # listed: the uij shapes scaled to the msd of the VDOS.
    msd = review.msd_at( out( fn ), t )
    return { el : [ x * msd[el] / ( sum( u0[:3] ) / 3 ) for x in u0 ]
             for el, *_, u0 in produce.site_list() }

def otoole_esd():
    # {element: (U11, U33, U12) esd} (Aa^2) of COD 2103615.
    lines = inp( 'cod_2103615.cif' ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_U_23' ) + 1
    res = {}
    for x in lines[i:i+2]:
        p = x.split()
        def esd( v ):
            a, b = v.rstrip( ')' ).split( '(' )
            return round( float( b ) * 10**-len( a.split( '.' )[1] ), 6 )
        res[p[0]] = ( esd( p[1] ), esd( p[3] ), esd( p[4] ) )
    return res

def pct( x, d = 0 ):
    return f'{100 * x:+.{d}f}%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def sound_devs( key ):
    # Sound velocities of phonondb ('pdb'), of the proposed file ('fit') or
    # of the Materials Project ('mp') over those of the elastic constants -
    # 1, (transverse, longitudinal).
    pdbs = { ( d, p ) : v for d, p, v in review.phonopy_results(
        'mp' if key == 'mp' else 'phonondb' )['sound'] }
    t, lo = [], []
    for d, p, _, v in sound_meas():
        c = pdbs[( d, p )]
        x = ( scaled_sound( c ) if key == 'fit' else c ) / v - 1
        ( lo if d == p else t ).append( x )
    return t, lo

def sv_text( key ):
    t, lo = sound_devs( key )
    return ( f'{pct( min( t ), 1 )} to {pct( max( t ), 1 )} for the'
             f' transverse waves and {pct( min( lo ), 1 )} to'
             f' {pct( max( lo ), 1 )} for the longitudinal ones' )

def validation():
    n = nums()
    o = otoole()
    _, st, se = steiner()
    ram = raman()
    calc = dict( review.phonopy_results()['gamma']['modes'] )
    rr = { k : calc[k] / ( v * produce.THZ_PER_INVCM ) - 1
           for k, v in ram.items() }
    rs = { k : float( scaled_freq( calc[k] ) ) / ( v * produce.THZ_PER_INVCM )
           - 1 for k, v in ram.items() }
    p, s, mp = n['pdb'], n['fit'], n['mp']
    Tcv, ccv = cp_cv()
    cmp_ = dict( review.phonopy_results( 'mp' )['gamma']['modes'] )
    rm = { k : cmp_[k] / ( v * produce.THZ_PER_INVCM ) - 1
           for k, v in ram.items() }
    def m( key, el, t = 293 ):
        return n[key][f'm{t}'][el]
    def irr( key, k, high = None ):
        lo, hi = ir_range( key, k, high )
        return ( f'{pct( lo, 1 )}' if lo == hi
                 else f'{pct( lo, 1 )} to {pct( hi, 1 )}' )
    reason_mp = (
        'VDOS from the force constants of the Materials Project (mp-1873,'
        ' pheasy, with Born charges). Its sound velocities are'
        f' {sv_text( "mp" )} from those of the elastic constants. Its'
        ' harmonic heat capacity is'
        f' {100 * mp["cvmid"][0]:.0f} to {100 * mp["cvmid"][1]:.0f}% above'
        ' the measured one from 19 to 53 K and'
        f' {100 * mp["cvn"][100]:.1f}% at 100 K, and its entropy at 298.16 K'
        f' is {pct( mp["s298"], 1 )} from the measured one. Its Raman'
        f' frequencies are those of phonondb within 1.5% (B1g'
        f' {pct( rm["B1g"] )}). Its mean squared displacements at 293 K,'
        f' {m( "mp", "Zn" ):.4f} (Zn) and {m( "mp", "F" ):.4f} Å² (F), are'
        ' closer to the X-ray values'
        f' ({pct( m( "mp", "Zn" ) / o["Zn"][1] - 1 )} and'
        f' {pct( m( "mp", "F" ) / o["F"][1] - 1 )}).' )
    bd = calc_bands()
    d2 = { k : max( b[dn]['max_second_difference'] for dn in directions )
           for k, b in bd.items() }
    reason_pdb = (
        'VDOS from the PBEsol phonon calculation of phonondb (mp-1873, with'
        f' Born charges) without the scaling of the phonon energies of {fn}.'
        ' Its harmonic heat capacity is above the measured one by'
        f' {100 * p["cvn"][20]:.0f}% at 20 K, {100 * p["cvn"][50]:.0f}% at 50'
        f' K and {100 * p["cvn"][100]:.1f}% at 100 K, and its entropy at'
        f' 298.16 K is {pct( p["s298"], 1 )} from the measured one: its'
        ' phonons are too soft at low energies. Its B1g Raman mode is'
        f' {pct( rr["B1g"] )} and its Eg, A1g and B2g modes'
        f' {pct( min( rr[k] for k in produce.raman_high ), 1 )} to'
        f' {pct( max( rr[k] for k in produce.raman_high ), 1 )} from the'
        ' measured ones, and its sound velocities differ from those of the'
        f' elastic constants by {sv_text( "pdb" )}. Its mean squared'
        f' displacements at 293 K, {m( "pdb", "Zn" ):.4f} (Zn) and'
        f' {m( "pdb", "F" ):.4f} Å² (F), are closer to the X-ray values'
        f' ({pct( m( "pdb", "Zn" ) / o["Zn"][1] - 1 )} and'
        f' {pct( m( "pdb", "F" ) / o["F"][1] - 1 )}, against'
        f' {pct( m( "fit", "Zn" ) / o["Zn"][1] - 1 )} and'
        f' {pct( m( "fit", "F" ) / o["F"][1] - 1 )} for {fn}), that of Zn at'
        f' 4.2 K {pct( m( "pdb", "Zn", 4 ) / st - 1, 1 )} from the Mössbauer'
        f' value ({fn}: {pct( m( "fit", "Zn", 4 ) / st - 1, 1 )}). Its'
        ' infrared TO frequencies from 30 to 48 meV are'
        f' {irr( "pdb", "TO", True )} from the measured ones ({fn}:'
        f' {irr( "fit", "TO", True )}). Against the measured heat capacity'
        ' minus an estimated Cp-Cv its Cv is'
        f' {pct( p["cvest"][2], 1 )} at {Tcv[2]:.0f} K ({fn}:'
        f' {pct( s["cvest"][2], 1 )}), but {pct( p["cvest"][0], 1 )} at'
        f' {Tcv[0]:.0f} K.' )
    cp_comment = (
        'Adiabatic calorimetry of Stout and Catalano on 269 g of crushed'
        ' crystals, 11 to 299 K (stated accuracy of the smoothed values 3% at'
        ' 15 K, 1% at 20 K, 0.2% from 40 to 200 K and 0.5% at 300 K). The'
        f' phonon energies of {fn} (phonondb mp-1873) are scaled: by'
        f' {SHI:.3f} above 30 meV, from the Raman frequencies, and by'
        f' {SLO:.3f} below 15 meV, fitted to these data up to 150 K. Its'
        f' harmonic Cv is within {100 * s["cvmax"]:.1f}% of the measured Cp'
        f' from 15 to 150 K, {-100 * s["cvlow"][1]:.1f} to'
        f' {-100 * s["cvlow"][0]:.1f}% below it at 11 to 13 K, where the'
        ' accuracy is lower, and'
        f' {-100 * s["cvhi"][1]:.1f} to {-100 * s["cvhi"][0]:.1f}% below it'
        ' from 150 to 300 K. Without the scaling (phonondb, extra curve) Cv'
        f' is above Cp by {100 * p["cvn"][20]:.0f}% at 20 K,'
        f' {100 * p["cvn"][50]:.0f}% at 50 K and'
        f' {100 * p["cvn"][100]:.1f}% at 100 K, which a harmonic Cv cannot'
        ' be, and with the force constants of the Materials Project (extra'
        f' curve) by {100 * mp["cvmid"][0]:.0f} to'
        f' {100 * mp["cvmid"][1]:.0f}% from 19 to 53 K. Cp-Cv, from the'
        ' volume expansion calculated by Gan et al. 2022'
        f' ({1e6 * BETA_300:.1f}e-6/K at 300 K, no measured value in a table'
        ' is held) and the Reuss bulk modulus of the elastic constants of'
        f' Rimai ({reuss():.0f} GPa), is {100 * ccv[2]:.1f}% of Cp at'
        f' {Tcv[2]:.0f} K and at most {100 * ccv[0]:.1f}% at {Tcv[0]:.0f} K.'
        f' Against Cp-(Cp-Cv), the Cv of {fn} is {pct( s["cvest"][0], 1 )}'
        f' at {Tcv[0]:.0f} K and {pct( s["cvest"][2], 1 )} at'
        f' {Tcv[2]:.0f} K, lower than the stated accuracy allows, and that of'
        f' phonondb {pct( p["cvest"][0], 1 )} and {pct( p["cvest"][2], 1 )}:'
        ' above Cp at 203 K. Cp-Cv grows as the square of the expansion,'
        ' whose calculated value may be low.' )
    S0, dS = produce.stout_s298()
    s_comment = (
        'Entropy from the measured heat capacity of Stout and Catalano'
        ' (0.008 cal/(K mol) extrapolated below 10 K), with S(298.16 K) ='
        f' 17.61(3) cal/(K mol) = {S0:.2f}({round( 100 * dS )}) J/(K mol).'
        f' The harmonic entropy of {fn} at 298.16 K is'
        f' {pct( s["s298"], 1 )} from it, that of phonondb without the'
        f' scaling {pct( p["s298"], 1 )} and that of the Materials Project'
        f' {pct( mp["s298"], 1 )}. Anharmonic softening at room'
        ' temperature can raise the measured entropy above a harmonic one,'
        ' never lower it.' )
    msd_zn = (
        "Synchrotron X-ray diffraction on a single crystal at 293 K (O'Toole"
        ' and Streltsov, corrected for extinction): Ueq'
        f' {o["Zn"][1]:.5f}({round( 1e5 * o["Zn"][2] )}) Å², against'
        f' {m( "fit", "Zn" ):.5f} from {fn}. 67Zn Mössbauer spectroscopy'
        ' of single crystals at 4.2 K (Steiner et al.): the mean of the'
        ' squared displacements along three orthogonal axes from the'
        f' Lamb-Mössbauer factors, {st:.5f}'
        f'({round( 1e5 * se )}) Å², against {m( "fit", "Zn", 4 ):.5f} from'
        f' {fn} at 4.2 K. phonondb without the scaling gives'
        f' {m( "pdb", "Zn", 4 ):.5f} and {m( "pdb", "Zn" ):.5f} Å², the'
        ' Materials Project'
        f' {m( "mp", "Zn", 4 ):.5f} and {m( "mp", "Zn" ):.5f} Å². The'
        ' X-ray value at 293 K is above the curves, while the entropy at'
        ' 298.16 K allows only little softening of the phonons at room'
        ' temperature. An older X-ray refinement (Baur and Khan 1971, film'
        ' data) is shown only in the plot of the uij, as its U33 was not'
        ' refined.' )
    msd_f = (
        "Synchrotron X-ray diffraction on a single crystal at 293 K (O'Toole"
        ' and Streltsov, corrected for extinction): Ueq'
        f' {o["F"][1]:.5f}({round( 1e5 * o["F"][2] )}) Å², against'
        f' {m( "fit", "F" ):.5f} from {fn}, {m( "pdb", "F" ):.5f} from'
        ' phonondb without the scaling and'
        f' {m( "mp", "F" ):.5f} from the Materials Project.' )
    mu = model_uij( 293 )
    oe = otoole_esd()
    def shape( u ):
        e = eig( u )
        ueq = sum( e.values() ) / 3
        return ', '.join( f'{e[k] / ueq:.2f}' for k in ( '[110]', '[001]',
                                                         '[1-10]' ) )
    def uij_comment( el ):
        u, e = o[el][0], oe[el]
        c = mu[el]
        return (
            "Synchrotron X-ray diffraction at 293 K (O'Toole and Streltsov),"
            ' and an older refinement of X-ray film data (Baur and Khan 1971,'
            ' U33 not refined, extra). The curves have the shape of the'
            f' uij of {fn}, which are those of O\'Toole and Streltsov,'
            ' scaled to the msd of its phonon spectrum, so at 293 K they are'
            f' {pct( m( "fit", el ) / o[el][1] - 1 )} from the measured'
            f' values: U11, U33 and U12 of {c[0]:.4f}, {c[2]:.4f} and'
            f' {c[3]:.4f} Å², measured {u[0]:.5f}({round( e[0] * 1e5 )}),'
            f' {u[2]:.5f}({round( e[1] * 1e5 )}) and'
            f' {u[3]:.5f}({round( e[2] * 1e5 )}).'
            + ( ' F moves most along [1-10], normal to the Zn-F bond in the'
                ' (001) plane. phonondb gives a more anisotropic shape'
                ' (msd along [110], [001] and [1-10] over Ueq'
                f' {shape( pdb_uij()["F"] )}, measured'
                f' {shape( o["F"][0] )}).' if el == 'F' else '' ) )
    max_shown_reason = (
        'A curve for each of the three independent components U11 (= U22),'
        ' U33 and U12, with a series of each data set for each.' )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {max( d2["phonondb"], d2["scaled"] ):.2f} THz, and the curves'
        ' were checked by'
        ' eye.' )
    line_reason_mp = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {d2["mp"]:.2f} THz, and the curves were checked by eye.' )
    assert min( min( b ) for v in bd['mp'].values()
                for b in v['branches'] ) > -0.01 # no imaginary modes
    disp_comment = (
        'No measured phonon dispersion of ZnF2 was found. At the zone'
        ' centre: the Raman frequencies of Porto et al. at room temperature.'
        ' Lines from the zone centre: sound velocities from the elastic'
        ' constants of Rimai at room temperature (as given in the abstract)'
        f' and the density of {fn}, {density():.3f} g/cm³. The branches of'
        f' the calculation behind {fn}, phonondb mp-1873 (PBEsol, with Born'
        ' charges) with its phonon energies scaled, give the B1g mode'
        f' {pct( rs["B1g"] )} and the Eg, A1g and B2g modes'
        f' {pct( rs["Eg"], 1 )}, {pct( rs["A1g"], 1 )} and'
        f' {pct( rs["B2g"], 1 )} from the measured ones, and sound'
        f' velocities {sv_text( "fit" )}: the scaling which the heat'
        ' capacity needs stiffens the longitudinal acoustic modes too much.'
        f' Unscaled: B1g {pct( rr["B1g"] )}, Eg, A1g and B2g'
        f' {pct( rr["Eg"], 1 )}, {pct( rr["A1g"], 1 )} and'
        f' {pct( rr["B2g"], 1 )}, sound velocities {sv_text( "pdb" )}. The'
        ' force constants of the Materials Project (mp-1873, pheasy, with'
        ' Born charges) give Raman frequencies within 1.5% of those of'
        f' phonondb and sound velocities {sv_text( "mp" )}. Also at the zone'
        ' centre: the infrared TO and LO frequencies of Barker (1964), as'
        ' quoted by Porto et al. (Tables II and III, temperature not'
        ' stated). The three TO modes from 30 to 48 meV are'
        f' {irr( "fit", "TO", True )} from them with the scaling and'
        f' {irr( "pdb", "TO", True )} without it (so they do not share the'
        ' 3% deficit of the Raman modes), the lowest TO mode (21 meV)'
        f' {irr( "fit", "TO", False )} and {irr( "pdb", "TO", False )}, the'
        f' LO modes {irr( "fit", "LO" )} and {irr( "pdb", "LO" )}. The'
        ' Materials Project is within 0.6% of phonondb for all of them.' )
    vectors = ', '.join( f'"{d}" = {v}' for d, v in dir_vectors.items() )
    assert all( abs( ( 1 + a ) / ( 1 + b ) - 1 ) < 0.006
                for k in ( 'TO', 'LO' ) for a, b in zip(
                    ir_devs( 'mp' )[k], ir_devs( 'pdb' )[k], strict = True ) )
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of Stout and Catalano, the displacements from X-ray diffraction
# and 67Zn Moessbauer spectroscopy, and the Raman frequencies and sound
# velocities.

[[datafile]]
file = "{fn_pdb}"
label = "phonondb (PBEsol), unscaled"
reason = {q( reason_pdb )}
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project (pheasy)"
reason = {q( reason_mp )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = 300

[[plot.data]]
literature = "stout1955_znf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 10
xmax = 300

[[plot.data]]
literature = "stout1955_znf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Zn"
cfg = [""]
comment = {q( msd_zn )}
xmin = 1
xmax = 600

[[plot.data]]
literature = "otoole2001_znf2_zn"
element = "Zn"

[[plot.data]]
literature = "steiner1994_znf2_zn"
element = "Zn"

[[plot]]
kind = "msd"
title = "displacements of F"
cfg = [""]
comment = {q( msd_f )}
xmin = 1
xmax = 600

[[plot.data]]
literature = "otoole2001_znf2_f"
element = "F"

[[plot]]
kind = "uij"
title = "anisotropic displacements of Zn"
cfg = [""]
comment = {q( uij_comment( 'Zn' ) )}
xmin = 1
xmax = 600
max_shown = 8
max_shown_reason = {q( max_shown_reason )}

[[plot.data]]
literature = "otoole2001_znf2_uij_zn"

[[plot.data]]
literature = "baurkhan1971_znf2_uij_zn"
extra = true

[[plot]]
kind = "uij"
title = "anisotropic displacements of F"
cfg = [""]
comment = {q( uij_comment( 'F' ) )}
xmin = 1
xmax = 600
max_shown = 8
max_shown_reason = {q( max_shown_reason )}

[[plot.data]]
literature = "otoole2001_znf2_uij_f"

[[plot.data]]
literature = "baurkhan1971_znf2_uij_f"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of ZnF2 was found. The'
                     ' Raman frequencies and sound velocities are in the'
                     ' plot of the phonon dispersion.' )}

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-X", "Gamma-Z"]
direction_vectors = {{ {vectors} }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "porto1967_znf2"

[[plot.data]]
literature = "porto1967_znf2_ir"

[[plot.data]]
literature = "rimai1977_znf2_sound"

[[plot.data]]
literature = "ncrystal_dataprep_phonondb_scaled_znf2"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp1873_znf2"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_pdb}"
extra = true

[[plot.data]]
literature = "materialsproject_mp1873_znf2"
line = true
line_reason = {q( line_reason_mp )}
vdos_of_datafile = "{fn_mp}"
extra = true
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

STOUT = ref( [ 'J.W.Stout', 'E.Catalano' ], 'Heat capacity of zinc fluoride'
             ' from 11 to 300 K. Thermodynamic functions of zinc fluoride.'
             ' Entropy and heat capacity associated with the antiferromagnetic'
             ' ordering of manganous fluoride, ferrous fluoride, cobaltous'
             ' fluoride, and nickelous fluoride', 'Journal of Chemical Physics'
             ' 23 (1955) 2013-2022', 1955, '10.1063/1.1740657' )
OTS = ref( [ "N.J.O'Toole", 'V.A.Streltsov' ], 'Synchrotron X-ray analysis'
           ' of the electron density in CoF2 and ZnF2', 'Acta'
           ' Crystallographica B57 (2001) 128-135', 2001,
           '10.1107/S0108768100017353' )
STEINER = ref( [ 'M.Steiner', 'W.Potzel', 'M.Köfferlein', 'H.Karzel',
                 'W.Schiessl', 'G.M.Kalvius', 'D.W.Mitchell', 'N.Sahoo',
                 'H.H.Klauss', 'T.P.Das', 'R.S.Feigelson', 'G.Schmidt' ],
               'Lattice dynamics and hyperfine interactions in ZnF2 single'
               ' crystals', 'Physical Review B 50 (1994) 13355-13363', 1994,
               '10.1103/PhysRevB.50.13355' )
RIMAI = ref( [ 'D.S.Rimai' ], 'Elastic properties of ZnF2 between 4.2 and'
             ' 300 K', 'Physical Review B 16 (1977) 4069-4077', 1977,
             '10.1103/PhysRevB.16.4069' )
PORTO = ref( [ 'S.P.S.Porto', 'P.A.Fleury', 'T.C.Damen' ], 'Raman spectra of'
             ' TiO2, MgF2, ZnF2, FeF2, and MnF2', 'Physical Review 154 (1967)'
             ' 522-526', 1967, '10.1103/PhysRev.154.522' )
OWN = { 'authors' : [ 'NCrystal developers' ], 'title' : 'Phonons of ZnF2,'
        ' phonondb mp-1873 scaled to the measured heat capacity and Raman'
        f' frequencies, for {fn}', 'publication' : 'ncrystal-dataprep'
        ' (materials/ZnF2_sg136_ZincFlouride)', 'year' : 2026,
        'url' : 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
        'materials/ZnF2_sg136_ZincFlouride/README.md#scaled-phonondb-curves' }
PHONONDB_REF = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                    ' phonopy and phono3py', 'Journal of the Physical Society'
                    ' of Japan 92 (2023) 012001', 2023,
                    '10.7566/JPSJ.92.012001' )

def export_bands( bands, ident, reference, origin, stated_at ):
    series = [ { 'direction' : dn, 'xi' : b['xi'],
                 'frequency_THz' : [ x + 0.0 for x in f ] }
               for dn, b in bands.items() for f in b['branches'] ]
    compare.export_literature(
        ident, reference, origin + ', along (xi,xi,0) (Gamma-M), (xi,0,0)'
        ' (Gamma-X) and (0,0,xi) (Gamma-Z), xi in reciprocal lattice units'
        ' of the tetragonal cell in steps of 0.01, one series per branch,'
        ' followed through crossings by the overlap of the eigenvectors at'
        ' neighbouring wave vectors.', 'dispersion', series,
        terms = 'CC-BY-4.0', stated_at = stated_at, calculated = True )

MP_REF = {
    'authors' : [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                  'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                  'K.A.Persson' ],
    'title' : 'Commentary: The Materials Project: A materials genome approach'
    ' to accelerating materials innovation',
    'publication' : 'APL Materials 1 (2013) 011002', 'year' : 2013,
    'doi' : '10.1063/1.4812323' }

BK = ref( [ 'W.H.Baur', 'A.A.Khan' ], 'Rutile-type compounds. IV. SiO2, GeO2'
          ' and a comparison with other rutile-type structures',
          'Acta Crystallographica B27 (1971) 2133-2139', 1971,
          '10.1107/S0567740871005466' )

def export_uij():
    # uij at 293K, one data set per source and site: U11 (= U22), U33 and
    # U12 (U13 = U23 = 0 by symmetry), F at (x,x,0) as listed in the data
    # file and in the CIF files. Baur and Khan without U33 (not refined).
    o, oe = otoole(), otoole_esd()
    bk = produce.cif_uij( 'cod_9007539.cif' )
    for el in elements:
        pos = ( { 'position' : list( produce.sites[el] ) } if el == 'F'
                else {} )
        def one( comp, u, e = None, el = el, pos = pos ):
            r = { 'site' : el, **pos, 'component' : comp,
                  'temperatures_K' : [ 293.0 ], 'uij_AA2' : [ u ] }
            if e is not None:
                r['uij_err_AA2'] = [ e ]
            return r
        u, e = o[el][0], oe[el]
        compare.export_literature(
            f'otoole2001_znf2_uij_{el.lower()}', OTS,
            f'Anisotropic displacements U11 (= U22), U33 and U12 of {el} in'
            ' ZnF2 at 293 K from synchrotron X-ray diffraction on a single'
            ' crystal sphere (Photon Factory BL14A, 0.84 Aa, R = 0.014,'
            ' corrected for absorption and extinction), as given in COD'
            ' 2103615' + ( ', F at (x,x,0)' if el == 'F' else '' ) + '.',
            'uij', [ one( 'U11', u[0], e[0] ), one( 'U33', u[2], e[1] ),
                     one( 'U12', u[3], e[2] ) ] )
        compare.export_literature(
            f'baurkhan1971_znf2_uij_{el.lower()}', BK,
            f'Anisotropic displacements U11 (= U22) and U12 of {el} in ZnF2 at'
            ' room temperature (taken as 293 K), from a refinement of X-ray'
            ' film data (hk0 reflections), as given in COD 9007539 from Table'
            ' 1 of the publication' + ( ', F at (x,x,0)' if el == 'F' else '' )
            + '. U33 is left out: it was not refined.',
            'uij', [ one( 'U11', bk[el][0] ), one( 'U12', bk[el][3] ) ] )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final, with
    # the unscaled phonondb and the Materials Project as extra data files.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_pdb )
    compare.export_datafile( fn_mp )
    T, cp = produce.stout_cp()
    compare.export_literature(
        'stout1955_znf2', STOUT,
        'Heat capacity of ZnF2 per mol of ZnF2 from 11 to 299 K by adiabatic'
        ' calorimetry on 269.44 g of crystals grown from the melt and'
        ' crushed (0.5 to 4 mm), Table I of the publication: Delta H / Delta'
        ' T at the mean temperature of each measurement (converted from cal'
        ' with 1 cal = 4.1840 J). Stated accuracy of the smoothed values 3%'
        ' at 15 K, 1% at 20 K, 0.2% from 40 to 200 K, 0.5% at 300 K.',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : [ round( x, 4 )
                                                  for x in cp ] } ] )
    Ts, _, S = produce.stout_smooth()
    compare.export_literature(
        'stout1955_znf2_entropy', STOUT,
        'Entropy of ZnF2 per mol of ZnF2 from 15 to 300 K, Table II of the'
        ' publication, the integral of Cp/T of the measured heat capacity'
        ' (0.008 cal/(K mol) extrapolated below 10 K), converted from cal'
        ' with 1 cal = 4.1840 J. S(298.16 K) = 17.61(3) cal/(K mol).',
        'entropy', [ { 'temperatures_K' : Ts.tolist(),
                       's_J_per_K_mol' : [ round( x, 4 ) for x in S ] } ] )
    o = otoole()
    for el in elements:
        compare.export_literature(
            f'otoole2001_znf2_{el.lower()}', OTS,
            f'Mean squared displacement (Ueq) of {el} in ZnF2 at 293 K, from'
            ' the anisotropic displacements of synchrotron X-ray diffraction'
            ' on a single crystal sphere (Photon Factory BL14A, 0.84 Aa,'
            ' R = 0.014, corrected for absorption and extinction), as given in'
            ' COD 2103615.',
            'msd', [ { 'temperatures_K' : [ 293.0 ],
                       'msd_AA2' : [ o[el][1] ],
                       'msd_err_AA2' : [ o[el][2] ] } ] )
    _, st, se = steiner()
    compare.export_literature(
        'steiner1994_znf2_zn', STEINER,
        'Mean squared displacement of Zn in ZnF2 at 4.2 K, from the'
        ' anisotropic Lamb-Mössbauer factor of the 93.31 keV resonance of'
        ' 67Zn in single crystals, f = 2.4(1)%, 2.3(2)% and 1.4(2)% along'
        ' the principal axes of the electric field gradient (x along c, y'
        ' and z in the ab plane), Table III of the publication (statistical'
        ' errors only): the mean of <x^2> = -ln(f)/k^2 over the three'
        ' orthogonal axes (k = 47.29 1/Aa).',
        'msd', [ { 'temperatures_K' : [ 4.2 ],
                   'msd_AA2' : [ round( st, 6 ) ],
                   'msd_err_AA2' : [ round( se, 6 ) ] } ] )
    compare.export_literature(
        'porto1967_znf2', PORTO,
        'Frequencies of the Raman-active phonons of a single crystal of ZnF2'
        ' at the zone centre at room temperature (taken as 293 K), Table I'
        ' of the publication, one series per representation.',
        'dispersion', [ { 'temperature_K' : 293.0, 'direction' : 'Gamma',
                          'branch' : k, 'method' : 'Raman', 'xi' : [ 0.0 ],
                          'wavenumber_invcm' : [ v ] }
                        for k, v in raman().items() ] )
    compare.export_literature(
        'porto1967_znf2_ir', PORTO,
        'Frequencies of the infrared-active transverse (TO) and longitudinal'
        ' (LO) optical phonons of ZnF2 at the zone centre, Tables II and III'
        ' of the publication, quoted there from A. S. Barker, Jr., Physical'
        ' Review 136 (1964) A1290 (temperature not stated), one series per'
        ' mode. The LO frequencies of the Eu modes are for wave vectors in'
        ' the (001) plane, that of the A2u mode along [001].', 'dispersion',
        [ { 'direction' : 'Gamma', 'branch' : lbl, 'method' : 'IR',
            'xi' : [ 0.0 ], 'wavenumber_invcm' : [ v ] }
          for k in ( 'TO', 'LO' ) for lbl, v in ir_labels( k ) ] )
    rho = density()
    compare.export_literature(
        'rimai1977_znf2_sound', RIMAI,
        'Sound velocities of ZnF2 at room temperature (taken as 293 K), from'
        ' the adiabatic elastic constants measured by pulse superposition on'
        ' a single crystal, as given in the abstract of the publication'
        ' (C11 = 125.5, C12 = 91.8, C13 = 83.0, C33 = 192.2, C44 = 39.5,'
        ' C66 = 80.7 GPa), v = sqrt(C/rho) with the X-ray density'
        f' {rho:.3f} g/cm3 (cell of Baur and Khan 1971), along [001]'
        ' (Gamma-Z: C33, C44), [100] (Gamma-X: C11, C44, C66) and [110]'
        ' (Gamma-M: (C11+C12+2C66)/2, (C11-C12)/2, C44), one series per'
        ' wave, with the polarisation of the transverse waves (TA) in its'
        ' label.',
        'sound_velocity', [ {
            'temperature_K' : 293.0, 'direction' : dn,
            'branch' : 'LA' if p == d else f'TA {p}',
            'velocity_m_per_s' : round( 1e3 * v ), 'method' : 'ultrasound' }
                            for d, p, dn, v in sound_meas() ] )
    export_uij()
    uuid = produce.phonondb_uuid
    bd = calc_bands()
    export_bands(
        bd['phonondb'], 'togo_phonondb_mp1873_znf2', PHONONDB_REF,
        'Phonon branches of ZnF2 calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        ' from Born charges), entry mp-1873,'
        f' https://mdr.nims.go.jp/datasets/{uuid}, the same calculation as'
        f' the phonon spectra of {fn_pdb}',
        f'https://mdr.nims.go.jp/datasets/{uuid}' )
    export_bands(
        bd['scaled'], 'ncrystal_dataprep_phonondb_scaled_znf2', OWN,
        'Phonon branches of ZnF2 calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-1873, with the frequencies above 30'
        f' meV scaled by {SHI:.3f} and those below 15 meV by {SLO:.3f}'
        ' (linear in between), as the phonon spectra of'
        f' {fn}',
        f'https://mdr.nims.go.jp/datasets/{uuid}' )
    export_bands(
        bd['mp'], 'materialsproject_mp1873_znf2', MP_REF,
        'Phonon branches of ZnF2 calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, 3x3x4 supercell, with'
        ' the non-analytic term from Born charges), entry mp-1873,'
        ' https://www.materialsproject.org/materials/mp-1873, the same'
        f' calculation as the phonon spectra of {fn_mp}',
        'https://next-gen.materialsproject.org/about/terms' )

def main():
    structures()
    check_uij()
    print_uij()
    plot_uij()
    plot_vdos()
    plot_vdos_axes()
    plot_heatcapacity()
    print_cp_cv()
    plot_thermo()
    plot_msd()
    plot_xs()
    zone_centre()
    plot_dispersion()
    element_data()
    summary()
    datalib()

if __name__ == '__main__':
    main()
