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


# Plots for the README: Bragg cross sections of the structures compared, VDOS
# curves (of the file, of the shell model of Cowley and Okazaki 1967, of
# phonondb with and without the non-analytic term, of the Materials Project
# phonons), msd against the measured Debye-Waller factor, heat capacity and
# entropy against the calorimetry of Takahashi and Westrum 1965, phonon
# dispersion against the frequencies measured by Cowley and Okazaki, total
# cross sections, and the cross sections of the free elements against EXFOR.
# Also the files for ncrystal-datalib: validation plots, the data they show,
# and the alternative data file.

import csv
import functools
import itertools
import json

import NCrystal as NC
import numpy as np
import shellmodel as sm
from produce import fn, fn_mp, fn_phonondb, phonondb_url, room_msd
from scipy.optimize import brentq

from ncdataprep import compare, matutils, phonons, plots, review

elements = ( 'Tl', 'Br' )
B2MSD = 1 / ( 8 * np.pi**2 )
CAL = 4.184 # J per thermochemical calorie
INVCM = 0.0299792458 # THz per cm^-1
TROOM = 293.0 # room temperature of the Debye-Waller factor
# Lattice parameter (Aa) at 25C, NBS Circular 539 vol. 7 (Swanson, Gilfrich
# and Cook 1957), p. 57, for Cp - Cv with that of the shell model at 100K
# (Cowley and Okazaki 1967, p. 51).
A298 = 3.9850

def table( name ):
    # Rows (dicts of text) of a csv file in input/, comments left out.
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def takahashi():
    # Takahashi and Westrum 1965, Table II: T (K), Cp and S (J/(K mol TlBr)),
    # in order of temperature.
    rows = sorted( table( 'takahashi1965_table2.csv' ),
                   key = lambda r: float( r['T_K'] ) )
    T = np.array( [ float( r['T_K'] ) for r in rows ] )
    cp = CAL * np.array( [ float( r['Cp_cal_per_K_mol'] ) for r in rows ] )
    S = CAL * np.array( [ float( r['S_cal_per_K_mol'] ) for r in rows ] )
    return T, cp, S

def takahashi_err( T ):
    # Probable error of Cp given by Takahashi and Westrum: about 3% at 5 K,
    # 0.5% at 10 K, less than 0.1% above 20 K (taken as 0.1%, interpolated
    # in log T between).
    return np.interp( np.log( T ), np.log( [ 5, 10, 20 ] ),
                      [ 0.03, 0.005, 0.001 ] )

def subhadra():
    # Mean B (Aa^2) of TlBr and its uncertainty, Subhadra and Sirdeshmukh
    # 1978 (Table 1).
    r = next( r for r in table( 'subhadra1978_table1.csv' )
              if r['crystal'] == 'TlBr' )
    return float( r['B_AA2'] ), float( r['B_err_AA2'] )

def lowndes():
    return { int( r['T_K'] ) : r for r in table( 'lowndes1969_tlbr.csv' ) }

def stdlib():
    return matutils.subdir( 'results' ) / fn

def proposed():
    return matutils.subdir( 'output' ) / fn

def pdb():
    return matutils.subdir( 'output' ) / fn_phonondb

def mpfile():
    return matutils.subdir( 'output' ) / fn_mp

def vdos_files():
    return ( ( compare.old( 'phonondb 2018, OCLIMAX' ), stdlib() ),
             ( compare.proposed( 'shell model 14 (Cowley and Okazaki'
                                 ' 1967)' ), proposed() ),
             ( compare.candidate( 'phonondb mp-22875 (with NAC)' ), pdb() ),
             ( compare.candidate( 'Materials Project mp-22875' ),
               mpfile() ) )

def short( lbl ):
    return { 0 : 'file', 1 : 'shell', 2 : 'phonondb', 3 : 'mp' }[
        [ x for x, _ in vdos_files() ].index( lbl ) ]

def plot_structures():
    inp = matutils.subdir( 'input' )
    s = review.structures( proposed(), stdlib(),
                           f'{fn}, NCrystal 4.4.6',
                           [ ( 'COD 9008825 (Wyckoff 1963, a=3.98)',
                               inp / 'cod_9008825.cif', None ),
                             ( 'COD 9008793 (Wyckoff 1963, a=3.97)',
                               inp / 'cod_9008793.cif', None ),
                             ( 'mp-22875 (DFT, a=4.000)',
                               inp / 'mp-22875.cif', None ) ] )
    s[0] = ( 'proposed file (a=3.98)', *s[0][1:] )
    review.print_distances( s, [ ( 'Tl', 'Br', 8 ) ] )
    review.plot_structures( s, 0, 'TlBr' )

def plot_vdos():
    E, nonac = review.read_curves( matutils.subdir( 'output' )
                                   / 'vdos_phonondb_nonac.txt' )
    curves = [ ( lbl, { e : compare.full_vdos( f, e ) for e in elements } )
               for lbl, f in vdos_files() ]
    curves.append( ( compare.candidate( 'phonondb mp-22875 without NAC (as'
                                        ' the file)' ),
                     { e : ( E, nonac[e] ) for e in elements } ) )
    review.plot_vdos( curves, { 'Tl' : 0.5, 'Br' : 0.5 }, 0.016 )
    Em, gm, am = compare.mp_phonon_dos( 22875 )
    for lbl, f in vdos_files():
        tot = sum( 0.5 * np.trapezoid( x * g, x ) for x, g in (
            compare.full_vdos( f, e ) for e in elements ) )
        print( f'{lbl}: mean energy of the total VDOS {1e3 * tot:.2f} meV' )
    print( f'Materials Project mp-22875 phonon DOS (a={am:.4f}): mean energy'
           f' {1e3 * np.trapezoid( Em * gm, Em ):.2f} meV' )

def low_energy():
    # Weight below 2meV, the Debye temperature of the E^2 part below the
    # grid, the share of the msd at 293K from below the grid and below 1meV,
    # and mean energies, per element, of the curves (printed).
    kt = compare.KB * TROOM
    for lbl, f in vdos_files():
        grid = { e : tuple( v[0] ) for e, v in review.old_curves( f ).items() }
        inv = 0.0
        for e in elements:
            E, g = compare.full_vdos( f, e )
            e0 = grid[e][0]
            i = np.searchsorted( E, e0 )
            inv += 0.5 * g[i] / E[i]**2 / 3
            w = np.where( E > 0, g / np.where( E > 0, E, 1 ) / np.tanh(
                np.where( E > 0, E, 1 ) / ( 2 * kt ) ), 0.0 )
            w[0] = g[i] / E[i]**2 * 2 * kt
            tot = np.trapezoid( w, E )
            def part( x, E = E, w = w, tot = tot ):
                k = np.less_equal( E, x )
                return np.trapezoid( w[k], E[k] ) / tot
            sel = E <= 0.002
            print( f'{lbl}, {e}: weight below 2 meV '
                   f'{np.trapezoid( g[sel], E[sel] ):.3f}, mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV, grid from '
                   f'{1e3 * e0:.2f} meV, msd at {TROOM:g} K from below the'
                   f' grid {100 * part( e0 ):.1f}%, below 1 meV'
                   f' {100 * part( 0.001 ):.1f}%' )
        print( f'{lbl}: Debye temperature of the E^2 part below the grid '
               f'(TlBr) {inv**( -1 / 3 ) / compare.KB:.1f} K' )

# X-ray form factors f(s) = Z - 41.78214 s^2 sum a exp(-b s^2), s =
# sin(theta)/lambda, of the neutral atoms (the parameters of pymatgen).
def _formfactor( el ):
    from pymatgen.analysis.diffraction import xrd
    Z = NC.atomDB( el ).Z()
    p = xrd.ATOMIC_SCATTERING_PARAMS[el]
    return lambda s: Z - 41.78214 * s**2 * sum( a * np.exp( -b * s**2 )
                                                for a, b in p )

def xray_b( b ):
    # The common B (Aa^2) of a fit of the integrated intensities of all
    # reflections of a TlBr powder measured with Cu K-alpha up to 2 theta =
    # 140 degrees (as Subhadra and Sirdeshmukh, who fitted one B to both
    # atoms), computed with the B of each element b {element: B}: least
    # squares on ln(I) with equal weights.
    a, lam = 3.98, 1.5406
    hkl = sorted( { tuple( sorted( map( abs, x ) ) ) for x in
                    itertools.product( range( 6 ), repeat = 3 ) if any( x ) } )
    s = np.array( [ np.sqrt( sum( i * i for i in h ) ) / ( 2 * a )
                    for h in hkl ] )
    sign = np.array( [ ( -1 )**sum( h ) for h in hkl ] )
    k = s <= np.sin( np.radians( 70 ) ) / lam
    s, sign = s[k], sign[k]
    ftl, fbr = ( _formfactor( e )( s ) for e in elements )
    F = ftl * np.exp( -b['Tl'] * s**2 ) + sign * fbr * np.exp( -b['Br']
                                                              * s**2 )
    F0 = ftl + sign * fbr
    A = np.c_[ np.ones_like( s ), -2 * s**2 ]
    return float( np.linalg.lstsq( A, np.log( F**2 / F0**2 ),
                                   rcond = None )[0][1] )

def msd_room():
    # msd at room temperature of the candidates: {short label: {element:
    # msd}}.
    return { short( lbl ) : review.msd_at( f, TROOM )
             for lbl, f in vdos_files() }

def xray_numbers():
    # The common B of an X-ray fit for each candidate at 293K: {short label:
    # B}, printed with the B of each element.
    out = {}
    for k, m in msd_room().items():
        b = { e : m[e] / B2MSD for e in elements }
        out[k] = xray_b( b )
        print( f'{k}: B at {TROOM:g} K Tl {b["Tl"]:.3f}, Br {b["Br"]:.3f}'
               f' Aa^2, common B of an X-ray fit {out[k]:.3f} Aa^2' )
    b, eb = subhadra()
    print( f'Subhadra and Sirdeshmukh 1978: B = {b}({eb}) Aa^2' )
    return out

def room_numbers():
    # msd at 293K of the shell model and of phonondb with their energies
    # scaled to the entropy of Takahashi and Westrum at 298.15K: {key:
    # (softening, {element: msd})}, printed against the candidates.
    out = { 'shell' : room_msd( 'shellmodel' ),
            'phonondb' : room_msd( 'phonondb' ) }
    est = { e : np.mean( [ v[1][e] for v in out.values() ] )
            for e in elements }
    for k, ( s, m ) in out.items():
        print( f'{k} scaled by the entropy at 298.15 K (softening'
               f' {100 * s:+.1f}%): msd at {TROOM:g} K ' + ', '.join(
                   f'{e} {m[e]:.4f}' for e in elements ) )
    for k, m in msd_room().items():
        print( f'{k}: msd at {TROOM:g} K ' + ', '.join(
            f'{e} {m[e]:.4f} ({pc( m[e] / out["shell"][1][e] - 1 )} from the'
            f' scaled shell model, {pc( m[e] / est[e] - 1 )} from the mean'
            ' of both scaled)' for e in elements ) )
    return out

def plot_msd():
    b, eb = subhadra()
    room = room_numbers()
    review.plot_msd(
        vdos_files(), elements,
        [ ( compare.measured( f'B={b}+-{eb} Aa^2 for Tl and Br, X-ray'
                              ' (Subhadra and Sirdeshmukh 1978)' ),
            TROOM, dict.fromkeys( elements, b * B2MSD ) ) ],
        [ ( 'shell model, scaled to the entropy at 298 K', TROOM,
            room['shell'][1] ),
          ( 'phonondb, scaled to the entropy at 298 K', TROOM,
            room['phonondb'][1] ) ], tmax = 700 )

def bulk_modulus():
    # Bulk modulus (Pa) of the shell model, (C11 + 2 C12)/3 from the sound
    # velocities at a wave vector of 0.005 (2pi/a): LA and TA along [100]
    # (C11, C44), LA along [110] ((C11 + C12 + 2 C44)/2).
    p = sm.model14()
    a = 1e-10 * p['a']
    rho = ( p['m1'] + p['m2'] ) * 1.66053906660e-27 / a**3
    h = 0.005
    def c( q ):
        f = np.sort( np.abs( sm.modes( p, [ q ] )[0][0] ) )[:3]
        return rho * ( 1e12 * f * a / np.linalg.norm( q ) )**2
    c100, c110 = c( [ h, 0, 0 ] ), c( [ h, h, 0 ] )
    c11, c44 = c100[2], c100[0]
    c12 = 2 * c110[2] - c11 - 2 * c44
    print( f'Shell model elastic constants C11 {c11 / 1e9:.1f}, C12'
           f' {c12 / 1e9:.1f}, C44 {c44 / 1e9:.1f} GPa' )
    return ( c11 + 2 * c12 ) / 3

@functools.cache
def cp_minus_cv():
    # Cp - Cv (J/(K mol atoms)) at the temperatures of Takahashi and Westrum,
    # T V beta^2 K: K of the shell model (bulk_modulus), beta = 3 alpha with
    # the mean linear expansion from 100K (sm.A100) to 298.15K (A298),
    # scaled with the Cv of the shell model (Grueneisen: alpha proportional
    # to Cv), its mean over 100 to 298.15K giving that mean. Returns T, Cp
    # - Cv and the parts (mean alpha, K).
    T, _, _ = takahashi()
    al = np.log( A298 / sm.A100 ) / ( 298.15 - 100 )
    cvm = compare.cv_file( proposed(), np.linspace( 100, 298.15, 200 ) ).mean()
    k = bulk_modulus()
    return T, compare.cp_minus_cv( proposed(), T, 3 * al * compare.cv_file(
        proposed(), T ) / cvm, k ), al, k

def cp_xmax():
    # First temperature of Takahashi and Westrum at which Cp - Cv exceeds the
    # spread of Cv of the candidates of the validation page (shell model,
    # phonondb, Materials Project), printed with Cp - Cv.
    T, d, al, k = cp_minus_cv()
    _, cp, _ = takahashi()
    cv = { short( lbl ) : compare.cv_file( f, T ) for lbl, f in vdos_files() }
    spread = np.ptp( [ cv[x] for x in ( 'shell', 'phonondb', 'mp' ) ],
                     axis = 0 )
    i = next( i for i in range( len( T ) ) if d[i] > spread[i] )
    print( f'Cp - Cv: mean alpha 100 to 298 K {al:.3g} 1/K, bulk modulus'
           f' {k / 1e9:.1f} GPa; ' + ', '.join(
               f'{t:g} K {d[j]:.3f} J/(K mol atoms) ({d[j] / ( cp[j] / 2 ):.1%}'
               f' of Cp, spread {spread[j] / ( cp[j] / 2 ):.1%}, shell model'
               f' {cv["shell"][j] / ( cp[j] / 2 - d[j] ) - 1:+.1%},'
               f' phonondb {cv["phonondb"][j] / ( cp[j] / 2 - d[j] ) - 1:+.1%}'
               ' from Cp - (Cp - Cv))'
               for j, t in enumerate( T ) if t in ( 20, 50, 60, 100, 298.15 ) )
           + f'. Exceeds the spread from {T[i]:g} K' )
    return T[i]

def debye_cv( cvm, t ):
    # Debye temperature of the Debye model with the heat capacity cvm (J/(K
    # mol atoms)) at temperature t.
    return brentq( lambda th: compare.cv( *compare.debye_vdos( th ), t )
                   - cvm, 5, 2000 )

def cp_numbers( tmax = 100 ):
    # Cv of the candidates against the Cp of Takahashi and Westrum (per mol
    # of atoms) up to tmax: T, measured Cp, {short label: Cv}.
    T, cp, _ = takahashi()
    k = np.less_equal( T, tmax )
    T, cp = T[k], cp[k] / 2
    return T, cp, { short( lbl ) : compare.cv_file( f, T )
                    for lbl, f in vdos_files() }

def plot_cp_low():
    # Debye temperatures from Cv (of the curves) and from Cp (measured), and
    # Cv of the curves against the measured Cp, up to 100K, with the
    # estimated -(Cp - Cv)/Cp (where an exact harmonic Cv would lie).
    plt = plots.plt()
    T, cp, calc = cp_numbers()
    Tc = np.geomspace( 4, 100, 60 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vdos_files(), compare.styles(
            [ x for x, _ in vdos_files() ] ), strict = True ):
        c = compare.cv_file( f, Tc )
        axs[0].plot( Tc, [ debye_cv( x, t ) for x, t in zip(
            c, Tc, strict = True ) ], label = lbl, **st )
        axs[1].plot( T, 100 * ( calc[short( lbl )] / cp - 1 ), marker = 'o',
                     ms = 3, label = lbl, **st )
    th = [ debye_cv( x, t ) for x, t in zip( cp, T, strict = True ) ]
    axs[0].plot( T, th, 'ko', ms = 3, mfc = 'none', label = compare.measured(
        'Takahashi and Westrum 1965, Cp' ) )
    axs[1].errorbar( T, 0 * T, yerr = 100 * takahashi_err( T ), fmt = 'none',
                     color = 'k', lw = 0.8, capsize = 2 )
    tc, dc, _, _ = cp_minus_cv()
    k = np.isin( tc, T )
    axs[1].plot( tc[k], -100 * dc[k] / cp, 'k:', lw = 1,
                 label = '-(Cp - Cv)/Cp, estimated' )
    axs[1].legend( frameon = False, fontsize = 7 )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv or Cp [K]' )
    axs[1].set_ylabel( 'Cv / Cp(measured) - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 4, 100 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity_low.svg' )
    for i, ( t, x, d ) in enumerate( zip( T, cp, th, strict = True ) ):
        print( f'T={t:g}K: Cp {x:.4g} J/(K mol atoms), Debye temperature'
               f' {d:.1f} K; Cv/Cp-1 ' + ', '.join(
                   f'{k} {100 * ( v[i] / x - 1 ):+.1f}%'
                   for k, v in calc.items() ) )

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (compare.softening_file), of each candidate, at the
    # temperatures of Takahashi and Westrum from 10 K (per mol of atoms): T,
    # {short label: (dc, ds)}.
    T, cp, S = takahashi()
    k = T >= 10
    T, cp, S = T[k], cp[k] / 2, S[k] / 2
    return list( T ), { short( lbl ) : (
        compare.cv_file( f, T ) / cp - 1,
        compare.softening_file( f, T, S ) )
                        for lbl, f in vdos_files() }

def thermo():
    T, cp, S = takahashi()
    k = T >= 10
    dev = compare.plot_thermo( vdos_files(), T[k], cp[k] / 2, S[k] / 2,
                               'Takahashi and Westrum 1965', 350 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[k], dc, ds, strict = True )
                          if t in ( 20, 50, 100, 200, 298.15, 350 ) ) )

@functools.cache
def phonondb( nac = True ):
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-22875_phonopy_params.yaml.xz' )
    if not nac:
        ph.nac_params = None
    return ph

@functools.cache
def mp():
    return phonons.load_mp( matutils.subdir( 'input' )
                            / 'mp-22875_force_constants.json.xz' )

def phonopy_modes( ph ):
    # Frequencies (THz) and eigenvectors of a phonopy object (simple cubic
    # primitive cell) at wave vectors hs (units of 2pi/a of its cell).
    def f( hs ):
        ph.run_qpoints( np.asarray( hs, float ), with_eigenvectors = True )
        return ph.qpoints.frequencies, ph.qpoints.eigenvectors
    return f

def tl_index( ph ):
    return list( ph.primitive.symbols ).index( 'Tl' )

@functools.cache
def phonons_json():
    return json.loads( ( matutils.subdir( 'output' )
                         / 'phonons.json' ).read_text() )

@functools.cache
def shell_model():
    return json.loads( ( matutils.subdir( 'output' )
                         / 'shellmodel.json' ).read_text() )

def calcs():
    # The calculations compared with the measured frequencies: key, label,
    # modes, index of Tl.
    return ( ( 'shell', 'shell model 14 of Cowley and Okazaki 1967 (fit at'
               ' 100 K)', sm.model_modes( shell_model()['model'] ), 0 ),
             ( 'phonondb', 'phonondb mp-22875 (PBEsol, with NAC)',
               phonopy_modes( phonondb() ), tl_index( phonondb() ) ),
             ( 'nonac', 'phonondb without NAC (force constants of the file)',
               phonopy_modes( phonondb( False ) ),
               tl_index( phonondb( False ) ) ),
             ( 'mp', 'Materials Project mp-22875 (pheasy, with NAC)',
               phonopy_modes( mp() ), tl_index( mp() ) ) )

def bands( fmodes, tl ):
    # Branches (THz) along the paths at xi in steps of 0.005 (1e-4 for
    # xi=0 on paths from Gamma, with the LO-TO splitting): {path: (xi,
    # {branch: frequencies})}.
    out = {}
    for name, ( h, xmax ) in sm.paths.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.005 ), 3 )
        x0 = 1e-4 if name.startswith( 'Gamma' ) else 0.0
        hs = np.array( [ h( max( x, x0 ) ) for x in xi ], float )
        f, v = fmodes( hs )
        lab = [ sm.label( name, f[i], v[i], tl ) for i in range( len( xi ) ) ]
        out[name] = ( xi, { b : np.array( [ f[i][lab[i][b]] for i in range(
            len( xi ) ) ] ) for b in sm.branch_names[name] } )
    return out

def deviations():
    # Relative differences of each calculation to the measured frequencies
    # at 100 K: {key: array}, and the points.
    pts = sm.measured()
    meas = np.array( [ p['frequency'] for p in pts ] )
    return pts, { k : sm.at_points( m, pts, tl ) / meas - 1
                  for k, _, m, tl in calcs() }

def pc( x ):
    return f'{round( 100 * x, 1 ) + 0.0:+.1f}%'

def stats( d ):
    return ( f'mean {pc( d.mean() )}, rms '
             f'{100 * np.sqrt( np.mean( d**2 ) ):.1f}%, at most '
             f'{pc( d[np.argmax( np.abs( d ) )] )}' )

def offby( d ):
    return ( f'{pc( d.mean() )} on average (rms'
             f' {100 * np.sqrt( np.mean( d**2 ) ):.1f}%, at most'
             f' {pc( d[np.argmax( np.abs( d ) )] )})' )

def plot_dispersion( b ):
    plt = plots.plt()
    pts = sm.measured()
    names = list( sm.paths )
    fig, axs = plt.subplots( 1, len( names ), figsize = ( 7.2, 3.8 ),
                             sharey = True, layout = 'constrained' )
    st = { 'shell' : { 'color' : 'C3', 'lw' : 1.4 },
           'phonondb' : { 'color' : 'C0', 'lw' : 1.0, 'ls' : '--' },
           'nonac' : { 'color' : '0.55', 'lw' : 1.0, 'ls' : ':' },
           'mp' : { 'color' : 'C2', 'lw' : 0.8, 'ls' : '-.' } }
    for ax, name in zip( axs, names, strict = True ):
        for k, lbl, _, _ in calcs():
            xi, br = b[k][name]
            for j, f in enumerate( br.values() ):
                ax.plot( xi, f, label = lbl if j == 0 else None, **st[k] )
        p = [ x for x in pts if x['path'] == name or ( x['path'] == 'Gamma'
                                                       and name == names[0] ) ]
        ax.errorbar( [ x['xi'] for x in p ], [ x['frequency'] for x in p ],
                     yerr = [ x['err'] for x in p ], fmt = 'o', ms = 3,
                     color = 'k', mfc = 'none', capsize = 1.5, lw = 0.8,
                     label = compare.measured( 'Cowley and Okazaki 1967,'
                                               ' 100 K' ) )
        q = [ x for x in p if x['shift'] is not None ]
        ax.plot( [ x['xi'] for x in q ],
                 [ x['frequency'] - x['shift'] for x in q ], 'x', ms = 3,
                 color = 'k', label = compare.measured(
                     'Cowley and Okazaki 1967, 295 K' ) )
        ax.set_title( name.replace( 'Gamma', 'G' ), loc = 'left',
                      fontsize = 8 )
        ax.set_xlim( 0, 0.5 )
        ax.set_xlabel( 'xi [2pi/a]', fontsize = 7 )
    lw = lowndes()
    for t, mk in ( ( 2, 's' ), ( 290, 'D' ) ):
        axs[0].plot( [ 0.0 ], [ float( lw[t]['omega_TO_invcm'] ) * INVCM ],
                     mk, ms = 4, color = 'k', clip_on = False,
                     label = compare.measured( f'TO, infrared, {t} K'
                                               ' (Lowndes and Martin 1969)' ) )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 3.8 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

# Measured modes named in the README and the comments.
special = { ( 'Gamma', 'TO', 0.0 ) : 'TO(Gamma)',
            ( 'Gamma', 'LO', 0.0 ) : 'LO(Gamma)',
            ( 'Gamma-X', 'TA', 0.5 ) : 'TA(X)',
            ( 'Gamma-X', 'LA', 0.5 ) : 'LA(X)',
            ( 'Gamma-M', 'TA', 0.5 ) : 'TA(M)',
            ( 'Gamma-M', 'LA', 0.5 ) : 'LA(M)',
            ( 'Gamma-M', 'TO', 0.5 ) : 'TO(M)',
            ( 'Gamma-R', 'TA', 0.5 ) : 'TA(R)',
            ( 'Gamma-R', 'TO', 0.5 ) : 'TO(R)' }

def dispersion_numbers():
    pts, dev = deviations()
    ac = np.array( [ p['branch'] in ( 'LA', 'TA' ) for p in pts ] )
    edge = np.array( [ p['path'] in ( 'X-R', 'M-R' ) for p in pts ] )
    for k, lbl, _, _ in calcs():
        d = dev[k]
        print( f'{lbl}: against Cowley and Okazaki ({len( d )} modes)'
               f' {stats( d )}; symmetry directions {stats( d[~edge] )};'
               f' acoustic {stats( d[ac] )}; zone edges {stats( d[edge] )}' )
    out = {}
    for i, p in enumerate( pts ):
        k = ( p['path'], p['branch'], p['xi'] )
        if k in special:
            out[special[k]] = ( p['frequency'], { c : float( dev[c][i] )
                                                  for c in dev } )
    for k, ( f, v ) in out.items():
        print( f'{k}: measured {f} THz, ' + ', '.join(
            f'{c} {pc( x )}' for c, x in v.items() ) )
    lw = lowndes()
    for t, r in lw.items():
        w = float( r['omega_TO_invcm'] ) * INVCM
        print( f'TO at {t} K (Lowndes and Martin): {w:.3f} THz, eps_inf'
               f' {r["eps_inf"]}, eps0 {r["eps0"]}' )
    print( f'shell model eps_inf {shell_model()["eps_inf"]:.3f}' )
    return dev, out

def shift_numbers():
    # The measured change of the frequencies from 100 to 295 K: mean of
    # (nu(295)-nu(100))/nu(100) over the acoustic modes and over the others,
    # and the change of the msd it implies (twice the mean relative change of
    # the acoustic frequencies, which carry most of the msd).
    pts = [ p for p in sm.measured() if p['shift'] is not None ]
    r = { p['path'] + p['branch'] + str( p['xi'] ) : -p['shift'] / p[
        'frequency'] for p in pts }
    ac = [ -p['shift'] / p['frequency'] for p in pts
           if p['branch'] in ( 'TA', 'LA' ) ]
    op = [ -p['shift'] / p['frequency'] for p in pts
           if p['branch'] not in ( 'TA', 'LA' ) ]
    print( f'Frequency change from 100 to 295 K: acoustic {len( ac )} modes,'
           f' mean {pc( np.mean( ac ) )} (from {pc( min( ac ) )} to'
           f' {pc( max( ac ) )}); others {len( op )} modes, mean'
           f' {pc( np.mean( op ) )}' )
    return { 'acoustic' : float( np.mean( ac ) ), 'n_acoustic' : len( ac ),
             'others' : float( np.mean( op ) ), 'n_others' : len( op ),
             'all' : r }

def plot_xs():
    review.plot_xs( [ ( 'NCrystal 4.4.6', stdlib(), '-' ),
                      ( 'proposed (shell model)', proposed(), '--' ),
                      ( 'phonondb', pdb(), ':' ) ], ( 293.15, 77 ) )
    wl = np.array( [ 0.6, 0.8, 1.0, 1.5, 2.0, 4.0 ] )
    out = {}
    for f, k in ( ( proposed(), 'proposed' ), ( pdb(), 'phonondb' ) ):
        for t in ( 293.15, 77 ):
            a, b = ( review.load( x, ';comp=bragg', t ).scatter.xsect(
                wl = wl ) for x in ( f, stdlib() ) )
            out[k, t] = a / b - 1
            print( f'Bragg at {t:g}K, {k}/NCrystal 4.4.6 - 1 at '
                   + ', '.join( f'{w:g}' for w in wl ) + ' Aa: '
                   + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%' for x, y in
                               zip( a, b, strict = True ) ) )
            wlt = np.geomspace( 0.3, 10, 60 )
            a, b = ( compare.total_xs( review.load( x, '', t ), wlt )
                     for x in ( f, stdlib() ) )
            print( f'total at {t:g}K: {k}/NCrystal 4.4.6 - 1 at most '
                   f'{100 * np.abs( a / b - 1 ).max():.2f}% (0.3 to 10 Aa)' )
    a, b = ( review.load( x, ';comp=bragg', 293.15 ).scatter.xsect( wl = wl )
             for x in ( pdb(), proposed() ) )
    print( 'Bragg at 293.15K, phonondb/proposed - 1: ' + ' '.join(
        f'{100 * ( x / y - 1 ):+.1f}%'
        for x, y in zip( a, b, strict = True ) ) )
    return wl, out

def plot_elements():
    # Cross sections of free Tl and Br atoms (NCrystal element data, as a free
    # gas at 293K) against EXFOR: Tl of Knopf and Waschkowski 1995 and Wu et
    # al. 1947, Br of liquid bromine (Egelstaff and Taylor 1950) and Koester
    # et al. 1981.
    plt = plots.plt()
    sets = { 'Tl' : ( ( '22782026', 'Knopf and Waschkowski 1995' ),
                      ( '11751008', 'Wu et al. 1947' ),
                      ( '11751034', 'Wu et al. 1947' ) ),
             'Br' : ( ( '21376002', 'Egelstaff and Taylor 1950, liquid Br2' ),
                      ( '21842019', 'Koester et al. 1981' ) ) }
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    E = np.geomspace( 0.01, 12, 300 )
    for ax, ( el, ss ) in zip( axs, sets.items(), strict = True ):
        m = NC.load( f'freegas::{el}/1gcm3/{el}_is_{el}' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), 'C3', lw = 1.2,
                 label = f'NCrystal element data, free {el} atoms' )
        for ( s, lbl ), mk in zip( ss, 'osd', strict = False ):
            x, y, _ = compare.exfor( s )
            y = np.asarray( y, float )
            sel = ( x >= 0.01 ) & ( x <= 12 )
            ax.plot( x[sel], y[sel], mk, ms = 3, mfc = 'none', color = 'k',
                     label = compare.measured( f'EXFOR {s}, {lbl}' ) )
            xs = m.scatter.xsect( ekin = x ) + m.absorption.xsect( ekin = x )
            r = y / xs
            for lo, hi in ( ( 0.01, 0.1 ), ( 0.1, 1 ), ( 1, 12 ) ):
                k = ( x >= lo ) & ( x < hi )
                if k.any():
                    print( f'{el}, EXFOR {s}: measured/NCrystal {lo:g} to'
                           f' {hi:g} eV: mean {r[k].mean():.3f}, from'
                           f' {r[k].min():.3f} to {r[k].max():.3f}'
                           f' ({k.sum()} points)' )
        ax.set_xscale( 'log' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    plots.save( fig, 'elements.svg' )
    for el in elements:
        ad = NC.atomDB( el )
        # (coherentScatLen in units of 10 fm)
        ne = 2 * ad.Z() * 1.32e-3 / ( 10 * ad.coherentScatLen() )
        print( f'{el}: neutron-electron term at eV energies +{100 * ne:.1f}%'
               ' of the scattering cross section (b_ne = -1.32e-3 fm),'
               f' b_coh {10 * ad.coherentScatLen():.3f} fm' )

def q( text ):
    return json.dumps( text )

def listed( xs ):
    xs = list( xs )
    return ', '.join( xs[:-1] ) + ' and ' + xs[-1]

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

takahashi_ref = ref( [ 'Y.Takahashi', 'E.F.Westrum' ], 'Thallous bromide and'
                     ' thallous iodide: heat capacities and thermodynamic'
                     ' properties from 5 to 350 K', 'Journal of Chemical and'
                     ' Engineering Data 10 (1965) 244-246', 1965,
                     '10.1021/je60026a012' )
cowley_ref = ref( [ 'E.R.Cowley', 'A.Okazaki' ], 'The lattice dynamics of'
                  ' thallous bromide', 'Proceedings of the Royal Society of'
                  ' London A 300 (1967) 45-61', 1967,
                  '10.1098/rspa.1967.0156' )
subhadra_ref = ref( [ 'K.G.Subhadra', 'D.B.Sirdeshmukh' ], 'Debye-Waller'
                    ' factors of thallous halides', 'Pramana 10 (1978)'
                    ' 597-602', 1978, '10.1007/BF02879547' )
lowndes_ref = ref( [ 'R.P.Lowndes', 'D.H.Martin' ], 'Dielectric dispersion'
                   ' and the structures of ionic lattices', 'Proceedings of'
                   ' the Royal Society of London A 308 (1969) 473-496', 1969,
                   '10.1098/rspa.1969.0021' )

def validation( dev, sel, shifts, room ):
    T, th = thermo_numbers()
    at = { t : T.index( t ) for t in ( 50, 100, 200, 298.15, 350 ) }
    tb, cpb, calc = cp_numbers()
    ib = { t : list( tb ).index( t ) for t in ( 5, 10, 20, 50, 100 ) }
    msd = msd_room()
    xb = xray_numbers()
    b, eb = subhadra()
    def lowt( k ):
        return listed( pc( calc[k][ib[t]] / cpb[ib[t]] - 1 )
                       for t in ( 5, 10, 20, 50, 100 ) )
    def ent( k, ts = ( 50, 100, 200, 298.15 ) ):
        return listed( pc( th[k][1][at[t]] ) for t in ts )
    est = { e : np.mean( [ v[1][e] for v in room.values() ] )
            for e in elements }
    def rel( k, e ):
        return pc( msd[k][e] / est[e] - 1 )
    xmax = cp_xmax()
    tc, dc, _, kb = cp_minus_cv()
    _, cpc, _ = takahashi()
    def cpcv( t ):
        i = list( tc ).index( t )
        return pc( dc[i] / ( cpc[i] / 2 ) ).lstrip( '+' )
    def vs_cv( k ):
        # Cv/(Cp - (Cp - Cv)) - 1 of candidate k from 20 to 100 K (range).
        m = ( tc >= 20 ) & ( tc <= 100 )
        f = { short( lbl ) : g for lbl, g in vdos_files() }[k]
        d = compare.cv_file( f, tc[m] ) / ( cpc[m] / 2 - dc[m] ) - 1
        return f'{pc( d.min() )} to {pc( d.max() )}'
    reason = {
        'phonondb' : (
            'VDOS calculated with phonopy from the PBEsol phonon calculation'
            ' of mp-22875 in phonondb (with the LO-TO splitting from its Born'
            ' charges), at its relaxed cell (a ='
            f' {phonons_json()["cell_a"]:.4f} Aa). Its frequencies'
            f' are {-100 * np.mean( dev["phonondb"] ):.1f}% below those'
            ' measured at 100 K on average, with the transverse optic'
            ' frequency at the zone centre'
            f' {pc( sel["TO(Gamma)"][1]["phonondb"] )} and the acoustic'
            ' frequencies at the M point'
            f' {pc( sel["TA(M)"][1]["phonondb"] )} (TA) and'
            f' {pc( sel["LA(M)"][1]["phonondb"] )} (LA) off. Its harmonic Cv'
            f' is {lowt( "phonondb" )} from the Cp of Takahashi and Westrum'
            ' 1965 at 5, 10, 20, 50 and 100 K. Its entropy is closer to the'
            ' measured one at room temperature than that of the shell model.'
            ),
        'mp' : (
            'VDOS calculated with phonopy from the force constants of the'
            ' phonons of mp-22875 in the Materials Project (pheasy, with the'
            ' LO-TO splitting from its Born charges), at its relaxed cell (a ='
            f' {phonons_json()["materials_project"]["cell_a"]:.4f}'
            f' Aa). Its frequencies are {-100 * np.mean( dev["mp"] ):.1f}%'
            ' below those measured at 100 K on average, and its harmonic Cv'
            f' is {lowt( "mp" )} from the measured Cp at 5, 10, 20, 50 and'
            ' 100 K.' ) }
    cp_comment = (
        'Calorimetry of Takahashi and Westrum 1965 (adiabatic, probable'
        ' error 3% at 5 K, 0.5% at 10 K, under 0.1% above 20 K). Cv of the'
        ' curves against the measured Cp at 5, 10, 20, 50 and 100 K:'
        f' {lowt( "shell" )} ({fn}), {lowt( "phonondb" )} (phonondb)'
        f' and {lowt( "mp" )} (Materials Project). The curves of {fn} come'
        ' from a shell model fitted to the phonon frequencies measured at'
        ' 100 K, and those of phonondb (PBEsol) are'
        f' {-100 * np.mean( dev["phonondb"] ):.1f}% softer on average, which'
        ' raises Cv at low temperatures. Cp - Cv = T V beta^2 K, estimated'
        ' from the mean linear expansion from 100 to 298 K (lattice'
        ' parameters 3.948 Aa of Cowley and Okazaki 1967 and 3.9850 Aa of NBS'
        ' Circular 539 vol. 7), scaled with Cv, and the bulk modulus of the'
        f' shell model ({kb / 1e9:.0f} GPa), is {cpcv( 20 )}, {cpcv( 50 )} and'
        f' {cpcv( 100 )} of Cp at 20, 50 and 100 K. Against Cp minus that,'
        f' Cv of {fn} is {vs_cv( "shell" )} from 20 to 100 K, that of'
        f' phonondb {vs_cv( "phonondb" )}. From {xmax:g} K Cp - Cv'
        ' exceeds the spread of Cv of the three curves, so the plot ends'
        ' there.' )
    s_comment = (
        'Entropy from the calorimetry of Takahashi and Westrum 1965. It'
        ' implies phonon energies which differ from those of'
        f' {fn} by {ent( "shell" )} at 50, 100, 200 and 298.15 K, and from'
        f' those of phonondb by {ent( "phonondb" )}, positive where the'
        ' curves have the lower phonon energies. The phonon frequencies fall'
        ' as the temperature rises: between 100 and 295 K by'
        f' {-100 * shifts["acoustic"]:.1f}% on average for the'
        f' {shifts["n_acoustic"]} acoustic modes measured at both'
        ' temperatures (Cowley and Okazaki 1967).' )
    def msd_comment( el ):
        return (
            f'Debye-Waller factor of TlBr at room temperature, shown at'
            f' {TROOM:g} K, from X-ray powder diffraction (Subhadra and'
            f' Sirdeshmukh 1978, B = {b} +- {eb} Aa^2, one'
            ' B for Tl and Br, corrected for thermal diffuse scattering). The'
            f' B of the curves of {fn} at {TROOM:g} K give a common B of'
            f' {xb["shell"]:.2f} Aa^2 in a fit of the X-ray intensities to'
            f' 2 theta = 140 degrees (Cu K-alpha), those of phonondb'
            f' {xb["phonondb"]:.2f} Aa^2. X-ray values of strongly absorbing'
            ' powders tend to be low (surface roughness). With their phonon'
            ' energies scaled to the measured entropy at 298.15 K (by'
            f' {pc( room["shell"][0] )} and {pc( room["phonondb"][0] )}) the'
            f' shell model and phonondb give {room["shell"][1][el]:.4f} and'
            f' {room["phonondb"][1][el]:.4f} Aa^2 for {el} at {TROOM:g} K,'
            f' mean {est[el]:.4f} Aa^2. The curves of {fn} differ from that'
            f' mean by {rel( "shell", el )}, those of phonondb by'
            f' {rel( "phonondb", el )}.' )
    def msd_plot( el ):
        return f"""[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 700

[[plot.data]]
literature = "subhadra1978_tlbr"
element = "{el}"
note = "one B for Tl and Br"

"""
    lw = lowndes()
    to_change = ( float( lw[290]['omega_TO_invcm'] )
                  / float( lw[2]['omega_TO_invcm'] ) - 1 )
    disp_comment = (
        'Phonon frequencies of TlBr measured at 100 K and, for some modes,'
        ' 295 K by inelastic neutron scattering on a single crystal (Cowley'
        ' and Okazaki 1967, Table 1, with the labels of the branches as'
        ' published), and the transverse optic frequency at 2 and 290 K'
        ' from infrared transmission (Lowndes and Martin 1969), against the'
        ' branches of the shell model "model 14" of Cowley and Okazaki,'
        f' from which the VDOS of {fn} was calculated, and of phonondb'
        ' mp-22875 (PBEsol, with the LO-TO splitting). Over all measured'
        f' modes the frequencies of the shell model are off by'
        f' {offby( dev["shell"] )}, those of phonondb by'
        f' {offby( dev["phonondb"] )}. From 100 to 295 K the frequencies'
        f' fall by {-100 * shifts["acoustic"]:.1f}% on average for the'
        f' acoustic modes and {-100 * shifts["others"]:.1f}% for the others'
        ' measured at both temperatures, while the transverse optic'
        f' frequency at the zone centre changes by {pc( to_change )} from 2'
        ' to 290 K.' )
    branch_reason = (
        'Each mode is named by its polarisation, as Cowley and Okazaki do:'
        ' along the symmetry directions along the wave vector (L) or across'
        ' it (T, where along [zz0] T is polarised along [001], as measured),'
        ' the lower of each pair acoustic (A), the higher optic (O). On the'
        ' line (z,z,1/2) S1 has Tl along [110] and Br along [001], S4 the'
        " reverse. On (1/2,1/2,z) T1 moves Tl along [001], T2' Br along"
        ' [001], and T5 both across [001]. Pairs with the same label are'
        ' told apart as lower and upper.' )
    line_reason = 'Branches computed at steps of 0.005 in xi, smooth'
    plots_msd = ''.join( msd_plot( el ) for el in elements )
    return f"""\
# Validation of {fn} against the calorimetry of Takahashi
# and Westrum, the Debye-Waller factor of Subhadra and Sirdeshmukh and the
# phonon frequencies of Cowley and Okazaki.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb mp-22875 (PBEsol)"
reason = {q( reason["phonondb"] )}
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project mp-22875 (pheasy)"
reason = {q( reason["mp"] )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 4
xmax = {xmax:g}

[[plot.data]]
literature = "takahashi1965_tlbr"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 10
xmax = 400

[[plot.data]]
literature = "takahashi1965_tlbr_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-M", "Gamma-R", "X-R", "M-R"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "cowley1967_tlbr"
note = "100 K"

[[plot.data]]
literature = "cowley1967_tlbr_295k"
note = "295 K"

[[plot.data]]
literature = "lowndes1969_tlbr"

[[plot.data]]
literature = "ncrystal_dataprep_cowley1967_model14_tlbr"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""
branch_reason = {q( branch_reason )}

[[plot.data]]
literature = "togo_phonondb_mp22875_tlbr"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"
branch_reason = {q( branch_reason )}

[[plot.data]]
literature = "togo_phonondb_mp22875_tlbr_nonac"
line = true
line_reason = {q( line_reason )}
branch_reason = {q( branch_reason )}
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of TlBr was found. The'
                     ' measured phonon frequencies are in the plot of the'
                     ' phonon dispersion.' )}
"""

def bands_series( x ):
    return [ { 'direction' : name, 'branch' : br, 'xi' : xi.tolist(),
               'frequency_THz' : [ round( float( y ), 3 ) + 0.0 for y in f ] }
             for name, ( xi, d ) in x.items() for br, f in d.items() ]

def measured_series( at295 = False ):
    # Series of the frequencies of Cowley and Okazaki at 100 K (or 295 K:
    # those with a measured change, nu(100) - change).
    series = []
    for p in sm.measured():
        if at295 and p['shift'] is None:
            continue
        f = p['frequency'] - p['shift'] if at295 else p['frequency']
        e = ( np.hypot( p['err'], p['shift_err'] ) if at295 else p['err'] )
        key = ( p['path'], p['branch'] )
        s = next( ( s for s in series if ( s['direction'], s['branch'] )
                    == key ), None )
        if s is None:
            s = { 'temperature_K' : 295.0 if at295 else 100.0,
                  'direction' : p['path'], 'branch' : p['branch'], 'xi' : [],
                  'frequency_THz' : [], 'frequency_err_THz' : [] }
            if p['path'] == 'Gamma':
                s['method'] = 'neutron'
            series.append( s )
        s['xi'].append( p['xi'] )
        s['frequency_THz'].append( round( float( f ), 3 ) + 0.0 )
        s['frequency_err_THz'].append( round( float( e ), 3 ) + 0.0 )
    return series

def datalib( b, dev, sel, shifts, room ):
    compare.export_validation( proposed().name,
                               validation( dev, sel, shifts, room ) )
    compare.export_datafile( fn_phonondb )
    compare.export_datafile( fn_mp )
    rows = sorted( table( 'takahashi1965_table2.csv' ),
                   key = lambda r: float( r['T_K'] ) )
    T = [ float( r['T_K'] ) for r in rows ]
    cp = [ round( CAL * float( r['Cp_cal_per_K_mol'] ), 4 ) for r in rows ]
    S = [ round( CAL * float( r['S_cal_per_K_mol'] ), 4 ) for r in rows ]
    err = [ round( x * float( takahashi_err( t ) ), 4 )
            for x, t in zip( cp, T, strict = True ) ]
    origin = ( ' of TlBr per mol of TlBr from 5 to 350 K, smoothed values of'
               ' Table II of the publication (adiabatic calorimetry,'
               ' converted from thermochemical calories, 4.184 J)' )
    compare.export_literature(
        'takahashi1965_tlbr', takahashi_ref, 'Heat capacity Cp' + origin
        + ', with the probable error the authors give: 3% at 5 K, 0.5% at'
        ' 10 K and under 0.1% above 20 K (taken as 0.1%, interpolated in'
        ' log T between).', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp,
            'cp_err_J_per_K_mol' : err } ] )
    compare.export_literature(
        'takahashi1965_tlbr_entropy', takahashi_ref, 'Entropy' + origin
        + ' (the entropy below 5 K extrapolated by the authors).', 'entropy',
        [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ] )
    bb, eb = subhadra()
    compare.export_literature(
        'subhadra1978_tlbr', subhadra_ref,
        'Debye-Waller factor B of TlBr at room temperature (taken as'
        f' {TROOM:g} K), one B for Tl and Br, from the integrated intensities'
        ' of X-ray powder diffraction (Cu K-alpha), corrected for thermal'
        ' diffuse scattering (Table 1 of the publication).',
        'debye_waller_b', [ { 'temperatures_K' : [ TROOM ], 'b_AA2' : [ bb ],
                              'b_err_AA2' : [ eb ] } ] )
    how = ( ' measured by coherent inelastic neutron scattering on a single'
            ' crystal (triple-axis, Harwell), Table 1 of the publication,'
            ' along (0,0,z) (Gamma-X), (z,z,0) (Gamma-M), (z,z,z) (Gamma-R),'
            ' (z,z,1/2) (X-R) and (1/2,1/2,z) (M-R), z in units of 2 pi/a of'
            ' the cubic cell, with the labels of the branches as published'
            ' (pairs with the same label told apart as lower and upper).' )
    compare.export_literature(
        'cowley1967_tlbr', cowley_ref,
        'Phonon frequencies of TlBr at 100 K, with their uncertainties,'
        + how, 'dispersion', measured_series() )
    compare.export_literature(
        'cowley1967_tlbr_295k', cowley_ref,
        'Phonon frequencies of TlBr at 295 K for the modes measured at both'
        ' temperatures: the frequencies at 100 K less the changes'
        ' nu(100 K) - nu(295 K) given below them in Table 1, with both'
        ' uncertainties added in quadrature,' + how, 'dispersion',
        measured_series( True ) )
    lw = lowndes()
    compare.export_literature(
        'lowndes1969_tlbr', lowndes_ref,
        'Transverse optic frequency of TlBr at the zone centre at 2 and'
        ' 290 K, from the minimum of the infrared transmission of thin films'
        ' (Table 3 of the publication, uncertainty about 0.5%).',
        'dispersion', [ {
            'temperature_K' : float( t ), 'direction' : 'Gamma',
            'branch' : 'TO', 'xi' : [ 0.0 ],
            'wavenumber_invcm' : [ float( r['omega_TO_invcm'] ) ],
            'wavenumber_err_invcm' : [ round( 0.005 * float(
                r['omega_TO_invcm'] ), 2 ) ], 'method' : 'IR' }
                        for t, r in lw.items() ] )
    along = ( ', along (z,0,0) (Gamma-X), (z,z,0) (Gamma-M), (z,z,z)'
              ' (Gamma-R), (z,z,1/2) (X-R) and (1/2,1/2,z) (M-R) in units of'
              ' 2 pi/a of the cubic cell, z in steps of 0.005 (1e-4 for z = 0,'
              ' with the LO-TO splitting where there is one), the modes named'
              ' by their polarisation as by Cowley and Okazaki 1967 (one of'
              ' each pair of degenerate branches).' )
    uuid = phonondb_url.rsplit( '/', 1 )[1]
    togo = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
    a_pdb = phonons_json()['cell_a']
    compare.export_literature(
        'togo_phonondb_mp22875_tlbr', togo,
        'Phonon branches of TlBr calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-22875, {phonondb_url}, the'
        f' calculation behind the VDOS of {fn_phonondb}, at its relaxed cell'
        f' (a = {a_pdb:.4f} Aa)' + along, 'dispersion',
        bands_series( b['phonondb'] ), terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )
    compare.export_literature(
        'togo_phonondb_mp22875_tlbr_nonac', togo,
        'Phonon branches of TlBr calculated with phonopy from the force'
        f' constants of phonondb (A. Togo, PBEsol), entry mp-22875,'
        f' {phonondb_url}, without the non-analytic term (no LO-TO'
        ' splitting, as in the version of phonondb of 2018, which has the'
        f' same force constants), at its relaxed cell (a = {a_pdb:.4f} Aa)'
        + along, 'dispersion', bands_series( b['nonac'] ),
        terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )
    m = shell_model()['model']
    own = ref( [ 'NCrystal developers' ], 'Phonon branches of TlBr from the'
               ' shell model "model 14" of Cowley and Okazaki 1967, for'
               f' {fn}', 'ncrystal-dataprep'
               ' (materials/TlBr_sg221_ThaliumBromide)', 2026,
               url = 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
               'materials/TlBr_sg221_ThaliumBromide/README.md'
               '#own-calculation' )
    compare.export_literature(
        'ncrystal_dataprep_cowley1967_model14_tlbr', own,
        'Phonon branches of TlBr calculated from the shell model "model 14"'
        ' of E. R. Cowley and A. Okazaki, Proceedings of the Royal Society'
        ' of London A 300 (1967) 45, https://doi.org/10.1098/rspa.1967.0156'
        ' (both ions polarisable, 14 parameters as published in its Table 2,'
        ' fitted there to the frequencies measured at 100 K), at a ='
        f' {m["a"]} Aa, the model behind the VDOS of {fn}' + along
        + ' How it was done: the section Own calculation of the reference.',
        'dispersion', bands_series( b['shell'] ), calculated = True,
        terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )

def main():
    plot_structures()
    plot_vdos()
    low_energy()
    plot_msd()
    xray_numbers()
    thermo()
    plot_cp_low()
    b = { k : bands( m, tl ) for k, _, m, tl in calcs() }
    plot_dispersion( b )
    dev, sel = dispersion_numbers()
    shifts = shift_numbers()
    plot_xs()
    plot_elements()
    datalib( b, dev, sel, shifts, room_numbers() )
    review.summary( [ ( 'NCrystal 4.4.6', stdlib() ),
                      ( 'proposed', proposed() ),
                      ( 'phonondb', pdb() ), ( 'mp', mpfile() ) ], elements )

if __name__ == '__main__':
    main()
