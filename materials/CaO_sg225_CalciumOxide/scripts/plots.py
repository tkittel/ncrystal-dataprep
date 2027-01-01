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
# VDOS curves of the candidates (the file of NCrystal 4.4.6, the shell
# models II (proposed) and I of Saunderson and Peckham 1971, phonondb and
# the Materials Project), heat capacity against Gmelin 1969 and NIST-JANAF,
# entropy against NIST-JANAF, msd against Vidal-Valat et al. 1978, phonon
# branches and sound velocities against Saunderson and Peckham, and total
# cross sections of the file and the proposed one. Printed: the numbers of
# the README and of the comments of the validation plots. Also the files
# for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import (
    fn,
    fn_mp,
    fn_phonondb,
    fn_shell1,
    fractions,
    gmelin,
    phonondb_url,
    rows,
    vidalvalat,
)

from ncdataprep import compare, matutils, plots, review

elements = ( 'Ca', 'O' )
janaf_table = 'Ca-027'
OLD = compare.old( 'phonondb 2018 and OCLIMAX' )
NEW = compare.proposed( 'shell model II, Saunderson and Peckham 1971' )
SH1 = compare.candidate( 'shell model I, Saunderson and Peckham 1971' )
PDB = compare.candidate( 'phonondb mp-2605 (PBEsol, with LO-TO)' )
MP = compare.candidate( 'Materials Project mp-2605 (pheasy, with LO-TO)' )
cifs = ( ( 'COD 9008605 (Wyckoff 1963, NBS cell)', 'cod_9008605.cif' ),
         ( 'COD 1000044 (Primak et al. 1948)', 'cod_1000044.cif' ),
         ( 'COD 1011094 (Oftedal 1927)', 'cod_1011094.cif' ),
         ( 'COD 1011095 (Natta and Passerini 1929)', 'cod_1011095.cif' ),
         ( 'COD 1011327 (Gerlach 1922)', 'cod_1011327.cif' ),
         ( 'COD 9006694 (Fiquet et al. 1999, 298K)', 'cod_9006694.cif' ),
         ( 'COD 9006712 (Fiquet et al. 1999, 300K)', 'cod_9006712.cif' ),
         ( 'COD 9006731 (Fiquet et al. 1999, 298K)', 'cod_9006731.cif' ),
         ( 'mp-2605 (relaxed)', 'mp-2605.cif' ) )
# Directions of the dispersion plots: label of Table 1, wave vector at xi=1
# (units of 2 pi/a), largest xi, direction of the sound velocities, and xi
# per zeta of Table 1.
directions = { 'Gamma-X' : ( '[q00]', ( 1, 0, 0 ), 1.0, '[100]', 1.0 ),
               'Gamma-K-X' : ( '[qq0]', ( 1, 1, 0 ), 1.0, '[110]', 1.0 ),
               'Gamma-L' : ( '[qqq]', ( 1, 1, 1 ), 0.5, '[111]', 0.5 ) }
B2U = 1 / ( 8 * np.pi**2 )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( SH1, out( fn_shell1 ) ), ( PDB, out( fn_phonondb ) ),
             ( MP, out( fn_mp ) ) )

KEYS = ( 'old', 'new', 'shell1', 'pdb', 'mp' )

def files():
    return dict( zip( KEYS, ( f for _, f in dyn() ), strict = True ) )

def phonopy( key ):
    return json.loads( out( 'phonons.json' ).read_text() )[key]

def shell():
    return json.loads( out( 'shellmodel.json' ).read_text() )

def calc_table1():
    # {key: Table 1 frequencies} of the calculations with branches.
    sh = shell()['models']
    return { 'new' : sh['II']['table1'], 'shell1' : sh['I']['table1'],
             'pdb' : phonopy( 'phonondb' )['table1'],
             'mp' : phonopy( 'mp' )['table1'] }

def table1_dev( calc ):
    # Calculated minus measured frequencies (THz) of Table 1: the
    # calculated mode nearest to each measured one.
    out_ = []
    for r, ( br, d, z, f ) in zip( rows( 'saunderson1971_table1.csv' ), calc,
                                   strict = True ):
        assert ( br, d, z ) == ( r['branch'], r['direction'],
                                 float( r['zeta'] ) )
        nu = float( r['nu_THz'] )
        out_.append( min( f, key = lambda x: abs( x - nu ) ) - nu )
    return np.array( out_ )

def calc_bands():
    # {key: bands} of the calculations, and of phonondb without the
    # non-analytic term (as the curves of the file).
    sh = shell()['models']
    return { 'new' : sh['II']['bands'], 'shell1' : sh['I']['bands'],
             'pdb' : phonopy( 'phonondb' )['bands'],
             'mp' : phonopy( 'mp' )['bands'] }

def elastic_velocities():
    # Sound velocities (km/s) of the measured elastic constants, with the
    # density of the data file.
    return produce.elastic_velocities(
        1e3 * NC.createInfo( str( out( fn ) ) ).density )

def debye_elastic( n = 20000 ):
    # Debye temperature (K) at 0K of the sound waves of the measured elastic
    # constants (n directions), with the density and the number of atoms per
    # volume of the data file.
    r = { x['quantity'] : 100e9 * float( x['value'] )
          for x in rows( 'saunderson1971_table2.csv' ) }
    c = compare.elastic_cubic( r['C11'], r['C12'], r['C44'] )
    rho = 1e3 * NC.createInfo( str( out( fn ) ) ).density
    return compare.debye_from_sound( compare.christoffel(
        c, rho, compare.sphere_directions( n ) ), 8 / ( 1e-10 * produce.a )**3 )

def sound_all():
    sh = shell()['models']
    return { 'new' : sh['II']['sound'], 'shell1' : sh['I']['sound'],
             'pdb' : phonopy( 'phonondb' )['sound'],
             'mp' : phonopy( 'mp' )['sound'] }

def sound_dev( k ):
    ev = elastic_velocities()
    return [ x[2] / v - 1 for x, ( _, _, v ) in zip( sound_all()[k], ev,
                                                      strict = True ) ]

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 file (O at 0,0,1/2)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Ca', 'O', 6 ), ) )
    review.plot_structures( s, 0, 'CaO' )

def plot_vdos():
    curves = [ ( lbl, { el : compare.full_vdos( f, el ) for el in elements } )
               for lbl, f in dyn() ]
    review.plot_vdos( curves, fractions, 0.075 )

def theta( f, t ):
    # Apparent Debye temperature (K) of the harmonic Cv of data file f at t.
    from scipy.optimize import brentq
    c = compare.cv_file( f, [ t ] )[0]
    return brentq( lambda th: compare.cv( *compare.debye_vdos( th ), t ) - c,
                   50, 3000 )

def theta_measured( t, cp ):
    from scipy.optimize import brentq
    return brentq( lambda th: compare.cv( *compare.debye_vdos( th ), t )
                   - cp / 2, 50, 3000 )

def plot_heatcapacity():
    # Cv of the candidates per mol of atoms from 2 to 300K against Cp of
    # Gmelin and NIST-JANAF, Cv/Cp-1 at the measured points, and apparent
    # Debye temperatures. Printed: Cv/Cp-1 at the temperatures of Gmelin
    # and NIST-JANAF, and Debye temperatures at 2 and 20K.
    plt = plots.plt()
    Tg, cpg = gmelin()
    T, cp, _ = compare.janaf( janaf_table, tmin = 50, tmax = 400 )
    Tc = np.linspace( 2, 300, 299 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.4 ), sharex = True,
                             layout = 'constrained' )
    lbls = [ lb for lb, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( lbls ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        r = compare.cv_file( f, Tg ) / ( cpg / 2 ) - 1
        axs[1].plot( Tg, 100 * r, **{ **st, 'marker' : 'o', 'ms' : 2 } )
        tt = Tc[Tc >= 4]
        axs[2].plot( tt, [ theta( f, t ) for t in tt ], **st )
        rj = compare.cv_file( f, T ) / ( cp / 2 ) - 1
        print( f'{lbl}: Cv/Cp(Gmelin)-1 ' + ', '.join(
            f'{t:g}K {x:+.1%}' for t, x in zip( Tg, r, strict = True ) )
            + '; Cv/Cp(NIST-JANAF)-1 ' + ', '.join(
                f'{t:g}K {x:+.1%}' for t, x in zip( T, rj, strict = True ) )
            + f'; Debye temperature at 2K {theta( f, 2.0 ):.0f}K, at 20K'
            f' {theta( f, 20.0 ):.0f}K' )
    axs[0].plot( Tg, cpg / 2, 'ks', ms = 2.5, mfc = 'none',
                 label = compare.measured( 'Cp, Gmelin 1969' ) )
    axs[0].plot( T, cp / 2, 'ko', ms = 3, label = compare.measured(
        'Cp, NIST-JANAF Ca-027' ) )
    th = [ theta_measured( t, c ) for t, c in zip( Tg, cpg, strict = True ) ]
    axs[2].plot( Tg, th, 'ks', ms = 2.5, mfc = 'none' )
    axs[2].plot( [ 0 ], [ 605 ], 'k^', ms = 5, clip_on = False )
    print( f'Debye temperature of the elastic constants {debye_elastic():.0f}'
           'K' )
    print( 'Debye temperatures of Gmelin\'s Cp: ' + ', '.join(
        f'{t:g}K {x:.0f}' for t, x in zip( Tg, th, strict = True ) ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(Gmelin) - 1 [%]' )
    axs[1].set_ylim( -50, 30 )
    axs[2].set_ylabel( 'Debye temperature [K]\n(triangle: 605K at 0K)' )
    axs[2].set_ylim( 450, 750 )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 300 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_thermo():
    review.plot_thermo( dyn(), janaf_table, 2, 1500,
                        ( 100, 200, 298.15, 500, 1000, 1500 ) )

def butt():
    # B (Aa^2) of Ca and O recommended at 293 K by Butt et al. 1993.
    r = { x['quantity'] : float( x['value'] )
          for x in rows( 'butt1993_table1_cao.csv' ) }
    return { 'Ca' : r['B+ (Ca)'], 'O' : r['B- (O)'] }

def plot_msd():
    v = vidalvalat()
    b = butt()
    print( 'Butt et al. 1993 against Vidal-Valat et al. 1978: ' + ', '.join(
        f'{e} B {b[e]:.2f} against {8 * np.pi**2 * v[e][0]:.2f} Aa^2'
        for e in elements ) )
    meas = [ ( compare.measured( 'Vidal-Valat et al. 1978, X-ray, single'
                                 ' crystal' ), 293.0,
               { e : x[0] for e, x in v.items() } ) ]
    review.plot_msd( dyn(), elements, meas, tmax = 1000 )
    for lbl, f in dyn():
        m = review.msd_at( f, 293 )
        print( f'{lbl}: msd at 293K ' + ', '.join(
            f'{e} {m[e]:.5f} ({m[e] / v[e][0] - 1:+.1%}, '
            f'{( m[e] - v[e][0] ) / v[e][1]:+.1f} sigma)' for e in elements )
            + ', at 0K ' + ', '.join(
                f'{e} {x:.5f}' for e, x in review.msd_at( f, 0.01 ).items() ) )

def thermal_expansion():
    # Volume expansion coefficient (1/K) at 300K from the cells of Fiquet et
    # al. 1999 of the run from 300 to 664K (linear fit of a).
    pts = []
    for c in ( 9006712, 9006713, 9006714, 9006715 ):
        t = inp( f'cod_{c}.cif' ).read_text()
        def num( key, t = t ):
            return float( next( ln.split()[1] for ln in t.splitlines()
                                if ln.startswith( key ) ).split( '(' )[0] )
        pts.append( ( num( '_diffrn_ambient_temperature' ),
                      num( '_cell_length_a' ) ) )
    T, a = np.array( pts ).T
    k, a0 = np.polyfit( T, a, 1 )
    return 3 * k / ( a0 + k * 300 ), pts

def cp_minus_cv( t = 298.15 ):
    # Cp-Cv (J/(K mol CaO)) = T V beta^2 K at t, with the bulk modulus of
    # the measured elastic constants (adiabatic, (C11+2C12)/3).
    beta, _ = thermal_expansion()
    r = { x['quantity'] : float( x['value'] )
          for x in rows( 'saunderson1971_table2.csv' ) }
    K = 1e11 * ( r['C11'] + 2 * r['C12'] ) / 3
    V = 6.02214076e23 * ( 1e-10 * produce.a )**3 / 4
    return t * V * beta**2 * K

def plot_xs():
    # Total cross sections of the NCrystal 4.4.6 file and the proposed one,
    # polycrystal and without Bragg scattering, at 293.15 and 77K, and,
    # printed, the ratios of the candidates to the file.
    review.plot_xs( ( ( 'NCrystal 4.4.6 file', inp( fn ), '--' ),
                      ( 'proposed file', out( fn ), '-' ) ), ( 293.15, 77 ) )
    wl = np.array( [ 1.0, 2.0, 4.0, 6.0, 8.0, 10.0 ] )
    for t in ( 293.15, 77 ):
        ref = compare.total_xs( NC.load( f'{inp( fn )};temp={t}K' ), wl )
        for lbl, f in dyn()[1:]:
            r = compare.total_xs( NC.load( f'{f};temp={t}K' ), wl ) / ref
            print( f'{lbl} / NCrystal 4.4.6 at {t:g}K: ' + ', '.join(
                f'{w:g}Aa {x - 1:+.1%}' for w, x in zip( wl, r,
                                                         strict = True ) ) )
        # Scattering alone beyond the Bragg cut-off (5.55 Aa), where only
        # inelastic (and incoherent elastic) scattering remains.
        wc = np.array( [ 6.0, 8.0, 10.0 ] )
        sref = NC.load( f'{inp( fn )};temp={t}K' ).scatter.xsect( wl = wc )
        for lbl, f in dyn()[1:]:
            r = NC.load( f'{f};temp={t}K' ).scatter.xsect( wl = wc ) / sref
            print( f'{lbl} / NCrystal 4.4.6 at {t:g}K, scattering only: '
                   + ', '.join( f'{w:g}Aa {x - 1:+.1%}' for w, x in zip(
                       wc, r, strict = True ) ) )
        el = [ NC.load( f'{f};temp={t}K;comp=coh_elas' ).scatter.xsect(
            wl = [ 1.0, 2.0 ] ) for f in ( inp( fn ), out( fn ) ) ]
        print( f'{t:g}K: proposed/file - 1 of the coherent elastic cross'
               f' section at 1 and 2 Aa: {el[1][0] / el[0][0] - 1:+.3f},'
               f' {el[1][1] / el[0][1] - 1:+.3f}' )

def plot_dispersion():
    # Branches of the calculations against the measured phonons of Table 1,
    # with the sound velocities of the measured elastic constants as lines
    # from Gamma. Printed: deviations from Table 1 and sound velocities.
    plt = plots.plt()
    calc = calc_bands()
    lbl = { 'new' : NEW, 'shell1' : SH1, 'pdb' : PDB, 'mp' : MP }
    sts = dict( zip( lbl, compare.styles( list( lbl.values() ) ),
                     strict = True ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.4 ), sharey = True,
                             layout = 'constrained',
                             gridspec_kw = { 'width_ratios' : [ 2, 2, 1 ] } )
    t1 = rows( 'saunderson1971_table1.csv' )
    ev = elastic_velocities()
    a = produce.a
    first = True
    for ax, ( dn, ( sd, h, xmax, sdir, xs ) ) in zip( axs, directions.items(),
                                                      strict = True ):
        for k, b in calc.items():
            st = sts[k]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], f, color = st['color'], lw = st['lw'],
                         ls = st.get( 'ls', '-' ),
                         label = lbl[k] if i == 0 and first else None )
        for kind, mk, wave in ( ( 'L', 'o', 'longitudinal' ),
                                ( 'T', 's', 'transverse' ) ):
            p = [ r for r in t1 if r['direction'] == sd
                  and r['branch'].startswith( kind ) ]
            ax.errorbar( [ xs * float( r['zeta'] ) for r in p ],
                         [ float( r['nu_THz'] ) for r in p ],
                         [ float( r['dnu_THz'] ) for r in p ], fmt = mk,
                         ms = 3.5, mfc = 'none', color = 'k',
                         label = compare.measured(
                             f'{wave}, Saunderson and Peckham 1971' )
                         if first else None )
        qn = 2 * np.pi / a * np.linalg.norm( h )
        for d, pol, v in ev:
            if d == sdir:
                x = np.array( [ 0, 0.2 * xmax ] )
                ax.plot( x, v * 10 * qn * x / ( 2 * np.pi ), 'k:', lw = 1.5,
                         zorder = 5, label = compare.measured(
                             'sound velocities, elastic constants' )
                         if first and pol == '[100]' else None )
        first = False
        ax.set_title( f'{dn} {sd}', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi [2 pi/a]' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 18 )
    fig.legend( loc = 'outside lower center', ncols = 3, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )
    for k, c in calc_table1().items():
        d = table1_dev( c )
        br = [ r['branch'][0] for r in t1 ]
        lo = [ r['branch'] == 'LO' for r in t1 ]
        sel_ta = np.array( [ r['branch'] in ( 'TA', 'T2A' ) for r in t1 ] )
        print( f'Table 1, {lbl[k]}: calc-measured rms'
               f' {np.sqrt( np.mean( d**2 ) ):.2f} THz, max'
               f' {d[np.abs( d ).argmax()]:+.2f}, mean {d.mean():+.2f};'
               f' L {np.mean( d[np.array( br ) == "L"] ):+.2f}, T'
               f' {np.mean( d[np.array( br ) == "T"] ):+.2f}, LO'
               f' {np.mean( d[np.array( lo )] ):+.2f}, TA'
               f' {np.mean( d[sel_ta] ):+.2f} THz' )
    for i, ( d, p, v ) in enumerate( ev ):
        print( f'sound {d} {p}: elastic constants {v:.3f} km/s, ' + ', '.join(
            f'{k} {sound_dev( k )[i]:+.1%}' for k in lbl ) )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6 file', inp( fn ) ), *dyn() ],
                    elements )
    sh = shell()
    print( f'shell models: unit of Table 3 from B_nc at a ='
           f' {sh["a_conversion"]} Aa (per row'
           f' {sh["a_conversion_per_row"]})' )
    for k, v in sh['models'].items():
        print( f'shell {k}: Gamma {v["gamma"]}, elastic'
               f' {v["elastic_1e12dyn_cm2"]} (with the unit of a ='
               f' {sh["a"]}: {v["elastic_if_converted_at_a"]}),'
               f' polarisabilities {v["polarisabilities_1e-24cm3"]}, B_nc'
               f' {v["B_nc"]}' )
    m = sh['MgO_row']
    print( f'MgO row at a = {m["a_conversion"]}: {m["converted"]},'
           f' polarisabilities {m["polarisabilities_1e-24cm3"]}' )
    for k in ( 'phonondb', 'phonondb_nonac', 'mp' ):
        p = phonopy( k )
        print( f'{k}: a {p["a"]} Aa, Gamma {p["gamma"]}, msd(293K) '
               + ', '.join( f'{e} {v["msd"]:.5f}'
                            for e, v in p['elements'].items() ) )
    beta, pts = thermal_expansion()
    print( f'Fiquet et al. cells {pts}: beta(300K) {beta:.3e} 1/K, Cp-Cv at'
           f' 298.15K {cp_minus_cv():.3f} J/(K mol CaO)' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

SAUNDERSON = ref( [ 'D.H.Saunderson', 'G.E.Peckham' ], 'The lattice dynamics'
                  ' of calcium oxide', 'Journal of Physics C 4 (1971)'
                  ' 2009-2016', 1971, '10.1088/0022-3719/4/14/016' )
GMELIN = ref( [ 'E.Gmelin' ], 'Thermal properties of alcaline-earth-oxides.'
              ' I. Specific heat measurements', 'Zeitschrift fuer'
              ' Naturforschung A 24 (1969) 1794-1800', 1969,
              '10.1515/zna-1969-1120' )
JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
             ' Edition, table Ca-027 (calcium oxide)', 'Journal of Physical'
             ' and Chemical Reference Data, Monograph 9 (1998)', 1998,
             '10.18434/T42S31' )
VIDAL = ref( [ 'G.Vidal-Valat', 'J.P.Vidal', 'K.Kurki-Suonio' ], 'X-ray'
             ' study of the atomic charge densities in MgO, CaO, SrO and'
             ' BaO', 'Acta Crystallographica A34 (1978) 594-602', 1978,
             '10.1107/S0567739478001254' )
TOGO = ref( [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
MPREF = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
               'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
               'K.A.Persson' ], 'Commentary: The Materials Project: A'
             ' materials genome approach to accelerating materials'
             ' innovation', 'APL Materials 1 (2013) 011002', 2013,
             '10.1063/1.4812323' )

def export_thermo():
    Tg, cpg = gmelin()
    compare.export_literature(
        'gmelin1969_cao', GMELIN, 'Heat capacity Cp of CaO (sintered powder,'
        ' adiabatic calorimetry) from 4 to 300 K, per mol of CaO, smoothed'
        ' values of the heat capacity table of the publication (p. 1799,'
        ' printed with the caption of Table 5, which is interchanged with'
        ' that of Table 4), converted from mJ/(K mol). Total uncertainty of'
        ' the smoothed curve below 0.8% (Table 2). The value printed at'
        ' 50 K (263 mJ/(K mol), between 1354 at 40 K and 4720 at 60 K) is a'
        ' misprint and is left out, and the row of 6 K, printed twice, is'
        ' given once.', 'heat_capacity',
        [ { 'temperatures_K' : Tg.tolist(),
            'cp_J_per_K_mol' : [ float( f'{x:.5g}' ) for x in cpg ] } ] )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    for ident, q, k, v, what in (
            ( 'janaf_ca027_cao', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_ca027_cao_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of crystalline CaO per mol of CaO, from'
            ' 100 to 1500 K, from table Ca-027 of NIST-JANAF (below 300 K'
            ' from the calorimetry of Gmelin 1969, melting point 3200 K). An'
            ' evaluation of calorimetry, so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def export_msd():
    r = next( x for x in rows( 'vidalvalat1978.csv' )
              if x['compound'] == 'CaO' )
    for el, k, name in ( ( 'Ca', 'plus', 'B+' ), ( 'O', 'minus', 'B-' ) ):
        compare.export_literature(
            f'vidalvalat1978_cao_{el.lower()}', VIDAL,
            f'Debye-Waller factor B of {el} in CaO at 293 K ({name} of Table'
            ' 2 of the publication), Fourier-refined from X-ray diffraction'
            ' (Mo Ka) on a single crystal, data corrected for thermal diffuse'
            ' scattering and anomalous dispersion, extinction negligible.',
            'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ],
                'b_AA2' : [ float( r[f'B{k}_AA2'] ) ],
                'b_err_AA2' : [ float( r[f'dB{k}_AA2'] ) ] } ] )

def export_dispersion():
    series = []
    t1 = rows( 'saunderson1971_table1.csv' )
    for dn, ( sd, _, _, _, xs ) in directions.items():
        for br in dict.fromkeys( r['branch'] for r in t1
                                 if r['direction'] == sd ):
            p = sorted( ( r for r in t1 if r['direction'] == sd
                          and r['branch'] == br ),
                        key = lambda r: float( r['zeta'] ) )
            series.append( {
                'temperature_K' : 293.0, 'direction' : dn, 'branch' : br,
                'xi' : [ round( xs * float( r['zeta'] ), 3 ) for r in p ],
                'frequency_THz' : [ float( r['nu_THz'] ) for r in p ],
                'frequency_err_THz' : [ float( r['dnu_THz'] ) for r in p ] } )
    compare.export_literature(
        'saunderson1971_cao', SAUNDERSON,
        'Phonon frequencies of a single crystal of CaO (about 4x3x3 cm)'
        ' measured at 293 K by inelastic neutron scattering (triple-axis'
        ' spectrometer at DIDO, Harwell, with the hot source), Table 1 of the'
        ' publication, along (xi,0,0), (xi,xi,0) and (xi,xi,xi) in units of 2'
        ' pi/a (the reduced wave vector of the table is xi along [100] and'
        ' [110], 2 xi along [111]), one series per direction and branch.'
        ' Points measured twice are given twice.', 'dispersion', series )
    sdir = { v[3] : k for k, v in directions.items() }
    r = { x['quantity'] : x['value']
          for x in rows( 'saunderson1971_table2.csv' ) }
    compare.export_literature(
        'saunderson1971_cao_sound', SAUNDERSON,
        'Sound velocities of CaO at room temperature (taken as 293 K) from'
        ' the elastic constants of Hite and Kearney (1967) given in Table 2'
        f' of the publication (C11 = {r["C11"]}, C12 = {r["C12"]}, C44 ='
        f' {r["C44"]} x 1e12 dyn/cm^2), as v = sqrt(C/rho) with the density'
        ' 3.346 g/cm^3 of a = 4.81072 Aa, along [100], [110] and [111], one'
        ' series per wave, with the polarisation of the transverse waves'
        ' (TA) in its label.', 'sound_velocity', [ {
            'temperature_K' : 293.0, 'direction' : sdir[d],
            'branch' : 'LA' if p == d else f'TA {p}',
            'velocity_m_per_s' : round( 1e3 * v ),
            'method' : 'elastic constants' } for d, p, v in
                                         elastic_velocities() ] )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell,'
              ' xi in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors.' )
    def bands_series( bands ):
        return [ { 'direction' : dn, 'xi' : b['xi'],
                   'frequency_THz' : [ x + 0.0 for x in f ] }
                 for dn, b in bands.items() for f in b['branches'] ]
    b = calc_bands()
    compare.export_literature(
        'saunderson1971_cao_model2', SAUNDERSON,
        'Phonon branches of CaO calculated from the parameters of the shell'
        ' model II of Table 3 of the publication (fitted to the measured'
        ' dispersion and to the elastic and dielectric constants), with the'
        ' force constants converted to units of e^2/2v with the cell implied'
        ' by its B_nc column (a = 4.780 Aa) and the dynamics at a = 4.81072'
        f' Aa, the model behind the phonon spectra of {fn}. At xi = 0 the'
        ' limit along the direction (LO split from TO)' + along,
        'dispersion', bands_series( b['new'] ), calculated = True )
    for key, ident, reference, origin, terms, stated_at in (
            ( 'pdb', 'togo_phonondb_mp2605_cao', TOGO,
              'Phonon branches of CaO calculated with phonopy from the force'
              ' constants of phonondb (A. Togo, PBEsol, with the non-analytic'
              f' term from Born charges), entry mp-2605, {phonondb_url}, the'
              f' same calculation as the phonon spectra of {fn_phonondb}',
              'CC-BY-4.0', phonondb_url ),
            ( 'mp', 'materialsproject_mp2605_cao', MPREF,
              'Phonon branches of CaO calculated with phonopy from the force'
              ' constants of the Materials Project (pheasy, with the'
              ' non-analytic term from its Born charges), entry mp-2605,'
              ' https://www.materialsproject.org/materials/mp-2605, the same'
              f' calculation as the phonon spectra of {fn_mp}', 'CC-BY-4.0',
              'https://next-gen.materialsproject.org/about/terms' ) ):
        compare.export_literature(
            ident, reference, origin + along, 'dispersion',
            bands_series( b[key] ), terms = terms, stated_at = stated_at,
            calculated = True )

def numbers():
    # Numbers of the comments of the validation plots.
    f = files()
    Tg, cpg = gmelin()
    temps, cp, S = compare.janaf( janaf_table )
    def cvg( k, t ):
        return 2 * compare.cv_file( f[k], [ t ] )[0] / cpg[Tg == t][0] - 1
    def sr( k, t ):
        return ( 2 * compare.entropy_file( f[k], [ t ] )[0]
                 / S[temps == t][0] - 1 )
    v = vidalvalat()
    msd = { k : review.msd_at( f[k], 293 ) for k in f }
    dev = { k : table1_dev( c ) for k, c in calc_table1().items() }
    return { 'cv' : { k : { t : cvg( k, t ) for t in ( 10, 20, 40, 60, 100,
                                                        200, 300 ) }
                      for k in f },
             's' : { k : ( sr( k, 100 ), sr( k, 298.15 ) ) for k in f },
             'theta2' : { k : theta( f[k], 2.0 ) for k in f },
             'msd' : msd, 'meas' : v,
             'rms' : { k : np.sqrt( np.mean( d**2 ) ) for k, d in dev.items() },
             'sound' : { k : max( sound_dev( k ), key = abs )
                         for k in sound_all() },
             'c44' : { k : sound_dev( k )[1] for k in sound_all() },
             'cpcv' : cp_minus_cv() / cp[temps == 298.15][0],
             'theta_el' : debye_elastic(),
             'lo' : { k : max( max( br ) for br in
                                calc_bands()[k]['Gamma-X']['branches'] )
                      for k in calc_bands() } }

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def pc( x ):
    return f'{100 * x:+.1f}%'

def validation():
    # Validation plots for the data file with the VDOS of the shell model II
    # (output/CaO_sg225_CalciumOxide.ncmat, as published), the phonondb,
    # Materials Project and shell model I candidates as extra data files.
    n = numbers()
    cv, msd, v = n['cv'], n['msd'], n['meas']
    d2 = { k : max( b['max_second_difference'] for b in x.values() )
           for k, x in calc_bands().items() }
    def m( k, el ):
        return f'{msd[k][el]:.4f}'
    def dm( k, el ):
        return f'{msd[k][el] / v[el][0] - 1:+.0%}'
    def cvs( k, ts ):
        return ', '.join( f'{pc( cv[k][t] )} at {t} K' for t in ts )
    T4 = ( 20, 60, 100, 200 )
    Tg, cpg = gmelin()
    sel = ( Tg >= 60 ) & ( Tg <= 300 )
    rn = compare.cv_file( files()['new'], Tg[sel] ) / ( cpg[sel] / 2 ) - 1
    cv_range = np.abs( rn ).max()
    above = Tg[sel][rn > 0.008]
    alts = ( 'pdb', 'mp', 'shell1' )
    spread = ( max( cv[k][300] for k in ( 'new', *alts ) )
               - min( cv[k][300] for k in ( 'new', *alts ) ) )
    reason_shell1 = (
        'VDOS of the shell model I of Saunderson and Peckham 1971 (Table 3'
        ' of the publication, rigid Ca), set by the elastic and dielectric'
        ' constants and the infrared frequency alone. It gives the sound'
        ' velocities of the elastic constants within'
        f' {100 * abs( n["sound"]["shell1"] ):.1f}%, so a better heat'
        ' capacity below 30 K than the shell model II'
        f' ({cvs( "shell1", ( 10, 20 ) )}), but the measured phonons only'
        f' with an rms deviation of {n["rms"]["shell1"]:.2f} THz (shell'
        f' model II {n["rms"]["new"]:.2f} THz), a heat capacity'
        f' {cvs( "shell1", ( 60, 100 ) )} from the measured one, and'
        f' displacements at 293 K of {m( "shell1", "Ca" )} (Ca,'
        f' {dm( "shell1", "Ca" )}) and {m( "shell1", "O" )} Aa^2 (O,'
        f' {dm( "shell1", "O" )}) from X-ray diffraction.' )
    reason_pdb = (
        'VDOS from the phonon calculation of phonondb (PBEsol, mp-2605, with'
        ' Born charges), made at its relaxed cell, 0.9% smaller than'
        ' measured. Its acoustic branches give the sound velocities of the'
        f' elastic constants within {100 * abs( n["sound"]["pdb"] ):.0f}%,'
        ' so a better heat capacity below 30 K than the shell model II'
        f' ({cvs( "pdb", ( 10, 20 ) )}), but its optical branches are too'
        ' low: it gives the measured phonons with an rms deviation of'
        f' {n["rms"]["pdb"]:.2f} THz (shell model II'
        f' {n["rms"]["new"]:.2f} THz), a heat capacity'
        f' {cvs( "pdb", ( 60, 100, 200 ) )} from the measured one, and'
        f' displacements at 293 K of {m( "pdb", "Ca" )} (Ca,'
        f' {dm( "pdb", "Ca" )}) and {m( "pdb", "O" )} Aa^2 (O,'
        f' {dm( "pdb", "O" )}) from X-ray diffraction.' )
    reason_mp = (
        'VDOS from the force constants of the Materials Project (pheasy,'
        ' mp-2605, with Born charges). Its transverse sound waves are up to'
        f' {100 * abs( n["sound"]["mp"] ):.0f}% faster than those of the'
        ' elastic constants and its optical branches too low: it gives the'
        ' measured phonons with an rms deviation of'
        f' {n["rms"]["mp"]:.2f} THz (shell model II'
        f' {n["rms"]["new"]:.2f} THz), a heat capacity'
        f' {cvs( "mp", T4 )} from the measured one, and displacements at'
        f' 293 K of {m( "mp", "Ca" )} (Ca, {dm( "mp", "Ca" )}) and'
        f' {m( "mp", "O" )} Aa^2 (O, {dm( "mp", "O" )}) from X-ray'
        ' diffraction.' )
    cp_comment = (
        'Heat capacity of a sintered CaO powder measured by Gmelin (smoothed'
        ' values from 4 to 300 K, uncertainty below 0.8%), and that of'
        ' NIST-JANAF, which follows Gmelin up to 300 K. The harmonic Cv of'
        f' {fn}, from the shell model II of Saunderson and Peckham 1971'
        ' fitted to the phonons measured at 293 K, is within'
        f' {100 * cv_range:.1f}% of it from 60 to 300 K'
        f' ({cvs( "new", ( 60, 100, 200 ) )}), but above it by more than'
        f' the uncertainty from {above.min():.0f} to {above.max():.0f} K'
        f' (up to {100 * rn.max():+.1f}%), which a harmonic Cv can not'
        ' be, and'
        f' {cvs( "new", ( 10, 20 ) )}: the transverse sound waves of the'
        f' model are {100 * n["c44"]["new"]:.0f}% faster than those of the'
        ' measured elastic constants. phonondb gives'
        f' {cvs( "pdb", T4 )}, the Materials Project'
        f' {cvs( "mp", T4 )}. Gmelin finds a Debye temperature of 605(2) K'
        f' at 0 K, below the {n["theta_el"]:.0f} K of the measured elastic'
        f' constants. At 2 K {fn} gives {n["theta2"]["new"]:.0f} K,'
        f' phonondb {n["theta2"]["pdb"]:.0f} K. At 300 K Cp exceeds Cv by'
        f' about {100 * n["cpcv"]:.1f}% (thermal expansion of Fiquet et al.'
        ' 1999 and bulk modulus of the elastic constants), close to the'
        f' spread of the curves there ({100 * spread:.1f}%), and more at'
        ' higher temperatures, so the plot ends at 300 K.' )
    s_comment = (
        'Entropy of NIST-JANAF (from calorimetry, below 300 K that of'
        f' Gmelin 1969). {fn} is {pc( n["s"]["new"][0] )} from it at 100 K'
        f' and {pc( n["s"]["new"][1] )} at 298.15 K, phonondb'
        f' {pc( n["s"]["pdb"][0] )} and {pc( n["s"]["pdb"][1] )}, the'
        f' Materials Project {pc( n["s"]["mp"][0] )} and'
        f' {pc( n["s"]["mp"][1] )}. With rising temperature the measured'
        ' entropy grows faster than the harmonic ones, as the phonons'
        ' soften with thermal expansion.' )
    def msd_comment( el ):
        return (
            f'X-ray diffraction on a single crystal at 293 K, corrected for'
            ' thermal diffuse scattering (Vidal-Valat et al.):'
            f' {v[el][0]:.4f}({10000 * v[el][1]:.0f}) Aa^2, but repeating'
            ' the refinement with other cut-offs moved the B by 5 to 7%,'
            f' more than the quoted errors. {fn} gives'
            f' {m( "new", el )} Aa^2 at 293 K ({dm( "new", el )}), phonondb'
            f' {m( "pdb", el )} ({dm( "pdb", el )}), the Materials Project'
            f' {m( "mp", el )} ({dm( "mp", el )}) and the shell model I'
            f' {m( "shell1", el )} ({dm( "shell1", el )}).'
            + ' Butt et al. 1993 recommend the same B at 293 K, combined from'
            ' this study and that of Baldwin and Tompson 1964 (not shown).'
            + ( ' The Uiso of COD 7200686 (CaO as a secondary phase of a'
                ' CaD2 sample) are not shown.' if el == 'Ca' else '' ) )
    disp_comment = (
        'Phonons measured by neutrons at 293 K (Saunderson and Peckham'
        ' 1971), against the branches of the calculations: the shell model'
        f' II of the publication behind {fn} (rms deviation'
        f' {n["rms"]["new"]:.2f} THz), phonondb ({n["rms"]["pdb"]:.2f} THz)'
        f' and the Materials Project ({n["rms"]["mp"]:.2f} THz). xi is along'
        ' (xi,0,0), (xi,xi,0) and (xi,xi,xi) in units of 2 pi/a. Lines from'
        ' the zone centre: sound velocities of the measured elastic'
        ' constants. Saunderson and Peckham left out'
        ' of their fit the eight points below 5 THz, as resolution shifts'
        ' them up, and used the elastic constants instead. The shell model'
        ' II gives the sound velocities of the elastic constants within'
        f' {100 * abs( n["sound"]["new"]):.0f}%, phonondb within'
        f' {100 * abs( n["sound"]["pdb"] ):.0f}% and the Materials Project'
        f' within {100 * abs( n["sound"]["mp"] ):.0f}%.' )
    line_reason = {
        k : q( 'Branches at steps of 0.01 in xi, followed through crossings'
               ' by eigenvector overlap: the largest second difference along'
               f' a branch is {d2[k]:.2f} THz, and the curves were checked by'
               ' eye.' ) for k in d2 }
    return f'''\
# Validation of {fn} against the heat capacity of Gmelin 1969
# and NIST-JANAF, the entropy, the displacements of Ca and O from X-ray
# diffraction, and the phonons measured by neutrons.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol, with LO-TO splitting)"
reason = {q( reason_pdb )}
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project (pheasy, with LO-TO splitting)"
reason = {q( reason_mp )}
extra = true

[[datafile]]
file = "{fn_shell1}"
label = "shell model I, Saunderson and Peckham 1971"
reason = {q( reason_shell1 )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = 300

[[plot.data]]
literature = "gmelin1969_cao"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_ca027_cao"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 100
xmax = 1500

[[plot.data]]
literature = "janaf_ca027_cao_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Ca"
cfg = [""]
comment = {q( msd_comment( 'Ca' ) )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "vidalvalat1978_cao_ca"
element = "Ca"
note = "single crystal"

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = {q( msd_comment( 'O' ) )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "vidalvalat1978_cao_o"
element = "O"
note = "single crystal"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of CaO was found. The'
                     ' phonons measured by neutrons along three directions'
                     ' are in the plot of the phonon dispersion.' )}

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "saunderson1971_cao"

[[plot.data]]
literature = "saunderson1971_cao_sound"

[[plot.data]]
literature = "saunderson1971_cao_model2"
line = true
line_reason = {line_reason['new']}
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp2605_cao"
line = true
line_reason = {line_reason['pdb']}
vdos_of_datafile = "{fn_phonondb}"

[[plot.data]]
literature = "materialsproject_mp2605_cao"
line = true
line_reason = {line_reason['mp']}
vdos_of_datafile = "{fn_mp}"
extra = true
'''

def datalib():
    compare.export_validation( fn, validation() )
    for f in ( fn_shell1, fn_phonondb, fn_mp ):
        compare.export_datafile( f )
    export_thermo()
    export_msd()
    export_dispersion()

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_msd()
    plot_xs()
    plot_dispersion()
    summary()
    datalib()

if __name__ == '__main__':
    main()
