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
# VDOS curve (with the phonons of the Materials Project), the msd against the
# measured Debye-Waller factor, heat capacity and entropy against the
# assessment of Arblaster 2016, the phonon branches of the force constants
# of Lynn et al. 1973 against their measured phonons, and total cross
# sections against EXFOR. Also the files for ncrystal-datalib: validation
# plots and data from publications.

import csv
import functools

import NCrystal as NC
import numpy as np

from ncdataprep import bvk, compare, matutils, plots

fn = 'Au_sg225.ncmat'
el = 'Au'
mpid = 81

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Au at 293K and its
# uncertainty (Aa^2).
butt = ( 0.57, 0.04 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1: model
# of the Debye-Waller factor fitted to the phonon DOS of Lynn et al. 1973 (M,
# nu_m in THz, T_m in K, f_-2, f_2).
sears = ( 196.97, 4.69, 225, 5.439, 0.405 )

# J. W. Arblaster, J. Phase Equilib. Diffus. 37 (2016) 229: selected Cp and
# S (J/(K mol)) of Table 17, and the electronic heat capacity coefficient of
# Table 1 (selected 0.689(1) mJ/(K^2 mol), measured values 0.676 to 0.740).
arblaster = { 'doi' : '10.1007/s11669-016-0449-z', 'gamma' : 0.689e-3,
              'gamma_range' : [ 0.676e-3, 0.740e-3 ] }
arb_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110,
          120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240,
          250, 260, 270, 273.15, 280, 290, 298.15 ]
arb_cp = [ 0.057, 0.433, 1.468, 3.168, 5.212, 7.322, 9.331, 11.174, 12.820,
           14.252, 16.566, 18.307, 19.617, 20.616, 21.392, 22.003, 22.496,
           22.897, 23.229, 23.508, 23.746, 23.950, 24.126, 24.283, 24.421,
           24.544, 24.653, 24.751, 24.841, 24.926, 25.007, 25.081, 25.103,
           25.150, 25.217, 25.271 ]
arb_S = [ 0.0217, 0.148, 0.494, 1.138, 2.06, 3.197, 4.478, 5.847, 7.260,
          8.687, 11.499, 14.191, 16.725, 19.095, 21.309, 23.378, 25.314,
          27.131, 28.841, 30.453, 31.978, 33.424, 34.798, 36.107, 37.356,
          38.551, 39.695, 40.793, 41.848, 42.864, 43.843, 44.789, 45.08,
          45.702, 46.586, 47.285 ]

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
# Herdade et al. 1967 (30166002) is on request: it says the same as Carter
# et al. 1953 and Fulfaro and Stasiulevicius 1968 over its range.
exfor_shown = [ '20823002', '11211004', '21017014', '30165002' ]
exfor_extra = [ '30166002', '21178004', '40109005', '11762005', '11198003',
                '20105007', '21323002', '30164002', '30232002', '12029005',
                '12241002' ]

def data_file():
    return matutils.subdir( 'results' ) / fn

mass = NC.atomDB( el ).averageMassAMU()
THZ = 4.135667696 # meV per THz

# Table III of Lynn et al. 1973: neighbour n (units a/2), and the component
# of each constant in the matrix ((alpha1, beta3, beta2), (beta3, alpha2,
# beta1), (beta2, beta1, alpha3)). For neighbour 1 alpha2 is printed for the
# zz element (xx = yy by symmetry). Constants in 10^3 dyn/cm = N/m.
neighbour = { '1' : ( 1, 1, 0 ), '2' : ( 2, 0, 0 ), '3' : ( 2, 1, 1 ),
              '4' : ( 2, 2, 0 ), '5' : ( 3, 1, 0 ) }
component = { 'alpha1' : 'xx', 'alpha2' : 'yy', 'alpha3' : 'zz',
              'beta1' : 'yz', 'beta2' : 'xz', 'beta3' : 'xy' }
lbl_m1 = compare.candidate( 'force constants M1 of Lynn et al. 1973 (296K),'
                            ' calculated here' )
lbl_m2 = compare.candidate( 'force constants M2 of Lynn et al. 1973 (296K),'
                            ' calculated here' )

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def shells( key ):
    # Force constant matrices (N/m) of model M1 or M2 of Table III, as
    # springs (the sign of the table, checked by the branches against the
    # measured phonons). All printed constants are used.
    c = {}
    for r in table( 'lynn1973_table3.csv' ):
        if r[key] == '':
            continue
        k = component[r['constant']]
        if r['neighbour'] == '1' and r['constant'] == 'alpha2':
            k = 'zz'
        c.setdefault( r['neighbour'], {} )[k] = float( r[key] )
    return [ bvk.shell( neighbour[n], **v ) for n, v in c.items() ]

@functools.cache
def model_curve( key ):
    # VDOS of a model (jittered 128^3 mesh, bins of Emax/200) as a full
    # curve, and its msd at 293.15K.
    Ew = bvk.mesh_energies( shells( key ), mass, 'fcc', 128, 16, 4 )
    E, g = bvk.curve( Ew )
    return compare.full_curve( ( E[0], E[-1] ), g ), bvk.msd( Ew, mass,
                                                              293.15 )

# Directions of the dispersion: start, direction (units 2pi/a), end of x,
# and branches with their polarisation (a vector, or the lower or upper of
# the two branches mixing x and y along X-W-X).
directions = {
    'Gamma-X' : ( ( 0, 0, 0 ), ( 1, 0, 0 ), 1.0,
                  ( ( 'L', ( 1, 0, 0 ) ), ( 'T', ( 0, 1, 0 ) ) ) ),
    'Gamma-K-X' : ( ( 0, 0, 0 ), ( 1, 1, 0 ), 1.0,
                    ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                      ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-L' : ( ( 0, 0, 0 ), ( 1, 1, 1 ), 0.5,
                  ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ),
    'X-W-X' : ( ( 1, 0, 0 ), ( 0, 1, 0 ), 1.0,
                ( ( 'Lambda', 'lower' ), ( 'Pi', 'upper' ),
                  ( 'T001', ( 0, 0, 1 ) ) ) ) }
# Directions of Table I. [10z] of Lynn et al. is (1,x,0) here: pi the upper
# and Lambda the lower branch mixing x and y.
lynn_dirs = { '[00z]' : 'Gamma-X', '[zz0]' : 'Gamma-K-X',
              '[zzz]' : 'Gamma-L', '[10z]' : 'X-W-X' }

def branches( shells, name, x ):
    # Frequencies (THz) of the branches of force constants along a direction
    # at x: {label: array}.
    q0, v, _, pol = directions[name]
    rs, phis = bvk.neighbours( shells )
    q = np.asarray( q0, dtype = float ) + np.outer( x, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    blk = np.linalg.eigvalsh( D[:, :2, :2] )
    res = {}
    for lbl, p in pol:
        if isinstance( p, str ):
            lam = blk[:, int( p == 'upper' )]
        else:
            e = np.array( p, dtype = float ) / np.linalg.norm( p )
            De = D @ e
            lam = De @ e
            assert np.allclose( De, np.outer( lam, e ),
                                atol = 1e-9 * abs( D ).max() )
        res[lbl] = bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV / THZ
    return res

def lynn():
    # Phonons of Table I: {(direction, branch): (x, nu, err)} (THz).
    res = {}
    for r in table( 'lynn1973_table1.csv' ):
        b = r['branch']
        i = b.index( '[' )
        k = ( lynn_dirs[b[i:]], { 'pi' : 'Pi' }.get( b[:i], b[:i] ) )
        res.setdefault( k, [] ).append(
            [ float( r[c] ) for c in ( 'zeta', 'nu', 'err' ) ] )
    return { k : tuple( np.array( v ).T ) for k, v in res.items() }

def dispersion_numbers():
    # calculated/measured-1 of M1 and M2 against Table I: rms, mean, chi^2
    # per point with the printed errors, and the rms per branch (all
    # points, and from x=0.15, where the resolution matters less).
    for key in ( 'M1', 'M2' ):
        sh = shells( key )
        r, chi, hi = {}, [], []
        for k, ( x, y, dy ) in lynn().items():
            c = branches( sh, k[0], x )[k[1]]
            r[k] = c / y - 1
            chi.append( ( c - y ) / dy )
            hi.append( r[k][x >= 0.15] )
        a, chi, hi = ( np.concatenate( v ) for v in ( list( r.values() ),
                                                      chi, hi ) )
        print( f'{key} against Table I: rms {np.sqrt( ( a**2 ).mean() ):.1%}'
               f' mean {a.mean():+.1%} ({len( a )} points), chi^2 per point'
               f' {( chi**2 ).mean():.2f}, rms from x=0.15'
               f' {np.sqrt( ( hi**2 ).mean() ):.1%} ({len( hi )} points);',
               ' '.join( f'{k[0]} {k[1]} {np.sqrt( ( v**2 ).mean() ):.1%}'
                         for k, v in r.items() ) )

def plot_dispersion( plt ):
    # Branches of M1 and M2 against the phonons of Table I.
    lbls = [ lbl_m1, lbl_m2 ]
    fig, axs = plt.subplots( 1, 4, figsize = ( 8.4, 4.2 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = ( 1.0, 1.0, 0.6, 1.0 ) )
    data = lynn()
    for ax, ( name, ( _, _, xmax, _ ) ) in zip( axs, directions.items(),
                                                strict = True ):
        x = np.linspace( 0, xmax, 201 )
        for ( lbl, key ), st in zip( ( ( lbl_m1, 'M1' ), ( lbl_m2, 'M2' ) ),
                                     compare.styles( lbls ), strict = True ):
            for i, y in enumerate( branches( shells( key ), name,
                                             x ).values() ):
                ax.plot( x, y, label = lbl if i == 0 else None, **st )
        first = True
        for ( n, _ ), ( xm, y, dy ) in data.items():
            if n == name:
                ax.errorbar( xm, y, dy, fmt = 'o', ms = 2.5, color = 'k',
                             mfc = 'none', mew = 0.7, elinewidth = 0.6,
                             label = compare.measured( 'Lynn et al. 1973,'
                                                       ' 296 K' )
                             if first else None )
                first = False
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'x' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 5 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

def spectrum_numbers():
    # The curve of the file against the spectra of M1 and M2: entropy, Debye
    # temperature at 0K, mean energy, msd at 293.15K, and the heat capacity
    # and entropy of each against Arblaster less gamma T.
    T = np.asarray( arb_T, dtype = float )
    g = arblaster['gamma'] * T
    cvm, sm = np.asarray( arb_cp ) - g, np.asarray( arb_S ) - g
    c0 = compare.full_vdos( data_file() )
    m0 = NC.createInfo( f'{data_file()};temp=293.15K' ).atominfos[0].msd
    for lbl, ( c, msd ) in ( ( label(), ( c0, m0 ) ),
                             ( lbl_m1, model_curve( 'M1' ) ),
                             ( lbl_m2, model_curve( 'M2' ) ) ):
        E, gg = c
        dm = msd / ( butt[0] / ( 8 * np.pi**2 ) ) - 1
        print( f'{lbl}: Debye temperature at 0K {compare.theta0( *c ):.1f}K,'
               f' mean energy {1e3 * np.trapezoid( E * gg, E ):.2f} meV,'
               f' cut-off {1e3 * E[gg > 0][-1]:.2f} meV, msd at 293.15K'
               f' {msd:.5f} Aa^2 ({dm:+.1%} against Butt et al.)' )
        sel = [ i for i, t in enumerate( T )
                if t in ( 5, 10, 15, 20, 30, 50, 100, 200, 298.15 ) ]
        print( '  Cv/(Cp - gamma T) - 1:', ', '.join(
            f'{T[i]:g}K {compare.cv( *c, T[i] ) / cvm[i] - 1:+.1%}'
            for i in sel ) )
        de = compare.softening( *c, T[sel], sm[sel] )
        print( '  phonon energies from the entropy (positive: measured'
               ' higher):', ', '.join(
                   f'{T[i]:g}K {x:+.1%}' for i, x in zip( sel, de,
                                                          strict = True )
                   if T[i] >= 10 ) )
        if lbl != label():
            ts = ( 5, 10, 20, 50, 100, 298.15 )
            r = [ compare.entropy( *c0, t ) / compare.entropy( *c, t ) - 1
                  for t in ts ]
            print( '  entropy of the file against it:', ', '.join(
                f'{t:g}K {x:+.2%}' for t, x in zip( ts, r, strict = True ) ) )

def label():
    return compare.old( 'Table 4 of Landolt-Boernstein (Lynn et al. 1973), '
                        'kept' )

def mp_curve():
    # Phonon DOS of the Materials Project as a VDOS curve on a uniform grid
    # from 0.5 meV (E^2 below, as in NCrystal).
    E, g, a = compare.mp_phonon_dos( mpid )
    Eu = np.linspace( 5e-4, E[-1], 400 )
    return Eu, np.interp( Eu, E, g ), a

def mp_material( T ):
    E, g, _ = mp_curve()
    c = NC.NCMATComposer( str( data_file() ) )
    c.set_dyninfo_vdos( el, ( E[0], E[-1] ), g )
    return NC.directMultiCreate( c.create_ncmat(), f'temp={T}K' )

def plot_structures():
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    structs = [ ( f'{fn}, COD 9008463 (Wyckoff 1963, a=4.07825)', m, '-' ),
                ( 'COD 9012430 (Jette and Foote 1935, 25C, a=4.0704 kX '
                  'read as Aa)', cif( 'cod_9012430.cif' ), ':' ),
                ( 'COD 9013035 (Suh et al. 1988, 293K, a=4.072)',
                  cif( 'cod_9013035.cif' ), ':' ),
                ( f'mp-{mpid} (DFT, a=4.171)', cif( f'mp-{mpid}.cif' ),
                  '--' ) ]
    from ncdataprep import review
    review.plot_structures( structs, 0, el )

def plot_vdos( plt ):
    E, g = compare.full_vdos( data_file() )
    Em, gm, a = mp_curve()
    curves = ( ( label(), ( E, g ) ),
               ( compare.candidate( f'Materials Project mp-{mpid} (DFT, '
                                    f'a={a:.3f})' ), ( Em, gm ) ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( x, y ) ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        ax.plot( 1e3 * x, y / 1e3, label = lbl, **st )
        Em = 1e3 * np.trapezoid( x * y, x )
        print( f'{lbl}: mean phonon energy {Em:.2f} meV, cut-off '
               f'{1e3 * x[y > 0][-1]:.2f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15,
    # above T=0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu ) / ( 8 * np.pi**2 )

def plot_msd( plt ):
    T = np.linspace( 5, 600, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    msd_f = [ NC.createInfo( f'{data_file()};temp={t}K' ).atominfos[0].msd
              for t in T ]
    msd_m = [ mp_material( t ).info.atominfos[0].msd for t in T ]
    cl = compare.candidate( f'Materials Project mp-{mpid} (DFT)' )
    for lbl, v, st in zip( ( label(), cl ), ( msd_f, msd_m ),
                           compare.styles( [ label(), cl ] ), strict = True ):
        ax.plot( T, v, label = lbl, **st )
    ts = np.array( [ 50, 100, 200, 293, 400, 500, 600 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (from a measured DOS)' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2, '
                                           'Butt et al. 1988' ) )
    m293 = NC.createInfo( f'{data_file()};temp=293.15K' ).atominfos[0].msd
    print( f'msd at 293.15K: file {m293:.6f}, mp-{mpid} '
           f'{mp_material( 293.15 ).info.atominfos[0].msd:.6f}, Sears and '
           f'Shelley (293K) {sears_msd( 293 ):.6f}, Butt et al. '
           f'{butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, T[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    # Cv and entropy of the file against Cp and S of Arblaster 2016 less the
    # electronic part (gamma T).
    T = np.asarray( arb_T, dtype = float )
    g = arblaster['gamma'] * T
    dev = compare.plot_thermo( ( ( label(), data_file() ), ),
                               T, np.asarray( arb_cp ) - g,
                               np.asarray( arb_S ) - g,
                               'Arblaster 2016, less gamma T', 300 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/(Cp-gamma T)-1 and phonon energies from entropy:',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 10, 20, 30, 50, 100, 200, 298.15 ) ) )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 1e-6, 10, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = f'{fn}, 293.15K' )
    for i, s in enumerate( exfor_shown + exfor_extra ):
        E, y, _ = compare.exfor( s )
        r = y / xs( E )
        mk = 'o' if s in exfor_shown else 'x'
        axs[0].plot( E, y, mk, ms = 2, color = f'C{i % 10}',
                     label = f'EXFOR {s}' )
        axs[1].plot( E, r, mk, ms = 2, color = f'C{i % 10}' )
        sel = E < 0.1
        if sel.any():
            print( f'EXFOR {s}: data/file below 0.1 eV median '
                   f'{np.median( r[sel] ):.3f} ({sel.sum()} points)' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].legend( frameon = False, fontsize = 6, ncols = 2 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.5 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Au_sg225.ncmat against measured total cross sections,
# Debye-Waller factor and phonon dispersion, and assessed heat capacities
# and entropies.

[[plot]]
kind = "total_xs"
title = "thermal and cold neutrons"
cfg = [""]
extra_cfg = ["temp=77K"]
comment = "Absorption is 90 to 100% of the total cross section of gold below \
0.1 eV, so these data test mostly the absorption cross section (98.65 b at \
2200 m/s, as 1/v): the precise measurement of Dilg et al. 1973 is 0.9% below \
Au_sg225.ncmat (98.68(12) b at 2200 m/s derived there), the other sets 0 to \
2% below. From about 0.3 eV the measurements rise above the curve, by 6 to \
33% up to 1 eV and by factors 1.3 to 3.4 at 1 to 3 eV: NCrystal takes the \
absorption as 1/v and misses the resonance of Au-197 at 4.9 eV. Shown on \
request: further sets below 0.1 eV, 0 to 4% below the curve (among them \
Herdade et al. 1967, 1 to 2% below from 1.7 to 91 meV like Carter et al. \
1953), and those of Landon and Sailor 1954 and Wood et al. 1955 in the \
resonance region."
xmin = 1e-6
xmax = 10

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\n\n' for s in exfor_shown ) + \
    ''.join( f'[[plot.data]]\nexfor = "{s}"\nextra = true\n\n'
             for s in exfor_extra ) + """\
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The values selected by Arblaster 2016 from the calorimetry of \
gold, less the electronic part. Au_sg225.ncmat is within 1.8% from 10 to 100 \
K. Above, Cp exceeds the harmonic Cv by thermal expansion and anharmonicity \
(by 2.4% at 298 K), so the entropy tests the phonons there."
xmin = 2
xmax = 300

[[plot.data]]
literature = "arblaster2016_au"
gamma = [6.76e-04, 7.40e-04]
gamma_reference = "10.1007/s11669-016-0449-z"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the mean phonon energies there: \
the values selected by Arblaster 2016, less the electronic part, imply phonon \
energies within 0.8% of those of Au_sg225.ncmat from 10 to 298 K."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2016_au_entropy"
gamma = [6.76e-04, 7.40e-04]
gamma_reference = "10.1007/s11669-016-0449-z"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.57(4) Aa^2 at 293 K, the mean of \
X-ray diffraction measurements, a mean squared displacement of 0.0072(5) \
Aa^2. Au_sg225.ncmat gives 0.0078 Aa^2, 8% more (1.2 standard deviations)."
xmin = 2
xmax = 1337

[[plot.data]]
literature = "butt1988_au"
element = "Au"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L", "X-W-X"]
direction_vectors = { "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0], \
"Gamma-L" = [1, 1, 1] }
comment = "Measured by Lynn et al. 1973 at 296 K (triple axis), against the \
branches of their force constants: the fourth neighbour general model M1 \
(within 3.0% rms, 1.6% from x = 0.15, where the resolution matters less, \
and within the printed errors) and the fifth neighbour mixed model M2 (on \
request, 3.3% rms). The curve of Au_sg225.ncmat is the spectrum of M1 above \
3.1 meV (entropy within 0.2% from 50 to 298 K), extended as E^2 below."

[[plot.data]]
literature = "lynn1973_au"

[[plot.data]]
literature = "lynn1973_au_m1"
line = true
line_reason = "Each branch is computed from the force constants at steps \
of 0.01 in x, smooth by construction."
branch_reason = "Branches are labelled by their polarisation where \
symmetry fixes it (checked as eigenvectors of the dynamical matrix): L \
along the wave vector, T across it (two equal branches along Gamma-X and \
Gamma-L), T1 along [1,-1,0] and T2 along [0,0,1] for Gamma-K-X. Along X-W-X \
(1,x,0) the branch polarised along [0,0,1] is T001, and the other two mix \
[1,0,0] and [0,1,0]: Lambda the lower and Pi the upper, the labels of Lynn \
et al. matched by the energies (within 0.5% rms)."
vdos_of_cfg = ""

[[plot.data]]
literature = "lynn1973_au_m2"
line = true
line_reason = "Each branch is computed from the force constants at steps \
of 0.01 in x, smooth by construction."
branch_reason = "As for M1."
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

def datalib():
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    aref = ref( [ 'J.W.Arblaster' ], 'Thermodynamic Properties of Gold',
                'Journal of Phase Equilibria and Diffusion 37 (2016) 229-245',
                2016, arblaster['doi'] )
    origin = ( ' of gold from 5 to 298.15 K, the values selected in Table 17'
               ' of the publication from the calorimetry of samples of at'
               ' least 99.999% purity, including the electronic part (gamma'
               ' = 0.689(1) mJ/(K^2 mol), Table 1 there, where the measured'
               ' values range from 0.676 to 0.740). An assessment, so shown as'
               ' calculated.' )
    compare.export_literature(
        'arblaster2016_au', aref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : arb_T,
                             'cp_J_per_K_mol' : arb_cp } ],
        calculated = True )
    compare.export_literature(
        'arblaster2016_au_entropy', aref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : arb_T, 's_J_per_K_mol' : arb_S } ],
        calculated = True )
    compare.export_literature(
        'butt1988_au', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of gold at 293 K, the value recommended in Table'
        ' 1 of the publication from X-ray diffraction measurements.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )
    export_dispersion()

def export_dispersion():
    # Phonons of Table I of Lynn et al. and the branches of M1 and M2.
    lref = ref( [ 'J.W.Lynn', 'H.G.Smith', 'R.M.Nicklow' ], 'Lattice'
                ' dynamics of gold', 'Physical Review B 8 (1973) 3493-3499',
                1973, '10.1103/PhysRevB.8.3493' )
    compare.export_literature(
        'lynn1973_au', lref, 'Phonon frequencies of gold at 296 K measured'
        ' by inelastic neutron scattering (triple axis), Table I of the'
        ' publication, with the errors printed (from the reproducibility,'
        ' no more than one standard deviation, no resolution corrections),'
        ' along [0,0,z] (Gamma-X), [z,z,0] (Gamma-K-X), [z,z,z] (Gamma-L)'
        ' and [1,0,z] (X-W-X), z in units of 2 pi/a.', 'dispersion',
        [ { 'temperature_K' : 296.0, 'direction' : n, 'branch' : b,
            'xi' : x.tolist(), 'frequency_THz' : y.tolist(),
            'frequency_err_THz' : dy.tolist() }
          for ( n, b ), ( x, y, dy ) in lynn().items() ] )
    for key, what in ( ( 'M1', 'fourth neighbour general model M1' ),
                       ( 'M2', 'fifth neighbour mixed axially symmetric'
                         ' model M2' ) ):
        series = []
        for name, ( _, _, xmax, _ ) in directions.items():
            x = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100, 2 )
            br = branches( shells( key ), name, x )
            series += [ { 'temperature_K' : 296.0, 'direction' : name,
                          'branch' : lbl, 'xi' : [ float( v ) for v in x ],
                          'frequency_THz' : [ float( f'{v:.4g}' )
                                              for v in y ] }
                        for lbl, y in br.items() ]
        compare.export_literature(
            f'lynn1973_au_{key.lower()}', lref, 'Phonon branches of gold'
            f' calculated from the force constants of the {what} (Table III'
            ' of the publication) fitted to the phonons measured at 296 K,'
            ' along Gamma-X, Gamma-K-X, Gamma-L and X-W-X, at steps of 0.01'
            ' in x.', 'dispersion', series, calculated = True )

def summary():
    for t in ( 293.15, 100, 20 ):
        info = NC.createInfo( f'{data_file()};temp={t}K' )
        a = info.atominfos[0]
        print( f'{fn}: density {info.density:.4f} g/cm3, msd at {t}K '
               f'{a.msd:.6f} Aa^2, Debye temperature '
               f'{a.debyeTemperature:.1f}K' )
    E, g = compare.full_vdos( data_file() )
    print( f'mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_dispersion( plt )
    dispersion_numbers()
    spectrum_numbers()
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
