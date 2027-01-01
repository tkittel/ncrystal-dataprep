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
# model II of Reid et al. 1970 and phonondb), heat capacity at low
# temperatures against Birch et al. 1979, heat capacity and entropy against
# NIST-JANAF, msd against diffraction, total cross sections, the
# epithermal cross section against Koester et al., and the phonon
# dispersion and sound velocities against Reid et al. and the zone centre
# optic frequencies of Lowndes and Martin 1969. Printed: the numbers
# of the README and of the comments of the validation plots. Also the
# files for ncrystal-datalib, for the proposed file (VDOS of the shell
# model II) as the data file.

import json
import textwrap

import branches
import NCrystal as NC
import numpy as np
import produce
from produce import (
    elements,
    fn,
    fn_mp,
    fn_pdb,
    janaf_table,
    phonondb_uuid,
)

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'phonondb 2018 and OCLIMAX' )
REID = compare.proposed( 'shell model II, Reid et al. 1970' )
PDB = compare.candidate( 'phonondb mp-22916 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-22916 (pheasy)' )
# Keys of the candidates computed with phonopy, in output/phonons.json.
PHONOPY = { 'pdb' : 'phonondb', 'mp' : 'mp' }
cifs = ( ( 'COD 9007464 (Deshpande 1961, 31.5C)', 'cod_9007464.cif' ),
         ( 'COD 1011315 (Ievins et al. 1938, kX)', 'cod_1011315.cif' ),
         ( 'COD 1010045 (Ott 1926, kX)', 'cod_1010045.cif' ),
         ( 'COD 3500146 (Chen 2025, 297K)', 'cod_3500146.cif' ),
         ( 'mp-22916 (Materials Project, DFT)', 'mp-22916.cif' ) )
# Directions of the dispersion plot: wave vector at xi=1 (units of 2 pi/a)
# and the direction of the sound velocities.
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), '[100]' ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), '[110]' ),
               'Gamma-L' : ( ( 1, 1, 1 ), '[111]' ) }
B2U = 1 / ( 8 * np.pi**2 )
KX = 1.00202 # Aa per kX unit

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( REID, out( fn ) ), ( PDB, out( fn_pdb ) ),
             ( MP, out( fn_mp ) ) )

def files():
    return dict( zip( ( 'old', 'reid', 'pdb', 'mp' ), ( f for _, f in dyn() ),
                      strict = True ) )

rows = produce.rows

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

def table5( q, col = 'T295K' ):
    return float( next( r for r in rows( 'reid1970_table5.csv' )
                        if r['quantity'] == q )[col] )

def points():
    return branches.measured_points( rows( 'reid1970_table1.csv' ) )

INVCM = 0.0299792458 # THz per cm^-1

def lowndes():
    # Lowndes and Martin 1969 (input/lowndes1969_nabr.csv): {T: (TO, LO)}
    # in THz, TO from infrared transmission, LO from the
    # Lyddane-Sachs-Teller relation omega_LO = omega_TO sqrt(eps0/eps_inf).
    out = {}
    for r in rows( 'lowndes1969_nabr.csv' ):
        to = float( r['omega_TO_invcm'] ) * INVCM
        out[int( r['T_K'] )] = ( to, to * np.sqrt( float( r['eps0'] )
                                                  / float( r['eps_inf'] ) ) )
    return out

def lowndes_numbers():
    # {key: (TO, LO)} of the calculations at the zone centre, the top of
    # the curves of the file of NCrystal 4.4.6 (no LO-TO splitting), and
    # the relative differences {T: {key: (TO, LO)}}.
    g = { 'reid' : shell()['II']['gamma'], 'pdb' : phonopy( 'phonondb'
                                                            )['gamma'],
          'mp' : phonopy( 'mp' )['gamma'] }
    g = { k : ( v['TO'], v['LO'] ) for k, v in g.items() }
    top = float( compare.full_vdos( files()['old'], 'Na' )[0][-1]
                 / 4.135667696e-3 )
    rel = { t : { **{ k : ( v[0] / to - 1, v[1] / lo - 1 )
                      for k, v in g.items() }, 'old' : ( None, top / lo - 1 ) }
            for t, ( to, lo ) in lowndes().items() }
    return g, top, rel

def deviations( key ):
    # Calculated/measured - 1 at the points of Table I of Reid et al.
    f = ( shell()['II'] if key == 'reid' else phonopy( PHONOPY[key] )
          )['table1']
    return np.array( f ) / np.array( [ p[4] for p in points() ] ) - 1

def cod_uiso():
    # {element: (Uiso, err)} of COD 3500146 (single crystal X-ray, 297K).
    res = {}
    for line in inp( 'cod_3500146.cif' ).read_text().splitlines():
        w = line.split()
        if len( w ) > 6 and w[1] in elements and w[6] == 'Uani':
            res[w[1]] = value( w[5] )
    return res

def krishna():
    # {element: (B, err)} (Aa^2) of Geeta Krishna et al. 1998 (X-ray powder
    # intensities at 295(3)K, corrected for thermal diffuse scattering).
    return { r['element'] : value( r['B_AA2'] )
             for r in rows( 'krishna1998.csv' ) }

def measured_msd():
    # (label, T, {element: (msd, err)}).
    return ( ( 'COD 3500146 (Chen 2025), single crystal X-ray', 297.0,
               cod_uiso() ),
             ( 'Geeta Krishna et al. 1998, powder X-ray', 295.0,
               { e : ( b * B2U, db * B2U ) for e, ( b, db )
                 in krishna().items() } ) )

def elastic_velocities( rho = None ):
    # Sound velocities (km/s) of the elastic constants of Table V of Reid
    # et al. at 295K (1e11 dyn/cm^2 = 10 GPa), with the density rho (kg/m^3,
    # by default that of the data file): [(direction, polarisation, v)] as
    # in phonons.py.
    c11, c12, c44 = ( 1e10 * table5( k ) for k in ( 'C11', 'C12', 'C44' ) )
    if rho is None:
        rho = 1e3 * NC.createInfo( str( matutils.subdir( 'results' ) / fn )
                                   ).density
    v = { ( '[100]', '[100]' ) : c11, ( '[100]', '[010]' ) : c44,
          ( '[110]', '[110]' ) : ( c11 + c12 + 2 * c44 ) / 2,
          ( '[110]', '[1-10]' ) : ( c11 - c12 ) / 2,
          ( '[110]', '[001]' ) : c44,
          ( '[111]', '[111]' ) : ( c11 + 2 * c12 + 4 * c44 ) / 3,
          ( '[111]', '[1-10]' ) : ( c11 - c12 + c44 ) / 3 }
    return [ ( d, p, np.sqrt( c / rho ) / 1e3 ) for ( d, p ), c in v.items() ]

def sound_all():
    return { 'reid' : shell()['II']['sound'],
             **{ k : phonopy( v )['sound'] for k, v in PHONOPY.items() } }

def sound_deviations( k ):
    return [ x[2] / v - 1 for x, ( _, _, v ) in zip(
        sound_all()[k], elastic_velocities(), strict = True ) ]

def calc_bands():
    return { 'reid' : shell()['II']['bands'],
             **{ k : phonopy( v )['bands'] for k, v in PHONOPY.items() } }

def debye_limit( c11, c12, c44, rho ):
    # Debye temperature (K) at 0K of cubic elastic constants (Pa) and
    # density (kg/m^3), from the sound velocities in 20000 directions, for
    # NaBr (8 atoms in a cell of volume a^3 at that density).
    nd = 2 * rho / ( ( 22.98977 + 79.904 ) * 1.66053906660e-27 ) # atoms/m^3
    return compare.debye_from_sound( compare.christoffel(
        compare.elastic_cubic( c11, c12, c44 ), rho,
        compare.random_directions( 20000 ) ), nd )

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 file (Br at 0,0,1/2)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Na', 'Br', 6 ), ) )
    review.plot_structures( s, 0, 'NaBr' )
    for f, t in ( ( 'cod_1011315.cif', 'Ievins et al. 1938' ),
                  ( 'cod_1010045.cif', 'Ott 1926' ) ):
        a = next( value( ln.split()[1] )[0] for ln in inp( f ).read_text()
                  .splitlines() if ln.startswith( '_cell_length_a' ) )
        print( f'{t}: a={a} kX = {a * KX:.4f} Aa' )

def plot_vdos():
    curves = [ ( lbl, { el : compare.full_vdos( f, el ) for el in elements } )
               for lbl, f in dyn() ]
    review.plot_vdos( curves, produce.fractions, 0.028 )

def plot_heatcapacity():
    # Cv of the candidates per mol of NaBr from 1 to 25K against the Cp of
    # Birch et al., as apparent Debye temperatures and Cv/Cp-1. Printed:
    # Cv/Cp-1 at some measured points and the Debye temperatures at 1K.
    plt = plots.plt()
    T, cp = produce.birch()
    Tc = np.linspace( 1, 25, 97 )
    def theta( t, c ):
        return t * ( 12 * np.pi**4 / 5 * 8.314462618 * 2 / c )**( 1 / 3 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        cv = 2 * compare.cv_file( f, Tc )
        axs[0].plot( Tc, theta( Tc, cv ), label = lbl, **st )
        r = 2 * compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * r, **{ **st, 'marker' : 'o', 'ms' : 2 } )
        print( f'{lbl}: Cv/Cp(Birch et al.)-1 ' + ', '.join(
            f'{t:g}K {x:+.1%}' for t, x in zip( T, r, strict = True )
            if t in ( 2.666, 3.997, 7.423, 10.121, 15.167, 18.06, 19.26 ) )
              + '; Debye temperature at 1K '
              f'{theta( 1.0, 2 * compare.cv_file( f, [ 1.0 ] )[0] ):.1f}K' )
    axs[0].plot( T, theta( T, cp ), 'ko', ms = 3, mfc = 'none',
                 label = compare.measured( 'Birch et al. 1979 (Cp, single '
                                           'crystal)' ) )
    Tx, cpx = produce.birch( left_out = True )
    axs[0].plot( Tx, theta( Tx, cpx ), 'kx', ms = 4,
                 label = 'Birch et al. 1979, two points left out' )
    axs[0].plot( [ 0 ], [ 224.6 ], 'k*', ms = 7, label = compare.measured(
        'Birch et al. 1979, limit at 0K' ) )
    axs[0].set_ylabel( 'Apparent Debye temperature [K]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(Birch et al.) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 25 )
    plots.save( fig, 'heatcapacity.svg' )
    rho = 1e3 * table5( 'rho', 'T4K' )
    th = debye_limit( *( 1e10 * table5( k, 'T4K' )
                         for k in ( 'C11', 'C12', 'C44' ) ), rho )
    print( f'Debye temperature at 0K of the elastic constants at 4K (Table V'
           f' of Reid et al.): {th:.1f}K' )
    for k, v in shell().items():
        c = v['elastic_1e11_dyn_per_cm2']
        th = debye_limit( *( 1e10 * x for x in c ), 1e3 * table5( 'rho' ) )
        print( f'shell model {k}: Debye temperature of its elastic constants '
               f'{th:.1f}K' )

def plot_thermo():
    review.plot_thermo( dyn(), janaf_table, 2, 1000,
                        ( 100, 200, 298.15, 500, 1000 ) )

def plot_msd():
    meas = [ ( compare.measured( lbl ), t, { e : u[0] for e, u in v.items() } )
             for lbl, t, v in measured_msd() ]
    review.plot_msd( dyn(), elements, meas, tmax = 1000 )
    for lbl, t, u in measured_msd():
        print( f'{lbl}: ' + ', '.join(
            f'{e} {u[e][0]:.5f}({u[e][1]:.5f}) ' + ' '.join(
                f'{v[e] / u[e][0] - 1:+.1%} '
                f'({( v[e] - u[e][0] ) / u[e][1]:+.1f}'
                ' sigma)' for v in ( review.msd_at( f, t ) for _, f in dyn() ) )
            for e in elements ) + ' (curves in the order of dyn())' )
    for lbl, f in dyn():
        print( f'{lbl}: msd at 0, 77, 293 and 297K ' + ', '.join(
            f'{t:g}K ' + '/'.join( f'{x:.5f}' for x in review.msd_at(
                f, max( t, 0.01 ) ).values() ) for t in ( 0, 77, 293, 297 ) ) )
    sh = shell()['II']['msd']
    i = sh['temperatures'].index( 300 )
    print( f'shell model II, mesh sums: msd at 300K Na {sh["Na"][i]:.5f}, Br'
           f' {sh["Br"][i]:.5f}' )

def plot_xs():
    # Total cross sections of the NCrystal 4.4.6 file and the candidates,
    # and, printed, their ratios below the Bragg cut-off (6.90Aa) and the
    # Bragg cross section ratios near 1Aa.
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
        for lbl, f in dyn()[1:]:
            b = [ NC.load( f'{g};temp={t}K;comp=bragg' ).scatter.xsect(
                wl = np.linspace( 0.9, 1.1, 201 ) ).mean()
                  for g in ( f, inp( fn ) ) ]
            print( f'{lbl} / NCrystal 4.4.6 at {t:g}K, Bragg 0.9-1.1Aa: '
                   f'{b[0] / b[1] - 1:+.1%}' )

def koester():
    # Total cross section of NaBr (b per NaBr) at 1.26 and 5.19eV: that of
    # Br of Koester et al. 1981 (EXFOR 21842019, measured on NaBr powder)
    # plus that of Na of Koester et al. 1979 (EXFOR 21660018), with their
    # uncertainties added in quadrature.
    e, br, cb = compare.exfor( '21842019' )
    _, na, cn = compare.exfor( '21660018' )
    err = np.hypot( cb['DATA-ERR'], cn['DATA-ERR'] )
    return np.asarray( e ), np.asarray( br ) + np.asarray( na ), err, (
        np.asarray( br ), np.asarray( na ) )

def plot_epithermal():
    # Printed only: the cross sections of NCrystal at the energies of
    # Koester et al., per NaBr and per element (free atoms), and Egelstaff
    # 1950 (liquid bromine) against free Br.
    e, xs, err, ( br, na ) = koester()
    m = NC.load( f'{out( fn )};temp=293.15K' )
    nc = 2 * compare.total_xs( m, NC.ekin2wl( e ) )
    print( 'Koester NaBr (Br+Na) / NCrystal - 1: ' + ', '.join(
        f'{x:g}eV {a:.2f}({b:.2f}) b, NCrystal {c:.3f} b, {a / c - 1:+.1%}'
        for x, a, b, c in zip( e, xs, err, nc, strict = True ) ) )
    for el, v in ( ( 'Br', br ), ( 'Na', na ) ):
        a = NC.atomDB( el )
        free = a.freeScatteringXS() + a.captureXS() * np.sqrt( 0.0253 / e )
        print( f'Koester {el} / NCrystal free atom (bound scattering length,'
               ' capture as 1/v) - 1: ' + ', '.join(
                   f'{x:g}eV {y / f - 1:+.1%}' for x, y, f
                   in zip( e, v, free, strict = True ) ) )
    eg, xg, _ = compare.exfor( '21376002' )
    eg, xg = np.asarray( eg ), np.asarray( xg )
    a = NC.atomDB( 'Br' )
    free = a.freeScatteringXS() + a.captureXS() * np.sqrt( 0.0253 / eg )
    for lo, hi in ( ( 0.1, 0.3 ), ( 1, 3 ), ( 3, 11 ) ):
        s = ( eg >= lo ) & ( eg < hi )
        print( f'Egelstaff 1950 / NCrystal free Br, {lo:g}-{hi:g}eV: '
               f'{np.mean( xg[s] / free[s] ):.3f}' )

def plot_dispersion():
    # Branches of shell model II and phonondb against Table I of Reid et
    # al., with the sound velocities of the elastic constants at 295K.
    plt = plots.plt()
    calc = calc_bands()
    lbl = { 'reid' : REID, 'pdb' : PDB, 'mp' : MP }
    sts = dict( zip( lbl.values(), compare.styles( list( lbl.values() ) ),
                     strict = True ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.2 ), sharey = True,
                             layout = 'constrained',
                             gridspec_kw = { 'width_ratios' : [ 2, 2, 1 ] } )
    ev = elastic_velocities()
    a = produce.cell['a']
    pts = points()
    for ax, ( dn, ( h, sdir ) ) in zip( axs, directions.items(),
                                        strict = True ):
        for k, b in calc.items():
            st = sts[lbl[k]]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], f, color = st['color'],
                         lw = st['lw'], ls = st.get( 'ls', '-' ),
                         label = lbl[k] if i == 0 and dn == 'Gamma-X'
                         else None )
        for br, mk in zip( ( 'LA', 'TA', 'LO', 'TO' ), 'os^v', strict = True ):
            p = [ x for x in pts if x[1] in ( dn, 'Gamma' ) and x[3] == br ]
            ax.errorbar( [ x[2] for x in p ], [ x[4] for x in p ],
                         [ x[5] for x in p ], fmt = mk, ms = 4, mfc = 'none',
                         color = 'k', label = compare.measured(
                             f'{br}, Reid et al. 1970 (neutrons, 295K)' )
                         if dn == 'Gamma-X' else None )
        qn = 2 * np.pi / a * np.linalg.norm( h )
        for d, pol, v in ev:
            if d == sdir:
                x = np.array( [ 0, 0.15 ] )
                ax.plot( x, v * 10 * qn * x / ( 2 * np.pi ), 'k:', lw = 1.5,
                         zorder = 5, label = compare.measured(
                             'sound velocities, elastic constants at 295K' )
                         if dn == 'Gamma-X' and pol == '[100]' else None )
        if dn == 'Gamma-X':
            for t, ( to, lo ) in lowndes().items():
                ax.plot( [ 0.0, 0.0 ], [ to, lo ], 'D' if t == 290 else 'x',
                         ms = 4, color = 'k', mfc = 'none', clip_on = False,
                         label = compare.measured(
                             f'TO, infrared, and LO, Lyddane-Sachs-Teller,'
                             f' {t}K (Lowndes and Martin 1969)' ) )
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, max( calc['reid'][dn]['xi'] ) )
        ax.set_xlabel( 'xi [2 pi/a]' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 6.6 )
    fig.legend( loc = 'outside lower center', ncols = 3, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )
    for k in ( 'reid', 'pdb', 'mp' ):
        d = deviations( k )
        print( f'Table I, {k}: calc/measured-1 rms '
               f'{np.sqrt( np.mean( d**2 ) ):.1%}'
               f', mean {d.mean():+.1%}, max {d[np.abs( d ).argmax()]:+.1%}' )
        for br in ( 'LA', 'TA', 'LO', 'TO' ):
            s = np.array( [ p[3] == br for p in points() ] )
            print( f'   {br}: mean {d[s].mean():+.1%}, rms '
                   f'{np.sqrt( np.mean( d[s]**2 ) ):.1%}' )
    for k, v in shell().items():
        d = np.array( v['table1'] ) / np.array( [ p[4] for p in pts ] ) - 1
        print( f'shell model {k}: Gamma {v["gamma"]}, elastic constants '
               f'{v["elastic_1e11_dyn_per_cm2"]} (1e11 dyn/cm2), Table I rms '
               f'{np.sqrt( np.mean( d**2 ) ):.1%}' )
    for key in ( 'phonondb', 'phonondb_nonac', 'mp' ):
        p = phonopy( key )
        print( f'{key}: a {p["a"]} Aa, Gamma {p["gamma"]}' )
    t3 = { r['model'] : r for r in rows( 'reid1970_table3.csv' ) }
    for k in shell():
        r = t3[k]
        print( f'shell model {k}, Table III: TO {r["nu_TO"]}, LO '
               f'{r["nu_LO"]}, C {r["C11"]} {r["C12"]} {r["C44"]}' )
    g, top, rel = lowndes_numbers()
    for t, ( to, lo ) in lowndes().items():
        print( f'Lowndes and Martin, {t}K: TO {to:.3f} THz, LO'
               f' (Lyddane-Sachs-Teller) {lo:.3f} THz ({4.135667696 * lo:.2f}'
               ' meV). ' + ', '.join(
                   f'{k} TO {g[k][0]:.4f} ({100 * rel[t][k][0]:+.1f}%) LO'
                   f' {g[k][1]:.4f} ({100 * rel[t][k][1]:+.1f}%)' for k in g )
               + f'; top of the curves of NCrystal 4.4.6 {top:.3f} THz'
               f' ({100 * rel[t]["old"][1]:+.1f}%)' )
    for i, ( d, p, v ) in enumerate( ev ):
        print( f'sound {d} {p}: elastic constants {v:.3f} km/s, ' + ', '.join(
            f'{k} {sound_deviations( k )[i]:+.1%}'
            for k in ( 'reid', 'pdb', 'mp' ) ) )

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
        print( f'shell model {k}: msd at 300K Na {m["Na"][i]:.5f}, Br '
               f'{m["Br"][i]:.5f} (mesh {v["mesh"]})' )

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title,
          'publication' : publication, 'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

REIDREF = ref( [ 'J.S.Reid', 'T.Smith', 'W.J.L.Buyers' ], 'Phonon'
               ' frequencies in NaBr', 'Physical Review B 1 (1970)'
               ' 1833-1844', 1970, '10.1103/PhysRevB.1.1833' )
BIRCH = ref( [ 'J.A.Birch', 'J.G.Collins', 'G.K.White' ], 'Heat capacities'
             ' and Gruneisen parameters for NaF and NaBr below 25 K',
             'Australian Journal of Physics 32 (1979) 463-467', 1979,
             '10.1071/PH790463' )
JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
             ' Edition, table Br-027 (sodium bromide)', 'Journal of'
             ' Physical and Chemical Reference Data, Monograph 9 (1998)',
             1998, '10.18434/T42S31' )
KRISHNA = ref( [ 'P.Geeta Krishna', 'K.G.Subhadra', 'D.B.Sirdeshmukh' ],
               'X-ray determination of Debye-Waller factors of NaBr and NaI',
               'Acta Crystallographica A54 (1998) 253', 1998,
               '10.1107/S0108767397017388' )
CHEN = ref( [ 'Y.-C.Chen' ], 'Crystal structure of NaBr (single crystal'
            ' X-ray diffraction at 297 K)', 'Personal communication to the'
            ' Crystallography Open Database, entry 3500146 (2025)', 2025,
            url = 'https://www.crystallography.net/cod/3500146.html' )
MPREF = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
TOGO = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
            ' phonopy and phono3py', 'Journal of the Physical Society of'
            ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )

def export_birch():
    T, cp = produce.birch()
    compare.export_literature(
        'birch1979_nabr', BIRCH, 'Heat capacity Cp of a single crystal of'
        ' NaBr (45.79 g, pulse calorimetry) from 2.7 to 19.3 K, per mol of'
        ' NaBr, Table 1(b) of the publication (the measured points in'
        ' printed order), converted from mJ/(K mol). The scatter of the'
        ' points is less than 1.5% (text of the publication). Left out:'
        ' the points at 16.138 and 19.390 K, 2.6% and 3.1% below a smooth'
        ' fit of their neighbours (Cp printed 2360.6 and 3856.5 mJ/(K mol),'
        ' below the values at 16.129 and 19.260 K).',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : [ float( f'{x:.5g}' )
                                                  for x in cp ] } ] )

def export_janaf():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    for ident, q, k, v, what in (
            ( 'janaf_br027_nabr', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_br027_nabr_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of crystalline NaBr per mol of NaBr, from'
            ' 100 to 1000 K (melting point 1020 K), from table Br-027 of'
            ' NIST-JANAF. An evaluation of calorimetry (below 300 K that of'
            ' Gardner and Taylor 1964), so shown as calculated.', q,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def export_msd():
    u = cod_uiso()
    for el in elements:
        compare.export_literature(
            f'chen2025_nabr_{el.lower()}', CHEN,
            f'Mean squared displacement Uiso of {el} in NaBr at 297 K from a'
            ' refinement of X-ray diffraction data (Mo Ka, 24 independent'
            ' reflections, R = 0.026) on a single crystal, as given in COD'
            ' 3500146. Not corrected for extinction. Its lattice parameter'
            ' (5.9134 Aa) is 1% below the other measurements.', 'msd',
            [ { 'temperatures_K' : [ 297.0 ], 'msd_AA2' : [ u[el][0] ],
                'msd_err_AA2' : [ u[el][1] ] } ] )
        b, db = krishna()[el]
        compare.export_literature(
            f'krishna1998_nabr_{el.lower()}', KRISHNA,
            f'Debye-Waller factor B of {el} in NaBr at room temperature'
            ' (295(3) K) from integrated X-ray powder intensities (Cu Ka),'
            ' corrected for thermal diffuse scattering (+2%), abstract and'
            ' Table 1 of the publication.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 295.0 ], 'b_AA2' : [ b ],
                'b_err_AA2' : [ db ] } ] )

def export_dispersion():
    # Frequencies measured (Table I of Reid et al.), sound velocities of the
    # elastic constants at 295K (their Table V), and the branches of shell
    # model II and phonondb.
    series = []
    for dn in ( 'Gamma', *directions ):
        for br in ( 'LA', 'TA', 'LO', 'TO' ):
            p = sorted( ( x for x in points() if x[1] == dn and x[3] == br ),
                        key = lambda x: x[2] )
            if p:
                series.append( {
                    'temperature_K' : 295.0, 'direction' : dn,
                    'branch' : br, 'xi' : [ x[2] for x in p ],
                    'frequency_THz' : [ x[4] for x in p ],
                    'frequency_err_THz' : [ x[5] for x in p ],
                    **( { 'method' : 'neutron' } if dn == 'Gamma' else {} ) } )
    compare.export_literature(
        'reid1970_nabr', REIDREF,
        'Phonon frequencies of NaBr at 295 K, Table I of the publication:'
        ' interpolated by the authors at regular steps of the wave vector'
        ' from about 150 phonons measured by inelastic neutron scattering'
        ' on a single crystal (5 cm in diameter, 10 cm long) with the'
        ' triple-axis spectrometer at DIDO and a cold neutron time-of-flight'
        ' spectrometer, both at Harwell. Along (xi,0,0), (xi,xi,0) and'
        ' (xi,xi,xi) in units of 2 pi/a, one series per direction and'
        ' branch, named by the polarisation relative to the wave vector as'
        ' published. The single transverse acoustic branch given along'
        ' (xi,xi,0) matches the one polarised along [001] in the'
        ' calculations.', 'dispersion',
        series )
    lw = rows( 'lowndes1969_nabr.csv' )
    compare.export_literature(
        'lowndes1969_nabr', ref(
            [ 'R.P.Lowndes', 'D.H.Martin' ], 'Dielectric dispersion and the'
            ' structures of ionic lattices', 'Proceedings of the Royal'
            ' Society of London A 308 (1969) 473-496', 1969,
            '10.1098/rspa.1969.0021' ),
        'Optic frequencies of NaBr at the zone centre at 2 and 290 K: TO from'
        ' the minimum of the infrared transmission of thin films (Table 3 of'
        ' the publication, uncertainty about 0.5%), LO from the'
        ' Lyddane-Sachs-Teller relation omega_LO = omega_TO'
        ' sqrt(eps0/eps_inf), with the static dielectric constant eps0 of'
        ' single crystals (Table 2, better than 0.5%) and the high frequency'
        ' one eps_inf of Table 6 (at 290 K from refractive indices of the'
        ' literature, at 2 K derived from it by a correction for thermal'
        ' expansion), uncertainty about 0.6%.', 'dispersion', [
            x for r in lw for x in (
                { 'temperature_K' : float( r['T_K'] ), 'direction' : 'Gamma',
                  'branch' : 'TO', 'xi' : [ 0.0 ], 'wavenumber_invcm' : [
                      float( r['omega_TO_invcm'] ) ],
                  'wavenumber_err_invcm' : [ round( 0.005 * float(
                      r['omega_TO_invcm'] ), 2 ) ], 'method' : 'IR' },
                { 'temperature_K' : float( r['T_K'] ), 'direction' : 'Gamma',
                  'branch' : 'LO', 'xi' : [ 0.0 ], 'wavenumber_invcm' : [
                      round( float( r['omega_TO_invcm'] ) * np.sqrt(
                          float( r['eps0'] ) / float( r['eps_inf'] ) ), 1 ) ],
                  'wavenumber_err_invcm' : [ round( 0.006 * float(
                      r['omega_TO_invcm'] ) * np.sqrt( float( r['eps0'] )
                      / float( r['eps_inf'] ) ), 2 ) ] } ) ] )
    sdir = { v[1] : k for k, v in directions.items() }
    c = { k : table5( k ) for k in ( 'C11', 'C12', 'C44' ) }
    compare.export_literature(
        'reid1970_nabr_sound', REIDREF,
        'Sound velocities of NaBr at 295 K from the elastic constants given'
        f' in Table V of the publication (C11 = {c["C11"]}, C12 ='
        f' {c["C12"]}, C44 = {c["C44"]} x 1e11 dyn/cm^2, from Lewis et al.'
        ' 1967), as v = sqrt(C/rho) with the density 3.2033 g/cm^3 of'
        ' a = 5.97324 Aa, along [100], [110] and [111], one series per wave,'
        ' with the polarisation of the transverse waves (TA) in its label.',
        'sound_velocity', [ {
            'temperature_K' : 295.0, 'direction' : sdir[d],
            'branch' : 'LA' if p == d else f'TA {p}',
            'velocity_m_per_s' : round( 1e3 * v ),
            'method' : 'elastic constants' } for d, p, v in
                            elastic_velocities() ] )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell,'
              ' xi in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors. At xi = 0 the limit along the direction (LO'
              ' split from TO).' )
    def bands_series( bands ):
        return [ { 'direction' : dn, 'xi' : b['xi'],
                   'frequency_THz' : [ x + 0.0 for x in f ] }
                 for dn, b in bands.items() for f in b['branches'] ]
    compare.export_literature(
        'reid1970_nabr_model_ii', REIDREF,
        'Phonon branches of NaBr calculated in ncrystal-dataprep'
        ' (materials/NaBr_sg225_SodiumBromide, scripts/shellmodel.py) from'
        ' the parameters of the rigid-shell model II of Table II of the'
        ' publication at a = 5.97324 Aa, the calculation behind the phonon'
        f' spectra of {fn}' + along, 'dispersion',
        bands_series( shell()['II']['bands'] ), calculated = True )
    compare.export_literature(
        'togo_phonondb_mp22916_nabr', TOGO,
        'Phonon branches of NaBr calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic'
        ' term from Born charges), entry mp-22916,'
        f' https://mdr.nims.go.jp/datasets/{phonondb_uuid}, at its relaxed'
        ' cell (a = 5.92446 Aa), the same calculation as the phonon spectra'
        f' of {fn_pdb}' + along, 'dispersion',
        bands_series( phonopy( 'phonondb' )['bands'] ), calculated = True,
        terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{phonondb_uuid}' )
    compare.export_literature(
        'materialsproject_mp22916_nabr', MPREF,
        'Phonon branches of NaBr calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        ' term from its Born charges), entry mp-22916,'
        ' https://www.materialsproject.org/materials/mp-22916, at'
        ' its relaxed cell (a = 5.93028 Aa), the same calculation as the'
        f' phonon spectra of {fn_mp}' + along, 'dispersion',
        bands_series( phonopy( 'mp' )['bands'] ), calculated = True,
        terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )

# The curves of the file of NCrystal 4.4.6, named by their source in the
# texts of the validation page (which describe the proposed file as
# published).
OCLIMAX = ( 'the VDOS calculated with OCLIMAX from the phonondb input files'
            ' of 2018 (by K. Ramic, without the LO-TO splitting)' )

def write_summary( n ):
    # results/summary.md, the summary of the page of the data file (the
    # proposed file, VDOS of the shell model II).
    b, msd = n['birch'], n['msd']
    chen = n['meas']['COD 3500146'][1]
    def dm( k, el ):
        return f'{100 * ( msd[k][297.0][el] / chen[el][0] - 1 ):+.0f}%'
    def rng( k ):
        return f'{100 * b[k].min():.0f} to {100 * b[k].max():.0f}%'
    jn = n['janaf']
    def s100( k ):
        return f'{100 * jn[k][100][1]:+.1f}%'
    def others( k ):
        return f'{rng( k )}, {s100( k )}, {dm( k, "Na" )} and {dm( k, "Br" )}'
    pars = ( 'Sodium bromide (rock salt structure), which melts at 1020K.'
             ' The lattice parameter is a=5.97324Aa at room'
             ' temperature (Wyckoff 1963, as Deshpande 1961). Both sites are'
             ' cubic, so the displacements are isotropic. The VDOS curves'
             ' were calculated from the rigid-shell model II of Reid et al.'
             ' (1970), fitted to the phonon frequencies they measured at 295K'
             f' (rms deviation {100 * n["rms"]["reid"]:.1f}%).',
             f'Below 20K their heat capacity is {rng( "reid" )} above that'
             ' measured by Birch et al. (1979), beyond its scatter (as all'
             ' others), at 100K their entropy'
             f' {s100( "reid" )} from NIST-JANAF, and at 297K their mean'
             f' squared displacements are {dm( "reid", "Na" )} (Na) and'
             f' {dm( "reid", "Br" )} (Br) from those of X-ray diffraction on'
             ' a single crystal. phonondb mp-22916 (PBEsol) gives'
             f' {others( "pdb" )}, curves calculated with OCLIMAX from'
             ' phonondb input files of 2018, which start at 4.25meV,'
             f' {others( "old" )}, and the Materials Project force constants'
             f' {others( "mp" )}. No measured total cross section below 40eV'
             ' was found.' )
    txt = '\n\n'.join( textwrap.fill( x, 75 ) for x in pars ) + '\n'
    f = matutils.subdir( 'results' ) / 'summary.md'
    f.write_text( txt )
    print( f'Wrote {f} ({len( txt )} characters)' )

def datalib():
    # Files for ncrystal-datalib, for the proposed file (VDOS of the shell
    # model II) as the data file, with phonondb and the Materials Project
    # as extra data files.
    write_summary( numbers() )
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_pdb )
    compare.export_datafile( fn_mp )
    export_birch()
    export_janaf()
    export_msd()
    export_dispersion()

def numbers():
    # Numbers of the comments of the validation plots, for the files of
    # files() (old: the file of NCrystal 4.4.6, reid, pdb).
    f = files()
    T, cp = produce.birch()
    def birch_dev( k ):
        return 2 * compare.cv_file( f[k], T ) / cp - 1
    Tj, cpj, Sj = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    def janaf_dev( k, t ):
        i = int( np.argmin( np.abs( Tj - t ) ) )
        return ( 2 * compare.cv_file( f[k], [ Tj[i] ] )[0] / cpj[i] - 1,
                 2 * compare.entropy_file( f[k], [ Tj[i] ] )[0] / Sj[i] - 1 )
    def theta( k ):
        return ( 12 * np.pi**4 / 5 * 8.314462618
                 / compare.cv_file( f[k], [ 1.0 ] )[0] )**( 1 / 3 )
    # Relative change of the phonon energies implied by the entropy.
    soft = { k : { t : float( compare.softening_file(
        f[k], [ t ], [ Sj[int( np.argmin( np.abs( Tj - t ) ) )] / 2 ] )[0] )
                   for t in ( 100, 298.15, 1000 ) } for k in f }
    meas = { lbl.split( ' (' )[0].split( ',' )[0] : ( t, v )
             for lbl, t, v in measured_msd() }
    msd = { k : { t : review.msd_at( f[k], t ) for t in ( 297.0, 295.0 ) }
            for k in f }
    d = { k : deviations( k ) for k in ( 'reid', 'pdb', 'mp' ) }
    pts = points()
    sv = { k : sound_deviations( k ) for k in ( 'reid', 'pdb', 'mp' ) }
    def by_branch( k, br ):
        s = np.array( [ p[3] == br for p in pts ] )
        return float( d[k][s].mean() )
    return { 'T' : T, 'birch' : { k : birch_dev( k ) for k in f },
             'janaf' : { k : { t : janaf_dev( k, t ) for t in
                               ( 100, 200, 298.15 ) } for k in f },
             'theta' : { k : theta( k ) for k in f }, 'soft' : soft,
             'meas' : meas, 'msd' : msd,
             'rms' : { k : float( np.sqrt( np.mean( v**2 ) ) )
                       for k, v in d.items() },
             'branch' : { k : { br : by_branch( k, br ) for br in
                                ( 'LA', 'TA', 'LO', 'TO' ) } for k in d },
             'sound' : sv,
             'd2' : { k : max( b['max_second_difference']
                               for b in v.values() )
                      for k, v in calc_bands().items() } }

def pct( x, digits = 0 ):
    return f'{100 * x:+.{digits}f}%'

def validation():
    # The validation page, for the proposed file (VDOS of the shell model
    # II, key 'reid') as the data file; 'pdb' and 'mp' are extra data
    # files, 'old' the curves of NCrystal 4.4.6, named by their source.
    n = numbers()
    lwm = lowndes()
    _, ltop, lrel = lowndes_numbers()
    T, b = n['T'], n['birch']
    def at( k, t ):
        return b[k][int( np.argmin( np.abs( T - t ) ) )]
    def rng( k ):
        return f'{pct( b[k].min() )} to {pct( b[k].max() )}'
    assert all( b[k].min() > 0 for k in b )
    c11_ratio = table5( 'C11', 'T4K' ) / table5( 'C11' )
    k = int( ( b['reid'] > 0.015 ).sum() )
    n_above = f'all {k}' if k == len( T ) else f'{k} of {len( T )}'
    jn = n['janaf']
    s = n['soft']
    msd = n['msd']
    chen = n['meas']['COD 3500146']
    kr = n['meas']['Geeta Krishna et al. 1998']
    def m( k, el ):
        return f'{msd[k][297.0][el]:.4f}'
    def dm( k, el ):
        return pct( msd[k][297.0][el] / chen[1][el][0] - 1 )
    def dk( k, el ):
        return pct( msd[k][295.0][el] / kr[1][el][0] - 1 )
    rms, sv = n['rms'], n['sound']
    br_note = ( f' The powder value is'
                f' {100 * ( 1 - kr[1]["Br"][0] / chen[1]["Br"][0] ):.0f}%'
                ' below that of the single crystal.' )
    def svr( k ):
        return f'{pct( min( sv[k] ) )} to {pct( max( sv[k] ) )}'
    def msd_comment( el, other ):
        u, du = chen[1][el]
        bk, dbk = krishna()[el]
        return f'''\
X-ray diffraction on a single crystal at 297 K (COD 3500146, Chen 2025: \
Uiso {u:.4f}({1e4 * du:.0f}) Aa^2, not corrected for extinction) and on a \
powder at 295 K (Geeta Krishna et al. 1998: B = {bk:.2f}({100 * dbk:.0f}) \
Aa^2, corrected for thermal diffuse scattering). At 297 K {fn} gives \
{m( 'reid', el )} Aa^2 ({dm( 'reid', el )} from the single crystal), \
phonondb {m( 'pdb', el )} ({dm( 'pdb', el )}), and {OCLIMAX} \
{m( 'old', el )} ({dm( 'old', el )}). Against the powder values they are \
{dk( 'reid', el )}, {dk( 'pdb', el )} and {dk( 'old', el )}.{other} No \
candidate agrees with the powder value within its uncertainty, and for Br \
the two measurements differ by more than theirs, so the displacements do \
not decide between the candidates.'''
    return f'''\
# Validation of {fn} against the heat
# capacity measured below 20 K, the heat capacity and entropy of
# NIST-JANAF, the displacements of Na and Br from X-ray diffraction, and the
# measured phonon dispersion.

[[datafile]]
file = "{fn_pdb}"
label = "phonondb (PBEsol)"
reason = "VDOS from the PBEsol phonon calculation of phonondb (mp-22916, \
with Born charges), at its relaxed cell, with a lattice parameter 0.8% below \
the measured one. It gives the measured phonon frequencies with an rms \
deviation of {100 * rms['pdb']:.1f}% (transverse acoustic modes \
{pct( n['branch']['pdb']['TA'], 1 )} on average; {fn}: \
{100 * rms['reid']:.1f}%). Its heat capacity is {rng( 'pdb' )} from that \
measured from 2.7 to 19.3 K ({fn}: {rng( 'reid' )}), its entropy \
{pct( jn['pdb'][100][1], 1 )} and {pct( jn['pdb'][298.15][1], 1 )} from \
NIST-JANAF at 100 and 298.15 K ({fn}: {pct( jn['reid'][100][1], 1 )} and \
{pct( jn['reid'][298.15][1], 1 )}), and its mean squared displacements at \
297 K are {dm( 'pdb', 'Na' )} (Na) and {dm( 'pdb', 'Br' )} (Br) from those \
of X-ray diffraction on a single crystal ({fn}: {dm( 'reid', 'Na' )} and \
{dm( 'reid', 'Br' )})."
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project (pheasy)"
reason = "VDOS from the force constants of the Materials Project (mp-22916, \
pheasy, with Born charges), at its relaxed cell (a = 5.9303 Aa). Its shear \
waves set by C44 are {pct( min( sv['mp'][1], sv['mp'][4] ) )} from those \
of the elastic constants measured by ultrasound, it gives the measured \
phonon frequencies with an rms deviation of {100 * rms['mp']:.0f}% \
(transverse acoustic modes {pct( n['branch']['mp']['TA'], 1 )} on average), \
its heat capacity is {rng( 'mp' )} from that measured from 2.7 to 19.3 K, \
its entropy {pct( jn['mp'][100][1], 1 )} from NIST-JANAF at 100 K, and its \
mean squared displacements at 297 K are {dm( 'mp', 'Na' )} (Na) and \
{dm( 'mp', 'Br' )} (Br) from those of X-ray diffraction on a single \
crystal."
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity below 20 K"
cfg = [""]
comment = "Birch et al. 1979 (single crystal, pulse calorimetry, scatter \
below 1.5%), who derive a Debye temperature of 224.6 K at 0 K, as do the \
elastic constants measured at 4 K. The curves of {fn}, which follow the E^2 \
law of sound waves below 2 meV, give {n['theta']['reid']:.0f} K at 0 K: \
their heat capacity is {pct( at( 'reid', 4 ) )} from the measured one at \
4 K and {pct( at( 'reid', 18 ) )} at 18 K. phonondb \
({n['theta']['pdb']:.0f} K) gives {pct( at( 'pdb', 4 ) )} and \
{pct( at( 'pdb', 18 ) )}. {OCLIMAX[0].upper()}{OCLIMAX[1:]} starts at \
4.25 meV, below which NCrystal extends it as E^2 \
({n['theta']['old']:.0f} K): {pct( at( 'old', 4 ) )} and \
{pct( at( 'old', 18 ) )}. The force constants of the Materials Project give \
{pct( at( 'mp', 4 ) )} and {pct( at( 'mp', 18 ) )}. So all four are above \
the measured Cp at every point, and none agrees with it within its \
scatter: {fn} is {rng( 'reid' )} from it, more than 1.5% at \
{n_above} points. Its shell model describes the phonons at 295 K, which are \
softer than those at low temperatures: C11 is \
{100 * ( c11_ratio - 1 ):.0f}% larger at 4 K than at 295 K (Table V of Reid \
et al. 1970), and the TO frequency \
{100 * ( lwm[2][0] / lwm[290][0] - 1 ):.0f}% higher at 2 K than at 290 K \
(Lowndes and Martin 1969)."
xmin = 1
xmax = 25

[[plot.data]]
literature = "birch1979_nabr"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Birch et al. 1979 below 20 K, and NIST-JANAF table Br-027 (an \
evaluation of calorimetry, below 300 K that of Gardner and Taylor 1964). \
The harmonic Cv of {fn} is \
{pct( jn['reid'][100][0], 1 )}, {pct( jn['reid'][200][0], 1 )} and \
{pct( jn['reid'][298.15][0], 1 )} from Cp at 100, 200 and 298.15 K, that \
of phonondb {pct( jn['pdb'][100][0], 1 )}, \
{pct( jn['pdb'][200][0], 1 )} and {pct( jn['pdb'][298.15][0], 1 )}, and \
that of {OCLIMAX} {pct( jn['old'][100][0], 1 )}, \
{pct( jn['old'][200][0], 1 )} and {pct( jn['old'][298.15][0], 1 )}. At \
298.15 K Cp exceeds the harmonic Cv of all of them by more than they \
differ (thermal expansion and anharmonicity), so the plot ends at 300 K."
xmin = 1
xmax = 300

[[plot.data]]
literature = "birch1979_nabr"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_br027_nabr"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "NIST-JANAF table Br-027 (melting point 1020 K). The entropy \
implies phonon energies which differ from those of {fn} by \
{pct( s['reid'][100], 1 )}, {pct( s['reid'][298.15], 1 )} and \
{pct( s['reid'][1000], 1 )} at 100, 298.15 and 1000 K, from those of \
phonondb by {pct( s['pdb'][100], 1 )}, {pct( s['pdb'][298.15], 1 )} and \
{pct( s['pdb'][1000], 1 )}, and from those of {OCLIMAX} by \
{pct( s['old'][100], 1 )}, {pct( s['old'][298.15], 1 )} and \
{pct( s['old'][1000], 1 )}, positive where the measured entropy is lower. \
At high temperatures the phonons soften with thermal expansion."
xmin = 5
xmax = 1000

[[plot.data]]
literature = "janaf_br027_nabr_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Na"
cfg = [""]
comment = "{msd_comment( 'Na', '' )}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "chen2025_nabr_na"
element = "Na"
note = "single crystal"

[[plot.data]]
literature = "krishna1998_nabr_na"
element = "Na"
note = "powder"

[[plot]]
kind = "msd"
title = "displacements of Br"
cfg = [""]
comment = "{msd_comment( 'Br', br_note )}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "chen2025_nabr_br"
element = "Br"
note = "single crystal"

[[plot.data]]
literature = "krishna1998_nabr_br"
element = "Br"
note = "powder"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of NaBr was found in tables."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }}
comment = "Phonon frequencies of NaBr at 295 K from inelastic neutron \
scattering on a single crystal (Reid et al. 1970, Table I), against the \
branches of the rigid-shell model II of the same publication, fitted to \
them, from which the curves of {fn} were calculated, and of phonondb \
({fn_pdb}, at its relaxed cell, 0.8% smaller than measured). The shell \
model gives the measured frequencies with an rms deviation of \
{100 * rms['reid']:.1f}%, phonondb with {100 * rms['pdb']:.1f}% (on \
average {pct( n['branch']['pdb']['TA'], 1 )} for the transverse acoustic \
modes, {pct( n['branch']['pdb']['TO'], 1 )} for the transverse optical \
ones). Lines from the zone centre: sound velocities of the elastic \
constants measured by ultrasound at 295 K. The shell model is \
{svr( 'reid' )} from them and phonondb {svr( 'pdb' )}: the measured \
phonons themselves rise more steeply than the ultrasonic sound velocities \
(by about 6% for the longitudinal modes along (xi,0,0)), a difference which \
Reid et al. attribute to that between zero-sound and first-sound elastic \
constants. The branches of the Materials Project ({fn_mp}, shown on \
request) are off by rms {100 * rms['mp']:.0f}%, with shear waves \
{pct( min( sv['mp'] ) )} from the ultrasonic ones. The transverse optic \
frequency at the zone centre measured by infrared transmission (Lowndes and \
Martin 1969) is {lwm[290][0]:.2f} THz at 290 K and {lwm[2][0]:.2f} THz at \
2 K, and the LO frequency from the Lyddane-Sachs-Teller relation with \
their dielectric constants {lwm[290][1]:.2f} and {lwm[2][1]:.2f} THz. At \
290 K the shell model is {pct( lrel[290]['reid'][0], 1 )} off in TO and \
{pct( lrel[290]['reid'][1], 1 )} in LO, phonondb \
{pct( lrel[290]['pdb'][0], 1 )} and {pct( lrel[290]['pdb'][1], 1 )}. \
{OCLIMAX[0].upper()}{OCLIMAX[1:]} ends at {ltop:.2f} THz, \
{pct( -lrel[290]['old'][1], 1 )[1:]} below that LO frequency."

[[plot.data]]
literature = "reid1970_nabr"

[[plot.data]]
literature = "lowndes1969_nabr"

[[plot.data]]
literature = "reid1970_nabr_sound"

[[plot.data]]
literature = "reid1970_nabr_model_ii"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings \
by eigenvector overlap: the largest second difference along a branch is \
{n['d2']['reid']:.3f} THz, and the curves were checked by eye."
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp22916_nabr"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings \
by eigenvector overlap (phonopy): the largest second difference along a \
branch is {n['d2']['pdb']:.3f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_pdb}"

[[plot.data]]
literature = "materialsproject_mp22916_nabr"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through crossings \
by eigenvector overlap (phonopy): the largest second difference along a \
branch is {n['d2']['mp']:.3f} THz, and the curves were checked by eye."
vdos_of_datafile = "{fn_mp}"
extra = true
'''

def main():
    structures()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_msd()
    plot_xs()
    plot_epithermal()
    plot_dispersion()
    summary()
    datalib()

if __name__ == '__main__':
    main()
