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
# effect of the uij, VDOS curves, heat capacity and entropy against the
# calorimetry of Furukawa and Reilly 1970 and of Justice 1969 (with an
# estimate of Cp - Cv), Debye temperatures at low temperatures, msd against
# temperature, total cross sections of the file of NCrystal and of the
# proposed one, and the total cross sections of N2 gas and Be metal in EXFOR
# against the element data of NCrystal. Also a check of the uij with
# independent structure factors, and the files for ncrystal-datalib:
# validation plots, the data of the publications and the data files of the
# alternatives.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fractions

from ncdataprep import compare, matutils, plots, review

elements = ( 'Be', 'N' )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
PROP = compare.proposed( 'VDOS of NCrystal 4.4.6, uij of phonondb' )
ALT_PDB = compare.candidate( 'phonondb mp-18337 (PBEsol)' )
ALT_MP = compare.candidate( 'Materials Project mp-18337 (pheasy)' )
JANAF = 'Be-061'
WL = np.linspace( 0.5, 12.0, 1151 )
TEMPS = ( 20, 30, 50, 70, 100, 150, 200, 250, 298.15 )

def old_file():
    return matutils.subdir( 'input' ) / fn

def prop_file():
    return matutils.subdir( 'output' ) / fn

def pdb_file():
    return matutils.subdir( 'output' ) / produce.fn_pdb

def mp_file():
    return matutils.subdir( 'output' ) / produce.fn_mp

def dyn():
    # The VDOS candidates (the proposed file has the curves of NCrystal
    # 4.4.6).
    return [ ( PROP, prop_file() ), ( ALT_PDB, pdb_file() ),
             ( ALT_MP, mp_file() ) ]

def pct( x, digits = 0 ):
    v = round( 100 * x, digits )
    return f'{v:+.{digits}f}%' if v else '0%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

# ---------------------------------------------------------------- structure

def structures():
    inp = matutils.subdir( 'input' )
    n = review.load( prop_file(), ';comp=bragg' )
    out = [ ( 'proposed file (uij of phonondb)', n, '-' ),
            ( 'NCrystal 4.4.6 file (COD 7222775, no uij)',
              review.load( old_file(), ';comp=bragg' ), '-' ) ]
    for lbl, f in ( ( 'COD 7222775 (Reckeweg 2003)', 'cod_7222775.cif' ),
                    ( 'mp-18337 (relaxed)', 'mp-18337.cif' ) ):
        out.append( ( lbl, plots.bragg_from_cif( inp / f, n.info ),
                      '--' if lbl.startswith( 'mp-' ) else ':' ) )
    return out

def bragg_rms( a, b ):
    return float( np.sqrt( np.mean( ( b - a )**2 ) ) / np.mean( a ) )

def isotropic( f, name ):
    # The data file f without its uij, registered in memory as name.
    lines = [ ln.split( ' uij ' )[0] for ln in f.read_text().splitlines() ]
    NC.registerInMemoryFileData( name, '\n'.join( lines ) + '\n' )
    return name

def uij_effect():
    # Bragg cross sections of the proposed file with and without uij (rms and
    # largest difference over the mean, 0.5-12 Aa), and the same with the
    # uij of the Materials Project instead, at 293.15 and 20K.
    iso = isotropic( prop_file(), 'be3n2_isotropic.ncmat' )
    out = {}
    for T in ( 293.15, 20 ):
        a = review.load( prop_file(), ';comp=bragg', T ).scatter.xsect(
            wl = WL )
        b = review.load( iso, ';comp=bragg', T ).scatter.xsect( wl = WL )
        out[T] = ( bragg_rms( a, b ), float( np.abs( b - a ).max()
                                             / np.mean( a ) ) )
        tot = [ compare.total_xs( review.load( f, '', T ), WL )
                for f in ( prop_file(), iso ) ]
        print( f'{T:g}K: Bragg cross section without uij against the'
               f' proposed file: rms {out[T][0]:.2%}, largest'
               f' {out[T][1]:.2%} of the mean, total at most'
               f' {np.abs( tot[1] / tot[0] - 1 ).max():.2%}' )
    return out

def uij_check():
    # Structure factors of the proposed file against an independent sum over
    # its sites with their uij, and with the U23 of N1 and the off-diagonal
    # components of Be negated (which must fail).
    def flip( _el, u ):
        return [ *u[:3], -u[3], -u[4], -u[5] ]
    review.check_uij( prop_file(), produce.site_list(), produce.hall, flip,
                      'off-diagonal components negated' )

def uij_table():
    # Principal values (msd along the principal axes, Aa^2) and anisotropy
    # of the sites in phonondb and in the Materials Project at 293 and 20K.
    for key in ( 'phonondb', 'mp' ):
        p = review.phonopy_results( key )
        for lbl, s in p['sites'].items():
            w = [ v['U'] for v in s['axes'] ]
            u20 = p['uij_20K'][lbl]
            U = np.array( [ [ u20[0], u20[3], u20[4] ],
                            [ u20[3], u20[1], u20[5] ],
                            [ u20[4], u20[5], u20[2] ] ] )
            w20 = np.linalg.eigvalsh( U )
            print( f'{key}, {lbl}: principal values at 293K '
                   + ' '.join( f'{x:.5f}' for x in sorted( w ) )
                   + f' Aa^2, anisotropy {matutils.anisotropy( w ):.3f}'
                   f' (20K: {matutils.anisotropy( w20 ):.3f}), axes '
                   + ' '.join( v['name'] for v in s['axes'] ) )

# ----------------------------------------------------------------- dynamics

def vdos():
    E, g = review.read_curves( matutils.subdir( 'output' )
                               / 'vdos_phonondb.txt' )
    Em, gm = review.read_curves( matutils.subdir( 'output' )
                                 / 'vdos_mp.txt' )
    review.plot_vdos( [
        ( PROP, { e : compare.full_vdos( prop_file(), e )
                  for e in elements } ),
        ( ALT_PDB, { e : ( E, g[e] ) for e in elements } ),
        ( ALT_MP, { e : ( Em, gm[e] ) for e in elements } ) ],
                      fractions, 0.14 )

def low_energy_weight():
    # Weight and share of the msd at 293K (1/E coth(E/2kT)) of the curves
    # below the start of the grid of the file (31.5 meV).
    e0 = 0.0314989
    for lbl, f in dyn():
        txt = []
        for e in elements:
            E, g = compare.full_vdos( f, e )
            w = E > 1e-6
            m = np.zeros_like( E )
            x = E[w] / ( 2 * compare.KB * 293.15 )
            m[w] = g[w] / E[w] / np.tanh( x )
            lo = np.less_equal( E, e0 )
            share = np.trapezoid( m[lo], E[lo] ) / np.trapezoid( m, E )
            txt.append( f'{e} weight {np.trapezoid( g[lo], E[lo] ):.4f},'
                        f' msd share {share:.3f}' )
        print( f'{lbl}, below 31.5 meV: ' + ', '.join( txt ) )

def cv5( f, T ):
    return 5 * compare.cv_file( f, T )

def s5( f, T ):
    return 5 * compare.entropy_file( f, T )

def thermo_numbers():
    # Cv/Cp-1 and S/S_meas-1 of the candidates at the temperatures of Table
    # 4 of Furukawa and Reilly 1970.
    T, cp, S = produce.furukawa()
    c = { lbl : cv5( f, T ) for lbl, f in dyn() }
    s = { lbl : s5( f, T ) for lbl, f in dyn() }
    return T, cp, S, c, s

def justice_numbers():
    # The same against Table II of Justice 1969 (smoothed, from 30K).
    T, cp, S = produce.justice_smoothed()
    c = { lbl : cv5( f, T ) for lbl, f in dyn() }
    s = { lbl : s5( f, T ) for lbl, f in dyn() }
    return T, cp, S, c, s

def cp_minus_cv( T, cp, tref = 1000.0 ):
    # Estimate of Cp - Cv (J/(K mol Be3N2)) at temperatures T with Cp cp, as
    # A T Cp^2 (the Grueneisen relation with constant Grueneisen parameter
    # and bulk modulus), A from Cp of NIST-JANAF Be-061 at tref against the
    # harmonic Cv of the proposed file there. No thermal expansion or bulk
    # modulus of Be3N2 has been measured. This counts all anharmonicity at
    # tref as Cp - Cv.
    _, cpj, _ = compare.janaf( JANAF, tmin = tref, tmax = tref )
    a = ( cpj[0] - cv5( prop_file(), [ tref ] )[0] ) / ( tref * cpj[0]**2 )
    return a * np.asarray( T ) * np.asarray( cp )**2

def thermo():
    T, cp, S, c, s = thermo_numbers()
    compare.plot_thermo( list( dyn() ), T, cp / 5, S / 5,
                         'Furukawa and Reilly 1970', 315 )
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _ ), st in zip( dyn(), compare.styles( [ lb for lb, _
                                                        in dyn() ] ),
                               strict = True ):
        ax.plot( T, 100 * ( c[lbl] / cp - 1 ), label = lbl, **st )
    T1, cp1 = produce.justice()
    ax.axhline( 0, color = 'k', lw = 0.5 )
    ax.fill_between( T, -np.where( T > 100, 0.5, 1.0 ),
                     np.where( T > 100, 0.5, 1.0 ), color = '0.85',
                     label = 'uncertainty of Cp (Furukawa and Reilly)' )
    ax.plot( T, -100 * cp_minus_cv( T, cp ) / cp, 'k:', lw = 1,
             label = '-(Cp-Cv)/Cp, estimate from NIST-JANAF at 1000 K' )
    ax.plot( T1, 100 * ( cp1 / np.interp( T1, T, cp ) - 1 ), 'ks', ms = 3,
             mfc = 'none', label = compare.measured(
                 'Justice 1969 (another sample), Cp/Cp(Furukawa)-1' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Cv / Cp - 1 [%]' )
    ax.set_xlim( 0, 315 )
    ax.set_ylim( -75, 15 )
    ax.legend( frameon = False, fontsize = 7 )
    ax.set_title( 'Harmonic Cv against Cp of Furukawa and Reilly 1970',
                  loc = 'left' )
    plots.save( fig, 'heatcapacity.svg' )
    for t in [ x for x in TEMPS if x in list( T ) ]:
        i = list( T ).index( t )
        print( f'{t:g}K: Cp {cp[i]:.4g}, S {S[i]:.4g} J/(K mol Be3N2), '
               + ', '.join( f'{lbl}: Cv {pct( c[lbl][i] / cp[i] - 1, 1 )},'
                            f' S {pct( s[lbl][i] / S[i] - 1, 1 )}'
                            for lbl, _ in dyn() ) )
    justice_print( T, cp )

def justice_print( T, cp ):
    # Justice 1969 against Furukawa and Reilly 1970 and against the
    # candidates, and Cv against Cp less the estimate of Cp - Cv.
    Tj, cpj, Sj, cj, sj = justice_numbers()
    T1, cp1 = produce.justice()
    d = cp1 / np.interp( T1, T, cp ) - 1
    ranges = ( ( 25, 40 ), ( 40, 50 ), ( 50, 100 ), ( 100, 200 ),
               ( 200, 311 ) )
    for ( lo, hi ), m in zip( ranges, compare.in_ranges( T1, ranges ),
                              strict = True ):
        print( f'Justice Table I, {lo} to {hi}K ({m.sum()} points):'
               f' Cp/Cp(Furukawa)-1 mean {pct( d[m].mean(), 1 )}, sd'
               f' {100 * d[m].std():.1f}%, Cv/Cp-1 ' + ', '.join(
                   f'{lbl} {pct( ( cv5( f, T1[m] ) / cp1[m] - 1 ).mean(), 1 )}'
                   for lbl, f in dyn() ) )
    for t in ( 30, 40, 50, 70, 100, 150, 200, 250, 298.15 ):
        i = list( Tj ).index( t )
        dcv = cp_minus_cv( [ t ], [ cpj[i] ] )[0]
        print( f'Justice Table II {t:g}K: Cp {cpj[i]:.4g}'
               f' ({pct( cpj[i] / np.interp( t, T, cp ) - 1, 1 )} from'
               f' Furukawa), S {Sj[i]:.4g}, Cp-Cv estimate'
               f' {pct( dcv / cpj[i], 2 )} of Cp, ' + ', '.join(
                   f'{lbl}: Cv/Cp-1 {pct( cj[lbl][i] / cpj[i] - 1, 1 )},'
                   f' Cv/(Cp-(Cp-Cv))-1'
                   f' {pct( cj[lbl][i] / ( cpj[i] - dcv ) - 1, 1 )},'
                   f' S {pct( sj[lbl][i] / Sj[i] - 1, 1 )}'
                   for lbl, _ in dyn() ) )
    k = list( Tj ).index( 298.15 )
    for tref in ( 800, 1200 ):
        x = cp_minus_cv( [ 298.15 ], [ cpj[k] ], tref )[0] / cpj[k]
        print( f'Cp-Cv at 298.15K with A from {tref}K: {pct( x, 2 )} of Cp' )
    # Entropy from Cp - Cv up to 298.15K (its share of S at 298.15K).
    tt = np.linspace( 1, 298.15, 2000 )
    ds = np.trapezoid( cp_minus_cv( tt, np.interp( tt, T, cp ) ) / tt, tt )
    print( f'Entropy of Cp-Cv up to 298.15K: {ds:.3f} J/(K mol),'
           f' {pct( ds / Sj[k], 2 )} of S (Justice)' )
    for t in ( 25.29, 26.69, 28.11 ):
        print( f'Justice Table I {t}K: Cp {cp1[ list( T1 ).index( t ) ]:.4f}'
               f' J/(K mol), Furukawa {np.interp( t, T, cp ):.4f}' )

def debye_curves( f, T ):
    # Debye temperatures (per atom) of the harmonic Cv of data file f.
    return compare.debye_from_cv( T, compare.cv_file( f, T ) )

def debye():
    # Debye temperatures of the heat capacity (per atom) from 20 to 120K:
    # measured (Furukawa and Reilly Table 4, Justice Table I, Cp - Cv being
    # negligible there) and of the harmonic Cv of the candidates, and the
    # Debye temperatures at 0K of the candidates.
    T, cp, _ = produce.furukawa()
    T1, cp1 = produce.justice()
    tt = np.arange( 20.0, 121.0, 2.0 )
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles( [ lb for lb, _
                                                        in dyn() ] ),
                               strict = True ):
        ax.plot( tt, debye_curves( f, tt ), label = lbl, **st )
        th = compare.debye_from_t3( compare.cv_file( f, [ 1.0 ] )[0] )
        print( f'{lbl}: Debye temperature at 0K {th:.0f}K, at 25, 50, 100K '
               + ' '.join( f'{x:.0f}' for x in debye_curves(
                   f, [ 25, 50, 100 ] ) ) + 'K' )
    m = ( T >= 20 ) & ( T <= 120 )
    ax.plot( T[m], compare.debye_from_cv( T[m], cp[m] / 5 ), 'ko-', ms = 3,
             lw = 0.8, label = compare.measured(
                 'Furukawa and Reilly 1970 (Table 4)' ) )
    m1 = T1 <= 120
    ax.plot( T1[m1], compare.debye_from_cv( T1[m1], cp1[m1] / 5 ), 'ks',
             ms = 3, mfc = 'none', label = compare.measured(
                 'Justice 1969 (Table I points)' ) )
    print( 'Debye temperature of Furukawa and Reilly at 20, 30, 50, 100K: '
           + ' '.join( f'{x:.0f}' for x in compare.debye_from_cv(
               [ 20, 30, 50, 100 ], [ np.interp( t, T, cp ) / 5 for t
                                     in ( 20, 30, 50, 100 ) ] ) ) + 'K' )
    ranges = ( ( 25, 40 ), ( 40, 70 ) )
    for ( lo, hi ), k in zip( ranges, compare.in_ranges( T1, ranges ),
                              strict = True ):
        th = compare.debye_from_cv( T1[k], cp1[k] / 5 )
        print( f'Debye temperature of Justice, {lo} to {hi}K: mean'
               f' {th.mean():.0f}K, from {th.min():.0f} to {th.max():.0f}K' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Debye temperature of Cv or Cp [K]' )
    ax.set_xlim( 20, 120 )
    ax.legend( frameon = False, fontsize = 7 )
    ax.set_title( 'Debye temperatures per atom at low temperatures',
                  loc = 'left' )
    plots.save( fig, 'debye.svg' )

def msd():
    review.plot_msd( [ ( OLD, old_file() ), *dyn() ], elements, [],
                     tmin = 5, tmax = 600 )
    for lbl, f in [ ( OLD, old_file() ), *dyn() ]:
        m = { t : review.msd_at( f, t ) for t in ( 20, 293.15 ) }
        print( f'{lbl}: msd ' + ', '.join(
            f'{t:g}K ' + ' '.join( f'{e} {x:.5f}' for e, x in v.items() )
            for t, v in m.items() ) + ' Aa^2' )
    # Uiso of Reckeweg et al. 2003 (X-ray powder, 293K, N1 and N2
    # constrained to each other) against the msd of the curves at 293K.
    for r in produce.rows( 'reckeweg2003_table2.csv' ):
        u = float( r['uiso_pm2'] ) * 1e-4
        e = 'Be' if r['atom'] == 'Be' else 'N'
        print( f'Reckeweg 2003 {r["atom"]}: Uiso {u:.4f}({r["uiso_err_pm2"]})'
               f' Aa^2, constrained {r["constrained"]}, ' + ', '.join(
                   f'{u / review.msd_at( f, 293 )[e]:.2f} x msd of {lbl}'
                   for lbl, f in [ ( OLD, old_file() ), *dyn()[1:] ] ) )
    for k in ( 'phonondb', 'mp' ):
        p = review.phonopy_results( k )
        print( f'phonopy, {k}, mesh {p["mesh"]}: msd at 293K ' + ' '.join(
            f'{e} {v["msd"]:.5f}' for e, v in p['elements'].items() )
               + ', 20K ' + ' '.join( f'{e} {v:.5f}' for e, v
                                      in p['msd_20K'].items() ) + ' Aa^2' )

# ----------------------------------------------------- cross sections

def xs():
    review.plot_xs( [ ( OLD, old_file(), '--' ), ( PROP, prop_file(), '-' ) ],
                    ( 293.15, 20 ) )

def xs_numbers():
    # Differences of the total cross sections of the proposed file and of
    # the alternatives to the file of NCrystal, 0.5 to 12 Aa.
    for T in ( 293.15, 20 ):
        ref = compare.total_xs( review.load( old_file(), '', T ), WL )
        for lbl, f in dyn():
            d = compare.total_xs( review.load( f, '', T ), WL ) / ref - 1
            print( f'{T:g}K, total, {lbl} against NCrystal 4.4.6: mean'
                   f' {np.mean( d ):+.2%}, from {d.min():+.2%} to'
                   f' {d.max():+.2%}' )
        nb = [ compare.total_xs( review.load( f, ';bragg=0', T ), WL )
               for f in ( old_file(), prop_file(), pdb_file(), mp_file() ) ]
        print( f'{T:g}K, without Bragg at 1, 4 and 12 Aa: ' + ', '.join(
            ' '.join( f'{np.interp( w, WL, x ):.3f}' for w in ( 1, 4, 12 ) )
            for x in nb ) + ' barn/atom (4.4.6, proposed, phonondb, MP)' )

def element_exfor():
    # Total cross sections of N2 gas and Be metal in EXFOR from 0.5 to 10 eV
    # (per atom, above the phonon and molecular energies, below resonances)
    # against free atoms of the element data of NCrystal (bound cross section
    # times (A/(A+1))^2, and absorption as 1/v).
    for el, subs in ( ( 'N', ( '11150004', '13728002' ) ),
                      ( 'Be', ( '13733002', ) ) ):
        ad = NC.atomDB( el )
        A = ad.averageMassAMU() / 1.00866491595
        for s in subs:
            E, xs_, _ = compare.exfor( s )
            E, xs_ = np.asarray( E ), np.asarray( xs_, dtype = float )
            sel = ( E >= 0.5 ) & ( E <= 10 )
            free = ad.scatteringXS() * ( A / ( A + 1 ) )**2 \
                + ad.captureXS() * np.sqrt( 0.0253 / E[sel] )
            r = xs_[sel] / free
            print( f'EXFOR {s} ({el}): measured / NCrystal (free atom) from'
                   f' 0.5 to 10 eV: {r.mean():.4f} (scatter {r.std():.3f},'
                   f' {sel.sum()} points)' )

# ------------------------------------------------------- ncrystal-datalib

def validation():
    T, cp, S, c, s = thermo_numbers()
    i = { t : list( T ).index( t ) for t in ( 20, 50, 100, 150, 200,
                                              298.15 ) }
    def dc( lbl, t, digits = 0 ):
        return pct( c[lbl][i[t]] / cp[i[t]] - 1, digits )
    def ds( lbl, t ):
        return pct( s[lbl][i[t]] / S[i[t]] - 1, 1 )
    def below( lbl, t, digits = 0 ):
        return f'{100 * ( 1 - c[lbl][i[t]] / cp[i[t]] ):.{digits}f}%'
    T1, cp1 = produce.justice()
    d1 = cp1 / np.interp( T1, T, cp ) - 1
    m40, m150 = compare.in_ranges( T1, ( ( 40, 100 ), ( 150, 311 ) ) )
    Tj, cpj, Sj, cj, sj_ = justice_numbers()
    k = { t : list( Tj ).index( t ) for t in ( 50, 298.15 ) }
    sj = Sj[k[298.15]]
    dcv = cp_minus_cv( [ 298.15 ], [ cpj[k[298.15]] ] )[0] / cpj[k[298.15]]
    def dj( lbl, t, digits = 0 ):
        return pct( cj[lbl][k[t]] / cpj[k[t]] - 1, digits )
    def dsj( lbl ):
        return pct( sj_[lbl][k[298.15]] / sj - 1, 1 )
    m = { lbl : review.msd_at( f, 293 ) for lbl, f in dyn() }
    def dm( lbl, e ):
        return pct( m[lbl][e] / m[PROP][e] - 1, 1 )
    tot = {}
    ref = compare.total_xs( review.load( prop_file(), '', 293.15 ), WL )
    for lbl, f in dyn()[1:]:
        tot[lbl] = float( np.abs( compare.total_xs( review.load(
            f, '', 293.15 ), WL ) / ref - 1 ).max() )
    pdb_reason = (
        'VDOS from the PBEsol phonon calculation of mp-18337 in phonondb'
        ' (force constants of the conventional cell of 80 atoms, without'
        ' Born charges), the calculation behind the VDOS curves of'
        f' {fn}, there processed with OCLIMAX and extended below 31.5 meV'
        ' as E^2. Its harmonic heat capacity is further below the measured'
        f' one at all temperatures: {dc( ALT_PDB, 20 )} at 20 K,'
        f' {dc( ALT_PDB, 50 )} at 50 K, {dc( ALT_PDB, 100, 1 )} at 100 K'
        f' and {dc( ALT_PDB, 200, 1 )} at 200 K ({fn}: {dc( PROP, 20 )},'
        f' {dc( PROP, 50 )}, {dc( PROP, 100, 1 )} and'
        f' {dc( PROP, 200, 1 )}), and its entropy at 298.15 K is'
        f' {ds( ALT_PDB, 298.15 )} from the measured one'
        f' ({ds( PROP, 298.15 )}). Its mean squared displacements at 293 K'
        f' are {dm( ALT_PDB, "Be" )} (Be) and {dm( ALT_PDB, "N" )} (N) from'
        f' those of {fn}, and its total cross sections at 293 K differ from'
        f' them by at most {tot[ALT_PDB]:.1%}.' )
    mp_reason = (
        'VDOS from the force constants of the Materials Project (mp-18337,'
        ' pheasy, supercell of 320 atoms, with Born charges). Its harmonic'
        ' heat capacity is closer to the measured one below 100 K'
        f' ({dc( ALT_MP, 20 )} at 20 K, {dc( ALT_MP, 50 )} at 50 K,'
        f' {dc( ALT_MP, 100, 1 )} at 100 K, against {dc( PROP, 20 )},'
        f' {dc( PROP, 50 )} and {dc( PROP, 100, 1 )} for {fn}), but further'
        f' from it above 150 K ({dc( ALT_MP, 150, 1 )} at 150 K,'
        f' {dc( ALT_MP, 200, 1 )} at 200 K and {dc( ALT_MP, 298.15, 1 )} at'
        f' 298.15 K, against {dc( PROP, 150, 1 )}, {dc( PROP, 200, 1 )} and'
        f' {dc( PROP, 298.15, 1 )}), and its entropy at 298.15 K is'
        f' {ds( ALT_MP, 298.15 )} from the measured one'
        f' ({ds( PROP, 298.15 )}). Its mean squared displacements at 293 K'
        f' are {dm( ALT_MP, "Be" )} (Be) and {dm( ALT_MP, "N" )} (N) from'
        f' those of {fn}, and its total cross sections at 293 K differ from'
        f' them by at most {tot[ALT_MP]:.2%}.' )
    cp_comment = (
        'Adiabatic calorimetry of Furukawa and Reilly on a powder of 96.2'
        ' wt% Be3N2, corrected for its 3.7 wt% BeO and 0.04 wt% Be,'
        ' smoothed values from 20 to 315 K (estimated uncertainty 1% below'
        ' 100 K and 0.5% above). A water analysis, set aside by the'
        ' authors, would mean 2.7 wt% Be(OH)2 in the sample, not corrected'
        f' for. The harmonic Cv of {fn} is below Cp by {below( PROP, 20 )}'
        f' at 20 K, {below( PROP, 50 )} at 50 K, {below( PROP, 100, 1 )} at'
        f' 100 K and {below( PROP, 200, 1 )} at 200 K. Below 100 K it depends'
        ' mostly on the phonons below 30 meV, where its VDOS curves are'
        ' extended as E^2. phonondb (extra curve) gives'
        f' {dc( ALT_PDB, 20 )}, {dc( ALT_PDB, 50 )}, {dc( ALT_PDB, 100, 1 )}'
        f' and {dc( ALT_PDB, 200, 1 )}, the force constants of the'
        f' Materials Project (extra curve) {dc( ALT_MP, 20 )},'
        f' {dc( ALT_MP, 50 )}, {dc( ALT_MP, 100, 1 )} and'
        f' {dc( ALT_MP, 200, 1 )}. The calorimetry of Justice on another'
        ' sample (96.7% Be3N2, measured points, extra) is'
        f' {pct( d1[m40].mean(), 1 )} from Furukawa and Reilly on average'
        f' from 40 to 100 K and {pct( d1[m150].mean(), 1 )} above 150 K.'
        ' Below 40 K his points scatter (by up to 20%, as he states) and are'
        ' far lower. Against Justice the harmonic Cv at 50 and 298.15 K is'
        f' {dj( PROP, 50 )} and {dj( PROP, 298.15, 1 )} for {fn},'
        f' {dj( ALT_PDB, 50 )} and {dj( ALT_PDB, 298.15, 1 )} for phonondb'
        f' and {dj( ALT_MP, 50 )} and {dj( ALT_MP, 298.15, 1 )} for the'
        ' Materials Project. No thermal expansion or bulk modulus of Be3N2'
        ' has been measured: Cp-Cv, estimated from the Cp of NIST-JANAF at'
        ' 1000 K as proportional to T Cp^2, is about'
        f' {dcv:.1%} of Cp at 298.15 K and below 0.05% under 100 K. Above'
        ' about 230 K it exceeds the difference between'
        f' {fn} and the Materials Project, but it lowers all'
        ' curves alike and is shown to 315 K, the end of the measurements.'
        ' Below'
        ' 100 K all calculations are too stiff: the Debye temperature of'
        ' the measured heat capacity is about 1210 to 1240 K from 40 to'
        ' 60 K, that of the curves 1290 to 1500 K.' )
    soft = -compare.softening_file( prop_file(), [ 298.15 ],
                                    [ S[i[298.15]] / 5 ] )[0]
    s_comment = (
        'Entropy from the heat capacity measured by Furukawa and Reilly'
        ' (extrapolated below 20 K with a Debye function), with'
        f' S(298.15 K) = {S[i[298.15]]:.2f}(30) J/(K mol). The harmonic'
        f' entropy of {fn} is {ds( PROP, 100 )}, {ds( PROP, 200 )} and'
        f' {ds( PROP, 298.15 )} from it at 100, 200 and 298.15 K, that of'
        f' phonondb {ds( ALT_PDB, 100 )}, {ds( ALT_PDB, 200 )} and'
        f' {ds( ALT_PDB, 298.15 )}, that of the Materials Project'
        f' {ds( ALT_MP, 100 )}, {ds( ALT_MP, 200 )} and'
        f' {ds( ALT_MP, 298.15 )}. At 298.15 K this means phonon energies'
        f' about {soft:.1%}'
        f' too high on average for {fn}. Justice (extra, another sample)'
        f' gives {sj:.2f}(42) J/(K mol) at 298.15 K, against which the'
        f' harmonic entropy is {dsj( PROP )} for {fn}, {dsj( ALT_PDB )} for'
        f' phonondb and {dsj( ALT_MP )} for the Materials Project.' )
    return f'''\
# Validation of {fn} against the heat capacity
# and entropy measured by Furukawa and Reilly 1970 and Justice 1969.

[[datafile]]
file = "{produce.fn_pdb}"
label = "phonondb (PBEsol)"
reason = {q( pdb_reason )}
extra = true

[[datafile]]
file = "{produce.fn_mp}"
label = "Materials Project (pheasy)"
reason = {q( mp_reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = 315

[[plot.data]]
literature = "furukawa1970_be3n2"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "justice1969_be3n2"
divide_by = 5
gamma = [0, 0]
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 10
xmax = 315

[[plot.data]]
literature = "furukawa1970_be3n2_entropy"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "justice1969_be3n2_entropy"
divide_by = 5
gamma = [0, 0]
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum, phonon dispersion, Raman or \
infrared frequencies, elastic constants or reliable atomic displacements of \
alpha-Be3N2 were found, and no total cross sections of Be3N2 below 0.1 MeV \
are in EXFOR."
'''

def datalib():
    compare.export_validation( fn, validation() )
    for f in ( produce.fn_pdb, produce.fn_mp ):
        compare.export_datafile( f )
    T, cp, S = produce.furukawa()
    fref = { 'authors' : [ 'G.T.Furukawa', 'M.L.Reilly' ],
             'title' : 'Heat capacity and thermodynamic properties of'
             ' alpha-beryllium nitride, Be3N2, from 20 to 315 K',
             'publication' : 'Journal of Research of the National Bureau of'
             ' Standards A 74 (1970) 617-629', 'year' : 1970,
             'doi' : '10.6028/jres.074A.049' }
    origin = (
        ' of alpha-Be3N2 per mol of Be3N2, from 20 to 315 K, from Table 4'
        ' of the publication: adiabatic calorimetry of a powder of 96.23'
        ' wt% Be3N2, 3.73 wt% BeO and 0.04 wt% Be (from the chemical'
        ' analyses, a water analysis set aside), corrected for the BeO and'
        ' Be, smoothed. Estimated uncertainty 1% below 100 K and 0.5% above.'
        ' Rows below 20 K (extrapolated) left out.' )
    compare.export_literature(
        'furukawa1970_be3n2', fref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ] )
    compare.export_literature(
        'furukawa1970_be3n2_entropy', fref, 'Entropy (integral of Cp/T,'
        ' extrapolated below 20 K with a Debye function)' + origin,
        'entropy', [ { 'temperatures_K' : T.tolist(),
                       's_J_per_K_mol' : S.tolist() } ] )
    jref = { 'authors' : [ 'B.H.Justice' ],
             'title' : 'Heat capacities and thermodynamic properties of'
             ' alpha-beryllium nitride from 25 to 310 K',
             'publication' : 'Journal of Chemical and Engineering Data 14'
             ' (1969) 384-386', 'year' : 1969,
             'doi' : '10.1021/je60042a033' }
    jorigin = (
        ' of alpha-Be3N2 per mol of Be3N2 (1 cal = 4.1840 J), by adiabatic'
        ' calorimetry of a sample of 96.7% Be3N2, 2.7% BeO, 0.2% Be, 0.1% C'
        ' and 0.3% Fe, corrected for these impurities. Scatter within 0.5%'
        ' above 100 K, rising to 20% at 25 K, as stated.' )
    T1, cp1 = produce.justice()
    compare.export_literature(
        'justice1969_be3n2', jref, 'Heat capacity Cp' + jorigin
        + ' The 91 measured points of Table I, from 25 to 310 K.',
        'heat_capacity', [ { 'temperatures_K' : T1.tolist(),
                             'cp_J_per_K_mol' : cp1.tolist() } ] )
    Tj, _, Sj = produce.justice_smoothed()
    compare.export_literature(
        'justice1969_be3n2_entropy', jref, 'Entropy' + jorigin
        + ' Smoothed values of Table II from 30 to 310 K (with a Debye T^3'
        ' law below 25 K), S(298.15 K) = 8.17(10) cal/(K mol).', 'entropy',
        [ { 'temperatures_K' : Tj.tolist(),
            's_J_per_K_mol' : Sj.tolist() } ] )

def main():
    s = structures()
    review.plot_structures( s, 0, 'Be3N2' )
    review.print_distances( s, [ ( 'Be', 'N', 4 ) ] )
    a = s[0][1].scatter.xsect( wl = WL )
    for lbl, m, _ in s[1:]:
        print( f'Bragg {lbl}: rms difference to the proposed file'
               f' {bragg_rms( a, m.scatter.xsect( wl = WL ) ):.2%}' )
    uij_check()
    uij_effect()
    uij_table()
    vdos()
    low_energy_weight()
    thermo()
    debye()
    msd()
    xs()
    xs_numbers()
    element_exfor()
    review.summary( [ ( OLD, old_file() ), *dyn() ], elements )
    datalib()

if __name__ == '__main__':
    main()
