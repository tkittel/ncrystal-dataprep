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
# VDOS of the candidates (proposed: force constants of Larose and
# Brockhouse 1976, fit C b; the force constants of Chen and Brockhouse
# 1964, the Materials Project phonons of mp-91, and the curve of NCrystal
# 4.4.6), their phonon branches against the frequencies printed by Larose
# and Brockhouse, heat capacity against White and Collocott 1984, Debye
# temperatures from the entropy of NIST-JANAF, msd against Bullard et al.
# 1991 (Mossbauer), Butt et al. 1988 and the model of Sears and Shelley
# 1991, and total cross sections against
# EXFOR. Also the validation plots and data for ncrystal-datalib. Prints the
# numbers quoted in the README and the headers.

import functools

import NCrystal as NC
import numpy as np
import produce
from produce import fn, mass, table

from ncdataprep import bvk, compare, matutils, phonons, plots

out = matutils.subdir( 'output' )
inp = matutils.subdir( 'input' )
THZ = 4.135667696 # meV per THz

# Electronic heat capacity coefficient of W, gamma = 1.008 mJ/(K^2 mol), of
# the fit of Triplett et al. 1973 as given by White and Collocott 1984 (p.
# 1254), and the range used for the validation plots.
gamma = 1.008e-3
gamma_range = [ 0.95e-3, 1.07e-3 ]
white_doi = '10.1063/1.555728'
exfor_havens, exfor_schmunk = '12184002', '11634007'

# Directions of the phonons, as named in ncrystal-datalib: q = xi times the
# vector (units 2pi/a), the largest xi, and the polarisations of the
# branches (eigenvectors by symmetry along each direction, T doubly
# degenerate). Along [xi,xi,0], T1 (polarised along [1,-1,0], slope from
# c') and T2 (along [0,0,1], slope from c44). Along [xi,xi,xi] beyond the
# P point (xi=0.5) up to H (xi=1).
directions = {
    'Gamma-H' : ( ( 1, 0, 0 ), 1.0,
                  ( ( 'L', ( 1, 0, 0 ) ), ( 'T', ( 0, 1, 0 ) ) ) ),
    'Gamma-N' : ( ( 1, 1, 0 ), 0.5,
                  ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                    ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-P-H' : ( ( 1, 1, 1 ), 1.0,
                    ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ) }

def floats( name ):
    # Columns of a CSV table in input/ as float arrays (nan where empty).
    rows = table( name )
    return { k : np.array( [ float( r[k] or 'nan' ) for r in rows ] )
             for k in rows[0] if k not in ( 'panel', 'aQ_over_2pi' ) }

def white():
    # Recommended Cp and Cv of White and Collocott (Table 4) up to 3000K
    # (the bracketed values above left out): T, Cp, Cv (nan below 60K).
    t = floats( 'white1984_table4.csv' )
    k = t['bracketed'] == 0
    return t['T_K'][k], t['Cp'][k], t['Cv'][k]

def larose_points():
    # Frequencies of the [00xi]L branch printed in Figs. 3 and 2 of Larose
    # and Brockhouse: (xi, nu, error) near H, and (xi, error of xi) of the
    # phonon of 3.00 THz from the scans they accepted (panels a to d).
    f3 = floats( 'larose1976_fig3.csv' )
    rows = [ r for r in table( 'larose1976_fig2.csv' )
             if r['panel'] in 'abcd' ]
    f2 = np.array( [ [ float( r['zeta'] ), float( r['zeta_unc'] ) ]
                     for r in rows ] ).T
    return ( f3['zeta'], f3['nu_THz'], f3['nu_unc_THz'] ), tuple( f2 )

def butt():
    # B (Aa^2) at 293K and its error, from Table 1 of Butt et al.
    v = table( 'butt1988_table1.csv' )[0]['B_AA2']
    return float( v.split( '(' )[0] ), 0.01

def paren( v ):
    # Value and error of a number printed as 0.0847(3).
    x, d = v.rstrip( ')' ).split( '(' )
    dec = len( x.split( '.' )[1] ) if '.' in x else 0
    return float( x ), float( d ) * 10.0**-dec

# Wave number (1/Aa) of the 46.48 keV gamma rays of 183W (Bullard et al.
# 1991, p. 7411), k = E/(hbar c) with hbar c = 1973.27 eV Aa.
k_bullard = 46.48e3 / 1973.2698
alpha_bullard = ( 8.76, 0.10 )

def bullard():
    # msd (Aa^2) of W from the recoilless fraction f of Table II of Bullard
    # et al. 1991 (measured, without corrections for thermal expansion, f
    # with their alpha = 8.76(10)): f = exp(-k^2 msd). Errors: those of f
    # and the 1.0% of 1+alpha, in quadrature (the latter shifts all points
    # by the same 1.8e-5 Aa^2). Returns T, msd, error.
    rows = table( 'bullard1991_table2.csv' )
    T = np.array( [ float( r['T_K'] ) for r in rows ] )
    f, df = np.array( [ paren( r['f_alpha_8.76'] ) for r in rows ] ).T
    k2 = k_bullard**2
    da = alpha_bullard[1] / ( 1 + alpha_bullard[0] )
    return T, -np.log( f ) / k2, np.hypot( df / f, da ) / k2

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15 with
    # Table 1 (W: nu_m 6.74 THz, T_m 323K, alpha 1.872, f_-2 2.652, f_-1
    # 1.483, f_2 0.551), with f_-1 + (pi^2/3) alpha y^2 below y = 0.2.
    r = table( 'sears1991_tables.csv' )[0]
    y = np.asarray( T, dtype = float ) / float( r['T_m_K'] )
    J = np.where( y < 0.2, float( r['f_m1'] ) + np.pi**2 / 3
                  * float( r['alpha'] ) * y**2,
                  2 * float( r['f_m2'] ) * y + 1 / ( 6 * y )
                  - float( r['f_2'] ) / ( 360 * y**3 ) )
    return 39.904 * J / ( float( r['M'] ) * float( r['nu_m_THz'] ) ) / (
        8 * np.pi**2 )

lbl_larose = compare.proposed(
    'force constants of Larose and Brockhouse 1976 (fit C b, 22C)' )
lbl_chen = compare.candidate( 'force constants of Chen and Brockhouse 1964' )
lbl_mp = compare.candidate( 'Materials Project mp-91 (DFT, pheasy)' )
lbl_old = compare.old( 'Crocombette et al. 2015 (embedded atom potential)' )

def files():
    # Label and path of each candidate data file.
    return [ ( lbl_old, inp / fn ),
             ( lbl_larose, out / fn ),
             ( lbl_chen, out / fn.replace( '.ncmat', '_chen.ncmat' ) ),
             ( lbl_mp, out / fn.replace( '.ncmat', '_mp.ncmat' ) ) ]

def curves():
    # Label, VDOS (E in eV, g), msd(T), Cv(T) and S(T) of each candidate.
    res = []
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        res.append( ( lbl, ( E, g ), lambda t, f = f: NC.createInfo(
            f'{f};temp={t}K' ).atominfos[0].msd,
            lambda t, c = ( E, g ): compare.cv( *c, t ),
            lambda t, c = ( E, g ): compare.entropy( *c, t ) ) )
    return res

def styled( cs ):
    return zip( cs, compare.styles( [ c[0] for c in cs ] ), strict = True )

def plot_structures( plt ):
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    cs = [ ( 'data file, COD 9008558 (Wyckoff 1963, a=3.16469)', new, '-' ),
           ( 'COD 9006486 (Dubrovinsky and Saxena 1997, 298K, a=3.1648)',
             cif( 'cod_9006486.cif' ), '--' ),
           ( 'mp-91 (DFT, a=3.1703)', cif( 'mp-91.cif' ), ':' ) ]
    wl = np.linspace( 0.5, 5.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in cs:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
        print( f'{lbl}: density {m.info.density:.4f} g/cm3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'W at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, ( E, g ), *_ ), st in styled( cs ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        k = E > 0
        m = [ np.trapezoid( E[k]**p * g[k], E[k] )**( 1 / p )
              for p in ( -2, -1, 1 ) ]
        print( f'{lbl}: largest energy {1e3 * E[g > 1e-4 * g.max()].max():.1f}'
               ' meV, <E^-2>^-1/2, <E^-1>^-1, <E>: '
               + ' '.join( f'{1e3 * x:.2f}' for x in m ) + ' meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 30 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'vdos.svg' )

def cv_ref( T ):
    # Recommended Cv - gamma T of White and Collocott (Cp - gamma T below
    # 60K, where they print no Cv and Cp - Cv is below 0.01 J/(K mol)) at
    # their temperatures T.
    Tw, cp, cv = white()
    c = np.where( np.isnan( cv ), cp, cv ) - gamma * Tw
    return np.interp( T, Tw, c )

def plot_heatcapacity( plt, cs ):
    # Cv of the candidates against the recommended values, and their ratio.
    # Printed: Cv/(Cv_rec - gamma T) - 1 at some temperatures.
    Tw, cp, cv = white()
    sel = Tw <= 400
    Tw, cp, cv = Tw[sel], cp[sel], cv[sel]
    ref = cv_ref( Tw )
    T = np.geomspace( 2, 400, 200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, _, _, cvf, _ ), st in styled( cs ):
        axs[0].plot( T, [ cvf( t ) for t in T ], label = lbl, **st )
        r = np.array( [ cvf( t ) for t in Tw ] ) / ref - 1
        axs[1].plot( Tw, 100 * r, **st )
        print( f'{lbl}: Cv/(Cv_rec-gamma T)-1 at 5, 10, 20, 30, 40, 60, 100,'
               ' 200, 300K:', ' '.join( f'{100 * x:+.1f}%' for t, x in zip(
                   Tw, r, strict = True ) if t in ( 5, 10, 20, 30, 40, 60, 100,
                                                    200, 300 ) ) )
        k = ( Tw >= 10 ) & ( Tw <= 300 )
        print( f'{lbl}: largest |Cv/(Cv_rec-gamma T)-1| from 10 to 300K'
               f' {100 * np.abs( r[k] ).max():.1f}%' )
    lbl = compare.measured( 'White and Collocott 1984, Cp - gamma T' )
    axs[0].plot( Tw, cp - gamma * Tw, 'ko', ms = 3, mfc = 'none',
                 label = lbl )
    k = ~np.isnan( cv )
    axs[0].plot( Tw[k], cv[k] - gamma * Tw[k], 'k+', ms = 4,
                 label = compare.measured( 'White and Collocott 1984, Cv -'
                                           ' gamma T' ) )
    axs[1].plot( Tw, 100 * ( ( cp - gamma * Tw ) / ref - 1 ), 'ko', ms = 3,
                 mfc = 'none' )
    for t, e in ( ( 10, 5 ), ( 20, 2 ) ):
        axs[1].errorbar( [ t ], [ 0 ], [ e ], fmt = 'none', ecolor = 'k',
                         capsize = 3 )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 1e-3, 40 )
    axs[0].set_ylabel( 'Cv, and Cp - gamma T [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6.5, loc = 'lower right' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylim( -25, 25 )
    axs[1].set_xlim( 2, 400 )
    axs[1].set_ylabel( 'Against Cv - gamma T of\nWhite and Collocott'
                       ' 1984 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    plots.save( fig, 'heatcapacity.svg' )
    Tw, cp, cv = white()
    k = ~np.isnan( cv )
    print( 'White and Collocott: Cp - Cv at 100, 200, 300, 1000K:', ' '.join(
        f'{x:.2f}' for t, x in zip( Tw[k], cp[k] - cv[k], strict = True )
        if t in ( 100, 200, 300, 1000 ) ), 'J/(K mol)' )

def janaf_s( tmax = 1000 ):
    T, _, S = compare.janaf( 'W-002', 1.0, tmax )
    return T, S

def plot_debye( plt, cs ):
    # Debye temperatures from the entropy of NIST-JANAF (electronic part
    # removed) and from the recommended Cv of White and Collocott, and those
    # of the candidates (from their entropy). Printed: the entropy of the
    # candidates against NIST-JANAF.
    Tj, Sj = janaf_s()
    thj = compare.debye_from_entropy( Tj, Sj, gamma )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _, _, _, S ), st in styled( cs ):
        th = compare.debye_from_entropy( Tj, [ S( t ) for t in Tj ] )
        ax.plot( Tj, th, label = lbl, **st )
        print( f'{lbl}: S/(S_JANAF-gamma T)-1 at', ' '.join(
            f'{t:g}K {100 * ( S( t ) / ( s - gamma * t ) - 1 ):+.2f}%'
            for t, s in zip( Tj, Sj, strict = True )
            if t in ( 100, 200, 298.15, 500, 1000 ) ),
               '; Debye temperature from the entropy at 100, 298.15, 1000K',
               ' '.join( f'{x:.1f}K' for t, x in zip( Tj, th, strict = True )
                         if t in ( 100, 298.15, 1000 ) ) )
    ax.plot( Tj, thj, 'ko', ms = 3, label = compare.measured(
        'from the entropy of NIST-JANAF W-002' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Debye temperature from the entropy [K]' )
    ax.set_xlim( 0, 1000 )
    ax.legend( frameon = False, fontsize = 7, loc = 'lower right' )
    plots.save( fig, 'debye.svg' )
    print( 'NIST-JANAF: Debye temperature from the entropy at', ' '.join(
        f'{t:g}K {x:.1f}K' for t, x in zip( Tj, thj, strict = True )
        if t in ( 100, 200, 298.15, 500, 1000 ) ) )

def plot_msd( plt, cs ):
    T = np.linspace( 2, 1100, 120 )
    b, db = butt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _, msd, _, _ ), st in styled( cs ):
        ax.plot( T, [ msd( t ) for t in T ], label = lbl, **st )
        m = msd( 293 )
        print( f'{lbl}: msd at 20, 100, 293.15, 1000K', ' '.join(
            f'{msd( t ):.5f}' for t in ( 20, 100, 293.15, 1000 ) ),
               f'Aa^2, B(293.15K) {8 * np.pi**2 * msd( 293.15 ):.3f} Aa^2,'
               f' at 293K {m / ( b / ( 8 * np.pi**2 ) ):.3f} x Butt et al.,'
               f' {m / sears_msd( 293 ):.3f} x Sears and Shelley' )
    tb, ub, dub = bullard()
    for lbl, _, msd, _, _ in cs:
        print( f'{lbl}: msd / Bullard et al. at', ' '.join(
            f'{t:g}K {msd( t ) / u:.3f}' for t, u in zip( tb, ub,
                                                         strict = True ) ) )
    print( 'Bullard et al.: msd', ' '.join(
        f'{t:g}K {u:.6f}({du:.6f})' for t, u, du in zip( tb, ub, dub,
                                                        strict = True ) ),
           f'Aa^2, B(297K) {8 * np.pi**2 * ub[1]:.4f} Aa^2, k {k_bullard:.4f}'
           ' 1/Aa' )
    ax.errorbar( tb, ub, dub, fmt = 'kD', ms = 3, label = compare.measured(
        'Bullard et al. 1991 (Mossbauer, 183W)' ) )
    ax.errorbar( [ 293 ], [ b / ( 8 * np.pi**2 ) ],
                 [ db / ( 8 * np.pi**2 ) ], fmt = 'ko', ms = 4,
                 label = compare.measured( 'Butt et al. 1988 (B, 293 K)' ) )
    ts = np.array( [ 20, 50, 100, 200, 293, 500, 800, 1100 ] )
    ax.plot( ts, sears_msd( ts ), 'ks', ms = 4, mfc = 'none',
             label = 'model of Sears and Shelley 1991 (calculated)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 1100 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    print( f'Sears and Shelley: msd at 20, 293, 1000K {sears_msd( 20 ):.5f}'
           f' {sears_msd( 293 ):.5f} {sears_msd( 1000 ):.5f} Aa^2' )

def bvk_branches( shells, name, xi ):
    # Energies (meV) of the branches of a force constant model along a
    # direction at xi: {label: array}. Each polarisation of directions is an
    # eigenvector of the dynamical matrix there (checked), so its energy is
    # hbar sqrt(e.D.e).
    v, _, pol = directions[name]
    rs, phis = bvk.neighbours( shells )
    q = np.outer( xi, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    res = {}
    for lbl, p in pol:
        e = np.array( p, dtype = float ) / np.linalg.norm( p )
        De = D @ e
        lam = De @ e
        assert np.allclose( De, np.outer( lam, e ), atol = 1e-9 * D.max() )
        res[lbl] = bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV
    return res

@functools.cache
def mp_phonopy():
    return phonons.load_mp( inp / 'mp-91_force_constants.json.xz' )

def mp_branches( name, xi ):
    # As bvk_branches, for the force constants of mp-91: E^2 = e.D.e, the
    # sum over modes of |e.v|^2 E_mode^2, checked to be an eigenvalue (modes
    # with overlap above 0.001 within 1% in E^2) beyond xi = 0.02. The
    # cartesian axes of the Materials Project are along the cube edges. xi is
    # relative to the zone of its relaxed cell.
    v, _, pol = directions[name]
    ph = mp_phonopy()
    cell = ph.primitive.cell
    a = np.linalg.norm( cell[0] ) * 2 / 3**0.5
    qred = np.outer( xi, v ) @ cell.T / a
    ph.run_qpoints( qred, with_eigenvectors = True )
    f2 = ( ph.qpoints.frequencies * THZ )**2
    res = {}
    for lbl, p in pol:
        e = np.array( p, dtype = float ) / np.linalg.norm( p )
        ov = np.abs( np.einsum( 'i,qij->qj', e,
                                ph.qpoints.eigenvectors ) )**2
        E2 = ( ov * f2 ).sum( axis = 1 )
        bad = ( ov > 1e-3 ) & ( np.abs( f2 - E2[:, None] )
                                > 0.01 * E2[:, None] )
        assert not bad[ np.asarray( xi ) > 0.02 ].any(), name
        res[lbl] = np.sqrt( E2 )
    return res

def dispersion_models():
    # Label and function (direction, xi) -> branches (meV) of each candidate
    # with force constants.
    return [ ( lbl_larose, lambda n, x: bvk_branches(
                 produce.shells( 'Cb' ), n, x ) ),
             ( lbl_chen, lambda n, x: bvk_branches(
                 produce.shells( 'A' ), n, x ) ),
             ( lbl_mp, mp_branches ) ]

def plot_dispersion( plt ):
    # Branches of the candidates with force constants against the
    # frequencies printed by Larose and Brockhouse. Printed: the deviations
    # at those points, and the frequencies at H, N and P.
    ( x3, y3, d3 ), ( x2, dx2 ) = larose_points()
    models = dispersion_models()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.2 ), sharey = True,
                             layout = 'constrained', width_ratios = (
                                 1.0, 0.6, 1.0 ) )
    for ax, ( name, ( _, xmax, _ ) ) in zip( axs, directions.items(),
                                             strict = True ):
        xi = np.linspace( 0, xmax, 201 )
        for ( lbl, f ), st in zip( models, compare.styles(
                [ m[0] for m in models ] ), strict = True ):
            for i, y in enumerate( f( name, xi ).values() ):
                ax.plot( xi, y / THZ, label = lbl if i == 0 else None,
                         **{ **st, 'lw' : min( st.get( 'lw', 1 ), 1.2 ) } )
        if name == 'Gamma-H':
            ax.errorbar( x3, y3, d3, fmt = 'o', ms = 2.5, color = 'k',
                         mfc = 'none', mew = 0.7, elinewidth = 0.6,
                         label = compare.measured(
                             'Larose and Brockhouse 1976, 22C, L' ) )
            ax.errorbar( x2, np.full( len( x2 ), 3.0 ), xerr = dx2, fmt = 's',
                         ms = 2.5, color = 'k', mfc = 'none', mew = 0.7,
                         elinewidth = 0.6 )
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi (cubic cell)' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 7.2 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for lbl, f in models:
        L3 = f( 'Gamma-H', x3 )['L'] / THZ
        x = np.linspace( 0.1, 0.3, 2001 )
        L2 = f( 'Gamma-H', x )['L'] / THZ
        xi3 = np.interp( 3.0, L2, x )
        sym = { k : f( n, np.array( [ x ] ) )
                for k, n, x in ( ( 'H', 'Gamma-H', 1.0 ),
                                 ( 'N', 'Gamma-N', 0.5 ),
                                 ( 'P', 'Gamma-P-H', 0.5 ) ) }
        print( f'{lbl}: [00xi]L against Fig. 3 of Larose and Brockhouse',
               ' '.join( f'{100 * ( a / b - 1 ):+.1f}%' for a, b in zip(
                   L3, y3, strict = True ) ),
               f'(mean {100 * np.mean( L3 / y3 - 1 ):+.1f}%); 3.00 THz at'
               f' xi={xi3:.4f} (Fig. 2: {x2.min()} to {x2.max()});',
               ' '.join( f'{k} ' + '/'.join( f'{v[0] / THZ:.3f}'
                                             for v in d.values() )
                         for k, d in sym.items() ), 'THz' )

def elastic( f, a ):
    # Elastic constants c11, c44, c' (GPa) of a model (function (direction,
    # xi) -> branches in meV) with the cubic cell a (Aa), from the slopes
    # of its branches at xi=1e-3, and the Debye temperature at 0K from the
    # sound velocities in random directions.
    rho = 2 * mass * bvk.AMU / ( a * 1e-10 )**3
    xi = 1e-3
    def c( name, b ):
        k = 2 * np.pi * xi * np.linalg.norm( directions[name][0] ) / (
            a * 1e-10 )
        E = f( name, np.array( [ xi ] ) )[b][0] * bvk.MEV
        return rho * ( E / bvk.HBAR / k )**2 / 1e9
    return c( 'Gamma-H', 'L' ), c( 'Gamma-H', 'T' ), c( 'Gamma-N', 'T1' )

def theta0( energies, a ):
    # Debye temperature at T->0 (K) from the sound velocities of a model
    # (energies(q) in meV at cartesian q in 2pi/a), with the cubic cell a.
    u = np.random.default_rng( 2 ).normal( size = ( 20000, 3 ) )
    u /= np.linalg.norm( u, axis = 1 )[:, None]
    xi = 1e-3
    hv = energies( xi * u ) / ( 2 * xi * np.pi / a )
    ed3 = 18 * np.pi**2 / ( a**3 / 2 * ( hv**-3.0 ).sum( axis = 1 ).mean() )
    return ed3**( 1 / 3 ) * 1e-3 / compare.KB

def featherston( t ):
    # c11, c12, c44 (GPa) of Table III of Featherston and Neighbours at t (K).
    r = next( r for r in table( 'featherston1963_table3.csv' )
              if float( r['T_K'] ) == t )
    return tuple( 100 * float( r[k] ) for k in ( 'C11', 'C12',
                                                 'rhoV2sq_C44' ) )

def christoffel( c11, c12, c44 ):
    # Energies (meV) of the sound waves of elastic constants (GPa) at
    # cartesian q (2pi/a, small), with the density of the data file, for
    # theta0.
    rho = 2 * mass * bvk.AMU / ( produce.a * 1e-10 )**3
    def f( q ):
        k = np.linalg.norm( q, axis = 1 )
        d = q / k[:, None]
        G = np.einsum( 'ni,nj->nij', d, d ) * ( c12 + c44 )
        for i in range( 3 ):
            G[:, i, i] = ( c11 - c44 ) * d[:, i]**2 + c44
        v = np.sqrt( np.linalg.eigvalsh( G ) * 1e9 / rho )
        kk = 2 * np.pi * k / ( produce.a * 1e-10 )
        return bvk.HBAR * v * kk[:, None] / bvk.MEV
    return f

def elastic_constants():
    # Printed: elastic constants and Debye temperatures at 0K of the models,
    # and the Debye temperature at 0K of the heat capacity (T^3 term of the
    # fit of Triplett et al., 0.0346 mJ/(K^4 mol), as 12 pi^4 R / 5).
    for fit in ( 'A', 'Ba', 'Bb', 'Ca', 'Cb' ):
        sh = produce.shells( fit )
        c11, c44, cp = elastic( lambda n, x, sh = sh: bvk_branches( sh, n, x ),
                                produce.a )
        t0 = theta0( lambda q, sh = sh: bvk.energies( sh, mass, q ),
                     produce.a )
        print( f'fit {fit}: c11 {c11:.1f} c44 {c44:.1f} c\' {cp:.1f} GPa,'
               f' c12 {c11 - 2 * cp:.1f} GPa, Debye temperature at 0K'
               f' {t0:.1f}K' )
    ph = mp_phonopy()
    cell = ph.primitive.cell
    amp = np.linalg.norm( cell[0] ) * 2 / 3**0.5
    c11, c44, cp = elastic( mp_branches, amp )
    def emp( q ):
        ph.run_qpoints( q @ cell.T / amp )
        return ph.qpoints.frequencies * THZ
    print( f'mp-91 (a={amp:.4f}): c11 {c11:.1f} c44 {c44:.1f} c\' {cp:.1f}'
           f' GPa, c12 {c11 - 2 * cp:.1f} GPa, Debye temperature at 0K'
           f' {theta0( emp, amp ):.1f}K' )
    for t in ( 0, 300 ):
        c11, c12, c44 = featherston( t )
        print( f'Featherston and Neighbours at {t}K: c11 {c11:.1f} c44'
               f' {c44:.1f} c\' {( c11 - c12 ) / 2:.1f} GPa, c12 {c12:.1f}'
               ' GPa, Debye temperature at 0K of these'
               f' {theta0( christoffel( c11, c12, c44 ), produce.a ):.1f}K' )
    print( 'Triplett et al.: Debye temperature at 0K'
           f' {( 12 * np.pi**4 * compare.R / 5 / 0.0346e-3 )**( 1 / 3 ):.1f}K' )

def fits():
    # Printed: msd at 293.15K, entropy at 298.15K and Cv at 10, 20 and 40K
    # of all fits of Larose and Brockhouse (Table 2).
    Tj, Sj = janaf_s()
    s298 = Sj[Tj == 298.15][0] - gamma * 298.15
    for fit in ( 'A', 'Ba', 'Bb', 'Ca', 'Cb' ):
        Ew = produce.model( fit )
        E, g = bvk.vdos( Ew, 0.05 )
        ds = 100 * ( compare.entropy( E, g, 298.15 ) / s298 - 1 )
        print( f'fit {fit}: msd at 293.15K {bvk.msd( Ew, mass, 293.15 ):.5f}'
               f' Aa^2, S(298.15K) {ds:+.2f}%, Cv at 10, 20, 40K', ' '.join(
                   f'{100 * ( compare.cv( E, g, t ) / cv_ref( t ) - 1 ):+.1f}%'
                   for t in ( 10, 20, 40 ) ) )

def bragg():
    # Printed: Bragg cross sections of the candidates against the proposal
    # at 293.15, 20 and 1000K, at 0.6, 1, 2 and 4Aa.
    wl = np.array( [ 0.6, 1.0, 2.0, 4.0 ] )
    for t in ( 293.15, 20, 1000 ):
        ref = NC.load( f'{out / fn};temp={t}K;comp=bragg' )
        r0 = ref.scatter.xsect( wl = wl )
        for lbl, f in files():
            m = NC.load( f'{f};temp={t}K;comp=bragg' )
            print( f'{lbl}: Bragg at {t}K and 0.6, 1, 2, 4Aa against the'
                   ' proposal', ' '.join(
                       f'{100 * ( x / y - 1 ):+.1f}%' for x, y in zip(
                           m.scatter.xsect( wl = wl ), r0, strict = True ) ) )

def plot_xs( plt ):
    # Total cross sections of the candidates at 293.15K against Havens 1947
    # and Schmunk 1960 (EXFOR), and the ratio to the proposal, of
    # polycrystals and without Bragg scattering. Printed: the parts of the
    # proposal at some wavelengths, and the data against the proposal.
    E = np.geomspace( 1e-3, 1.0, 600 )
    wl = NC.ekin2wl( E )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained', height_ratios = (
                                 1.0, 0.7 ) )
    ref = { cfg : compare.total_xs( NC.load(
        f'{out / fn};temp=293.15K{cfg}' ), wl ) for cfg in ( '', ';bragg=0' ) }
    fl = files()
    for ( lbl, f ), st in zip( fl, compare.styles( [ x[0] for x in fl ] ),
                               strict = True ):
        for cfg in ( '', ';bragg=0' ):
            xs = compare.total_xs( NC.load( f'{f};temp=293.15K{cfg}' ), wl )
            axs[0].plot( E, xs, label = lbl if not cfg else None,
                         **{ **st, **( { 'alpha' : 0.5 } if cfg else {} ) } )
            axs[1].plot( E, 100 * ( xs / ref[cfg] - 1 ),
                         **{ **st, **( { 'alpha' : 0.5 } if cfg else {} ) } )
            r = xs / ref[cfg] - 1
            print( f'{lbl}{cfg or ""}: total at 293.15K against the proposal'
                   f' from {100 * r.min():+.2f}% to {100 * r.max():+.2f}%' )
    m = NC.load( f'{out / fn};temp=293.15K' )
    for sub, mk, name in ( ( exfor_havens, 'ks', 'Havens 1947' ),
                           ( exfor_schmunk, 'ko', 'Schmunk 1960' ) ):
        Ex, x, _ = compare.exfor( sub )
        k = Ex <= 1.0
        axs[0].plot( Ex[k], x[k], mk, ms = 3, mfc = 'none',
                     label = compare.measured( f'{name} (EXFOR {sub})' ) )
        r = x[k] / compare.total_xs( m, NC.ekin2wl( Ex[k] ) )
        for lo, hi in ( ( 0, 0.0041 ), ( 0.0041, 0.1 ), ( 0.1, 1.0 ) ):
            s = ( Ex[k] >= lo ) & ( Ex[k] < hi )
            if s.any():
                print( f'{name}: against the proposal at {lo:g} to {hi:g} eV:'
                       f' median {np.median( r[s] ):.3f} ({r[s].min():.2f} to'
                       f' {r[s].max():.2f}, {s.sum()} points)' )
    axs[0].set_title( 'At 293.15K, polycrystal (faint: without Bragg'
                      ' scattering)', loc = 'left', fontsize = 9 )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Against the proposal [%]' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( E[0], E[-1] )
    axs[1].set_ylim( -6, 6 )
    plots.save( fig, 'xs.svg' )
    for w in ( 1.0, 1.8, 4.0, 6.0 ):
        parts = { c : NC.load( f'{out / fn};temp=293.15K;comp={c}'
                               ).scatter.xsect( wl = w )
                  for c in ( 'inelas', 'bragg', 'elas' ) }
        print( f'proposal at 293.15K and {w}Aa: inelastic'
               f' {parts["inelas"]:.3f}, Bragg {parts["bragg"]:.3f},'
               f' incoherent elastic {parts["elas"] - parts["bragg"]:.3f},'
               f' absorption {m.absorption.xsect( wl = w ):.3f} barn' )

def r4( y ):
    return [ float( f'{v:.4g}' ) for v in y ]

line_reason = ( 'Each branch is computed from the force constants at steps'
                ' of 0.01 in xi, smooth by construction.' )
branch_reason = ( 'Branches are labelled by their polarisation, fixed by'
                  ' symmetry along each direction (checked as eigenvectors'
                  ' of the dynamical matrix): L along the wave vector, T'
                  ' (two equal branches) across it, and along [xi,xi,0] T1'
                  ' along [1,-1,0] and T2 along [0,0,1].' )
validation = f"""\
# Validation of {fn} against measured total cross sections, mean squared
# displacements and Debye-Waller factor, evaluated heat capacities and
# entropies, and the phonon dispersion measured at 22 C.

[[datafile]]
file = "W_sg229_chen.ncmat"
label = "force constants of Chen and Brockhouse"
reason = "Phonons of the force constants that Chen and Brockhouse 1964 fitted \
to the dispersion they measured at room temperature, without the elastic \
constants: entropy within 0.6% of NIST-JANAF from 100 to 298 K, but heat \
capacity 17% below the recommended one at 10 K, and a mean squared \
displacement at 293 K 5% below that of W_sg229.ncmat and 8% below the one \
measured by Bullard et al. 1991 at 297 K (Bragg cross section 0.9% higher \
than that of W_sg229.ncmat at 1 Aa wavelength, 2.2% at 0.6 Aa)."

[[datafile]]
file = "W_sg229_crocombette.ncmat"
label = "embedded atom potential (Crocombette et al.)"
reason = "A curve digitised from Fig. 2 of Crocombette et al. 2015: the \
phonon spectrum of an embedded atom potential, which ends at 22.7 \
meV, where the force constants fitted to the measured phonons reach 27.5 meV. \
Mean squared displacement 29% above the one measured by Bullard et al. 1991 \
at 297 K and 20 to 31% above from 80 to 1067 K (Bragg cross section 5% \
lower than that of W_sg229.ncmat at 1 Aa wavelength, 12% at 0.6 Aa), \
entropy 14% above NIST-JANAF at 298 K."
extra = true

[[datafile]]
file = "W_sg229_mp.ncmat"
label = "Materials Project mp-91"
reason = "Phonons from DFT (Materials Project, pheasy): mean squared \
displacement at 293 K within 0.1% of W_sg229.ncmat, but L phonons along \
[xi,0,0] 7 to 14% below those measured near H, and heat capacity 10% above \
the recommended one at 30 K and 16% below at 10 K."
extra = true

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0", "temp=20K"]
comment = "Absorption is most of the cross section of tungsten (18.3 barn at \
25 meV), and Bragg and incoherent elastic scattering most of the rest: at 1 \
Aa wavelength inelastic scattering is 0.64 barn of the total 14.7 barn. So \
the phonon spectra change the total by at most 0.1%, through the Bragg peaks. \
Below 0.1 eV, Havens et al. 1947 and Schmunk et al. 1960 scatter by up to 6 \
and 8% around the curve. Above 0.1 eV they are 5 to 6% higher, from the tails \
of the resonances of the isotopes (4.15 eV and above), which are not \
modelled. Knopf and Waschkowski 1987 are 7% below the curve at 0.57 meV and \
6% above at 1.26 eV, Mezentseva et al. 2006 (on request, no uncertainty \
given) 12% above at 1.25 meV: these test absorption and the free atom cross \
section, not the phonons. Not \
shown: Antonov et al. 1978 (EXFOR 41584004, 20(1) barn at 25.3 meV, \
extrapolated as 1/v from 4.5 to 82 m/s) and Kim et al. 2003 (EXFOR 31581002, \
uncertainties of 9 to 17 barn)."
xmin = 3e-4
xmax = 3

[[plot.data]]
exfor = "{exfor_havens}"

[[plot.data]]
exfor = "{exfor_schmunk}"

[[plot.data]]
exfor = "22045007"

[[plot.data]]
exfor = "41491002"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The recommended values of White and Collocott 1984 are an \
evaluation: below 25 K the fit of Triplett et al. 1973 (representative within \
5% at 10 K and 2% at 20 K), up to 300 K an analysis of the measurements of \
Clusius and Franzosini 1959 and DeSorbo 1958. W_sg229.ncmat is within 5.6% \
from 10 to 300 K. The force constants fitted without the elastic constants \
(Chen and Brockhouse 1964) give 17% too little at 10 K. Above room \
temperature Cp rises above any harmonic Cv (Cp - Cv is 0.15 J/(K mol) at 300 \
K and 0.66 J/(K mol) at 1000 K)."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "white1984_w"
gamma = [{gamma_range[0]:.2e}, {gamma_range[1]:.2e}]
gamma_reference = "{white_doi}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
W_sg229.ncmat is 3.2% above NIST-JANAF at 100 K, 0.9% at 298 K and 0.8% below \
at 1000 K: the Debye temperatures from the entropy fall from 323 K at 100 K \
to 307 K at 1000 K, as the phonons soften on heating."
xmin = 20
xmax = 1000

[[plot.data]]
literature = "janaf_w002_w_entropy"
gamma = [{gamma_range[0]:.2e}, {gamma_range[1]:.2e}]
gamma_reference = "{white_doi}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Bullard et al. 1991 measured the recoilless fraction f of the \
46.48 keV gamma rays of 183W in tungsten from 80 to 1067 K, converted to msd \
with f = exp(-k^2 msd) (errors about 1%, mostly from their internal \
conversion coefficient). W_sg229.ncmat is 2.3% below at 297 K and 1 to 3% \
below from 80 to 669 K, so its Bragg cross section at 297 K is 0.4% too \
high at 1 Aa wavelength. On heating the measured msd rises 2.4% faster than \
the harmonic curve from 297 to 968 K (4.8% above it at 968 K: Bragg cross \
section 2.2% too high at 1 Aa wavelength, 4.1% at 0.6 Aa), and is 7.4% \
above at 1067 K, a point the authors left out of their fit. B = 0.18(1) \
Aa^2 of Butt et al. 1988 (three diffraction studies) is 6% above Bullard et \
al., within its error. The force constants of \
Chen and Brockhouse give 7 to 12% less than Bullard et al., the Materials \
Project mp-91 (on request) the same as W_sg229.ncmat within 0.2%."
xmin = 2
xmax = 1100

[[plot.data]]
literature = "bullard1991_w"
element = "W"

[[plot.data]]
literature = "butt1988_w"
element = "W"

[[plot.data]]
literature = "sears1991_w"
element = "W"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of tungsten was found: those in \
the literature are calculated from force constants fitted to the measured \
dispersion."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-H", "Gamma-N", "Gamma-P-H"]
comment = "Larose and Brockhouse 1976 printed only the L phonons near H (Fig. \
3) and the position of the L phonon of 3.00 THz (Fig. 2) measured at 22 C. \
Their other frequencies, and those of Chen (1964, a thesis) used in the same \
fit, are only in a deposited table, so they are not shown. W_sg229.ncmat has \
the force constants of their fit to all these phonons and the elastic \
constants (within 0.8% on average of the printed points), on request those \
of Chen and Brockhouse 1964 (2.7% above near H) and the Materials Project \
mp-91 (11% below near H). xi is along [xi,0,0], [xi,xi,0] and \
[xi,xi,xi] in reciprocal units of the cubic cell (H at xi=1, N at 0.5, P at \
0.5)."
max_shown = 9
max_shown_reason = "The two measured series and the seven branches of the \
force constants of W_sg229.ncmat."

[[plot.data]]
literature = "larose1976_w"

[[plot.data]]
literature = "larose1976_w_bvk"
line = true
line_reason = "{{line_reason}}"
branch_reason = "{{branch_reason}}"
vdos_of_cfg = ""

[[plot.data]]
literature = "chen1964_w_bvk"
line = true
line_reason = "{{line_reason}}"
branch_reason = "{{branch_reason}}"
vdos_of_datafile = "W_sg229_chen.ncmat"
extra = true

[[plot.data]]
literature = "materialsproject_mp91_w"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.01 in xi, checked by eye to be smooth."
branch_reason = "{{branch_reason}}"
vdos_of_datafile = "W_sg229_mp.ncmat"
extra = true
"""

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def branches( f, T = None ):
    # Series of the branches of a model (function (direction, xi) ->
    # branches in meV) at steps of 0.01 in xi, for ncrystal-datalib.
    series = []
    for name, ( _, xmax, _ ) in directions.items():
        xi = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100, 2 )
        for lbl, y in f( name, xi ).items():
            s = { 'temperature_K' : float( T ) } if T else {}
            series.append( { **s, 'direction' : name, 'branch' : lbl,
                             'xi' : [ float( v ) for v in xi ],
                             'energy_meV' : r4( y ) } )
    return series

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data files of the other candidates.
    compare.export_validation( fn, validation.format(
        line_reason = line_reason, branch_reason = branch_reason ) )
    for f in ( 'W_sg229_chen.ncmat', 'W_sg229_crocombette.ncmat',
               'W_sg229_mp.ncmat' ):
        compare.export_datafile( f )
    white_ref = ref( [ 'G.K.White', 'S.J.Collocott' ], 'Heat capacity of'
                     ' reference materials: Cu and W', 'Journal of Physical'
                     ' and Chemical Reference Data 13 (1984) 1251-1257',
                     1984, white_doi )
    t = floats( 'white1984_table4.csv' )
    k = ( t['bracketed'] == 0 ) & ( t['T_K'] <= 1000 )
    compare.export_literature(
        'white1984_w', white_ref,
        'Heat capacity Cp of tungsten from 1 to 1000 K, as recommended in'
        ' Table 4 of the publication: below 25 K the fit of Triplett et al.'
        ' 1973 to their measurements from 0.35 to 25 K (Cp = 1.008T +'
        ' 0.0346T^3 + 2.84e-8 T^7 mJ/(K mol)), representative of pure'
        ' tungsten within 5% at 10 K and 2% at 20 K, from 25 to 300 K the'
        ' analysis of Reilly and Furukawa of the measurements of Clusius and'
        ' Franzosini 1959 and DeSorbo 1958, above from ten sets of'
        ' measurements. An evaluation, so shown as calculated.',
        'heat_capacity', [ { 'temperatures_K' : t['T_K'][k],
                             'cp_J_per_K_mol' : t['Cp'][k] } ],
        calculated = True )
    T, _, S = compare.janaf( 'W-002' )
    k = ( T >= 100 ) & ( T <= 1000 )
    compare.export_literature(
        'janaf_w002_w_entropy', ref(
            [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
            ' Edition, table W-002 (tungsten, crystal)', 'Journal of Physical'
            ' and Chemical Reference Data, Monograph 9 (1998)', 1998,
            '10.18434/T42S31' ),
        'Entropy of tungsten from 100 to 1000 K, from table W-002 of'
        ' NIST-JANAF (S(298.15 K) = 32.66 J/(K mol)). An evaluation of'
        ' calorimetry, so shown as calculated.',
        'entropy', [ { 'temperatures_K' : T[k], 's_J_per_K_mol' : S[k] } ],
        calculated = True )
    b, db = butt()
    compare.export_literature(
        'butt1988_w', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                             'G.Heger' ], 'Compilation of temperature factors'
                           ' of cubic elements', 'Acta Crystallographica A44'
                           ' (1988) 396-398', 1988,
                           '10.1107/S0108767387011929' ),
        'Debye-Waller factor of tungsten at 293 K, the value recommended in'
        ' Table 1 of the publication from three diffraction measurements'
        ' (Table 2), corrected for thermal diffuse scattering (with rare'
        ' exceptions among the elements compiled).',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b ],
                              'b_err_AA2' : [ db ] } ] )
    tb, ub, dub = bullard()
    compare.export_literature(
        'bullard1991_w', ref( [ 'B.R.Bullard', 'J.G.Mullen', 'G.Schupp' ],
                              'Mossbauer line-shape parameters for 183W and'
                              ' 191Ir in metallic tungsten and iridium',
                              'Physical Review B 43 (1991) 7405-7415', 1991,
                              '10.1103/PhysRevB.43.7405' ),
        'Mean squared displacement along a direction of the atoms of'
        ' tungsten metal from 80 to 1067 K, from the recoilless fraction f'
        ' of the 46.48 keV gamma rays of 183W measured by Mossbauer'
        ' transmission spectroscopy (Table II of the publication, without'
        ' corrections for thermal expansion). Converted with f ='
        ' exp(-k^2 msd), k = E/(hbar c) = 23.555 1/Aa. The table gives'
        ' f/(1+alpha), and f with the internal conversion coefficient alpha'
        ' = 8.76(10) that the authors fitted with a Debye model (with'
        ' corrections for thermal expansion, the point at 1067 K left out).'
        ' The errors combine those of f and the 1.0% of 1+alpha (which'
        ' shifts all values by the same 1.8e-5 Aa^2).',
        'msd', [ { 'temperatures_K' : tb, 'msd_AA2' : r4( ub ),
                   'msd_err_AA2' : r4( dub ) } ] )
    ts = np.array( [ 10, 20, 50, 77, 100, 150, 200, 293, 400, 600, 800,
                     1000 ], dtype = float )
    compare.export_literature(
        'sears1991_w', ref( [ 'V.F.Sears', 'S.A.Shelley' ], 'Debye-Waller'
                            ' factor for elemental crystals', 'Acta'
                            ' Crystallographica A47 (1991) 441-446', 1991,
                            '10.1107/S0108767391002970' ),
        'Debye-Waller factor B of tungsten from the model of the publication'
        ' (eqs. 14 and 15, with f_-1 below T = 0.2 T_m), with the'
        ' coefficients of its Table 1 for W (nu_m 6.74 THz, T_m 323 K, alpha'
        ' 1.872, f_-2 2.652, f_-1 1.483, f_2 0.551), fitted to the phonon'
        ' spectrum of Higuera, Brotzen, Smith and Wakabayashi, Physical'
        ' Review B 31 (1985) 730, https://doi.org/10.1103/PhysRevB.31.730.'
        ' Calculated from these coefficients at the'
        ' temperatures given'
        ' (B = 0.161 Aa^2 at 293 K, as in Table 2 of the publication).',
        'debye_waller_b', [ { 'temperatures_K' : ts, 'b_AA2' : r4(
            8 * np.pi**2 * sears_msd( ts ) ) } ], calculated = True )
    larose_ref = ref( [ 'A.Larose', 'B.N.Brockhouse' ], 'Lattice vibrations'
                      ' in tungsten at 22 C studied by neutron scattering',
                      'Canadian Journal of Physics 54 (1976) 1819-1823', 1976,
                      '10.1139/p76-215' )
    ( x3, y3, d3 ), ( x2, _ ) = larose_points()
    compare.export_literature(
        'larose1976_w', larose_ref,
        'Phonon frequencies of the longitudinal branch along [0,0,xi] of'
        ' tungsten single crystals at 22 C, measured by inelastic neutron'
        ' scattering (triple-axis spectrometer), as printed in the figures of'
        ' the publication: near H from constant-Q scans (Fig. 3, with'
        ' errors), and the wave vector of the phonon of 3.00 THz from'
        ' constant-energy scans at four positions in reciprocal space (Fig.'
        ' 2, panels a to d, xi = 0.174(5) to 0.1945(60)). The other measured'
        ' frequencies were deposited and not printed. xi in reciprocal units'
        ' of the cubic cell.',
        'dispersion', [ { 'temperature_K' : 295.15, 'direction' : 'Gamma-H',
                          'branch' : 'L', 'xi' : x3, 'frequency_THz' : y3,
                          'frequency_err_THz' : d3 },
                        { 'temperature_K' : 295.15, 'direction' : 'Gamma-H',
                          'branch' : 'L', 'xi' : x2,
                          'frequency_THz' : [ 3.0 ] * len( x2 ) } ] )
    models = dispersion_models()
    compare.export_literature(
        'larose1976_w_bvk', larose_ref,
        'Phonon branches of tungsten calculated from the third-neighbour'
        ' Born-von Karman model fitted by Larose and Brockhouse to the phonon'
        ' frequencies they measured at 22 C, those of Chen and Brockhouse'
        ' 1964 and the elastic constants of Featherston and Neighbours 1963'
        ' (force constants of fit C b of their Table 2), along [xi,0,0],'
        ' [xi,xi,0] and [xi,xi,xi] in reciprocal units of the cubic cell, at'
        ' steps of 0.01 in xi.', 'dispersion',
        branches( models[0][1], 295.15 ), calculated = True )
    compare.export_literature(
        'chen1964_w_bvk', larose_ref,
        'Phonon branches of tungsten calculated from the third-neighbour'
        ' Born-von Karman model that S. H. Chen and B. N. Brockhouse (Solid'
        ' State Communications 2 (1964) 73,'
        ' https://doi.org/10.1016/0038-1098(64)90043-2) fitted to the phonon'
        ' dispersion they measured at room temperature (force constants of'
        ' fit A of Table 2 of the publication), along [xi,0,0], [xi,xi,0]'
        ' and [xi,xi,xi] in reciprocal units of the cubic cell, at steps of'
        ' 0.01 in xi.', 'dispersion', branches( models[1][1] ),
        calculated = True )
    compare.export_literature(
        'materialsproject_mp91_w', ref(
            [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
              'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
              'K.A.Persson' ], 'Commentary: The Materials Project: A'
            ' materials genome approach to accelerating materials'
            ' innovation', 'APL Materials 1 (2013) 011002', 2013,
            '10.1063/1.4812323' ),
        'Phonon branches of tungsten calculated with phonopy from the force'
        ' constants of the Materials Project (DFT, pheasy, relaxed a = 3.1556'
        ' Aa), entry mp-91, https://www.materialsproject.org/materials/mp-91,'
        ' along [xi,0,0], [xi,xi,0] and [xi,xi,xi] in reciprocal units of'
        ' the cubic cell, at steps of 0.01 in xi.', 'dispersion',
        branches( models[2][1] ), calculated = True, terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms' )

def main():
    plt = plots.plt()
    cs = curves()
    plot_structures( plt )
    plot_vdos( plt, cs )
    plot_heatcapacity( plt, cs )
    plot_debye( plt, cs )
    plot_msd( plt, cs )
    plot_dispersion( plt )
    elastic_constants()
    fits()
    bragg()
    plot_xs( plt )
    datalib()

if __name__ == '__main__':
    main()
