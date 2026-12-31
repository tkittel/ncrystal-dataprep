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


# The seventh-neighbour Born-von Karman model of Powell, Martel and Woods
# 1977 (Table 9, 296 K), from which the VDOS curve of the data file was
# calculated (Landolt-Boernstein figure), recalculated from its force
# constants: branches against the frequencies measured at 296 K (Table 8),
# elastic constants and Debye temperatures against Featherston and
# Neighbours 1963 (Table IV, 0 to 300 K), and the VDOS on a 128^3 mesh
# (output/vdos_powell.txt, output/powell.json) against the curve of the
# data file. Also used by plots.py (branches and numbers).

import csv
import json

import numpy as np

from ncdataprep import bvk, compare, matutils, plots

fn = 'Mo_sg229.ncmat'
a = 3.1473 # Aa, cell of the data file
mass = 95.95 # NCrystal's mass of natural Mo
THZ = 4.135667696 # meV per THz
# Directions: wave vector at xi = 1 (units 2pi/a), largest xi, branches with
# their polarisation.
directions = {
    'Gamma-H' : ( ( 1, 0, 0 ), 1.0,
                  ( ( 'L', ( 1, 0, 0 ) ), ( 'T', ( 0, 1, 0 ) ) ) ),
    'Gamma-N' : ( ( 1, 1, 0 ), 0.5,
                  ( ( 'L', ( 1, 1, 0 ) ), ( 'T1', ( 1, -1, 0 ) ),
                    ( 'T2', ( 0, 0, 1 ) ) ) ),
    'Gamma-P-H' : ( ( 1, 1, 1 ), 1.0,
                    ( ( 'L', ( 1, 1, 1 ) ), ( 'T', ( 1, -1, 0 ) ) ) ) }
# Columns of Table 8: direction and branch of directions (Sigma3 is the
# branch polarised along [001], Sigma4 along [1-10], by the frequencies at
# N).
BRANCHES = { ( '[z00]', 'Delta1' ) : ( 'Gamma-H', 'L' ),
             ( '[z00]', 'Delta5' ) : ( 'Gamma-H', 'T' ),
             ( '[zz0]', 'Sigma1' ) : ( 'Gamma-N', 'L' ),
             ( '[zz0]', 'Sigma4' ) : ( 'Gamma-N', 'T1' ),
             ( '[zz0]', 'Sigma3' ) : ( 'Gamma-N', 'T2' ),
             ( '[zzz]', 'Lambda1(F1)' ) : ( 'Gamma-P-H', 'L' ),
             ( '[zzz]', 'Lambda3(F3)' ) : ( 'Gamma-P-H', 'T' ) }
# Neighbour of each shell of Table 9 (units a/2) and the components of its
# constants alpha, beta, gamma, delta.
SHELLS = { '(111)a/2' : ( 1, 1, 1 ), '(200)a/2' : ( 2, 0, 0 ),
           '(220)a/2' : ( 2, 2, 0 ), '(311)a/2' : ( 3, 1, 1 ),
           '(222)a/2' : ( 2, 2, 2 ), '(400)a/2' : ( 4, 0, 0 ),
           '(133)a/2' : ( 1, 3, 3 ) }

def table( name ):
    # Rows of a CSV table in input/ (comment lines starting with #).
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def shells():
    # Force constant matrices (N/m) of Table 9.
    c = {}
    for r in table( 'powell1977_table9_mo.csv' ):
        c.setdefault( r['neighbour'], {} )[r['component']] = float(
            r['value_N_per_m'] )
    return [ bvk.shell( SHELLS[n], **v ) for n, v in c.items() ]

def branches( name, xi ):
    # Energies (meV) of the branches along a direction at xi: {label:
    # array}, hbar sqrt(e.D.e) for the polarisations of directions
    # (eigenvectors by symmetry, checked).
    v, _, pol = directions[name]
    rs, phis = bvk.neighbours( shells() )
    q = np.outer( xi, v )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( mass * bvk.AMU )
    res = {}
    for lbl, p in pol:
        e = np.array( p, dtype = float ) / np.linalg.norm( p )
        De = D @ e
        lam = De @ e
        assert np.allclose( De, np.outer( lam, e ),
                            atol = 1e-9 * np.abs( D ).max() )
        res[lbl] = bvk.HBAR * np.sqrt( np.clip( lam, 0, None ) ) / bvk.MEV
    return res

def measured_points():
    # Modes of Table 8: list of (direction, branch, xi, frequency, error),
    # frequencies in THz, branches as in directions.
    return [ ( *BRANCHES[r['direction'], r['branch']], float( r['xi'] ),
               float( r['frequency_THz'] ), float( r['err_THz'] ) )
             for r in table( 'powell1977_table8.csv' ) ]

def deviations():
    # Relative deviations of the model from Table 8, (calc - measured) /
    # error, and the keys (direction, branch) of the points.
    pts = measured_points()
    calc = np.array( [ branches( d, np.array( [ x ] ) )[b][0] / THZ
                       for d, b, x, _, _ in pts ] )
    nu = np.array( [ p[3] for p in pts ] )
    err = np.array( [ p[4] for p in pts ] )
    return calc / nu - 1, ( calc - nu ) / err, [ p[:2] for p in pts ]

def featherston( t ):
    # c11, c12, c44 (GPa) of Table IV of Featherston and Neighbours at t (K).
    r = next( r for r in table( 'featherston1963_table4.csv' )
              if float( r['T_K'] ) == t )
    return tuple( 100 * float( r[k] ) for k in ( 'C11', 'C12',
                                                 'rhoV2sq_C44' ) )

def rho():
    return 2 * mass * bvk.AMU / ( a * 1e-10 )**3

def elastic():
    # c11, c12, c44 (GPa) of the model from its slopes at xi = 1e-4 along
    # [100] (L, T) and [110] (T1).
    xi = np.array( [ 1e-4 ] )
    def c( name, b ):
        k = 2 * np.pi * xi[0] * np.linalg.norm( directions[name][0] ) / (
            a * 1e-10 )
        E = branches( name, xi )[b][0] * bvk.MEV
        return rho() * ( E / bvk.HBAR / k )**2 / 1e9
    c11, c44 = c( 'Gamma-H', 'L' ), c( 'Gamma-H', 'T' )
    return c11, c11 - 2 * c( 'Gamma-N', 'T1' ), c44

def sound_velocities( c ):
    # Sound velocities (m/s) from c11, c12, c44 (GPa), by direction and
    # branch as in directions.
    c11, c12, c44 = 1e9 * np.asarray( c, dtype = float )
    v = lambda c: float( np.sqrt( c / rho() ) ) # noqa: E731
    return { ( 'Gamma-H', 'L' ) : v( c11 ), ( 'Gamma-H', 'T' ) : v( c44 ),
             ( 'Gamma-N', 'L' ) : v( ( c11 + c12 + 2 * c44 ) / 2 ),
             ( 'Gamma-N', 'T1' ) : v( ( c11 - c12 ) / 2 ),
             ( 'Gamma-N', 'T2' ) : v( c44 ),
             ( 'Gamma-P-H', 'L' ) : v( ( c11 + 2 * c12 + 4 * c44 ) / 3 ),
             ( 'Gamma-P-H', 'T' ) : v( ( c11 - c12 + c44 ) / 3 ) }

def debye_limit( c ):
    # Debye temperature (K) of c11, c12, c44 (GPa), averaging 1/v^3 over
    # directions (Christoffel), at the cell of the data file.
    c11, c12, c44 = 1e9 * np.asarray( c, dtype = float )
    d = np.random.default_rng( 1 ).normal( size = ( 20000, 3 ) )
    d /= np.linalg.norm( d, axis = 1 )[:, None]
    G = np.einsum( 'ni,nj->nij', d, d ) * ( c12 + c44 )
    for i in range( 3 ):
        G[:, i, i] = ( c11 - c44 ) * d[:, i]**2 + c44
    v = np.sqrt( np.linalg.eigvalsh( G ) / rho() )
    vm = np.mean( ( v**-3 ).mean( axis = 1 ) )**( -1 / 3 )
    nd = 2 / ( a * 1e-10 )**3
    return bvk.HBAR * vm * ( 6 * np.pi**2 * nd )**( 1 / 3 ) / bvk.KB

def numbers():
    # Deviations from Table 8 per branch and in all, elastic constants and
    # Debye temperatures.
    rel, chi, keys = deviations()
    per = {}
    for k in dict.fromkeys( keys ):
        s = np.array( [ x == k for x in keys ] )
        per[' '.join( k )] = { 'n' : int( s.sum() ),
                               'mean' : float( rel[s].mean() ),
                               'rms' : float( np.sqrt( ( rel[s]**2 ).mean() ) ),
                               'chi2' : float( ( chi[s]**2 ).mean() ) }
    c = elastic()
    return { 'modes' : len( rel ), 'mean' : float( rel.mean() ),
             'rms' : float( np.sqrt( ( rel**2 ).mean() ) ),
             'chi2' : float( ( chi**2 ).mean() ), 'branches' : per,
             'elastic_GPa' : [ round( x, 1 ) for x in c ],
             'debye_elastic_K' : round( debye_limit( c ), 1 ),
             'featherston' : { t : { 'elastic_GPa' : featherston( t ),
                                     'debye_K' : round( debye_limit(
                                         featherston( t ) ), 1 ) }
                               for t in ( 0, 300 ) } }

def plot_dispersion( plt ):
    # Branches of the model against Table 8 and the sound velocities of
    # Featherston and Neighbours at 300 K.
    pts = measured_points()
    sv = sound_velocities( featherston( 300 ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.8 ), sharey = True,
                             layout = 'constrained', width_ratios = (
                                 1.0, 0.6, 1.0 ) )
    lbl = compare.old( 'Born-von Karman model of Powell et al. 1977'
                       ' (Table 9), source of the VDOS curve' )
    for ax, ( name, ( vec, xmax, _ ) ) in zip( axs, directions.items(),
                                               strict = True ):
        xi = np.linspace( 0, xmax, 201 )
        for i, y in enumerate( branches( name, xi ).values() ):
            ax.plot( xi, y / THZ, label = lbl if i == 0 else None,
                     **compare.style( lbl ) )
        sel = [ p for p in pts if p[0] == name ]
        ax.errorbar( [ p[2] for p in sel ], [ p[3] for p in sel ],
                     [ p[4] for p in sel ], fmt = 'ko', ms = 3,
                     label = compare.measured( 'Powell et al. 1977, Table 8,'
                                               ' 296 K' )
                     if name == 'Gamma-H' else None )
        k = 2 * np.pi * np.linalg.norm( vec ) / ( a * 1e-10 )
        for ( d, b ), v in sv.items():
            if d == name:
                x = np.array( [ 0, 0.15 * xmax ] )
                ax.plot( x, v * k * x / ( 2 * np.pi ) / 1e12, 'k-', lw = 2.5,
                         alpha = 0.4, label = compare.measured(
                             'sound velocities, Featherston and Neighbours'
                             ' 1963, 300 K' )
                         if name == 'Gamma-H' and b == 'L' else None )
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, xmax )
        ax.set_xlabel( 'xi (cubic cell)' )
    axs[0].set_ylabel( 'Phonon frequency [THz]' )
    axs[0].set_ylim( 0, 9 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 1, frameon = False, fontsize = 6.5 )
    plots.save( fig, 'dispersion.svg' )

def main():
    plt = plots.plt()
    plot_dispersion( plt )
    res = numbers()
    Ew = bvk.mesh_energies( shells(), mass, 'bcc', 128, 16, 4 )
    E, g = bvk.curve( Ew )
    out = matutils.subdir( 'output' )
    out.mkdir( exist_ok = True )
    np.savetxt( out / 'vdos_powell.txt', np.c_[ E, g ], fmt = '%.6g',
                header = 'VDOS of the Born-von Karman model of Powell et al.'
                ' 1977 (Table 9), 128^3 mesh: energy (eV), density (1/eV)' )
    res['msd_293K'] = float( bvk.msd( Ew, mass, 293.0 ) )
    res['msd_20K'] = float( bvk.msd( Ew, mass, 20.0 ) )
    x, h = bvk.vdos( Ew, 0.05 )
    res['mean_energy_meV'] = float( 1e3 * np.sum( x * h ) / np.sum( h ) )
    res['theta0_K'] = float( compare.theta0( x, h ) )
    ( out / 'powell.json' ).write_text( json.dumps( res, indent = 1 )
                                        + '\n' )
    print( json.dumps( res, indent = 1 ) )

if __name__ == '__main__':
    main()
