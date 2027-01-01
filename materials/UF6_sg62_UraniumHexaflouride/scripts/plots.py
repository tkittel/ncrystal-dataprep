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

# Plots for the README: Bragg cross sections of the structures compared and
# U-F distances, VDOS curves, heat capacity and entropy against Brickwedde
# et al. 1948, msd against the displacements measured by neutron
# diffraction (Levy et al. 1976 at 293K, Levy et al. 1983 at 77K),
# zone-centre energies against the Raman spectrum of Bernstein and Meredith
# 1977, total cross sections of the file of NCrystal and of the proposed
# one, and the total cross section of natural uranium in EXFOR against the
# element data of NCrystal. Also a check of the uij with independent
# structure factors, and the files for ncrystal-datalib: validation plots,
# the data of the publications and phonondb, and the data file with the
# phonondb curves.

import json
import math

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fractions

from ncdataprep import compare, matutils, plots, review

name = 'UF6'
elements = ( 'U', 'F' )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
PROP = compare.proposed( 'VDOS of NCrystal 4.4.6, uij of Levy 1976' )
ALT = compare.candidate( 'phonondb (mp-2275, PBEsol), unstable' )
R = compare.R
THZ_INVCM = 33.35641 # cm^-1 per THz
INVCM_MEV = 0.12398419843 # meV per cm^-1
B2U = 1 / ( 8 * np.pi**2 )
# Sites of the data file (positions of COD 1008004, z+1 for F(1) and F(4)):
positions = { 'U' : ( 0.1295, 0.25, 0.0799 ), 'F(1)' : ( 0.0126, 0.25, 0.7711 ),
              'F(2)' : ( 0.2471, 0.25, 0.3895 ),
              'F(3)' : ( 0.0143, 0.0947, 0.2378 ),
              'F(4)' : ( 0.2443, 0.0937, 0.924 ) }
mult = { 'U' : 4, 'F(1)' : 4, 'F(2)' : 4, 'F(3)' : 8, 'F(4)' : 8 }

def prop_file():
    return matutils.subdir( 'output' ) / fn

def alt_file():
    return matutils.subdir( 'output' ) / fn.replace( '.ncmat',
                                                     '_phonondb.ncmat' )

def old_file():
    return matutils.subdir( 'input' ) / fn

def dyn():
    # (label, file) of the VDOS curves compared (the proposed file has those
    # of the file of NCrystal).
    return ( ( PROP, prop_file() ), ( ALT, alt_file() ) )

def pct( x, digits = 0 ):
    v = round( 100 * x, digits )
    return f'{v:+.{digits}f}%' if v else '0%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

# ---------------------------------------------------------------- structure

def structures():
    inp = matutils.subdir( 'input' )
    n = review.load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'NCrystal 4.4.6 file (COD 1008004)', n, '-' ),
            ( 'proposed file (uij of Levy 1976)',
              review.load( prop_file(), ';comp=bragg' ), '-' ) ]
    for lbl, f in ( ( 'COD 1522029 (Taylor 1975, powder, 293K)',
                      'cod_1522029.cif' ),
                    ( 'COD 1008211 (Levy 1983, powder, 77K)',
                      'cod_1008211.cif' ),
                    ( 'mp-2275 (relaxed)', 'mp-2275.cif' ) ):
        out.append( ( lbl, plots.bragg_from_cif( inp / f, n.info ),
                      '--' if lbl.startswith( 'mp-' ) else ':' ) )
    return out

WL = np.linspace( 0.5, 12.0, 1151 )

def bragg_rms( structs, i, j, wl = WL ):
    a = structs[i][1].scatter.xsect( wl = wl )
    b = structs[j][1].scatter.xsect( wl = wl )
    return float( np.sqrt( np.mean( ( b - a )**2 ) ) / np.mean( a ) )

# ----------------------------------------------------------------- dynamics

def vdos():
    E, g = review.read_curves( matutils.subdir( 'output' )
                               / 'vdos_phonondb.txt' )
    review.plot_vdos( [
        ( PROP, { e : compare.full_vdos( prop_file(), e )
                  for e in elements } ),
        ( ALT, { e : ( E, g[e] ) for e in elements } ) ], fractions, 0.09 )

def webbook():
    return json.loads( ( matutils.subdir( 'input' )
                         / 'webbook_uf6_vibrations.json' ).read_text() )

def cv_bound( T ):
    # Upper bound of the harmonic Cv (J/(K mol UF6)) with the internal modes
    # of the gas molecule (NIST Chemistry WebBook): their Cv, plus 6R for
    # the six external modes (translations and librations) per molecule.
    out = []
    for t in np.atleast_1d( T ):
        c = 0.0
        for m in webbook():
            x = m['wavenumber_invcm'] * INVCM_MEV / ( 1e3 * compare.KB * t )
            c += m['degeneracy'] * x**2 * math.exp( -x ) / ( -math.expm1( -x )
                                                             )**2
        out.append( R * ( c + 6 ) )
    return np.array( out )

def cv7( f, T ):
    return 7 * compare.cv_file( f, T )

def s7( f, T ):
    return 7 * compare.entropy_file( f, T )

def thermo_numbers():
    # Cv/Cp-1 and S/S_meas-1 of the candidates at the temperatures of
    # Brickwedde et al. 1948, the bound of Cv, and the end of the heat
    # capacity plot: the first temperature where Cp exceeds the bound by
    # more than the candidates differ.
    T, cp, S = produce.brickwedde1948()
    c = { lbl : cv7( f, T ) for lbl, f in dyn() }
    s = { lbl : s7( f, T ) for lbl, f in dyn() }
    b = cv_bound( T )
    diff = np.abs( c[PROP] - c[ALT] )
    k = next( i for i in range( len( T ) ) if cp[i] - b[i] > diff[i] )
    return T, cp, S, c, s, b, float( T[k] )

def thermo():
    T, cp, S, c, s, b, tend = thermo_numbers()
    compare.plot_thermo( list( dyn() ), T, cp / 7, S / 7,
                         'Brickwedde 1948', 337.2 )
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    Tc = np.linspace( 5, 337, 300 )
    for ( lbl, f ), st in zip( dyn(), compare.styles( [ lb for lb, _
                                                        in dyn() ] ),
                               strict = True ):
        ax.plot( Tc, cv7( f, Tc ), label = f'Cv, {lbl}', **st )
    ax.plot( Tc, cv_bound( Tc ), 'k:', lw = 1, label = 'Cv of the internal'
             ' modes of the molecule (gas, NIST WebBook) + 6R' )
    ax.plot( T, cp, 'ko', ms = 3, mfc = 'none',
             label = compare.measured( 'Cp, Brickwedde 1948' ) )
    ax.axvline( tend, color = '0.6', lw = 0.8 )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Heat capacity [J/(K mol UF6)]' )
    ax.set_xlim( 0, 337 )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity_bound.svg' )
    for t in ( 20, 30, 50, 80, 100, 150, 200, 298.16 ):
        i = list( T ).index( t )
        print( f'{t:g}K: Cp {cp[i]:.2f}, S {S[i]:.2f} J/(K mol UF6), bound'
               f' of Cv {b[i]:.2f}, ' + ', '.join(
                   f'{lbl}: Cv {c[lbl][i]:.2f}'
                   f' ({pct( c[lbl][i] / cp[i] - 1, 1 )}),'
                   f' S {s[lbl][i]:.2f} ({pct( s[lbl][i] / S[i] - 1, 1 )})'
                   for lbl, _ in dyn() ) )
    print( f'Heat capacity plot ends at {tend:g}K' )

def levy1983():
    # Ueq (Aa^2) of U and F at 77K from the isotropic B of Levy et al. 1983.
    r = produce.table( 'levy1983_table4b.csv' )[0]
    return { 'U' : B2U * produce.value( r['B_M'] ),
             'F' : B2U * produce.value( r['B_F'] ) }

# Overall B (Aa^2, with esd) of the neutron powder refinements of Taylor and
# Wilson 1975 at 293 and 193K (Table II, p. 380, where the unit is printed
# as Aa), and the scattering lengths (fm) used there (p. 380).
TW1975 = { 293 : ( 3.2, 0.2 ), 193 : ( 1.9, 0.1 ) }
B_TW = { 'U' : 8.5, 'F' : 5.5 }

def taylor1975():
    # The overall B of Taylor and Wilson 1975 as Ueq, against msd of the
    # curves and Ueq of Levy et al. 1976 averaged over a molecule with the
    # weights b^2 of its atoms (as a common B fitted to neutron intensities
    # roughly is): {T: (Ueq, esd, {label: msd})} and the Levy 1976 mean.
    w = { 'U' : B_TW['U']**2, 'F' : 6 * B_TW['F']**2 }
    def mean( u ):
        return sum( w[e] * u[e] for e in w ) / sum( w.values() )
    out = {}
    for t, ( b, eb ) in TW1975.items():
        out[t] = ( B2U * b, B2U * eb, { lbl : mean( review.msd_at( f, t ) )
                                        for lbl, f in dyn() } )
        print( f'Taylor and Wilson 1975, {t}K: B {b}({round( 10 * eb )}) as'
               f' Ueq {out[t][0]:.4f}({round( 1e4 * out[t][1] )}), curves'
               ' (b^2-weighted): ' + ', '.join(
                   f'{lbl} {v:.4f} ({pct( v / out[t][0] - 1 )})'
                   for lbl, v in out[t][2].items() ) )
    levy = mean( produce.ueq_levy1976() )
    r = out[193][0] / out[293][0]
    er = r * math.hypot( TW1975[193][1] / TW1975[193][0],
                         TW1975[293][1] / TW1975[293][0] )
    print( f'Levy 1976 (b^2-weighted): {levy:.4f},'
           f' Taylor and Wilson 293K {pct( out[293][0] / levy - 1 )} from it.'
           f' 193K/293K: measured {r:.3f}({round( 1e3 * er )}), curves '
           + ', '.join( f'{lbl} {out[193][2][lbl] / out[293][2][lbl]:.3f}'
                        for lbl in out[293][2] ) )
    return out, levy

def e2_share( cut = None, T = 293.15 ):
    # {label: {element: (e0, share)}}: share of the msd at T (weight
    # coth(E/2kT)/E) from below e0 (the start of the grid, where NCrystal
    # extends the curves as E^2, or cut).
    out = {}
    for lbl, f in dyn():
        info = NC.createInfo( str( f ) )
        out[lbl] = {}
        for di in info.dyninfos:
            e = di.atomData.displayLabel()
            e0 = cut or di.vdosOrigEgrid()[0]
            E, g = compare.full_vdos( f, e )
            w = E > 0
            m = np.zeros_like( E )
            m[w] = g[w] / E[w] / np.tanh( E[w] / ( 2 * compare.KB * T ) )
            lo = np.less_equal( E, e0 )
            out[lbl][e] = ( e0, float( np.trapezoid( m[lo], E[lo] )
                                       / np.trapezoid( m, E ) ) )
        print( f'{lbl}: share of the msd at {T:g}K below ' + ', '.join(
            f'{1e3 * e0:.1f} meV {e} {r:.1%}'
            for e, ( e0, r ) in out[lbl].items() ) )
    return out

def e2_law():
    # The phonopy curves of the later phonondb entry below 3 meV against an
    # E^2 law through their value at 3 meV: {element: [(E, ratio)]} at 1.5,
    # 2 and 2.5 meV (below 1.5 meV the broadening of 0.08 THz dominates).
    E, g = review.read_curves( matutils.subdir( 'output' )
                               / 'vdos_phonondb.txt' )
    def at( e, x ):
        return float( np.interp( x, E, g[e] ) ) / x**2
    out = { e : [ ( x, at( e, x ) / at( e, 0.003 ) )
                  for x in ( 0.0015, 0.002, 0.0025 ) ] for e in elements }
    for e, v in out.items():
        print( f'{e}: phonondb VDOS / E^2 law through 3 meV: ' + ', '.join(
            f'{1e3 * x:g} meV {r:.2f}' for x, r in v ) )
    return out

def measured():
    out = [ ( compare.measured( 'Levy 1976, single crystal, 293K (Ueq)' ),
              293, produce.ueq_levy1976() ),
            ( compare.measured( 'Levy 1983, powder, 77K (B)' ), 77,
              levy1983() ) ]
    for lbl, _, u in out:
        print( f'{lbl}: ' + ', '.join( f'{e} {v:.4f}' for e, v in u.items() )
               + ' Aa^2' )
    return out

def phonopy_msd():
    p = review.phonopy_results()
    return [ ( 'phonopy, phonondb, modes above 0.05 THz', 293,
               { e : v['msd'] for e, v in p['elements'].items() } ),
             ( 'phonopy, phonondb, modes above 0.2 THz', 293,
               p['msd_freq_min_0.2THz'] ) ]

def msd_numbers():
    m = { lbl : { t : review.msd_at( f, t ) for t in ( 77, 293 ) }
          for lbl, f in dyn() }
    for lbl, v in m.items():
        print( f'{lbl}: msd ' + ', '.join(
            f'{t}K ' + ' '.join( f'{e} {x:.4f}' for e, x in v[t].items() )
            for t in v ) + ' Aa^2' )
    return m

def uij_shapes():
    # Anisotropy and principal axes of the uij of Levy et al. 1976 and of
    # phonopy (phonondb, modes above 0.05 THz, in the setting of the data
    # file), site by site. In the orthorhombic cell the uij are those of the
    # cartesian axes.
    ph = review.phonopy_results()['sites']
    keys = { 'U' : 'U1', 'F(1)' : 'F1', 'F(2)' : 'F2', 'F(3)' : 'F3',
             'F(4)' : 'F4' }
    def mat( u ):
        return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                           [ u[4], u[5], u[2] ] ] )
    out = {}
    for lbl, ( _, u ) in produce.levy1976().items():
        wl, vl = np.linalg.eigh( mat( u ) )
        wp, vp = np.linalg.eigh( mat( ph[keys[lbl]]['uij'] ) )
        ang = math.degrees( math.acos( min( 1.0, abs( float(
            vl[:, 0] @ vp[:, 0] ) ) ) ) )
        out[lbl] = { 'levy' : matutils.anisotropy( wl ),
                     'phonopy' : matutils.anisotropy( wp ), 'angle' : ang,
                     'rms' : np.sqrt( wl ) }
        print( f'{lbl}: anisotropy Levy 1976 {out[lbl]["levy"]:.3f}, phonopy'
               f' {out[lbl]["phonopy"]:.3f}, rms along the principal axes'
               ' (Levy) ' + ' '.join( f'{x:.3f}' for x in out[lbl]['rms'] )
               + f' Aa, smallest axes {ang:.0f} deg apart' )
    return out

def uij_checks():
    # The uij of Table 3 of Levy et al. 1976 against their Table 6 (rms
    # displacements along the principal axes), and the orientation of the
    # smallest axis of each F site against its U-F bond (from the positions
    # of the data file, all U of the cell and their neighbours).
    abc = np.array( [ produce.cell[k] for k in ( 'a', 'b', 'c' ) ] )
    t6 = produce.table( 'levy1976_table6.csv' )
    info = review.load( prop_file() ).info
    upos = [ np.array( pos ) for ai in info.atominfos
             if ai.atomData.elementName() == 'U' for pos in ai.positions ]
    shifts = [ np.array( ( i, j, k ) ) for i in ( -1, 0, 1 )
               for j in ( -1, 0, 1 ) for k in ( -1, 0, 1 ) ]
    worst = 0.0
    for lbl, ( pos, u ) in produce.levy1976().items():
        m = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                        [ u[4], u[5], u[2] ] ] )
        w, v = np.linalg.eigh( m )
        rms = np.sqrt( w )
        tab = sorted( float( r['rms'] ) for r in t6 if r['atom'] == lbl )
        worst = max( worst, float( np.abs( rms - tab ).max() ) )
        txt = ( f'{lbl}: rms along the principal axes from Table 3 '
                + ' '.join( f'{x:.4f}' for x in rms ) + ', Table 6 '
                + ' '.join( f'{x:.3f}' for x in tab ) )
        if lbl != 'U':
            f = np.array( pos ) % 1.0
            d = min( ( ( up + sh - f ) * abc for up in upos for sh in shifts ),
                     key = np.linalg.norm )
            ang = math.degrees( math.acos( min( 1.0, abs( float(
                v[:, 0] @ d ) ) / np.linalg.norm( d ) ) ) )
            r = math.sqrt( float( d @ m @ d ) ) / np.linalg.norm( d )
            txt += ( f', U-F {np.linalg.norm( d ):.3f} Aa, smallest axis'
                     f' {ang:.1f} deg from the bond, rms along the bond'
                     f' {r:.3f} Aa' )
        print( txt )
    print( f'Largest difference of the rms displacements to Table 6:'
           f' {worst:.4f} Aa' )

# ---------------------------------------------------------- zone centre

def raman():
    # Stokes shifts (cm^-1) of the Raman spectrum of Bernstein and Meredith
    # 1977 at 77K: external modes (below 120 cm^-1) and internal ones.
    v = [ float( r['shift_invcm'] ) for r in
          produce.table( 'bernstein1977_table4.csv' ) ]
    return [ x for x in v if x < 120 ], [ x for x in v if x >= 120 ]

def zone_centre():
    # Modes of phonondb at the zone centre (cm^-1, representation): Raman
    # active external modes, and all external ones (without the acoustic).
    zc = review.phonopy_results()['zone_centre']
    modes = [ ( m['frequency_THz'] * THZ_INVCM, m['irrep'] ) for m in zc ]
    ext = modes[3:24]
    ram = [ f for f, r in ext if r in ( 'Ag', 'B1g', 'B2g', 'B3g' ) ]
    ram_int = [ f for f, r in modes[24:] if r in ( 'Ag', 'B1g', 'B2g',
                                                   'B3g' ) ]
    return ram, ext, ram_int

def zone_centre_plot():
    ext_m, int_m = raman()
    ram, ext, ram_int = zone_centre()
    print( 'Raman, external modes at 77K (Bernstein 1977): ' + ' '.join(
        f'{x:g}' for x in ext_m ) + ' cm^-1' )
    print( 'phonondb, Raman active external modes: ' + ' '.join(
        f'{x:.1f}' for x in ram ) + ' cm^-1' )
    print( f'  lowest and highest, measured/calculated:'
           f' {ext_m[0] / ram[0]:.3f} {ext_m[-1] / ram[-1]:.3f}, means'
           f' {np.mean( ext_m ):.1f} and {np.mean( ram ):.1f} cm^-1' )
    print( 'Raman, lines above 120 cm^-1 at 77K: ' + ' '.join(
        f'{x:g}' for x in int_m ) + ' cm^-1' )
    print( 'phonondb, Raman active internal modes: ' + ' '.join(
        f'{x:.1f}' for x in ram_int ) + ' cm^-1' )
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 2.6 ), layout = 'constrained' )
    for x in ext_m:
        ax.plot( [ x, x ], [ 0.55, 0.95 ], 'k-', lw = 1.2 )
    for f, r in ext:
        g = r.endswith( 'g' )
        ax.plot( [ f, f ], [ 0.05, 0.45 ], '-', lw = 1.2 if g else 0.6,
                 color = 'C3' if g else '0.6' )
    ax.set_yticks( [ 0.25, 0.75 ] )
    ax.set_yticklabels( [ 'phonondb\n(red: Raman active)',
                          'Raman, 77K\n(Bernstein 1977)' ], fontsize = 7 )
    ax.set_xlabel( 'Wavenumber [1/cm]' )
    ax.set_xlim( 0, 120 )
    ax.set_ylim( 0, 1 )
    ax.set_title( 'External (lattice) modes of UF6 at the zone centre',
                  loc = 'left' )
    plots.save( fig, 'zone_centre.svg' )

# ----------------------------------------------------- cross sections

def xs():
    review.plot_xs( [ ( OLD, old_file(), '--' ), ( PROP, prop_file(), '-' ) ],
                    ( 293.15, 77 ) )

def xs_numbers():
    # Effect of the uij on the cross sections: mean relative difference of
    # the proposed file to the file of NCrystal from 0.5 to 12 Aa, for the
    # Bragg part, the rest, and the total.
    wl = np.linspace( 0.5, 12.0, 1151 )
    for T in ( 293.15, 77 ):
        for comp, lbl in ( ( ';comp=bragg', 'Bragg' ),
                           ( ';comp=inelas,incoh_elas,sans', 'without Bragg' ),
                           ( '', 'total' ) ):
            a, b = ( review.load( f, comp, T ).scatter.xsect(
                wl = wl ) for f in ( old_file(), prop_file() ) )
            sel = a > 0
            d = ( b[sel] - a[sel] ) / a[sel]
            print( f'{T:g}K, {lbl}: proposed against NCrystal 4.4.6, mean'
                   f' {np.mean( d ):+.2%}, from {d.min():+.2%} to'
                   f' {d.max():+.2%} (0.5-{wl[sel][-1]:.1f} Aa)' )

def isotropic_u():
    # Effect of the uij of U alone: the proposed file with U isotropic,
    # Bragg cross sections at 293K.
    text = prop_file().read_text().splitlines()
    text = [ ln.split( ' uij ' )[0] if ln.startswith( '  U ' ) else ln
             for ln in text ]
    NC.registerInMemoryFileData( 'uf6_isotropic_u.ncmat',
                                 '\n'.join( text ) + '\n' )
    wl = np.linspace( 0.5, 12.0, 1151 )
    a = review.load( prop_file(), ';comp=bragg' ).scatter.xsect( wl = wl )
    b = review.load( 'uf6_isotropic_u.ncmat', ';comp=bragg' ).scatter.xsect(
        wl = wl )
    d = np.abs( b[a > 0] / a[a > 0] - 1 )
    print( f'Bragg cross sections with U isotropic: mean |difference|'
           f' {d.mean():.2%}, largest {d.max():.2%}' )

def uranium_exfor():
    # Total cross section of natural uranium in EXFOR from 0.1 to 2.2 eV
    # (below the resonance of U-238 at 6.67 eV) against free U atoms of the
    # element data of NCrystal (bound cross section times (A/(A+1))^2, and
    # absorption as 1/v).
    ad = NC.atomDB( 'U' )
    A = ad.averageMassAMU() / 1.00866491595
    out = {}
    for s in ( '21070003', '12386002', '30636002' ):
        E, xs_, _ = compare.exfor( s )
        sel = ( E >= 0.1 ) & ( E <= 2.2 )
        free = ad.scatteringXS() * ( A / ( A + 1 ) )**2 \
            + ad.captureXS() * np.sqrt( 0.0253 / E[sel] )
        r = np.asarray( xs_, dtype = float )[sel] / free
        out[s] = ( float( r.mean() ), float( r.std() ), int( sel.sum() ) )
        print( f'EXFOR {s}: measured / NCrystal (free U) from 0.1 to 2.2 eV:'
               f' {r.mean():.3f} (scatter {r.std():.3f}, {sel.sum()} points)' )
    return out

def same_curves():
    # Agreement of the VDOS curves of the file and of the later phonondb
    # entry above 5 meV (both normalised there): the largest difference of
    # their cumulative integrals, per element.
    E, g = review.read_curves( matutils.subdir( 'output' )
                               / 'vdos_phonondb.txt' )
    out = {}
    for e in elements:
        x, y = compare.full_vdos( prop_file(), e )
        grid = np.linspace( 0.005, 0.085, 801 )
        a = np.interp( grid, x, y, right = 0.0 )
        b = np.interp( grid, E, g[e], right = 0.0 )
        ca, cb = np.cumsum( a ), np.cumsum( b )
        out[e] = float( np.abs( ca / ca[-1] - cb / cb[-1] ).max() )
        print( f'{e}: VDOS of the file against phonondb above 5 meV, largest'
               f' difference of the cumulative curves {out[e]:.3f}' )
    return out

# ------------------------------------------------------- ncrystal-datalib

def site_ueq():
    return { lbl : sum( u[:3] ) / 3
             for lbl, ( _, u ) in produce.levy1976().items() }

def uij_err():
    # Uncertainties of the uij of Levy et al. 1976 (from those of beta).
    abc = ( produce.cell['a'], produce.cell['b'], produce.cell['c'] )
    ij = ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) )
    out = {}
    for r in produce.table( 'levy1976_table3.csv' ):
        e = []
        for k, ( i, j ) in zip( ( 'b11', 'b22', 'b33', 'b12', 'b13',
                                  'b23' ), ij, strict = True ):
            s = r[k]
            if '(' not in s:
                e.append( 0.0 )
                continue
            v = s.split( '(' )[0].replace( ' ', '' )
            dec = len( v.split( '.' )[1] ) if '.' in v else 0
            err = float( s.split( '(' )[1].rstrip( ')' ) ) * 10**-dec
            e.append( err * 1e-4 * abc[i] * abc[j] / ( 2 * math.pi**2 ) )
        out[r['atom']] = e
    return out

def ueq_err():
    # Uncertainty of the Ueq per element (sites averaged by multiplicity).
    err = uij_err()
    out = {}
    for e in elements:
        lbls = [ lbl for lbl in mult if produce.labels[lbl] == e ]
        w = sum( mult[lbl] for lbl in lbls )
        out[e] = math.sqrt( sum( ( mult[lbl] / w * math.sqrt(
            sum( x * x for x in err[lbl][:3] ) ) / 3 )**2
                                 for lbl in lbls ) )
    return out

components = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )

def site_id( lbl ):
    return lbl.lower().replace( '(', '' ).replace( ')', '' )

def validation():
    T, cp, S, c, s, b, tend = thermo_numbers()
    i = { t : list( T ).index( t ) for t in ( 20, 50, 100, 200, 298.16 ) }
    def dc( lbl, t ):
        return pct( c[lbl][i[t]] / cp[i[t]] - 1 )
    def ds( lbl, t ):
        return pct( s[lbl][i[t]] / S[i[t]] - 1, 1 )
    over = { lbl : max( [ t for t, x, y in zip( T, c[lbl], cp, strict = True )
                          if x > y ] ) for lbl in c }
    ueq = produce.ueq_levy1976()
    l83 = levy1983()
    m = msd_numbers()
    p = review.phonopy_results()
    v0 = produce.cell['a'] * produce.cell['b'] * produce.cell['c']
    vol = p['phonopy_volume'] / v0 - 1
    ext_m, _ = raman()
    ram, _, _ = zone_centre()
    sh = uij_shapes()
    su = site_ueq()
    lowT = ( 'The crystal contracts on cooling (its volume is 7% smaller at'
             ' 77 K than at 293 K) and its lattice modes stiffen, while the'
             ' VDOS describes the crystal near room temperature.' )
    alt_reason = (
        'VDOS from the PBEsol phonon calculation of mp-2275 in phonondb,'
        f' made at its relaxed cell ({vol:.1%} larger in volume than measured'
        f' at 293 K), with {p["n_imaginary"]} imaginary modes on a mesh of '
        + 'x'.join( str( n ) for n in p['mesh'] ) + ' (left out, the lowest'
        f' at {p["min_frequency_THz"]:.2f} THz). Its mean squared'
        f' displacements at 293 K are {m[ALT][293]["U"]:.4f} (U) and'
        f' {m[ALT][293]["F"]:.4f} Aa^2 (F),'
        f' {pct( m[ALT][293]["U"] / ueq["U"] - 1 )} and'
        f' {pct( m[ALT][293]["F"] / ueq["F"] - 1 )} from the Ueq of Levy et'
        f' al. 1976 ({fn}: {pct( m[PROP][293]["U"] / ueq["U"] - 1 )} and'
        f' {pct( m[PROP][293]["F"] / ueq["F"] - 1 )}). Its harmonic entropy'
        f' is {ds( ALT, 298.16 )} from the measured one at 298.16 K ({fn}:'
        f' {ds( PROP, 298.16 )}), and its harmonic heat capacity exceeds the'
        f' measured Cp up to {over[ALT]:g} K, by {dc( ALT, 20 )} at 20 K'
        f' ({fn}: up to {over[PROP]:g} K, {dc( PROP, 20 )} at 20 K). Its'
        f' Raman active lattice modes at the zone centre, {ram[0]:.1f} to'
        f' {ram[-1]:.1f} cm^-1, are below those measured at 77 K,'
        f' {ext_m[0]:g} to {ext_m[-1]:g} cm^-1.' )
    cp_comment = (
        'Brickwedde et al. 1948 (adiabatic calorimetry from 14 K, tabulated'
        ' from 20 K, heat capacity under the saturated vapour). The harmonic'
        f' Cv of {fn} is {dc( PROP, 20 )}, {dc( PROP, 50 )} and'
        f' {dc( PROP, 100 )} from Cp at 20, 50 and 100 K, and above Cp up to'
        f' {over[PROP]:g} K. {lowT} The calculation of phonondb gives'
        f' {dc( ALT, 20 )}, {dc( ALT, 50 )} and {dc( ALT, 100 )}. Above'
        f' {tend:g} K the measured Cp exceeds the harmonic Cv of the internal'
        ' modes of the molecule (gas, NIST Chemistry WebBook) plus 6R for'
        ' the lattice modes, an upper bound of any harmonic Cv, by more than'
        ' the two calculations differ, so the plot ends there. At 298.16 K'
        f' Cp exceeds that bound by {cp[i[298.16]] - b[i[298.16]]:.1f}'
        ' J/(K mol UF6), by thermal expansion and anharmonicity.' )
    s_comment = (
        'Brickwedde et al. 1948, from the integrated heat capacity. The'
        f' harmonic entropy of {fn} is {ds( PROP, 20 )}, {ds( PROP, 100 )},'
        f' {ds( PROP, 200 )} and {ds( PROP, 298.16 )} from it at 20, 100,'
        ' 200 and 298.16 K, that of the calculation of phonondb'
        f' {ds( ALT, 20 )}, {ds( ALT, 100 )}, {ds( ALT, 200 )} and'
        f' {ds( ALT, 298.16 )}. The measured entropy at a temperature'
        ' reflects the phonon energies of the crystal at that temperature:'
        ' near room temperature it is close to that of the curves of the'
        ' data file, below about 100 K it shows the stiffer lattice modes'
        ' of the colder crystal.' )
    ee = ueq_err()
    tail = e2_share()
    tail3 = e2_share( 0.003 )
    tw, _ = taylor1975()
    def msd_comment( e ):
        return (
            f'Ueq of {e} from the anisotropic displacements measured by'
            ' single crystal neutron diffraction at 293 K (Levy et al. 1976,'
            f' corrected for extinction): {ueq[e]:.4f}({round( 1e4 * ee[e] )})'
            f' Aa^2. {fn} gives {m[PROP][293][e]:.4f} Aa^2 at 293 K'
            f' ({pct( m[PROP][293][e] / ueq[e] - 1 )}), the calculation of'
            f' phonondb {m[ALT][293][e]:.4f} Aa^2'
            f' ({pct( m[ALT][293][e] / ueq[e] - 1 )}). NCrystal extends the'
            f' curves below the start of their grid as E^2: below'
            f' {1e3 * tail[PROP][e][0]:.1f} meV this part gives'
            f' {tail[PROP][e][1]:.0%} of the msd of {e} at 293 K for {fn},'
            f' below {1e3 * tail[ALT][e][0]:.1f} meV'
            f' {tail[ALT][e][1]:.0%} for phonondb ({tail3[ALT][e][1]:.0%}'
            f' below 3 meV). Above {1e3 * tail[PROP][e][0]:.1f} meV the'
            ' curves of'
            f' {fn} give {( 1 - tail[PROP][e][1] ) * m[PROP][293][e]:.4f}'
            ' Aa^2,'
            f' {( 1 - tail[PROP][e][1] ) * m[PROP][293][e] / ueq[e]:.0%} of'
            ' the Ueq, so their agreement with it depends on the assumed'
            ' part, which no measurement here tests. On request: the'
            ' isotropic B of a neutron powder profile refinement at 77 K'
            f' (Levy et al. 1983), {l83[e]:.4f} Aa^2 as Ueq, against'
            f' {m[PROP][77][e]:.4f} Aa^2 from {fn}. Not shown: the overall'
            ' B of the neutron powder refinements of Taylor and Wilson 1975,'
            f' {tw[293][0]:.4f} and {tw[193][0]:.4f} Aa^2 as Ueq at 293 and'
            ' 193 K, one B for all atoms, from a data set with preferred'
            ' orientation at 293 K.' )
    def uij_comment( lbl ):
        e = produce.labels[lbl]
        r = sh[lbl]['rms']
        return (
            f'Anisotropic displacements of the {lbl} site (at '
            + ', '.join( f'{x:g}' for x in positions[lbl] ) + ') measured by'
            ' single crystal neutron diffraction at 293 K (Levy et al. 1976).'
            f' {fn} has their shape, scaled to the mean squared displacement'
            f' of {e}: at 293 K its components are'
            f' {pct( m[PROP][293][e] / su[lbl] - 1 )} from the measured ones.'
            ' Measured root mean square displacements along the principal'
            f' axes: {r[0]:.3f}, {r[1]:.3f} and {r[2]:.3f} Aa'
            + ( ', the smallest along the U-F bond.' if e == 'F' else '.' ) )
    datafile = f'''\
[[datafile]]
file = "{alt_file().name}"
label = "phonondb (PBEsol)"
reason = {q( alt_reason )}
extra = true

'''
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment( e ) )}
xmin = 5
xmax = 330

[[plot.data]]
literature = "levy1976_uf6_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "levy1983_uf6_{e.lower()}"
element = "{e}"
note = "powder, isotropic B"
extra = true

''' for e in elements )
    def nshown( lbl ):
        u = produce.levy1976()[lbl][1]
        return 2 * sum( 1 for x in u if x != 0 )
    plots_uij = ''.join( f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {lbl}"
cfg = [""]
comment = {q( uij_comment( lbl ) )}
xmin = 5
xmax = 330
''' + ( f'''max_shown = {nshown( lbl )}
max_shown_reason = "A curve and a measured value for each of the \
{nshown( lbl ) // 2} independent components of the uij of the site."
''' if nshown( lbl ) > 6 else '' ) + f'''
[[plot.data]]
literature = "levy1976_uf6_uij_{site_id( lbl )}"

''' for lbl in positions )
    disp_comment = (
        'Raman lines of a UF6 crystal at 77 K below 120 cm^-1 (Bernstein and'
        f' Meredith 1977), {len( ext_m )} of the 12 Raman active lattice'
        ' modes, against the lattice branches of the calculation of'
        f' phonondb (mp-2275, PBEsol, at a cell {vol:.1%} larger in volume'
        ' than measured at 293 K and 11% larger than at 77 K), imaginary'
        ' frequencies left out. Its Raman active lattice modes at the zone'
        f' centre lie from {ram[0]:.1f} to {ram[-1]:.1f} cm^-1, the measured'
        f' ones from {ext_m[0]:g} to {ext_m[-1]:g} cm^-1 (mean'
        f' {pct( np.mean( ext_m ) / np.mean( ram ) - 1 )} above that of the'
        ' calculated ones). The phonon spectra of'
        f' {fn} come from an earlier version of the same calculation.' )
    return f'''\
# Validation of {fn} against the heat capacity
# and entropy of Brickwedde et al. 1948, the displacements of U and F from
# neutron diffraction (Levy et al. 1976 and 1983) and the Raman spectrum of
# Bernstein and Meredith 1977.

{datafile}[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = {tend:g}

[[plot.data]]
literature = "brickwedde1948_uf6"
divide_by = 7
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 337

[[plot.data]]
literature = "brickwedde1948_uf6_entropy"
divide_by = 7
gamma = [0, 0]

{plots_msd}{plots_uij}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of UF6 was found. The \
energies of the lattice modes at the zone centre measured by Raman \
scattering are in the dispersion plot."

[[plot]]
kind = "dispersion"
title = "lattice modes"
directions = ["Gamma-X", "Gamma-Y", "Gamma-Z"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "bernstein1977_uf6"

[[plot.data]]
literature = "togo_phonondb_mp2275_uf6"
vdos_of_datafile = "{alt_file().name}"
'''

def datalib():
    compare.export_validation( fn, validation() )
    compare.export_datafile( alt_file().name )
    T, cp, S = produce.brickwedde1948()
    bref = { 'authors' : [ 'F.G.Brickwedde', 'H.J.Hoge', 'R.B.Scott' ],
             'title' : 'The low temperature heat capacities, enthalpies,'
             ' and entropies of UF4 and UF6', 'publication' : 'Journal of'
             ' Chemical Physics 16 (1948) 429-436', 'year' : 1948,
             'doi' : '10.1063/1.1746914' }
    origin = (
        ' of solid UF6 per mol of UF6, from 20 K to the triple point'
        ' (337.212 K), from Table III of the publication: adiabatic'
        ' calorimetry from 14 K, smoothed and tabulated, the heat capacity'
        ' of the condensed phase under its saturated vapour, which for the'
        ' solid equals Cp within the accuracy of about 1%. Converted from'
        ' international to absolute joules (factor 4.1840/4.1833).' )
    compare.export_literature(
        'brickwedde1948_uf6', bref, 'Heat capacity' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : [ round( x, 2 )
                                                  for x in cp ] } ] )
    compare.export_literature(
        'brickwedde1948_uf6_entropy', bref, 'Entropy (integral of Cp/T from'
        ' 0 K, extrapolated below 14 K)' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(),
            's_J_per_K_mol' : [ round( x, 1 ) for x in S ] } ] )
    lref = { 'authors' : [ 'J.H.Levy', 'J.C.Taylor', 'P.W.Wilson' ],
             'title' : 'Structure of fluorides. Part XII. Single-crystal'
             ' neutron diffraction study of uranium hexafluoride at 293 K',
             'publication' : 'Journal of the Chemical Society, Dalton'
             ' Transactions (1976) 219-224', 'year' : 1976,
             'doi' : '10.1039/DT9760000219' }
    ueq, ee = produce.ueq_levy1976(), ueq_err()
    for e in elements:
        compare.export_literature(
            f'levy1976_uf6_{e.lower()}', lref, 'Mean squared displacement'
            f' (Ueq) of {e} in UF6 at 293 K, from single crystal neutron'
            ' diffraction (corrected for absorption and isotropic'
            ' extinction): from the anisotropic thermal parameters (beta) of'
            ' Table 3 of the publication, U_ij = beta_ij a_i a_j / (2 pi^2),'
            + ( ' averaged over the four F sites by multiplicity (4, 4, 8'
                ' and 8).' if e == 'F' else '' ), 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( ueq[e], 5 ) ],
                'msd_err_AA2' : [ round( ee[e], 5 ) ] } ] )
    l83 = produce.table( 'levy1983_table4b.csv' )[0]
    l83ref = { 'authors' : [ 'J.H.Levy', 'J.C.Taylor', 'A.B.Waugh' ],
               'title' : 'Neutron powder structural studies of UF6, MoF6'
               ' and WF6 at 77 K', 'publication' : 'Journal of Fluorine'
               ' Chemistry 23 (1983) 29-36', 'year' : 1983,
               'doi' : '10.1016/S0022-1139(00)81276-2' }
    for e, k in ( ( 'U', 'B_M' ), ( 'F', 'B_F' ) ):
        v = l83[k]
        val = produce.value( v )
        dec = len( v.split( '(' )[0].split( '.' )[1] )
        err = float( v.split( '(' )[1].rstrip( ')' ) ) * 10**-dec
        compare.export_literature(
            f'levy1983_uf6_{e.lower()}', l83ref, 'Isotropic Debye-Waller'
            f' factor B of {e} in UF6 at 77 K, from a profile refinement of'
            ' neutron powder diffraction, Table 4(b) of the publication: one'
            ' B for all F sites.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 77.0 ], 'b_AA2' : [ val ],
                'b_err_AA2' : [ err ] } ] )
    err = uij_err()
    for lbl, ( _, u ) in produce.levy1976().items():
        series = [ { 'site' : produce.labels[lbl],
                     'position' : list( positions[lbl] ), 'component' : c,
                     'temperatures_K' : [ 293.0 ],
                     'uij_AA2' : [ round( x, 5 ) ],
                     'uij_err_AA2' : [ round( de, 5 ) ] }
                   for c, x, de in zip( components, u, err[lbl],
                                        strict = True ) if x != 0 ]
        compare.export_literature(
            f'levy1976_uf6_uij_{site_id( lbl )}', lref, 'Anisotropic'
            f' displacements of the {lbl} site of UF6 at 293 K, from single'
            ' crystal neutron diffraction (corrected for absorption and'
            ' isotropic extinction): the anisotropic thermal parameters'
            ' (beta) of Table 3 of the publication, U_ij = beta_ij a_i a_j /'
            ' (2 pi^2) with the cell of the publication (9.900, 8.962, 5.207'
            ' Aa), at the position of the site in the data file.'
            + ( ' U12 = U23 = 0 by the mirror symmetry of the site.'
                if len( series ) < 6 else '' ), 'uij', series )
    ext_m, _ = raman()
    compare.export_literature(
        'bernstein1977_uf6', { 'authors' : [ 'E.R.Bernstein',
                                             'G.R.Meredith' ],
                               'title' : 'Vibrational spectra of transition'
                               ' metal hexafluoride crystals. I.'
                               ' Orthorhombic MoF6, WF6, and UF6 neat'
                               ' crystals', 'publication' : 'Chemical'
                               ' Physics 24 (1977) 289-299', 'year' : 1977,
                               'doi' : '10.1016/0301-0104(77)85089-1' },
        'Energies of the lattice (external) modes of a UF6 crystal at the'
        ' zone centre, from its Raman spectrum at 77 K: the lines below'
        ' 120 cm^-1 of Table 4 of the publication (7 of the 12 Raman active'
        ' lattice modes, not assigned to representations there).',
        'dispersion', [ { 'temperature_K' : 77.0, 'direction' : 'Gamma',
                          'method' : 'Raman', 'xi' : [ 0.0 ] * len( ext_m ),
                          'wavenumber_invcm' : ext_m } ] )
    p = review.phonopy_results()
    series = []
    for d, v in p['branches'].items():
        xi, f = [], []
        for b in range( 24 ):
            for x, row in zip( v['xi'], v['frequencies_THz'],
                               strict = True ):
                if row[b] >= 0 and not ( x == 0 and b < 3 ):
                    xi.append( x )
                    f.append( row[b] )
        series.append( { 'direction' : d, 'xi' : xi, 'frequency_THz' : f } )
    compare.export_literature(
        'togo_phonondb_mp2275_uf6', { 'authors' : [ 'A.Togo' ], 'title' :
                                      'First-principles phonon calculations'
                                      ' with phonopy and phono3py',
                                      'publication' : 'Journal of the'
                                      ' Physical Society of Japan 92 (2023)'
                                      ' 012001', 'year' : 2023,
                                      'doi' : '10.7566/JPSJ.92.012001' },
        'The 24 lowest phonon branches of UF6 (the lattice modes: three'
        ' translations and three librations of each of the four molecules)'
        ' calculated with phonopy from the force constants of phonondb (A.'
        ' Togo, PBEsol, 1x2x2 supercell, at the relaxed cell, symmetrised),'
        ' entry mp-2275,'
        ' https://mdr.nims.go.jp/datasets/40b2b146-d7c4-4e4a-ae1c-9ab536c801a4,'
        ' along a*, b* and c* of the cell from the zone centre to the zone'
        ' boundary (xi = 1 at 0.5 a* and so on), xi in steps of 0.05, all'
        ' branches of a direction as points in one series, imaginary'
        ' frequencies left out.', 'dispersion', series, calculated = True,
        terms = 'CC-BY-4.0',
        stated_at = 'https://mdr.nims.go.jp/datasets/'
        '40b2b146-d7c4-4e4a-ae1c-9ab536c801a4' )

def main():
    s = structures()
    review.print_distances( s, ( ( 'U', 'F', 6 ), ) )
    review.plot_structures( s, 0, name, wl = WL )
    for k in range( 1, len( s ) ):
        print( f'Bragg cross section of {s[k][0]}: rms difference to'
               f' {s[0][0]} {bragg_rms( s, 0, k ):.1%} (0.5-12 Aa)' )
    review.check_uij( prop_file(), produce.site_list(), produce.hall,
                      lambda el, u: [ u[2], u[1], u[0], u[3], u[4], u[5] ]
                      if el == 'F' else u, 'U11 and U33 of F swapped' )
    uij_shapes()
    uij_checks()
    same_curves()
    e2_law()
    vdos()
    thermo()
    review.plot_msd( list( dyn() ), elements, measured(), phonopy_msd(),
                     tmax = 330 )
    zone_centre_plot()
    xs()
    xs_numbers()
    isotropic_u()
    uranium_exfor()
    datalib()
    review.summary( [ ( OLD, old_file() ), *dyn() ], elements )
    review.phonopy_summary( ( 'phonondb', ) )

if __name__ == '__main__':
    main()
