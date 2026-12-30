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
# VDOS curves, heat capacity and entropy against NIST-JANAF, msd against
# diffraction, phonon branches against those measured by Hurrell and
# Minkiewicz (1970) and the sound velocities of the elastic constants, and
# total cross sections, also against those measured by Koester et al.
# (1985). Also the files for ncrystal-datalib, for the proposed data file
# (output/) as final.

import NCrystal as NC
import numpy as np
from produce import (
    THz_meV,
    a,
    branch_deviations,
    butt,
    cooper,
    elements,
    fn,
    fn_mp,
    fn_sm,
    fractions,
    hurrell,
    hurrell_table3,
    koester,
    results,
    srinivasan,
)

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'phonondb 2018 without Born charges, OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-1029 (PBEsol, Born charges), phonopy' )
MP = compare.candidate( 'Materials Project mp-1029 (pheasy), phonopy' )
SM = compare.candidate( 'shell model of Hurrell and Minkiewicz 1970' )
# Molar mass of BaF2 (g/mol) and its density from the cell (g/cm3).
M = 137.327 + 2 * 18.998403
rho = 4 * M / 6.02214076e23 / ( a * 1e-8 )**3
directions = ( 'Gamma-X', 'Gamma-K-X', 'Gamma-L' )
direction_vectors = { 'Gamma-X' : [ 1, 0, 0 ], 'Gamma-K-X' : [ 1, 1, 0 ],
                      'Gamma-L' : [ 1, 1, 1 ] }
# Sound waves: direction, branch, key of the sound velocities of phonons.py
# and shellmodel.py, and the combination of c11, c44 and c12 (with its
# divisor) of the elastic constant.
sound_waves = (
    ( 'Gamma-X', 'LA', ( '[100]', '[100]' ), ( 1, 0, 0 ), 1 ),
    ( 'Gamma-X', 'TA', ( '[100]', '[010]' ), ( 0, 1, 0 ), 1 ),
    ( 'Gamma-K-X', 'LA', ( '[110]', '[110]' ), ( 1, 2, 1 ), 2 ),
    ( 'Gamma-K-X', 'TA [001]', ( '[110]', '[001]' ), ( 0, 1, 0 ), 1 ),
    ( 'Gamma-K-X', 'TA [1-10]', ( '[110]', '[1-10]' ), ( 1, 0, -1 ), 2 ),
    ( 'Gamma-L', 'LA', ( '[111]', '[111]' ), ( 1, 4, 2 ), 3 ),
    ( 'Gamma-L', 'TA', ( '[111]', '[1-10]' ), ( 1, 1, -1 ), 3 ) )
keys = ( 'phonondb', 'mp', 'shellmodel' )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ), ( SM, out( fn_sm ) ) )

def elastic():
    # c11, c44, c12 (GPa) at room temperature of Gerlich (1964), as listed in
    # Table 3 of Hurrell and Minkiewicz (1e11 dyn/cm2 = 10 GPa).
    t = hurrell_table3()
    return tuple( 10 * t[k][0] for k in ( 'C11', 'C44', 'C12' ) )

def velocity( combo, div ):
    # Sound velocity (m/s) for the elastic constant (a*c11 + b*c44 +
    # c*c12)/div, with the density of the cell.
    c11, c44, c12 = elastic()
    c = ( combo[0] * c11 + combo[1] * c44 + combo[2] * c12 ) / div
    return float( np.sqrt( 1e9 * c / ( 1e3 * rho ) ) )

def sound_ratios( key ):
    # Sound velocities of a calculation / those of the elastic constants -
    # 1, in the order of sound_waves.
    s = { ( p, w ) : v for p, w, v in results( key )['sound'] }
    return [ 1e3 * s[k] / velocity( combo, div ) - 1
             for _, _, k, combo, div in sound_waves ]

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 (COD 9009004)',
                           [ ( 'COD 9009004 (Wyckoff 1963)',
                               inp( 'cod_9009004.cif' ), None ),
                             ( 'mp-1029 (Materials Project, relaxed)',
                               inp( 'mp-1029.cif' ), None ) ] )
    review.print_distances( s, ( ( 'Ba', 'F', 8 ), ( 'F', 'F', 6 ) ) )
    review.plot_structures( s, 0, 'BaF2', wl = np.linspace( 0.5, 7.5, 701 ) )
    print( f'Density of the cell a={a}Aa: {rho:.4f} g/cm3 (Swanson and Tatge'
           ' 4.886 at 26C, Koester et al. single crystals 4.891(2))' )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.046 )

def plot_thermo():
    review.plot_thermo( dyn(), 'Ba-019', 3, 1200,
                        ( 100, 200, 298.15, 500, 1000, 1200 ) )
    for lbl, f in dyn():
        s = 3 * compare.entropy_file( f, [ 15.0 ] )[0]
        print( f'{lbl}: S(15K) {s:.3f} J/(K mol BaF2), NIST-JANAF (text) 0.09'
               f' cal/(K mol) = 0.377, {s / 0.37656 - 1:+.1%}' )

def measured_msd():
    # (label, T, {element: msd}) of the diffraction studies.
    out = []
    for lbl, ( T, B ) in ( ( 'Srinivasan 1982, X-ray powder', srinivasan() ),
                           ( 'Cooper 1968, neutron single crystal',
                             cooper() ) ):
        for i, t in enumerate( T ):
            out.append( ( compare.measured( lbl ) if i == 0 else None, t,
                          { e : B[e][i] / ( 8 * np.pi**2 )
                            for e in elements } ) )
    b = butt()
    out.append( ( compare.measured( 'Butt 1993, recommended' ), 293.0,
                  { e : b[e][0] for e in elements } ) )
    return out

def plot_msd():
    plt = plots.plt()
    T = np.linspace( 5, 1000, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in dyn() ]
    st = compare.styles( [ lb for lb, _ in dyn() ] )
    ts, bs = srinivasan()
    tc, bc = cooper()
    b = butt()
    for k, ( ax, e ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 1
        for ( lbl, _ ), m, s in zip( dyn(), msd, st, strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if last else None,
                     **s )
        ax.plot( ts, bs[e] / ( 8 * np.pi**2 ), 'ko', ms = 4, mfc = 'none',
                 label = compare.measured( 'Srinivasan 1982, X-ray powder' )
                 if last else None )
        ax.plot( tc, bc[e] / ( 8 * np.pi**2 ), 'ks', ms = 4, label =
                 compare.measured( 'Cooper 1968, neutron single crystal' )
                 if last else None )
        ax.errorbar( [ 293 ], [ b[e][0] ], [ b[e][1] ], fmt = 'kd', ms = 5,
                     mfc = 'none', label = compare.measured(
                         'Butt 1993, recommended at 293K' ) if last
                     else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1000 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, ( T, B ) in ( ( 'Srinivasan 1982', ( ts, bs ) ),
                           ( 'Cooper 1968', ( tc, bc ) ) ):
        for i, t in enumerate( T ):
            print( f'{lbl} {t:g}K: ' + ', '.join(
                f'{e} {B[e][i] / ( 8 * np.pi**2 ):.5f} ' + ' '.join(
                    f'{v[e] / ( B[e][i] / ( 8 * np.pi**2 ) ) - 1:+.1%}'
                    for v in ( review.msd_at( f, t ) for _, f in dyn() ) )
                for e in elements ) + ' (NCrystal 4.4.6, proposed, Materials'
                   ' Project, shell model: calculated / measured - 1)' )
    print( 'Butt 1993 (293K): ' + ', '.join(
        f'{e} {b[e][0]:.5f}({1e5 * b[e][1]:.0f}) ' + ' '.join(
            f'{v[e] / b[e][0] - 1:+.1%}' for v in
            ( review.msd_at( f, 293 ) for _, f in dyn() ) )
        for e in elements ) )

def branches( key ):
    return results( key )['bands']

def plot_dispersion():
    # Branches of phonondb (with and without its Born charges), of the
    # Materials Project and of the shell model against the energies
    # measured by Hurrell and Minkiewicz (1970) and the sound velocities of
    # the elastic constants of Gerlich (1964). Printed: deviations.
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.0 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1.41, 0.87 ] )
    for key, lbl, st in (
            ( 'phonondb_nonac', compare.old( 'phonondb without Born charges' ),
              { 'color' : '0.6', 'lw' : 1.6 } ),
            ( 'phonondb', NEW, { 'color' : 'C3', 'lw' : 1 } ),
            ( 'mp', MP, { 'color' : 'C0', 'lw' : 0.8, 'ls' : '--' } ),
            ( 'shellmodel', SM, { 'color' : 'C2', 'lw' : 0.8, 'ls' : '-.' } ) ):
        b = branches( key )
        for ax, d in zip( axs, directions, strict = True ):
            xi = np.array( b[d]['xi'] )
            for k, y in enumerate( b[d]['branches'] ):
                ax.plot( xi, THz_meV * np.array( y ), **st,
                         label = lbl if k == 0 and d == directions[0]
                         else None )
    b = branches( 'phonondb' )
    for ax, d in zip( axs, directions, strict = True ):
        xi = np.array( b[d]['xi'] )
        q = xi * 2 * np.pi / a * np.linalg.norm( direction_vectors[d] ) * 1e10
        first = True
        for dd, _, _, combo, div in sound_waves:
            if dd != d:
                continue
            sel = xi <= 0.25
            ax.plot( xi[sel], 1e3 * 6.582119569e-16 * velocity( combo, div )
                     * q[sel], 'k:', lw = 1, label = compare.measured(
                         'sound velocities, Gerlich 1964 (RT)' )
                     if d == directions[0] and first else None )
            first = False
        h = [ x for x in hurrell() if x[0] == d ]
        ax.errorbar( [ x[1] for x in h ], [ x[3] for x in h ],
                     [ x[4] for x in h ], fmt = 'ko', ms = 3, mfc = 'none',
                     elinewidth = 0.6, label = compare.measured(
                         'Hurrell and Minkiewicz 1970 (RT)' )
                     if d == directions[0] else None )
        ax.set_title( d, loc = 'left' )
        ax.set_xlim( 0, xi[-1] )
        ax.set_xlabel( 'xi [rlu]' )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 48 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for key in ( 'phonondb', 'phonondb_nonac', 'mp', 'shellmodel' ):
        dev = branch_deviations( key )
        r = np.array( [ x[3] for x in dev ] )
        print( f'{key}: calculated - measured (nearest branch) rms '
               f'{np.sqrt( np.mean( r**2 ) ):.2f} meV, mean {r.mean():+.2f},'
               f' largest {r[np.argmax( abs( r ) )]:+.2f} meV, {len( r )}'
               ' points' )
        for d in directions:
            rd = np.array( [ x[3] for x in dev if x[0] == d ] )
            print( f'  {d}: rms {np.sqrt( np.mean( rd**2 ) ):.2f} meV' )
        print( '  sound velocities / Gerlich - 1: ' + ', '.join(
            f'{dd} {br} {100 * u:+.1f}%' for ( dd, br, *_ ), u in
            zip( sound_waves, sound_ratios( key ), strict = True ) ) )
        if 'max_second_difference' in branches( key )[directions[0]]:
            print( '  largest second difference of the branches ' + ', '.join(
                f'{d} {branches( key )[d]["max_second_difference"]} THz'
                for d in directions ) )
    for d, br, _, combo, div in sound_waves:
        print( f'{d} {br}: Gerlich (RT) {velocity( combo, div ):.0f} m/s' )
    g = results( 'phonondb' )['gamma']
    print( 'phonondb at Gamma (meV): ' + ', '.join(
        f'{k} {THz_meV * v:.2f}' for k, v in g['modes'] if v > 0 )
           + f', LO [100] {THz_meV * g["lo_100"][0]:.2f}' )
    s = results( 'shellmodel' )['gamma']
    print( 'shell model at Gamma (meV): ' + ', '.join(
        f'{k} {THz_meV * v:.2f}' for k, v in s.items() ) )

def xs_ratio( f, E ):
    # Total cross section (b per BaF2) of a data file at 293.15K at the
    # energies E (eV).
    m = NC.load( f'{f};temp=293.15K' )
    return np.array( [ 3 * ( m.scatter.xsect( ekin = e )
                             + m.absorption.xsect( ekin = e ) ) for e in E ] )

def ne_term():
    # Neutron-electron scattering left out by NCrystal, relative to the
    # total cross section of BaF2 at 132eV, where the form factors are small
    # (docs/sources.md): sum of 4 pi b^2 2 Z |b_ne| / b over the atoms.
    b_ne = 1.32e-3
    m = NC.load( f'{out( fn )};temp=293.15K' )
    d = sum( n * 4 * np.pi * b**2 / 100 * 2 * Z * b_ne / b for n, b, Z in
             ( ( 1, NC.atomDB( 'Ba' ).coherentScatLenFM(), 56 ),
               ( 2, NC.atomDB( 'F' ).coherentScatLenFM(), 9 ) ) )
    return d / ( 3 * ( m.scatter.xsect( ekin = 132.0 )
                       + m.absorption.xsect( ekin = 132.0 ) ) )

def absorbed( E ):
    # Fraction of the total cross section of the proposed file at 293.15K
    # at E (eV) from absorption.
    m = NC.load( f'{out( fn )};temp=293.15K' )
    a = m.absorption.xsect( ekin = E )
    return a / ( a + m.scatter.xsect( ekin = E ) )

def plot_xs():
    review.plot_xs( [ ( 'file of NCrystal 4.4.6', inp( fn ), '-' ),
                      ( 'proposed', out( fn ), '--' ) ], ( 20, 293.15 ),
                    wl = np.linspace( 0.3, 9.0, 436 ) )
    # Against Koester et al. (1985), per BaF2, from 0.1meV to 200eV.
    plt = plots.plt()
    E = np.geomspace( 1e-4, 200, 400 )
    Ek, sk, ek = koester()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( E, xs_ratio( f, E ), label = lbl, **st )
        axs[1].plot( Ek, 100 * ( xs_ratio( f, Ek ) / sk - 1 ), marker = 'o',
                     ms = 3, **{ **st, 'ls' : 'none' } )
        print( f'{lbl}: total cross section at 293.15K / Koester - 1: '
               + ', '.join( f'{e:g}eV {100 * ( x / s - 1 ):+.2f}%'
                            for e, x, s in zip( Ek, xs_ratio( f, Ek ), sk,
                                                strict = True ) ) )
    axs[0].errorbar( Ek, sk, ek, fmt = 'ko', ms = 4, mfc = 'none',
                     label = compare.measured( 'Koester 1985 (BaF2 single '
                                               'crystals, RT)' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn/BaF2]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].errorbar( Ek, 0 * Ek, 100 * ek / sk, fmt = 'k_', ms = 6 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'calculated / measured - 1 [%]' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( E[0], E[-1] )
    plots.save( fig, 'xs_koester.svg' )
    print( f'Neutron-electron scattering at 132eV: +{100 * ne_term():.2f}% of'
           ' the total cross section. Absorbed fraction at 0.57meV: '
           f'{absorbed( 0.57e-3 ):.1%}' )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6', inp( fn ) ), *dyn() ], elements )
    review.phonopy_summary( [ 'phonondb', 'mp' ] )
    for key in ( 'phonondb', 'mp', 'phonondb_nonac', 'shellmodel' ):
        ph = results( key )
        print( f'{key}: cell {ph.get( "cell", a ):.5f} Aa, Debye temperature'
               f' at 0K {ph["debye0"]} K, Gamma {ph["gamma"]}' )
    ms = results( 'phonondb' )['msd_meshes']
    print( f'phonondb msd at 293K against the mesh: {ms}' )
    sm = results( 'shellmodel' )['msd']
    i = sm['temperatures'].index( 300 )
    print( f'shell model (mesh {results( "shellmodel" )["mesh"]}^3) msd at'
           f' 300K: Ba {sm["Ba"][i]:.5f}, F {sm["F"][i]:.5f} Aa^2' )
    for T in ( 293.15, 20 ):
        wl = np.linspace( 0.5, 9.0, 851 )
        x, y = ( compare.total_xs( NC.load( f'{f};temp={T}K;bragg=0' ), wl )
                 for f in ( inp( fn ), out( fn ) ) )
        lo = wl > 7.2
        print( f'{T:g}K, without Bragg scattering: proposed / NCrystal 4.4.6'
               f' - 1 from 0.5 to 7.2Aa {np.mean( y[~lo] / x[~lo] - 1 ):+.2%}'
               f', beyond 7.2Aa {np.mean( y[lo] / x[lo] - 1 ):+.2%}' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

janaf_ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
              ' Thermochemical Tables, Fourth Edition, table Ba-019 (barium'
              ' fluoride)', 'publication' : 'Journal of Physical and Chemical'
              ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
              'doi' : '10.18434/T42S31' }
srinivasan_ref = ref( [ 'R.Srinivasan', 'K.S.Girirajan' ], 'Temperature'
                      ' variation of the Debye-Waller factors of Ba++ and F-'
                      ' ions in BaF2 powder by x-ray diffraction', 'Pramana'
                      ' 19 (1982) 203-213', 1982, '10.1007/BF02875462' )
cooper_ref = ref( [ 'M.J.Cooper', 'K.D.Rouse', 'B.T.M.Willis' ], 'Neutron'
                  ' diffraction studies of anharmonic temperature factors in'
                  ' BaF2', 'Acta Crystallographica A24 (1968) 484-493', 1968,
                  '10.1107/S0567739468001087' )
butt_ref = ref( [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation of'
                ' temperature factors of cubic compounds', 'Acta'
                ' Crystallographica A49 (1993) 171-174', 1993,
                '10.1107/S0108767392006974' )
hurrell_ref = ref( [ 'J.P.Hurrell', 'V.J.Minkiewicz' ], 'The crystal'
                   ' dynamics of barium fluoride', 'Solid State'
                   ' Communications 8 (1970) 463-466', 1970,
                   '10.1016/0038-1098(67)90140-8' )
koester_ref = ref( [ 'L.Koester', 'K.Knopf', 'W.Waschkowski' ], 'Neutron'
                   ' scattering lengths and cross sections of the barium'
                   ' isotopes', 'Zeitschrift fuer Physik A 322 (1985)'
                   ' 105-113', 1985, '10.1007/BF01412022' )
togo_ref = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
mp_url = 'https://www.materialsproject.org/materials/mp-1029'
mp_ref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/'
                 '6b7104fb-a7cb-45e1-8654-6833b0cc6a8f' )
branch_text = (
    ' along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and (xi,xi,xi)'
    ' (Gamma-L) in units of 2 pi/a of the cubic cell, xi in steps of 0.01,'
    ' one series per branch, followed through crossings' )

def export_thermo():
    T, cp, S = compare.janaf( 'Ba-019', tmin = 100, tmax = 1200 )
    compare.export_literature(
        'janaf_ba019_baf2', janaf_ref,
        'Heat capacity Cp of crystalline BaF2 per mol of BaF2, from 100 to'
        ' 1200 K, from table Ba-019 of NIST-JANAF (an evaluation, so shown as'
        ' calculated). Below 298 K it rests on the calorimetry of Pitzer,'
        ' Smith and Latimer (1938, 14 to 300 K), above on drop calorimetry'
        ' from 757 K. The transition at 1240 K is left out.',
        'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_ba019_baf2_entropy', janaf_ref,
        'Entropy of crystalline BaF2 per mol of BaF2, from 100 to 1200 K, from'
        ' table Ba-019 of NIST-JANAF (an evaluation, so shown as calculated,'
        ' 96.40(42) J/(K mol) at 298.15 K). The transition at 1240 K is left'
        ' out.', 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

def export_msd():
    ts, bs = srinivasan()
    tc, bc = cooper()
    b = butt()
    for el in elements:
        name = { 'Ba' : 'Ba++', 'F' : 'F-' }[el]
        compare.export_literature(
            f'srinivasan1982_baf2_{el.lower()}', srinivasan_ref,
            f'Debye-Waller factor B of {name} in BaF2 from X-ray powder'
            ' diffraction (Cu Ka) at 78 to 298 K, from Table 1 of the'
            ' publication, the values corrected for thermal diffuse'
            ' scattering.', 'debye_waller_b',
            [ { 'temperatures_K' : ts.tolist(),
                'b_AA2' : bs[el].tolist() } ] )
        compare.export_literature(
            f'cooper1968_baf2_{el.lower()}', cooper_ref,
            f'Debye-Waller factor B of {name} in BaF2 from neutron diffraction'
            ' on a single crystal at 293 to 879 K (harmonic part of the'
            ' temperature factor), as listed in Table 1 of R. Srinivasan and'
            ' K. S. Girirajan, Pramana 19 (1982) 203,'
            ' doi:10.1007/BF02875462.', 'debye_waller_b',
            [ { 'temperatures_K' : tc.tolist(),
                'b_AA2' : bc[el].tolist() } ] )
        compare.export_literature(
            f'butt1993_baf2_{el.lower()}', butt_ref,
            f'Recommended temperature factor B of {el} in BaF2 at room'
            ' temperature (293 K), Table 1 of the publication: a weighted mean'
            ' of neutron and X-ray diffraction studies (Cooper, Rouse and'
            ' Willis 1968, Beg et al. 1974, Srinivasan and Girirajan 1982).',
            'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ],
                'b_AA2' : [ round( 8 * np.pi**2 * b[el][0], 2 ) ],
                'b_err_AA2' : [ round( 8 * np.pi**2 * b[el][1], 2 ) ] } ] )

def export_xs():
    E, s, e = koester()
    compare.export_literature(
        'koester1985_baf2', koester_ref,
        'Total cross sections of BaF2 single crystals per BaF2 at room'
        ' temperature (taken as 293 K), from transmission: at 0.57 meV'
        ' 9.24(7) b, as given in the text (p. 109), and at 1.26, 5.19, 18.8'
        ' and 132 eV the cross sections per Ba atom of Table 4 (row 1) plus'
        ' the 7.28 b per F2 subtracted for them.', 'total_xs',
        [ { 'temperature_K' : 293.0, 'energy_eV' : E.tolist(),
            'xs_barn' : s.tolist(), 'xs_err_barn' : e.tolist() } ] )

def export_dispersion():
    h = hurrell()
    series = []
    for d in directions:
        for br in dict.fromkeys( x[2] for x in h if x[0] == d ):
            p = [ x for x in h if x[0] == d and x[2] == br ]
            s = { 'temperature_K' : 293.0, 'direction' : d }
            if br:
                s['branch'] = br
            s.update( { 'xi' : [ x[1] for x in p ],
                        'energy_meV' : [ x[3] for x in p ] } )
            if not any( np.isnan( x[4] ) for x in p ):
                s['energy_err_meV'] = [ x[4] for x in p ]
            series.append( s )
    compare.export_literature(
        'hurrell1970_baf2', hurrell_ref,
        'Phonon energies of BaF2 at room temperature (taken as 293 K) from'
        ' coherent inelastic neutron scattering on a single crystal (triple'
        ' axis spectrometer), Table 1 of the publication, along (0,0,xi),'
        ' (xi,xi,0) and (xi,xi,xi), in units of 2 pi/a, one series per'
        ' branch with the labels of the table (O for the optic branches,'
        ' printed with a glyph like a zero).', 'dispersion', series )
    c11, c44, c12 = elastic()
    compare.export_literature(
        'hurrell1970_baf2_sound', hurrell_ref,
        'Sound velocities of BaF2 at room temperature from the elastic'
        ' constants of D. Gerlich, Phys. Rev. 135 (1964) A1331, as listed in'
        f' Table 3 of the publication (c11, c44, c12 = {c11:g}, {c44:g},'
        f' {c12:g} GPa), as v = sqrt(C/rho) with the density of the cell'
        f' a = {a} Aa ({rho:.3f} g/cm^3), along [100], [110] and [111], one'
        ' series per wave, with the polarisation of the transverse waves'
        ' along [110] in its label.', 'sound_velocity',
        [ { 'temperature_K' : 293.0, 'direction' : d, 'branch' : br,
            'velocity_m_per_s' : round( velocity( combo, div ) ),
            'method' : 'elastic constants' }
          for d, br, _, combo, div in sound_waves ] )
    b = branches( 'phonondb' )
    compare.export_literature(
        'togo_phonondb_mp1029_baf2', togo_ref,
        'Phonon branches of BaF2 calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-1029, {phonondb_url}, the same'
        ' calculation as the phonon spectra of BaF2_sg225_BariumFluoride.ncmat,'
        + branch_text + ' by the overlap of the eigenvectors at neighbouring'
        ' wave vectors.', 'dispersion',
        [ { 'direction' : d, 'xi' : b[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in b[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0', stated_at = phonondb_url )
    bm = branches( 'mp' )
    compare.export_literature(
        'materialsproject_mp1029_baf2', mp_ref,
        'Phonon branches of BaF2 calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        ' term from its Born charges),'
        f' entry mp-1029, {mp_url}, the same calculation as the phonon'
        ' spectra of BaF2_sg225_BariumFluoride_mp.ncmat,' + branch_text
        + ' by the overlap of the eigenvectors at neighbouring wave vectors.',
        'dispersion',
        [ { 'direction' : d, 'xi' : bm[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in bm[d]['branches'] ],
        calculated = True, terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )
    bs = branches( 'shellmodel' )
    compare.export_literature(
        'hurrell1970_baf2_shellmodel', hurrell_ref,
        'Phonon branches of BaF2 calculated with the shell model of the'
        ' publication (parameters of its Table 2, fitted to the measured'
        ' branches), the same calculation as the phonon spectra of'
        ' BaF2_sg225_BariumFluoride_shellmodel.ncmat,' + branch_text
        + ' by the best overlap of the eigenvectors at neighbouring wave'
        ' vectors.', 'dispersion',
        [ { 'direction' : d, 'xi' : bs[d]['xi'], 'frequency_THz' : y }
          for d in directions for y in bs[d]['branches'] ],
        calculated = True )

validation = """\
# Validation of BaF2_sg225_BariumFluoride.ncmat against the heat capacity
# and entropy of NIST-JANAF, the displacements of Ba and F from
# diffraction, the phonon branches measured by inelastic neutron
# scattering, the sound velocities of the elastic constants and the total
# cross sections measured by Koester et al.

[[datafile]]
file = "BaF2_sg225_BariumFluoride_mp.ncmat"
label = "Materials Project (pheasy)"
reason = "{reason_mp}"
extra = true

[[datafile]]
file = "BaF2_sg225_BariumFluoride_shellmodel.ncmat"
label = "shell model (Hurrell and Minkiewicz 1970)"
reason = "{reason_sm}"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{c_cp}"
xmin = 5
xmax = 1200

[[plot.data]]
literature = "janaf_ba019_baf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "{c_s}"
xmin = 100
xmax = 1200

[[plot.data]]
literature = "janaf_ba019_baf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Ba"
cfg = [""]
comment = "{c_ba}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "srinivasan1982_baf2_ba"
element = "Ba"

[[plot.data]]
literature = "cooper1968_baf2_ba"
element = "Ba"

[[plot.data]]
literature = "butt1993_baf2_ba"
element = "Ba"
extra = true

[[plot]]
kind = "msd"
title = "displacements of F"
cfg = [""]
comment = "{c_f}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "srinivasan1982_baf2_f"
element = "F"

[[plot.data]]
literature = "cooper1968_baf2_f"
element = "F"

[[plot.data]]
literature = "butt1993_baf2_f"
element = "F"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of BaF2 was found."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "{c_disp}"

[[plot.data]]
literature = "hurrell1970_baf2"

[[plot.data]]
literature = "hurrell1970_baf2_sound"

[[plot.data]]
literature = "togo_phonondb_mp1029_baf2"
line = true
line_reason = "{line_reason}"
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp1029_baf2"
line = true
line_reason = "{line_reason_mp}"
vdos_of_datafile = "BaF2_sg225_BariumFluoride_mp.ncmat"

[[plot.data]]
literature = "hurrell1970_baf2_shellmodel"
line = true
line_reason = "{line_reason_sm}"
vdos_of_datafile = "BaF2_sg225_BariumFluoride_shellmodel.ncmat"

[[plot]]
kind = "total_xs"
title = "total cross section"
cfg = [""]
comment = "{c_xs}"
xmin = 1e-4
xmax = 200

[[plot.data]]
literature = "koester1985_baf2"
divide_by = 3
"""

def pc( x, digits = 0 ):
    return f'{100 * x:+.{digits}f}%'

def numbers():
    # The numbers of the comments of the validation plots, per candidate.
    T, cp, S = compare.janaf( 'Ba-019', tmin = 100, tmax = 1200 )
    ts, bs = srinivasan()
    tc, bc = cooper()
    Ek, sk, _ = koester()
    n = {}
    for key, ( _, f ) in zip( ( 'old', 'new', 'mp', 'sm' ), dyn(),
                              strict = True ):
        cv = 3 * compare.cv_file( f, T )
        s = 3 * compare.entropy_file( f, T )
        n[key] = {
            'cv' : dict( zip( T, cv / cp - 1, strict = True ) ),
            's' : dict( zip( T, s / S - 1, strict = True ) ),
            's15' : 3 * compare.entropy_file( f, [ 15.0 ] )[0] / 0.37656 - 1,
            'sri' : { e : [ review.msd_at( f, t )[e] * 8 * np.pi**2 / b - 1
                            for t, b in zip( ts, bs[e], strict = True ) ]
                      for e in elements },
            'coo' : { e : [ review.msd_at( f, t )[e] * 8 * np.pi**2 / b - 1
                            for t, b in zip( tc, bc[e], strict = True ) ]
                      for e in elements },
            'msd293' : review.msd_at( f, 293 ),
            'xs' : xs_ratio( f, Ek ) / sk - 1 }
    return n

def comments():
    n = numbers()
    p, q, w = n['new'], n['mp'], n['sm']
    ph, mp, sm = results( 'phonondb' ), results( 'mp' ), results(
        'shellmodel' )
    b = butt()
    _, bs = srinivasan()
    tc, bc = cooper()
    _, sk, ek = koester()
    rms = { k : float( np.sqrt( np.mean( [ x[3]**2 for x in
                                           branch_deviations( k ) ] ) ) )
            for k in keys }
    ds = { k : sound_ratios( k ) for k in keys }

    def rng( x, digits = 0 ):
        return f'{pc( min( x ), digits )} to {pc( max( x ), digits )}'

    def thermo( r ):
        return ( f'heat capacity {pc( r["cv"][100.0], 1 )} from NIST-JANAF at'
                 f' 100 K, entropy {pc( r["s"][298.15], 1 )} at 298 K' )
    reason_mp = (
        'VDOS from the force constants of the Materials Project (mp-1029,'
        f' pheasy, with its Born charges, a = {mp["cell"]:.3f} Aa): '
        + thermo( q ) + f' (BaF2_sg225_BariumFluoride.ncmat'
        f' {pc( p["cv"][100.0], 1 )} and {pc( p["s"][298.15], 1 )}),'
        ' displacements at 293 K'
        f' {pc( q["msd293"]["Ba"] / b["Ba"][0] - 1, 1 )} (Ba) and'
        f' {pc( q["msd293"]["F"] / b["F"][0] - 1, 1 )} (F) from the'
        ' recommended values of Butt et al. 1993'
        f' (BaF2_sg225_BariumFluoride.ncmat'
        f' {pc( p["msd293"]["Ba"] / b["Ba"][0] - 1, 1 )} and'
        f' {pc( p["msd293"]["F"] / b["F"][0] - 1, 1 )}). Its branches are'
        f' {rms["mp"]:.2f} meV (rms) from the measured ones'
        f' (BaF2_sg225_BariumFluoride.ncmat {rms["phonondb"]:.2f} meV), its'
        ' transverse sound velocities'
        f' {rng( [ ds["mp"][i] for i in ( 1, 3, 4, 6 ) ] )} from those of the'
        ' elastic constants.' )
    reason_sm = (
        'VDOS from the shell model fitted by Hurrell and Minkiewicz (1970) to'
        ' their measured phonon branches (parameters of their Table 2,'
        f' {sm["mesh"]}^3 mesh): ' + thermo( w )
        + ', displacements at 293 K'
        f' {pc( w["msd293"]["Ba"] / b["Ba"][0] - 1, 1 )} (Ba) and'
        f' {pc( w["msd293"]["F"] / b["F"][0] - 1, 1 )} (F) from the'
        ' recommended values of Butt et al. 1993. Its branches are'
        f' {rms["shellmodel"]:.1f} meV (rms) from the measured ones, with'
        ' the longitudinal optical branch too low near the zone centre.' )
    c_cp = (
        'Heat capacity of NIST-JANAF, below 298 K from the calorimetry of'
        ' Pitzer, Smith and Latimer (1938), which starts at 14 K.'
        ' BaF2_sg225_BariumFluoride.ncmat is'
        f' {pc( p["cv"][100.0], 1 )} from it at 100 K,'
        f' {pc( p["cv"][200.0], 1 )} at 200 K and'
        f' {pc( p["cv"][298.15], 1 )} at 298 K, where thermal expansion makes'
        ' the measured Cp exceed the harmonic Cv. The curves of the Materials'
        f' Project give {pc( q["cv"][100.0], 1 )}, {pc( q["cv"][200.0], 1 )}'
        f' and {pc( q["cv"][298.15], 1 )}, those of the shell model'
        f' {pc( w["cv"][100.0], 1 )}, {pc( w["cv"][200.0], 1 )} and'
        f' {pc( w["cv"][298.15], 1 )}. Its sound velocities give a Debye'
        f' temperature at 0 K of {ph["debye0"]:.0f} K.' )
    c_s = (
        'Entropy of NIST-JANAF (an evaluation, 96.40(42) J/(K mol BaF2) at'
        ' 298.15 K). BaF2_sg225_BariumFluoride.ncmat is'
        f' {pc( p["s"][100.0], 1 )} from it at 100 K and'
        f' {pc( p["s"][298.15], 1 )} at 298 K, the curves of the Materials'
        f' Project {pc( q["s"][100.0], 1 )} and {pc( q["s"][298.15], 1 )},'
        f' those of the shell model {pc( w["s"][100.0], 1 )} and'
        f' {pc( w["s"][298.15], 1 )}. At 15 K NIST-JANAF gives 0.09'
        ' cal/(K mol), one digit, from which BaF2_sg225_BariumFluoride.ncmat'
        f' is {pc( p["s15"], 1 )}. At high temperatures the measured entropy'
        ' also holds thermal expansion and anharmonicity, which the harmonic'
        ' curves lack.' )

    def c_msd( el ):
        i = len( tc ) - 1
        return (
            'X-ray powder diffraction at 78 to 298 K (Srinivasan and'
            f' Girirajan 1982, B = {bs[el][0]:.2f} to {bs[el][-1]:.2f} Aa^2)'
            ' and neutron diffraction on a single crystal at 293 to 879 K'
            f' (Cooper, Rouse and Willis 1968, B = {bc[el][0]:.2f} to'
            f' {bc[el][i]:.2f}'
            ' Aa^2). BaF2_sg225_BariumFluoride.ncmat is'
            f' {rng( p["sri"][el], 1 )} from the X-ray values and'
            f' {pc( p["coo"][el][0], 1 )} from the neutron value at 293 K,'
            f' {pc( p["coo"][el][i], 1 )} at 879 K, where thermal expansion'
            ' and anharmonicity add to the measured displacements. At 293 K it'
            f' is {pc( p["msd293"][el] / b[el][0] - 1, 1 )} from the'
            ' recommended'
            f' value of Butt et al. (1993), B = {8 * np.pi**2 * b[el][0]:.2f}'
            f'({100 * 8 * np.pi**2 * b[el][1]:.0f}) Aa^2. The curves of the'
            f' Materials Project are {rng( q["sri"][el], 1 )} and'
            f' {pc( q["coo"][el][0], 1 )} from them, those of the shell model'
            f' {rng( w["sri"][el], 1 )} and {pc( w["coo"][el][0], 1 )}.' )
    c_disp = (
        'Phonon energies at room temperature from inelastic neutron'
        ' scattering on a single crystal (Hurrell and Minkiewicz 1970) and'
        ' sound velocities from the elastic constants of Gerlich (1964) at'
        ' room temperature, against the branches of phonondb (PBEsol, with'
        f' Born charges, a = {ph["cell"]:.3f} Aa), from which the phonon'
        ' spectra of BaF2_sg225_BariumFluoride.ncmat come, of the Materials'
        f' Project (a = {mp["cell"]:.3f} Aa, with Born charges) and of the'
        ' shell model fitted to the measured energies by Hurrell and'
        ' Minkiewicz.'
        f' With the nearest branch, phonondb is {rms["phonondb"]:.1f} meV'
        f' (rms) from the measured energies, the Materials Project'
        f' {rms["mp"]:.1f} meV and the shell model {rms["shellmodel"]:.1f}'
        ' meV. The sound velocities of phonondb are'
        f' {rng( ds["phonondb"], 1 )} from those of the elastic constants,'
        f' those of the Materials Project {rng( ds["mp"], 1 )} and those of'
        f' the shell model {rng( ds["shellmodel"], 1 )}.' )
    xs = list( p['xs'] )
    c_xs = (
        'Total cross sections of BaF2 single crystals measured by Koester,'
        f' Knopf and Waschkowski (1985): {sk[0]:g}({100 * ek[0]:.0f}) b per'
        f' BaF2 at 0.57 meV, where absorption gives {absorbed( 0.57e-3 ):.0%}'
        ' of it, and'
        f' {sk[1]:g} to {sk[-1]:g} b at 1.26 to 132 eV (the values of Ba they'
        ' derived plus the 7.28 b per F2 they subtracted).'
        f' BaF2_sg225_BariumFluoride.ncmat is {pc( xs[0], 1 )} from them at'
        f' 0.57 meV and {pc( min( xs[1:] ), 1 )} to {pc( max( xs[1:] ), 1 )}'
        ' at 1.26 to 132 eV. Measured cross sections at these energies also'
        ' hold the scattering of neutrons by the electrons of the atoms,'
        f' about +{100 * ne_term():.1f}% for BaF2 where the atomic form'
        ' factors are small, which NCrystal leaves out.' )

    def line_reason( key, extra = '' ):
        dmax = max( branches( key )[d]['max_second_difference']
                    for d in directions )
        return ( 'Branches at steps of 0.01 in xi, followed through crossings'
                 f' by eigenvector overlap{extra}: the largest second'
                 f' difference along a branch is {dmax:.3f} THz, and the'
                 ' curves were checked by eye.' )
    return { 'reason_mp' : reason_mp, 'reason_sm' : reason_sm,
             'c_cp' : c_cp, 'c_s' : c_s, 'c_ba' : c_msd( 'Ba' ),
             'c_f' : c_msd( 'F' ), 'c_disp' : c_disp, 'c_xs' : c_xs,
             'line_reason' : line_reason( 'phonondb', ' (phonopy)' ),
             'line_reason_mp' : line_reason( 'mp', ' (phonopy)' ),
             'line_reason_sm' : line_reason( 'shellmodel' ) }

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the curves of the alternatives.
    compare.export_validation( fn, validation.format( **comments() ) )
    compare.export_datafile( fn_mp )
    compare.export_datafile( fn_sm )
    export_thermo()
    export_msd()
    export_xs()
    export_dispersion()

def main():
    structures()
    plot_vdos()
    plot_thermo()
    plot_msd()
    plot_dispersion()
    plot_xs()
    summary()
    datalib()

if __name__ == '__main__':
    main()
