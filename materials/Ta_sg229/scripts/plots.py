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
# VDOS of the candidates (proposed: the third-neighbour Born-von Karman
# model fitted here to the measured zone boundary phonons and the elastic
# constants of Katahara et al.; the same with those of Featherston and
# Neighbours; harmonic phonons of machine-learned potentials), their
# moments against those of the spectrum of Woods 1964 (as given by Sears
# and Shelley 1991), their phonon branches against the measured
# frequencies and sound velocities, heat capacity and entropy against
# NIST-JANAF, msd against Butt et al. 1988 and the model of Sears and
# Shelley, total cross sections against EXFOR, and the capture cross section
# of ENDF/B-VIII.0 against 1/v. Also the validation plots and data for
# ncrystal-datalib. Prints the numbers quoted in the README and the headers.

import functools
import re

import NCrystal as NC
import numpy as np
import produce
from produce import fn, mass, table

from ncdataprep import bvk, compare, matutils, phonons, plots

out = matutils.subdir( 'output' )
inp = matutils.subdir( 'input' )
res_dir = matutils.subdir( 'results' )
THZ = 4.135667696 # meV per THz

# Electronic heat capacity coefficient of Ta (Table II of Savrasov and
# Savrasov 1996, from Gschneidner 1964), and the range used for the
# validation plots (+-3%).
gamma = float( table( 'savrasov1996_table2.csv' )[0]['gamma_mJ_per_K2_mol']
               ) * 1e-3
gamma_range = [ 0.97 * gamma, 1.03 * gamma ]
savrasov_doi = '10.1103/PhysRevB.54.16487'

# Directions of the phonons, as named in ncrystal-datalib: q = xi times the
# vector (units 2pi/a), the largest xi, and the polarisations of the
# branches (eigenvectors by symmetry along each direction, T doubly
# degenerate). Along [xi,xi,0], T1 is polarised along [1,-1,0] (slope from
# c') and T2 along [0,0,1] (slope from c44).
directions = {
    'Gamma-H' : ( ( 1, 0, 0 ), 1.0,
                  ( ( 'L', ( 1, 0, 0 ) ), ( 'T', ( 0, 1, 0 ) ) ) ),
    'Gamma-N' : ( ( 1, 1, 0 ), 0.5,
                  ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                    ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-P-H' : ( ( 1, 1, 1 ), 1.0,
                    ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ) }

# The machine-learned potentials compared (output/mlip_<tag>), and their
# labels.
MLIP_ALL = { 'mace-omat-0' : 'MACE-OMAT-0',
             'sevennet-omat_5' : 'SevenNet-MF-ompa (OMat24 head)',
             'sevennet-ompa_4' : 'SevenNet-MF-ompa (MPA head)',
             'mace-mpa-0' : 'MACE-MPA-0', 'mattersim-5m' : 'MatterSim v1 5M',
             'mace-mp-0' : 'MACE-MP-0 medium', 'sevennet-0' : 'SevenNet-0',
             'chgnet' : 'CHGNet 0.3.0' }

lbl_bvk = compare.proposed( 'Born-von Karman fit (zone boundary, elastic'
                            ' constants of Katahara et al.)' )
lbl_fn = compare.candidate( 'Born-von Karman fit (elastic constants of'
                            ' Featherston and Neighbours)' )
lbl_mace = compare.candidate( 'MACE-OMAT-0 (machine-learned potential)' )
lbl_7net = compare.candidate( 'SevenNet-MF-ompa, OMat24 head' )

def files():
    # Label and path of each candidate data file.
    return [ ( lbl_bvk, res_dir / fn ),
             ( lbl_fn, out / fn.replace( '.ncmat', '_fn.ncmat' ) ),
             ( lbl_mace, out / fn.replace( '.ncmat', '_mace-omat-0.ncmat' ) ),
             ( lbl_7net,
               out / fn.replace( '.ncmat', '_sevennet-omat.ncmat' ) ) ]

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

def paren( v ):
    # Value and error of a number printed as 0.32(1).
    x, d = v.rstrip( ')' ).split( '(' )
    dec = len( x.split( '.' )[1] ) if '.' in x else 0
    return float( x ), float( d ) * 10.0**-dec

def butt():
    # B (Aa^2) at 293K and its error, from Table 1 of Butt et al.
    return paren( table( 'butt1988_table1.csv' )[0]['B_AA2'] )

def sears():
    # The row of Ta of Table 1 of Sears and Shelley, as floats.
    r = table( 'sears1991_tables.csv' )[0]
    return { k : float( v ) for k, v in r.items()
             if k not in ( 'element', 'B293_model', 'B293_measured' ) }

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15 with
    # their Table 1 (Ta), with f_-1 + (pi^2/3) alpha y^2 below y = 0.2.
    r = sears()
    y = np.asarray( T, dtype = float ) / r['T_m_K']
    J = np.where( y < 0.2, r['f_m1'] + np.pi**2 / 3 * r['alpha'] * y**2,
                  2 * r['f_m2'] * y + 1 / ( 6 * y ) - r['f_2']
                  / ( 360 * y**3 ) )
    return 39.904 * J / ( r['M'] * r['nu_m_THz'] ) / ( 8 * np.pi**2 )

def moments( E, g ):
    # Coefficients of Sears and Shelley of a VDOS (E in eV, g normalised):
    # nu_m (THz, the largest energy with g above 1e-4 of its largest
    # value), f_-2, f_-1, f_2 (moments of x^n, x = E/E_m) and alpha (f(x) =
    # alpha x^2, from the moment of x^-2 of the lowest 5% of x as 3 alpha
    # times its width).
    em = E[g > 1e-4 * g.max()].max()
    k = E > 0
    x, f = E[k] / em, g[k] * em
    mom = { n : np.trapezoid( f * x**n, x ) for n in ( -2, -1, 2 ) }
    lo = x <= 0.05
    alpha = np.trapezoid( f[lo] / x[lo]**2, x[lo] ) / x[lo].max()
    return { 'nu_m' : 1e3 * em / THZ, 'f_m2' : mom[-2], 'f_m1' : mom[-1],
             'f_2' : mom[2], 'alpha' : alpha }

def mlip_curves():
    # VDOS (E in eV, g normalised) of each machine-learned potential, from
    # the curves of scripts/phonons.py as a data file would hold them.
    res = {}
    for tag in MLIP_ALL:
        res[tag] = compare.full_curve( *phonons.ncmat_vdos(
            out / f'vdos_{tag}.txt' ) )
    return res

def print_moments( cs ):
    # Printed: the coefficients of Sears and Shelley of the candidates and
    # of all potentials against those of the spectrum of Woods.
    s = sears()
    keys = ( 'nu_m', 'f_m2', 'f_m1', 'f_2', 'alpha' )
    print( 'Sears and Shelley (spectrum of Woods 1964): nu_m, f_-2, f_-1,'
           ' f_2, alpha:', ' '.join( f'{s[k if k != "nu_m" else "nu_m_THz"]}'
                                     for k in keys ) )
    rows = [ ( lbl, E, g ) for lbl, ( E, g ), *_ in cs ]
    rows += [ ( MLIP_ALL[t], *c ) for t, c in mlip_curves().items() ]
    for lbl, E, g in rows:
        m = moments( E, g )
        ref = { k : s[k if k != 'nu_m' else 'nu_m_THz'] for k in keys }
        # <E^-2> and <E^-1> against those of Woods (in absolute units)
        em2 = m['f_m2'] / m['nu_m']**2 / ( ref['f_m2'] / ref['nu_m']**2 )
        em1 = m['f_m1'] / m['nu_m'] / ( ref['f_m1'] / ref['nu_m'] )
        e2 = m['f_2'] * m['nu_m']**2 / ( ref['f_2'] * ref['nu_m']**2 )
        print( f'{lbl}: ' + ' '.join( f'{k} {m[k]:.3f}' for k in keys )
               + f'; <E^-2> {100 * ( em2 - 1 ):+.1f}%, <E^-1>'
               f' {100 * ( em1 - 1 ):+.1f}%, <E^2> {100 * ( e2 - 1 ):+.1f}%'
               ' against Woods' )

def plot_structures( plt ):
    new = NC.load( f'{res_dir / fn};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    cs = [ ( 'data file, COD 1541266 (Mueller 1977, a=3.30256)', new, '-' ),
           ( 'COD 9008552 (Wyckoff 1963, a=3.3058)', cif( 'cod_9008552.cif' ),
             '--' ),
           ( 'mp-50 (DFT, a=3.3098)', cif( 'mp-50.cif' ), ':' ) ]
    wl = np.linspace( 0.5, 6.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in cs:
        xs = m.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        print( f'{lbl}: density {m.info.density:.4f} g/cm3' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ta at 293.15 K, structures compared' )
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
        print( f'{lbl}: largest energy {1e3 * E[g > 1e-4 * g.max()].max():.2f}'
               ' meV, <E^-2>^-1/2, <E^-1>^-1, <E>: '
               + ' '.join( f'{1e3 * x:.2f}' for x in m ) + ' meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 25 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'vdos.svg' )
    # Share of the msd at 293K from below the first point of the grid of the
    # proposal (NCrystal extends the curve as E^2 there).
    info = NC.createInfo( str( res_dir / fn ) )
    e0 = info.dyninfos[0].vdosOrigEgrid()[0]
    E, g = cs[0][1]
    k = E > 0
    w = g[k] / E[k] / np.tanh( E[k] / ( 2 * compare.KB * 293.15 ) )
    print( f'proposal: grid from {1e3 * e0:.3f} meV, carrying'
           f' {100 * np.trapezoid( w[E[k] <= e0], E[k][E[k] <= e0] ) / np.trapezoid( w, E[k] ):.2f}%' # noqa: E501
           ' of the msd at 293.15K' )

def plot_heat( plt, cs ):
    # Cv and S of the candidates against NIST-JANAF (Cp - gamma T, S - gamma
    # T), and their ratios. Printed: the ratios at some temperatures.
    Tj, cpj, sj = compare.janaf( 'Ta-002', 1.0, 1000 )
    T = np.geomspace( 5, 1000, 200 )
    fig, axs = plt.subplots( 2, 2, figsize = ( 7.2, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, _, _, cvf, sf ), st in styled( cs ):
        axs[0, 0].plot( T, [ cvf( t ) for t in T ], label = lbl, **st )
        axs[0, 1].plot( T, [ sf( t ) for t in T ], **st )
        rc = np.array( [ cvf( t ) for t in Tj ] ) / ( cpj - gamma * Tj ) - 1
        rs = np.array( [ sf( t ) for t in Tj ] ) / ( sj - gamma * Tj ) - 1
        axs[1, 0].plot( Tj, 100 * rc, **st )
        axs[1, 1].plot( Tj, 100 * rs, **st )
        print( f'{lbl}: Cv/(Cp-gamma T)-1 and S/(S-gamma T)-1 against'
               ' NIST-JANAF at', ' '.join(
                   f'{t:g}K {100 * c:+.1f}%/{100 * s:+.1f}%'
                   for t, c, s in zip( Tj, rc, rs, strict = True )
                   if t in ( 100, 200, 298.15, 500, 1000 ) ) )
    lbl = compare.measured( 'NIST-JANAF Ta-002 (evaluation), minus gamma T' )
    axs[0, 0].plot( Tj, cpj - gamma * Tj, 'ko', ms = 3, label = lbl )
    axs[0, 1].plot( Tj, sj - gamma * Tj, 'ko', ms = 3 )
    for ax in axs[1]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.set_ylim( -10, 10 )
        ax.set_xlabel( 'Temperature [K]' )
    axs[0, 0].set_xscale( 'log' )
    axs[0, 0].set_ylabel( 'Cv [J/(K mol)]' )
    axs[0, 1].set_ylabel( 'S [J/(K mol)]' )
    axs[1, 0].set_ylabel( 'Cv against Cp - gamma T [%]' )
    axs[1, 1].set_ylabel( 'S against S - gamma T [%]' )
    fig.legend( *axs[0, 0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )
    th = compare.debye_from_entropy( Tj, sj, gamma )
    print( 'NIST-JANAF: Debye temperature from the entropy at', ' '.join(
        f'{t:g}K {x:.1f}K' for t, x in zip( Tj, th, strict = True )
        if t in ( 100, 200, 298.15, 500, 1000 ) ) )
    for lbl, _, _, _, sf in cs:
        thc = compare.debye_from_entropy( Tj, [ sf( t ) for t in Tj ] )
        print( f'{lbl}: Debye temperature from the entropy at 100, 298.15,'
               ' 1000K', ' '.join( f'{x:.1f}K' for t, x in zip(
                   Tj, thc, strict = True ) if t in ( 100, 298.15, 1000 ) ) )

def plot_msd( plt, cs ):
    T = np.linspace( 2, 1000, 120 )
    b, db = butt()
    m_b = b / ( 8 * np.pi**2 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _, msd, _, _ ), st in styled( cs ):
        ax.plot( T, [ msd( t ) for t in T ], label = lbl, **st )
        m = msd( 293 )
        print( f'{lbl}: msd at 20, 100, 293.15, 1000K', ' '.join(
            f'{msd( t ):.5f}' for t in ( 20, 100, 293.15, 1000 ) ),
               f'Aa^2, B(293.15K) {8 * np.pi**2 * msd( 293.15 ):.3f} Aa^2,'
               f' at 293K {100 * ( m / m_b - 1 ):+.1f}% against Butt et al.'
               f' ({( m - m_b ) / ( db / ( 8 * np.pi**2 ) ):+.1f} sigma),'
               f' {100 * ( m / sears_msd( 293 ) - 1 ):+.1f}% against Sears'
               ' and Shelley' )
    hb2 = 1e20 * bvk.HBAR**2 / ( 2 * mass * bvk.AMU ) / ( 1e3 * bvk.MEV )
    for tag, ( E, g ) in mlip_curves().items():
        # msd = hbar^2/(2M) int g(E)/E coth(E/2kT) dE (E in eV)
        k = E > 0
        msd = hb2 * np.trapezoid( g[k] / E[k] / np.tanh(
            E[k] / ( 2 * compare.KB * 293.0 ) ), E[k] )
        print( f'{MLIP_ALL[tag]}: msd at 293K {msd:.5f} Aa^2,'
               f' {100 * ( msd / m_b - 1 ):+.0f}% against Butt et al.' )
    ax.errorbar( [ 293 ], [ m_b ], [ db / ( 8 * np.pi**2 ) ], fmt = 'ko',
                 ms = 4, label = compare.measured( 'Butt et al. 1988 (B, 293'
                                                   ' K)' ) )
    ts = np.array( [ 20, 50, 100, 200, 293, 500, 800, 1000 ] )
    ax.plot( ts, sears_msd( ts ), 'ks', ms = 4, mfc = 'none',
             label = 'Sears and Shelley 1991 from the spectrum of Woods 1964'
             ' (calculated)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 1000 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    print( f'Sears and Shelley: msd at 20, 293, 1000K {sears_msd( 20 ):.5f}'
           f' {sears_msd( 293 ):.5f} {sears_msd( 1000 ):.5f} Aa^2; Butt et'
           f' al. {m_b:.5f}({db / ( 8 * np.pi**2 ):.5f}) Aa^2' )

def bvk_branches( elastic, name, xi ):
    # Energies (meV) of the branches of a fit along a direction at xi:
    # {label: array}, hbar sqrt(e.D.e) for the polarisations of directions
    # (eigenvectors by symmetry, checked).
    v, _, pol = directions[name]
    rs, phis = bvk.neighbours( produce.shells( produce.fit( elastic ) ) )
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
def mlip_phonopy( tag ):
    return phonons.load( out / f'mlip_{tag}' / 'phonopy_params.yaml.xz' )

def mlip_branches( tag, name, xi ):
    # As bvk_branches, for the force constants of a potential: E^2 = e.D.e,
    # the sum over modes of |e.v|^2 E_mode^2, checked to be an eigenvalue
    # beyond xi = 0.02. The cartesian axes of phonopy are along the cube
    # edges (cell of scripts/mlip.py).
    v, _, pol = directions[name]
    ph = mlip_phonopy( tag )
    qred = np.outer( xi, v ) @ ph.primitive.cell.T / produce.a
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
    # Label and function (direction, xi) -> branches (meV) of each candidate.
    return [ ( lbl_bvk, lambda n, x: bvk_branches( 'Katahara', n, x ) ),
             ( lbl_fn, lambda n, x: bvk_branches( 'Featherston', n, x ) ),
             ( lbl_mace, lambda n, x: mlip_branches( 'mace-omat-0', n, x ) ),
             ( lbl_7net, lambda n, x: mlip_branches( 'sevennet-omat_5', n,
                                                    x ) ) ]

def measured_points():
    # Frequencies (THz) of Table I of Savrasov and Savrasov: {(point,
    # branch): (experiment, theory)}, and where they lie: direction, xi and
    # the branch label of directions.
    pos = { ( 'H', 'LT' ) : ( 'Gamma-H', 1.0, ( 'L', ) ),
            ( 'N', 'L' ) : ( 'Gamma-N', 0.5, ( 'L', ) ),
            ( 'N', 'T1' ) : ( 'Gamma-N', 0.5, ( 'T1', ) ),
            ( 'N', 'T2' ) : ( 'Gamma-N', 0.5, ( 'T2', ) ) }
    return { ( r['point'], r['branch'] ) : ( float( r['exp_THz'] ),
                                             float( r['theory_THz'] ),
                                             pos[ r['point'], r['branch'] ] )
             for r in table( 'savrasov1996_table1.csv' ) }

def sound_velocities( elastic ):
    # Sound velocities (m/s) from elastic constants (GPa), by direction and
    # branch as in directions.
    r = next( r for r in table( 'thompson2015_elastic.csv' )
              if r['source'].startswith( elastic ) )
    c11, c12, c44 = ( 1e9 * float( r[k] )
                      for k in ( 'c11_GPa', 'c12_GPa', 'c44_GPa' ) )
    rho = 2 * mass * bvk.AMU / ( produce.a * 1e-10 )**3
    v = lambda c: float( np.sqrt( c / rho ) ) # noqa: E731
    return { ( 'Gamma-H', 'L' ) : v( c11 ), ( 'Gamma-H', 'T' ) : v( c44 ),
             ( 'Gamma-N', 'L' ) : v( ( c11 + c12 + 2 * c44 ) / 2 ),
             ( 'Gamma-N', 'T1' ) : v( ( c11 - c12 ) / 2 ),
             ( 'Gamma-N', 'T2' ) : v( c44 ),
             ( 'Gamma-P-H', 'L' ) : v( ( c11 + 2 * c12 + 4 * c44 ) / 3 ),
             ( 'Gamma-P-H', 'T' ) : v( ( c11 - c12 + c44 ) / 3 ) }

def plot_dispersion( plt ):
    # Branches of the candidates against the measured frequencies at H and
    # N and the sound velocities of the elastic constants of Katahara et al.
    # Printed: the frequencies at H, N, P and the elastic constants of the
    # candidates and of all potentials.
    pts = measured_points()
    models = dispersion_models()
    sv = sound_velocities( 'Katahara' )
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.2 ), sharey = True,
                             layout = 'constrained', width_ratios = (
                                 1.0, 0.6, 1.0 ) )
    for ax, ( name, ( vec, xmax, _ ) ) in zip( axs, directions.items(),
                                               strict = True ):
        xi = np.linspace( 0, xmax, 201 )
        for ( lbl, f ), st in zip( models, compare.styles(
                [ m[0] for m in models ] ), strict = True ):
            for i, y in enumerate( f( name, xi ).values() ):
                ax.plot( xi, y / THZ, label = lbl if i == 0 else None,
                         **{ **st, 'lw' : min( st.get( 'lw', 1 ), 1.2 ) } )
        first = True
        for e, t, ( d, x, _ ) in pts.values():
            if d == name:
                ax.plot( [ x ], [ e ], 'ko', ms = 4, label = compare.measured(
                    'zone boundary (Landolt-Boernstein, as in Savrasov and'
                    ' Savrasov 1996)' ) if first and name == 'Gamma-H'
                    else None )
                ax.plot( [ x ], [ t ], 'kx', ms = 4, label = (
                    'LDA of Savrasov and Savrasov 1996 (calculated)' )
                    if first and name == 'Gamma-H' else None )
                first = False
        k = 2 * np.pi * np.linalg.norm( vec ) / ( produce.a * 1e-10 )
        for ( d, b ), v in sv.items():
            if d == name:
                x = np.array( [ 0, 0.15 * xmax ] )
                ax.plot( x, v * k * x / ( 2 * np.pi ) / 1e12, 'k-', lw = 2.5,
                         alpha = 0.4, label = compare.measured(
                             'sound velocities, Katahara et al. 1976' )
                         if name == 'Gamma-H' and b == 'L' else None )
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi (cubic cell)' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 6 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 6.5 )
    plots.save( fig, 'dispersion.svg' )
    allm = models + [ ( MLIP_ALL[t], lambda n, x, t = t: mlip_branches(
        t, n, x ) ) for t in MLIP_ALL if t not in ( 'mace-omat-0',
                                                     'sevennet-omat_5' ) ]
    for lbl, f in allm:
        sym = { k : f( n, np.array( [ x ] ) ) for k, n, x in (
            ( 'H', 'Gamma-H', 1.0 ), ( 'N', 'Gamma-N', 0.5 ),
            ( 'P', 'Gamma-P-H', 0.5 ) ) }
        dev = [ sym[p][b[0] if p == 'N' else 'L'][0] / THZ / e - 1
                for ( p, _ ), ( e, _, ( _, _, b ) ) in pts.items() ]
        c11, c12, c44 = elastic( f )
        print( f'{lbl}: H {sym["H"]["L"][0] / THZ:.3f}, N L/T1/T2 '
               + '/'.join( f'{sym["N"][b][0] / THZ:.3f}' for b in (
                   'L', 'T1', 'T2' ) ) + f', P {sym["P"]["L"][0] / THZ:.3f}'
               ' THz; against the measured H, N L, T1, T2 '
               + ' '.join( f'{100 * d:+.1f}%' for d in dev )
               + f' (mean abs {100 * np.mean( np.abs( dev ) ):.1f}%);'
               f' c11 {c11:.0f} c12 {c12:.0f} c44 {c44:.0f} GPa' )

def elastic( f ):
    # Elastic constants c11, c12, c44 (GPa) of a model (function (direction,
    # xi) -> branches in meV) from the slopes of its branches at xi=0.01
    # (0.01 is within the range where the potentials' force constants of a
    # 6x6x6 supercell interpolate smoothly).
    rho = 2 * mass * bvk.AMU / ( produce.a * 1e-10 )**3
    xi = 0.01
    def c( name, b ):
        k = 2 * np.pi * xi * np.linalg.norm( directions[name][0] ) / (
            produce.a * 1e-10 )
        E = f( name, np.array( [ xi ] ) )[b][0] * bvk.MEV
        return rho * ( E / bvk.HBAR / k )**2 / 1e9
    c11, c44, cp = c( 'Gamma-H', 'L' ), c( 'Gamma-H', 'T' ), \
        c( 'Gamma-N', 'T1' )
    return c11, c11 - 2 * cp, c44

def print_fits():
    # Printed: the force constants of the two fits (N/m).
    for el in ( 'Katahara', 'Featherston' ):
        p = produce.fit( el )
        print( f'fit with the elastic constants of {el}: '
               + ' '.join( f'{s}{c} {v:.2f}' for ( s, c ), v in zip(
                   produce.PARAMS, p, strict = True ) ) + ' N/m' )

def bragg():
    # Printed: Bragg cross sections of the candidates against the proposal
    # at 293.15, 20 and 1000K, at 0.6, 1, 2 and 4Aa.
    wl = np.array( [ 0.6, 1.0, 2.0, 4.0 ] )
    for t in ( 293.15, 20, 1000 ):
        ref = NC.load( f'{res_dir / fn};temp={t}K;comp=bragg' )
        r0 = ref.scatter.xsect( wl = wl )
        for lbl, f in files():
            m = NC.load( f'{f};temp={t}K;comp=bragg' )
            print( f'{lbl}: Bragg at {t}K and 0.6, 1, 2, 4Aa against the'
                   ' proposal', ' '.join(
                       f'{100 * ( x / y - 1 ):+.1f}%' for x, y in zip(
                           m.scatter.xsect( wl = wl ), r0, strict = True ) ) )
    # Bragg at 293K with the msd of Butt et al. (B=0.32), against the proposal
    b, _ = butt()
    c = NC.NCMATComposer( str( res_dir / fn ) )
    c.set_dyninfo_msd( 'Ta', msd = b / ( 8 * np.pi**2 ), temperature = 293.15 )
    m = NC.directMultiCreate( c.create_ncmat(), 'temp=293.15K;comp=bragg' )
    ref = NC.load( f'{res_dir / fn};temp=293.15K;comp=bragg' )
    print( 'Bragg at 293.15K with the msd of Butt et al., against the'
           ' proposal at 0.6, 1, 2, 4Aa', ' '.join(
               f'{100 * ( x / y - 1 ):+.2f}%' for x, y in zip(
                   m.scatter.xsect( wl = wl ), ref.scatter.xsect( wl = wl ),
                   strict = True ) ) )

def endf_capture( E ):
    # Capture cross section (barn) of 181Ta at 0K from the resolved
    # resonance parameters of ENDF/B-VIII.0 (input/, l=0, multi-level
    # Breit-Wigner, whose capture is the sum of single-level terms), with
    # Gamma_n(E) = Gamma_n(|E_r|) sqrt(E/|E_r|).
    rows = table( 'endf8_ta181_resonances.csv' )
    head = ' '.join( ( inp / 'endf8_ta181_resonances.csv' ).read_text()
                     .replace( '#', ' ' ).split() )
    spin = float( re.search( r'Target spin ([0-9.]+),', head ).group( 1 ) )
    awri = float( re.search( r'AWRI ([0-9]+\.[0-9]+)', head ).group( 1 ) )
    E = np.asarray( E, dtype = float )
    k = 2.196771e-3 * awri / ( awri + 1 ) * np.sqrt( E ) # 1/(1e-12 cm)
    s = np.zeros_like( E )
    for r in rows:
        er, j = float( r['ER'] ), float( r['AJ'] )
        gn = float( r['GN'] ) * np.sqrt( E / abs( er ) )
        gg = float( r['GG'] )
        g = ( 2 * j + 1 ) / ( 2 * ( 2 * spin + 1 ) )
        s += np.pi / k**2 * g * gn * gg / ( ( E - er )**2
                                            + ( gn + gg )**2 / 4 )
    return s

def plot_absorption( plt ):
    # The capture cross section of ENDF/B-VIII.0 against the 1/v absorption
    # of NCrystal. Printed: the ratio at some energies, and where it passes
    # 1, 2, 5 and 10%.
    m = NC.load( f'{res_dir / fn};temp=293.15K' )
    E = np.geomspace( 1e-3, 3.0, 800 )
    a_nc = m.absorption.xsect( wl = NC.ekin2wl( E ) )
    s = endf_capture( E )
    r = s / a_nc - 1
    a0 = m.absorption.xsect( wl = NC.ekin2wl( 0.0253 ) )
    print( f'ENDF/B-VIII.0 capture at 0.0253 eV {endf_capture( 0.0253 ):.2f}'
           f' barn, NCrystal {a0:.2f} barn' )
    for e in ( 0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0 ):
        print( f'capture ENDF/NCrystal - 1 at {e:g} eV:'
               f' {100 * ( endf_capture( e ) / m.absorption.xsect( wl = NC.ekin2wl( e ) ) - 1 ):+.2f}%' ) # noqa: E501
    r0 = r - r[0]
    for x in ( 0.01, 0.02, 0.05, 0.1 ):
        print( f'capture of ENDF/B-VIII.0 departs from 1/v by {100 * x:g}%'
               f' (relative to 1 meV) at {np.interp( x, r0, E ):.3f} eV' )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    ax.plot( E, 100 * r, 'k-', lw = 1.5 )
    ax.axhline( 0, color = 'k', lw = 0.5 )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Capture of ENDF/B-VIII.0\nagainst 1/v of NCrystal [%]' )
    ax.set_ylim( -2, 50 )
    ax.set_xlim( E[0], 1.5 )
    plots.save( fig, 'absorption.svg' )

# EXFOR sets compared, with their labels and whether shown by default on
# the website.
EXFOR = { '11634005' : 'Schmunk et al. 1960', '30123002' : 'Adib et al. 1967',
          '12183002' : 'Evans 1955', '31575002' : 'Meaze et al. 2006',
          '23614002' : 'Endo et al. 2024', '12169002' : 'Christensen 1953',
          '31550004' : 'Kim et al. 2004', '40152002' : 'Antonov et al. 1978' }

def plot_xs( plt ):
    # Total cross sections of the candidates at 293.15K against EXFOR, and
    # the ratio to the proposal, of polycrystals and without Bragg
    # scattering. Printed: the parts of the proposal at some wavelengths, and
    # the data against the proposal (and with the capture of ENDF/B-VIII.0
    # in place of 1/v).
    E = np.geomspace( 1e-3, 1.0, 600 )
    wl = NC.ekin2wl( E )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained', height_ratios = (
                                 1.0, 0.7 ) )
    ref = { cfg : compare.total_xs( NC.load(
        f'{res_dir / fn};temp=293.15K{cfg}' ), wl ) for cfg in ( '',
                                                                ';bragg=0' ) }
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
    m = NC.load( f'{res_dir / fn};temp=293.15K' )
    marks = iter( 'so^vDP<>' )
    for sub, name in EXFOR.items():
        Ex, x, _ = compare.exfor( sub )
        k = Ex <= 1.0
        if not k.any():
            continue
        axs[0].plot( Ex[k], x[k], next( marks ), color = 'k', ms = 3,
                     mfc = 'none', label = compare.measured(
                         f'{name} (EXFOR {sub})' ) )
        nc = compare.total_xs( m, NC.ekin2wl( Ex[k] ) )
        corr = nc - m.absorption.xsect( wl = NC.ekin2wl( Ex[k] ) ) \
            + endf_capture( Ex[k] )
        r, rc = x[k] / nc, x[k] / corr
        for lo, hi in ( ( 0, 0.0047 ), ( 0.0047, 0.1 ), ( 0.1, 0.3 ),
                        ( 0.3, 1.0 ) ):
            s = ( Ex[k] >= lo ) & ( Ex[k] < hi )
            if s.any():
                print( f'{name} ({sub}): against the proposal at {lo:g} to'
                       f' {hi:g} eV: median {np.median( r[s] ):.3f}'
                       f' ({r[s].min():.2f} to {r[s].max():.2f}, {s.sum()}'
                       f' points), with the capture of ENDF/B-VIII.0'
                       f' {np.median( rc[s] ):.3f}' )
    axs[0].set_title( 'At 293.15K, polycrystal (faint: without Bragg'
                      ' scattering)', loc = 'left', fontsize = 9 )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Against the proposal [%]' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( E[0], E[-1] )
    axs[1].set_ylim( -6, 6 )
    plots.save( fig, 'xs.svg' )
    for w in ( 1.0, 1.8, 4.0, 6.0 ):
        parts = { c : NC.load( f'{res_dir / fn};temp=293.15K;comp={c}'
                               ).scatter.xsect( wl = w )
                  for c in ( 'inelas', 'bragg', 'elas' ) }
        print( f'proposal at 293.15K and {w}Aa: inelastic'
               f' {parts["inelas"]:.3f}, Bragg {parts["bragg"]:.3f},'
               f' incoherent elastic {parts["elas"] - parts["bragg"]:.3f},'
               f' absorption {m.absorption.xsect( wl = w ):.3f} barn' )

def r4( y ):
    return [ float( f'{v:.4g}' ) for v in y ]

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

VALIDATION = '''\
# Validation of Ta_sg229.ncmat against measured total cross sections, the
# Debye-Waller factor and phonon frequencies, elastic constants, and evaluated
# heat capacities and entropies.

[[datafile]]
file = "Ta_sg229_mace-omat-0.ncmat"
label = "MACE-OMAT-0 (machine-learned potential)"
reason = "Harmonic phonons of the universal machine-learned potential \
MACE-OMAT-0 at the measured cell: zone boundary frequencies within 5% of the \
measured ones, but transverse acoustic branches far too soft (c44 = 33 GPa \
against 82 to 87 GPa measured), so the mean squared displacement at 293 K is \
41% above the one of Butt et al. 1988 (Bragg cross section 12% below that of \
Ta_sg229.ncmat at 1 Aa wavelength, 23% at 0.6 Aa) and the entropy 5.5% above \
NIST-JANAF at 298 K. The seven other potentials tried give mean squared \
displacements 37 to 155% above the one of Butt et al."

[[datafile]]
file = "Ta_sg229_sevennet-omat.ncmat"
label = "SevenNet-MF-ompa (OMat24 head)"
reason = "Harmonic phonons of the universal machine-learned potential \
SevenNet-MF-ompa (OMat24 head): as MACE-OMAT-0, mean squared displacement at \
293 K 40% above the one of Butt et al. 1988 (c44 = 42 GPa against 82 to 87 \
GPa measured)."
extra = true

[[datafile]]
file = "Ta_sg229_fn.ncmat"
label = "fit with the elastic constants of Featherston and Neighbours"
reason = "The force constant model of Ta_sg229.ncmat fitted with the elastic \
constants of Featherston and Neighbours 1963 (c44 = 87.4 GPa) in place of \
those of Katahara et al. 1976 (82.5 GPa): mean squared displacement 1.2% \
lower, Bragg cross section within 0.8% of that of Ta_sg229.ncmat, a measure \
of how much the choice of elastic constants matters."
extra = true

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0", "temp=20K"]
comment = "Absorption is most of the cross section of tantalum (20.6 barn at \
25 meV), Bragg scattering most of the rest: at 1 Aa wavelength inelastic \
scattering is 1.5 barn of the total 17.3 barn, so the phonon spectra change \
the total by at most 0.3%, through the Bragg peaks. Below 0.1 eV, Schmunk et \
al. 1960 are 4% and Evans 1955 2.6% below the curve (median). Above 0.1 eV \
the measurements rise above the curve, by 5 to 10% from 0.3 to 1 eV: NCrystal \
takes absorption as 1/v, while the resonances of 181Ta (the first at 4.28 eV) \
make the capture cross section of ENDF/B-VIII.0 1% higher at 0.05 eV, 2% at \
0.1 eV, 5% at 0.2 eV, 16% at 0.5 eV and 42% at 1 eV. With that capture in \
place of 1/v, Evans 1955 and Christensen 1953 agree within 0.5% from 0.3 to 1 \
eV. On request: Kim et al. 2004, Meaze et al. 2006 (few points), and Adib et \
al. 1967, 12 to 15% above the curve below 0.1 eV. Not shown: Endo et al. 2024 \
(EXFOR 23614002, too large for this repository, 1 to 2% below the curve with \
the capture of ENDF/B-VIII.0 from 0.1 to 1 eV) and Antonov et al. 1978 (EXFOR \
40152002, one value at 25.3 meV extrapolated from ultracold neutrons, 17% \
below)."
xmin = 1e-3
xmax = 1

[[plot.data]]
exfor = "11634005"

[[plot.data]]
exfor = "12183002"

[[plot.data]]
exfor = "12169002"

[[plot.data]]
exfor = "31550004"
extra = true

[[plot.data]]
exfor = "31575002"
extra = true

[[plot.data]]
exfor = "30123002"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "NIST-JANAF is an evaluation of calorimetry. The electronic part \
gamma T is subtracted with gamma = 5.84 mJ/(K^2 mol) (from Gschneidner 1964, \
as listed by Savrasov and Savrasov 1996), the value at low temperatures. \
Ta_sg229.ncmat is 0.2% above at 100 K and 2.7% at 298 K. At higher \
temperatures the harmonic Cv is further above Cp - gamma T (12.6% at 1000 K): \
a constant gamma removes too much there, as the electronic heat capacity of \
tantalum does not grow in proportion to the temperature, so these points do \
not test the phonons."
xmin = 10
xmax = 1000

[[plot.data]]
literature = "janaf_ta002_ta_cp"
gamma = [{gamma_lo}, {gamma_hi}]
gamma_reference = "{gamma_ref}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
Ta_sg229.ncmat is 4.8% below NIST-JANAF at 100 K, 1.1% below at 298 K and \
2.0% above at 1000 K: the Debye temperatures from the evaluated entropy rise \
from 229 K at 100 K to 251 K at 1000 K (likely as a constant gamma \
overestimates the electronic entropy when hot), while those of the curve stay \
at 238 K. The machine-learned potentials (MACE-OMAT-0, and SevenNet-MF-ompa on \
request) are 5 to 10% above from 100 to 1000 K, with Debye temperatures of \
213 K."
xmin = 20
xmax = 1000

[[plot.data]]
literature = "janaf_ta002_ta_entropy"
gamma = [{gamma_lo}, {gamma_hi}]
gamma_reference = "{gamma_ref}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "B = 0.32(1) Aa^2 at 293 K, recommended by Butt et al. 1988 from \
one X-ray diffraction study, is 2.2% above Ta_sg229.ncmat (0.7 standard \
deviations), as is the model of Sears and Shelley 1991 made from the phonon \
spectrum of Woods 1964 (force constants fitted to the whole dispersion \
measured at 296 K). The machine-learned potential MACE-OMAT-0 gives 41% more, \
from too soft transverse acoustic phonons. One harmonic spectrum is used at \
all temperatures, so the msd at high temperatures, where the phonons soften, \
is likely too low."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_ta"
element = "Ta"

[[plot.data]]
literature = "sears1991_ta"
element = "Ta"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of tantalum was found: the one \
of Woods 1964 is calculated from force constants fitted to the measured \
dispersion, and its numbers are not openly available."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-H", "Gamma-N", "Gamma-P-H"]
direction_vectors = {{ "Gamma-H" = [1, 0, 0], "Gamma-N" = [1, 1, 0], \
"Gamma-P-H" = [1, 1, 1] }}
comment = "The whole dispersion measured by Woods 1964 at 296 K is not openly \
available: shown are its frequencies at the zone boundary points H and N (as \
listed by Savrasov and Savrasov 1996 from Landolt-Boernstein), which, with \
the elastic constants of Katahara et al. 1976 (sound velocities on request), \
fix the seven force constants of the model of Ta_sg229.ncmat. Woods found \
that only long-range forces reproduce the whole dispersion, so between these \
points the model is an interpolation. MACE-OMAT-0 (on request) is within 5% \
at the zone boundary, but its transverse acoustic branches are far too soft. \
xi is along [xi,0,0], [xi,xi,0] and [xi,xi,xi] in reciprocal units of the \
cubic cell (H at xi=1, N at 0.5, P at 0.5)."
max_shown = 11
max_shown_reason = "The four measured frequencies and the seven branches of \
the model of Ta_sg229.ncmat."

[[plot.data]]
literature = "savrasov1996_ta"

[[plot.data]]
literature = "katahara1976_ta"
extra = true

[[plot.data]]
literature = "ncrystal_dataprep_bvk_ta"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.01 in xi, smooth by construction."
branch_reason = "Branches are labelled by their polarisation, fixed by \
symmetry along each direction (checked as eigenvectors of the dynamical \
matrix): L along the wave vector, T (two equal branches) across it, and along \
[xi,xi,0] T1 along [1,-1,0] and T2 along [0,0,1], as in Savrasov and Savrasov \
1996."
vdos_of_cfg = ""

[[plot.data]]
literature = "ncrystal_dataprep_maceomat_ta"
line = true
line_reason = "Each branch is computed from the force constants at steps of \
0.01 in xi, checked on the plot to be smooth."
branch_reason = "Branches are labelled by their polarisation, fixed by \
symmetry along each direction (checked as eigenvectors of the dynamical \
matrix): L along the wave vector, T (two equal branches) across it, and along \
[xi,xi,0] T1 along [1,-1,0] and T2 along [0,0,1], as in Savrasov and Savrasov \
1996."
vdos_of_datafile = "Ta_sg229_mace-omat-0.ncmat"
extra = true
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data files of the other candidates.
    compare.export_validation( fn, VALIDATION.format(
        gamma_lo = f'{gamma_range[0]:.3e}', gamma_hi = f'{gamma_range[1]:.3e}',
        gamma_ref = savrasov_doi ) )
    for f in ( 'Ta_sg229_fn.ncmat', 'Ta_sg229_mace-omat-0.ncmat',
               'Ta_sg229_sevennet-omat.ncmat' ):
        compare.export_datafile( f )
    T, cp, S = compare.janaf( 'Ta-002' )
    k = ( T >= 100 ) & ( T <= 1000 )
    janaf_ref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables,'
                     ' Fourth Edition, table Ta-002 (tantalum, crystal)',
                     'Journal of Physical and Chemical Reference Data,'
                     ' Monograph 9 (1998)', 1998, '10.18434/T42S31' )
    compare.export_literature(
        'janaf_ta002_ta_cp', janaf_ref,
        'Heat capacity Cp of tantalum from 100 to 1000 K, from table Ta-002'
        ' of NIST-JANAF. An evaluation of calorimetry, so shown as'
        ' calculated.', 'heat_capacity',
        [ { 'temperatures_K' : T[k], 'cp_J_per_K_mol' : cp[k] } ],
        calculated = True )
    compare.export_literature(
        'janaf_ta002_ta_entropy', janaf_ref,
        'Entropy of tantalum from 100 to 1000 K, from table Ta-002 of'
        ' NIST-JANAF (S(298.15 K) = 41.471 J/(K mol)). An evaluation of'
        ' calorimetry, so shown as calculated.', 'entropy',
        [ { 'temperatures_K' : T[k], 's_J_per_K_mol' : S[k] } ],
        calculated = True )
    b, db = butt()
    compare.export_literature(
        'butt1988_ta', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature factors'
                            ' of cubic elements', 'Acta Crystallographica A44'
                            ' (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of tantalum at 293 K, the value recommended in'
        ' Table 1 of the publication, from one diffraction measurement'
        ' (Behr, Keppler, Steyrer, Metzger and Peisl 1983, Table 2).',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b ],
                              'b_err_AA2' : [ db ] } ] )
    ts = np.array( [ 10, 20, 50, 77, 100, 150, 200, 293, 400, 600, 800,
                     1000 ], dtype = float )
    s = sears()
    compare.export_literature(
        'sears1991_ta', ref( [ 'V.F.Sears', 'S.A.Shelley' ], 'Debye-Waller'
                             ' factor for elemental crystals', 'Acta'
                             ' Crystallographica A47 (1991) 441-446', 1991,
                             '10.1107/S0108767391002970' ),
        'Debye-Waller factor B of tantalum from the model of the publication'
        ' (eqs. 14 and 15, with f_-1 below T = 0.2 T_m), with the'
        f' coefficients of its Table 1 for Ta (nu_m {s["nu_m_THz"]} THz, T_m'
        f' {s["T_m_K"]:g} K, alpha {s["alpha"]}, f_-2 {s["f_m2"]}, f_-1'
        f' {s["f_m1"]}, f_2 {s["f_2"]}), obtained from the phonon density of'
        ' states of A. D. B. Woods, Physical Review 136 (1964) A781 (from'
        ' force constants fitted to the phonon dispersion measured at 296 K).'
        ' Calculated from these coefficients at the temperatures given (B ='
        ' 0.32 Aa^2 at 293 K, as in Table 2 of the publication).',
        'debye_waller_b', [ { 'temperatures_K' : ts, 'b_AA2' : r4(
            8 * np.pi**2 * sears_msd( ts ) ) } ], calculated = True )
    sav_ref = ref( [ 'S.Y.Savrasov', 'D.Y.Savrasov' ], 'Electron-phonon'
                   ' interactions and related physical properties of metals'
                   ' from linear-response theory', 'Physical Review B 54'
                   ' (1996) 16487-16501', 1996, savrasov_doi )
    pts = measured_points()
    ser = [ { 'temperature_K' : 296.0, 'direction' : d, 'branch' : b,
              'xi' : [ x ], 'frequency_THz' : [ e ] }
            for ( e, _, ( d, x, bs ) ) in pts.values() for b in bs ]
    compare.export_literature(
        'savrasov1996_ta', sav_ref,
        'Phonon frequencies of tantalum at the zone boundary points H'
        ' (xi = 1 along [xi,0,0], where L and T are equal: labelled L) and'
        ' N (xi = 0.5 along'
        ' [xi,xi,0], branches L, T1 polarised along [1,-1,0] and T2 along'
        ' [0,0,1]), measured by inelastic neutron scattering, as listed in'
        ' Table I of the publication from Landolt-Boernstein New Series'
        ' III/13a (1981), which compiles them from the measurements of A. D.'
        ' B. Woods, Physical Review 136 (1964) A781, at 296 K. xi in'
        ' reciprocal units of the cubic cell.', 'dispersion', ser )
    sv = sound_velocities( 'Katahara' )
    compare.export_literature(
        'katahara1976_ta', ref( [ 'K.W.Katahara', 'M.H.Manghnani',
                                  'E.S.Fisher' ], 'Pressure derivatives of'
                                ' the elastic moduli of niobium and tantalum',
                                'Journal of Applied Physics 47 (1976)'
                                ' 434-439', 1976, '10.1063/1.322666' ),
        'Sound velocities of tantalum along [xi,0,0], [xi,xi,0] (T1'
        ' polarised along [1,-1,0], T2 along [0,0,1]) and [xi,xi,xi],'
        ' calculated here from the elastic constants c11, c12, c44 = 266,'
        ' 161.1, 82.5 GPa measured by ultrasound, as quoted by A. P.'
        ' Thompson et al., Journal of Computational Physics 285 (2015) 316'
        ' (temperature not stated there), and the density of the cell of'
        ' Mueller 1977 (a = 3.30256 Aa).', 'sound_velocity',
        [ { 'direction' : d, 'branch' : b, 'velocity_m_per_s' : round( v ),
            'method' : 'elastic constants' } for ( d, b ), v in sv.items() ] )
    models = dispersion_models()
    own = ref( [ 'NCrystal developers' ], 'Born-von Karman model of tantalum'
               ' fitted to measured phonon frequencies and elastic constants,'
               ' for Ta_sg229.ncmat', 'ncrystal-dataprep (materials/Ta_sg229)',
               2026, url = 'https://github.com/tkittel/ncrystal-dataprep/blob/'
               'HEAD/materials/Ta_sg229/README.md#own-calculation' )
    compare.export_literature(
        'ncrystal_dataprep_bvk_ta', own,
        'Phonon branches of tantalum from the third-neighbour Born-von Karman'
        ' model (seven force constants) fitted exactly to the frequencies at'
        ' H and N of Table I of Savrasov and Savrasov 1996 (from'
        ' Landolt-Boernstein III/13a) and the elastic constants of Katahara'
        ' et al. 1976 (as quoted by Thompson et al. 2015), the model behind'
        ' the VDOS of Ta_sg229.ncmat, along [xi,0,0], [xi,xi,0] and'
        ' [xi,xi,xi] in reciprocal units of the cubic cell, at steps of 0.01'
        ' in xi. How it was done: the section Own calculation of the'
        ' reference.', 'dispersion', branches( models[0][1], 296.0 ),
        calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )
    compare.export_literature(
        'ncrystal_dataprep_maceomat_ta', ref(
            [ 'NCrystal developers' ], 'Phonons of tantalum from the'
            ' machine-learned potential MACE-OMAT-0, for comparison with'
            ' Ta_sg229.ncmat', 'ncrystal-dataprep (materials/Ta_sg229)', 2026,
            url = 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
            'materials/Ta_sg229/README.md#own-calculation' ),
        'Phonon branches of tantalum calculated with phonopy from the'
        ' harmonic force constants of the machine-learned potential'
        ' MACE-OMAT-0 at a = 3.30256 Aa (finite displacements in a 6x6x6'
        ' supercell of the cubic cell), along [xi,0,0], [xi,xi,0] and'
        ' [xi,xi,xi] in reciprocal units of the cubic cell, at steps of 0.01'
        ' in xi. How it was done: the section Own calculation of the'
        ' reference.', 'dispersion', branches( models[2][1] ),
        calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )

def main():
    plt = plots.plt()
    cs = curves()
    print_fits()
    plot_structures( plt )
    plot_vdos( plt, cs )
    print_moments( cs )
    plot_heat( plt, cs )
    plot_msd( plt, cs )
    plot_dispersion( plt )
    bragg()
    plot_absorption( plt )
    plot_xs( plt )
    datalib()

if __name__ == '__main__':
    main()
