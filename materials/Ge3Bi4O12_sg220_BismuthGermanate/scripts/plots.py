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




# Plots for the README: Bragg cross sections of the structures compared, and
# for the file of NCrystal 4.4.6, the proposed file (phonondb, low energies
# scaled) and the phonondb curves as calculated: VDOS curves, msd against
# the X-ray Ueq of Serebrennikova et al. 2026 and the neutron B of Bi of
# Fischer and Waldner 1982, heat capacity against Popov et al. 2010, total
# cross sections with and without Bragg scattering. Also the shapes of the
# uij of O and Ge against those measured, and the lowest phonon branches
# against the sound velocities from elastic constants. Prints the numbers
# quoted in README.md, and writes the files for ncrystal-datalib: the
# validation plots for the proposed file, the measured data sets and the
# alternative data file.

import functools
import json

import NCrystal as NC
import numpy as np
import spglib
from phonons import sites
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, phonons, plots

elements = ( 'Bi', 'Ge', 'O' )
natoms = 19 # atoms per formula unit Bi4Ge3O12
hall_number = 516 # I-43d in spglib
MOL_VOLUME = 1.7524e-4 # m^3 per mol of Bi4Ge3O12 (a = 10.519 Aa, Z = 4)
# Elastic constants (GPa) of H. Schweppe, IEEE Trans. Sonics Ultrason. 16
# (1969) 219, as printed by Popov et al. 2010, and with c12 and c44 swapped,
# which reproduces the sound velocities Popov et al. give from them (4.0 and
# 2.5 km/s).
elastic = { 'as printed' : ( 115.8, 43.6, 27.0 ),
            'c12, c44 swapped' : ( 115.8, 27.0, 43.6 ) }

def files():
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'results' ) / fn ),
             ( 'proposed (phonondb, scaled below 20 meV)',
               matutils.subdir( 'output' ) / fn ),
             ( 'phonondb as calculated',
               matutils.subdir( 'output' ) / fn_phonondb ) )

def vdos_files():
    f = files()
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ), f[0][1] ),
             ( compare.proposed( 'phonondb mp-23560, scaled below 20 meV' ),
               f[1][1] ),
             ( compare.candidate( 'phonondb mp-23560 (PBEsol)' ), f[2][1] ) )

def read_csv( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

def value( s ):
    # Value and standard uncertainty of a CIF number like 0.0087(18).
    if '(' not in s:
        return float( s ), 0.0
    v, e = s.rstrip( ')' ).split( '(' )
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e ) * 10.0**-d

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def components( U ):
    return [ float( U[i, j] ) for i, j in ( ( 0, 0 ), ( 1, 1 ), ( 2, 2 ),
                                             ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) ) ]

def to_site( el, pos, U, E ):
    # uij U (and uncertainties E) of a site at position pos moved to the
    # representative position of the data file, with the operations of the
    # space group (signed permutations of the axes, so that the uncertainties
    # move with the components).
    sym = spglib.get_symmetry_from_database( hall_number )
    for R, t in zip( sym['rotations'], sym['translations'], strict = True ):
        d = R @ np.asarray( pos ) + t - np.asarray( sites[el] )
        if np.abs( d - np.round( d ) ).max() < 2e-3:
            P = np.abs( R )
            return R @ U @ R.T, P @ E @ P.T
    raise SystemExit( f'no operation maps {el} at {pos} to {sites[el]}' )

@functools.cache
def serebrennikova():
    # {element: [(T, Ueq, Ueq_err, U, U_err)]}, U at the positions of the
    # data file.
    out = {}
    for r in read_csv( 'serebrennikova2026_uij.csv' ):
        v = [ value( r[k] ) for k in ( 'U11', 'U22', 'U33', 'U12', 'U13',
                                       'U23' ) ]
        pos = [ value( r[k] )[0] for k in 'xyz' ]
        U, E = to_site( r['site'], pos, tensor( [ x for x, _ in v ] ),
                        tensor( [ e for _, e in v ] ) )
        ueq = np.trace( U ) / 3
        uerr = np.sqrt( ( np.diag( E )**2 ).sum() ) / 3
        out.setdefault( r['site'], [] ).append(
            ( float( r['T_K'] ), float( ueq ), float( uerr ), U, E ) )
    return out

def measured_ueq_at( t ):
    # Ueq of each element at temperature t, interpolated linearly.
    return { el : float( np.interp( t, [ x[0] for x in v ],
                                    [ x[1] for x in v ] ) )
             for el, v in serebrennikova().items() }

def fischer():
    r = read_csv( 'fischer1982_table1.csv' )[0]
    return 293.0, float( r['B_Bi_AA2'] ), float( r['B_Bi_err_AA2'] )

def popov():
    # Smoothed Cp (J/(K mol Bi4Ge3O12)) of Popov et al. 2010 in the measured
    # range (56 to 300 K).
    rows = [ ( float( r['T_K'] ), float( r['cp_J_per_K_mol'] ) )
             for r in read_csv( 'popov2010_table.csv' ) ]
    rows = [ r for r in rows if r[0] >= 56 ]
    return ( np.array( [ r[0] for r in rows ] ),
             np.array( [ r[1] for r in rows ] ) )

MOLAR_MASS = 1245.80 # g per mol of Bi4Ge3O12

def junod( T = None ):
    # Cp (J/(K mol Bi4Ge3O12)) of the cubic fit of Junod and Roulet 1984
    # (Eq. 1, J/(kg K), valid from 100 to 360 K), at T (default: 100 to 360 K
    # in steps of 20 K).
    if T is None:
        T = np.arange( 100.0, 361.0, 20.0 )
    a = [ float( r['value'] ) for r in read_csv( 'junod1984_eq1.csv' )
          if r['quantity'] in ( 'a0', 'a1', 'a2', 'a3' ) ]
    T = np.asarray( T, dtype = float )
    return T, sum( c * T**n for n, c in enumerate( a ) ) * MOLAR_MASS / 1e3

def junod_over_popov():
    # Cp of Junod and Roulet 1984 over that of Popov et al. 2010 - 1, from
    # 100 to 300 K in steps of 10 K.
    T, cp = popov()
    Tj, cj = junod( np.arange( 100.0, 301.0, 10.0 ) )
    return cj / np.interp( Tj, T, cp ) - 1

def run_text( T ):
    # Temperatures of rows of Popov et al. 2010 (steps of 10 K) as text, runs
    # joined: e.g. "80 to 90 and 110 to 150".
    runs = []
    for t in T:
        if runs and t - runs[-1][-1] < 10.5:
            runs[-1].append( t )
        else:
            runs.append( [ t ] )
    parts = [ f'{r[0]:g}' if len( r ) == 1 else f'{r[0]:g} to {r[-1]:g}'
              for r in runs ]
    return ( ', '.join( parts[:-1] ) + ' and ' + parts[-1]
             if len( parts ) > 1 else parts[0] )

def warp_artefact( s ):
    # The linear taper of phonons.warp (as in the proposed file): the energy
    # onto which 10 meV is mapped (eV), and the factor by which the density
    # just below e2 is raised (1/f'(E) at e2).
    from produce import e1, e2
    f10 = float( phonons.warp( 0.010, s, e1, e2 ) )
    return f10, 1.0 / ( 1.0 - ( s - 1.0 ) * e2 / ( e2 - e1 ) )

def denisov():
    # Cp and Cv (J/(K mol Bi4Ge3O12)) of the table of Denisov et al. 2010,
    # 400 to 1000 K (the row at 298.15 K, below the range measured, left
    # out).
    rows = [ r for r in read_csv( 'denisov2010_table1.csv' )
             if r['Cv (J/(mol K))'] != '-' ]
    return tuple( np.array( [ float( r[k] ) for r in rows ] ) for k in (
        'T (K)', 'Cp (J/(mol K))', 'Cv (J/(mol K))' ) )

def cv_per_formula( f, T ):
    return natoms * compare.cv_file( f, T )

def entropy_per_formula( f, T ):
    return natoms * compare.entropy_file( f, T )

def cp_minus_cv( T, bulk = 57.0 ):
    # T V beta^2 K_T (J/(K mol)), with the linear expansion coefficient of
    # Serebrennikova et al. 2026 (fit from 100 to 500 K) and K_T in GPa.
    T = np.asarray( T, dtype = float )
    alpha = -4.369e-11 * T**2 + 3.067e-8 * T + 1.121e-6
    return T * MOL_VOLUME * ( 3 * alpha )**2 * bulk * 1e9

@functools.cache
def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def max_axis_angle( el, tmin = 220.0 ):
    # Largest angle (degrees) between the principal axes of the measured uij
    # of a site and of phonopy at the same temperature, from tmin.
    ph = phonopy_results()['uij_vs_temperature']
    out = 0.0
    for t, _, _, U, _ in serebrennikova()[el]:
        if t < tmin:
            continue
        _, vm = np.linalg.eigh( U )
        _, vp = np.linalg.eigh( tensor( ph[el][ph['temperatures'].index(
            t )] ) )
        out = max( out, *( np.degrees( np.arccos( min( 1.0, abs(
            vm[:, k] @ vp[:, k] ) ) ) ) for k in range( 3 ) ) )
    return out

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                 ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    curves = [ ( 'data file, COD 1536787 (Radaev et al. 1990, a=10.524)', m,
                 '-' ),
               ( 'COD 1007142 (Durif and Averbuch-Pouchot 1982, a=10.497)',
                 cif( 'cod_1007142.cif' ), ':' ),
               ( 'mp-23560 (DFT)', cif( 'mp-23560.cif' ), '--' ),
               ( 'COD 2017362 (Grzechnik 2009, 7.3 GPa, a=10.168)',
                 cif( 'cod_2017362.cif' ), '-.' ) ]
    wl = np.linspace( 0.5, 12.0, 4601 )
    ref = m.scatter.xsect( wl = wl )
    sel = ref > 0.05 * ref.max()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, x, ls in curves:
        xs = x.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        d = 100 * np.mean( np.abs( xs[sel] / ref[sel] - 1 ) )
        print( f'{lbl}: Bragg cross section at 293.15 K differs from the data'
               f' file by {d:.2f}% on average' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Bi4Ge3O12 at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    vf = vdos_files()
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _
                                                         in vf ] ),
                                   strict = True ):
            E, g = compare.full_vdos( f, el )
            ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[2].set_xlabel( 'Energy [meV]' )
    axs[2].set_xlim( 0, 105 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    # msd of Bi, Ge and O against the Ueq of Serebrennikova et al. 2026 and B
    # of Bi of Fischer and Waldner 1982.
    T = np.linspace( 5, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    sty = compare.styles( [ lb for lb, _ in vf ] )
    meas = serebrennikova()
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        for ( lbl, _ ), m, st in zip( vf, msd, sty, strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if k == 0 else None,
                     **st )
        v = meas[el]
        ax.errorbar( [ x[0] for x in v ], [ x[1] for x in v ],
                     [ x[2] for x in v ], fmt = 'o', ms = 3, color = 'k',
                     label = compare.measured(
                         'Ueq, X-ray, Serebrennikova et al. 2026' )
                     if k == 0 else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
        ax.set_ylim( 0, None )
    tf, bf, ef = fischer()
    s = 8 * np.pi**2
    axs[0].errorbar( [ tf ], [ bf / s ], ef / s, fmt = 's', ms = 3,
                     color = 'k', mfc = 'none', label = compare.measured(
                         'B/(8 pi^2), neutrons, Fischer and Waldner 1982' ) )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_uij( plt ):
    # Shapes of the uij: the principal values of O over its Ueq, and U11/U22
    # of Ge (along and across its -4 axis), measured and from phonopy.
    ph = phonopy_results()['uij_vs_temperature']
    Tp = ph['temperatures']
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.4 ),
                             layout = 'constrained' )
    ep = np.array( [ np.linalg.eigvalsh( tensor( u ) ) / ( np.trace( tensor(
        u ) ) / 3 ) for u in ph['O'] ] )
    em = np.array( [ np.linalg.eigvalsh( U ) / ( np.trace( U ) / 3 )
                     for _, _, _, U, _ in serebrennikova()['O'] ] )
    Tm = [ x[0] for x in serebrennikova()['O'] ]
    for k in range( 3 ):
        axs[0].plot( Tp, ep[:, k], color = 'C3', lw = 1.6,
                     label = compare.proposed( 'phonondb mp-23560' )
                     if k == 0 else None )
        axs[0].plot( Tm, em[:, k], 'ko', ms = 3, label = compare.measured(
            'X-ray, Serebrennikova et al. 2026' ) if k == 0 else None )
    axs[0].set_title( 'O: principal values / Ueq', loc = 'left' )
    axs[0].set_ylim( 0, None )
    rp = [ u[0] / u[1] for u in ph['Ge'] ]
    rm, re = [], []
    for _, _, _, U, E in serebrennikova()['Ge']:
        r = U[0, 0] / U[1, 1]
        rm.append( r )
        re.append( r * np.hypot( E[0, 0] / U[0, 0], E[1, 1] / U[1, 1] ) )
    axs[1].plot( Tp, rp, color = 'C3', lw = 1.6 )
    axs[1].errorbar( Tm, rm, re, fmt = 'o', ms = 3, color = 'k' )
    axs[1].set_title( 'Ge: U11/U22 (along/across -4)', loc = 'left' )
    axs[1].set_ylim( 0, 1.4 )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 100, 500 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 7 )
    plots.save( fig, 'uij.svg' )

def plot_cp( plt ):
    # Harmonic Cv of the data files against Cp of Popov et al. 2010, per mol
    # of Bi4Ge3O12.
    T, cp = popov()
    Tc = np.linspace( 5, 320, 300 )
    vf = vdos_files()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _ in vf ] ),
                               strict = True ):
        axs[0].plot( Tc, cv_per_formula( f, Tc ), label = f'Cv, {lbl}', **st )
        axs[1].plot( T, cv_per_formula( f, T ) / cp - 1, marker = 'o',
                     ms = 3, label = lbl, **st )
    axs[0].plot( T, cp, 'ko', ms = 3, label = compare.measured(
        'Cp, Popov et al. 2010' ) )
    Tj, cj = junod()
    axs[0].plot( Tj, cj, 'ks', ms = 3, mfc = 'none', label = compare.measured(
        'Cp, Junod and Roulet 1984 (fit)' ) )
    for ( _, f ), st in zip( vf, compare.styles( [ lb for lb, _ in vf ] ),
                               strict = True ):
        axs[1].plot( Tj, cv_per_formula( f, Tj ) / cj - 1, marker = 's',
                     mfc = 'none', ms = 3, **{ **st, 'lw' : 0.5 } )
    axs[1].fill_between( T, -0.01, 0.01, color = '0.85', lw = 0,
                         label = 'stated uncertainty of Cp (1%)' )
    axs[1].plot( T, -cp_minus_cv( T ) / cp, 'k:', lw = 1,
                 label = '-(Cp - Cv)/Cp, from expansion and elastic constants' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol Bi4Ge3O12)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 370 )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].legend( frameon = False, fontsize = 7, title = (
        'circles: Popov et al. 2010, squares: Junod and Roulet 1984' ),
                   title_fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_xs( plt ):
    # Total cross sections of the data file and the proposed one, at 293.15
    # and 77 K, and their ratio.
    wl = np.linspace( 0.3, 12.0, 2341 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        xs = []
        for ( lbl, f ), ls in zip( files()[:2], ( '-', '--' ),
                                   strict = True ):
            m = NC.load( f'{f};temp={t}' )
            xs.append( compare.total_xs( m, wl ) )
            axs[0].plot( wl, xs[-1], ls, color = f'C{i}', lw = 1,
                         label = f'{lbl}, {t}' )
        el = [ NC.load( f'{f};temp={t};comp=coh_elas' ).scatter.xsect(
            wl = [ 1.0, 2.0 ] ) for _, f in files()[:2] ]
        print( f'{t}: proposed/data file - 1 of the coherent elastic cross'
               f' section at 1 and 2 Aa: {el[1][0] / el[0][0] - 1:+.4f},'
               f' {el[1][1] / el[0][1] - 1:+.4f}' )
        r = xs[1] / xs[0] - 1
        axs[1].plot( wl, r, color = f'C{i}', lw = 1, label = t )
        sel = wl < 6.0
        print( f'{t}: proposed/data file - 1 of the total cross section:'
               f' {r[sel].min():+.4f} to {r[sel].max():+.4f} below 6 Aa,'
               f' {r[-1]:+.4f} at {wl[-1]:g} Aa' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'proposed / data file - 1' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def plot_xs_single_crystal( plt ):
    # Total cross sections without Bragg scattering (as seen in transmission
    # through a single crystal away from reflections) of the three files at
    # 293.15 and 77 K: they differ most, through the Debye-Waller factor.
    wl = np.linspace( 0.3, 8.0, 1541 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    labels = [ lb for lb, _ in vdos_files() ]
    for ax, t in zip( axs, ( '293.15K', '77K' ), strict = True ):
        xs = []
        for ( lbl, f ), st in zip( vdos_files(), compare.styles( labels ),
                                   strict = True ):
            m = NC.load( f'{f};temp={t};bragg=0' )
            xs.append( compare.total_xs( m, wl ) )
            ax.plot( wl, xs[-1], **st, label = lbl )
        for w in ( 1.0, 2.0 ):
            i = int( np.argmin( np.abs( wl - w ) ) )
            print( f'{t}, bragg=0, {w:g} Aa: ' + ', '.join(
                f'{lbl} {x[i]:.3f}' for ( lbl, _ ), x in zip(
                    files(), xs, strict = True ) ) + ' barn/atom' )
        ax.set_title( t, loc = 'left' )
        ax.set_ylabel( 'Total, without Bragg [barn/atom]' )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_single_crystal.svg' )

def debye_elastic( c11, c12, c44, rho ):
    # Debye temperature (K) of the acoustic modes of a cubic crystal with
    # elastic constants (GPa) and density rho (g/cm3), from the sound
    # velocities in 4000 directions, and the atom density of Bi4Ge3O12.
    v = compare.christoffel( compare.elastic_cubic( 1e9 * c11, 1e9 * c12,
                                                    1e9 * c44 ),
                             1e3 * rho, compare.random_directions( 4000 ) )
    nat = natoms * rho * 1e6 * 6.02214076e23 / MOLAR_MASS # atoms per m^3
    return compare.debye_from_sound( v, nat )

def debye_extension( f ):
    # Debye temperature of the E^2 extension of the curves below their grid
    # start: g = 3 E^2/E_D^3 for the VDOS of all atoms (fractions as weights).
    info = NC.createInfo( str( f ) )
    coef = 0.0
    for d in info.dyninfos:
        E, g = compare.full_vdos( f, d.atomData.displayLabel() )
        coef += d.fraction * g[25] / E[25]**2
    return ( 3 / coef )**( 1 / 3 ) / compare.KB

def scaled_cv( f, T, s ):
    # Cv per mol of Bi4Ge3O12 of a data file with all phonon energies scaled
    # by s.
    info = NC.createInfo( str( f ) )
    out = np.zeros( len( T ) )
    for d in info.dyninfos:
        E, g = compare.full_vdos( f, d.atomData.displayLabel() )
        out += natoms * d.fraction * np.array( [ compare.cv( s * E, g / s, t )
                                                 for t in T ] )
    return out

def debye_temperatures():
    # Debye temperatures (K) of the acoustic modes from the measured elastic
    # constants (Schweppe 1969, c12 and c44 swapped) and from the sound
    # velocities of phonondb (at its cell and density).
    sv = phonopy_results()['sound_velocities']
    rho = density_measured() * ( 10.5187 / sv['a_phonondb'] )**3
    v100, v110 = sv['100']['velocity_m_per_s'], sv['110']['velocity_m_per_s']
    c11 = rho * v100[2]**2 / 1e6
    c44 = rho * v100[0]**2 / 1e6
    c12 = c11 - 2 * rho * v110[0]**2 / 1e6
    return { 'measured' : round( debye_elastic(
        *elastic['c12, c44 swapped'], density_measured() ) ),
             'phonondb' : round( debye_elastic( c11, c12, c44, rho ) ) }

def slope_ratios( f, tmin = 220.0 ):
    # Rise of the msd of each element from tmin to 480 K (slope of a
    # straight line fitted at the temperatures of the refinements of
    # Serebrennikova et al. 2026) over the measured rise.
    out = {}
    for el, rows in serebrennikova().items():
        v = [ x for x in rows if x[0] >= tmin ]
        tm = np.array( [ x[0] for x in v ] )
        um = np.array( [ x[1] for x in v ] )
        uc = np.array( [ msd_at( f, t )[el] for t in tm ] )
        out[el] = float( np.polyfit( tm, uc, 1 )[0]
                         / np.polyfit( tm, um, 1 )[0] )
    return out

def summary():
    ph = phonopy_results()
    T, cp = popov()
    rho = NC.createInfo( str( files()[0][1] ) ).density
    meas = serebrennikova()
    print( f'density of the data file {rho:.4f} g/cm3' )
    for lbl, f in files():
        msd = msd_at( f, 293 )
        ueq = measured_ueq_at( 293 )
        print( f'{lbl}: msd at 293K [Aa^2]: ' + ', '.join(
            f'{k} {v:.5f} ({100 * ( v / ueq[k] - 1 ):+.0f}% of Ueq)'
            for k, v in msd.items() ) )
        for el in elements:
            E, g = compare.full_vdos( f, el )
            info = NC.createInfo( str( f ) )
            di = next( d for d in info.dyninfos
                       if d.atomData.displayLabel() == el )
            e0 = di.vdosOrigEgrid()[0]
            lo = np.less( E, e0 )
            m2 = ( np.trapezoid( g[lo][1:] / E[lo][1:]**2, E[lo][1:] )
                   / np.trapezoid( g[1:] / E[1:]**2, E[1:] ) )
            print( f'  {el}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   f' meV, grid {1e3 * e0:.2f} to {1e3 * E[-1]:.2f} meV, part'
                   f' of the 1/E^2 moment below the grid start {m2:.3f}' )
        cv = cv_per_formula( f, T )
        print( '  Cv/Cp-1 at ' + ', '.join(
            f'{t:g}K {100 * ( c / p - 1 ):+.1f}%' for t, c, p in zip(
                T, cv, cp, strict = True ) if t in ( 60, 80, 100, 150, 200,
                                                     250, 300 ) ) )
        dS = entropy_per_formula( f, [ 300.0 ] )[0] - entropy_per_formula(
            f, [ 60.0 ] )[0]
        Tf = np.linspace( 60, 300, 241 )
        dSm = np.trapezoid( np.interp( Tf, T, cp ) / Tf, Tf )
        print( f'  S(300K)-S(60K): harmonic {dS:.1f}, from the measured Cp'
               f' {dSm:.1f} J/(K mol) ({100 * ( dS / dSm - 1 ):+.1f}%)' )
        print( f'  Debye temperature of the E^2 extension:'
               f' {debye_extension( f ):.0f} K' )
        # Rise of the msd from 220 to 480 K against the measured rise.
        for el in elements:
            v = [ x for x in meas[el] if x[0] >= 220 ]
            tm = np.array( [ x[0] for x in v ] )
            um = np.array( [ x[1] for x in v ] )
            uc = np.array( [ msd_at( f, t )[el] for t in tm ] )
            pm, pc = np.polyfit( tm, um, 1 ), np.polyfit( tm, uc, 1 )
            print( f'  {el}: slope of the msd from 220 to 480 K'
                   f' {pc[0]:.3e}, measured {pm[0]:.3e} Aa^2/K (ratio'
                   f' {pc[0] / pm[0]:.2f}), intercept {pc[1]:+.5f},'
                   f' measured {pm[1]:+.5f} Aa^2' )
    c = ph['msd_meshes']
    print( 'phonopy msd at 293K (extrapolated): ' + ', '.join(
        f'{el} {c[f"{el}_extrapolated"]:.5f}' for el in elements ) )
    print( f'phonopy: {ph["n_imaginary"]} imaginary modes, mesh {ph["mesh"]},'
           f' dos mesh {ph["dos_mesh"]}' )
    print( 'O principal axes, measured against phonopy: largest angle'
           f' {max_axis_angle( "O", 100 ):.0f} deg from 140 K,'
           f' {max_axis_angle( "O" ):.0f} deg from 220 K' )
    for el in ( 'O', 'Ge', 'Bi' ):
        for t, ueq, ue, U, _ in meas[el]:
            if t in ( 140.0, 300.0, 480.0 ):
                e = np.linalg.eigvalsh( U )
                print( f'  {el} {t:g} K measured: Ueq {ueq:.5f}({ue:.5f}),'
                       f' principal values {np.round( e, 4 )}, anisotropy'
                       f' {matutils.anisotropy( e ):.3f}' )
        k = ph['uij_vs_temperature']['temperatures'].index( 293 )
        e = np.linalg.eigvalsh( tensor( ph['uij_vs_temperature'][el][k] ) )
        print( f'  {el} 293 K phonopy: principal values {np.round( e, 4 )},'
               f' anisotropy {matutils.anisotropy( e ):.3f}' )
    sv = ph['sound_velocities']
    apdb = sv['a_phonondb']
    rho_pdb = rho * ( 10.524 / apdb )**3
    v100, v110 = sv['100']['velocity_m_per_s'], sv['110']['velocity_m_per_s']
    c11 = rho_pdb * 1e3 * v100[2]**2 / 1e9
    c44 = rho_pdb * 1e3 * v100[0]**2 / 1e9
    cp_ = rho_pdb * 1e3 * v110[0]**2 / 1e9
    c12 = c11 - 2 * cp_
    print( f'phonondb from acoustic slopes (density {rho_pdb:.3f}): c11'
           f' {c11:.1f}, c12 {c12:.1f}, c44 {c44:.1f} GPa, bulk modulus'
           f' {( c11 + 2 * c12 ) / 3:.1f} GPa, Debye temperature'
           f' {debye_elastic( c11, c12, c44, rho_pdb ):.0f} K; velocities'
           ' [m/s] ' + ', '.join( f'[{d}] ' + '/'.join(
               f'{x:.0f}' for x in sv[d]['velocity_m_per_s'] )
                                  for d in ( '100', '110', '111' ) ) )
    rm = density_measured()
    sets = [ ( f'Schweppe 1969 {k}', c, rm ) for k, c in elastic.items() ]
    sets.append( ( 'Materials Project (PBE)', mp_elastic(),
                   rm * ( 10.5187 / 10.507 )**3 ) )
    sets.append( ( 'phonondb slopes', ( c11, c12, c44 ), rho_pdb ) )
    for lbl, ( a11, a12, a44 ), r in sets:
        v = { d : christoffel( a11, a12, a44, r, d ) for d in (
            ( 1, 0, 0 ), ( 1, 1, 0 ), ( 1, 1, 1 ) ) }
        print( f'{lbl}: c11 {a11:.1f}, c12 {a12:.1f}, c44 {a44:.1f} GPa, bulk'
               f' modulus {( a11 + 2 * a12 ) / 3:.1f} GPa, density {r:.3f},'
               ' velocities [m/s] ' + ', '.join(
                   f'{d} ' + '/'.join( f'{x:.0f}' for x in x3 )
                   for d, x3 in v.items() ) + ', Debye temperature'
               f' {debye_elastic( a11, a12, a44, r ):.0f} K' )
    print( f'measured density (a=10.5187) {rm:.4f} g/cm3' )
    print( 'Cp-Cv (T V beta^2 K_T, K_T 57 to 68 GPa) at 100, 200, 300 K: '
           + ', '.join( f'{lo:.2f}-{hi:.2f}' for lo, hi in zip(
               cp_minus_cv( [ 100, 200, 300 ], 57 ),
               cp_minus_cv( [ 100, 200, 300 ], 68 ), strict = True ) )
           + ' J/(K mol)' )
    print( 'Denisov et al. 2010 (fit of DSC from 400 to 1100 K) at 298.15 K:'
           f' {408.79 + 86.20e-3 * 298.15 - 26.77e5 / 298.15**2:.1f}'
           ' J/(K mol)' )
    Tj, cj = junod( [ 100.0, 150.0, 200.0, 250.0, 300.0 ] )
    print( 'Junod and Roulet 1984 (fit) over Popov et al. 2010: ' + ', '.join(
        f'{t:g}K {100 * ( c / cp[list( T ).index( t )] - 1 ):+.1f}%'
        for t, c in zip( Tj, cj, strict = True ) ) )
    Tj, cj = junod( np.arange( 100.0, 361.0, 10.0 ) )
    dj = cp_minus_cv( Tj, 62.5 )
    Td, cpd, cvd = denisov()
    for lbl, f in files():
        r = ( cv_per_formula( f, Tj ) + dj ) / cj - 1
        print( f'{lbl}: (Cv + Cp-Cv)/Cp - 1 against Junod and Roulet 1984: '
               + ', '.join( f'{t:g}K {100 * x:+.1f}%' for t, x in zip(
                   Tj, r, strict = True ) if t in ( 100, 120, 150, 200, 250,
                                                    300, 360 ) )
               + f', 100 to 250 K {signed_range( r[Tj <= 250] )}' )
        Tf = np.linspace( 100, 300, 201 )
        dSj = np.trapezoid( junod( Tf )[1] / Tf, Tf )
        dSp = np.trapezoid( np.interp( Tf, T, cp ) / Tf, Tf )
        dS = ( entropy_per_formula( f, [ 300.0 ] )[0]
               - entropy_per_formula( f, [ 100.0 ] )[0] )
        print( f'  S(300K)-S(100K): harmonic {dS:.1f}, Junod and Roulet'
               f' {dSj:.1f}, Popov et al. {dSp:.1f} J/(K mol)' )
        cvh = cv_per_formula( f, Td )
        print( '  Cv against Denisov et al. 2010, Cp: ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip(
                Td, cvh / cpd - 1, strict = True ) ) + '; their Cv: '
               + ', '.join( f'{t:g}K {100 * x:+.1f}%' for t, x in zip(
                   Td, cvh / cvd - 1, strict = True ) ) )
        # Rise of the total cross section without Bragg scattering at the
        # wavelength and temperatures of the transmission measurement of
        # Parshin et al. 2023 (1.67 Aa, 7.3 to 260 K).
        xs = [ float( compare.total_xs( NC.load(
            f'{f};temp={t}K;bragg=0' ), np.array( [ 1.67 ] ) )[0] )
               for t in ( 7.3, 260.0 ) ]
        print( f'  total without Bragg scattering at 1.67 Aa: {xs[0]:.3f}'
               f' (7.3 K), {xs[1]:.3f} (260 K), rise {xs[1] - xs[0]:.3f}'
               f' barn/atom ({natoms * ( xs[1] - xs[0] ):.1f} per Bi4Ge3O12)' )
    # Rows where the harmonic Cv exceeds the Cp of Popov et al. 2010 by more
    # than its stated 1%, also with Cp - Cv added (K_T 62.5 GPa).
    for lbl, f in files():
        cv = cv_per_formula( f, T )
        r = cv / cp - 1
        r2 = ( cv + cp_minus_cv( T, 62.5 ) ) / cp - 1
        print( f'{lbl}: Cv/Cp - 1 above 1% at {run_text( T[r > 0.01] )} K'
               f' (largest {100 * r.max():+.2f}% at {T[np.argmax( r )]:g} K,'
               f' {100 * r2.max():+.2f}% with Cp - Cv)' )
    variants()
    warp_numbers()
    # A check, not proposed: phonondb with all energies scaled.
    fp = files()[2][1]
    sel = T <= 150
    for s in ( 1.02, 1.04, 1.06 ):
        r = scaled_cv( fp, T, s ) / cp - 1
        print( f'phonondb energies x{s}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if t in ( 60, 100, 150, 200, 300 ) )
               + f', rms to 150 K {100 * np.sqrt( np.mean( r[sel]**2 ) ):.1f}%'
               )
    tf, bf, ef = fischer()
    s = 8 * np.pi**2
    print( f'Fischer and Waldner B(Bi) {bf}({ef}) Aa^2 = msd'
           f' {bf / s:.5f}({ef / s:.5f}); ' + ', '.join(
               f'{lbl}: {msd_at( f, tf )["Bi"]:.5f}' for lbl, f in files() ) )
    print( f'Debye temperatures of the acoustic modes: {debye_temperatures()}' )
    for lbl, f in files():
        print( f'{lbl}: rise of the msd from 220 to 480 K over the measured: '
               + ', '.join( f'{k} {v:.3f}' for k, v in slope_ratios(
                   f ).items() ) + '; from 140 K: ' + ', '.join(
                       f'{k} {v:.3f}' for k, v in slope_ratios(
                           f, 140.0 ).items() ) )
    err, n = compare.check_uij( files()[1][1], [
        ( el, sites[el], u ) for el, u in (
            ( 'Ge', uij( 'Ge' ) ), ( 'O', uij( 'O' ) ),
            ( 'Bi', [ 1, 1, 1, 0, 0, 0 ] ) ) ], hall_number )
    print( f'check_uij of the proposed file: largest deviation {err:.1e}'
           f' ({n} hkl)' )

def variants():
    # Variants of the warp of the phonondb curves: Cv/Cp - 1 at 60 K (Popov et
    # al. 2010) and the rise of the msd from 220 to 480 K over the measured
    # one. phonons.warp( E, s, lo, hi ) with lo = 1 eV scales all energies.
    from produce import composer, scale
    T, cp = popov()
    s = scale()
    f = matutils.subdir( 'output' ) / 'tmp_variant.ncmat'
    for lbl, sv, lo, hi in (
            ( 'none (phonondb)', 1.0, 0.005, 0.020 ),
            ( f'{s} below 5 meV, to 1 at 10 meV', s, 0.005, 0.010 ),
            ( f'{s} below 6 meV, to 1 at 12 meV', s, 0.006, 0.012 ),
            ( f'{s} below 5 meV, to 1 at 20 meV (proposed)', s, 0.005, 0.020 ),
            ( f'{s} below 8 meV, to 1 at 20 meV', s, 0.008, 0.020 ),
            ( 'all energies x1.04', 1.04, 1.0, 2.0 ) ):
        f.write_text( composer( '', sv, lo, hi ).create_ncmat() )
        r = cv_per_formula( f, [ 60.0 ] )[0] / cp[list( T ).index( 60.0 )] - 1
        sl = slope_ratios( f )
        print( f'variant {lbl}: Cv/Cp - 1 at 60 K {100 * r:+.1f}%, rise of the'
               ' msd over the measured ' + ', '.join(
                   f'{el} {sl[el]:.2f}' for el in elements ) )
    f.unlink()

def warp_numbers():
    # The sound velocities of phonondb with the scaling of the proposed file
    # against those of the measured elastic constants, and the distortion of
    # the curves by the linear taper of phonons.warp.
    from produce import e1, e2, scale
    s = scale()
    sv = phonopy_results()['sound_velocities']
    rho = density_measured()
    for d, n in ( ( '100', ( 1, 0, 0 ) ), ( '110', ( 1, 1, 0 ) ),
                  ( '111', ( 1, 1, 1 ) ) ):
        vp = s * np.array( sv[d]['velocity_m_per_s'] )
        vm = christoffel( *elastic['c12, c44 swapped'], rho, n )
        print( f'[{d}] scaled phonondb against measured: ' + ', '.join(
            f'{a:.0f}/{b:.0f} ({100 * ( a / b - 1 ):+.0f}%)' for a, b in zip(
                vp, vm, strict = True ) ) + ' m/s (TA, TA, LA)' )
    f10, jump = warp_artefact( s )
    dp = 1 + ( s - 1 ) * ( e2 - 2 * e1 ) / ( e2 - e1 )
    print( f'warp: 10 to 20 meV mapped onto {1e3 * f10:.2f} to 20 meV, slope'
           f' just below 20 meV {1 / jump:.3f} (density x{jump:.2f}), above'
           f' 5 meV {dp:.3f} against {s} below (density step'
           f' x{s / dp:.3f})' )
    fp, fa = files()[1][1], files()[2][1]
    E = np.array( [ 0.017, 0.018, 0.019, 0.0195 ] )
    for el in ( 'Bi', 'Ge' ):
        g = [ np.interp( E, *compare.full_vdos( f, el ) ) for f in ( fp, fa ) ]
        print( f'{el}: proposed/phonondb VDOS at ' + ', '.join(
            f'{1e3 * e:g}' for e in E ) + ' meV: ' + ', '.join(
                f'{a / b:.2f}' for a, b in zip( *g, strict = True ) ) )

def christoffel( c11, c12, c44, rho, n ):
    # Sound velocities (m/s, ascending) along the direction n of a cubic
    # crystal with elastic constants (GPa) and density rho (g/cm3).
    return compare.christoffel( compare.elastic_cubic( 1e9 * c11, 1e9 * c12,
                                                       1e9 * c44 ),
                                1e3 * rho, np.asarray( n, dtype = float )
                                / np.linalg.norm( n ) )

def density_measured():
    # g/cm3, for a = 10.5187 Aa (NBS Monograph 25, section 20, 1984).
    return 4 * MOLAR_MASS / ( 6.02214076e23 * 10.5187**3 * 1e-24 )

def mp_elastic():
    t = json.loads( ( matutils.subdir( 'input' ) / 'mp-23560_elasticity.json'
                      ).read_text() )['elastic_tensor_GPa']
    return t[0][0], t[0][1], t[3][3]

def plot_dispersion( plt ):
    # The lowest branches of phonondb along [100], [110] and [111] (Gamma to
    # H, N and P), as calculated and with the energies warped as in the
    # proposed file, against lines of the sound velocities from the elastic
    # constants of Schweppe 1969 (c12 and c44 swapped, see elastic) and of
    # the Materials Project.
    lb = phonopy_results()['low_branches']
    apdb = phonopy_results()['sound_velocities']['a_phonondb']
    h = 4.135667696e-15 * 1e3 # meV s
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ), sharey = True,
                             layout = 'constrained' )
    rho = density_measured()
    lines = [ ( compare.measured( 'Schweppe 1969, c12 and c44 swapped' ),
                elastic['c12, c44 swapped'], rho, 'k-' ),
              ( compare.measured( 'Schweppe 1969, as printed by Popov et al.'
                                  ' 2010' ), elastic['as printed'], rho,
                'k:' ),
              ( 'Materials Project mp-23560 (PBE)', mp_elastic(),
                rho * ( 10.5187 / 10.507 )**3, 'C2--' ) ]
    names = { '100' : 'Gamma-H [100]', '110' : 'Gamma-N [110]',
              '111' : 'Gamma-P [111]' }
    from produce import e1, e2, scale
    sc = scale()
    for k, ( ax, d ) in enumerate( zip( axs, ( '100', '110', '111' ),
                                        strict = True ) ):
        q = np.array( lb[d]['q_length'] )
        E = np.array( lb[d]['frequencies_THz'] ) * 4.135667696 # meV
        for b in range( E.shape[1] ):
            ax.plot( q, 1e3 * phonons.warp( 1e-3 * E[:, b], sc, e1, e2 ), 'o',
                     color = 'C3', ms = 1.6, label = compare.proposed(
                         f'phonondb mp-23560, x{sc} below 5 meV' )
                     if k == 0 and b == 0 else None )
            ax.plot( q, E[:, b], 'o', color = 'C0', ms = 0.9,
                     label = compare.candidate( 'phonondb mp-23560 (PBEsol)' )
                     if k == 0 and b == 0 else None )
        qq = np.linspace( 0, 0.25, 2 )
        for lbl, ( c11, c12, c44 ), r, ls in lines:
            for j, v in enumerate( christoffel( c11, c12, c44, r,
                                                lb[d]['q_end'] ) ):
                kq = qq * 2 * np.pi / ( apdb * 1e-10 ) # 1/m
                ax.plot( qq, h * v * kq / ( 2 * np.pi ), ls, lw = 0.9,
                         label = lbl if k == 0 and j == 0 else None )
        ax.set_title( names[d], loc = 'left', fontsize = 8 )
        ax.set_xlim( 0, q[-1] )
        ax.set_xlabel( 'q [2 pi/a]' )
    axs[0].set_ylim( 0, 9 )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def pct( x ):
    return f'{100 * x:.0f}%'

def signed_range( xs ):
    # e.g. "-0.1 to +1.2%" for fractions xs.
    return f'{100 * min( xs ):+.1f} to {100 * max( xs ):+.1f}%'

def validation():
    # The validation page, for the proposed file as the data file (files()
    # [1]), with the phonondb curves as calculated (files()[2]) as an extra
    # data file.
    _, fp, fa = ( f for _, f in files() )
    T, cp = popov()
    sel = T >= 60
    rp = cv_per_formula( fp, T[sel] ) / cp[sel] - 1
    ra = cv_per_formula( fa, T[sel] ) / cp[sel] - 1
    Ta = T[sel]
    dcp = cp_minus_cv( [ 300.0 ], 57.0 )[0] / cp[list( T ).index( 300.0 )]
    Tj, cj = junod( np.arange( 100.0, 301.0, 10.0 ) )
    rj = cv_per_formula( fp, Tj ) / cj - 1
    jp = junod_over_popov()
    ueq = measured_ueq_at( 293.0 )
    mp, ma = msd_at( fp, 293 ), msd_at( fa, 293 )
    sp, sa = slope_ratios( fp ), slope_ratios( fa )
    _, bf, ef = fischer()
    th = debye_temperatures()
    ang = max_axis_angle( 'O' )
    ang140 = max_axis_angle( 'O', 100.0 )
    o300 = next( x for x in serebrennikova()['O'] if x[0] == 300.0 )[3]
    eo = np.linalg.eigvalsh( o300 )
    ge = serebrennikova()['Ge']
    rge = [ x[3][0, 0] / x[3][1, 1] for x in ge ]
    uph = phonopy_results()['uij_vs_temperature']
    k = uph['temperatures'].index( 293 )
    eop = np.linalg.eigvalsh( tensor( uph['O'][k] ) )
    rgep = uph['Ge'][k][0] / uph['Ge'][k][1]
    msd_comment = lambda el: ( # noqa: E731
        'Ueq of single crystal X-ray refinements at ten temperatures from'
        ' 140 to 480K (Serebrennikova et al. 2026). At 293K the curve is'
        f' {pct( mp[el] / ueq[el] - 1 )} above them, and from 220 to 480K it'
        f' rises {pct( sp[el] - 1 )} faster. The phonondb curves as'
        f' calculated ({fn_phonondb}) are {pct( ma[el] / ueq[el] - 1 )} above'
        f' them at 293K, and rise {pct( sa[el] - 1 )} faster.' )
    q = lambda key, text: f'{key} = "{text}"' # noqa: E731
    cp_comment = (
        'Adiabatic calorimetry on a crushed single crystal from 56 to 300K,'
        ' smoothed values with a stated uncertainty of 1% (Popov et al.'
        ' 2010). A harmonic heat capacity (Cv) cannot exceed the measured'
        ' Cp, which also holds the effect of thermal expansion (about'
        f' {100 * dcp:.1f}% of Cp at 300K, from the expansion and the elastic'
        ' constants). The phonon energies of the curve below 20meV are scaled'
        ' up to match the measured elastic constants, and the end of this'
        ' taper (20meV) is fitted to these data from 60 to 100K, so the'
        ' agreement there is partly fitted. The curve is within'
        f' {signed_range( rp )} of the data from 60 to 300K, above them by'
        f' more than the stated 1% at {run_text( Ta[rp > 0.01] )}K. The'
        ' phonondb'
        f' curves as calculated ({fn_phonondb}) are up to'
        f' {100 * max( ra ):.1f}% above the data (at'
        f' {Ta[int( np.argmax( ra ) )]:g}K): their low energy phonons are too'
        ' soft. A second calorimetry, on a single crystal from 100 to 360K'
        ' (Junod and Roulet 1984, shown as values of their fit), is'
        f' {signed_range( jp )} above Popov et al. from 100 to 300K, beyond'
        ' the 1% stated by either: the curve is within'
        f' {signed_range( rj )} of it there. No heat capacity below 56K was'
        ' found.' )
    plots_text = [ '\n'.join( [
        '[[plot]]', 'kind = "heat_capacity"', 'title = "heat capacity"',
        'cfg = [""]', q( 'comment', cp_comment ), 'xmin = 5', 'xmax = 300',
        '', '[[plot.data]]', 'literature = "popov2010_bgo"',
        'divide_by = 19', 'gamma = [0, 0]', '', '[[plot.data]]',
        'literature = "junod1984_bgo"', 'divide_by = 19', 'gamma = [0, 0]',
        '' ] ) ]
    for el in elements:
        com = msd_comment( el )
        data = [ '[[plot.data]]',
                 f'literature = "serebrennikova2026_bgo_{el.lower()}"',
                 f'element = "{el}"', '' ]
        if el == 'Bi':
            mf = bf / 8 / np.pi**2
            com += ( ' The neutron powder refinement of Fischer and Waldner'
                     f' 1982 at room temperature gives {mf:.4f}'
                     f'({1e4 * ef / 8 / np.pi**2:.0f}) square angstrom,'
                     f' {pct( 1 - mf / ueq[el] )} below the X-ray value.' )
            data += [ '[[plot.data]]', 'literature = "fischer1982_bgo_bi"',
                      'element = "Bi"', '' ]
        plots_text.append( '\n'.join( [
            '[[plot]]', 'kind = "msd"', f'title = "displacements of {el}"',
            'cfg = [""]', q( 'comment', com ), 'xmin = 5', 'xmax = 600', '',
            *data ] ) )
    uo_comment = (
        'Single crystal X-ray refinements of Serebrennikova et al. 2026, at'
        ' the position of O in the data file. The curves have the shape'
        ' calculated by phonopy from the phonons of phonondb mp-23560 at'
        ' 293K, scaled to the mean squared displacement of the phonon'
        ' spectrum of O. Both have one large principal axis: at 300K the'
        f' measured principal values are {eo[0]:.4f}, {eo[1]:.4f} and'
        f' {eo[2]:.4f} square angstrom, the calculated ones at 293K'
        f' {eop[0]:.4f}, {eop[1]:.4f} and {eop[2]:.4f}. From 220 to 480K the'
        f' principal axes agree within {ang:.0f} degrees, at 140 and 180K'
        f' within {ang140:.0f} degrees.' )
    plots_text.append( '\n'.join( [
        '[[plot]]', 'kind = "uij"',
        'title = "anisotropic displacements of O"', 'cfg = [""]',
        q( 'comment', uo_comment ), 'xmin = 5', 'xmax = 600',
        'max_shown = 12', q( 'max_shown_reason', 'A curve and a measured'
                             ' series for each of the six components of'
                             ' the uij of O, a site of symmetry 1.' ),
        '', '[[plot.data]]', 'literature = "serebrennikova2026_bgo_uij_o"',
        '' ] ) )
    ug_comment = (
        'Single crystal X-ray refinements of Serebrennikova et al. 2026, at'
        ' the position of Ge in the data file, where U11 is along the -4'
        ' axis of the site, and U33 equals U22. Measured, U11/U22 is'
        f' {min( rge ):.2f} to {max( rge ):.2f} from 140 to 480K. The shape'
        ' of the curves, calculated by phonopy from the phonons of phonondb'
        f' mp-23560 at 293K, has {rgep:.2f}.' )
    plots_text.append( '\n'.join( [
        '[[plot]]', 'kind = "uij"',
        'title = "anisotropic displacements of Ge"', 'cfg = [""]',
        q( 'comment', ug_comment ), 'xmin = 5', 'xmax = 600', '',
        '[[plot.data]]', 'literature = "serebrennikova2026_bgo_uij_ge"',
        '' ] ) )
    plots_text.append( '\n'.join( [
        '[[plot]]', 'kind = "vdos"', 'title = "phonon spectra"',
        'cfg = [""]', q( 'no_data_reason', 'No measured phonon spectrum of'
                         ' Bi4Ge3O12 was found.' ), '' ] ) )
    ratios = [ ma[e] / ueq[e] - 1 for e in elements ]
    reason = (
        'The VDOS curves of phonondb mp-23560 as calculated, without the'
        ' scaling of the low energy phonons: their heat capacity is'
        f' {pct( ra[0] )} above the measured one at 60K, and their mean'
        f' squared displacements at 293K {pct( min( ratios ) )} to'
        f' {pct( max( ratios ) )} above the X-ray values, rising'
        f' {pct( min( sa.values() ) - 1 )} to {pct( max( sa.values() ) - 1 )}'
        ' faster from 220 to 480K. Its acoustic modes give a Debye'
        f' temperature of {th["phonondb"]}K, the measured elastic constants'
        f' {th["measured"]}K.' )
    head = '\n'.join( [
        f'# Validation of {fn} against the heat',
        '# capacity and the displacements of Bi, Ge and O measured by X-ray',
        '# diffraction on single crystals.', '', '[[datafile]]',
        f'file = "{fn_phonondb}"',
        'label = "phonondb mp-23560 (PBEsol), as calculated"',
        q( 'reason', reason ), 'extra = true', '', '' ] )
    return head + '\n'.join( plots_text )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

serebrennikova_ref = ref(
    [ 'P.S.Serebrennikova', 'V.N.Shlegel', 'S.A.Gromilov' ],
    'Investigation of the homogeneity of BGO single crystals, a promising'
    ' X-ray diffraction standard', 'CrystEngComm 28 (2026) 130-142', 2026,
    '10.1039/d5ce00563a' )

serebrennikova_origin = (
    ' from single crystal X-ray diffraction (Mo Ka, a crystal of about 50'
    ' microns cut from a large Czochralski-grown crystal, multi-scan'
    ' absorption correction, extinction refined) at ten temperatures from'
    ' 140 to 480 K in a nitrogen gas stream: values of the CIF files of the'
    ' supplementary data (CCDC 2388565 and 2428450 to 2428458), with their'
    ' standard uncertainties. No correction for thermal diffuse scattering'
    ' is mentioned.' )

def datalib():
    # Files for ncrystal-datalib, for the proposed file as final: the
    # validation plots, the measured data and the alternative data file.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    T, cp = popov()
    compare.export_literature(
        'popov2010_bgo', ref(
            [ 'P.A.Popov', 'N.V.Moiseev', 'V.N.Shlegel', 'N.V.Ivannikova' ],
            'Thermal conductivity, heat capacity, and thermodynamic functions'
            ' of the Bi4Ge3O12 single crystal', 'Physics of the Solid State 52'
            ' (2010) 1855-1858', 2010, '10.1134/S1063783410090118' ),
        'Heat capacity of a Bi4Ge3O12 single crystal grown by the'
        ' low-gradient Czochralski method, per mol of Bi4Ge3O12, from'
        ' adiabatic calorimetry with step heating on the crushed crystal'
        ' (56 to 300 K, stated uncertainty 1%): smoothed values of the table'
        ' of the publication (Russian original, Fizika Tverdogo Tela 52'
        ' (2010) 1729), 60 to 300 K. The row at 50 K, below the range'
        ' measured, is left out. The entropy printed in the same table is'
        ' not consistent with these values at 80 K and from 180 to 290 K'
        ' (the enthalpy is).',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist(),
                             'cp_err_J_per_K_mol' : [
                                 round( 0.01 * x, 2 ) for x in cp ] } ] )
    Tj, cj = junod()
    compare.export_literature(
        'junod1984_bgo', ref(
            [ 'A.Junod', 'C.Roulet' ], 'Heat capacity and thermal conductivity'
            ' of bismuth germanate (Bi4Ge3O12)', 'Journal of Crystal Growth 69'
            ' (1984) 138-140', 1984, '10.1016/0022-0248(84)90020-4' ),
        'Heat capacity of a Bi4Ge3O12 single crystal (Harshaw, 2.17 g,'
        ' aluminised against radiation losses), per mol of Bi4Ge3O12, from'
        ' adiabatic calorimetry with constant heating power, 100 to 360 K:'
        ' values of the cubic fit of the publication (Eq. 1, RMS deviation of'
        ' the points 0.3%, which are in a figure only) at steps of 20 K. The'
        ' uncertainty is the 1% of their value at room temperature (Table'
        ' 1). These values are 1.6 to 3.2% above those of Popov et al. 2010.',
        'heat_capacity', [ { 'temperatures_K' : Tj.tolist(),
                             'cp_J_per_K_mol' : [ round( float( x ), 1 )
                                                  for x in cj ],
                             'cp_err_J_per_K_mol' : [
                                 round( 0.01 * float( x ), 2 ) for x in cj ]
                             } ] )
    meas = serebrennikova()
    for el in elements:
        v = meas[el]
        compare.export_literature(
            f'serebrennikova2026_bgo_{el.lower()}', serebrennikova_ref,
            f'Mean squared displacement (Ueq) of {el} in Bi4Ge3O12,'
            + serebrennikova_origin,
            'msd', [ { 'temperatures_K' : [ x[0] for x in v ],
                       'msd_AA2' : [ round( x[1], 6 ) for x in v ],
                       'msd_err_AA2' : [ round( x[2], 6 ) for x in v ] } ] )
    comps = { 'O' : ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' ),
              'Ge' : ( 'U11', 'U22' ) }
    names = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )
    notes = {
        'O' : ' Each refinement has its own choice of representative'
              ' positions and origin: the uij are moved to the position of'
              ' O in the data file with the operations of the space group'
              ' (signed permutations of the axes).',
        'Ge' : ' Each refinement has its own choice of representative'
               ' positions and origin: the uij are moved to the position of'
               ' Ge in the data file (3/8,0,1/4, site symmetry -4 along x)'
               ' with the operations of the space group. U33 equals U22 and'
               ' the other components are 0 by symmetry, so only U11 and U22'
               ' are given.' }
    for el, cs in comps.items():
        v = meas[el]
        series = []
        for c in cs:
            i, j = [ ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ),
                     ( 1, 2 ) ][ names.index( c ) ]
            series.append( {
                'site' : el,
                'position' : [ float( x ) for x in sites[el] ],
                'component' : c,
                'temperatures_K' : [ x[0] for x in v ],
                'uij_AA2' : [ round( float( x[3][i, j] ), 6 ) + 0.0
                              for x in v ],
                'uij_err_AA2' : [ round( float( x[4][i, j] ), 6 )
                                  for x in v ] } )
        compare.export_literature(
            f'serebrennikova2026_bgo_uij_{el.lower()}', serebrennikova_ref,
            f'Anisotropic displacements of {el} in Bi4Ge3O12,'
            + serebrennikova_origin + notes[el], 'uij', series )
    tf, bf, ef = fischer()
    compare.export_literature(
        'fischer1982_bgo_bi', ref(
            [ 'P.Fischer', 'F.Waldner' ], 'Comparison of neutron diffraction'
            ' and EPR results on the cubic crystal structures of piezoelectric'
            ' Bi4Y3O12 (Y = Ge, Si)', 'Solid State Communications 44 (1982)'
            ' 657-661', 1982, '10.1016/0038-1098(82)90575-0' ),
        'Isotropic displacement parameter B of Bi in Bi4Ge3O12, from the'
        ' Rietveld refinement of neutron powder diffraction at room'
        ' temperature (taken as 293 K), Table 1 of the publication. Left out:'
        ' the common B of Ge and O, constrained to one value in the'
        ' refinement.',
        'debye_waller_b', [ { 'temperatures_K' : [ tf ], 'b_AA2' : [ bf ],
                              'b_err_AA2' : [ ef ] } ] )

def uij( lbl ):
    from produce import uij as u
    return u( lbl )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_uij( plt )
    plot_cp( plt )
    plot_xs( plt )
    plot_xs_single_crystal( plt )
    plot_dispersion( plt )
    summary()
    datalib()

if __name__ == '__main__':
    main()
