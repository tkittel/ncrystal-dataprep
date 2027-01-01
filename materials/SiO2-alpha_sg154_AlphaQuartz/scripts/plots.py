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
# effect of the uij on Bragg scattering, VDOS curves, heat capacity against
# NBS Monograph 21 (Corruccini and Gniewek 1960) and Hemingway (1987), heat
# capacity and entropy against NIST-JANAF, msd against single crystal
# diffraction, total cross sections against EXFOR, the cross sections of
# the file of NCrystal and of the proposed one, and the dispersion of
# phonondb and the Materials Project against Strauch and Dorner (1993).
# Also a check of the uij with independent structure factors, and the
# files for ncrystal-datalib.

import itertools
import re

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fractions

from ncdataprep import compare, matutils, plots, review

name = 'Alpha-quartz'
elements = ( 'Si', 'O' )
KEEP = compare.proposed( 'VDOS of VASP, Phonopy and OCLIMAX (Ramic)' )
PDB = compare.candidate( 'phonondb mp-7000 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-6930 (pheasy)' )
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
phonondb_uuid = 'ee371b43-32fd-4451-a705-f02fe8f2fb2d'
directions = ( 'Gamma-A', 'Gamma-K-M' )
uij_comps = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )
# Isothermal bulk modulus (GPa) from acoustic data, as given by Levien et
# al. (1980), for Cp - Cv.
bulk_modulus = 37.1

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( KEEP, out( fn ) ), ( PDB, out( fn_pdb ) ), ( MP, out( fn_mp ) ) )

def rows( f ):
    return produce.rows( f )

def structures():
    cifs = ( ( 'COD 9013321 (Antao 2008, X-ray powder)',
               inp( 'cod_9013321.cif' ), None ),
             # Kihara and Levien: origin shifted by c/3, hence permissive.
             ( 'COD 9005017 (Kihara 1990, X-ray, 298K)',
               inp( 'cod_9005017.cif' ), None, True ),
             ( 'COD 2300370 (Lignie 2012, X-ray, 298K)',
               inp( 'cod_2300370.cif' ), None ),
             ( 'COD 9000775 (Levien 1980, X-ray)', inp( 'cod_9000775.cif' ),
               None, True ),
             ( 'COD 5000035 (Will 1988)', inp( 'cod_5000035.cif' ), None ),
             ( 'COD 2100188 (Caspi 2005)', inp( 'cod_2100188.cif' ), None ),
             ( 'mp-6930 (relaxed)', inp( 'mp-6930.cif' ), None ) )
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           f'NCrystal {matutils.release_version()} file', cifs )
    review.print_distances( s, ( ( 'Si', 'O', 4 ), ) )
    review.plot_structures( s, 2, name )

def check_uij():
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ *u[:4], -u[4], -u[5] ]
                      if el == 'O' else u, 'U13, U23 of O negated' )

def with_uij( uij ):
    # The data file with other uij (None: isotropic), Bragg only.
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    c.set_atomsites( [ ( el, *p, *( [ uij[el] ] if uij[el] else [] ) )
                       for el, p in produce.sites.items() ] )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_uij():
    # Bragg cross sections with the uij of phonondb (file), of Kihara (1990,
    # X-rays at 298K) and of Wright and Lehmann (1981, neutrons), and without
    # uij. The positions of Kihara and of Wright and Lehmann are those of the
    # file shifted by c/3 (same representative sites), so their uij apply.
    plt = plots.plt()
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = with_uij( { s[0] : s[4] for s in produce.site_list() }
                    ).scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'file (uij of phonondb)' )
    for i, ( lbl, u ) in enumerate( (
            ( 'uij of Kihara 1990 (X-rays, 298K)', produce.kihara()[298] ),
            ( 'uij of Wright and Lehmann 1981 (neutrons)',
              produce.wright( 'This work' ) ),
            ( 'no uij', { 'Si' : None, 'O' : None } ) ) ):
        xs = with_uij( u ).scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i+1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i+1}', label = lbl )
        print( f'Bragg, {lbl}: max |difference| to the file '
               f'{np.abs( xs - ref ).max():.4f} barn/atom, rms '
               f'{np.sqrt( np.mean( ( xs - ref )**2 ) ) / ref.mean():.2%}'
               ' of the mean' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( f'{name} at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to the file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )

def below_grid():
    # Share of the modes and of the msd at 293K from the E^2 law below the
    # first point of the VDOS of the file, and how much the Bragg cross
    # sections change with the msd: the file at 306K, where its msd are
    # about 4% larger than at 293K (NCrystal keeps the cell).
    for e, ( modes, msd ) in produce.msd_below_grid( out( fn ) ).items():
        print( f'{e}: below the grid {modes:.2%} of the modes, {msd:.1%} of'
               ' the msd at 293K' )
    m0, m1 = review.msd_at( out( fn ), 293 ), review.msd_at( out( fn ), 306 )
    wl = np.linspace( 0.5, 7.0, 2601 )
    a, b = ( NC.load( f'{out( fn )};temp={t}K;comp=bragg' ).scatter.xsect(
        wl = wl ) for t in ( 293, 306 ) )
    sel = a > 0.01
    print( 'msd at 306K / 293K - 1: ' + ', '.join(
        f'{e} {m1[e] / m0[e] - 1:+.1%}' for e in elements )
           + f'. Bragg: largest change {np.abs( b - a ).max():.3f} barn/atom,'
           f' {( ( b - a ) / a )[sel].max():+.1%} to'
           f' {( ( b - a ) / a )[sel].min():+.1%}, rms'
           f' {np.sqrt( np.mean( ( b - a )**2 ) ) / a.mean():.1%} of the mean' )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.17 )

def cp_minus_cv( T ):
    # Cp - Cv (J/(K mol SiO2)) = T V beta^2 K_T, with V and the volume
    # expansion beta from the cells of Kihara (1990, Table 1, beta at the
    # middle of each interval, interpolated) and K_T of Levien et al.
    r = rows( 'kihara1990_table1.csv' )
    t = np.array( [ float( x['T_K'] ) for x in r ] )
    V = np.array( [ produce.value( x['V_A3'] ) for x in r ] )
    tm = 0.5 * ( t[1:] + t[:-1] )
    beta = np.diff( V ) / np.diff( t ) / ( 0.5 * ( V[1:] + V[:-1] ) )
    Vm = np.interp( T, t, V ) / 3 * 1e-30 * 6.02214076e23
    return T * Vm * np.interp( T, tm, beta )**2 * bulk_modulus * 1e9

def plot_heatcapacity():
    # Cv of the candidates against Cp of NBS Monograph 21 (10 to 300K) and
    # of Hemingway (1987, 340 to 600K), per mol of atoms, and Cv/Cp-1 with
    # (Cv-Cp)/Cp estimated from the thermal expansion. Printed: Cv/Cp-1.
    plt = plots.plt()
    T, cp = produce.corruccini()
    Th, cph, _ = produce.hemingway()
    cph = cph / 3
    Tc = np.geomspace( 5, 600, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        r = compare.cv_file( f, T ) / cp - 1
        rh = compare.cv_file( f, Th ) / cph - 1
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2.5, **st )
        axs[1].plot( Th, 100 * rh, marker = 's', ms = 2.5, **st )
        print( f'{lbl}: Cv/Cp-1 (NBS Monograph 21) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True ) ) )
        print( f'{lbl}: Cv/Cp-1 (Hemingway) ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( Th, rh, strict = True )
            if np.isclose( t, [ 340.3, 399.0, 448.3, 498.1, 546.9, 597.1 ],
                           atol = 0.1 ).any() ) )
    axs[0].plot( T, cp, 'ko', ms = 2.5, label = compare.measured(
        'Cp, NBS Monograph 21 (smoothed)' ) )
    axs[0].plot( Th, cph, 'ks', ms = 2.5, mfc = 'none',
                 label = compare.measured( 'Cp, Hemingway 1987 (DSC)' ) )
    tt = np.linspace( 10, 600, 120 )
    cpt = np.interp( tt, np.concatenate( [ T, Th ] ),
                     np.concatenate( [ cp, cph ] ) )
    d = cp_minus_cv( tt ) / 3 / cpt
    axs[1].plot( tt, -100 * d, 'k:', lw = 1,
                 label = '-(Cp-Cv)/Cp from thermal expansion' )
    for t in ( 298, 400, 500, 600 ):
        print( f'(Cp-Cv)/Cp at {t}K: {np.interp( t, tt, d ):.2%}' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylim( -10, 50 )
    axs[1].set_xlim( 8, 600 )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_thermo():
    review.plot_thermo( dyn(), 'O-037', 3, 840,
                        ( 100, 200, 298.15, 500, 800 ) )
    S, dS = produce.codata_s298
    for lbl, f in dyn():
        s = 3 * compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S(298.15K) {s:.2f} J/(K mol SiO2), CODATA {S:.2f}'
               f'({100 * dS:.0f}), {s / S - 1:+.1%}' )

def measured_ueq():
    # (label, [T], {element: [Ueq]}) of the single crystal refinements.
    k = produce.kihara()
    T = sorted( k )
    return [ ( 'Kihara 1990, X-rays', T,
               { e : [ produce.ueq( k[t][e] ) for t in T ]
                 for e in elements } ),
             ( 'Wright and Lehmann 1981, neutrons', [ 298 ],
               { e : [ produce.ueq( u ) ] for e, u in
                 produce.wright( 'This work' ).items() } ),
             ( 'Le Page and Donnay 1976, X-rays', [ 293 ],
               { e : [ produce.ueq( u ) ] for e, u in
                 produce.wright( 'Le Page and Donnay (1)' ).items() } ),
             ( 'Levien et al. 1980, X-rays', [ 293 ],
               { e : [ produce.ueq( u ) ] for e, u in
                 produce.levien().items() } ),
             ( 'Lignie et al. 2012, X-rays', [ 298 ],
               { e : [ produce.ueq( u ) ] for e, u in
                 produce.lignie.items() } ) ]

def plot_msd():
    # msd of the candidates against the Ueq of single crystal diffraction,
    # and, printed, data/curve - 1.
    plt = plots.plt()
    T = np.linspace( 5, 850, 80 )
    meas = measured_ueq()
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in dyn() ]
    for k, ( ax, e ) in enumerate( zip( axs, elements, strict = True ) ):
        for ( lbl, _ ), m, st in zip( dyn(), msd, compare.styles(
                [ lb for lb, _ in dyn() ] ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if k else None,
                     **st )
        for ( lbl, t, u ), mk in zip( meas, 'odv^<', strict = True ):
            ax.plot( t, u[e], mk, ms = 4, mfc = 'none', color = 'k',
                     label = compare.measured( lbl ) if k else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 850 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, t, u in meas:
        for i, tt in enumerate( t ):
            print( f'{lbl}, {tt}K: ' + ', '.join(
                f'{e} {u[e][i]:.5f} ' + ' '.join(
                    f'{u[e][i] / v[e] - 1:+.0%}' for v in
                    ( review.msd_at( f, tt ) for _, f in dyn() ) )
                for e in elements ) + ' (data/curve - 1 in the order of'
                   ' dyn())' )
    for lbl, d in ( ( 'Kihara 1990, 298K', produce.kihara()[298] ),
                    ( 'Wright and Lehmann 1981',
                      produce.wright( 'This work' ) ),
                    ( 'Le Page and Donnay 1976',
                      produce.wright( 'Le Page and Donnay (1)' ) ),
                    ( 'Levien et al. 1980', produce.levien() ),
                    ( 'Lignie et al. 2012', produce.lignie ),
                    ( 'file (phonondb)', { s[0] : s[4] for s in
                                            produce.site_list() } ) ):
        print( f'{lbl}: uij ' + '; '.join(
            f'{e} {[ round( float( x ), 5 ) for x in d[e] ]} anisotropy '
            f'{produce.anisotropy( d[e] ):.3f}' for e in elements ) )

def cartesian( u, a = 4.9137, c = 5.4047 ):
    # Cartesian displacement tensor (Aa^2) of uij of the hexagonal cell.
    A = produce.lattice( a, c )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return A @ N @ U @ N @ A.T

def anisotropic_msd( t = 298 ):
    # msd along the principal axes of the uij of the data files at t (K):
    # the uij shape of phonondb scaled to the msd of the VDOS, as NCrystal
    # uses it. Against the single crystal refinements at room temperature,
    # projected on the same axes, and the angle between the axes of largest
    # msd.
    shape = { s[0] : cartesian( s[4] ) for s in produce.site_list() }
    meas = ( ( 'Wright and Lehmann 1981', produce.wright( 'This work' ) ),
             ( 'Kihara 1990, 298K', produce.kihara()[298] ),
             ( 'Le Page and Donnay 1976',
               produce.wright( 'Le Page and Donnay (1)' ) ),
             ( 'Levien et al. 1980', produce.levien() ),
             ( 'Lignie et al. 2012', produce.lignie ) )
    for lbl, f in dyn():
        m = review.msd_at( f, t )
        for e in elements:
            w, v = np.linalg.eigh( shape[e] * 3 * m[e]
                                   / np.trace( shape[e] ) )
            print( f'{lbl}, {e} at {t}K: principal msd ' + ' '.join(
                f'{x:.4f}' for x in w ) + ' Aa^2' )
            for ml, d in meas:
                U = cartesian( d[e] )
                p = [ v[:, i] @ U @ v[:, i] for i in range( 3 ) ]
                ang = np.degrees( np.arccos( min( 1.0, abs(
                    v[:, 2] @ np.linalg.eigh( U )[1][:, 2] ) ) ) )
                print( f'  {ml}: ' + ' '.join( f'{x:.4f}' for x in p )
                       + ', file/measured ' + ' '.join(
                           f'{a / b:.2f}' for a, b in zip( w, p,
                                                           strict = True ) )
                       + f', axis of largest msd {ang:.0f} deg apart' )

def single_crystal_ratio( f, s, cfg = ';bragg=0', T = 293.15 ):
    # Measured/calculated of an EXFOR subentry (per SiO2) for a data file.
    E, xs, _ = compare.exfor( s )
    m = NC.load( f'{f};temp={T}K{cfg}' )
    return E, xs / 3 / compare.total_xs( m, NC.ekin2wl( E ) )

exfor_sc = ( ( '14225002', 'Harvey and Smith (ORELA), single crystal' ),
             ( '11586002', 'Rustad et al. 1965, single crystal' ) )
exfor_epi = ( ( '20603002', 'Waschkowski and Koester 1976' ),
              ( '11026013', 'Rayburn and Wollan 1965' ),
              ( '31503002', 'Blostein and Dawidowski, vitreous silica' ) )

def plot_exfor():
    # Single crystal total cross sections (EXFOR, per SiO2) against the
    # candidates without Bragg scattering, and measured/calculated, with the
    # NCrystal 4.4 file. Printed: mean ratios in energy bins. Also the
    # epithermal values against the full cross sections.
    plt = plots.plt()
    E = np.geomspace( 5e-4, 10, 600 )
    files = ( ( compare.old( 'without uij' ), inp( fn ) ), *dyn() )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    bins = ( 0.0015, 0.004, 0.01, 0.03, 0.1, 0.3, 1, 3, 100 )
    labels = [ lb for lb, _ in files ]
    for ( lbl, f ), st in zip( files, compare.styles( labels ),
                               strict = True ):
        if lbl == files[0][0]:
            st = { **st, 'ls' : ':', 'lw' : 1.2 }  # noqa: PLW2901
        m = NC.load( f'{f};temp=293.15K;bragg=0' )
        axs[0].plot( E, compare.total_xs( m, NC.ekin2wl( E ) ), label = lbl,
                     **st )
        for ( s, _ ), mk in zip( exfor_sc, 'os', strict = True ):
            e, r = single_crystal_ratio( f, s )
            if lbl == KEEP:
                axs[1].plot( e, r, mk, ms = 2, mfc = 'none', color = 'k' )
            print( f'EXFOR {s} / {lbl} (bragg=0): ' + ', '.join(
                f'{lo:g}-{hi:g}eV {r[( e >= lo ) & ( e < hi )].mean():.3f}'
                for lo, hi in itertools.pairwise( bins )
                if ( ( e >= lo ) & ( e < hi ) ).any() ) )
        for s, _ in exfor_epi:
            e, r = single_crystal_ratio( f, s, cfg = '' )
            print( f'EXFOR {s} / {lbl} (polycrystal): ' + ', '.join(
                f'{lo:g}-{hi:g}eV {r[( e >= lo ) & ( e < hi )].mean():.3f}'
                for lo, hi in itertools.pairwise( bins )
                if ( ( e >= lo ) & ( e < hi ) ).any() ) )
    for ( s, lbl ), mk in zip( exfor_sc, 'os', strict = True ):
        e, xs, _ = compare.exfor( s )
        axs[0].plot( e, xs / 3, mk, ms = 2, mfc = 'none', color = 'k',
                     label = compare.measured( f'{lbl} ({s}), /3' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, 8 )
    axs[0].set_title( 'Single crystals, curves without Bragg scattering, '
                      '293.15 K', loc = 'left', fontsize = 8 )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( f'Measured / {fn}\n(bragg=0)' )
    axs[1].set_ylim( 0.7, 1.5 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( E[0], E[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def plot_xs():
    review.plot_xs( ( ( f'NCrystal {matutils.release_version()} file',
                        inp( fn ), '--' ),
                      ( 'proposed file', out( fn ), '-' ) ),
                    ( 293.15, 77 ) )

def strauch():
    # Points of Strauch and Dorner (1993, Tables 1 to 4): {direction:
    # [(representation, xi, f (THz))]}.
    res = {}
    for i, ( dn, rep ) in enumerate( ( ( 'Gamma-A', 'Delta1' ),
                                       ( 'Gamma-A', 'Delta2' ),
                                       ( 'Gamma-A', 'Delta3' ),
                                       ( 'Gamma-K-M', 'T1' ) ), 1 ):
        for r in rows( f'strauch1993_table{i}.csv' ):
            for k, v in r.items():
                if k != 'xi' and v:
                    res.setdefault( dn, [] ).append(
                        ( rep, float( r['xi'] ), float( v ) ) )
    return res

def calc_bands():
    return { k : review.phonopy_results( k )['bands']
             for k in ( 'phonondb', 'mp' ) }

def plot_dispersion():
    # Branches of phonondb and the Materials Project against the points of
    # Strauch and Dorner (1993), and, printed, the mean and rms of
    # f/f_calc-1 against the nearest calculated branch at the xi of each
    # point (optimistic, as a point can be matched to the wrong branch),
    # and the lowest branch along Gamma-A against Delta3 nu1.
    plt = plots.plt()
    meas = strauch()
    calc = calc_bands()
    lbl = { 'phonondb' : PDB, 'mp' : MP }
    # Upper row all branches, lower row below 8 THz.
    fig, axs = plt.subplots( 2, 2, figsize = ( 8.0, 7.6 ), sharex = True,
                             layout = 'constrained' )
    sts = dict( zip( lbl.values(), compare.styles( list( lbl.values() ) ),
                     strict = True ) )
    mks = { 'Delta1' : 's', 'Delta2' : 'o', 'Delta3' : 'd', 'T1' : 'v' }
    for row, ymax in zip( axs, ( 40, 8 ), strict = True ):
        for ax, dn in zip( row, directions, strict = True ):
            first = ymax == 8 and dn == directions[0]
            for k, b in calc.items():
                st = sts[lbl[k]]
                for i, f in enumerate( b[dn]['branches'] ):
                    ax.plot( b[dn]['xi'], f, lw = 0.7, color = st['color'],
                             ls = st['ls'],
                             label = lbl[k] if i == 0 and first else None )
            for rep in sorted( { r[0] for r in meas[dn] } ):
                p = [ r for r in meas[dn] if r[0] == rep ]
                ax.plot( [ r[1] for r in p ], [ r[2] for r in p ], mks[rep],
                         ms = 3.5, mfc = 'none', mec = 'k',
                         label = compare.measured( f'{rep}, 20K' )
                         if ymax == 8 else None )
            ax.set_title( dn, fontsize = 9 )
            ax.set_xlim( 0, 0.5 )
            ax.set_ylim( 0, ymax )
        row[0].set_ylabel( 'Frequency [THz]' )
    for ax in axs[1]:
        ax.set_xlabel( 'xi [r.l.u.]' )
    fig.legend( loc = 'outside lower center', ncols = 3, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for k, b in calc.items():
        dev = { dn : [] for dn in directions }
        for dn in directions:
            xi = np.array( b[dn]['xi'] )
            br = np.array( b[dn]['branches'] )
            for _, x, f in meas[dn]:
                fc = np.array( [ np.interp( x, xi, y ) for y in br ] )
                dev[dn].append( f / fc[np.abs( fc - f ).argmin()] - 1 )
        allv = np.concatenate( [ dev[dn] for dn in directions ] )
        print( f'dispersion {k}: f/f_calc-1 mean {allv.mean():+.1%} rms '
               f'{np.sqrt( ( allv**2 ).mean() ):.1%} ({len( allv )} points); '
               + ', '.join( f'{dn} {np.mean( dev[dn] ):+.1%}/'
                            f'{np.sqrt( np.mean( np.square( dev[dn] ) ) ):.1%}'
                            for dn in directions ) )
        xi = np.array( b['Gamma-A']['xi'] )
        low = np.array( b['Gamma-A']['branches'] ).min( axis = 0 )
        print( f'dispersion {k}: lowest branch along Gamma-A against Delta3'
               ' nu1: ' + ', '.join(
                   f'{x:g} {np.interp( x, xi, low ):.2f} ({f:.2f}, '
                   f'{np.interp( x, xi, low ) / f - 1:+.0%})'
                   for rep, x, f in meas['Gamma-A']
                   if rep == 'Delta3' and f < 2.5 ) )
        g = np.sort( np.array( b['Gamma-A']['branches'] )[:, 0] )
        print( f'dispersion {k}: lowest optical modes at Gamma ' + ', '.join(
            f'{x:.2f}' for x in g[3:9] ) + ' THz (measured, Tables 1 to 4: '
               '3.84, 6.21, 6.53, 7.95, 10.44, 10.68)' )

def summary():
    review.summary( [ ( f'NCrystal {matutils.release_version()} file',
                        inp( fn ) ), *dyn() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    for k in ( 'phonondb', 'mp' ):
        print( f'{k}: cell', review.phonopy_results( k )['cell'] )

def facts():
    # Numbers for the comments of the validation plots.
    T, cp = produce.corruccini()
    d = { 'cv' : {}, 's' : {}, 'msd298' : {} }
    k298 = produce.kihara()[298]
    for key, f in ( ( 'file', out( fn ) ), ( 'pdb', out( fn_pdb ) ),
                    ( 'mp', out( fn_mp ) ) ):
        d['cv'][key] = dict( zip( T, compare.cv_file( f, T ) / cp - 1,
                                  strict = True ) )
        d['s'][key] = ( 3 * compare.entropy_file( f, [ 298.15 ] )[0]
                        / produce.codata_s298[0] - 1 )
        m = review.msd_at( f, 298 )
        d['msd298'][key] = { e : m[e] / produce.ueq( k298[e] ) - 1
                             for e in elements }
    sel = ( T >= 20 ) & ( T <= 300 )
    d['cv_file_range'] = ( min( d['cv']['file'][t] for t in T[sel] ),
                           max( d['cv']['file'][t] for t in T[sel] ) )
    m = NC.load( f'{out( fn )};temp=293.15K;bragg=0' )
    d['sc'] = produce.single_crystal( m )
    d['below'] = produce.msd_below_grid( out( fn ) )
    # Relative change of the total cross section (bragg=0) from 1meV to
    # 0.3eV by the uij (file against the same without uij).
    E = np.geomspace( 1e-3, 0.3, 300 )
    iso = review.with_curves( produce.composer( '', with_uij = False ),
                              produce.old() ).load( 'temp=293.15K;bragg=0' )
    r = compare.total_xs( m, NC.ekin2wl( E ) ) / compare.total_xs(
        iso, NC.ekin2wl( E ) ) - 1
    d['uij_xs'] = ( float( -r.max() ), float( -r.min() ) )
    print( 'uij lower the cross section (bragg=0) from 1meV to 0.3eV by'
           f' {d["uij_xs"][0]:.2%} to {d["uij_xs"][1]:.2%}' )
    E, xs, _ = compare.exfor( '20603002' )
    d['waschkowski'] = float( np.mean( xs / 3 / compare.total_xs(
        NC.load( f'{out( fn )};temp=293.15K' ), NC.ekin2wl( E ) ) ) - 1 )
    Th, cph, _ = produce.hemingway()
    E, xs, _ = compare.exfor( '11026013' )
    d['rayburn'] = float( np.mean( xs / 3 / compare.total_xs(
        NC.load( f'{out( fn )};temp=293.15K' ), NC.ekin2wl( E ) ) ) - 1 )
    tt = np.array( [ 298.0, 500.0 ] )
    cpt = np.interp( tt, np.concatenate( [ T, Th ] ),
                     np.concatenate( [ 3 * cp, cph ] ) )
    d['cpcv'] = cp_minus_cv( tt ) / cpt
    ph = { k : review.phonopy_results( k ) for k in ( 'phonondb', 'mp' ) }
    d['imag'] = { k : ( v['n_imaginary'], v['min_frequency_THz'] )
                  for k, v in ph.items() }
    d['mesh'] = ph['mp']['mesh']
    d['d2'] = { k : max( v['bands'][dn]['max_second_difference']
                         for dn in directions ) for k, v in ph.items() }
    d['at_A'] = {}
    for k, v in ph.items():
        b = v['bands']['Gamma-A']
        d['at_A'][k] = float( np.array( b['branches'] )[:, -1].min() )
    xi = np.array( ph['phonondb']['bands']['Gamma-A']['xi'] )
    low = np.array( ph['phonondb']['bands']['Gamma-A']['branches'] ).min(
        axis = 0 )
    r = [ np.interp( x, xi, low ) / f - 1 for rep, x, f in strauch()['Gamma-A']
          if rep == 'Delta3' and f < 1.6 ]
    d['pdb_delta3'] = ( min( r ), max( r ) )
    d['uij298'] = { e : [ x * review.msd_at( out( fn ), 298 )[e]
                          / produce.ueq( u ) for x in u ]
                    for e, *_, u in ( ( s[0], s[4] )
                                      for s in produce.site_list() ) }
    d['k298'] = k298
    files = { 'file' : out( fn ), 'pdb' : out( fn_pdb ), 'mp' : out( fn_mp ) }
    # Single crystals: measured/curve at 1.5 to 4meV and 4meV to 0.3eV
    # (Harvey and Smith divided by their offset at 3 to 100eV).
    d['sc_bins'] = {}
    for key, f in files.items():
        m = NC.load( f'{f};temp=293.15K;bragg=0' )
        off = produce.exfor_ratio( m, '14225002', 3, 100 )
        d['sc_bins'][key] = { ( s, lo ) : produce.exfor_ratio(
            m, s, lo, hi ) / ( off if s == '14225002' else 1 )
            for s in ( '11586002', '14225002' )
            for lo, hi in ( ( 0.0015, 0.004 ), ( 0.004, 0.3 ) ) }
    # Largest relative difference of the cross sections without Bragg
    # scattering to those of the proposed file, at 293.15K (0.5meV to
    # 10eV) and at 77K below 5meV, with the share of absorption there.
    d['xs'] = {}
    for t, emax in ( ( 293.15, 10.0 ), ( 77.0, 0.005 ) ):
        E = np.geomspace( 5e-4, emax, 200 )
        ref = NC.load( f'{out( fn )};temp={t}K;bragg=0' )
        x0 = ref.scatter.xsect( E ) + ref.absorption.xsect( E )
        for key in ( 'pdb', 'mp' ):
            m = NC.load( f'{files[key]};temp={t}K;bragg=0' )
            r = ( m.scatter.xsect( E ) + m.absorption.xsect( E ) ) / x0 - 1
            d['xs'][key, t] = float( r[np.abs( r ).argmax()] )
        d['xs']['absorption', t] = float( ( ref.absorption.xsect( E )
                                            / x0 ).min() )
    m0 = review.msd_at( out( fn ), 293 )
    d['msd_rel'] = { key : { e : review.msd_at( f, 293 )[e] / m0[e] - 1
                             for e in elements }
                     for key, f in files.items() if key != 'file' }
    # Room temperature refinements: their range relative to Kihara at 298K,
    # and each curve against their mean.
    rt = produce.room_temperature_ueq()
    d['rt_range'] = { e : ( min( v[e] for v in rt.values() )
                            / produce.ueq( k298[e] ) - 1,
                            max( v[e] for v in rt.values() )
                            / produce.ueq( k298[e] ) - 1 )
                      for e in elements }
    d['rt_mean'] = { key : { e : review.msd_at( f, 298 )[e] / np.mean(
        [ v[e] for v in rt.values() ] ) - 1 for e in elements }
                     for key, f in files.items() }
    return d

def pct( x, digits = 0 ):
    return f'{100 * x:+.{digits}f}%'

def rel( x, digits = 0 ):
    # 'n% above' or 'n% below'.
    return f'{100 * abs( x ):.{digits}f}% {"above" if x > 0 else "below"}'

def validation( d ):
    cv = d['cv']
    def at( key, t ):
        return pct( cv[key][t] )
    ru_lo, ru_hi, ha_lo, ha_hi, ha_off = d['sc']
    n_mp, f_mp = d['imag']['mp']
    mesh = 'x'.join( str( x ) for x in d['mesh'] )
    u, k = d['uij298'], d['k298']
    def sc( key, sub, lo ):
        return f"{d['sc_bins'][key][sub, lo]:.2f}"
    xs, mr = d['xs'], d['msd_rel']
    def uij( e, comps ):
        idx = [ uij_comps.index( c ) for c in comps ]
        return ( ', '.join( f'{u[e][i]:.4f}' for i in idx ) + ' Å², measured '
                 + ', '.join( f'{k[e][i]:.4f}' for i in idx ) )
    return re.sub( r' *\\\n', ' ', f"""\
# Validation of {fn} against the total cross
# sections of single crystals and at epithermal energies, the heat capacity,
# the entropy, the displacements (msd and uij) from single crystal
# diffraction, and the phonon dispersion.

[[datafile]]
file = "{fn_pdb}"
label = "phonondb (PBEsol)"
reason = "VDOS from the phonons of phonondb (mp-7000, PBEsol, at a cell 1% \\
larger than the measured one). Its lowest phonons are too soft: the lowest \\
branch at A is at {d['at_A']['phonondb']:.2f} THz, against 1.90 THz \\
measured, so its heat capacity is {rel( cv['pdb'][20] )} the measured one \\
at 20 K, {rel( cv['pdb'][50] )} at 50 K and {rel( cv['pdb'][100] )} at \\
100 K, and its entropy at 298.15 K {rel( d['s']['pdb'], 1 )} the CODATA \\
value ({fn}: {at( 'file', 20 )}, {at( 'file', 50 )}, {at( 'file', 100 )} \\
and {pct( d['s']['file'], 1 )}). Its msd at 293 K are \\
{100 * mr['pdb']['Si']:.0f}% (Si) and {100 * mr['pdb']['O']:.0f}% (O) \\
larger, closer to Kihara (1990), and its cross sections without Bragg \\
scattering up to {100 * xs['pdb', 293.15]:.0f}% higher, closer to the single \\
crystals at 1.5 to 4 meV."
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project"
reason = "VDOS from the force constants and Born effective charges of the \\
Materials Project (mp-6930, pheasy, retrieved in December 2026), which have \\
unstable transverse acoustic branches near Gamma, in the basal plane and \\
along c ({n_mp} imaginary modes on a {mesh} mesh, down to {f_mp:.1f} THz, \\
left out of the VDOS). Its heat capacity is \\
{rel( cv['mp'][20] )} the measured one at 20 K, {rel( cv['mp'][50] )} at \\
50 K and {rel( cv['mp'][100] )} at 100 K, and its entropy at 298.15 K \\
{rel( d['s']['mp'], 1 )} the CODATA value. Its msd at 293 K are \\
{pct( mr['mp']['Si'] )} (Si) and {pct( mr['mp']['O'] )} (O) from those of \\
{fn}, and its cross sections without Bragg scattering up to \\
{100 * xs['mp', 293.15]:.0f}% higher."
extra = true

[[plot]]
kind = "total_xs"
title = "single crystals"
cfg = ["bragg=0"]
extra_cfg = [""]
comment = "Single crystals, to compare with the curves without Bragg \\
scattering. NCrystal treats inelastic scattering in the incoherent \\
approximation, which is poor for single crystals of a coherent scatterer \\
such as quartz. From 1.5 meV to 0.3 eV the data of Harvey and Smith are \\
{100 * ha_lo:.0f} to {100 * ha_hi:.0f}% above the curve once their offset is \\
removed ({100 * ha_off:.1f}% above the free cross section at 3 to 100 eV, \\
where the curve is within 1% of the precise value of Waschkowski and \\
Koester), those of Rustad et al. {pct( ru_lo )} to {pct( ru_hi )} from 1 meV \\
to 0.3 eV. \\
The two measurements differ by more than the curves of {fn}, phonondb and \\
the Materials Project (extra), which agree within \\
{100 * max( abs( xs['pdb', 293.15] ), abs( xs['mp', 293.15] ) ):.0f}%, so \\
they do not decide between them. From 1.5 to 4 meV phonondb is closer to both \\
(measured/curve {sc( 'pdb', '11586002', 0.0015 )} against \\
{sc( 'file', '11586002', 0.0015 )} for Rustad et al., \\
{sc( 'pdb', '14225002', 0.0015 )} against \\
{sc( 'file', '14225002', 0.0015 )} for Harvey and Smith), from 4 meV to 0.3 \\
eV {fn} is closer to Rustad et al. ({sc( 'file', '11586002', 0.004 )} against \\
{sc( 'pdb', '11586002', 0.004 )}) and phonondb to Harvey and Smith \\
({sc( 'pdb', '14225002', 0.004 )} against \\
{sc( 'file', '14225002', 0.004 )}). The uij of {fn} lower the curve by \\
{100 * d['uij_xs'][0]:.1f} to {100 * d['uij_xs'][1]:.1f}% from 1 meV to 0.3 \\
eV."
xmin = 5e-4
xmax = 10

[[plot.data]]
exfor = "14225002"
divide_by = 3
note = "single crystal (called Si2O3 in EXFOR)"

[[plot.data]]
exfor = "11586002"
divide_by = 3
note = "single crystal"

[[plot]]
kind = "total_xs"
title = "epithermal energies"
cfg = [""]
comment = "Free cross section of quartz of Waschkowski and Koester at 1.26 \\
and 5.19 eV (uncertainty 0.05%), {rel( d['waschkowski'], 1 )} the \\
curve, and Rayburn and Wollan at 1.44 eV, {rel( d['rayburn'], 1 )} it. \\
Vitreous silica (Blostein and \\
Dawidowski, extra) has the cross section of quartz only above about \\
0.1 eV, where it is within 0.5% of the curve. No measurement on quartz \\
powder was found, so the Bragg edges are not tested."
xmin = 1e-3
xmax = 10

[[plot.data]]
exfor = "20603002"
divide_by = 3

[[plot.data]]
exfor = "11026013"
divide_by = 3

[[plot.data]]
exfor = "31503002"
divide_by = 3
note = "vitreous silica (not a crystal)"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Smoothed values of NBS Monograph 21 (from the measurements of \\
Anderson 1936 and Westrum 1955, accuracy at best 1% up to 20 K and 0.2% \\
above 40 K) and DSC data of Hemingway (1987). A harmonic heat capacity (Cv) \\
cannot exceed the measured Cp: Cp-Cv is {100 * d['cpcv'][0]:.1f}% at 298 K \\
and {100 * d['cpcv'][1]:.1f}% at 500 K (thermal expansion of Kihara 1990, \\
bulk modulus of Levien et al. 1980). The plot stops at 500 K, where Cp-Cv \\
becomes larger than the differences between the curves (1.4%). Above it all \\
curves fall 1.5 to 5% below the data, as the heat capacity rises towards the \\
transition to beta-quartz at 847 K. The curve is within \\
{pct( d['cv_file_range'][0], 1 )} to \\
{pct( d['cv_file_range'][1], 1 )} of the data from 20 to 300 K, but \\
{at( 'file', 15 )} at 15 K and {at( 'file', 10 )} at 10 K, where the E^2 \\
extrapolation of the phonon spectra below 9.5 meV is too high. That part \\
holds {100 * d['below']['Si'][0]:.0f}% of the modes but \\
{100 * d['below']['Si'][1]:.0f}% (Si) and {100 * d['below']['O'][1]:.0f}% (O) \\
of the msd at 293 K. The heat capacity shows too many phonons below about \\
7 meV and too few near 10 to 17 meV, errors which shift the msd in opposite \\
directions, so the net error of the msd is not known. phonondb and \\
the Materials Project (extra) are {at( 'pdb', 20 )} and {at( 'mp', 20 )} at \\
20 K, {at( 'pdb', 50 )} and {at( 'mp', 50 )} at 50 K: their lowest phonons \\
are too soft. At 15 and 10 K they are {at( 'pdb', 15 )} and \\
{at( 'pdb', 10 )}, and {at( 'mp', 15 )} and {at( 'mp', 10 )}. The \\
measurements behind NBS Monograph 21 start at 10 K, and no measurement of \\
crystalline quartz below 10 K was found. At 77 K the phonon spectra hardly \\
matter for cooled quartz filters: below 5 meV absorption makes up \\
{100 * xs['absorption', 77.0]:.0f}% or more of the cross section of a single \\
crystal, and the three curves differ by at most \\
{100 * max( abs( xs['pdb', 77.0] ), abs( xs['mp', 77.0] ) ):.1f}%."
xmin = 10
xmax = 500

[[plot.data]]
literature = "corruccini1960_sio2"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "hemingway1987_sio2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "CODATA value at 298.15 K, from the low temperature heat capacity \\
of Westrum, as given by Hemingway (1987). The curve is \\
{rel( d['s']['file'], 1 )} it, phonondb {rel( d['s']['pdb'], 1 )} and the \\
Materials Project {rel( d['s']['mp'], 1 )} (extra). Entropies at other \\
temperatures would only be integrals of the heat capacity data, which the \\
heat capacity plot shows."
xmin = 10
xmax = 500

[[plot.data]]
literature = "hemingway1987_sio2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Si"
cfg = [""]
comment = "Single crystal diffraction: X-rays from 298 to 838 K (Kihara, \\
corrected for thermal diffuse scattering, which lowers uncorrected values), \\
neutrons at 298 K (Wright and Lehmann, strong extinction, not corrected for \\
thermal diffuse scattering) and X-rays at room temperature. At 298 K the \\
curve is {rel( d['msd298']['file']['Si'] )} Kihara (phonondb \\
{pct( d['msd298']['pdb']['Si'], 1 )}, the Materials Project \\
{pct( d['msd298']['mp']['Si'], 1 )}, extra). The refinements at room \\
temperature spread from {pct( d['rt_range']['Si'][0] )} to \\
{pct( d['rt_range']['Si'][1] )} around Kihara, and against their mean the \\
curve is {pct( d['rt_mean']['file']['Si'] )}, phonondb \\
{pct( d['rt_mean']['pdb']['Si'] )} and the Materials Project \\
{pct( d['rt_mean']['mp']['Si'] )}, so the displacements do not decide \\
between them. \\
Near the transition to beta-quartz at 847 K the measured displacements rise \\
faster than any harmonic curve. No refinement below 298 K was found."
xmin = 5
xmax = 850

{msd_data( 'Si' )}
[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = "Single crystal diffraction: X-rays from 298 to 838 K (Kihara, \\
corrected for thermal diffuse scattering, which lowers uncorrected values), \\
neutrons at 298 K (Wright and Lehmann, strong extinction, not corrected for \\
thermal diffuse scattering) and X-rays at room temperature. At 298 K the \\
curve is {rel( d['msd298']['file']['O'] )} Kihara (phonondb \\
{pct( d['msd298']['pdb']['O'], 1 )}, the Materials Project \\
{pct( d['msd298']['mp']['O'], 1 )}, extra). The refinements at room \\
temperature spread from {pct( d['rt_range']['O'][0] )} to \\
{pct( d['rt_range']['O'][1] )} around Kihara, and against their mean the \\
curve is {pct( d['rt_mean']['file']['O'] )}, phonondb \\
{pct( d['rt_mean']['pdb']['O'] )} and the Materials Project \\
{pct( d['rt_mean']['mp']['O'] )}, so the displacements do not decide \\
between them. \\
Near the transition to beta-quartz at 847 K the measured displacements rise \\
faster than any harmonic curve. No refinement below 298 K was found."
xmin = 5
xmax = 850

{msd_data( 'O' )}
[[plot]]
kind = "uij"
title = "anisotropic displacements of Si"
cfg = [""]
comment = "X-rays from 298 to 838 K (Kihara), and neutrons and X-rays at \\
room temperature (extra). U12 = U22/2 and U13 = U23/2 by symmetry. The \\
curves have the shape of the uij of {fn} (phonondb) at all temperatures, \\
scaled to the msd of its phonon spectrum. At 298 K they give U11, U22, U33 \\
and U23 of {uij( 'Si', ( 'U11', 'U22', 'U33', 'U23' ) )} (Kihara)."
xmin = 5
xmax = 850
max_shown = 8
max_shown_reason = "The four independent components of the uij of Si, \\
measured and calculated."

{uij_data( 'si' )}
[[plot]]
kind = "uij"
title = "anisotropic displacements of O, diagonal"
cfg = [""]
comment = "X-rays from 298 to 838 K (Kihara), and neutrons and X-rays at \\
room temperature (extra). The curves have the shape of the uij of {fn} \\
(phonondb) at all temperatures, scaled to the msd of its phonon spectrum. \\
At 298 K they give U11, U22 and U33 of \\
{uij( 'O', ( 'U11', 'U22', 'U33' ) )} (Kihara)."
xmin = 5
xmax = 850

{uij_data( 'o_diagonal' )}
[[plot]]
kind = "uij"
title = "anisotropic displacements of O, off-diagonal"
cfg = [""]
comment = "X-rays from 298 to 838 K (Kihara), and neutrons and X-rays at \\
room temperature (extra). The curves have the shape of the uij of {fn} \\
(phonondb) at all temperatures, scaled to the msd of its phonon spectrum. \\
At 298 K they give U12, U13 and U23 of \\
{uij( 'O', ( 'U12', 'U13', 'U23' ) )} (Kihara)."
xmin = 5
xmax = 850

{uij_data( 'o_offdiagonal' )}
[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of quartz in numerical form \\
was found. Quartz scatters mostly coherently, so measured spectra are weak \\
evidence for its phonon spectrum."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-A", "Gamma-K-M"]
comment = "Measured at 20 K by inelastic neutron scattering (Strauch and \\
Dorner, accuracy about 0.2 THz), labelled by representation (the 14 branches \\
of T2 symmetry along Gamma-K-M are not seen), along (0,0,xi) to A and along \\
a twofold axis through K (xi=1/3) to M (xi=1/2), (2xi,-xi,0) in reciprocal \\
lattice units. Calculated: the branches of phonondb and the Materials \\
Project, which give the phonon spectra of the extra data files. The VASP \\
calculation behind {fn} is not available as force constants. phonondb has \\
the lowest branch at A at {d['at_A']['phonondb']:.2f} THz, against 1.90 THz \\
measured, and {-100 * d['pdb_delta3'][1]:.0f} to \\
{-100 * d['pdb_delta3'][0]:.0f}% below it from xi=0.1 to 0.4 along Gamma-A. \\
The Materials Project has it at {d['at_A']['mp']:.2f} THz, but 17 to 19% \\
above the data at xi=0.3 and 0.4 and 32% below at xi=0.2, and its \\
transverse acoustic branches are unstable near Gamma: in the basal plane \\
and along Gamma-A up to xi=0.15 (imaginary frequencies, given as negative \\
values)."

[[plot.data]]
literature = "strauch1993_sio2"

[[plot.data]]
literature = "togo_phonondb_mp7000_sio2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \\
crossings by eigenvector overlap: the largest second difference along a \\
branch is {d['d2']['phonondb']:.2f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_pdb}"

[[plot.data]]
literature = "materialsproject_mp6930_sio2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \\
crossings by eigenvector overlap: the largest second difference along a \\
branch is {d['d2']['mp']:.2f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_mp}"
""" )

MSD_SOURCES = ( ( 'kihara1990', False ), ( 'wright1981', False ),
                ( 'lepage1976', True ), ( 'levien1980', False ),
                ( 'lignie2012', False ) )

def msd_data( el ):
    return ''.join( f'[[plot.data]]\nliterature = "{s}_sio2_{el.lower()}"\n'
                    f'element = "{el}"\n' + ( 'extra = true\n' if x else '' )
                    + '\n' for s, x in MSD_SOURCES )

def uij_data( part ):
    return ''.join( f'[[plot.data]]\nliterature = "{s}_sio2_uij_{part}"\n'
                    + ( 'extra = true\n' if s != 'kihara1990' else '' ) + '\n'
                    for s, _ in MSD_SOURCES )

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

KIHARA = ref( [ 'K.Kihara' ], 'An X-ray study of the temperature dependence'
              ' of the quartz structure', 'European Journal of Mineralogy 2'
              ' (1990) 63-78', 1990, '10.1127/ejm/2/1/0063' )
WRIGHT = ref( [ 'A.F.Wright', 'M.S.Lehmann' ], 'The structure of quartz at 25'
              ' and 590°C determined by neutron diffraction', 'Journal of'
              ' Solid State Chemistry 36 (1981) 371-380', 1981,
              '10.1016/0022-4596(81)90449-7' )
LEPAGE = ref( [ 'Y.Le Page', 'G.Donnay' ], 'Refinement of the crystal'
              ' structure of low-quartz', 'Acta Crystallographica B32 (1976)'
              ' 2456-2459', 1976, '10.1107/S0567740876007966' )
LEVIEN = ref( [ 'L.Levien', 'C.T.Prewitt', 'D.J.Weidner' ], 'Structure and'
              ' elastic properties of quartz at pressure', 'American'
              ' Mineralogist 65 (1980) 920-930', 1980,
              url = 'https://www.minsocam.org/ammin/AM65/AM65_920.pdf' )
LIGNIE = ref( [ 'A.Lignie', 'D.Granier', 'P.Armand', 'J.Haines', 'P.Papet' ],
              'Modulation of quartz-like GeO2 structure by Si substitution: an'
              ' X-ray diffraction study of Ge1-xSixO2 (0 <= x < 0.2)'
              ' flux-grown single crystals', 'Journal of Applied'
              ' Crystallography 45 (2012) 272-278', 2012,
              '10.1107/S0021889812003081' )
HEMINGWAY = ref( [ 'B.S.Hemingway' ], 'Quartz: heat capacities from 340 to'
                 ' 1000 K and revised values for the thermodynamic'
                 ' properties', 'American Mineralogist 72 (1987) 273-279',
                 1987, url = 'https://www.minsocam.org/ammin/AM72/'
                 'AM72_273.pdf' )
STRAUCH = ref( [ 'D.Strauch', 'B.Dorner' ], 'Lattice dynamics of alpha-quartz:'
               ' I. Experiment', 'Journal of Physics: Condensed Matter 5'
               ' (1993) 6149-6154', 1993, '10.1088/0953-8984/5/34/003' )

def displacement_sources():
    # (key, reference, origin, temperatures, {element: [uij]}, {element:
    # [uij esd]} or None) of the measured displacements.
    k = produce.kihara()
    T = sorted( k )
    cells = { int( r['T_K'] ) : ( produce.value( r['a_A'] ),
                                  produce.value( r['c_A'] ) )
              for r in rows( 'kihara1990_table1.csv' ) }
    esd = {}
    for r in rows( 'kihara1990_table3.csv' ):
        t = int( r['T_K'] )
        def e( c, r = r ):
            return float( r[c].split( '(' )[1].rstrip( ')' ) )
        b22, b23 = e( 'Si_b22' ), e( 'Si_b23' )
        esd[t] = { 'Si' : produce.from_beta( [ 1e-4 * x for x in (
            e( 'Si_b11' ), b22, e( 'Si_b33' ), b22 / 2, b23 / 2, b23 ) ],
                                             *cells[t] ),
                   'O' : produce.from_beta( [ 1e-4 * e( f'O_b{c}' ) for c in
                                              ( '11', '22', '33', '12', '13',
                                                '23' ) ], *cells[t] ) }
    return (
        ( 'kihara1990', KIHARA, 'X-ray diffraction (Mo Ka) on a natural'
          ' single crystal, from 298 to 838 K, corrected for extinction and'
          ' for thermal diffuse scattering, converted from the b^ij (x1e4)'
          ' of Table 3 of the publication with the cells of its Table 1. The'
          ' sign of b23 of Si at 773 K is faint on the page: -2(2) as in'
          ' COD 9005022 of the same refinement.', T,
          { e : [ k[t][e] for t in T ] for e in elements },
          { e : [ esd[t][e] for t in T ] for e in elements } ),
        ( 'wright1981', WRIGHT, 'Neutron diffraction on a single crystal at'
          ' 25 C (D9 at the ILL), Table I of the publication, with strong'
          ' extinction (corrected) and no correction for thermal diffuse'
          ' scattering, both of which can lower the displacements.', [ 298 ],
          { e : [ u ] for e, u in produce.wright( 'This work' ).items() },
          None ),
        ( 'lepage1976', LEPAGE, 'X-ray diffraction on a single crystal at room'
          ' temperature (taken as 293 K), as given in Table I of A. F. Wright'
          ' and M. S. Lehmann, J. Solid State Chem. 36 (1981) 371.', [ 293 ],
          { e : [ u ] for e, u in
            produce.wright( 'Le Page and Donnay (1)' ).items() }, None ),
        ( 'levien1980', LEVIEN, 'X-ray diffraction on a single crystal at 1'
          ' atm and room temperature (taken as 293 K), converted from the'
          ' beta_ij (x1e2) of Table 3 of the publication with its cell at 1'
          ' atm (a = 4.916, c = 5.4054 Aa).', [ 293 ],
          { e : [ u ] for e, u in produce.levien().items() }, None ),
        ( 'lignie2012', LIGNIE, 'X-ray diffraction (Mo Ka) at 298 K on a'
          ' hydrothermal single crystal of SiO2, measured as the reference of'
          ' the study, from COD 2300370.', [ 298 ],
          { e : [ u ] for e, u in produce.lignie.items() }, None ) )

def export_displacements():
    # msd (Ueq) per element and uij per site of the measured displacements.
    parts = { 'si' : ( 'Si', ( 'U11', 'U22', 'U33', 'U23' ) ),
              'o_diagonal' : ( 'O', ( 'U11', 'U22', 'U33' ) ),
              'o_offdiagonal' : ( 'O', ( 'U12', 'U13', 'U23' ) ) }
    for key, r, origin, T, u, esd in displacement_sources():
        for el in elements:
            compare.export_literature(
                f'{key}_sio2_{el.lower()}', r, f'Mean squared displacement'
                f' (Ueq, trace/3) of {el} in alpha-quartz. ' + origin, 'msd',
                [ { 'temperatures_K' : [ float( t ) for t in T ],
                    'msd_AA2' : [ round( produce.ueq( x ), 5 )
                                  for x in u[el] ] } ] )
        for part, ( el, comps ) in parts.items():
            series = []
            for c in comps:
                i = uij_comps.index( c )
                s = { 'site' : el, 'component' : c,
                      'temperatures_K' : [ float( t ) for t in T ],
                      'uij_AA2' : [ round( x[i], 5 ) for x in u[el] ] }
                if esd:
                    s['uij_err_AA2'] = [ round( x[i], 5 ) for x in esd[el] ]
                series.append( s )
            compare.export_literature(
                f'{key}_sio2_uij_{part}', r, f'Anisotropic displacements of'
                f' {el} in alpha-quartz ({", ".join( comps )}), at a position'
                ' equivalent to that of the data file by a shift of c/3. '
                + origin, 'uij', series )

def export_thermo():
    T, cp = produce.corruccini()
    compare.export_literature(
        'corruccini1960_sio2', ref(
            [ 'R.J.Corruccini', 'J.J.Gniewek' ], 'Specific heats and'
            ' enthalpies of technical solids at low temperatures: a'
            ' compilation from the literature', 'NBS Monograph 21 (1960)',
            1960, '10.6028/NBS.MONO.21' ),
        'Heat capacity of quartz (SiO2) per mol of SiO2 from 10 to 300 K,'
        ' smoothed values of Table 4 of the publication (J/(g K), multiplied'
        ' by 60.0843 g/mol) from the measurements of C. T. Anderson (1936)'
        ' and of E. F. Westrum (1955, as given by R. C. Lord and J. C.'
        ' Morrow, 1957). Stated accuracy at best about 1% up to 20 K and'
        ' 0.2% above 40 K.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : [ round( x * 3, 4 ) for x in cp ] } ] )
    Th, cph, _ = produce.hemingway()
    compare.export_literature(
        'hemingway1987_sio2', HEMINGWAY,
        'Heat capacity of quartz (NBS SRM 1654, powder) per mol of SiO2 by'
        ' differential scanning calorimetry, series 1 to 3 of Table 2 of the'
        ' publication (340 to 597 K). The series at higher temperatures, up'
        ' to the transition to beta-quartz at 847 K, are left out: there'
        ' Cp - Cv is larger than the differences between harmonic phonon'
        ' spectra.', 'heat_capacity',
        [ { 'temperatures_K' : Th.tolist(),
            'cp_J_per_K_mol' : cph.tolist() } ] )
    S, dS = produce.codata_s298
    compare.export_literature(
        'hemingway1987_sio2_entropy', HEMINGWAY,
        'Entropy of quartz at 298.15 K per mol of SiO2, 41.46(20) J/(K mol),'
        ' the value recommended by CODATA (1976) as given in the'
        ' publication, based on the low temperature heat capacity of E. F.'
        ' Westrum.', 'entropy',
        [ { 'temperatures_K' : [ 298.15 ], 's_J_per_K_mol' : [ S ],
            's_err_J_per_K_mol' : [ dS ] } ] )

def export_dispersion():
    series = []
    for dn, pts in strauch().items():
        for rep in sorted( { p[0] for p in pts } ):
            p = sorted( ( x for x in pts if x[0] == rep ),
                        key = lambda x: ( x[1], x[2] ) )
            series.append( { 'temperature_K' : 20.0, 'direction' : dn,
                             'branch' : rep, 'xi' : [ x[1] for x in p ],
                             'frequency_THz' : [ x[2] for x in p ] } )
    compare.export_literature(
        'strauch1993_sio2', STRAUCH,
        'Phonon frequencies of a hydrothermal single crystal of alpha-quartz'
        ' at 20 K by inelastic neutron scattering (triple axis spectrometers'
        ' IN1 and IN8 at the ILL), Tables 1 to 4 of the publication: along'
        ' (0,0,xi) to A (Gamma-A, representations Delta1, Delta2 and Delta3)'
        ' and along the twofold axis through K to M (Gamma-K-M,'
        ' representation T1, as q = [xi,0,0] in units of 4 pi/a in the'
        ' publication, here (2xi,-xi,0) in reciprocal lattice units, K at'
        ' xi = 1/3 and M at xi = 1/2), one series per direction and'
        ' representation. Accuracy about 0.2 THz according to the'
        ' publication.', 'dispersion', series )
    for key, ident, reference, origin, stated_at in (
            ( 'phonondb', 'togo_phonondb_mp7000_sio2', ref(
                [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
              'Phonon branches of alpha-quartz calculated with phonopy from'
              ' the force constants of phonondb (A. Togo, PBEsol, with the'
              ' non-analytic term from Born charges, at its relaxed cell, a ='
              ' 4.960 and c = 5.454 Aa), entry mp-7000 (the mirror image,'
              f' P3_121), https://mdr.nims.go.jp/datasets/{phonondb_uuid},'
              f' the same calculation as the phonon spectra of {fn_pdb}',
              f'https://mdr.nims.go.jp/datasets/{phonondb_uuid}' ),
            ( 'mp', 'materialsproject_mp6930_sio2', ref(
                [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                  'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                  'K.A.Persson' ], 'Commentary: The Materials Project: A'
                ' materials genome approach to accelerating materials'
                ' innovation', 'APL Materials 1 (2013) 011002', 2013,
                '10.1063/1.4812323' ),
              'Phonon branches of alpha-quartz calculated with phonopy from the'
              ' force constants of the Materials Project (pheasy, with the'
              ' non-analytic term from its Born charges, at its relaxed cell,'
              ' a = 4.949 and c = 5.444 Aa, retrieved on 2026-12-26), entry'
              ' mp-6930,'
              ' https://www.materialsproject.org/materials/mp-6930, the same'
              f' calculation as the phonon spectra of {fn_mp}',
              'https://next-gen.materialsproject.org/about/terms' ) ):
        series = [ { 'direction' : dn, 'xi' : b['xi'],
                     'frequency_THz' : [ x + 0.0 for x in f ] }
                   for dn, b in review.phonopy_results( key )['bands'].items()
                   for f in b['branches'] ]
        compare.export_literature(
            ident, reference, origin + ', along (0,0,xi) (Gamma-A) and'
            ' (2xi,-xi,0) (Gamma-K-M) in reciprocal lattice units, xi in'
            ' steps of 0.01, one series per branch, followed through'
            ' crossings by the overlap of the eigenvectors at neighbouring'
            ' wave vectors.', 'dispersion', series, terms = 'CC-BY-4.0',
            stated_at = stated_at, calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final.
    compare.export_validation( fn, validation( facts() ) )
    compare.export_datafile( fn_pdb )
    compare.export_datafile( fn_mp )
    export_thermo()
    export_displacements()
    export_dispersion()

def main():
    structures()
    check_uij()
    plot_uij()
    below_grid()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_msd()
    anisotropic_msd()
    plot_exfor()
    plot_xs()
    plot_dispersion()
    summary()
    datalib()

if __name__ == '__main__':
    main()
