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
# VDOS of the candidates (proposed: force constants of Mizuki et al. 1985;
# the Debye model of results/, the force constants of Buchenau et al. 1984
# at 293 and 100K, own DFPT, and the curve of NCrystal 4.4.6), their phonon
# branches against the energies measured by Mizuki et al., Debye
# temperatures, heat capacity against Roberts 1957, Furukawa and Ishihara
# 1970 and Rakhmenkulov et al. 1976, msd against Peng et al. 1996 and Sears
# and Shelley 1991, total cross sections, and epithermal ones against
# Koester et al. 1985 and Havens 1952. Also the validation plots and data
# for ncrystal-datalib. Prints the numbers quoted in the README and the
# headers.

import NCrystal as NC
import numpy as np
import produce
from produce import (
    dfpt_modesum,
    dfpt_phonopy,
    fn,
    mass,
    peng_B,
    peng_T,
    table,
    theta_from_msd,
)
from scipy.optimize import brentq

from ncdataprep import bvk, compare, matutils, plots

out = matutils.subdir( 'output' )
exfor_havens = '11361007'
THZ = 4.135667696 # meV per THz

# L. M. Roberts, Proc. Phys. Soc. B 70 (1957) 738, p. 741: electronic heat
# capacity coefficient of Ba, gamma = 2.7(5) mJ/(K^2 mol) (adopted by Alcock
# et al. 1993), and the range used for the validation plots.
gamma = 2.7e-3
gamma_range = [ 2.2e-3, 3.2e-3 ]
roberts_doi = '10.1088/0370-1301/70/8/302'

# Directions of the measurements of Mizuki et al., as named in
# ncrystal-datalib: q = xi times the vector (units 2pi/a), the largest xi
# measured, and the polarisations of the branches (eigenvectors by
# symmetry along each direction, T doubly degenerate). Along [xi,xi,0], T1
# (the lower branch, polarised along [1,-1,0], slope from c') and T2 (along
# [0,0,1], slope from c44), as in Table I. Along [xi,xi,xi] beyond the P
# point (xi=0.5) up to H (xi=1).
directions = {
    'Gamma-H' : ( ( 1, 0, 0 ), 1.0,
                  ( ( 'L', ( 1, 0, 0 ) ), ( 'T', ( 0, 1, 0 ) ) ) ),
    'Gamma-N' : ( ( 1, 1, 0 ), 0.5,
                  ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                    ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-P-H' : ( ( 1, 1, 1 ), 1.0,
                    ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ) }
# Table I of Mizuki et al. labels the directions [xi00], [xixi0], [xixixi].
table_directions = { '[x00]' : 'Gamma-H', '[xx0]' : 'Gamma-N',
                     '[xxx]' : 'Gamma-P-H' }

def floats( name ):
    # Columns of a CSV table in input/ as float arrays (nan where empty).
    rows = table( name )
    return { k : np.array( [ float( r[k] or 'nan' ) for r in rows ] )
             for k in rows[0] }

def alcock():
    # Adopted Cp and S of Alcock et al. 1993 (Table 6-4): T, Cp, S.
    t = floats( 'alcock1993_table6-4.csv' )
    return t['T'], t['Cp'], t['S']

def furukawa():
    # Cp and S of Furukawa and Ishihara 1970 (Table 6), from 20K (their
    # measurements start at 18K, below the table follows Roberts 1957), the
    # second row at 57K (step of the anomaly) left out.
    t = floats( 'furukawa1970_table6.csv' )
    keep = ( t['T'] >= 20 ) & np.concatenate(
        ( [ True ], np.diff( t['T'] ) > 0 ) )
    return t['T'][keep], t['Cp'][keep], t['S'][keep]

def roberts():
    t = floats( 'roberts1957_table1.csv' )
    return t['T'], t['Cp']

def rakhmenkulov():
    t = floats( 'alcock1993_table6-14.csv' )
    return t['T'], t['Cp']

def koester():
    # Total cross section per Ba atom from BaF2 crystals (Table 4, row 1):
    # E (eV), sigma, error (barn).
    rows = [ r for r in table( 'koester1985_table4.csv' ) if r['row'] == '1' ]
    return ( np.array( [ float( r[k] ) for r in rows ] )
             for k in ( 'E_eV', 'value', 'err' ) )

def mizuki():
    # Phonon frequencies of Table I of Mizuki et al.: {(direction, branch):
    # (xi, nu, error)} (THz).
    res = {}
    for r in table( 'mizuki1985_table1.csv' ):
        b, d = r['branch'].split( '[' )
        k = ( table_directions['[' + d], b )
        res.setdefault( k, [] ).append( [ float( r[x] ) for x in (
            'xi', 'nu_THz', 'err_THz' ) ] )
    return { k : tuple( np.array( v ).T ) for k, v in res.items() }

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (Ba: nu_m 2.28 THz, T_m
    # 109K, f_-2 4.429, f_2 0.471), above T=0.2 T_m.
    y = np.asarray( T ) / 109
    J = 2 * 4.429 * y + 1 / ( 6 * y ) - 0.471 / ( 360 * y**3 )
    return 39.904 * J / ( 137.33 * 2.28 ) / ( 8 * np.pi**2 )

lbl_mizuki = compare.proposed( 'force constants of Mizuki et al. 1985 (295K)' )
lbl_debye = compare.candidate( 'Debye model 89.6K (results/)' )
lbl_b293 = compare.candidate( 'force constants of Buchenau et al. 1984, 293K' )
lbl_b100 = compare.candidate( 'force constants of Buchenau et al. 1984, 100K' )
lbl_dfpt = compare.candidate( 'own DFPT (PBE)' )
lbl_oli = compare.old( 'Oli 1988 (calculated)' )

def files():
    # Label and path of each candidate data file.
    return [ ( lbl_oli, matutils.subdir( 'input' ) / fn ),
             ( lbl_mizuki, out / fn ),
             ( lbl_debye, matutils.subdir( 'results' ) / fn ),
             ( lbl_b293, out / fn.replace( '.ncmat', '_buchenau.ncmat' ) ),
             ( lbl_dfpt, out / fn.replace( '.ncmat', '_dfpt.ncmat' ) ) ]

def curves():
    # Label, VDOS (E in eV, g), msd(T), Cv(T) and S(T) of each candidate: the
    # data files and the 100K model of Buchenau et al. (no file).
    res = []
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        res.append( ( lbl, ( E, g ), lambda t, f = f: NC.createInfo(
            f'{f};temp={t}K' ).atominfos[0].msd,
            lambda t, c = ( E, g ): compare.cv( *c, t ),
            lambda t, c = ( E, g ): compare.entropy( *c, t ) ) )
    Ew = produce.model( 'buchenau100' )
    c = bvk.vdos( Ew, 0.05 )
    res.append( ( lbl_b100, c, lambda t: bvk.msd( Ew, mass, t ),
                  lambda t: compare.cv( *c, t ),
                  lambda t: compare.entropy( *c, t ) ) )
    return res

def styled( cs ):
    return zip( cs, compare.styles( [ c[0] for c in cs ] ), strict = True )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'data file, COD 9008529 (Wyckoff 1963, 300K, a=5.025)',
                 new, '-' ),
               ( 'COD 9012729 (Hirst et al. 1956, 25C, a=5.013)',
                 cif( 'cod_9012729.cif' ), '--' ),
               ( 'COD 9008528 (Wyckoff 1963, 5K, a=5.000)',
                 cif( 'cod_9008528.cif' ), ':' ),
               ( 'mp-122 (DFT, Cmcm, near bcc, 2.5% larger volume)',
                 cif( 'mp-122.cif' ), '-.' ) ]
    wl = np.linspace( 0.5, 8.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
        si = m.info.structure_info
        print( f'{lbl}: volume per atom '
               f'{si["volume"] / si["n_positions"]:.2f} Aa^3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ba at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, ( E, g ), *_ ), st in styled( cs ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.3f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 11 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_heatcapacity( plt, cs ):
    # Cv of the candidates against the measured Cp - gamma T, and their ratio
    # to the adopted values of Alcock et al. Printed: Cv/(Cp - gamma T) - 1
    # and S/(S - gamma T) - 1 against Alcock et al.
    Ta, cpa, Sa = alcock()
    cpl = cpa - gamma * Ta
    data = ( ( 'Roberts 1957', *roberts(), 'o' ),
             ( 'Furukawa and Ishihara 1970', *furukawa()[:2], 's' ),
             ( 'Rakhmenkulov et al. 1976 (as quoted by Alcock et al.)',
               *rakhmenkulov(), '^' ) )
    T = np.geomspace( 1.5, 300, 200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, _, _, cv, _ ), st in styled( cs ):
        axs[0].plot( T, [ cv( t ) for t in T ], label = lbl, **st )
        r = np.array( [ cv( t ) for t in Ta ] ) / cpl - 1
        axs[1].plot( Ta, 100 * r, **st )
        print( f'{lbl}: Cv/(Cp-gamma T)-1 at 5, 10, 20, 50, 100, 298.15K:',
               ' '.join( f'{100 * x:+.1f}%' for t, x in zip( Ta, r,
                                                             strict = True )
                         if t in ( 5, 10, 20, 50, 100, 298.15 ) ) )
    for name, t, c, m in data:
        lbl = compare.measured( name )
        axs[0].plot( t, c - gamma * t, m, color = 'k', mfc = 'none', ms = 3,
                     label = lbl )
        sel = ( t >= Ta[0] ) & ( t <= Ta[-1] )
        r = ( c - gamma * t )[sel] / np.exp( np.interp(
            np.log( t[sel] ), np.log( Ta ), np.log( cpl ) ) ) - 1
        axs[1].plot( t[sel], 100 * r, m, color = 'k', mfc = 'none', ms = 3 )
        print( f'{lbl}: against Alcock et al. at', ' '.join(
            f'{x:g}K {100 * y:+.1f}%' for x, y in zip(
                t[sel], r, strict = True ) if x in ( 5, 6, 8, 10, 14, 20, 50,
                                                     100, 200, 298.15,
                                                     300 ) ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 3e-3, 40 )
    axs[0].set_ylabel( 'Cv, and Cp - gamma T [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6.5, loc = 'lower right' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylim( -40, 80 )
    axs[1].set_xlim( 1.5, 300 )
    axs[1].set_ylabel( 'Against Cp - gamma T\nof Alcock et al. 1993 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    plots.save( fig, 'heatcapacity.svg' )
    for lbl, _, _, _, S in cs:
        print( f'{lbl}: S/(S-gamma T)-1 (Alcock et al.) at 20, 100, 298.15K:',
               ' '.join( f'{100 * ( S( t ) / ( s - gamma * t ) - 1 ):+.1f}%'
                         for t, s in zip( Ta, Sa, strict = True )
                         if t in ( 20, 100, 298.15 ) ) )

def plot_debye( plt, cs ):
    # Debye temperatures from the measured entropies (electronic part
    # removed), from the B factors of Peng et al. (msd = B/8pi^2), and those
    # of the proposed curve (from its entropy and its msd) and of the own
    # DFPT (from its entropy).
    Ta, _, Sa = alcock()
    Ta, Sa = Ta[3:], Sa[3:]
    Tf, _, Sf = furukawa()
    tha = compare.debye_from_entropy( Ta, Sa, gamma )
    thf = compare.debye_from_entropy( Tf, Sf, gamma )
    thp = [ theta_from_msd( t, b / ( 8 * np.pi**2 ) )
            for t, b in zip( peng_T, peng_B, strict = True ) ]
    _, ( E, g ), msd, _, _ = cs[1]
    thm_s = compare.debye_from_entropy(
        Ta, [ compare.entropy( E, g, t ) for t in Ta ] )
    thm_m = [ theta_from_msd( t, msd( t ) ) for t in Ta[Ta >= 40] ]
    th = produce.theta()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    ax.axhline( th, label = lbl_debye,
                **compare.style( lbl_debye ) )
    ax.plot( Ta, thm_s, label = f'{lbl_mizuki}, from its entropy',
             **compare.style( lbl_mizuki ) )
    ax.plot( Ta[Ta >= 40], thm_m, label = f'{lbl_mizuki}, from its msd',
             **{ **compare.style( lbl_mizuki ), 'ls' : ':' } )
    for c in cs:
        if c[0] == lbl_dfpt:
            thd = compare.debye_from_entropy(
                Ta, [ compare.entropy( *c[1], t ) for t in Ta ] )
            ax.plot( Ta, thd, label = f'{lbl_dfpt}, from its entropy',
                     **compare.style( lbl_dfpt ) )
            print( 'DFPT: Debye temperature from its entropy at 20, 100,'
                   ' 298.15K', ' '.join( f'{x:.1f}K' for t, x in zip(
                       Ta, thd, strict = True ) if t in ( 20, 100, 298.15 ) ) )
    ax.plot( Ta, tha, 'ko', ms = 3, label = compare.measured(
        'from the entropy of Alcock et al. 1993' ) )
    ax.plot( Tf[::4], thf[::4], 'ks', ms = 3, mfc = 'none',
             label = compare.measured( 'from the entropy of Furukawa and '
                                       'Ishihara 1970' ) )
    ax.plot( peng_T, thp, 'k^', ms = 3, mfc = 'none',
             label = 'from B of Peng et al. 1996 (calculated)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Debye temperature [K]' )
    ax.set_xlim( 0, 300 )
    ax.set_ylim( 70, 115 )
    ax.legend( frameon = False, fontsize = 7, loc = 'lower left' )
    plots.save( fig, 'debye.svg' )
    for t, x, y in zip( Ta, tha, thm_s, strict = True ):
        if t in ( 20, 50, 100, 200, 298.15 ):
            print( f'T={t:g}K: Debye temperature from the entropy {x:.1f}K'
                   f' (Alcock et al.), proposed curve from its entropy'
                   f' {y:.1f}K' )
    print( 'Proposed curve: Debye temperature from its msd at 293.15K'
           f' {theta_from_msd( 293.15, msd( 293.15 ) ):.1f}K' )
    print( 'Debye temperature from B of Peng et al.:',
           f'{min( thp ):.2f} to {max( thp ):.2f}K' )

def plot_msd( plt, cs ):
    T = np.linspace( 2, 400, 100 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _, msd, _, _ ), st in styled( cs ):
        ax.plot( T, [ msd( t ) for t in T ], label = lbl, **st )
        m280 = msd( 280 )
        print( f'{lbl}: msd at 20, 100, 293.15K', ' '.join(
            f'{msd( t ):.4f}' for t in ( 20, 100, 293.15 ) ), 'Aa^2, at 280K'
            f' {m280 / ( peng_B[-1] / ( 8 * np.pi**2 ) ):.3f} x Peng et al.,'
            f' at 293K {msd( 293 ) / sears_msd( 293 ):.3f} x Sears and'
            ' Shelley' )
    ax.plot( peng_T, np.asarray( peng_B ) / ( 8 * np.pi**2 ), 'k^', ms = 3,
             mfc = 'none', label = 'B / (8 pi^2), Peng et al. 1996 '
             '(calculated)' )
    ts = np.array( [ 50, 100, 200, 293, 400 ] )
    ax.plot( ts, sears_msd( ts ), 'ks', ms = 4, mfc = 'none',
             label = 'model of Sears and Shelley 1991 (calculated)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 400 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    print( f'Sears and Shelley at 293K: B {8 * np.pi**2 * sears_msd( 293 ):.3f}'
           f' Aa^2, msd {sears_msd( 293 ):.5f} Aa^2' )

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

def dfpt_branches( name, xi ):
    # As bvk_branches, for the own DFPT force constants: E^2 = e.D.e, the sum
    # over modes of |e.v|^2 E_mode^2, checked to be an eigenvalue (modes
    # with overlap above 0.001 within 1% in E^2) beyond xi = 0.05, where the
    # acoustic sum rule mixes modes. xi is relative to the zone of the
    # relaxed cell of the calculation.
    v, _, pol = directions[name]
    ph = dfpt_phonopy()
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
        assert not bad[ xi > 0.05 ].any(), name
        res[lbl] = np.sqrt( E2 )
    return res

def dispersion_models():
    # Label and function (direction, xi) -> branches (meV) of each candidate
    # with force constants.
    return [ ( lbl_mizuki, lambda n, x: bvk_branches(
                 produce.shells( 'mizuki' ), n, x ) ),
             ( lbl_b293, lambda n, x: bvk_branches(
                 produce.shells( 'buchenau293' ), n, x ) ),
             ( lbl_b100, lambda n, x: bvk_branches(
                 produce.shells( 'buchenau100' ), n, x ) ),
             ( lbl_dfpt, dfpt_branches ) ]

def plot_dispersion( plt ):
    # Branches of the candidates with force constants against the
    # frequencies of Mizuki et al. Printed: rms of calculated/measured-1 by
    # branch, and its largest value.
    meas = mizuki()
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
        first = True
        for ( n, _ ), ( x, y, dy ) in meas.items():
            if n == name:
                ax.errorbar( x, y, dy, fmt = 'o', ms = 2.5, color = 'k',
                             mfc = 'none', mew = 0.7, elinewidth = 0.6,
                             label = compare.measured(
                                 'Mizuki et al. 1985, 295K' )
                             if first else None )
                first = False
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi (cubic cell)' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 3.2 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for lbl, f in models:
        r = { ( n, b ) : f( n, x )[b] / THZ / y - 1
              for ( n, b ), ( x, y, _ ) in meas.items() }
        a = np.concatenate( list( r.values() ) )
        print( f'{lbl}: calculated/Mizuki-1 rms '
               f'{100 * np.sqrt( ( a**2 ).mean() ):.1f}% mean '
               f'{100 * a.mean():+.1f}% largest'
               f' {100 * a[np.argmax( abs( a ) )]:+.0f}%'
               f' ({len( a )} points);', ' '.join(
                   f'{b} {n} {100 * np.sqrt( ( v**2 ).mean() ):.1f}%'
                   for ( n, b ), v in r.items() ) )
    e = np.concatenate( [ d / y for _, y, d in meas.values() ] )
    print( f'Mizuki et al.: median error {100 * np.median( e ):.1f}% of'
           ' the frequency' )

def elastic( shells ):
    # Elastic constants c11, c44, c' (GPa) of a model, from the slopes of
    # its branches at small q (rho v^2).
    rho = 2 * mass * bvk.AMU / ( 5.025e-10 )**3
    xi = 1e-4
    def c( name, b ):
        k = 2 * np.pi * xi * np.linalg.norm( directions[name][0] ) / 5.025e-10
        E = bvk_branches( shells, name, [ xi ] )[b][0] * bvk.MEV
        return rho * ( E / bvk.HBAR / k )**2 / 1e9
    return c( 'Gamma-H', 'L' ), c( 'Gamma-H', 'T' ), c( 'Gamma-N', 'T1' )

def theta0( shells ):
    # Debye temperature at T->0 (K) from the sound velocities of a model.
    u = np.random.default_rng( 2 ).normal( size = ( 20000, 3 ) )
    u /= np.linalg.norm( u, axis = 1 )[:, None]
    a = 5.025
    hv = bvk.energies( shells, mass, 1e-4 * u ) / ( 2e-4 * np.pi / a )
    ed3 = 18 * np.pi**2 / ( a**3 / 2 * ( hv**-3.0 ).sum( axis = 1 ).mean() )
    return ed3**( 1 / 3 ) * 1e-3 / compare.KB

def dfpt_elastic( xi = 0.01 ):
    # As elastic and theta0, for the own DFPT force constants (relaxed cell),
    # from the branches at xi = 0.01 (closer to Gamma the acoustic sum rule
    # adds noise).
    ph = dfpt_phonopy()
    cell = ph.primitive.cell
    a = np.linalg.norm( cell[0] ) * 2 / 3**0.5
    rho = 2 * mass * bvk.AMU / ( a * 1e-10 )**3
    def c( name, b ):
        k = 2 * np.pi * xi * np.linalg.norm( directions[name][0] ) / a / 1e-10
        E = dfpt_branches( name, np.array( [ xi ] ) )[b][0] * bvk.MEV
        return rho * ( E / bvk.HBAR / k )**2 / 1e9
    u = np.random.default_rng( 2 ).normal( size = ( 20000, 3 ) )
    u /= np.linalg.norm( u, axis = 1 )[:, None]
    ph.run_qpoints( xi * u @ cell.T / a )
    hv = ph.qpoints.frequencies * THZ / ( 2 * np.pi * xi / a )
    ed3 = 18 * np.pi**2 / ( a**3 / 2 * ( hv**-3.0 ).sum( axis = 1 ).mean() )
    return ( c( 'Gamma-H', 'L' ), c( 'Gamma-H', 'T' ), c( 'Gamma-N', 'T1' ),
             ed3**( 1 / 3 ) * 1e-3 / compare.KB )

def elastic_constants():
    # Printed: the elastic constants of the force constant models, and those
    # printed by Mizuki et al. (Table II) and Buchenau et al. (Table I).
    for key in ( 'mizuki', 'buchenau293', 'buchenau100' ):
        c11, c44, cp = elastic( produce.shells( key ) )
        print( f'{key}: c11 {c11:.2f} c44 {c44:.2f} c\' {cp:.2f} GPa, bulk'
               f' modulus {c11 - 4 * cp / 3:.2f} GPa, Debye temperature at'
               f' 0K {theta0( produce.shells( key ) ):.1f}K' )
    c11, c44, cp, t0 = dfpt_elastic()
    print( f'DFPT: c11 {c11:.2f} c44 {c44:.2f} c\' {cp:.2f} GPa, bulk'
           f' modulus {c11 - 4 * cp / 3:.2f} GPa, Debye temperature at'
           f' 0K {t0:.1f}K' )
    m = { r['constant'] : float( r['value'] )
          for r in table( 'mizuki1985_table2.csv' )
          if not r['constant'][0].isdigit() }
    print( 'Mizuki et al. Table II (GPa):', ', '.join(
        f'{k} {100 * v:.2f}' for k, v in m.items() ) )
    for r in table( 'buchenau1984_table1.csv' ):
        print( f'Buchenau et al. Table I, {r["T"]}K: c\' {r["cprime"]}, c44'
               f' {r["c44"]}, c11 {r["c11_neutrons"] or "-"} (neutrons),'
               f' {r["c11_calc"]} (calc) GPa' )

def longitudinal_share():
    # Printed: the share of the highest branch within |q| < 0.3 (2pi/a) of
    # Gamma in the classical msd (mean of 1/E^2) of the force constants of
    # Mizuki et al., from random q folded into the first zone.
    B = 2 * np.linalg.inv( bvk.PRIMITIVE['bcc'] ).T
    q = ( np.random.default_rng( 0 ).random( ( 400000, 3 ) ) - 0.5 ) @ B
    G = np.array( [ ( i, j, k ) for i in ( -1, 0, 1 ) for j in ( -1, 0, 1 )
                    for k in ( -1, 0, 1 ) ] ) @ B
    qq = q[:, None, :] - G[None]
    q = qq[ np.arange( len( q ) ),
            np.argmin( ( qq**2 ).sum( axis = -1 ), axis = 1 ) ]
    inv = bvk.energies( produce.shells( 'mizuki' ), mass, q )**-2.0
    near = np.linalg.norm( q, axis = 1 ) < 0.3
    print( 'force constants of Mizuki et al.: highest branch within 0.3'
           f' (2pi/a) of Gamma {inv[near, 2].sum() / inv.sum():.3f} of the'
           ' classical msd' )

def cp_minus_cv():
    # Printed: Cp - Cv = 9 alpha^2 B V T at 298K, with the mean linear
    # expansion coefficient alpha from the cells at 5 and 300K (COD 9008528
    # and 9008529, 5.000 and 5.025Aa, or COD 9012729 at 25C, 5.013Aa), a
    # bulk modulus B of 10GPa and the molar volume at 300K.
    for a1 in ( 5.025, 5.013 ):
        alpha = np.log( a1 / 5.000 ) / 295
        V = a1 * 1e-30 * a1**2 / 2 * 6.02214076e23
        print( f'Cp - Cv at 298K with a={a1}Aa at room temperature:'
               f' {9 * alpha**2 * 10e9 * V * 298:.2f} J/(K mol)'
               f' (alpha {alpha:.2e}/K)' )

def bragg():
    # Printed: Bragg cross sections of the candidates against the proposal
    # at 293.15 and 20K, at 1, 2, 4 and 6Aa.
    wl = np.array( [ 1.0, 2.0, 4.0, 6.0 ] )
    for t in ( 293.15, 20 ):
        ref = NC.load( f'{out / fn};temp={t}K;comp=bragg' )
        r0 = ref.scatter.xsect( wl = wl )
        for lbl, f in files():
            m = NC.load( f'{f};temp={t}K;comp=bragg' )
            print( f'{lbl}: Bragg at {t}K and 1, 2, 4, 6Aa against the'
                   ' proposal', ' '.join(
                       f'{100 * ( x / y - 1 ):+.1f}%' for x, y in zip(
                           m.scatter.xsect( wl = wl ), r0, strict = True ) ) )

def print_dfpt_modesum():
    # Printed: msd at 293K of the mode sum of the DFPT calculation (phonopy,
    # 161^3 mesh) against its data file, and the Bragg cross
    # sections at 1 and 2Aa against the proposal of the data file at the
    # temperature where its msd equals the mode sum (an estimate of those
    # of the mode sum).
    m0 = dfpt_modesum()
    f = out / fn.replace( '.ncmat', '_dfpt.ncmat' )
    def msd( t ):
        return NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
    t = brentq( lambda x: msd( x ) - m0, 200.0, 293.15 )
    wl = np.array( [ 1.0, 2.0 ] )
    r = ( NC.load( f'{f};temp={t}K;comp=bragg' ).scatter.xsect( wl = wl )
          / NC.load( f'{out / fn};temp=293.15K;comp=bragg' ).scatter.xsect(
              wl = wl ) - 1 )
    print( f'DFPT: msd of the mode sum at 293K {m0:.4f} Aa^2, data file'
           f' {msd( 293.15 ):.4f} ({msd( 293.15 ) / m0 - 1:+.1%}), Bragg with'
           f' the msd of the mode sum against the proposal at 1, 2Aa'
           f' {r[0]:+.1%} {r[1]:+.1%}' )

def plot_xs( plt ):
    # Total cross sections of the candidates at 293.15K, of polycrystals and
    # without Bragg scattering, and their ratio to the proposal. Printed:
    # the parts of the proposal at some wavelengths.
    wl = np.linspace( 0.3, 12.0, 1171 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.6 ), sharex = True,
                             layout = 'constrained', height_ratios = (
                                 1.0, 1.0, 0.8 ) )
    ref = compare.total_xs( NC.load( f'{out / fn};temp=293.15K;bragg=0' ),
                            wl )
    fl = files()
    for ( lbl, f ), st in zip( fl, compare.styles( [ x[0] for x in fl ] ),
                               strict = True ):
        for ax, cfg in zip( axs[:2], ( '', ';bragg=0' ), strict = True ):
            xs = compare.total_xs( NC.load( f'{f};temp=293.15K{cfg}' ), wl )
            ax.plot( wl, xs, label = lbl, **st )
        axs[2].plot( wl, 100 * ( xs / ref - 1 ), **st )
        r = xs / ref - 1
        print( f'{lbl}: total without Bragg at 293.15K against the proposal'
               f' from {100 * r.min():+.1f}% to {100 * r.max():+.1f}%' )
    axs[0].set_title( 'Polycrystal at 293.15K', loc = 'left', fontsize = 9 )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left', fontsize = 9 )
    axs[2].set_title( 'Without Bragg scattering, against the proposal',
                      loc = 'left', fontsize = 9 )
    for ax in axs[:2]:
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[2].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Difference [%]' )
    axs[2].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[2].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'xs.svg' )
    m = NC.load( f'{out / fn};temp=293.15K' )
    for w in ( 1.0, 1.8, 4.0, 8.0 ):
        parts = { c : NC.load( f'{out / fn};temp=293.15K;comp={c}'
                               ).scatter.xsect( wl = w )
                  for c in ( 'inelas', 'bragg', 'elas' ) }
        print( f'proposal at 293.15K and {w}Aa: inelastic'
               f' {parts["inelas"]:.3f}, Bragg {parts["bragg"]:.3f},'
               f' incoherent elastic {parts["elas"] - parts["bragg"]:.3f},'
               f' absorption {m.absorption.xsect( wl = w ):.3f} barn' )

def plot_xs_epithermal( plt ):
    # Total cross sections at eV energies: Koester et al. (BaF2 crystals,
    # per Ba atom) and Havens 1952 (EXFOR, no sample details), against the
    # proposal at 293.15K.
    E, xs, dxs = koester()
    Eh, xh, _ = compare.exfor( exfor_havens )
    Em = np.geomspace( 0.01, 200, 500 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, f in ( ( lbl_mizuki, out / fn ), ( lbl_oli, files()[0][1] ) ):
        m = NC.load( f'{f};temp=293.15K' )
        ax.plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), label = lbl,
                 **compare.style( lbl ) )
    ax.errorbar( E, xs, dxs, fmt = 'ko', ms = 3, label = compare.measured(
        'Koester et al. 1985 (BaF2 crystals, per Ba atom)' ) )
    ax.plot( Eh, xh, 'ks', ms = 3, mfc = 'none', label = compare.measured(
        f'Havens 1952 (EXFOR {exfor_havens}, not used)' ) )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn/atom]' )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_xlim( Em[0], Em[-1] )
    ax.set_ylim( 2, 30 )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_epithermal.svg' )
    for lbl, f in files():
        m = NC.load( f'{f};temp=293.15K' )
        c = compare.total_xs( m, NC.ekin2wl( E ) )
        print( f'Koester et al. against {lbl}:', ' '.join(
            f'{e:g}eV {( x - y ) / d:+.1f}sd' for e, x, y, d in zip(
                E, xs, c, dxs, strict = True ) ) )
    m = NC.load( f'{out / fn};temp=293.15K' )
    r = xh / compare.total_xs( m, NC.ekin2wl( Eh ) )
    print( f'Havens 1952 against the proposal: {r.min():.2f} to'
           f' {r.max():.2f} times ({len( Eh )} points, {Eh.min():g} to'
           f' {Eh.max():g} eV)' )

# Validation plots for ncrystal-datalib, for the proposed file. Cross
# sections: Koester et al. at eV energies (Havens 1952, the only thermal
# data in EXFOR, are not of pure Ba, see README). Heat capacity and entropy
# from 1.5K to room temperature. msd: no measurement exists, so the B of
# Peng et al. (calculated) are shown. VDOS: none measured. Dispersion:
# Mizuki et al. against the branches of the force constants behind the
# proposed file and (on request) those of Buchenau et al. The own DFPT has
# no publication to cite, so its branches are only in the README plot. The
# Debye model and the DFPT curve are shown by default, the others on
# request.
line_reason = ( 'Each branch is computed from the force constants at steps'
                ' of 0.01 in xi, smooth by construction.' )
branch_reason = ( 'Branches are labelled by their polarisation, fixed by'
                  ' symmetry along each direction (checked as eigenvectors'
                  ' of the dynamical matrix): L along the wave vector, T'
                  ' (two equal branches) across it, and along [xi,xi,0] T1'
                  ' along [1,-1,0] and T2 along [0,0,1], as named by Mizuki'
                  ' et al. (T1 the lower one).' )
validation = f"""\
# Validation of {fn} against measured total cross sections, heat
# capacities, entropies and phonon dispersion, and calculated Debye-Waller
# factors.

[[datafile]]
file = "Ba_sg229_debye.ncmat"
label = "Debye model"
reason = "Debye model of 89.6 K, fitted to the Debye-Waller factors that \
Peng et al. 1996 calculated from a phonon spectrum of the force constants \
of Mizuki et al. 1985: mean squared displacement at 293 K 6% above that \
of {fn} (Bragg peaks 5.5% weaker at 1 Aa), and no phonon dispersion."

[[datafile]]
file = "Ba_sg229_dfpt.ncmat"
label = "DFPT"
reason = "Phonons from DFPT (PBE, harmonic, relaxed cell 0.38% larger \
than at 5 K): entropy at 298 K within 0.1% of the measured one, and a \
Debye temperature at 0 K of 113 K (110.5(1.8) K from the heat capacity), \
but phonon energies on average 4.5% above those measured at 295 K (8.9% \
rms, {fn} 2.5%), and so a mean squared displacement at 293 K 10% smaller \
(Bragg peaks 11% stronger at 1 Aa). By the mode sum of the calculation it \
is 11% smaller (the smoothing of the curve adds 2%), with Bragg peaks \
about 13% stronger. Settings converged further would lower the phonon \
energies by 1 to 2%."

[[datafile]]
file = "Ba_sg229_buchenau.ncmat"
label = "force constants of Buchenau et al."
reason = "Phonons of the force constants Buchenau et al. 1984 fitted to \
time-of-flight spectra of polycrystals at 293 K: closer to the measured \
heat capacity and entropy, but 12.7% (rms) from the phonon energies \
measured on single crystals ({fn} 2.5%), and a mean squared displacement \
at 293 K 6% smaller."
extra = true

[[datafile]]
file = "Ba_sg229_oli.ncmat"
label = "calculation of Oli 1988"
reason = "The curve of NCrystal 4.4.6, digitised from a calculation: mean \
squared displacement at 293 K 1.9 times that of {fn}, and entropy 8% \
above the measured one at 298 K."
extra = true

[[plot]]
kind = "total_xs"
title = "epithermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0", "temp=20K"]
comment = "No total cross section of barium metal has been measured at \
thermal energies: the only set in EXFOR (Havens 1952, subentry 11361007) \
is 2.4 to 3.9 times the cross section of barium, from a sample which \
cannot have been pure barium. Koester et al. 1985 measured single crystals \
of BaF2 and give the cross section per Ba atom. {fn} is within about one \
standard deviation at 1.26 and 5.19 eV (0.1 and 1.0), and 2 to 2.3 below \
at 18.8 and 132 eV, where resonance scattering of barium adds to the \
cross section."
xmin = 1e-4
xmax = 200

[[plot.data]]
literature = "koester1985_ba"
note = "BaF2 single crystals, per Ba atom"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The phonons of barium stiffen on cooling, so the heat capacity \
of a phonon spectrum of room temperature is too high at low temperatures: \
{fn} is 11% above the measured values at 20 K and 47% at 10 K. The \
measurements differ by 12% at 20 K. Near room temperature the measured \
Cp is 9% above Cv of all the phonon spectra, much more than the \
difference of Cp and Cv from thermal expansion (0.3 to 1%, from the \
expansion between the cells measured at 5 K and at room temperature, \
uncertain by a factor of 2 or more)."
xmin = 1.5
xmax = 300

[[plot.data]]
literature = "roberts1957_ba"
gamma = [{gamma_range[0]:.1e}, {gamma_range[1]:.1e}]
gamma_reference = "{roberts_doi}"

[[plot.data]]
literature = "furukawa1970_ba"
gamma = [{gamma_range[0]:.1e}, {gamma_range[1]:.1e}]
gamma_reference = "{roberts_doi}"

[[plot.data]]
literature = "rakhmenkulov1976_ba"
gamma = [{gamma_range[0]:.1e}, {gamma_range[1]:.1e}]
gamma_reference = "{roberts_doi}"
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy of a phonon spectrum at a temperature tests the \
phonon energies at that temperature. {fn} is 1.3% above the measured \
entropy at 298 K, 5.6% at 100 K and 27% at 20 K, as the phonons of \
barium stiffen on cooling (the entropy gives Debye temperatures of 96 K \
at 298 K and 101 K from 20 to 100 K)."
xmin = 10
xmax = 300

[[plot.data]]
literature = "alcock1993_ba_entropy"
gamma = [{gamma_range[0]:.1e}, {gamma_range[1]:.1e}]
gamma_reference = "{roberts_doi}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "No Debye-Waller factor of barium has been measured. Peng et \
al. 1996 calculated B from the phonon spectrum of Sears and Shelley 1991, \
made from the same force constants as {fn} (Mizuki et al. 1985), yet \
5.4% above it at 280 K: the coefficients of Sears and Shelley describe a \
softer spectrum."
xmin = 2
xmax = 400

[[plot.data]]
literature = "peng1996_ba"
element = "Ba"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No phonon spectrum of barium has been measured: \
Buchenau et al. 1984 measured time-of-flight spectra of polycrystals, but \
give only the force constants fitted to them."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-H", "Gamma-N", "Gamma-P-H"]
comment = "Measured on single crystals at 295 K by Mizuki et al. 1985, \
against the branches of their force constants, behind {fn} (within 2.5% \
rms, 4% for L along [xi,0,0]), and on request those of Buchenau et al. \
1984, fitted to spectra of polycrystals (12.7% rms, 23% for L along \
[xi,0,0]). xi is along [xi,0,0], [xi,xi,0] and [xi,xi,xi] in reciprocal \
units of the cubic cell (H at xi=1, N at 0.5, P at 0.5)."
max_shown = 14
max_shown_reason = "The seven measured branches and the seven branches of \
the force constants fitted to them."

[[plot.data]]
literature = "mizuki1985_ba"

[[plot.data]]
literature = "mizuki1985_ba_bvk"
line = true
line_reason = "{{line_reason}}"
branch_reason = "{{branch_reason}}"
vdos_of_cfg = ""

[[plot.data]]
literature = "buchenau1984_ba_293k"
line = true
line_reason = "{{line_reason}}"
branch_reason = "{{branch_reason}}"
vdos_of_datafile = "Ba_sg229_buchenau.ncmat"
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

def r4( x ):
    return [ float( f'{v:.4g}' ) for v in x ]

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data files of the other candidates.
    files_ = [ 'Ba_sg229_debye.ncmat', 'Ba_sg229_dfpt.ncmat',
               'Ba_sg229_buchenau.ncmat', 'Ba_sg229_oli.ncmat' ]
    compare.export_validation( fn, validation.format(
        line_reason = line_reason,
        branch_reason = branch_reason ) )
    for f in files_:
        compare.export_datafile( f )
    alcock_ref = ref( [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ],
                      'Thermodynamic properties of the group IIA elements',
                      'Journal of Physical and Chemical Reference Data 22'
                      ' (1993) 1-85', 1993, '10.1063/1.555935' )
    E, xs, dxs = koester()
    compare.export_literature(
        'koester1985_ba', ref( [ 'L.Koester', 'K.Knopf', 'W.Waschkowski' ],
                               'Neutron scattering lengths and cross sections'
                               ' of the barium isotopes', 'Zeitschrift fur'
                               ' Physik A 322 (1985) 105-113', 1985,
                               '10.1007/BF01412022' ),
        'Total cross section of natural barium per atom, from transmission'
        ' measurements on BaF2 single crystals at room temperature, with the'
        ' cross section of fluorine (7.28 barn, assumed constant) subtracted.'
        ' From Table 4 (row 1) of the publication.',
        'total_xs', [ { 'energy_eV' : E, 'xs_barn' : xs,
                        'xs_err_barn' : dxs } ] )
    T, c = roberts()
    compare.export_literature(
        'roberts1957_ba', ref( [ 'L.M.Roberts' ], 'The atomic heats of'
                               ' calcium, strontium and barium between 1.5 and'
                               ' 20 K', 'Proceedings of the Physical Society'
                               ' B 70 (1957) 738-743', 1957, roberts_doi ),
        'Heat capacity of barium (with 0.2% Sr and less than 0.1% of other'
        ' metals), measured by calorimetry, as smoothed in Table 1 of the'
        ' publication. Total possible error about 2%.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : c } ] )
    T, c, _ = furukawa()
    keep = T <= 300
    compare.export_literature(
        'furukawa1970_ba', ref( [ 'G.T.Furukawa', 'S.Ishihara' ], 'Heat'
                                ' capacity and thermodynamic properties of'
                                ' barium metal from 18 to 370 K', 'NBS Report'
                                ' 10326 (National Bureau of Standards, 1970),'
                                ' chapter 2, 20-33', 1970,
                                '10.6028/NBS.RPT.10326' ),
        'Heat capacity of barium (sample of 95.6 mol% Ba, corrected for the'
        ' impurities, oxygen taken as BaO), measured by adiabatic calorimetry'
        ' from 18 to 370 K, as smoothed in Table 6 of the publication. The'
        ' precision is stated as 0.025%, the purity of the sample limits the'
        ' accuracy. An anomaly from 44 to 66 K (excess enthalpy 4.2 J for the'
        ' sample) is not in these values. Only from 20 to 300 K.',
        'heat_capacity', [ { 'temperatures_K' : T[keep],
                             'cp_J_per_K_mol' : c[keep] } ] )
    T, c = rakhmenkulov()
    compare.export_literature(
        'rakhmenkulov1976_ba', alcock_ref,
        'Heat capacity of barium measured from 13 to 300 K by F. S.'
        ' Rakhmenkulov, G. I. Frolov and I. E. Paukov (Zhurnal Fizicheskoi'
        ' Khimii 50 (1976) 1628), as the smoothed values listed in Table'
        ' 6-14 of the publication (the measured values were deposited,'
        ' VINITI 735-76, and not seen there). Above 100 K they are higher'
        ' than those of Furukawa and Ishihara 1970, by 2% at 298 K.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : c } ] )
    T, _, S = alcock()
    keep = T >= 10
    compare.export_literature(
        'alcock1993_ba_entropy', alcock_ref,
        'Entropy of barium from 10 to 298.15 K, as adopted in Table 6-4 of'
        ' the publication, from fits to the heat capacities measured by'
        ' Roberts 1957 (1.5 to 20 K) and Furukawa and Ishihara 1970 (18 to'
        ' 370 K, without their anomaly at 57 K).',
        'entropy', [ { 'temperatures_K' : T[keep],
                       's_J_per_K_mol' : S[keep] } ] )
    compare.export_literature(
        'peng1996_ba', ref( [ 'L.-M.Peng', 'G.Ren', 'S.L.Dudarev',
                              'M.J.Whelan' ], 'Debye-Waller factors and'
                            ' absorptive scattering factors of elemental'
                            ' crystals', 'Acta Crystallographica A52 (1996)'
                            ' 456-470', 1996, '10.1107/S010876739600089X' ),
        'Debye-Waller factor B of barium, calculated from the phonon density'
        ' of states of Sears and Shelley 1991 (from the force constants'
        ' fitted by Mizuki et al. 1985 to the phonon dispersion measured at'
        ' room temperature), from Table 1 of the publication.',
        'debye_waller_b', [ { 'temperatures_K' : peng_T,
                              'b_AA2' : peng_B } ], calculated = True )
    mizuki_ref = ref( [ 'J.Mizuki', 'Y.Chen', 'K.-M.Ho', 'C.Stassis' ],
                      'Phonon dispersion curves of bcc Ba', 'Physical Review'
                      ' B 32 (1985) 666-670', 1985, '10.1103/PhysRevB.32.666' )
    compare.export_literature(
        'mizuki1985_ba', mizuki_ref,
        'Phonon frequencies of barium single crystals at 295 K, measured by'
        ' inelastic neutron scattering (triple-axis spectrometer), along'
        ' [xi,0,0], [xi,xi,0] and [xi,xi,xi] in reciprocal units of the cubic'
        ' cell, from Table I of the publication, with its branch labels.',
        'dispersion', [ { 'temperature_K' : 295.0, 'direction' : n,
                          'branch' : b, 'xi' : x, 'frequency_THz' : y,
                          'frequency_err_THz' : dy }
                        for ( n, b ), ( x, y, dy ) in mizuki().items() ] )
    buchenau_ref = ref( [ 'U.Buchenau', 'M.Heiroth', 'H.R.Schober',
                          'J.Evers', 'G.Oehlinger' ], 'Lattice dynamics of'
                        ' strontium and barium', 'Physical Review B 30 (1984)'
                        ' 3502-3505', 1984, '10.1103/PhysRevB.30.3502' )
    for ident, reference, T, key, what in (
            ( 'mizuki1985_ba_bvk', mizuki_ref, 295, 'mizuki',
              'the seventh-neighbour Born-von Karman model fitted by Mizuki'
              ' et al. to the dispersion they measured at 295 K (force'
              ' constants of their Table II)' ),
            ( 'buchenau1984_ba_293k', buchenau_ref, 293, 'buchenau293',
              'the third-neighbour Born-von Karman model fitted by Buchenau'
              ' et al. to time-of-flight spectra of polycrystals at 293 K'
              ' (force constants of their Table III, the one printed as 2xy'
              ' taken as 2yy)' ) ):
        series = []
        for name, ( _, xmax, _ ) in directions.items():
            xi = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100, 2 )
            br = bvk_branches( produce.shells( key ), name, xi )
            series += [ { 'temperature_K' : float( T ), 'direction' : name,
                          'branch' : lbl, 'xi' : [ float( v ) for v in xi ],
                          'energy_meV' : r4( y ) } for lbl, y in br.items() ]
        compare.export_literature(
            ident, reference,
            f'Phonon branches of barium calculated from {what}, along'
            ' [xi,0,0], [xi,xi,0] and [xi,xi,xi] in reciprocal units of the'
            ' cubic cell, at steps of 0.01 in xi.', 'dispersion', series,
            calculated = True )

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
    longitudinal_share()
    cp_minus_cv()
    bragg()
    print_dfpt_modesum()
    plot_xs( plt )
    plot_xs_epithermal( plt )
    datalib()

if __name__ == '__main__':
    main()
