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
# with and without uij, VDOS curves (old file, phonondb, Materials Project
# unscaled and scaled), entropy and heat capacity against NIST-JANAF and
# from 15 to 300 K against Hu and Johnston (1951), msd against the measured
# displacements, and total cross sections of the old and proposed file.
# Also a check of the uij orientation with independent structure factors,
# the elastic constants of the calculations against the measured ones, the
# phonon dispersion against that measured by Beg and Shapiro (1976), and
# the files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
# Hu and Johnston, Kirfel and Eichhorn 1990, Beg and Shapiro and Hallberg
# and Hanson (1970), the calculated branches, and the variant with the
# unscaled curves. All for the proposed data file
# (output/), as final: results/ has the VDOS curves of NCrystal 4.4.6.

import functools
import json

import NCrystal as NC
import numpy as np
import produce
from produce import a, fn, fn_unscaled, fractions, hu, hu_ranges, uij_cu
from scipy.optimize import brentq, minimize_scalar

from ncdataprep import compare, matutils, phonons, plots

janaf_table = 'Cu-019'
elements = ( 'Cu', 'O' )
# Kirfel and Eichhorn 1990, Table 4 (p. 278): Ueq (Aa^2) of refinement JOIN
# (synchrotron and tube data at 295 K, Table 2, as in COD 9007497) and of
# RSH (their refinement of the tube data of Restori and Schwarzenbach at
# 100 K: Cu U11 757(1), U12 -31(2), O Uiso 827(8) x1e-5 Aa^2).
kirfel_ueq = { 'Cu' : 0.0190, 'O' : 0.0188 }
kirfel100 = { 'Cu' : 0.00757, 'O' : 0.00827 }
kirfel100_cu = ( 0.00757, -0.00031 ) # U11, U12 of Cu at 100 K
T_KIRFEL = 295
# Hallberg and Hanson 1970, elastic constants (GPa) by ultrasonic pulse echo
# at 20 C (Table 1, p. 308, 1e12 dyn/cm2 = 100 GPa), and their low
# temperature limits (abstract: Table 1 at -269 C), which Gupta et al. 2014
# quote in their Table I. Debye temperature of the low temperature
# constants: 181 K (p. 308).
hallberg = { 'C11' : 116.5, 'C12' : 100.3, 'C44' : 12.14 }
hallberg0 = { 'C11' : 121.1, 'C12' : 105.4, 'C44' : 10.93 }
# Density (g/cm3) with which both converted their sound velocities to
# elastic constants.
rho_elastic = 6.07

def beg_elastic():
    # Beg and Shapiro 1976, Table III: elastic constants (GPa) at 20 C from
    # the slopes of their acoustic branches (column II: c11, c12 and c44
    # fitted).
    return { r['constant'].upper() : 10 * float( r['II'] )
             for r in produce.rows( 'beg1976_tableIII.csv' )
             if r['constant'] in ( 'c11', 'c12', 'c44' ) }

def files():
    out = matutils.subdir( 'output' )
    return ( ( compare.old( 'phonondb 2018 + OCLIMAX' ),
               matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'Materials Project mp-361, scaled below 40'
                                 ' meV' ), out / fn ),
             ( compare.candidate( 'Materials Project mp-361, not scaled' ),
               out / fn_unscaled ) )

def proposed_file():
    # The proposed data file (results/ has the same structure and uij with
    # the VDOS curves of NCrystal 4.4.6).
    return matutils.subdir( 'output' ) / fn

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def variant( uij ):
    # The data file with other uij of Cu (None: isotropic).
    new = NC.createInfo( str( proposed_file() ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = '224:1' )
    c.set_atomsites( [ ( 'Cu', .25, .25, .25, *( [ uij ] if uij else [] ) ),
                       ( 'O', 0, 0, 0 ) ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( proposed_file(), ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'data file', new, '-' ),
                ( 'data file without uij', variant( None ), '-.' ),
                ( 'data file with the uij of Kirfel and Eichhorn', variant(
                    [ .019, .019, .019, -.00084, -.00084, -.00084 ] ), ':' ),
                ( 'old file (same structure, other VDOS)',
                  load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 9005769 (Hafner and Nagel 1983)',
                  cif( 'cod_9005769.cif' ), ':' ),
                ( 'COD 1000063 (Neuburger 1930)', cif( 'cod_1000063.cif' ),
                  ':' ),
                ( 'mp-361 (DFT)', cif( 'mp-361.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.5, 2401 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = new.scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the '
                   f'data file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   f' (0.5-6.5Aa), a={m.info.structure_info["a"]:.4f}' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Cu2O at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to data file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the data file against an independent sum over the
    # sites and uij (operations of Pn-3m origin choice 1, spglib hall
    # number 521), also with the off-diagonal uij of Cu negated.
    f = proposed_file()
    u = uij_cu()
    for lbl, uu in ( ( 'as listed', u ),
                     ( 'off-diagonal uij of Cu negated',
                       u[:3] + [ -x for x in u[3:] ] ) ):
        s = [ ( 'Cu', ( .25, .25, .25 ), uu ),
              ( 'O', ( 0, 0, 0 ), [ 1, 1, 1, 0, 0, 0 ] ) ]
        dev, n = compare.check_uij( f, s, 521, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )

def plot_vdos( plt ):
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), ls in zip( files(), ( 'k-', 'C0-', 'C1--' ),
                               strict = True ):
        tot = 0.0
        Eg = np.linspace( 0, 0.1, 2001 )
        for ax, e in zip( axs, elements, strict = False ):
            E, g = compare.full_vdos( f, e )
            ax.plot( 1e3 * E, g / 1e3, ls, lw = 1 if ls != 'k-' else 0.8,
                     label = lbl )
            tot = tot + fractions[e] * np.interp( Eg, E, g, right = 0.0 )
        axs[-1].plot( 1e3 * Eg, tot / 1e3, ls, lw = 1, label = lbl )
    E, g = read_curves( 'phonondb' )
    for ax, e in zip( axs, elements, strict = False ):
        ax.plot( 1e3 * E, g[e] / 1e3, 'C2:', lw = 1,
                 label = 'phonondb (PBEsol, NIMS)' )
        ax.set_title( e, loc = 'left' )
    axs[-1].plot( 1e3 * E, sum( fractions[e] * g[e] for e in elements )
                  / 1e3, 'C2:', lw = 1, label = 'phonondb' )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 105 )
    plots.save( fig, 'vdos.svg' )

def entropy_file( f, T ):
    cur = { e : compare.full_vdos( f, e ) for e in elements }
    return np.array( [ 3 * sum( fractions[e] * compare.entropy( *cur[e], t )
                                for e in elements ) for t in T ] )

def plot_thermo( plt ):
    # Entropy per mol of Cu2O of the files and of phonondb against
    # NIST-JANAF, and the energy scale each would need at each temperature.
    T, _, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    E, g = read_curves( 'phonondb' )
    ss = { lbl : entropy_file( f, T ) for lbl, f in files() }
    ss['phonondb (NIMS)'] = np.array( [
        3 * sum( fractions[e] * compare.entropy( E, g[e], t )
                 for e in elements ) for t in T ] )
    gp = sum( fractions[e] * g[e] for e in elements )
    ds = { lbl : compare.softening_file( f, T, S / 3 ) for lbl, f in files() }
    ds['phonondb (NIMS)'] = compare.softening( E, gp, T, S / 3 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for lbl, s in ss.items():
        axs[0].plot( T, s, lw = 1, label = lbl )
        d = ds[lbl]
        axs[1].plot( T, 100 * d, 'o-', ms = 3, lw = 1, label = lbl )
        print( f'{lbl}: S-S(JANAF) [J/(K mol)] and implied change of the '
               'phonon energies at ' + ', '.join(
                   f'{t:g}K {x - y:+.2f} ({100 * z:+.1f}%)'
                   for t, x, y, z in zip( T, s, S, d, strict = True )
                   if t in ( 100, 200, 298.15, 500, 1000 ) ) )
    axs[0].plot( T, S, 'ko', ms = 3, label = 'NIST-JANAF (Cu-019)' )
    axs[0].set_ylabel( 'Entropy [J/(K mol Cu2O)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 1500 )
    plots.save( fig, 'entropy.svg' )

def hu_numbers():
    # Against Hu and Johnston, per data file of files(): Cv/Cp-1 at their
    # measured points, its mean over each of hu_ranges, S(298.15) (J/(K mol
    # atoms)) and the Debye temperature at 0 K (as NCrystal extends the
    # curves, E^2 below their grid, from Cv/T^3 at 1 K).
    T, cp = hu()
    masks = compare.in_ranges( T, hu_ranges )
    out = {}
    for lbl, f in files():
        d = compare.cv_file( f, T ) / cp - 1
        out[lbl] = { 'rows' : d,
                     'ranges' : [ float( d[k].mean() ) for k in masks ],
                     's298' : float( compare.entropy_file( f, [ 298.15 ] )[0] ),
                     'theta0' : float( compare.debye_from_t3(
                         compare.cv_file( f, [ 1.0 ] )[0] ) ) }
    return out

def plot_hu( plt ):
    # Cv of the curves against the Cp measured by Hu and Johnston (1951),
    # Cv/Cp-1 at their points, and the Debye temperatures of both.
    T, cp = hu()
    Tc = np.linspace( 2, 310, 160 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( files(), compare.styles(
            [ x for x, _ in files() ] ), strict = True ):
        cv = compare.cv_file( f, Tc )
        axs[0].plot( Tc, cv, label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     marker = 'o', ms = 2.5, **st )
        axs[2].plot( Tc, compare.debye_from_cv( Tc, cv ), **st )
    meas = compare.measured( 'Hu and Johnston 1951' )
    axs[0].plot( T, cp, 'ko', ms = 3, label = f'Cp, {meas}' )
    axs[2].plot( T, compare.debye_from_cv( T, cp ), 'ko', ms = 3 )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Debye temperature [K]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 310 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'hu.svg' )
    Ts, _, Ss = produce.hu_smoothed()
    s298 = float( Ss[ list( Ts ).index( 298.16 ) ] )
    print( f'Hu and Johnston: S(298.16) {s298:.3f} J/(K mol atoms) ='
           f' {3 * s298:.2f} J/(K mol Cu2O), Debye temperatures of the'
           ' points: ' + ' '.join( f'{t:g}K {x:.0f}' for t, x in zip(
               T, compare.debye_from_cv( T, cp ), strict = True )
               if t < 40 or t > 290 ) )
    J = compare.janaf( janaf_table, tmin = 100, tmax = 300 )
    for t in ( 100, 200, 298.15 ):
        i = list( J[0] ).index( t )
        j = int( np.argmin( abs( Ts - t ) ) )
        print( f'  NIST-JANAF / Hu - 1 at {t:g}K: Cp'
               f' {J[1][i] / ( 3 * produce.hu_smoothed()[1][j] ) - 1:+.2%},'
               f' S {J[2][i] / ( 3 * Ss[j] ) - 1:+.2%}' )
    for lbl, d in hu_numbers().items():
        print( f'{lbl}: theta0 {d["theta0"]:.1f} K, mean Cv/Cp-1 ' + ', '.join(
            f'{lo}-{hi}K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                hu_ranges, d['ranges'], strict = True ) )
               + f', S(298.15) {d["s298"]:.3f} ({d["s298"] / s298 - 1:+.1%})' )
        print( '  points: ' + ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, d['rows'],
                                                       strict = True )
            if t < 60 ) )

def plot_cv():
    _, dev = compare.plot_cv( files(), janaf_table, 1500, natoms = 3 )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15, 300, 400, 500K:',
               ' '.join( f'{v:+.3f}' for v in x[:6] ) )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ( lbl, f ), st in zip( files(), compare.styles(
            [ x for x, _ in files() ] ), strict = True ):
        m = [ msd_at( f, t ) for t in T ]
        for ax, e in zip( axs, elements, strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        m, m1 = msd_at( f, T_KIRFEL ), msd_at( f, 100 )
        rise = { e : ( m[e] - m1[e] ) / ( kirfel_ueq[e] - kirfel100[e] )
                 for e in elements }
        print( f'{lbl}: msd at {T_KIRFEL} K ' + ', '.join(
            f'{e} {m[e]:.4f} ({m[e] / kirfel_ueq[e]:.2f} x Kirfel)'
            for e in elements ) + ', at 100 K ' + ', '.join(
            f'{e} {m1[e]:.5f} ({m1[e] / kirfel100[e]:.2f} x Kirfel)'
            for e in elements ) + ', rise from 100 K ' + ', '.join(
            f'{e} {m[e] - m1[e]:.4f} ({rise[e]:.2f} x Kirfel)'
            for e in elements ) )
    ph = phonopy_results()
    for ax, e in zip( axs, elements, strict = True ):
        for key, mk in ( ( 'phonondb', 'ks' ), ( 'mp', 'k^' ) ):
            ax.plot( [ 293 ], [ ph[key]['elements'][e]['msd'] ], mk, ms = 4,
                     label = f'{key} (phonopy)' )
        ax.plot( [ 100, T_KIRFEL ], [ kirfel100[e], kirfel_ueq[e] ], 'ko',
                 ms = 4, label = compare.measured( 'Ueq, Kirfel and Eichhorn'
                                                   ' 1990' ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and proposed file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1540 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x + 0:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def kirfel():
    # {element: uij} of Kirfel and Eichhorn 1990 (COD 9007497), the tensors
    # checked to be positive definite and their Ueq against kirfel_ueq.
    lines = ( matutils.subdir( 'input' ) / 'cod_9007497.cif'
              ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_aniso_' ) )
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        v = dict( zip( cols, lines[i].split(), strict = True ) )
        u = [ float( v[f'U_{c}'] ) for c in ( '11', '22', '33', '12', '13',
                                               '23' ) ]
        assert np.linalg.eigvalsh( tensor( u ) ).min() > 0
        assert abs( sum( u[:3] ) / 3 - kirfel_ueq[v['label']] ) < 1e-6
        out[v['label']] = u
        i += 1
    return out

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (softening_file, positive where the measured entropy is lower),
    # per data file, at the temperatures of NIST-JANAF (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                          compare.softening_file( f, T, S / 3 ) )
                        for _, f in files()[1:] ]

def line_reason( key ):
    d = max( float( np.abs( np.diff( b, 2, axis = 0 ) ).max() )
             for b in bands( key ).values() )
    return ( 'Branches at steps of 0.01 in xi, followed through crossings by'
             ' eigenvector overlap (phonopy): the largest second difference'
             f' along a branch is {d:.2f} meV, and the curves were checked by'
             ' eye.' )

def validation():
    dn = dispersion_numbers( quiet = True )
    T, ( ( c, s ), ( cu, su ) ) = thermo_numbers()
    hn = list( hu_numbers().values() )
    def hr( i ):
        return ', '.join( spct( x ) for x in hn[i]['ranges'][:4] )
    Ts, _, Ss = produce.hu_smoothed()
    sj = float( compare.janaf( janaf_table, tmin = 298.15, tmax = 298.15 )[2][0]
                ) / ( 3 * float( Ss[ list( Ts ).index( 298.16 ) ] ) )
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 1000,
                                       1500 ) }
    # The heat capacity plot ends where Cp exceeds the harmonic Cv of both
    # data files by more than they differ.
    xmax = next( t for t, x, y in zip( T, c, cu, strict = True )
                 if min( -x, -y ) > abs( x - y ) )
    f, fu = ( f for _, f in files()[1:] )
    m, mu = msd_at( f, T_KIRFEL ), msd_at( fu, T_KIRFEL )
    m1, mu1 = msd_at( f, 100 ), msd_at( fu, 100 )
    cx = produce.cv_excess( produce.with_curves( produce.composer( '' ),
                                                 produce.scale() ) )
    k = kirfel()
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    ce = elastic( phonons.load_mp( matutils.subdir( 'input' )
                                   / 'mp-361_force_constants.json.xz' ) )
    reason = (
        'VDOS curves of the force constants of the Materials Project'
        f' (mp-361) from which those of {fn} were made, without the'
        ' scaling of the energies below 40 meV. Its mean squared'
        f' displacements at {T_KIRFEL} K, {mu["Cu"]:.4f} (Cu) and'
        f' {mu["O"]:.4f} Aa^2 (O), are {rel( mu["Cu"], kirfel_ueq["Cu"] )}'
        f' and {rel( mu["O"], kirfel_ueq["O"] )} from the Ueq measured by'
        f' Kirfel and Eichhorn 1990 ({fn}: {rel( m["Cu"], kirfel_ueq["Cu"] )}'
        f' and {rel( m["O"], kirfel_ueq["O"] )}), and the entropy of'
        f' NIST-JANAF implies phonon energies {pct( su[at[298.15]] )} above'
        ' its own at 298.15 K. Its harmonic Cv is'
        f' {hr( 2 )} from the Cp measured by Hu and Johnston 1951 on average'
        f' from 14 to 20, 20 to 30, 30 to 50 and 50 to 100 K ({fn}:'
        f' {hr( 1 )}). The elastic constant C44 of the force constants,'
        f' {ce["C44"]:.1f} GPa, is far below the {hallberg["C44"]:.1f} GPa'
        ' measured by Hallberg and Hanson 1970 at 20 C: the transverse'
        ' acoustic modes are too soft. Against the phonon energies measured'
        ' by Beg and Shapiro 1976 at room temperature, its acoustic branches'
        f' are {pct( dn["mp"]["acoustic"][3] )} low on average (rms'
        f' {dn["mp"]["acoustic"][2]:.2f} meV, {fn}'
        f' {dn["scaled"]["acoustic"][2]:.2f} meV) and the optic branches'
        f' from Gamma25 and Gamma12\' {pct( dn["mp"][kinds[1][0]][3] )} low'
        f' ({fn}: {pct( dn["scaled"][kinds[1][0]][3] )} low).' )
    cp_comment = (
        'NIST-JANAF table Cu-019 (Cu2O, an evaluation of calorimetry). The'
        f' harmonic Cv of {fn} is {spct( c[at[100]] )},'
        f' {spct( c[at[200]] )} and {spct( c[at[298.15]] )} from Cp at 100,'
        ' 200 and 298.15 K, that of the unscaled Materials Project curves'
        f' {spct( cu[at[100]] )}, {spct( cu[at[200]] )} and'
        f' {spct( cu[at[298.15]] )}. From {xmax:g} K Cp exceeds the'
        ' harmonic Cv of both by more than they differ (by thermal'
        f' expansion and anharmonicity), so the plot ends at {xmax:g} K.'
        ' Hu and Johnston 1951 measured Cp by adiabatic calorimetry from 15'
        ' to 300 K (59 points, not used in the scaling). On average from 14'
        ' to 20, 20 to 30, 30 to 50 and 50 to 100 K the harmonic Cv of'
        f' {fn} is {hr( 1 )} from their Cp, that of the unscaled curves'
        f' {hr( 2 )} and that of NCrystal 4.4.6 {hr( 0 )}. Cp - Cv is below'
        ' 0.1% of Cp up to 100 K (with the volume expansion of at most'
        ' 8e-6/K measured by Schafer and Kirfel 2002), so a harmonic Cv'
        ' above Cp is an error: the unscaled and NCrystal 4.4.6 curves have'
        f' far too many low energy modes, and the Cv of {fn}, from'
        f' {pct( hn[1]["rows"].min() )} below Cp at 14.7 K, is above it from'
        f' {cx[1]:g} to {cx[2]:g} K, by up to {pct( cx[0] )}. The entropy of'
        ' Hu and Johnston at 298.16 K, 93.9(3) J/(K mol Cu2O), is'
        f' {pct( 1 / sj - 1 )} above the NIST-JANAF evaluation, to which the'
        ' curves were scaled.' )
    s_comment = (
        f'NIST-JANAF table Cu-019 (Cu2O, an evaluation of calorimetry). The'
        f' phonon energies of {fn} below 40 meV are scaled so that its'
        ' entropy matches NIST-JANAF at 298.15 K. The entropy then implies'
        ' phonon energies'
        f' {spct( s[at[100]] )}, {spct( s[at[500]] )} and'
        f' {spct( s[at[1000]] )} from those of {fn} at 100, 500 and 1000 K,'
        f' and {spct( su[at[100]] )}, {spct( su[at[298.15]] )} and'
        f' {spct( su[at[500]] )} from those of the unscaled Materials'
        ' Project curves at 100, 298.15 and 500 K.' )
    def rise( a, b, el ):
        return rel( a[el] - b[el], kirfel_ueq[el] - kirfel100[el] )
    def msd_comment( el ):
        return (
            f'Ueq of {el} from the anisotropic displacements refined by Kirfel'
            ' and Eichhorn 1990 (X-ray diffraction on single crystals, Table'
            f' 4): {kirfel_ueq[el]:.4f} Aa^2 at {T_KIRFEL} K (refinement'
            ' JOIN of their synchrotron and tube data) and'
            f' {kirfel100[el]:.5f} Aa^2 at 100 K (refinement RSH of the tube'
            f' data of Restori and Schwarzenbach). Against these, {fn} gives'
            f' {rel( m[el], kirfel_ueq[el] )} and'
            f' {rel( m1[el], kirfel100[el] )}, the unscaled Materials Project'
            f' curves {rel( mu[el], kirfel_ueq[el] )} and'
            f' {rel( mu1[el], kirfel100[el] )}. The rise from 100 to'
            f' {T_KIRFEL} K, set by the lowest phonon energies, is'
            f' {rise( m, m1, el )} in {fn} and {rise( mu, mu1, el )} in the'
            ' unscaled curves.' )
    u = k['Cu']
    uf = np.asarray( produce.uij_cu() ) * m['Cu'] / produce.uij_cu()[0]
    ax = lambda x: ( x[0] + 2 * x[3], x[0] - x[3] ) # noqa: E731
    an = lambda x: matutils.anisotropy( # noqa: E731
        np.linalg.eigvalsh( tensor( x ) ) )
    uij_comment = (
        'Kirfel and Eichhorn 1990 (X-ray diffraction on a single crystal at'
        f' {T_KIRFEL} K, refinement JOIN of their synchrotron and tube data,'
        ' Table 4: U11 0.01900(4), U12 -0.00084(1) Aa^2). The curves have'
        ' the shape of the uij of Cu in'
        f' {fn}, scaled to the mean squared displacement of its phonon'
        f' spectrum. At {T_KIRFEL} K they give U11 and U12 of {uf[0]:.4f} and'
        f' {uf[3]:.4f} Aa^2, measured {u[0]:.4f} and {u[3]:.4f} Aa^2'
        ' (U22 = U33 = U11, U13 = U23 = U12 by symmetry): displacements'
        f' of {ax( uf )[0]:.4f} Aa^2 along the O-Cu-O axis [111] and'
        f' {ax( uf )[1]:.4f} Aa^2 across, measured {ax( u )[0]:.4f} and'
        f' {ax( u )[1]:.4f} Aa^2. The anisotropy (largest minus smallest'
        f' principal value, over their mean) is {an( uf ):.2f} in the curves'
        f' and {an( u ):.2f} measured.' )
    vdos_comment = (
        'The measured elastic constants of Cu2O at 20 C (Hallberg and Hanson'
        ' 1970) are C11, C12 and C44 of'
        f' {hallberg["C11"]:g}, {hallberg["C12"]:g} and'
        f' {hallberg["C44"]:.1f} GPa, those of the force constants of the'
        f' Materials Project {ce["C11"]:.0f}, {ce["C12"]:.0f} and'
        f' {ce["C44"]:.1f} GPa (from the acoustic slopes): with C44'
        ' too small, the transverse acoustic modes are too soft, and the'
        f' energies of {fn} below 40 meV are scaled up. The measured phonon'
        ' energies are in the plot of the phonon dispersion.' )
    sn = sound_numbers( quiet = True )
    v0 = sn[SND_REF][1]
    def vr( lbl, waves ):
        # Range of the velocities of waves (indices of sound_waves) against
        # the measured ones, as percentages without sign.
        r = sorted( abs( sn[lbl][1][i] / v0[i] - 1 ) for i in waves )
        return ( f'{100 * r[0]:.0f}%' if f'{100 * r[0]:.0f}'
                 == f'{100 * r[-1]:.0f}' else
                 f'{100 * r[0]:.0f} to {100 * r[-1]:.0f}%' )
    def kd( key ):
        return ', '.join( pct( dn[key][k][3] ) + ( ' low' if dn[key][k][3] < 0
                                                  else ' high' )
                          for k, _ in kinds )
    dvec = ( '{ "Gamma-X" = [0, 0, 1], "Gamma-M" = [1, 1, 0],'
             ' "Gamma-R" = [1, 1, 1] }' )
    disp_comment = (
        'Phonon energies of a single crystal at room temperature (20 C) by'
        ' inelastic neutron scattering (Beg and Shapiro 1976, Table I, the'
        ' rows of [00z]TA beyond zeta 0.136 left out as misprinted), and'
        ' sound velocities of the elastic constants measured at 20 C by'
        ' Hallberg and Hanson 1970, against the branches of the force'
        f' constants of the Materials Project (mp-361) with the map of'
        f' energies of {fn} (below 20 meV scaled by'
        f' {produce.scale():.3f}, linearly to no change at 40 meV) and'
        ' without it. Each measured branch against the calculated branch'
        ' from the same group of modes at Gamma nearest in rms: the'
        ' acoustic branches, the optic branches from Gamma25 and Gamma12\''
        f' and those from the lower Gamma15 are {kd( "scaled" )} on'
        f' average in {fn} (rms {dn["scaled"]["acoustic"][2]:.1f},'
        f' {dn["scaled"][kinds[1][0]][2]:.1f} and'
        f' {dn["scaled"][kinds[2][0]][2]:.1f} meV), {kd( "mp" )} without'
        f' the map (rms {dn["mp"]["acoustic"][2]:.1f},'
        f' {dn["mp"][kinds[1][0]][2]:.1f} and'
        f' {dn["mp"][kinds[2][0]][2]:.1f} meV). The map raises the optic'
        ' modes of 18 to 30 meV by 2 to 3 meV, too much for the branches'
        ' rising from Gamma15 at 18 meV (measured above about 25 meV near'
        ' the zone boundary these are uncertain, the publication says).'
        ' Near Gamma the transverse acoustic modes stay too soft: the sound'
        ' waves of C44 (along [001], and along [110] polarised along [001])'
        f' are {vr( LBL_SC, ( 1, 3 ) )} slower than measured in {fn},'
        f' {vr( LBL_MP, ( 1, 3 ) )} without the map, while the longitudinal'
        f' waves are {vr( LBL_SC, ( 0, 2, 5 ) )} and'
        f' {vr( LBL_MP, ( 0, 2, 5 ) )} faster.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "kirfel1990_cu2o_{el.lower()}"
element = "{el}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity
# measured by Hu and Johnston 1951 and the evaluation of NIST-JANAF, the
# displacements of Cu and O from X-ray diffraction (Kirfel and Eichhorn
# 1990), the phonon dispersion measured by Beg and Shapiro 1976 and the
# elastic constants of Hallberg and Hanson 1970.

[[datafile]]
file = "{fn_unscaled}"
label = "Materials Project, not scaled"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = {xmax:g}

[[plot.data]]
literature = "janaf_cu019_cu2o"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "hu1951_cu2o"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "janaf_cu019_cu2o_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "uij"
title = "anisotropic displacements of Cu"
cfg = [""]
comment = {q( uij_comment )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "kirfel1990_cu2o_uij_cu"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
comment = {q( vdos_comment )}
no_data_reason = {q( 'The measured phonon spectra of Cu2O (Gupta et al. 2014,'
                     ' Saunders et al. 2022, inelastic neutron scattering)'
                     ' are given only as figures, and are not among the'
                     ' data used.' )}

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-M", "Gamma-R"]
direction_vectors = {dvec}
comment = {q( disp_comment )}

[[plot.data]]
literature = "beg1976_cu2o"

[[plot.data]]
literature = "hallberg1970_cu2o_sound"

[[plot.data]]
literature = "materialsproject_mp361_cu2o_scaled"
line = true
line_reason = {q( line_reason( 'scaled' ) )}
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp361_cu2o"
line = true
line_reason = {q( line_reason( 'mp' ) )}
vdos_of_datafile = "{fn_unscaled}"
extra = true
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and Kirfel and Eichhorn 1990, and the data file with the unscaled
    # curves of the Materials Project.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_unscaled )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Cu-019 (copper oxide, Cu2O)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    origin = ( ' of crystalline Cu2O per mol of Cu2O, from 100 to 1500 K,'
               ' from table Cu-019 of NIST-JANAF (melting point 1517 K). An'
               ' evaluation of calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_cu019_cu2o', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_cu019_cu2o_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    T, cp = hu()
    compare.export_literature(
        'hu1951_cu2o', ref( [ 'J.-H.Hu', 'H.L.Johnston' ], 'Low temperature'
                            ' heat capacities of inorganic solids. IX. Heat'
                            ' capacity and thermodynamic properties of'
                            ' cuprous oxide from 14 to 300 K', 'Journal of'
                            ' the American Chemical Society 73 (1951)'
                            ' 4550-4551', 1951, '10.1021/ja01154a017' ),
        'Heat capacity Cp of Cu2O per mol of Cu2O, all 59 points measured by'
        ' adiabatic calorimetry from 14.72 to 299.64 K (Table I of the'
        ' publication, in calories, converted with the defined calorie of'
        ' 4.1840 J, as the publication does not state it). Sample of 112.282'
        ' g of powder, 99.80% Cu2O. No uncertainty of Cp is printed.',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : ( 3 * cp ).round( 4 )
                             .tolist() } ] )
    kref = ref( [ 'A.Kirfel', 'K.Eichhorn' ], 'Accurate structure analysis'
                ' with synchrotron radiation. The electron density in Al2O3'
                ' and Cu2O', 'Acta Crystallographica A46 (1990) 271-284',
                1990, '10.1107/S0108767389012596' )
    how = ( ' from Table 4 of the publication: refinement JOIN of their'
            ' synchrotron and Mo tube data on a single crystal at 295 K'
            ' (Table 2), as given in COD entry 9007497, and refinement RSH of'
            ' the Mo tube data of Restori and Schwarzenbach at 100 K (harmonic'
            ' multipole models, no uncertainty of Ueq given).' )
    for el, u in kirfel().items():
        compare.export_literature(
            f'kirfel1990_cu2o_{el.lower()}', kref, 'Mean squared'
            f' displacement (Ueq, the mean of U11, U22 and U33) of {el} in'
            ' Cu2O' + how, 'msd', [ { 'temperatures_K' : [ 100.0,
                                                          float( T_KIRFEL ) ],
                                      'msd_AA2' : [ kirfel100[el], round(
                                          sum( u[:3] ) / 3, 5 ) ] } ] )
    u = kirfel()['Cu']
    compare.export_literature(
        'kirfel1990_cu2o_uij_cu', kref, 'Anisotropic displacements U11 and'
        ' U12 of Cu in Cu2O (U22 = U33 = U11 and U13 = U23 = U12 by'
        ' symmetry), in the setting Pn-3m origin choice 1 (Cu at 1/4,1/4,1/4,'
        ' the publication uses origin choice 2, which leaves the uij'
        ' unchanged),' + how + ' Uncertainties printed: U11 0.01900(4) and'
        ' U12 -0.00084(1) Aa^2 at 295 K, 0.00757(1) and -0.00031(2) Aa^2 at'
        ' 100 K.', 'uij',
        [ { 'site' : 'Cu', 'position' : [ 0.25, 0.25, 0.25 ],
            'component' : n, 'temperatures_K' : [ 100.0, float( T_KIRFEL ) ],
            'uij_AA2' : [ x100, x ] } for n, x100, x in (
                ( 'U11', kirfel100_cu[0], u[0] ),
                ( 'U12', kirfel100_cu[1], u[3] ) ) ] )
    export_dispersion()

mp_ref = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
mp_url = 'https://www.materialsproject.org/materials/mp-361'
branch_text = (
    ' along (0,0,xi) (Gamma-X), (xi,xi,0) (Gamma-M) and (xi,xi,xi)'
    ' (Gamma-R) in units of 2 pi/a of the cubic cell, xi in steps of 0.01,'
    ' one series per branch, followed through crossings by the overlap of'
    ' the eigenvectors at neighbouring wave vectors.' )

def export_dispersion():
    # The phonon energies of Beg and Shapiro 1976, the sound velocities of
    # the elastic constants of Hallberg and Hanson 1970 at 20 C, and the
    # branches of the Materials Project with and without the map of
    # energies of the proposed curves.
    compare.export_literature(
        'beg1976_cu2o', ref( [ 'M.M.Beg', 'S.M.Shapiro' ], 'Study of phonon'
                             ' dispersion relations in cuprous oxide by'
                             ' inelastic neutron scattering', 'Physical'
                             ' Review B 13 (1976) 1728-1734', 1976,
                             '10.1103/PhysRevB.13.1728' ),
        'Phonon energies of a single crystal of Cu2O at 20 C (taken as 293'
        ' K) by coherent inelastic neutron scattering (triple axis), with'
        ' the errors printed, Table I of the publication, along [00zeta],'
        ' [zeta zeta 0] and [zeta zeta zeta] (zeta in units of 2 pi/a, xi'
        ' here), one series per branch with the labels printed (TA, LA, O'
        ' and the representation, two blocks headed Sigma3 from Gamma15).'
        ' The rows of [00zeta]TA at zeta 0.20 to 0.50 repeat those of'
        ' [00zeta]LA, a misprint (the elastic constant c44 of the'
        ' publication gives 2.9 meV at zeta 0.20, not 8.5), and are left'
        ' out. The publication finds the energies above about 25 meV near'
        ' the zone boundary uncertain.', 'dispersion',
        [ { 'temperature_K' : 293.0, 'direction' : k[0],
            'branch' : f'{k[1]} {k[2]}', 'xi' : z.tolist(),
            'energy_meV' : e.tolist(), 'energy_err_meV' : de.tolist(),
            'method' : 'neutron' } for k, ( _, z, e, de ) in beg().items() ] )
    v = velocities( hallberg, rho_elastic )
    compare.export_literature(
        'hallberg1970_cu2o_sound', ref( [ 'J.Hallberg', 'R.C.Hanson' ], 'The'
                                        ' elastic constants of cuprous'
                                        ' oxide', 'physica status solidi 42'
                                        ' (1970) 305-309', 1970,
                                        '10.1002/pssb.19700420131' ),
        'Sound velocities of Cu2O at 20 C (taken as 293 K) from the elastic'
        ' constants measured by ultrasonic pulse echo on a single crystal'
        ' (Table 1 of the publication: c11, c12, c44 ='
        f' {hallberg["C11"]:g}, {hallberg["C12"]:g}, {hallberg["C44"]:g}'
        ' GPa), as v = sqrt(C/rho) with the density of 6.07 g/cm^3 used'
        ' there, along [001], [110] and [111], one series per wave, with'
        ' the polarisation of the transverse waves along [110] in its'
        ' label.', 'sound_velocity',
        [ { 'temperature_K' : 293.0, 'direction' : d, 'branch' : br,
            'velocity_m_per_s' : round( x ), 'method' : 'elastic constants' }
          for ( d, br, _ ), x in zip( sound_waves, v, strict = True ) ] )
    s = produce.scale()
    for key, ident, text in (
            ( 'mp', 'materialsproject_mp361_cu2o', 'Phonon branches of Cu2O'
              ' calculated with phonopy from the force constants of the'
              ' Materials Project (pheasy, with the non-analytic term from'
              f' its Born charges, a = 4.231 Aa), entry mp-361, {mp_url},'
              ' the calculation behind the phonon spectra of'
              f' {fn_unscaled},' ),
            ( 'scaled', 'materialsproject_mp361_cu2o_scaled', 'The phonon'
              ' branches of materialsproject_mp361_cu2o with the map of'
              ' energies which turns the phonon spectra of'
              f' {fn_unscaled} into those of {fn}: energies E below 20 meV'
              f' become {s:.3f} E, linearly to no change at 40 meV, higher'
              ' ones are kept,' ) ):
        b = bands( key )
        compare.export_literature(
            ident, mp_ref, text + branch_text, 'dispersion',
            [ { 'direction' : d, 'xi' : XI.tolist(),
                'energy_meV' : [ round( float( y ), 3 ) + 0.0
                                 for y in b[d][:, j] ] }
              for d in paths for j in range( b[d].shape[1] ) ],
            calculated = True, terms = 'CC-BY-4.0',
            stated_at = 'https://next-gen.materialsproject.org/about/terms' )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        print( f'{lbl}: density {info.density:.4f} g/cm3' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    for key, d in phonopy_results().items():
        print( f'{key}: a={d["a"]:.4f}Aa, mesh {d["mesh"]}, '
               f'{d["n_imaginary"]} imaginary frequencies' )
        for e, v in d['elements'].items():
            print( f'  {e}: msd at 293K {v["msd"]:.5f} Aa^2, mean energy '
                   f'{1e3 * v["mean_energy"]:.2f} meV' )
        for lbl, s in d['sites'].items():
            an = matutils.anisotropy( [ v['U'] for v in s['axes'] ] )
            print( f'  {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}, '
                   f'anisotropy {an:.3f}' )
    u = [ .019 - .00084 * 2, .019 + .00084 ]
    print( f'Kirfel and Eichhorn, Cu: msd along [111] {u[0]:.4f}, '
           f'perpendicular {u[1]:.4f}, anisotropy '
           f'{matutils.anisotropy( [ u[0], u[1], u[1] ] ):.3f}' )

def taper_check():
    # Scale factor and msd at 293K with other energies of the taper of
    # phonons.warp in produce (the default 20 to 40 meV).
    e = ( produce.e1, produce.e2 )
    for produce.e1, produce.e2 in ( ( .015, .030 ), e, ( .025, .050 ) ):
        s = produce.scale()
        m = produce.msd( produce.with_curves( produce.composer( '' ), s ) )
        print( f'taper {1e3 * produce.e1:g}-{1e3 * produce.e2:g} meV: scale '
               f'{s:.3f}, msd at 293K Cu {m["Cu"]:.4f}, O {m["O"]:.4f}' )
    produce.e1, produce.e2 = e

def target_check():
    # The scale factor of phonons.warp for other targets than the entropy of
    # NIST-JANAF at 298.15 K: the entropy measured by Hu and Johnston at
    # 298.16 K, a least-squares fit of Cv to their Cp from 20 to 100 K, and
    # the smallest factor with Cv not above Cp at any of their points. For
    # each: msd at 295 and 100 K against Kirfel and Eichhorn 1990, the
    # largest and smallest Cv/Cp - 1 at the points of Hu and Johnston, and
    # the entropy at 298.15 K against Hu and Johnston.
    c = produce.curves()
    Ts, _, Ss = produce.hu_smoothed()
    s_hu = float( Ss[ list( Ts ).index( 298.16 ) ] )
    T, _ = hu()
    sel = ( T >= 20 ) & ( T < 100 )
    def ratio( s ):
        return produce.hu_ratio( produce.with_curves( produce.composer( '' ),
                                                      s ) )[1]
    fits = { 'NIST-JANAF S(298.15 K)' : produce.scale(),
             'Hu and Johnston S(298.16 K)' : round( brentq(
                 lambda s: produce.entropy( c, s, 298.15 ) - s_hu, 0.8, 1.6 ),
                 3 ),
             'Hu and Johnston Cp, 20 to 100 K' : round( minimize_scalar(
                 lambda s: float( np.sum( ratio( s )[sel]**2 ) ),
                 bounds = ( 1.0, 1.4 ), method = 'bounded',
                 options = { 'xatol' : 1e-4 } ).x, 3 ),
             'Cv not above Cp' : round( brentq(
                 lambda s: ratio( s ).max(), 1.0, 1.4 ) + 0.0005, 3 ) }
    for lbl, s in fits.items():
        comp = produce.with_curves( produce.composer( '' ), s )
        m, m100 = produce.msd( comp ), produce.msd( comp, 100 )
        d = ratio( s )
        print( f'{lbl}: scale {s:.3f}, msd at 295 K ' + ', '.join(
            f'{e} {m[e]:.4f} ({m[e] / kirfel_ueq[e] - 1:+.0%})'
            for e in elements ) + ', at 100 K ' + ', '.join(
            f'{e} {m100[e]:.5f} ({m100[e] / kirfel100[e] - 1:+.0%})'
            for e in elements ) + f', Cv/Cp-1 from {d.min():+.1%} at'
            f' {T[d.argmin()]:g} K to {d.max():+.1%} at {T[d.argmax()]:g}'
            f' K, S(298.15 K) {produce.entropy( c, s, 298.15 ) / s_hu - 1:+.1%}'
            ' from Hu and Johnston' )
    # All energies scaled alike (the taper above the highest energy), fitted
    # to the entropy of NIST-JANAF at 298.15 K.
    e = ( produce.e1, produce.e2 )
    produce.e1, produce.e2 = 0.2, 0.3
    s = produce.scale()
    comp = produce.with_curves( produce.composer( '' ), s )
    m = produce.msd( comp )
    T9, cp9, _ = compare.janaf( janaf_table, tmin = 298.15, tmax = 298.15 )
    cv = produce.cv_comp( comp, T9 )[0] / ( cp9[0] / 3 ) - 1
    produce.e1, produce.e2 = e
    print( f'all energies scaled alike: scale {s:.3f}, msd at 295 K ' +
           ', '.join( f'{el} {m[el]:.4f} ({m[el] / kirfel_ueq[el] - 1:+.0%})'
                      for el in elements )
           + f', Cv/Cp(JANAF)-1 at 298.15 K {cv:+.1%}' )

def elastic( ph ):
    # Elastic constants (GPa) of a cubic calculation from the acoustic slopes
    # at q=0.002/Aa along [100] and [110] (the three modes of smallest
    # |frequency|, classified by the direction of the mass-weighted mean
    # displacement). C' is (C11-C12)/2, C44 from both directions.
    cell, m = ph.primitive.cell, ph.primitive.masses
    rho = m.sum() * 1.66053907e-27 / ( abs( np.linalg.det( cell ) ) * 1e-30 )
    h = np.sqrt( .5 )
    dirs = ( ( ( 1, 0, 0 ), ( ( 'C44', ( 0, 1, 0 ) ), ( 'C44', ( 0, 0, 1 ) ),
                              ( 'C11', ( 1, 0, 0 ) ) ) ),
             ( ( h, h, 0 ), ( ( "C'", ( h, -h, 0 ) ),
                              ( 'C44 [110]', ( 0, 0, 1 ) ),
                              ( 'CL [110]', ( h, h, 0 ) ) ) ) )
    out = {}
    for d, pols in dirs:
        ph.run_qpoints( [ cell @ ( 0.002 * np.asarray( d ) ) ],
                        with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies[0], ph.qpoints.eigenvectors[0]
        for b in np.argsort( np.abs( f ) )[:3]:
            u = ( np.sqrt( m )[:, None] * ev[:, b].reshape( -1, 3 ) ).sum( 0 )
            k = max( pols, key = lambda p: abs( np.dot( u, p[1] ) ) )[0]
            out[k] = rho * ( f[b] * 1e12 / ( 0.002 * 1e10 ) )**2 / 1e9
    out['C12'] = out['C11'] - 2 * out["C'"]
    return out

def elastic_check():
    inp = matutils.subdir( 'input' )
    print( 'Hallberg and Hanson 1970, 20 C: '
           + ', '.join( f'{k} {v} GPa' for k, v in hallberg.items() ) )
    for lbl, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-361_phonopy_params.yaml.xz' ) ),
                     ( 'Materials Project', phonons.load_mp(
            inp / 'mp-361_force_constants.json.xz' ) ) ):
        c = elastic( ph )
        print( f'{lbl}: ' + ', '.join( f'{k} {v:.1f} GPa'
                                       for k, v in sorted( c.items() ) ) )

# ---------------------------------------------------------------- dispersion

# Directions of Beg and Shapiro 1976 (Table I): name for ncrystal-datalib,
# label in the table and direction (units of 2pi/a, zeta 0 to 0.5).
paths = { 'Gamma-X' : ( '[00z]', ( 0, 0, 1 ) ),
          'Gamma-M' : ( '[zz0]', ( 1, 1, 0 ) ),
          'Gamma-R' : ( '[zzz]', ( 1, 1, 1 ) ) }
# The branches (indices from the lowest at Gamma, as in all three
# calculations) of each group of modes at Gamma: acoustic, Gamma25, Gamma12'
# and the lower Gamma15 (the optic group of Table I).
groups = { 'A' : ( 0, 1, 2 ), 'Gamma25' : ( 3, 4, 5 ),
           "Gamma12'" : ( 6, 7 ), 'Gamma15' : ( 8, 9, 10 ) }
XI = np.round( np.arange( 0, 0.5001, 0.01 ), 2 )
LBL_PDB = 'phonondb mp-361 (PBEsol)'
LBL_MP = 'Materials Project mp-361, not scaled'
LBL_SC = 'Materials Project mp-361, scaled below 40 meV'
calcs = ( ( 'phonondb', LBL_PDB ), ( 'mp', LBL_MP ), ( 'scaled', LBL_SC ) )

def beg():
    # Measured series of Table I of Beg and Shapiro 1976: {(path, branch,
    # label): (group, zeta, energy, error)} (arrays), without the misprinted
    # rows of [00z]TA (zeta 0.20 to 0.50, which repeat those of [00z]LA).
    rev = { v[0] : k for k, v in paths.items() }
    out = {}
    for r in produce.rows( 'beg1976_tableI.csv' ):
        d, br = r['direction'].split( ']' )
        z = float( r['zeta'] )
        if d == '[00z' and br == 'TA' and z > 0.15:
            continue
        g = ( 'A' if br in ( 'TA', 'LA' )
              else r['symmetry_label'].split( 'from ' )[1].split()[0] )
        k = ( rev[d + ']'], br, r['symmetry_label'] )
        out.setdefault( k, [ g, [], [], [] ] )
        for i, x in enumerate( ( z, r['omega (meV)'], r['omega_sd'] ) ):
            out[k][i + 1].append( float( x ) )
    return { k : ( g, *map( np.array, v ) )
             for k, ( g, *v ) in out.items() }

@functools.cache
def phonopy_obj( key ):
    inp = matutils.subdir( 'input' )
    if key == 'phonondb':
        return phonons.load( inp / 'phonondb_mp-361_phonopy_params.yaml.xz' )
    return phonons.load_mp( inp / 'mp-361_force_constants.json.xz' )

@functools.cache
def bands( key ):
    # Branches (meV) along paths at XI (1e-3 for zeta 0), followed through
    # crossings by the overlap of the eigenvectors at neighbouring wave
    # vectors (phonopy): {path: array (XI, branch)}. 'scaled': those of the
    # Materials Project with the energies mapped as the proposed curves.
    if key == 'scaled':
        s = produce.scale()
        return { k : 1e3 * phonons.warp( v / 1e3, s, produce.e1, produce.e2 )
                 for k, v in bands( 'mp' ).items() }
    ph = phonopy_obj( key )
    out = {}
    for name, ( _, d ) in paths.items():
        ph.run_band_structure( [ np.outer( np.maximum( XI, 1e-3 ), d ) ],
                               is_band_connection = True )
        out[name] = ( np.array( ph.band_structure.frequencies[0] )
                      * phonons.THZ2EV * 1e3 )
    return out

def matched( key ):
    # Each measured series against the branch of its group nearest in rms:
    # {series: (branch, calculated energies at its points)}.
    b = bands( key )
    out = {}
    for k, ( g, z, e, _ ) in beg().items():
        c = { i : np.interp( z, XI, b[k[0]][:, i] ) for i in groups[g] }
        i = min( c, key = lambda j: np.mean( ( c[j] - e )**2 ) )
        out[k] = ( i, c[i] )
    return out

def rms( d ):
    return float( np.sqrt( np.mean( np.square( d ) ) ) )

# Kinds of branches in the tables of the README.
kinds = ( ( 'acoustic', ( 'A', ) ),
          ( "optic from Gamma25 and Gamma12'", ( 'Gamma25', "Gamma12'" ) ),
          ( 'optic from Gamma15', ( 'Gamma15', ) ) )

def dispersion_numbers( quiet = False ):
    # rms and mean of calculated - measured energies (meV) per series, per
    # kind and in all, for each calculation. Returns {key: {kind or 'all':
    # (n, mean, rms, mean relative)}}.
    m = beg()
    res = {}
    print_ = ( lambda *_: None ) if quiet else print
    for key, lbl in calcs:
        mt = matched( key )
        print_( f'{lbl}: against Beg and Shapiro 1976 (calculated - measured,'
               ' meV), per series: n, mean, rms' )
        for k, ( i, c ) in mt.items():
            d = c - m[k][2]
            print_( f'  {k[0]} {k[1]} {k[2]}: branch {i}, {len( d )}, '
                   f'{d.mean():+.2f}, {rms( d ):.2f}' )
        res[key] = {}
        for kind, gs in ( *kinds, ( 'all', tuple( groups ) ) ):
            ks = [ k for k in m if m[k][0] in gs ]
            d = np.concatenate( [ mt[k][1] - m[k][2] for k in ks ] )
            r = np.concatenate( [ mt[k][1] / m[k][2] - 1 for k in ks ] )
            res[key][kind] = ( len( d ), float( d.mean() ), rms( d ),
                               float( r.mean() ) )
            print_( f'  {kind}: {len( d )} points, mean {d.mean():+.2f} meV'
                   f' ({100 * r.mean():+.1f}%), rms {rms( d ):.2f} meV' )
        g = bands( key )['Gamma-X'][0]
        print_( '  at Gamma (meV): ' + ', '.join(
            f'{n} {g[list( v )].mean():.2f}' for n, v in groups.items()
            if n != 'A' ) + ' (measured 10.8, 13.0, 18.0)' )
    return res

def plot_dispersion( plt ):
    m = beg()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.2 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1.41, 1.73 ] )
    st = { 'phonondb' : { 'color' : 'C2', 'lw' : 0.8, 'ls' : ':' },
           'mp' : { 'color' : 'C0', 'lw' : 0.8, 'ls' : '--' },
           'scaled' : { 'color' : 'C3', 'lw' : 1.2 } }
    lbls = { 'phonondb' : compare.candidate( LBL_PDB ),
             'mp' : compare.candidate( LBL_MP ),
             'scaled' : compare.proposed( LBL_SC ) }
    for ax, ( name, ( dn, d ) ) in zip( axs, paths.items(), strict = True ):
        w = np.linalg.norm( d )
        for key, _ in calcs:
            b = bands( key )[name]
            for j in range( 11 ):
                ax.plot( XI * w, b[:, j], label = lbls[key] if j == 0 else
                         None, **st[key] )
        first = True
        for k, ( _, z, e, de ) in m.items():
            if k[0] == name:
                ax.errorbar( z * w, e, yerr = de, fmt = 'o', ms = 2.5,
                             color = 'k', mfc = 'none', capsize = 1.2,
                             lw = 0.6, label = compare.measured(
                                 'Beg and Shapiro 1976, 293 K' )
                             if first else None )
                first = False
        ax.set_title( f'{name} {dn}', loc = 'left', fontsize = 8 )
        ax.set_xlim( 0, 0.5 * w )
        ax.set_xlabel( '|q| a/2pi', fontsize = 7 )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 32 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

# Sound waves: path, branch, direction of propagation and polarisation, and
# the elastic constant rho v^2 as (C11, C12, C44) weights.
sound_waves = (
    ( 'Gamma-X', 'LA', ( 1, 0, 0 ) ),
    ( 'Gamma-X', 'TA', ( 0, 0, 1 ) ),
    ( 'Gamma-M', 'LA', ( .5, .5, 1 ) ),
    ( 'Gamma-M', 'TA [001]', ( 0, 0, 1 ) ),
    ( 'Gamma-M', 'TA [1-10]', ( .5, -.5, 0 ) ),
    ( 'Gamma-R', 'LA', ( 1 / 3, 2 / 3, 4 / 3 ) ),
    ( 'Gamma-R', 'TA', ( 1 / 3, -1 / 3, 1 / 3 ) ) )

def velocities( c, rho ):
    # Sound velocities (m/s) of sound_waves for elastic constants c (GPa)
    # and density rho (g/cm3).
    return [ float( np.sqrt( 1e9 * ( w[0] * c['C11'] + w[1] * c['C12']
                                     + w[2] * c['C44'] ) / ( 1e3 * rho ) ) )
             for _, _, w in sound_waves ]

def debye_elastic( c, rho, n = 4000 ):
    # Debye temperature (K) of the elastic constants c (GPa) at density rho
    # (g/cm3), 6 atoms in the cell of a, from the sound velocities in n
    # directions.
    v = compare.christoffel( compare.elastic_cubic(
        *( 1e9 * c[k] for k in ( 'C11', 'C12', 'C44' ) ) ), 1e3 * rho,
        compare.sphere_directions( n ) )
    return compare.debye_from_sound( v, 6 / ( 1e-10 * a )**3 )

def calc_elastic( key ):
    # Elastic constants (GPa) and density (g/cm3) of a calculation, from its
    # acoustic slopes. 'scaled': those of the Materials Project with the
    # energies below 20 meV scaled (constants by the square of the factor).
    ph = phonopy_obj( 'mp' if key == 'scaled' else key )
    m = ph.primitive.masses.sum() * 1.66053907e-24
    rho = m / ( abs( np.linalg.det( ph.primitive.cell ) ) * 1e-24 )
    c = elastic( ph )
    if key == 'scaled':
        c = { k : v * produce.scale()**2 for k, v in c.items() }
    return c, rho

SND_REF = 'Hallberg and Hanson 1970, 20 C'

def sound_numbers( quiet = False ):
    # Sound velocities and Debye temperatures of the elastic constants: the
    # measured ones and those of the calculations. Returns {label: (c,
    # velocities, Debye temperature)}.
    out = { SND_REF : ( hallberg, rho_elastic ),
            'Hallberg and Hanson 1970, 4 K' : ( hallberg0, rho_elastic ),
            'Beg and Shapiro 1976, 20 C' : ( beg_elastic(), rho_elastic ),
            **{ lbl : calc_elastic( key ) for key, lbl in calcs } }
    res = {}
    ref = velocities( hallberg, rho_elastic )
    for lbl, ( c, rho ) in out.items():
        v = velocities( c, rho )
        res[lbl] = ( c, v, debye_elastic( c, rho ) )
        if quiet:
            continue
        print( f'{lbl}: ' + ', '.join( f'{k} {x:.1f}' for k, x in c.items()
                                       if k in ( 'C11', 'C12', 'C44' ) )
               + f' GPa, rho {rho:.3f} g/cm3, Debye temperature'
               f' {res[lbl][2]:.0f} K, sound velocities / Hallberg 20 C: '
               + ', '.join( f'{p} {b} {x / y:.2f}' for ( p, b, _ ), x, y
                            in zip( sound_waves, v, ref, strict = True ) ) )
    return res

def main():
    plt = plots.plt()
    plot_structures( plt )
    check_uij()
    plot_vdos( plt )
    plot_thermo( plt )
    plot_cv()
    plot_hu( plt )
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()
    taper_check()
    target_check()
    elastic_check()
    plot_dispersion( plt )
    dispersion_numbers()
    sound_numbers()

if __name__ == '__main__':
    main()
