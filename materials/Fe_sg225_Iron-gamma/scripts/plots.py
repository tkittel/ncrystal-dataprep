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


# Plots for the README: Bragg cross sections of the structures compared at
# 1300K, the VDOS curves (digitised from Fig. 2 of Zarestky and Stassis 1987,
# in the file of NCrystal 4.4.6, and calculated from their force constants,
# proposed in output/), the dispersion of their model against the phonons
# they measured at 1428K, msd against the model of Sears and Shelley 1991,
# and heat capacity and entropy against NIST-JANAF in the range of the phase.
# Also the files for ncrystal-datalib (summary, the dispersion and the
# phonon spectrum).

import csv

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import bvk, compare, matutils, plots, review

el = 'Fe'
temp = 1300

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1, fcc
# Fe: nu_m (THz), T_m (K), f_-2, f_2 of their model of the Debye-Waller
# factor, fitted to the density of states of Zarestky and Stassis 1987.
sears = ( 7.43, 357, 3.453, 0.543 )
sears_mass = 55.847

# Zarestky and Stassis 1987: Debye temperature at 0K of the density of states
# of their model (text, p. 4502), and the elastic constants C11, C12, C44
# (GPa) of their Table II (in input/, 1e12 dyn/cm2 = 100 GPa).
zs_theta0 = 324

# Directions of Table I: name for ncrystal-datalib, q at xi=1 (units 2pi/a),
# end of xi, and the polarisations of the branches as named in the table (T1
# along [1-10] and T2 along [001] for [xixi0], as the soft branch T1 is
# that of (C11-C12)/2).
directions = {
    'Gamma-X' : ( '[001]', ( 0, 0, 1 ), 1.0,
                  ( ( 'L', ( 0, 0, 1 ) ), ( 'T', ( 1, 0, 0 ) ) ) ),
    'Gamma-K-X' : ( '[110]', ( 1, 1, 0 ), 1.0,
                    ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                      ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-L' : ( '[111]', ( 1, 1, 1 ), 0.5,
                  ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ) }

line_reason = ( 'Each branch is computed from the force constants at steps'
                ' of 0.01 in xi, smooth by construction.' )
branch_reason = ( 'Branches are labelled by their polarisation, fixed by'
                  ' symmetry along each direction (checked as eigenvectors'
                  ' of the dynamical matrix): L along the wave vector, T'
                  ' across it, and for [xi,xi,0] T1 along [1,-1,0] and T2'
                  ' along [0,0,1], as named by Zarestky and Stassis.' )

def stdlib():
    return matutils.subdir( 'results' ) / fn

def proposed():
    return matutils.subdir( 'output' ) / fn

def files():
    return ( ( compare.old( 'Fig. 2 of Zarestky and Stassis 1987,'
                            ' digitised' ), stdlib() ),
             ( compare.proposed( 'force constants of Zarestky and Stassis'
                                 ' 1987 (Table II), a=3.6558' ),
               proposed() ) )

def mass():
    return NC.atomDB( el ).averageMassAMU()

def sears_msd( T ):
    nu, tm, fm2, f2 = sears
    y = np.asarray( T ) / tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( sears_mass * nu ) / ( 8 * np.pi**2 )

def table( name ):
    f = matutils.subdir( 'input' ) / name
    return list( csv.DictReader( r for r in f.read_text().splitlines()
                                 if not r.startswith( '#' ) ) )

def elastic():
    # C11, C12, C44 (Pa) of Table II.
    c = { r['constant'] : 1e11 * float( r['value'] )
          for r in table( 'zarestky1987_tableII.csv' )
          if r['unit'] != 'dyn/cm' }
    return c['C11'], c['C12'], c['C44']

def measured():
    # Table I: {(direction name, branch) : [(xi, E, err)]} (meV).
    name = { v[0] : k for k, v in directions.items() }
    out = {}
    for r in table( 'zarestky1987_tableI.csv' ):
        b = r['branch']
        k = ( name[b[b.index( '[' ):]], b[:b.index( '[' )] )
        out.setdefault( k, [] ).append( ( float( r['xi'] ), float( r['E_meV'] ),
                                          float( r['E_err_meV'] ) ) )
    return out

def branches( name, xi ):
    # Energies (meV) of the branches of the model of Table II along a
    # direction, by polarisation: E^2 = e.D.e, checked to be an eigenvalue.
    _, v, _, pol = directions[name]
    rs, phis = bvk.neighbours( produce.zarestky_shells() )
    q = np.outer( xi, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass() * bvk.AMU )
    out = {}
    for lbl, p in pol:
        e = np.array( p, dtype = float ) / np.linalg.norm( p )
        De = D @ e
        lam = De @ e
        assert np.allclose( De, np.outer( lam, e ), atol = 1e-9 * D.max() )
        out[lbl] = bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV
    return out

def dispersion_rms():
    # Per branch of Table I: rms and mean of measured/model - 1, and the
    # points more than 3 errors from the model. Printed as a table in
    # markdown.
    print( '| branch | points | rms | mean |' )
    print( '| --- | --- | --- | --- |' )
    allr = []
    for ( name, b ), pts in measured().items():
        x, y, e = np.array( pts ).T
        m = branches( name, x )[b]
        r = y / m - 1
        allr += list( r )
        print( f'| {b}{directions[name][0]} | {len( x )} | '
               f'{100 * np.sqrt( ( r**2 ).mean() ):.1f}% | '
               f'{100 * r.mean():+.1f}% |' )
        for xx, yy, ee, mm in zip( x, y, e, m, strict = True ):
            if abs( yy - mm ) > 3 * ee:
                print( f'  {b}{directions[name][0]} xi={xx:g}: measured'
                       f' {yy:g}({ee:g}), model {mm:.2f} meV,'
                       f' {( yy - mm ) / ee:+.1f} errors' )
    allr = np.array( allr )
    print( f'| all | {len( allr )} | {100 * np.sqrt( ( allr**2 ).mean() ):.1f}'
           f'% | {100 * allr.mean():+.1f}% |' )

def elastic_limit():
    # Sound velocities (m/s) along [001], [110], [111] from the elastic
    # constants of Table II and from the slopes of the model at xi = 0.002,
    # and the Debye temperatures at 0K of both (Christoffel equation, 40000
    # random directions), for the cell of the proposed file; also those of
    # the VDOS curves of the files (E^2 below their grids).
    a = produce.seki_a( temp )
    rho = 4 * mass() * bvk.AMU / ( 1e-10 * a )**3
    c11, c12, c44 = elastic()
    def christoffel( n ):
        G = ( c12 + c44 ) * np.einsum( 'ni,nj->nij', n, n )
        G[:, range( 3 ), range( 3 )] = c11 * n**2 + c44 * ( 1 - n**2 )
        return np.sqrt( np.linalg.eigvalsh( G ) / rho )
    def slopes( n ):
        dq = 0.002
        return np.sort( bvk.energies( produce.zarestky_shells(), mass(),
                                      dq * n ) * bvk.MEV / bvk.HBAR / (
            2 * np.pi * dq / ( 1e-10 * a ) ), axis = 1 )
    def theta( v ):
        return ( 2 * np.pi * bvk.HBAR / bvk.KB * ( 3 * 4 / ( 4 * np.pi * (
            1e-10 * a )**3 ) )**( 1 / 3 ) * np.mean( v**-3.0 )**( -1 / 3 ) )
    e = np.array( [ [ 0, 0, 1 ], [ 1, 1, 0 ], [ 1, 1, 1 ] ], dtype = float )
    e /= np.linalg.norm( e, axis = 1 )[:, None]
    for d, x, y in zip( ( '[001]', '[110]', '[111]' ), christoffel( e ),
                        slopes( e ), strict = True ):
        print( f'Sound velocities along {d} m/s: elastic constants '
               + ' '.join( f'{v:.0f}' for v in x ) + ', model slopes '
               + ' '.join( f'{v:.0f}' for v in y ) )
    n = np.random.default_rng( 1 ).normal( size = ( 40000, 3 ) )
    n /= np.linalg.norm( n, axis = 1 )[:, None]
    print( f'Debye temperature at 0K: elastic constants of Table II'
           f' {theta( christoffel( n ) ):.1f}K, model slopes'
           f' {theta( slopes( n ) ):.1f}K, text {zs_theta0}K, '
           + ', '.join( f'{lbl}'
                        f' {compare.theta0( *compare.full_vdos( f ) ):.1f}K'
                        for lbl, f in files() ) )

def plot_structures():
    inp = matutils.subdir( 'input' )
    n = review.load( stdlib(), ';comp=bragg', temp )
    p = review.load( proposed(), ';comp=bragg', temp )
    cif = lambda f: plots.bragg_from_cif( # noqa: E731
        inp / f, n.info, cfg = f'temp={temp}K' )
    review.plot_structures(
        [ ( 'Fe_sg225_Iron-gamma.ncmat (a=3.658, 1300K)', n, '-' ),
          ( 'proposed (a=3.6558, 1300K)', p, '-' ),
          ( 'COD 9012706 (Basinski et al. 1955, 1189K, a=3.639)',
            cif( 'cod_9012706.cif' ), ':' ),
          ( 'COD 9012714 (Basinski et al. 1955, 1661K, a=3.679)',
            cif( 'cod_9012714.cif' ), ':' ),
          ( 'mp-150 (DFT, a=3.6556)', cif( 'mp-150.cif' ), '--' ) ], 0,
        'gamma-Fe', temp = temp )
    for t in ( 293, 1184, 1189, 1300, 1428, 1661, 1665 ):
        print( f'Seki and Nagata at {t}K: Eq. 3 {3.5519 + 8.1593e-5 * t:.4f},'
               f' line through Tables 1 and 2 {produce.seki_a( t ):.4f} Aa' )
    for f in ( stdlib(), proposed() ):
        print( f'{f.parent.name}/{fn}: density'
               f' {NC.createInfo( str( f ) ).density:.4f} g/cm3' )

def plot_vdos( plt ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    fs = files()
    for ( lbl, f ), st in zip( fs, compare.styles( [ lb for lb, _ in fs ] ),
                               strict = True ):
        x, y = compare.full_vdos( f )
        ax.plot( 1e3 * x, y / 1e3, label = lbl, **st )
        print( f'{lbl}: mean phonon energy'
               f' {1e3 * np.trapezoid( x * y, x ):.2f} meV, cut-off'
               f' {1e3 * x[y > 0][-1]:.2f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 35 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_dispersion( plt ):
    meas = measured()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.0 ), sharey = True,
                             layout = 'constrained', width_ratios = (
                                 1.0, 1.41, 0.87 ) )
    for ax, ( name, ( d, _, xmax, pol ) ) in zip( axs, directions.items(),
                                                  strict = True ):
        xi = np.linspace( 0, xmax, 101 )
        for i, ( b, y ) in enumerate( branches( name, xi ).items() ):
            ax.plot( xi, y, color = 'C3', lw = 1.2,
                     label = 'Table II of Zarestky and Stassis 1987'
                     if i == 0 else None )
            ax.text( xi[60], y[60] + 0.5, b, color = 'C3', fontsize = 7 )
        for i, ( b, _ ) in enumerate( pol ):
            x, y, e = np.array( meas[name, b] ).T
            ax.errorbar( x, y, e, fmt = 'o', ms = 3, mfc = 'none', color = 'k',
                         lw = 0.6, label = compare.measured(
                             'Table I of Zarestky and Stassis 1987 (1428 K)' )
                         if i == 0 else None )
        ax.set_title( f'{name} {d}', loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi (cubic cell)' )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 34 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

def plot_msd():
    ts = [ 293.15, 1184, 1300, 1428, 1665 ]
    review.plot_msd( [ ( lbl, f ) for lbl, f in files() ], [ el ], [],
                     [ ( 'model of Sears and Shelley 1991 (fitted to Fig. 2)',
                         t, { el : float( sears_msd( t ) ) } )
                       for t in ( 293, 1300 ) ], tmax = 1700 )
    for t in ts:
        print( f'msd at {t}K: ' + ', '.join(
            f'{f.parent.name} {review.msd_at( f, t )[el]:.5f}'
            for _, f in files() ) + f', model (64^3 mesh)'
            f' {bvk.msd( produce.zarestky_model(), mass(), t ):.5f}, Sears and'
            f' Shelley {sears_msd( t ):.5f} Aa^2' )

def thermo():
    # Harmonic Cv and S against NIST-JANAF in the range of the phase: the
    # differences hold electronic, magnetic and anharmonic parts.
    T, cp, S = compare.janaf( 'Fe-005', tmin = 1184, tmax = 1665 )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        for t, c, s in zip( T, cp, S, strict = True ):
            if t in ( 1184, 1300, 1400, 1600, 1665 ):
                print( f'{lbl}, T={t:g}K: Cv {compare.cv( E, g, t ):.2f}, Cp'
                       f' {c:.2f}; S {compare.entropy( E, g, t ):.2f},'
                       f' NIST-JANAF {s:.2f} J/(K mol)' )

zs_ref = { 'authors' : [ 'J.Zarestky', 'C.Stassis' ],
           'title' : 'Lattice dynamics of gamma-Fe',
           'publication' : 'Physical Review B 35 (1987) 4500-4502',
           'year' : 1987, 'doi' : '10.1103/PhysRevB.35.4500' }

def datalib_dispersion():
    # The phonon energies of Table I, and the branches of the model of Table
    # II (dense, labelled by polarisation).
    series = []
    for ( name, b ), pts in measured().items():
        x, y, e = ( [ float( v ) for v in c ]
                    for c in zip( *pts, strict = True ) )
        series.append( { 'temperature_K' : 1428.0, 'direction' : name,
                         'branch' : b, 'xi' : x, 'energy_meV' : y,
                         'energy_err_meV' : e } )
    compare.export_literature(
        'zarestky1987_fe_gamma', zs_ref,
        'Phonon energies of single crystals of gamma-iron at 1428 K, grown in'
        ' situ, measured by inelastic neutron scattering (triple-axis), with'
        ' the uncertainties printed, Table I of the publication, along'
        ' [0,0,xi] (Gamma-X), [xi,xi,0] (Gamma-K-X) and [xi,xi,xi]'
        ' (Gamma-L), xi in units of 2 pi/a, with the branch labels as'
        ' published (along [xi,xi,0] T1 is the soft branch, polarised along'
        ' [1,-1,0]).', 'dispersion', series )
    series = []
    for name, ( _, _, xmax, _ ) in directions.items():
        xi = np.round( np.arange( round( 100 * xmax ) + 1 ) / 100, 2 )
        series += [ { 'temperature_K' : 1428.0, 'direction' : name,
                      'branch' : b, 'xi' : [ float( v ) for v in xi ],
                      'energy_meV' : [ float( f'{v:.4g}' ) for v in y ] }
                    for b, y in branches( name, xi ).items() ]
    compare.export_literature(
        'zarestky1987_fe_gamma_model', zs_ref,
        'Phonon branches of gamma-iron calculated from the six-neighbour'
        ' Born-von Karman model fitted by Zarestky and Stassis to the'
        ' dispersion they measured at 1428 K (force constants of their Table'
        ' II, in dyn/cm although the table prints 10^4 dyn/cm), along'
        ' [0,0,xi], [xi,xi,0] and [xi,xi,xi] in reciprocal units of the cubic'
        ' cell, at steps of 0.01 in xi, for natural Fe.', 'dispersion',
        series, calculated = True )

validation = f"""
# Validation of Fe_sg225_Iron-gamma.ncmat against the phonon dispersion
# measured at 1428 K.

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = "Measured at 1428 K by Zarestky and Stassis 1987 (Table I, \
inelastic neutron scattering on single crystals grown in situ), against the \
branches of the six-neighbour force constant model they fitted to these \
data (Table II), from which the phonon spectrum of Fe_sg225_Iron-gamma.ncmat \
is calculated. xi is along [0,0,xi], [xi,xi,0] and [xi,xi,xi] in reciprocal \
units of the cubic cell. The 85 measured energies are within 2.8% (rms) of \
the branches, 1.5 to 3.1% for the transverse ones and 3.0 to 4.6% for the \
longitudinal ones, whose errors are larger. The longitudinal phonon at \
[0,0,0.5], 20.71(47) meV, lies 3.7 errors (7.7%) below the branch (22.43 \
meV) and below the trend of its neighbours, as printed in the table and \
drawn in Fig. 1 of the publication."

[[plot.data]]
literature = "zarestky1987_fe_gamma"

[[plot.data]]
literature = "zarestky1987_fe_gamma_model"
line = true
line_reason = "{line_reason}"
branch_reason = "{branch_reason}"
vdos_of_cfg = ""

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of gamma-iron was found: the \
spectrum of Fe_sg225_Iron-gamma.ncmat is calculated from the force constants \
fitted to phonons measured at 1428 K by Zarestky and Stassis 1987 (see the \
dispersion plot). No total cross sections or displacements of gamma-iron \
were found either."
"""

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    dispersion_rms()
    plot_dispersion( plt )
    elastic_limit()
    plot_msd()
    thermo()
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    datalib_dispersion()
    review.summary( [ ( lbl, f ) for lbl, f in files() ], [ el ],
                    temp = temp )

if __name__ == '__main__':
    main()
