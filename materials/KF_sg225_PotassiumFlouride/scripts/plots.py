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
# curves (of the data file and of phonondb), msd against the temperature
# factor of Butt et al. 1993, heat capacity and entropy against NIST-JANAF,
# phonon branches against the optical frequencies at Gamma of Lowndes and
# Martin 1969, and total cross sections of the data file and the proposed
# one. Also the files for ncrystal-datalib, for the proposed file (VDOS of
# phonondb with the LO-TO splitting) as the data file: validation plots,
# the data of NIST-JANAF and Lowndes and Martin, and the branches of
# phonondb.

import functools
import json

import NCrystal as NC
import numpy as np
from produce import cell_phonondb, fn, phonondb_url
from scipy.optimize import linear_sum_assignment

from ncdataprep import compare, matutils, phonons, plots

janaf_table = 'F-017'
elements = ( 'K', 'F' )
INVCM = 0.12398419843320026 # meV per cm-1
THZ = 4.135667696 # meV per THz

def files():
    return ( ( 'data file (NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed file, VDOS of phonondb',
               matutils.subdir( 'output' ) / fn ) )

def vdos_files():
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ),
               files()[0][1] ),
             ( compare.proposed( 'phonondb mp-463 (PBEsol, with LO-TO)' ),
               files()[1][1] ) )

def read_csv( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

def lowndes():
    # Lowndes and Martin 1969 at 2 and 290 K: {T: (TO, LO) in meV}, LO from
    # the Lyddane-Sachs-Teller relation w_LO = w_TO sqrt(e0/einf).
    out = {}
    for r in read_csv( 'lowndes1969_tables.csv' ):
        to = float( r['w0_invcm'] )
        lo = to * np.sqrt( float( r['e0'] ) / float( r['einf'] ) )
        out[float( r['T_K'] )] = ( to * INVCM, lo * INVCM, to, lo )
    return out

def butt():
    r = read_csv( 'butt1993_table1.csv' )[0]
    return float( r['T_K'] ), float( r['Bbar_AA2'] ), float(
        r['Bbar_err_AA2'] )

def mass_weighted( msd ):
    # Mass-weighted mean of the msd of K and F (as Bbar of Butt et al.).
    m = { el : NC.atomDB( el ).averageMassAMU() for el in elements }
    return sum( m[el] * msd[el] for el in elements ) / sum( m.values() )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                 ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    curves = [ ( 'data file, COD 9008652 (Wyckoff 1963, a=5.347)', m, '-' ),
               ( 'COD 1010978 (Broch et al. 1929, a=5.3437)',
                 cif( 'cod_1010978.cif' ), ':' ),
               ( 'mp-463 (DFT, a=5.309)', cif( 'mp-463.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, x, ls in curves:
        ax.plot( wl, x.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'KF at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    vf = vdos_files()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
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
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 45 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    # msd of K, F and their mass-weighted mean, against Bbar/(8 pi^2) of
    # Butt et al. 1993 at 293 K.
    tb, bb, eb = butt()
    T = np.linspace( 10, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained', sharey = True )
    sty = compare.styles( [ lb for lb, _ in vf ] )
    for k, ( ax, el ) in enumerate( zip( axs, ( *elements, 'mean' ),
                                         strict = True ) ):
        last = k == 2
        for ( lbl, _ ), m, st in zip( vf, msd, sty, strict = True ):
            y = [ mass_weighted( x ) if last else x[el] for x in m ]
            ax.plot( T, y, label = lbl if last else None, **st )
        ax.set_title( 'mass-weighted mean' if last else el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    s = 8 * np.pi**2
    axs[2].errorbar( [ tb ], [ bb / s ], eb / s, fmt = 'o', ms = 3,
                     color = 'k', label = compare.measured(
                         'Bbar/(8 pi^2), Butt et al. 1993' ) )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 50 )
    dev = compare.plot_thermo( vdos_files(), T, cp / 2, S / 2, 'NIST-JANAF',
                               1131, name = 'heatcapacity.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {100 * c:+.1f}% {100 * s:+.1f}%' for t, c,
                          s in zip( T, dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

# Directions of the dispersion plots: wave vector at xi=1 (units of 2 pi/a)
# and the largest xi.
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }

def track( f, v ):
    # Branches through crossings: at each step the order of the modes with
    # the largest overlap of the eigenvectors with those of the step before.
    f, v = np.array( f ), np.array( v )
    for i in range( 1, len( f ) ):
        ov = np.abs( np.conj( v[i-1] ).T @ v[i] )**2
        _, col = linear_sum_assignment( -ov )
        v[i], f[i] = v[i][:,col], f[i][col]
    return f

@functools.cache
def phonondb( nac = True ):
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-463_phonopy_params.yaml.xz' )
    if not nac:
        ph.nac_params = None
    return ph

def modes( nac, hs ):
    # Frequencies (n,6, THz) and eigenvectors of phonondb (at its relaxed
    # cell) at wave vectors hs (n,3, units of 2 pi/a).
    ph = phonondb( nac )
    ph.run_qpoints( hs @ ph.primitive.cell.T / ( 2 * ph.primitive.cell[0][1] ),
                    with_eigenvectors = True )
    return ph.qpoints.frequencies, ph.qpoints.eigenvectors

def bands():
    # Branches (THz) of phonondb with and without the non-analytic term
    # along the directions, at xi in steps of 0.01. At xi=0 the limit along
    # the direction (LO split from TO with the non-analytic term).
    out = { True : {}, False : {} }
    for name, ( h, xmax ) in directions.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        hs = np.outer( np.maximum( xi, 1e-4 ), h )
        for nac, d in out.items():
            x = track( *modes( nac, hs ) )
            order = np.argsort( x[1] )
            d[name] = {
                'xi' : xi.tolist(), 'branches' : x.T[order],
                'max_second_difference' : float( np.abs( np.diff(
                    x, 2, axis = 0 ) ).max() ) }
    return out

def gamma_modes():
    # TO and LO energies (meV) at Gamma of phonondb with and without the
    # non-analytic term.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )
    g, g0 = ph['gamma_THz'][1], ph['without_nac']['gamma_THz'][1]
    return { 'nac' : ( THZ * g[3], THZ * g[5] ),
             'nonac' : ( THZ * g0[3], THZ * g0[5] ) }

def plot_dispersion( plt, b ):
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.8 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 1, 0.87 ] )
    lw = lowndes()
    for ax, ( name, d ) in zip( axs, b[True].items(), strict = True ):
        for nac, lbl, st in ( ( False, compare.old(
                'phonondb without LO-TO (as NCrystal 4.4.6)' ),
                                { 'color' : '0.55', 'lw' : 2.0 } ),
                              ( True, compare.proposed(
                                  'phonondb mp-463 with LO-TO' ),
                                { 'color' : 'C3', 'lw' : 1.0 } ) ):
            for i, br in enumerate( b[nac][name]['branches'] ):
                ax.plot( d['xi'], THZ * np.asarray( br ),
                         label = lbl if i == 0 and name == 'Gamma-X'
                         else None, **st )
        ax.set_title( name, loc = 'left' )
        ax.set_xlim( 0, d['xi'][-1] )
        ax.set_xlabel( 'xi' )
    for t, mk in ( ( 290.0, 'o' ), ( 2.0, 's' ) ):
        to, lo = lw[t][:2]
        axs[0].plot( [ 0, 0 ], [ to, lo ], mk, color = 'k', ms = 4,
                     clip_on = False, mfc = 'k' if t > 100 else 'none',
                     label = compare.measured(
                         f'Lowndes and Martin 1969, {t:g} K (LO from LST)' ) )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 45 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def plot_xs( plt ):
    # Total cross sections of the data file and the proposed one, at 293.15
    # and 77 K, and their ratio.
    wl = np.linspace( 0.3, 10.0, 1940 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        xs = []
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
            m = NC.load( f'{f};temp={t}' )
            xs.append( compare.total_xs( m, wl ) )
            axs[0].plot( wl, xs[-1], ls, color = f'C{i}', lw = 1,
                         label = f'{lbl}, {t}' )
        el = [ NC.load( f'{f};temp={t};comp=coh_elas' ).scatter.xsect(
            wl = [ 1.0, 2.0 ] ) for _, f in files() ]
        print( f'{t}: proposed/data file - 1 of the coherent elastic cross'
               f' section at 1 and 2 Aa: {el[1][0] / el[0][0] - 1:+.4f},'
               f' {el[1][1] / el[0][1] - 1:+.4f}' )
        axs[1].plot( wl, xs[1] / xs[0] - 1, color = f'C{i}', lw = 1,
                     label = t )
        sel = wl < 6.0
        print( f'{t}: proposed/data file - 1 of the total cross section:'
               f' {np.min( xs[1][sel] / xs[0][sel] - 1 ):+.4f} to'
               f' {np.max( xs[1][sel] / xs[0][sel] - 1 ):+.4f} below 6 Aa,'
               f' {xs[1][-1] / xs[0][-1] - 1:+.4f} at {wl[-1]:g} Aa' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'proposed / data file - 1' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def summary():
    _, bb, eb = butt()
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = msd_at( f, 293 )
        bm = 8 * np.pi**2 * mass_weighted( msd )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293K'
               f' [Aa^2]: ' + ', '.join( f'{k} {v:.5f}'
                                         for k, v in msd.items() )
               + f', Bbar {bm:.3f} Aa^2 ({100 * ( bm / bb - 1 ):+.1f}%,'
               f' {( bm - bb ) / eb:+.1f} sigma)' )
        for el in elements:
            E, g = compare.full_vdos( f, el )
            print( f'  {el}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   f' meV, top {1e3 * E[-1]:.2f} meV' )
    c = ph['msd_meshes']
    msd = { el : c[f'{el}_extrapolated'] for el in elements }
    bm = 8 * np.pi**2 * mass_weighted( msd )
    print( 'phonopy (extrapolated): ' + ', '.join(
        f'{el} {msd[el]:.5f}' for el in elements ) + f', Bbar {bm:.3f}' )
    for k, ( to, lo ) in gamma_modes().items():
        print( f'phonondb {k}: TO {to:.2f} meV, LO {lo:.2f} meV' )
    for t, ( to, lo, tc, lc ) in lowndes().items():
        print( f'Lowndes and Martin {t:g} K: TO {tc:g} cm-1 = {to:.2f} meV,'
               f' LO (LST) {lc:.1f} cm-1 = {lo:.2f} meV' )

def pct( x ):
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def signed( xs ):
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of NIST-JANAF from 100 to 1100K (per mol of
    # atoms), and the entropies per mol of KF.
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    return list( T ), S, [
        ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
          ( compare.entropy_file( f, T ) - S / 2 ) / ( 3 * compare.R ),
          2 * compare.entropy_file( f, T ) ) for _, f in files() ]

# The curves of the file of NCrystal 4.4.6, named by their source in the
# texts of the validation page (which describe the proposed file as
# published).
OCLIMAX = ( 'the VDOS calculated with OCLIMAX from the phonondb input files'
            ' of 2018 (by K. Ramic, without the LO-TO splitting)' )

def validation( b ):
    # The validation page, for the proposed file (VDOS of phonondb with the
    # LO-TO splitting) as the data file. In files(), [0] has the curves of
    # NCrystal 4.4.6 (named by their source), [1] is the proposed file.
    T, S, ( ( co, so, sf ), ( cpd, spd, sp ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 1000 ) }
    i3 = at[298.15]
    serr = 0.21 # J/(K mol KF), stated for S(298.15 K) in NIST-JANAF F-017
    temps = ( 100, 200, 298.15 )
    _, bb, eb = butt()
    msd = { k : msd_at( f, 293 )
            for k, ( _, f ) in zip( ( 'o', 'p' ), files(), strict = True ) }
    bm = { k : 8 * np.pi**2 * mass_weighted( v ) for k, v in msd.items() }
    lw = lowndes()
    gm = gamma_modes()
    to290, lo290 = lw[290.0][:2]
    e_old = compare.full_vdos( files()[0][1], 'K' )[0]
    larger = pct( cell_phonondb() / 5.347 - 1 )
    cp_comment = (
        'NIST-JANAF table F-017, an evaluation of the adiabatic calorimetry'
        ' of Westrum and Pitzer 1949 (16 to 323 K), tabulated only at 100,'
        ' 200, 298.15 and 300 K. The harmonic Cv of'
        f' {fn} is {signed( cpd[at[t]] for t in temps )} from Cp at 100, 200'
        ' and 298.15 K. A harmonic Cv can not exceed Cp, so the curves are'
        f' somewhat too soft at low energies. That of {OCLIMAX}, which ends'
        f' at {1e3 * e_old[-1]:.1f} meV, is'
        f' {signed( co[at[t]] for t in temps )}. At 298.15 K the two differ'
        f' by {pct( co[i3] - cpd[i3] )}, much less than Cp exceeds the'
        ' harmonic Cv of either (by thermal expansion and anharmonicity), so'
        ' the plot ends at 300 K.' )
    ks = ( at[100], at[298.15], at[1000] )
    s_comment = (
        'NIST-JANAF table F-017 (melting point 1131 K), from the calorimetry'
        ' of Westrum and Pitzer 1949 up to 323 K, with S(298.15 K) = 66.547 +-'
        f' {serr} J/(K mol KF). The harmonic entropy of {fn} at 298.15 K is'
        f' {sp[i3]:.2f} J/(K mol KF) ({( sp[i3] - S[i3] ) / serr:+.1f} times'
        f' the uncertainty), that of {OCLIMAX} {sf[i3]:.2f}'
        f' ({( sf[i3] - S[i3] ) / serr:+.1f} times). The entropy implies'
        f' phonon energies which differ from those of {fn} by'
        f' {signed( spd[k] for k in ks )} at 100, 298.15 and 1000 K, and from'
        f' those of the OCLIMAX curves by {signed( so[k] for k in ks )},'
        ' positive where the measured entropy is lower. Anharmonic softening'
        ' raises the measured entropy above a harmonic one towards high'
        ' temperatures. The only measured displacements found are a mean'
        ' over K and F, which a plot of mean squared displacements per'
        ' element can not show: the mass-weighted mean temperature factor of'
        f' KF at 293 K of Butt et al. 1993 is B = {bb:.2f}({100 * eb:.0f})'
        f' Aa^2, against {bm["p"]:.2f} Aa^2 from the curves of {fn}'
        f' ({100 * ( bm["p"] / bb - 1 ):+.1f}%) and {bm["o"]:.2f} Aa^2 from'
        f' the OCLIMAX curves ({100 * ( bm["o"] / bb - 1 ):+.1f}%).' )
    msd2 = max( d['max_second_difference'] for d in b[True].values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {msd2:.2f} THz, and the curves were checked by eye.' )
    disp_comment = (
        'Optical frequencies of KF at Gamma from Lowndes and Martin 1969 at'
        f' 290 K (2 K on request): TO {lw[290.0][2]:g} cm-1'
        f' ({to290:.2f} meV) from the far infrared transmission of thin'
        ' films, LO from the Lyddane-Sachs-Teller relation with their'
        f' dielectric constants ({lw[290.0][3]:.0f} cm-1, {lo290:.2f} meV).'
        ' Against the branches of the PBEsol phonon calculation of phonondb'
        ' mp-463 with the non-analytic term from Born charges, from which'
        f' the curves of {fn} were calculated: TO {gm["nac"][0]:.2f} meV'
        f' ({100 * ( gm["nac"][0] / to290 - 1 ):+.1f}%) and LO'
        f' {gm["nac"][1]:.2f} meV ({100 * ( gm["nac"][1] / lo290 - 1 ):+.1f}%).'
        ' The phonondb calculation is made at its relaxed cell, with a'
        f' lattice parameter {larger} larger than measured. Without the'
        f' non-analytic term TO = LO = {gm["nonac"][0]:.2f} meV at Gamma, as'
        f' in {OCLIMAX}. No measured dispersion beyond Gamma is shown.' )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF and the optical frequencies at Gamma.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "janaf_f017_kf"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1100

[[plot.data]]
literature = "janaf_f017_kf_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "lowndes1969_kf"
extra_temperatures = [2]

[[plot.data]]
literature = "togo_phonondb_mp463_kf"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of KF was found. The'
                     ' optical frequencies at Gamma are in the plot of the'
                     ' phonon dispersion.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    b = bands()
    compare.export_validation( fn, validation( b ) )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table F-017 (potassium fluoride)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    origin = ( ' of crystalline KF per mol of KF, from 100 to'
               f' {T[-1]:g} K, from table F-017 of NIST-JANAF (melting point'
               ' 1131 K), based up to 323 K on the adiabatic calorimetry of'
               ' Westrum and Pitzer, J. Am. Chem. Soc. 71 (1949) 1940. An'
               ' evaluation of calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_f017_kf', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_f017_kf_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    series = []
    for r in read_csv( 'lowndes1969_tables.csv' ):
        t, to = float( r['T_K'] ), float( r['w0_invcm'] )
        lo = to * np.sqrt( float( r['e0'] ) / float( r['einf'] ) )
        for br, w in ( ( 'TO', to ), ( 'LO', lo ) ):
            series.append( { 'temperature_K' : t, 'direction' : 'Gamma',
                             'branch' : br, 'method' : 'IR', 'xi' : [ 0 ],
                             'wavenumber_invcm' : [ round( w, 1 ) ],
                             'wavenumber_err_invcm' : [
                                 round( 0.005 * w, 1 ) ] } )
    compare.export_literature(
        'lowndes1969_kf', ref( [ 'R.P.Lowndes', 'D.H.Martin' ],
                               'Dielectric dispersion and the structures of'
                               ' ionic lattices', 'Proceedings of the Royal'
                               ' Society of London A 308 (1969) 473-496',
                               1969, '10.1098/rspa.1969.0021' ),
        'Optical frequencies of KF at Gamma at 2 and 290 K. TO: the'
        ' frequency of the minimum of the far infrared transmission of thin'
        ' evaporated films (Table 3, uncertainty about 0.5%). LO: from the'
        ' Lyddane-Sachs-Teller relation, w_LO = w_TO sqrt(e0/einf), with the'
        ' static dielectric constant e0 measured at audio and radio'
        ' frequencies (Table 2) and the high-frequency one einf from'
        ' refractive indices (Table 6, at 2 K derived from that at 290 K),'
        ' given with the 0.5% of the TO frequency as uncertainty.',
        'dispersion', series )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell, xi'
              ' in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors.' )
    def bands_series( x ):
        return [ { 'direction' : dn, 'xi' : d['xi'],
                   'frequency_THz' : [ round( float( y ), 3 ) + 0.0
                                       for y in br ] }
                 for dn, d in x.items() for br in d['branches'] ]
    tref = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
    base = ( 'Phonon branches of KF calculated with phonopy from the force'
             ' constants of phonondb (A. Togo, PBEsol), entry mp-463,'
             f' {phonondb_url}, at its relaxed cell (a ='
             f' {cell_phonondb():.4f} Aa)' )
    compare.export_literature(
        'togo_phonondb_mp463_kf', tref, base + ', with the non-analytic term'
        ' from its Born charges and dielectric constant, the same calculation'
        f' as the phonon spectra of {fn}' + along + ' At xi = 0 the'
        ' limit along the direction (LO split from TO).', 'dispersion',
        bands_series( b[True] ), terms = 'CC-BY-4.0',
        stated_at = phonondb_url, calculated = True )
    return b

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_xs( plt )
    b = datalib()
    plot_dispersion( plt, b )
    summary()

if __name__ == '__main__':
    main()
