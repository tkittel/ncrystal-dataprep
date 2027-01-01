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
# VDOS curves of the candidates (the file of NCrystal 4.4.6, phonondb
# mp-22862 with the LO-TO splitting, the shell model 2 of Raunio and
# Rolandson 1970, the force constants of the Materials Project and the shell
# model II of Schmunk and Winder 1970), heat
# capacity at low temperatures against Morrison and Patterson (as tabulated
# by Archer 1992), heat capacity and entropy against NIST-JANAF and Archer
# 1992, msd against diffraction, total cross sections, the epithermal cross
# sections against Koester et al., the element data against EXFOR, and the
# phonon dispersion against Raunio et al. 1969, Schmunk and Winder 1970 and
# Lowndes and Martin 1969. Printed: the numbers of the README and of the
# comments of the validation plots, among them the sound velocities against
# the elastic constants of Fugate and Schuele 1966 and Schmunk and Winder.
# Also the files for ncrystal-datalib, for the proposed file (shell model II
# of Schmunk and Winder) as the data file.

import json
import textwrap

import branches
import NCrystal as NC
import numpy as np
import produce
import shellmodel
from produce import elements, fn, fn_mp, fn_raunio, janaf_table, phonondb_uuid

from ncdataprep import compare, matutils, plots, review, rocksalt

OLD = compare.old( 'phonondb 2018 (no LO-TO splitting) and OCLIMAX' )
PDB = compare.candidate( 'phonondb mp-22862 (PBEsol, LO-TO splitting)' )
RAU = compare.candidate( 'shell model 2, Raunio and Rolandson 1970' )
MP = compare.candidate( 'Materials Project mp-22862 (pheasy)' )
SCH = compare.proposed( 'shell model II, Schmunk and Winder 1970 (300 K)' )
LABELS = { 'old' : OLD, 'pdb' : PDB, 'rau' : RAU, 'mp' : MP, 'sch' : SCH }
cifs = ( ( 'COD 9008678 (Wyckoff 1963)', 'cod_9008678.cif' ),
         ( 'COD 9006374 (Wang and Reeber 1996, 300K)', 'cod_9006374.cif' ),
         ( 'COD 7132177 (Mettler et al. 2023, 295K)', 'cod_7132177.cif' ),
         ( 'COD 1000041 (Abrahams and Bernstein 1965)', 'cod_1000041.cif' ),
         ( 'mp-22862 (Materials Project, DFT)', 'mp-22862.cif' ) )
# Directions of the dispersion plot: wave vector at xi=1 (units of 2 pi/a)
# and the largest xi.
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }
B2U = 1 / ( 8 * np.pi**2 )
INVCM = 0.0299792458 # THz per cm^-1
R = compare.R

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def files():
    # {key: data file} of the VDOS candidates.
    return { 'old' : matutils.subdir( 'results' ) / fn,
             'pdb' : out( produce.fn_pdb ), 'rau' : out( fn_raunio ),
             'mp' : out( fn_mp ), 'sch' : out( fn ) }

def dyn():
    # (label, file) of the VDOS candidates.
    return [ ( LABELS[k], f ) for k, f in files().items() ]

rows = branches.rows

def value( s ):
    # Value and uncertainty of a number as printed, e.g. '0.0215(6)'.
    if '(' not in s:
        return float( s ), None
    v, e = s.rstrip( ')' ).split( '(' )
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e ) * 10.0**-d

def shell():
    return json.loads( out( 'shellmodel.json' ).read_text() )['models']

def phonopy( key ):
    return review.phonopy_results( key )

def calc_points():
    # {key: frequencies (THz) at branches.measured_points}.
    return { 'pdb' : phonopy( 'phonondb' )['points'],
             'rau' : shell()['2']['points'], 'mp' : phonopy( 'mp' )['points'],
             'old' : phonopy( 'phonondb_nonac' )['points'],
             'sch' : shell()['schmunk2']['points'] }

def calc_bands():
    return { 'pdb' : phonopy( 'phonondb' )['bands'],
             'rau' : shell()['2']['bands'], 'mp' : phonopy( 'mp' )['bands'],
             'sch' : shell()['schmunk2']['bands'] }

def point_deviations():
    # {key: {temperature: calc/measured-1 at the measured points}}, and
    # the points.
    pts = branches.measured_points()
    meas = np.array( [ p['f'] for p in pts ] )
    out = {}
    for k, f in calc_points().items():
        d = np.array( f ) / meas - 1
        out[k] = { t : d[ np.array( [ p['temperature'] == t for p in pts ] ) ]
                   for t in ( 80.0, 300.0 ) }
        out[k]['branch'] = {
            br : float( d[ np.array( [ p['temperature'] == 80.0 and
                                       p['branch'] == br for p in pts ] )
                         ].mean() )
            for br in ( 'TA', 'T1A', 'T2A', 'LA', 'TO', 'LO' ) }
    return out, pts

def rms( d ):
    return float( np.sqrt( np.mean( d**2 ) ) )

def cod_uiso( f ):
    # {element: (Uiso, err)} of a CIF file.
    res = {}
    for line in inp( f ).read_text().splitlines():
        w = line.split()
        if len( w ) > 6 and w[1] in elements and w[6] == 'Uani':
            res[w[1]] = value( w[5] )
    return res

def butt():
    # {element: (B, err)} (Aa^2) recommended by Butt et al. 1993 at 293K.
    r = rows( 'butt1993_table1_nacl.csv' )[0]
    return { 'Na' : ( float( r['B_plus'] ), float( r['err_plus'] ) ),
             'Cl' : ( float( r['B_minus'] ), float( r['err_minus'] ) ) }

def merisalo():
    # {element: B} (Aa^2) of Merisalo and Paakkari 1967 at 300K (X-ray
    # powder, corrected for thermal diffuse scattering).
    r = rows( 'merisalo1967_table2.csv' )[0]
    return { 'Na' : float( r['B_Na'] ), 'Cl' : float( r['B_Cl'] ) }

def measured_msd():
    # (label, T, {element: (msd, err or None)}).
    return (
        ( 'Butt et al. 1993, recommended', 293.0,
          { e : ( b * B2U, db * B2U ) for e, ( b, db ) in butt().items() } ),
        ( 'Mettler et al. 2023, single crystal X-ray', 295.0,
          cod_uiso( 'cod_7132177.cif' ) ),
        ( 'Merisalo and Paakkari 1967, powder X-ray', 300.0,
          { e : ( b * B2U, None ) for e, b in merisalo().items() } ) )

def morrison():
    # T (K), Cp (J/(K mol NaCl)) and sigma of Morrison and Patterson, Table
    # 2a of Archer 1992 (sigma nan for the points left out of his fit).
    r = rows( 'archer1992_table2a.csv' )
    return tuple( np.array( [ float( x[k].replace( '*', 'nan' ) ) for x in r ] )
                  for k in ( 'T_K', 'Cp_J_per_K_mol', 'sigma_J_per_K_mol' ) )

def archer():
    # T (K), Cp and S (J/(K mol NaCl)) of Table 4 of Archer 1992.
    r = rows( 'archer1992_table4.csv' )
    return tuple( np.array( [ float( x[k] ) for x in r ] ) for k in (
        'T_K', 'Cp_J_per_K_mol', 'S_J_per_K_mol' ) )

def lowndes():
    # {T: (omega_TO, omega_LO by the Lyddane-Sachs-Teller relation)} (cm^-1)
    # of Lowndes and Martin 1969.
    return { float( r['T_K'] ) : (
        float( r['omega_TO_invcm'] ), float( r['omega_TO_invcm'] )
        * np.sqrt( float( r['eps0'] ) / float( r['eps_inf'] ) ) )
             for r in rows( 'lowndes1969_nacl.csv' ) }

def results():
    # {key: entry of phonons.json or shellmodel.json} of the candidates.
    return { 'old' : phonopy( 'phonondb_nonac' ), 'pdb' : phonopy( 'phonondb' ),
             'rau' : shell()['2'], 'mp' : phonopy( 'mp' ),
             'sch' : shell()['schmunk2'] }

def schmunk_numbers():
    # Printed: the candidates against the frequencies at Gamma, X and L at
    # 300K of Schmunk and Winder 1970 (Table 1). Returns {key: (rms, mean)}.
    out = {}
    for k, r in results().items():
        p = produce.schmunk_points( r )
        d = np.array( [ c / m - 1 for _, _, c, m, _ in p ] )
        out[k] = ( rms( d ), float( d.mean() ) )
        print( f'{LABELS[k]}: against Schmunk and Winder (300K, {len( p )}'
               f' modes) rms {rms( d ):.1%}, mean {d.mean():+.1%}: '
               + ', '.join( f'{a} {b} {c:.2f}/{m:.2f}'
                            for a, b, c, m, _ in p ) )
    return out

def fugate( t ):
    # Elastic constants c11, c12, c44 (GPa, 1e11 dyn/cm^2 = 10 GPa) of Fugate
    # and Schuele at 77.3 or 4.2K (from C'L, C' and C44 of Table 2), and the
    # density (kg/m^3) of their Table 1.
    r = { x['quantity'] : x for x in rows( 'fugate1966_table2.csv' )
          if float( x['T_K'] ) == t and x['quantity'] == 'elastic_constant' }
    x = r['elastic_constant']
    cl, cp, c44 = ( 10 * float( x[k] ) for k in ( 'CL', 'Cprime', 'C44' ) )
    c11 = cl + cp - c44
    col = { 77.3 : 'T77', 4.2 : 'T4' }[t]
    rho = 1e3 * float( next( y[col] for y in rows( 'fugate1966_table1.csv' )
                             if y['quantity'] == 'density_g_per_cm3' ) )
    return ( c11, c11 - 2 * cp, c44 ), rho

def schmunk_elastic():
    # c11, c12, c44 (GPa) at room temperature fitted by Schmunk and Winder
    # (text, p. 136), and the density at 295K of Fugate and Schuele.
    r = { x['quantity'] : float( x['value'] )
          for x in rows( 'schmunk1970_text.csv' ) }
    rho = 1e3 * float( next( y['T295'] for y in rows( 'fugate1966_table1.csv' )
                             if y['quantity'] == 'density_g_per_cm3' ) )
    return tuple( 10 * r[k] for k in ( 'C11', 'C12', 'C44' ) ), rho

def velocities( c, rho ):
    # Sound velocities (km/s) of elastic constants c (GPa) in the order of
    # SOUND of the scripts ([100] L, T; [110] L, T [1-10], T [001]; [111]
    # L, T).
    c11, c12, c44 = ( 1e9 * x for x in c )
    v = [ c11, c44, ( c11 + c12 + 2 * c44 ) / 2, ( c11 - c12 ) / 2, c44,
          ( c11 + 2 * c12 + 4 * c44 ) / 3, ( c11 - c12 + c44 ) / 3 ]
    return np.sqrt( np.array( v ) / rho ) / 1e3

def debye_limit( c, rho ):
    # Debye temperature (K) of elastic constants c (GPa) and density rho
    # (kg/m^3) of NaCl, from the sound velocities in 20000 directions.
    m = sum( NC.atomDB( el ).averageMassAMU() for el in elements ) \
        * 1.66053906660e-27 / 2
    return compare.debye_from_sound( compare.christoffel(
        compare.elastic_cubic( *( 1e9 * x for x in c ) ), rho,
        compare.random_directions( 20000 ) ), rho / m )

def elastic_numbers():
    # Printed: sound velocities of the candidates against those of the
    # elastic constants of Fugate and Schuele (77.3 and 4.2K) and of
    # Schmunk and Winder (room temperature), the Debye temperatures of the
    # elastic constants, and the Born charges against the Szigeti charge of
    # Lowndes and Martin. Returns the numbers.
    meas = { '77.3K' : velocities( *fugate( 77.3 ) ),
             '4.2K' : velocities( *fugate( 4.2 ) ),
             'room temperature' : velocities( *schmunk_elastic() ) }
    for lbl, v in meas.items():
        print( f'sound velocities of the elastic constants at {lbl}: '
               + ' '.join( f'{x:.3f}' for x in v ) + ' km/s' )
    out = { 'theta' : { t : debye_limit( *fugate( t ) ) for t in
                        ( 4.2, 77.3 ) },
            'sound' : {} }
    out['theta']['room'] = debye_limit( *schmunk_elastic() )
    print( 'Debye temperature of the elastic constants: 4.2K'
           f' {out["theta"][4.2]:.1f}K, 77.3K {out["theta"][77.3]:.1f}K,'
           f' room temperature {out["theta"]["room"]:.1f}K; elastic'
           f' constants 4.2K {np.round( fugate( 4.2 )[0], 2 )}, 77.3K'
           f' {np.round( fugate( 77.3 )[0], 2 )} GPa' )
    cm = shell()['schmunk2']['elastic_GPa']
    tm = debye_limit( cm, schmunk_elastic()[1] )
    print( f'shell model II of Schmunk and Winder: elastic constants {cm}'
           f' GPa, Debye temperature {tm:.1f}K (density at 295K)' )
    for k, r in results().items():
        v = np.array( [ x[2] for x in r['sound'] ] )
        out['sound'][k] = { t : v / m - 1 for t, m in meas.items() }
        print( f'{LABELS[k]}: sound velocities ' + ' '.join(
            f'{x:.3f}' for x in v ) + ' km/s; against 77.3K ' + ' '.join(
                f'{100 * x:+.1f}%' for x in out['sound'][k]['77.3K'] )
            + '; against room temperature ' + ' '.join(
                f'{100 * x:+.1f}%' for x in out['sound'][k][
                    'room temperature'] ) )
    for r in rows( 'lowndes1969_nacl.csv' ):
        zb = float( r['szigeti'] ) * ( float( r['eps_inf'] ) + 2 ) / 3
        print( f'Lowndes and Martin at {r["T_K"]}K: Szigeti charge'
               f' {r["szigeti"]}, Born charge e*(eps_inf+2)/3 = {zb:.3f};'
               ' phonondb Born charge'
               f' {phonopy( "phonondb" )["born"]["Z"][0][0][0]}' )
    return out

def theta( t, cv ):
    # Apparent Debye temperature of the Cv (J/(K mol atoms)) at t, at low
    # temperatures (T^3 law).
    return t * ( 12 * np.pi**4 / 5 * R / cv )**( 1 / 3 )

def structures():
    s = review.structures( out( fn ), matutils.subdir( 'results' ) / fn,
                           'NCrystal 4.4.6 file (Cl at 0,0,1/2)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Na', 'Cl', 6 ), ) )
    review.plot_structures( s, 0, 'NaCl' )

def plot_vdos():
    curves = [ ( lbl, { el : compare.full_vdos( f, el ) for el in elements } )
               for lbl, f in dyn() ]
    review.plot_vdos( curves, produce.fractions, 0.036 )

def plot_heatcapacity():
    # Cv of the candidates from 2 to 40K against the Cp of Morrison and
    # Patterson, as apparent Debye temperatures and Cv/Cp-1. Printed: Cv/Cp-1
    # at some measured points and the Debye temperatures at 1K.
    plt = plots.plt()
    T, cp, sig = morrison()
    s = T <= 40
    T, cp, sig = T[s], cp[s] / 2, sig[s] / 2
    Tc = np.linspace( 1, 40, 157 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        cv = compare.cv_file( f, Tc )
        axs[0].plot( Tc, theta( Tc, cv ), label = lbl, **st )
        r = compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * r, **{ **st, 'marker' : 'o', 'ms' : 2 } )
        print( f'{lbl}: Cv/Cp(Morrison and Patterson)-1 ' + ', '.join(
            f'{t:g}K {x:+.1%}' for t, x in zip( T, r, strict = True )
            if np.min( np.abs( t - np.array( [ 3, 5, 10, 15, 20, 30, 40 ] ) )
                       ) < 0.4 ) + '; Debye temperature at 1K '
              f'{theta( 1.0, compare.cv_file( f, [ 1.0 ] )[0] ):.1f}K' )
    axs[0].errorbar( T, theta( T, cp ), theta( T, cp ) * sig / cp / 3,
                     fmt = 'ko', ms = 3, mfc = 'none',
                     label = compare.measured( 'Morrison and Patterson 1956 '
                                               '(Cp, Archer 1992)' ) )
    axs[0].set_ylabel( 'Apparent Debye temperature [K]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(measured) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 40 )
    plots.save( fig, 'heatcapacity.svg' )
    print( 'Morrison and Patterson: apparent Debye temperature ' + ', '.join(
        f'{t:g}K {x:.0f}K' for t, x in zip( T[:4], theta( T[:4], cp[:4] ),
                                            strict = True ) ) )

def plot_thermo():
    review.plot_thermo( dyn(), janaf_table, 2, 1000,
                        ( 100, 200, 298.15, 500, 1000 ) )
    T, cp, S = archer()
    for lbl, f in dyn():
        c = compare.cv_file( f, T ) / ( cp / 2 ) - 1
        s = compare.entropy_file( f, T ) / ( S / 2 ) - 1
        print( f'{lbl}: against Archer 1992 Table 4, Cv/Cp-1 and S/S-1 '
               + ', '.join( f'{t:g}K {x:+.1%} {y:+.1%}' for t, x, y
                            in zip( T, c, s, strict = True )
                            if t in ( 20, 40, 60, 100, 200, 298.15, 1000 ) ) )

def plot_msd():
    meas = [ ( compare.measured( lbl ), t, { e : u[0] for e, u in v.items() } )
             for lbl, t, v in measured_msd() ]
    review.plot_msd( dyn(), elements, meas, tmax = 1000 )
    for lbl, t, u in measured_msd():
        print( f'{lbl} ({t:g}K): ' + ', '.join(
            f'{e} {u[e][0]:.5f} ' + ' '.join(
                f'{v[e] / u[e][0] - 1:+.1%}' for v in (
                    review.msd_at( f, t ) for _, f in dyn() ) )
            for e in elements ) + ' (curves in the order of dyn())' )
    for lbl, f in dyn():
        print( f'{lbl}: msd at 0, 77, 293 and 295K ' + ', '.join(
            f'{t:g}K ' + '/'.join( f'{x:.5f}' for x in review.msd_at(
                f, max( t, 0.01 ) ).values() ) for t in ( 0, 77, 293, 295 ) ) )
    ts = cod_uiso( 'cod_2108652.cif' )
    print( 'COD 2108652 (Tsirelson and Stash 2020, given at 193K, a=5.6035):'
           f' Uiso Na {ts["Na"][0]}, Cl {ts["Cl"][0]}; temperature at which '
           'the proposed file gives these: ' + ', '.join(
               f'{e} {t_at( out( fn ), e, ts[e][0] ):.0f}K'
               for e in elements ) )

def t_at( f, el, u ):
    # Temperature (K) at which the data file f gives the msd u of el.
    T = np.linspace( 1, 400, 400 )
    m = np.array( [ review.msd_at( f, t )[el] for t in T ] )
    return float( np.interp( u, m, T ) )

def plot_xs():
    # Total cross sections of the NCrystal 4.4.6 file and the proposed one,
    # and, printed, their ratios and the Bragg cross section ratios near 1Aa.
    review.plot_xs( ( ( 'NCrystal 4.4.6 file', inp( fn ), '--' ),
                      ( 'proposed (shell model II)', out( fn ), '-' ) ),
                    ( 293.15, 77 ) )
    wl = np.array( [ 1.0, 3.0, 5.0, 8.0, 10.0 ] )
    for t in ( 293.15, 77 ):
        ref = compare.total_xs( NC.load( f'{inp( fn )};temp={t}K' ), wl )
        for lbl, f in dyn()[1:]:
            r = compare.total_xs( NC.load( f'{f};temp={t}K' ), wl ) / ref
            print( f'{lbl} / NCrystal 4.4.6 at {t:g}K, total: ' + ', '.join(
                f'{w:g}Aa {x - 1:+.1%}' for w, x in zip( wl, r,
                                                         strict = True ) ) )
            b = [ NC.load( f'{g};temp={t}K;comp=bragg' ).scatter.xsect(
                wl = np.linspace( 0.9, 1.1, 201 ) ).mean()
                  for g in ( f, inp( fn ) ) ]
            print( f'{lbl} / NCrystal 4.4.6 at {t:g}K, Bragg 0.9-1.1Aa: '
                   f'{b[0] / b[1] - 1:+.1%}' )
            ws = np.linspace( 1.0, 10.0, 901 )
            r = NC.load( f'{f};temp={t}K' ).scatter.xsect( wl = ws ) / \
                NC.load( f'{inp( fn )};temp={t}K' ).scatter.xsect( wl = ws ) - 1
            i, j = int( np.argmin( r ) ), int( np.argmax( r ) )
            print( f'{lbl} / NCrystal 4.4.6 at {t:g}K, scattering alone (no'
                   f' absorption), 1-10Aa: {r[i]:+.1%} at {ws[i]:.1f}Aa to'
                   f' {r[j]:+.1%} at {ws[j]:.1f}Aa' )

def koester():
    # Total cross section of NaCl (b per NaCl) of Koester et al. 1979 at
    # 1.26 and 5.19eV (EXFOR 21660012).
    e, xs, c = compare.exfor( '21660012' )
    return np.asarray( e ), np.asarray( xs ), np.asarray( c['DATA-ERR'] )

def plot_epithermal():
    # Printed only: the cross sections of NCrystal at the energies of
    # Koester et al., per NaCl and per element (free atoms).
    e, xs, err = koester()
    for lbl, f in dyn()[:2]:
        m = NC.load( f'{f};temp=293.15K' )
        nc = 2 * compare.total_xs( m, NC.ekin2wl( e ) )
        print( f'Koester NaCl / {lbl} - 1: ' + ', '.join(
            f'{x:g}eV {a:.2f}({b:.2f}) b, NCrystal {c:.3f} b, '
            f'{a / c - 1:+.1%}'
            for x, a, b, c in zip( e, xs, err, nc, strict = True ) ) )
    for el, s in ( ( 'Cl', '20759002' ), ( 'Na', '21660017' ) ):
        x, v, c = compare.exfor( s )
        x, v = np.asarray( x ), np.asarray( v )
        a = NC.atomDB( el )
        free = a.freeScatteringXS() + a.captureXS() * np.sqrt( 0.0253 / x )
        print( f'Koester {el} (EXFOR {s}) / NCrystal free atom (bound '
               'scattering length, capture as 1/v) - 1: ' + ', '.join(
                   f'{y:g}eV {w:.2f}({d:.2f}) b {w / f - 1:+.1%}' for y, w, d, f
                   in zip( x, v, c['DATA-ERR'], free, strict = True ) ) )

def plot_elements():
    # Cross sections of free Na and Cl atoms (NCrystal element data, as a
    # free gas at 293K) against EXFOR: Cl of Brugger et al. 1956 (chlorine)
    # and Koester et al. 1977, Na of sodium metal (Joki et al. 1955) and
    # Koester et al. 1979.
    plt = plots.plt()
    sets = { 'Cl' : ( ( '11317003', 'Brugger et al. 1956' ),
                      ( '20759002', 'Koester et al. 1977, from NaCl' ) ),
             'Na' : ( ( '11443002', 'Joki et al. 1955, Na metal' ),
                      ( '21660017', 'Koester et al. 1979, from NaCl' ) ) }
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    E = np.geomspace( 0.02, 70, 300 )
    for ax, ( el, ss ) in zip( axs, sets.items(), strict = True ):
        m = NC.load( f'freegas::{el}/1gcm3/{el}_is_{el}' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), 'C3', lw = 1.2,
                 label = f'NCrystal element data, free {el} atoms' )
        for ( s, lbl ), mk in zip( ss, 'os', strict = False ):
            x, y, _ = compare.exfor( s )
            x, y = np.asarray( x, float ), np.asarray( y, float )
            sel = ( x >= 0.02 ) & ( x <= 70 )
            ax.plot( x[sel], y[sel], mk, ms = 3, mfc = 'none', color = 'k',
                     label = compare.measured( f'EXFOR {s}, {lbl}' ) )
            xs = m.scatter.xsect( ekin = x ) + m.absorption.xsect( ekin = x )
            r = xs / y
            for lo, hi in ( ( 0.02, 0.1 ), ( 0.1, 1 ), ( 1, 10 ),
                            ( 10, 70 ) ):
                k = ( x >= lo ) & ( x < hi )
                if k.any():
                    print( f'{el}, EXFOR {s}: NCrystal/measured {lo:g} to'
                           f' {hi:g} eV: mean {r[k].mean():.3f}, from'
                           f' {r[k].min():.3f} to {r[k].max():.3f}'
                           f' ({k.sum()} points)' )
        ax.set_xscale( 'log' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    plots.save( fig, 'elements.svg' )

def plot_dispersion():
    # Branches of phonondb, the shell model 2 and the Materials Project
    # against the frequencies measured by Raunio et al. 1969 (80K, and the
    # zone boundary at 300K) and the TO frequency of Lowndes and Martin.
    plt = plots.plt()
    calc = calc_bands()
    lbl = { 'pdb' : PDB, 'rau' : RAU, 'mp' : MP, 'sch' : SCH }
    sts = dict( zip( lbl.values(), compare.styles( list( lbl.values() ) ),
                     strict = True ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.4 ), sharey = True,
                             layout = 'constrained',
                             gridspec_kw = { 'width_ratios' : [ 2, 2, 1 ] } )
    pts = branches.measured_points()
    lw = lowndes()
    for ax, dn in zip( axs, directions, strict = True ):
        for k, b in calc.items():
            st = sts[lbl[k]]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], f, color = st['color'],
                         lw = st['lw'], ls = st.get( 'ls', '-' ),
                         label = lbl[k] if i == 0 and dn == 'Gamma-X'
                         else None )
        for t, mk, mfc in ( ( 80.0, 'o', 'none' ), ( 300.0, 's', 'k' ) ):
            p = [ x for x in pts if x['temperature'] == t
                  and x['direction'] in ( dn, 'Gamma' )
                  and not ( x['direction'] == 'Gamma' and dn != 'Gamma-X' ) ]
            ax.errorbar( [ x['xi'] for x in p ], [ x['f'] for x in p ],
                         [ x['err'] for x in p ], fmt = mk, ms = 3.5,
                         mfc = mfc, color = 'k', label = compare.measured(
                             f'Raunio et al. 1969 (neutrons, {t:g}K)' )
                         if dn == 'Gamma-X' else None )
        if dn == 'Gamma-X':
            for ( t, ( to, lo ) ), mk in zip( lw.items(), '<>',
                                              strict = True ):
                ax.plot( [ 0.0, 0.0 ], [ to * INVCM, lo * INVCM ], mk,
                         ms = 5, color = 'C7', label = compare.measured(
                             f'Lowndes and Martin 1969, TO (infrared) and LO'
                             f' (LST), {t:g}K' ) )
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, directions[dn][1] )
        ax.set_xlabel( 'xi [2 pi/a]' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 8.5 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )
    dev, pts = point_deviations()
    for k, d in dev.items():
        print( f'{LABELS[k]}: calc/measured-1 at 80K (Tables I, II, III, '
               f'{len( d[80.0] )} points) rms {rms( d[80.0] ):.1%}, mean '
               f'{d[80.0].mean():+.1%}; at 300K (Table II, {len( d[300.0] )}'
               f' points) rms {rms( d[300.0] ):.1%}, mean '
               f'{d[300.0].mean():+.1%}; by branch at 80K ' + ', '.join(
                   f'{b} {x:+.1%}' for b, x in d['branch'].items() ) )
    w = [ i for i, p in enumerate( pts ) if p['direction'] == 'W' ]
    cp = calc_points()
    print( 'W (80K): measured ' + ', '.join(
        f'{pts[i]["branch"]} {pts[i]["f"]:.3f}' for i in w ) + '; ' + '; '.join(
            f'{k} ' + ', '.join( f'{cp[k][i]:.3f}' for i in w ) for k in cp ) )
    for key in ( 'phonondb', 'phonondb_nonac', 'mp' ):
        p = phonopy( key )
        print( f'{key}: a {p["a"]} Aa, Gamma {p["gamma"]}, sound {p["sound"]}' )
    for k, v in shell().items():
        b12 = v['parameters'].get( 'B12', v['parameters'].get( 'B' ) )
        print( f'shell model {k}: B12 {b12}, Gamma '
               f'{v["gamma"]}, elastic constants {v["elastic_GPa"]} GPa, '
               f'sound {v["sound"]}' )
    for t, ( to, lo ) in lw.items():
        print( f'Lowndes and Martin {t:g}K: TO {to:g} cm^-1 = '
               f'{to * INVCM:.3f} THz, LO (LST) {lo:.1f} cm^-1 = '
               f'{lo * INVCM:.3f} THz' )
    p = phonopy( 'phonondb' )['born']
    print( f'phonondb Born charges {p["Z"][0][0][0]}, eps_inf '
           f'{p["epsilon"][0][0]}' )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6 file', inp( fn ) ), *dyn() ],
                    elements )
    for key in ( 'phonondb', 'phonondb_nonac', 'mp' ):
        d = phonopy( key )
        print( f'{key}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
               f'frequencies, ' + ', '.join(
                   f'{e} msd at {d["temperature"]:g}K {v["msd"]:.5f} Aa^2 '
                   f'mean energy {1e3 * v["mean_energy"]:.2f} meV'
                   for e, v in d['elements'].items() ) )
    for k, v in shell().items():
        m = v['msd']
        i = m['temperatures'].index( 300 )
        print( f'shell model {k}: msd at 300K Na {m["Na"][i]:.5f}, Cl '
               f'{m["Cl"][i]:.5f} (mesh {v["mesh"]})' )
    d = json.loads( out( 'phonons.json' ).read_text() )['phonondb_2018']
    print( f'phonondb 2018 files: tags {d["phonopy_conf_tags"]}, a '
           f'{d["cell_a"]}, largest difference of the force constants to the'
           f' NIMS entry {d["max_abs_diff_force_constants"]:g} (largest '
           f'{d["max_abs_force_constant"]:.3f})' )

def shell_checks():
    # Printed: the standard errors of the shell models 1 to 3 of Raunio and
    # Rolandson against the 78 frequencies at 80K, as they define them
    # (p. 2099: divided by N - K, K = 9, 11, 9 parameters, 1e13 rad/s),
    # with the erratum and with Table I as printed, and the shell model II
    # of Schmunk and Winder with the second neighbour constants of the ions
    # exchanged (elastic constants, X and L).
    pts = [ p for p in branches.measured_points() if p['temperature'] == 80 ]
    meas = np.array( [ p['f'] for p in pts ] )
    def calc( p, h ):
        f, v = rocksalt.modes( p, shellmodel.q_cart( p['a'], h ) )
        return f[0], v[0]
    def se( p, k ):
        d = 2 * np.pi / 10 * ( np.array( branches.at_points(
            lambda h: calc( p, h ), pts ) ) - meas )
        return float( np.sqrt( np.sum( d**2 ) / ( len( d ) - k ) ) )
    with_erratum = shellmodel.models()
    erratum = dict( shellmodel.ERRATUM )
    shellmodel.ERRATUM.clear()
    printed = shellmodel.models()
    shellmodel.ERRATUM.update( erratum )
    for m, k in ( ( '1', 9 ), ( '2', 11 ), ( '3', 9 ) ):
        print( f'shell model {m} of Raunio and Rolandson: standard error'
               f' (N - K) {se( with_erratum[m], k ):.3f} with the erratum,'
               f' {se( printed[m], k ):.3f} as printed (1e13 rad/s,'
               f' {len( pts )} frequencies)' )
    p = shellmodel.schmunk()
    q = { **p, 'A1' : p['A2'], 'A2' : p['A1'], 'B1' : p['B2'],
          'B2' : p['B1'] }
    for lbl, x in ( ( 'as printed', p ), ( 'ions exchanged', q ) ):
        f = { n : np.round( calc( x, np.array( h ) * ( 1 - 1e-4 ) )[0], 2 )
              for n, h in ( ( 'X', ( 1, 0, 0 ) ), ( 'L', ( .5, .5, .5 ) ) ) }
        print( f'shell model II of Schmunk and Winder, {lbl}: elastic'
               f' constants {shellmodel.elastic( x )} GPa, X {f["X"]}, L'
               f' {f["L"]} THz' )

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title,
          'publication' : publication, 'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

BUTT = ref( [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation of'
            ' temperature factors of cubic compounds',
            'Acta Crystallographica A49 (1993) 171-174', 1993,
            '10.1107/S0108767392006974' )
METTLER = ref( [ 'M.Mettler', 'A.Dewandre', 'N.Tumanov', 'J.Wouters',
                 'J.Septavaux' ], 'Single crystal formation in core-shell'
               ' capsules', 'Chemical Communications 59 (2023)'
               ' 12739-12742', 2023,
               '10.1039/D3CC03727D' )
MERISALO = ref( [ 'M.Merisalo', 'T.Paakkari' ], 'Structure factors and'
                ' Debye-Waller factors of sodium chloride at 300 K, 202 K'
                ' and 78 K', 'Acta Crystallographica 23 (1967) 1107-1109',
                1967, '10.1107/S0365110X67004384' )
ARCHER = ref( [ 'D.G.Archer' ], 'Thermodynamic properties of the NaCl+H2O'
              ' system. I. Thermodynamic properties of NaCl(cr)', 'Journal'
              ' of Physical and Chemical Reference Data 21 (1992) 1-21',
              1992, '10.1063/1.555913' )
RAUNIO69 = ref( [ 'G.Raunio', 'L.Almqvist', 'R.Stedman' ], 'Phonon'
                ' dispersion relations in NaCl', 'Physical Review 178 (1969)'
                ' 1496-1501', 1969, '10.1103/PhysRev.178.1496' )
RAUNIO70 = ref( [ 'G.Raunio', 'S.Rolandson' ], 'Lattice dynamics of NaCl,'
                ' KCl, RbCl, and RbF', 'Physical Review B 2 (1970)'
                ' 2098-2103, erratum Physical Review B 6 (1972) 2511', 1970,
                '10.1103/PhysRevB.2.2098' )
LOWNDES = ref( [ 'R.P.Lowndes', 'D.H.Martin' ], 'Dielectric dispersion and'
               ' the structures of ionic lattices', 'Proceedings of the'
               ' Royal Society of London A 308 (1969) 473-496', 1969,
               '10.1098/rspa.1969.0021' )
MPREF = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
TOGO = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
            ' phonopy and phono3py', 'Journal of the Physical Society of'
            ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )

def export_heat_capacity():
    T, cp, sig = morrison()
    f = np.isfinite( sig )
    compare.export_literature(
        'archer1992_morrison_nacl', ARCHER, 'Heat capacity Cp of NaCl'
        ' measured by Morrison and Patterson (Transactions of the Faraday'
        ' Society 52 (1956) 764, adiabatic calorimetry) from'
        f' {T.min():g} to {T.max():g} K, per mol of NaCl, as tabulated in'
        ' Table 2a of the publication (all points of that block, in printed'
        ' order), with the standard errors assumed there. The second series'
        f' holds the {( ~f ).sum()} points from {T[~f].min():g} K, which the'
        ' publication left out of its fit (no standard error given).',
        'heat_capacity', [ { 'temperatures_K' : T[f].tolist(),
                             'cp_J_per_K_mol' : cp[f].tolist(),
                             'cp_err_J_per_K_mol' : sig[f].tolist() },
                           { 'temperatures_K' : T[~f].tolist(),
                             'cp_J_per_K_mol' : cp[~f].tolist() } ] )
    T, cp, S = archer()
    for ident, q, k, v, what in (
            ( 'archer1992_nacl', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'archer1992_nacl_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, ARCHER, f'{what} of crystalline NaCl per mol of NaCl from'
            f' {T.min():g} K to the melting point ({T.max():g} K), Table 4 of'
            ' the publication: values of a spline fitted to the measured heat'
            ' capacities and enthalpy increments of many studies, so shown as'
            ' calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def export_msd():
    u = cod_uiso( 'cod_7132177.cif' )
    b, m = butt(), merisalo()
    for el in elements:
        e = el.lower()
        compare.export_literature(
            f'butt1993_nacl_{e}', BUTT,
            f'Debye-Waller factor B of {el} in NaCl at room temperature'
            ' (293 K) recommended in Table 1 of the publication: the mean of'
            ' ten measurements (X-ray and neutron diffraction) weighted by'
            ' their uncertainties.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b[el][0] ],
                'b_err_AA2' : [ b[el][1] ] } ] )
        compare.export_literature(
            f'mettler2023_nacl_{e}', METTLER,
            f'Mean squared displacement Uiso of {el} in NaCl at 295 K from a'
            ' refinement of X-ray diffraction data (Mo Ka, extinction'
            ' refined, R = 0.010) on a single crystal grown in a capsule, as'
            ' given in its CIF file (COD 7132177).', 'msd',
            [ { 'temperatures_K' : [ 295.0 ], 'msd_AA2' : [ u[el][0] ],
                'msd_err_AA2' : [ u[el][1] ] } ] )
        compare.export_literature(
            f'merisalo1967_nacl_{e}', MERISALO,
            f'Debye-Waller factor B of {el} in NaCl at 300 K from X-ray'
            ' powder intensities, corrected for thermal diffuse scattering'
            ' (Table 2 of the publication, no uncertainty given there; its'
            ' Fig. 1 gives about 0.05 to 0.1 Aa^2 from the scale factor).',
            'debye_waller_b',
            [ { 'temperatures_K' : [ 300.0 ], 'b_AA2' : [ m[el] ] } ] )

def export_dispersion():
    # Frequencies measured (Raunio et al. 1969 at 80 and 300K, Lowndes and
    # Martin at Gamma), and the branches of phonondb, the shell model 2 and
    # the Materials Project.
    pts = branches.measured_points()
    series = []
    for t in ( 80.0, 300.0 ):
        for dn in ( 'Gamma', *directions ):
            for br in ( 'LA', 'TA', 'T1A', 'T2A', 'LO', 'TO', 'T1O', 'T2O' ):
                p = sorted( ( x for x in pts if x['temperature'] == t
                              and x['direction'] == dn
                              and x['branch'] == br ),
                            key = lambda x: x['xi'] )
                if p:
                    series.append( {
                        'temperature_K' : t, 'direction' : dn,
                        'branch' : br, 'xi' : [ x['xi'] for x in p ],
                        'frequency_THz' : [ x['f'] for x in p ],
                        'frequency_err_THz' : [ x['err'] for x in p ],
                        **( { 'method' : 'neutron' } if dn == 'Gamma'
                            else {} ) } )
    compare.export_literature(
        'raunio1969_nacl', RAUNIO69,
        'Phonon frequencies of NaCl measured by inelastic neutron scattering'
        ' on a single crystal (60 x 40 x 7 mm) with the triple-axis'
        ' spectrometer at Studsvik: at 80 K along (xi,0,0), (xi,xi,0) and'
        ' (xi,xi,xi) in units of 2 pi/a (Table I of the publication, relative'
        ' error about 0.5%, taken as 1% above 4e13 rad/s), at the zone centre'
        ' at 80 K, and at the zone boundary at 300 K (Table II), converted'
        ' from 1e13 rad/s to THz. One series per temperature, direction and'
        ' branch, named by the polarisation as published: along (xi,xi,0) T1'
        ' is polarised along [001] and T2 along [1-10].', 'dispersion',
        series )
    compare.export_literature(
        'lowndes1969_nacl', LOWNDES,
        'Frequency of the transverse optical mode of NaCl at the zone centre'
        ' from the transmission minimum of thin films (infrared, Table 3 of'
        ' the publication, uncertainty about 0.5%), at 2 K and 290 K.',
        'dispersion', [ {
            'temperature_K' : t, 'direction' : 'Gamma', 'branch' : 'TO',
            'xi' : [ 0.0 ], 'wavenumber_invcm' : [ to ],
            'wavenumber_err_invcm' : [ round( 0.005 * to, 1 ) ],
            'method' : 'IR' } for t, ( to, _ ) in lowndes().items() ] )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell,'
              ' xi in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors. At xi = 0 the limit along the direction.' )
    def bands_series( bands ):
        return [ { 'direction' : dn, 'xi' : b['xi'],
                   'frequency_THz' : [ x + 0.0 for x in f ] }
                 for dn, b in bands.items() for f in b['branches'] ]
    a = phonopy( 'phonondb' )['a']
    compare.export_literature(
        'togo_phonondb_mp22862_nacl', TOGO,
        'Phonon branches of NaCl calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic'
        ' term from Born charges), entry mp-22862,'
        f' https://mdr.nims.go.jp/datasets/{phonondb_uuid}, at its relaxed'
        f' cell (a = {a:.5f} Aa), the same calculation as the phonon spectra'
        f' of {produce.fn_pdb}' + along, 'dispersion',
        bands_series( phonopy( 'phonondb' )['bands'] ), calculated = True,
        terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{phonondb_uuid}' )
    compare.export_literature(
        'raunio1970_nacl_model2', RAUNIO70,
        'Phonon branches of NaCl calculated in ncrystal-dataprep'
        ' (materials/NaCl_sg225_SodiumChloride, scripts/shellmodel.py) from'
        ' the parameters of the shell model 2 of Table I of the publication'
        ' (with the erratum of 1972, which exchanges A11 with A22 and B11'
        ' with B22), fitted by the authors to the frequencies measured at'
        f' 80 K, at a = {shell()["2"]["parameters"]["a"]:.2f} Aa (r0 of the'
        ' table), the calculation behind the phonon spectra of'
        f' {fn_raunio}' + along, 'dispersion',
        bands_series( shell()['2']['bands'] ), calculated = True )
    sch = ref( [ 'R.E.Schmunk', 'D.R.Winder' ], 'Lattice dynamics of sodium'
               ' chloride at room temperature', 'Journal of Physics and'
               ' Chemistry of Solids 31 (1970) 131-141', 1970,
               '10.1016/0022-3697(70)90294-5' )
    pos = { 'Gamma' : ( 'Gamma', 0.0 ), 'X' : ( 'Gamma-X', 1.0 ),
            'L' : ( 'Gamma-L', 0.5 ) }
    compare.export_literature(
        'schmunk1970_nacl', sch,
        'Phonon frequencies of NaCl at the zone centre and at X and L'
        ' measured by inelastic neutron scattering on a single crystal at'
        ' 300 K, with their errors (Table 1 of the publication), X at xi = 1'
        ' along (xi,0,0) and L at xi = 0.5 along (xi,xi,xi) in units of 2'
        ' pi/a.', 'dispersion', [ {
            'temperature_K' : 300.0, 'direction' : pos[r['point']][0],
            'branch' : r['mode'], 'xi' : [ pos[r['point']][1] ],
            'frequency_THz' : [ float( r['nu_300K'] ) ],
            'frequency_err_THz' : [ float( r['err_300K'] ) ],
            **( { 'method' : 'neutron' } if r['point'] == 'Gamma' else {} ) }
            for r in rows( 'schmunk1970_table1.csv' ) if r['nu_300K'] ] )
    compare.export_literature(
        'schmunk1970_nacl_model2', sch,
        'Phonon branches of NaCl calculated in ncrystal-dataprep'
        ' (materials/NaCl_sg225_SodiumChloride, scripts/shellmodel.py) from'
        ' the parameters of the shell model II of Table 2 of the publication,'
        ' fitted by the authors to the dispersion measured at 300 K, at the'
        ' lattice constant at 295 K of Fugate and Schuele 1966 (a ='
        f' {shell()["schmunk2"]["parameters"]["a"]:.4f} Aa), the calculation'
        f' behind the phonon spectra of {fn}' + along,
        'dispersion', bands_series( shell()['schmunk2']['bands'] ),
        calculated = True )
    names = ( ( 'Gamma-X', 'LA' ), ( 'Gamma-X', 'TA' ),
              ( 'Gamma-K-X', 'LA' ), ( 'Gamma-K-X', 'T2A' ),
              ( 'Gamma-K-X', 'T1A' ), ( 'Gamma-L', 'LA' ),
              ( 'Gamma-L', 'TA' ) )
    compare.export_literature(
        'fugate1966_nacl', ref( [ 'R.Q.Fugate', 'D.E.Schuele' ], 'The'
                                ' elastic constants of NaCl at 77.3 K and'
                                ' 4.2 K', 'Journal of Physics and Chemistry'
                                ' of Solids 27 (1966) 493-498', 1966,
                                '10.1016/0022-3697(66)90191-0' ),
        'Sound velocities of NaCl at 77.3 K, calculated from the'
        ' adiabatic elastic constants of Table 2 of the publication'
        ' (ultrasound, (C11+C12+2C44)/2, (C11-C12)/2 and C44 measured along'
        ' [110], absolute uncertainty no more than 0.5%) and the density at'
        ' 77.3 K of its Table 1. Along (xi,xi,0) T1 is polarised along [001]'
        ' and T2 along [1-10].', 'sound_velocity', [
            { 'direction' : d, 'branch' : b,
              'velocity_m_per_s' : round( 1e3 * float( v ) ),
              'method' : 'elastic constants' }
            for ( d, b ), v in zip( names, velocities( *fugate( 77.3 ) ),
                                    strict = True ) ] )
    a = phonopy( 'mp' )['a']
    compare.export_literature(
        'materialsproject_mp22862_nacl', MPREF,
        'Phonon branches of NaCl calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        ' term from its Born charges), entry mp-22862,'
        ' https://www.materialsproject.org/materials/mp-22862, at'
        f' its relaxed cell (a = {a:.5f} Aa), the same calculation as the'
        f' phonon spectra of {fn_mp}' + along, 'dispersion',
        bands_series( phonopy( 'mp' )['bands'] ), calculated = True,
        terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )

def pct( x, digits = 0 ):
    t = f'{100 * x + 0.0:+.{digits}f}%'
    return t[1:] if float( t[1:-1] ) == 0 else t

def numbers():
    # Numbers of the summary and of the comments of the validation plots,
    # for the candidates of files().
    f = files()
    T, cp, sig = morrison()
    cp, sig = cp / 2, sig / 2
    T4, cp4, S4 = archer()
    def at4( k, t ):
        i = int( np.argmin( np.abs( T4 - t ) ) )
        return ( compare.cv_file( f[k], [ T4[i] ] )[0] / ( cp4[i] / 2 ) - 1,
                 compare.entropy_file( f[k], [ T4[i] ] )[0] / ( S4[i] / 2 )
                 - 1 )
    # Relative change of the phonon energies implied by the entropy.
    def soft( k, t ):
        i = int( np.argmin( np.abs( T4 - t ) ) )
        return float( compare.softening_file( f[k], [ T4[i] ],
                                              [ S4[i] / 2 ] )[0] )
    dev, _ = point_deviations()
    mm = { lbl.split( ',' )[0] : ( t, v ) for lbl, t, v in measured_msd() }
    return {
        'T' : T,
        'cv' : { k : compare.cv_file( v, T ) / cp - 1 for k, v in f.items() },
        # (Cv - Cp)/sigma at the points of Morrison and Patterson.
        'z' : { k : ( compare.cv_file( v, T ) - cp ) / sig
                for k, v in f.items() },
        'theta' : { k : theta( 1.0, compare.cv_file( v, [ 1.0 ] )[0] )
                    for k, v in f.items() },
        'theta_meas' : float( theta( T[0], cp[0] ) ),
        'archer' : { k : { t : at4( k, t ) for t in
                           ( 20, 40, 100, 200, 298.15, 1000 ) } for k in f },
        'soft' : { k : { t : soft( k, t ) for t in ( 100, 298.15, 1000 ) }
                   for k in f },
        'meas' : mm,
        'msd' : { k : { t : review.msd_at( v, t ) for t in
                        ( 293.0, 295.0, 300.0 ) } for k, v in f.items() },
        'rms80' : { k : rms( d[80.0] ) for k, d in dev.items() },
        'rms300' : { k : rms( d[300.0] ) for k, d in dev.items() },
        'mean300' : { k : float( d[300.0].mean() ) for k, d in dev.items() },
        'branch' : { k : d['branch'] for k, d in dev.items() },
        'd2' : { k : max( b['max_second_difference'] for b in v.values() )
                 for k, v in calc_bands().items() } }

def excess( n, k, tmin = 8, tmax = 40 ):
    # Smallest and largest Cv/Cp-1 and (Cv-Cp)/sigma of candidate k against
    # Morrison and Patterson from tmin to tmax K: ((d, z) min, (d, z) max).
    s = ( n['T'] >= tmin ) & ( n['T'] <= tmax )
    d, z = n['cv'][k][s], n['z'][k][s]
    return ( float( d.min() ), float( z.min() ) ), ( float( d.max() ),
                                                     float( z.max() ) )

def write_summary( n ):
    # results/summary.md, the summary of the page of the data file (the
    # proposed file, the shell model II of Schmunk and Winder).
    cv, msd, mm = n['cv'], n['msd'], n['meas']
    def rng( k, tmax = 20 ):
        s = n['T'] <= tmax
        return f'{pct( cv[k][s].min() )} to {pct( cv[k][s].max() )}'
    def db( k, el ):
        t, v = mm['Butt et al. 1993']
        return pct( msd[k][t][el] / v[el][0] - 1 )
    lo, hi = excess( n, 'sch' )
    pars = ( 'Sodium chloride (halite, rock salt structure), stable up to the'
             ' melting point at 1073.8K. The lattice parameter is a=5.6401Aa'
             ' at 25C (Walker et al. 2004). The VDOS curves were calculated'
             ' from the shell model II of Schmunk and Winder (1970), fitted'
             ' to the phonons measured by neutron scattering at 300K.',
             'At 293K their mean squared displacements are'
             f' {db( "sch", "Na" )} (Na) and {db( "sch", "Cl" )} (Cl) from'
             ' the values recommended by Butt et al. (1993), and their'
             ' entropy at 298.15K is'
             f' {pct( n["archer"]["sch"][298.15][1], 1 )} from the evaluation'
             ' of Archer (1992). Their heat capacity matches'
             ' the measured one below 6K, but from 8 to 40K it is'
             f' {pct( lo[0] )} to {pct( hi[0] )} above it'
             f' ({lo[1]:.0f} to {hi[1]:.0f} standard errors), more than a'
             ' harmonic heat capacity may be. The PBEsol phonons of phonondb'
             f' (mp-22862) give {rng( "pdb" )} below 20K, and'
             f' {db( "pdb", "Na" )} and {db( "pdb", "Cl" )} in the'
             ' displacements. The shell model of Raunio and Rolandson'
             f' (1970), fitted at 80K, gives {rng( "rau" )} below 20K, but'
             f' displacements {db( "rau", "Na" )} and {db( "rau", "Cl" )}.'
             ' No curves match both ends.' )
    txt = '\n\n'.join( textwrap.fill( x, 75 ) for x in pars ) + '\n'
    f = matutils.subdir( 'results' ) / 'summary.md'
    f.write_text( txt )
    print( f'Wrote {f} ({len( txt )} characters)' )

def validation():
    # The validation page, for the proposed file (shell model II of Schmunk
    # and Winder, key 'sch') as the data file; 'pdb', 'rau' and 'mp' are
    # extra data files.
    n = numbers()
    tm, cv = n['T'], n['cv']
    def at( k, t ):
        return pct( cv[k][int( np.argmin( np.abs( tm - t ) ) )] )
    def rng( k, tmax = 20 ):
        s = tm <= tmax
        return f'{pct( cv[k][s].min() )} to {pct( cv[k][s].max() )}'
    ar, so, msd, mm = n['archer'], n['soft'], n['msd'], n['meas']
    r80, m300 = n['rms80'], n['mean300']
    br = n['branch']
    def m( k, el, t ):
        return f'{msd[k][t][el]:.4f}'
    def dm( k, el, src ):
        t, v = mm[src]
        return pct( msd[k][t][el] / v[el][0] - 1 )
    def msd_comment( el ):
        bt = butt()[el]
        mu = mm['Mettler et al. 2023'][1][el]
        return f'''\
Debye-Waller factor recommended by Butt et al. 1993 at 293 K (B = \
{bt[0]:.2f}({100 * bt[1]:.0f}) Aa^2, the weighted mean of ten X-ray and \
neutron measurements), X-ray diffraction on a single crystal at 295 K \
(Mettler et al. 2023: Uiso {mu[0]:.4f}({1e4 * mu[1]:.0f}) Aa^2) and on a \
powder at 300 K corrected for thermal diffuse scattering (Merisalo and \
Paakkari 1967: B = {merisalo()[el]:.2f} Aa^2). At 293 K {fn} gives \
{m( 'sch', el, 293.0 )} Aa^2, {dm( 'sch', el, 'Butt et al. 1993' )} from \
the recommended value, {dm( 'sch', el, 'Mettler et al. 2023' )} from the \
single crystal and {dm( 'sch', el, 'Merisalo and Paakkari 1967' )} from \
the powder. phonondb gives {m( 'pdb', el, 293.0 )} Aa^2 \
({dm( 'pdb', el, 'Butt et al. 1993' )}, \
{dm( 'pdb', el, 'Mettler et al. 2023' )} and \
{dm( 'pdb', el, 'Merisalo and Paakkari 1967' )}), the shell model of \
Raunio and Rolandson \
{m( 'rau', el, 293.0 )} Aa^2 ({dm( 'rau', el, 'Butt et al. 1993' )}, \
{dm( 'rau', el, 'Mettler et al. 2023' )} and \
{dm( 'rau', el, 'Merisalo and Paakkari 1967' )}), the Materials Project \
{m( 'mp', el, 293.0 )} Aa^2 ({dm( 'mp', el, 'Butt et al. 1993' )}, \
{dm( 'mp', el, 'Mettler et al. 2023' )} and \
{dm( 'mp', el, 'Merisalo and Paakkari 1967' )}).'''
    a_pdb = phonopy( 'phonondb' )['a']
    a_mp = phonopy( 'mp' )['a']
    a_sch = shell()['schmunk2']['parameters']['a']
    sw = schmunk_numbers()
    el = elastic_numbers()
    lo, hi = excess( n, 'sch' )
    return f'''\
# Validation of {fn} against the heat
# capacity measured from 3 K, the heat capacity and entropy evaluated by
# Archer 1992, the displacements of Na and Cl from diffraction, the measured
# phonon dispersion and the epithermal total cross section.

[[datafile]]
file = "{fn_raunio}"
label = "shell model, Raunio and Rolandson 1970"
reason = "VDOS from the shell model 2 of Raunio and Rolandson 1970, fitted \
to the phonon frequencies measured at 80 K, which it gives with an rms \
deviation of {100 * r80['rau']:.1f}% ({fn}: {100 * r80['sch']:.1f}%). Its \
heat capacity is {rng( 'rau' )} from that measured from 3 to 20 K ({fn}: \
{rng( 'sch' )}) and its entropy {pct( ar['rau'][100][1], 1 )} and \
{pct( ar['rau'][298.15][1], 1 )} from Archer 1992 at 100 and 298.15 K \
({fn}: {pct( ar['sch'][100][1], 1 )} and \
{pct( ar['sch'][298.15][1], 1 )}), but its mean squared displacements at \
293 K are {dm( 'rau', 'Na', 'Butt et al. 1993' )} (Na) and \
{dm( 'rau', 'Cl', 'Butt et al. 1993' )} (Cl) from the values recommended by \
Butt et al. 1993 ({fn}: {dm( 'sch', 'Na', 'Butt et al. 1993' )} and \
{dm( 'sch', 'Cl', 'Butt et al. 1993' )}): the phonons soften as the \
temperature rises, and the zone boundary frequencies measured at 300 K are \
on average {pct( m300['rau'], 1 )} from those of the model."
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project (pheasy)"
reason = "VDOS from the force constants of the Materials Project \
(mp-22862, pheasy, with Born charges), at its relaxed cell (a = \
{a_mp:.4f} Aa). It gives the phonon frequencies measured at 80 K with an \
rms deviation of {100 * r80['mp']:.1f}% (longitudinal optical modes \
{pct( br['mp']['LO'], 1 )} on average), its heat capacity is \
{rng( 'mp' )} from that measured from 3 to 20 K, its entropy \
{pct( ar['mp'][100][1], 1 )} and {pct( ar['mp'][298.15][1], 1 )} from \
Archer 1992 at 100 and 298.15 K, and its mean squared displacements at \
293 K are {dm( 'mp', 'Na', 'Butt et al. 1993' )} (Na) and \
{dm( 'mp', 'Cl', 'Butt et al. 1993' )} (Cl) from the values recommended by \
Butt et al. 1993."
extra = true

[[datafile]]
file = "{produce.fn_pdb}"
label = "phonondb mp-22862 (PBEsol, LO-TO splitting)"
reason = "VDOS from the PBEsol force constants of phonondb (mp-22862, A. \
Togo) with its Born charges, at its relaxed cell (a = {a_pdb:.4f} Aa). \
It gives the frequencies measured at Gamma, X and L at 300 K by Schmunk \
and Winder with an rms deviation of {100 * sw['pdb'][0]:.1f}% ({fn}, \
fitted to them: {100 * sw['sch'][0]:.1f}%) and those at 80 K with \
{100 * r80['pdb']:.1f}% ({fn}: {100 * r80['sch']:.1f}%), with transverse \
acoustic modes {pct( br['pdb']['TA'], 1 )} on average, so its heat \
capacity is {rng( 'pdb' )} from that measured from 3 to 20 K ({fn}: \
{rng( 'sch' )}). Its entropy is {pct( ar['pdb'][298.15][1], 1 )} from \
Archer 1992 at 298.15 K ({fn}: {pct( ar['sch'][298.15][1], 1 )}) and its \
mean squared displacements at 293 K are \
{dm( 'pdb', 'Na', 'Butt et al. 1993' )} (Na) and \
{dm( 'pdb', 'Cl', 'Butt et al. 1993' )} (Cl) from the values recommended by \
Butt et al. 1993 ({fn}: {dm( 'sch', 'Na', 'Butt et al. 1993' )} and \
{dm( 'sch', 'Cl', 'Butt et al. 1993' )})."
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity below 40 K"
cfg = [""]
comment = "Morrison and Patterson 1956 (adiabatic calorimetry), as \
tabulated by Archer 1992 with the uncertainties assumed there. Their lowest \
point, at 2.95 K, implies a Debye temperature of \
{n['theta_meas']:.0f} K, and the elastic constants measured at 4.2 K by \
Fugate and Schuele 1966 give {el['theta'][4.2]:.0f} K. The curves of {fn} \
give {n['theta']['sch']:.0f} K at 0 K: their heat capacity is \
{at( 'sch', 3 )} from the measured one at 3 K, {at( 'sch', 10 )} at 10 K \
and {at( 'sch', 30 )} at 30 K. From 8 to 40 K it is {pct( lo[0] )} to \
{pct( hi[0] )} above Cp, {lo[1]:.0f} to {hi[1]:.0f} times its uncertainty, \
more than a harmonic Cv may be: fitted to the phonons at 300 K, the curves \
are too soft at intermediate frequencies at low temperatures. phonondb gives \
{at( 'pdb', 3 )}, {at( 'pdb', 10 )} and {at( 'pdb', 30 )} \
({n['theta']['pdb']:.0f} K at 0 K), as its transverse acoustic phonons are \
{pct( -br['pdb']['TA'] )[1:]} below the frequencies measured at 80 K. The \
shell model of Raunio and Rolandson, fitted to those frequencies, gives \
{at( 'rau', 3 )}, {at( 'rau', 10 )} and {at( 'rau', 30 )}, the Materials \
Project {at( 'mp', 3 )}, {at( 'mp', 10 )} and {at( 'mp', 30 )}."
xmin = 2
xmax = 40

[[plot.data]]
literature = "archer1992_morrison_nacl"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Morrison and Patterson 1956 (measured, to {tm.max():.0f} K) and \
the evaluation of Archer 1992 (a fit to many measurements). The harmonic \
Cv of {fn} is {pct( ar['sch'][40][0], 1 )}, \
{pct( ar['sch'][100][0], 1 )} and {pct( ar['sch'][298.15][0], 1 )} from \
the Cp of Archer 1992 at 40, 100 and 298.15 K, that of phonondb \
{pct( ar['pdb'][40][0], 1 )}, {pct( ar['pdb'][100][0], 1 )} and \
{pct( ar['pdb'][298.15][0], 1 )}, that of the shell model of Raunio and \
Rolandson \
{pct( ar['rau'][40][0], 1 )}, {pct( ar['rau'][100][0], 1 )} and \
{pct( ar['rau'][298.15][0], 1 )}. Near room temperature Cp exceeds the \
harmonic Cv by thermal expansion and anharmonicity, so the plot ends at \
300 K."
xmin = 2
xmax = 300

[[plot.data]]
literature = "archer1992_morrison_nacl"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "archer1992_nacl"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Evaluation of Archer 1992 (melting point 1073.8 K). The entropy \
implies phonon energies which differ from those of {fn} by \
{pct( so['sch'][100], 1 )}, {pct( so['sch'][298.15], 1 )} and \
{pct( so['sch'][1000], 1 )} at 100, 298.15 and 1000 K, from those of \
phonondb by {pct( so['pdb'][100], 1 )}, {pct( so['pdb'][298.15], 1 )} and \
{pct( so['pdb'][1000], 1 )}, from those of the shell model of Raunio and \
Rolandson by {pct( so['rau'][100], 1 )}, {pct( so['rau'][298.15], 1 )} \
and {pct( so['rau'][1000], 1 )}, positive where the entropy is lower than \
that of the curves. At high temperatures the phonons soften with thermal \
expansion."
xmin = 5
xmax = 1000

[[plot.data]]
literature = "archer1992_nacl_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Na"
cfg = [""]
comment = "{msd_comment( 'Na' )}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "butt1993_nacl_na"
element = "Na"
note = "recommended"

[[plot.data]]
literature = "mettler2023_nacl_na"
element = "Na"
note = "single crystal"

[[plot.data]]
literature = "merisalo1967_nacl_na"
element = "Na"
note = "powder"

[[plot]]
kind = "msd"
title = "displacements of Cl"
cfg = [""]
comment = "{msd_comment( 'Cl' )}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "butt1993_nacl_cl"
element = "Cl"
note = "recommended"

[[plot.data]]
literature = "mettler2023_nacl_cl"
element = "Cl"
note = "single crystal"

[[plot.data]]
literature = "merisalo1967_nacl_cl"
element = "Cl"
note = "powder"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of NaCl was found in tables."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = "Phonon frequencies of NaCl from inelastic neutron scattering on a \
single crystal at 80 K and, at the zone boundary, at 300 K (Raunio et al. \
1969), at Gamma, X and L at 300 K (Schmunk and Winder 1970), and of the \
transverse optical mode from infrared transmission at 2 and 290 K \
(Lowndes and Martin 1969), against the branches of the shell model II of \
Schmunk and Winder from which the curves of {fn} were calculated (fitted \
to their frequencies at 300 K, at a = {a_sch:.4f} Aa), of phonondb (at its \
relaxed cell, a = {a_pdb:.4f} Aa) and of the shell model 2 of Raunio and \
Rolandson 1970, fitted to the frequencies at 80 K. Against the 9 \
frequencies of Schmunk and Winder at 300 K the rms deviations are \
{100 * sw['sch'][0]:.1f}% (shell model II), {100 * sw['pdb'][0]:.1f}% \
(phonondb) and {100 * sw['rau'][0]:.1f}% (shell model 2), against the 78 \
of Raunio et al. at 80 K {100 * r80['sch']:.1f}%, {100 * r80['pdb']:.1f}% \
and {100 * r80['rau']:.1f}% (fitted). From 80 to 300 K the measured zone \
boundary frequencies change by {soft_range()}. On request: the branches of \
the Materials Project ({fn_mp}, {100 * r80['mp']:.1f}% at 80 K) and the \
sound velocities of the elastic constants measured at 77.3 K by Fugate and \
Schuele 1966."

[[plot.data]]
literature = "raunio1969_nacl"

[[plot.data]]
literature = "lowndes1969_nacl"

[[plot.data]]
literature = "schmunk1970_nacl"

[[plot.data]]
literature = "fugate1966_nacl"
extra = true

[[plot.data]]
literature = "togo_phonondb_mp22862_nacl"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings \
by eigenvector overlap (phonopy): the largest second difference along a \
branch is {n['d2']['pdb']:.3f} THz, and the curves were checked by eye."
vdos_of_datafile = "{produce.fn_pdb}"

[[plot.data]]
literature = "raunio1970_nacl_model2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings \
by eigenvector overlap: the largest second difference along a branch is \
{n['d2']['rau']:.3f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_raunio}"

[[plot.data]]
literature = "materialsproject_mp22862_nacl"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings \
by eigenvector overlap (phonopy): the largest second difference along a \
branch is {n['d2']['mp']:.3f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_mp}"
extra = true

[[plot.data]]
literature = "schmunk1970_nacl_model2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings \
by eigenvector overlap: the largest second difference along a branch is \
{n['d2']['sch']:.3f} THz, and the curves were checked by eye."
vdos_of_cfg = ""

[[plot]]
kind = "total_xs"
title = "epithermal total cross section"
cfg = [""]
comment = "{koester_comment()}"
xmin = 1e-3

[[plot.data]]
exfor = "21660012"
divide_by = 2
note = "NaCl powder"
'''

def soft_range():
    # Range of the relative changes of the zone boundary frequencies of
    # Table II of Raunio et al. 1969 from 80 to 300K, and their mean.
    r = np.array( [ float( x['omega_300K'] ) / float( x['omega_80K'] ) - 1
                    for x in rows( 'raunio1969_table2.csv' )
                    if x['omega_300K'] ] )
    return ( f'{pct( r.min(), 1 )} to {pct( r.max(), 1 )} (on average'
             f' {pct( r.mean(), 1 )})' )

def koester_comment():
    e, xs, err = koester()
    m = NC.load( f'{out( fn )};temp=293.15K' )
    nc = 2 * compare.total_xs( m, NC.ekin2wl( e ) )
    x, v, _ = compare.exfor( '20759002' )
    a = NC.atomDB( 'Cl' )
    free = a.freeScatteringXS() + a.captureXS() * np.sqrt(
        0.0253 / np.asarray( x ) )
    return ( 'Transmission through NaCl powder at 1.26 and 5.19 eV (Koester'
             f' et al. 1979: {xs[0]:.2f}({100 * err[0]:.0f}) and'
             f' {xs[1]:.2f}({100 * err[1]:.0f}) b per NaCl). {fn} gives'
             f' {pct( nc[0] / xs[0] - 1, 1 )} and'
             f' {pct( nc[1] / xs[1] - 1, 1 )}. Most of the difference at'
             ' 5.19 eV is that of Cl: its cross section measured by the'
             ' same group (Koester et al. 1977) is'
             f' {pct( v[1] / free[1] - 1, 1 )} from that of a free Cl atom'
             ' with the bound scattering length and capture proportional to'
             f' 1/v ({pct( v[0] / free[0] - 1, 1 )} at 1.26 eV).'
             ' No measured total cross section of NaCl at thermal energies'
             ' was found.' )

def datalib():
    # Files for ncrystal-datalib, for the proposed file (shell model II of
    # Schmunk and Winder) as the data file, with phonondb, the shell model 2
    # of Raunio and Rolandson and the Materials Project as extra data files.
    write_summary( numbers() )
    compare.export_validation( fn, validation() )
    compare.export_datafile( produce.fn_pdb )
    compare.export_datafile( fn_raunio )
    compare.export_datafile( fn_mp )
    export_heat_capacity()
    export_msd()
    export_dispersion()

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_msd()
    plot_xs()
    plot_epithermal()
    plot_elements()
    plot_dispersion()
    shell_checks()
    schmunk_numbers()
    elastic_numbers()
    summary()
    datalib()

if __name__ == '__main__':
    main()
