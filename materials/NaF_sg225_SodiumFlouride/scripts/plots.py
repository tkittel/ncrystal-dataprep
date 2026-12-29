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
# curves (of the file, of phonondb and of the shell model of Buyers 1967),
# msd against the Uiso of a CIF file, heat capacity and entropy against
# NIST-JANAF, and total cross sections of the old and new file. Also phonon
# frequencies against the measured ones, and the files for ncrystal-datalib:
# validation plots, the data of NIST-JANAF and Buyers 1967, the branches of
# the shell model and of phonondb, and the two variants.

import functools
import json

import NCrystal as NC
import numpy as np
from produce import a, cell_phonondb, fn, fn_buyers, fn_phonondb
from scipy.optimize import linear_sum_assignment
from shellmodel import model

from ncdataprep import compare, matutils, phonons, plots, rocksalt

janaf_table = 'F-033'
elements = ( 'Na', 'F' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-'
                 '260039764f96' )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ),
             ( 'new file, VDOS of shell model VI', matutils.subdir( 'output' )
               / fn_buyers ) )

def vdos_files():
    # The VDOS candidates, with the structure of the new file.
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ),
               files()[1][1] ),
             ( compare.candidate( 'phonondb (PBEsol, current)' ),
               files()[2][1] ),
             ( compare.proposed( 'shell model VI, Buyers 1967' ),
               files()[3][1] ) )

# Phonon frequencies (THz) of NaF at room temperature measured by W. J. L.
# Buyers, Phys. Rev. 153 (1967) 923: text (p. 925, keys of shellmodel.py,
# X for (0,0,1)), Table II (optical modes extrapolated to q=0) and Table V
# (wave vectors as in shellmodel.py).
measured = { 'Gamma (LO)' : ( ( 'LO', 12.65, 0.35 ), ( 'TO', 7.51, 0.08 ) ),
             'X' : ( ( 'TA', 4.39, 0.04 ), ),
             '(0,0,0.984)' : ( ( 'LO', 8.52, 0.15 ), ),
             '(0,0,0.972)' : ( ( 'LA', 7.94, 0.18 ), ),
             '(0.488,0.488,0.488)' : ( ( 'TO', 6.19, 0.07 ), ),
             '(0.988,0.988,0)' : ( ( 'LA', 7.65, 0.08 ), ) }
table5 = ( 6.02, 5.20, 4.53, 3.80, 9.14, 3.87, 5.29, 3.72, 5.16, 5.41, 8.09,
           8.98, 6.55 )
table5_model = ( 6.02, 5.15, 4.41, 3.77, 9.28, 3.74, 5.34, 3.68, 5.28, 5.22,
                 8.68, 9.03, 6.26 )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file, COD 9007457 (Deshpande 1961, a=4.634)', new, '-' ),
               ( 'old file, COD 9008679 (Wyckoff 1963, a=4.62)',
                 cif( 'cod_9008679.cif' ), '-' ),
               ( 'COD 1562978 (Shirako et al. 2012, a=4.6391)',
                 cif( 'cod_1562978.cif' ), ':' ),
               ( 'COD 1011141 (Barth and Lunde 1927, a=4.614)',
                 cif( 'cod_1011141.cif' ), ':' ),
               ( 'mp-682 (DFT, a=4.572)', cif( 'mp-682.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'NaF at 293.15 K, structures compared' )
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
    axs[1].set_xlim( 0, 60 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_msd( plt ):
    # msd against the Uiso at 300K of COD 1562978 (Shirako et al. 2012,
    # synchrotron powder diffraction, with their uncertainties).
    shirako = { 'Na' : ( 0.005, 0.003 ), 'F' : ( 0.012, 0.005 ) }
    T = np.linspace( 10, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained', sharey = True )
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 1
        for ( lbl, _ ), m, st in zip( vf, msd, compare.styles(
                [ lb for lb, _ in vf ] ), strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if last else None,
                     **st )
        ax.errorbar( [ 300 ], [ shirako[el][0] ], shirako[el][1], fmt = 'o',
                     ms = 3, color = 'k', label = compare.measured(
                         'COD 1562978 (Uiso, Shirako et al. 2012)' )
                     if last else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 50 )
    sel = T <= 1200
    dev = compare.plot_thermo( vdos_files(), T[sel], cp[sel] / 2, S[sel] / 2,
                               'NIST-JANAF', 1200, name = 'heatcapacity.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

def frequencies():
    # Measured phonon frequencies against shell model VI (as recalculated)
    # and phonondb (same branch as the model frequency closest to the
    # measured one).
    d = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                    .read_text() )['frequencies_THz']
    mo, ph = d['model'], d['phonondb']
    rows = [ ( k, b, f, e ) for k, v in measured.items() for b, f, e in v ]
    keys = [ k for k in mo if k.startswith( '(' ) ][:len( table5 )]
    rows += [ ( k, 'Table V', f, None ) for k, f in zip( keys, table5,
                                                        strict = True ) ]
    dev = { 'model' : [], 'phonondb' : [] }
    for k, b, f, e in rows:
        i = int( np.argmin( np.abs( np.asarray( mo[k] ) - f ) ) )
        dev['model'].append( mo[k][i] / f - 1 )
        dev['phonondb'].append( ph[k][i] / f - 1 )
        print( f'{k} {b}: measured {f:.2f}'
               + ( f'({1e2 * e:.0f})' if e else '' ) + f' THz '
               f'({4.135667696 * f:.1f} meV), model {mo[k][i]:.2f}, '
               f'phonondb {ph[k][i]:.2f}' )
    for k, v in dev.items():
        print( f'{k}: mean deviation {np.mean( v ):+.3f}, rms '
               f'{np.sqrt( np.mean( np.square( v ) ) ):.3f}, max '
               f'{max( v, key = abs ):+.3f}' )
    near = [ min( mo[k], key = lambda x, m = m : abs( x - m ) ) - m
             for k, m in zip( keys, table5_model, strict = True ) ]
    print( 'Table V: model of Buyers against ours: max difference '
           f'{max( map( abs, near ) ):.3f} THz' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '-', '--' ), strict = True ):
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

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            msd = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                             for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {msd}' )
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['elements']
    for el in elements:
        for lbl, f in files()[1:]:
            E, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )
        print( f'{el}, phonopy: msd at 293K {ph[el]["msd"]:.5f} Aa^2, mean '
               f'energy {1e3 * ph[el]["mean_energy"]:.2f} meV' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def signed( xs ):
    # Relative differences as percentages with signs, in a list in words.
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file
    # (that of the file, phonondb and the shell model), at the temperatures
    # of NIST-JANAF from 100 to 1200K (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1200 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 2 )
                          / ( 3 * compare.R ) ) for _, f in files()[1:] ]

# Directions of the dispersion plot: wave vector at xi=1 (units of 2 pi/a)
# and the largest xi, and the measured points on them (direction, xi).
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }
points = { 'Gamma (LO)' : ( 'Gamma', 0.0 ), 'X' : ( 'Gamma-X', 1.0 ),
           '(0,0,0.984)' : ( 'Gamma-X', 0.984 ),
           '(0,0,0.972)' : ( 'Gamma-X', 0.972 ),
           '(0.488,0.488,0.488)' : ( 'Gamma-L', 0.488 ),
           '(0.988,0.988,0)' : ( 'Gamma-K-X', 0.988 ) }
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
def phonondb():
    return phonons.load( matutils.subdir( 'input' )
                         / 'phonondb_mp-682_phonopy_params.yaml.xz' )

def modes( key, hs ):
    # Frequencies (n,6, THz) and eigenvectors (n,6,6: cation xyz, anion
    # xyz; modes in columns) of the shell model (at its a=4.62Aa) or of
    # phonondb (at its relaxed cell) at wave vectors hs (n,3, units of
    # 2 pi/a).
    if key == 'buyers':
        return rocksalt.modes( model, 2 * np.pi / model['a'] * hs )
    ph = phonondb()
    ph.run_qpoints( hs @ ph.primitive.cell.T / ( 2 * ph.primitive.cell[0][1] ),
                    with_eigenvectors = True )
    return ph.qpoints.frequencies, ph.qpoints.eigenvectors

def bands():
    # Branches (THz) of the shell model and of phonondb along the
    # directions, at xi in steps of 0.01. At xi=0 the limit along the
    # direction (LO split from TO).
    # {key: {direction: {'xi', 'branches', 'max_second_difference'}}}
    out = { 'buyers' : {}, 'phonondb' : {} }
    for name, ( h, xmax ) in directions.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        hs = np.outer( np.maximum( xi, 1e-4 ), h )
        for key, d in out.items():
            x = track( *modes( key, hs ) )
            order = np.argsort( x[1] )
            d[name] = {
                'xi' : xi.tolist(), 'branches' : x.T[order],
                'max_second_difference' : float( np.abs( np.diff(
                    x, 2, axis = 0 ) ).max() ) }
    return out

# The wave vectors where the measured LA mode is the higher of the two
# modes polarised along the wave vector (beyond K, near X: the lower is
# near 4.3THz in both calculations, the measured frequency 7.65THz).
higher_la = ( '(0.988,0.988,0)', )

def at_points( key ):
    # Frequencies of the measured branches at the measured wave vectors,
    # named as by Buyers by their polarisation: the two modes polarised
    # most along the wave vector are LA and LO (in order of frequency), the
    # other four TA, TA, TO and TO.
    out = {}
    for k, v in measured.items():
        dn, x = points[k]
        h = np.array( directions['Gamma-X' if dn == 'Gamma' else dn][0],
                      float ) * max( x, 1e-4 )
        f, e = ( y[0] for y in modes( key, h[None,:] ) )
        u = h / np.linalg.norm( h )
        lw = [ sum( abs( u @ e[3*i:3*i+3,j] )**2 for i in range( 2 ) )
               for j in range( 6 ) ]
        lng = sorted( np.argsort( lw )[-2:], key = lambda j: f[j] )
        trn = sorted( ( j for j in range( 6 ) if j not in lng ),
                      key = lambda j: f[j] )
        names = { 'LA' : lng[0], 'LO' : lng[1], 'TA' : trn[0],
                  'TO' : trn[2] }
        if k in higher_la:
            names['LA'] = lng[1]
        out[k] = { br : float( f[names[br]] ) for br, _, _ in v }
    return out

def lower_la( key ):
    # The lower of the two modes polarised along (0.988,0.988,0) (THz).
    h = np.array( [ [ 0.988, 0.988, 0 ] ] )
    f, e = ( y[0] for y in modes( key, h ) )
    u = h[0] / np.linalg.norm( h[0] )
    lw = [ sum( abs( u @ e[3*i:3*i+3,j] )**2 for i in range( 2 ) )
           for j in range( 6 ) ]
    return float( min( f[j] for j in np.argsort( lw )[-2:] ) )

def deviations( key ):
    # Relative differences to the measured frequencies: (point, branch,
    # difference).
    calc = at_points( key )
    return [ ( k, br, calc[k][br] / f - 1 ) for k, v in measured.items()
             for br, f, _ in v ]

def validation( b ):
    T, ( ( c, s ), ( cpd, spd ), ( csm, ssm ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 1000, 1200 ) }
    ks = ( at[100], at[298.15], at[1000] )
    i3 = at[298.15]
    spread = max( c[i3], cpd[i3], csm[i3] ) - min( c[i3], cpd[i3], csm[i3] )
    devs = { k : deviations( k ) for k in b }
    low_la = { k : lower_la( k ) for k in b }
    worst = { k : max( d, key = lambda x: abs( x[2] ) )
              for k, d in devs.items() }
    def worst_txt( k ):
        p, br, d = worst[k]
        return f'{br} at {p.split()[0]} ({100 * d:+.1f}%)'
    msd = { k : msd_at( f, 293 ) for k, ( _, f ) in zip(
        ( 'f', 'p', 's' ), files()[1:], strict = True ) }
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    lo = { k : max( max( br ) for br in b[k]['Gamma-X']['branches'] )
           for k in b }
    e_file = compare.full_vdos( files()[1][1], 'Na' )[0]
    smaller = pct( cell_phonondb() / a - 1 )
    def msd_txt( k ):
        return ( f'{rel( msd[k]["Na"], msd["f"]["Na"] )} (Na) and'
                 f' {rel( msd[k]["F"], msd["f"]["F"] )} (F)' )
    reason_pdb = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-682, with Born charges) from which the curves of'
        f' {fn} were made, at its relaxed cell, with a lattice parameter'
        f' {smaller} smaller than measured. Its frequencies at the wave'
        ' vectors of the frequencies measured by Buyers 1967 along the'
        f' symmetry directions are off by up to {pct( worst["phonondb"][2] )}'
        f' ({worst_txt( "phonondb" )}). The entropy of NIST-JANAF implies'
        ' phonon energies which differ from its own by'
        f' {signed( spd[k] for k in ks[:2] )} at 100 and 298.15 K ({fn}:'
        f' {signed( s[k] for k in ks[:2] )}). Its mean squared displacements'
        f' at 293 K are {msd_txt( "p" )} from those of {fn}.' )
    reason_sm = (
        'VDOS of the shell model VI of Buyers 1967 (Table III of the'
        ' publication), fitted to his phonon dispersion of NaF measured by'
        ' inelastic neutron scattering at room temperature. It gives the'
        ' frequencies measured along the symmetry directions within'
        f' {pct( worst["buyers"][2] )} ({worst_txt( "buyers" )}), and the'
        f' top of the LO branch, {lo["buyers"]:.2f} THz, which the curves of'
        f' {fn} lack (they end at {1e3 * e_file[-1]:.1f} meV,'
        f' {e_file[-1] / 4.135667696e-3:.2f} THz). The entropy of NIST-JANAF'
        ' implies phonon energies which differ from its own by'
        f' {signed( ssm[k] for k in ks[:2] )} at 100 and 298.15 K ({fn}:'
        f' {signed( s[k] for k in ks[:2] )}). Its mean squared displacements'
        f' at 293 K are {msd_txt( "s" )} from those of {fn}.' )
    temps = ( 100, 200, 298.15 )
    cp_comment = (
        'NIST-JANAF table F-033 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {signed( c[at[t]] for t in temps )} from Cp at 100,'
        f' 200 and 298.15 K, that of phonondb'
        f' {signed( cpd[at[t]] for t in temps )} and that of the shell model'
        f' of Buyers {signed( csm[at[t]] for t in temps )}. At 298.15 K the'
        f' three differ by at most {pct( spread )}, less than Cp exceeds the'
        ' harmonic Cv of any (by thermal expansion and anharmonicity), so'
        ' the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table F-033 (melting point 1269 K). The entropy implies'
        ' phonon energies which differ from those of'
        f' {fn} by {signed( s[k] for k in ks )} at 100, 298.15 and 1000 K,'
        f' from those of phonondb by {signed( spd[k] for k in ks )} and from'
        ' those of the shell model of Buyers by'
        f' {signed( ssm[k] for k in ks )}, positive where the measured'
        ' entropy is lower.' )
    order = ', '.join( f'{br} at {k.split()[0]}' for k, v in measured.items()
                       for br, _, _ in v )
    d_txt = ', and for '.join(
        f'{lbl} {signed( x[2] for x in devs[k] )}' for lbl, k in (
            ( 'phonondb', 'phonondb' ), ( 'the shell model', 'buyers' ) ) )
    disp_comment = (
        'Phonon frequencies of NaF at room temperature measured by Buyers'
        ' 1967 (inelastic neutron scattering on a single crystal): those'
        ' along the symmetry directions given in the text of the publication'
        ' and the optical frequencies at Gamma extrapolated from the'
        ' measured branches (Table II), against the branches of the shell'
        f' model VI of the publication ({fn_buyers}) and of phonondb'
        f' ({fn_phonondb}). The measured branches are given in figures only,'
        ' and the 13 frequencies of Table V are off the symmetry directions.'
        f' The differences to the measured frequencies ({order}), with the'
        ' modes named by their polarisation relative to the wave vector, are'
        ' for {d_txt}. At (0.988,0.988,0), beyond K, the measured LA mode is'
        ' taken as the higher of the two modes polarised along the wave'
        f' vector (the lower is at {low_la["buyers"]:.2f} THz in the shell'
        f' model and {low_la["phonondb"]:.2f} THz in phonondb). The phonondb'
        ' calculation is made at its relaxed cell, with a lattice parameter'
        f' {smaller} smaller than measured, the shell model at a = 4.62 Aa.'
        ).replace( '{d_txt}', d_txt )
    msd2 = max( d['max_second_difference'] for x in b.values()
                for d in x.values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {msd2:.2f} THz, and the curves were checked by eye.' )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF and the measured phonon frequencies.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason_pdb )}
extra = true

[[datafile]]
file = "{fn_buyers}"
label = "shell model VI, Buyers 1967"
reason = {q( reason_sm )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "janaf_f033_naf"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "janaf_f033_naf_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "buyers1967_naf"

[[plot.data]]
literature = "buyers1967_naf_model"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_buyers}"

[[plot.data]]
literature = "togo_phonondb_mp682_naf"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of NaF is shown. The'
                     ' phonon frequencies measured by Buyers 1967 are in the'
                     ' plot of the phonon dispersion.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and Buyers 1967, the branches of the shell model and of phonondb, and
    # the data files with their spectra.
    b = bands()
    compare.export_validation( fn, validation( b ) )
    compare.export_datafile( fn_phonondb )
    compare.export_datafile( fn_buyers )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table F-033 (sodium fluoride)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1200 )
    origin = ( ' of crystalline NaF per mol of NaF, from 100 to'
               f' {T[-1]:g} K, from table F-033 of NIST-JANAF (melting point'
               ' 1269 K). An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_f033_naf', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_f033_naf_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    bref = ref( [ 'W.J.L.Buyers' ], 'Lattice dynamics of sodium fluoride',
                'Physical Review 153 (1967) 923-932', 1967,
                '10.1103/PhysRev.153.923' )
    series = []
    for k, v in measured.items():
        dn, xi = points[k]
        for br, f, err in v:
            sr = { 'temperature_K' : 293.0, 'direction' : dn, 'branch' : br,
                   'xi' : [ xi ], 'frequency_THz' : [ f ],
                   'frequency_err_THz' : [ err ] }
            if dn == 'Gamma':
                sr['method'] = 'neutron'
            series.append( sr )
    compare.export_literature(
        'buyers1967_naf', bref,
        'Phonon frequencies of a single crystal of NaF at room temperature'
        ' (taken as 293 K) measured by coherent inelastic neutron scattering'
        ' (time of flight, Chalk River), with their uncertainties: those'
        ' along the symmetry directions given in the text of the'
        ' publication (TA at (0,0,1), LO at (0,0,0.984), LA at (0,0,0.972),'
        ' TO at (0.488,0.488,0.488) and LA at (0.988,0.988,0) in units of'
        ' 2 pi/a, here along (xi,0,0), (xi,xi,xi) and (xi,xi,0)), and the'
        ' optical frequencies at Gamma extrapolated from the measured'
        ' branches (Table II). The measured branches are given in figures'
        ' only, and the frequencies of Table V are off the symmetry'
        ' directions. One series per branch and wave vector.', 'dispersion',
        series )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell, xi'
              ' in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors. At xi = 0 the limit along the direction (LO'
              ' split from TO).' )
    def bands_series( x ):
        return [ { 'direction' : dn, 'xi' : d['xi'],
                   'frequency_THz' : [ round( float( y ), 3 ) + 0.0
                                       for y in br ] }
                 for dn, d in x.items() for br in d['branches'] ]
    compare.export_literature(
        'buyers1967_naf_model', bref,
        'Phonon branches of NaF calculated from the parameters of the shell'
        ' model VI of Table III of the publication (fitted to the measured'
        f' dispersion), at a = {model["a"]} Aa, with which the model gives'
        ' the model frequencies of Table V, the calculation behind the'
        f' phonon spectra of {fn_buyers}' + along, 'dispersion',
        bands_series( b['buyers'] ), calculated = True )
    uuid = phonondb_url.rsplit( '/', 1 )[1]
    compare.export_literature(
        'togo_phonondb_mp682_naf', ref(
            [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
        'Phonon branches of NaF calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-682, {phonondb_url}, the same'
        f' calculation as the phonon spectra of {fn_phonondb}, at its relaxed'
        f' cell (a = {cell_phonondb():.4f} Aa)' + along, 'dispersion',
        bands_series( b['phonondb'] ), terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    frequencies()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
