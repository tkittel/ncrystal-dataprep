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


# Phonons of KF from shell model IV of W. Buhrer, Phys. Status Solidi 41
# (1970) 789 (Table 3), fitted there to the phonon frequencies measured at
# room temperature (Table 2), with ncdataprep.rocksalt (the form of Cowley
# et al. 1963 his model follows: short-range forces between the shells,
# both ions polarisable). The parameters are used as printed: B12 as given
# (not from the equilibrium condition), the polarisabilities from Aa^3 to
# units of v. Writes the VDOS per element and the msd of the model
# (output/vdos_shellmodel.txt, output/shellmodel.json, with its elastic
# constants and high-frequency dielectric constant). Also the helpers to
# name the modes of the model and of phonondb at the measured wave vectors,
# used by plots.py.

import csv
import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, rocksalt

# Wave vector at zeta = 1 (units of 2 pi/a) of the directions of Table 2.
directions = { '[00z]' : ( 0, 0, 1 ), '[zz0]' : ( 1, 1, 0 ),
               '[zzz]' : ( 1, 1, 1 ) }
BRANCHES = ( 'LO', 'TO', 'LA', 'TA' )
RAD = 2 * np.pi # 10^12 rad/s per THz

def rows( name ):
    f = matutils.subdir( 'input' ) / name
    with f.open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def model():
    # Model IV of Table 3 for rocksalt, at a0 of Table 1.
    t = { r['parameter'] : r['IV'] for r in rows( 'buhrer1970_table3.csv' ) }
    a = float( next( r['value'] for r in rows( 'buhrer1970_table1.csv' )
                     if r['quantity'].startswith( 'lattice' ) ) )
    v = a**3 / 4
    return { 'el1' : 'K', 'el2' : 'F', 'a' : a, 'A' : float( t['A12'] ),
             'B' : float( t['B12'] ), 'A1' : float( t['A11'] ),
             'B1' : float( t['B11'] ), 'A2' : float( t['A22'] ),
             'B2' : float( t['B22'] ), 'Z' : float( t['Z'] ),
             'alpha1' : float( t['alpha1'] ) / v, 'd1' : float( t['d1'] ),
             'alpha2' : float( t['alpha2'] ) / v, 'd2' : float( t['d2'] ),
             'm1' : NC.atomDB( 'K' ).averageMassAMU(),
             'm2' : NC.atomDB( 'F' ).averageMassAMU() }

def buhrer():
    # Measured frequencies of Table 2: list of dicts with direction, branch,
    # zeta, frequency and err (THz), and h (wave vector, units 2pi/a).
    out = []
    for r in rows( 'buhrer1970_table2.csv' ):
        z = float( r['zeta'] )
        for b in BRANCHES:
            x = r[b]
            if x:
                out.append( { 'direction' : r['direction'], 'branch' : b,
                              'zeta' : z, 'frequency' : float( x ) / RAD,
                              'err' : float( r[f'{b}_err'] ) / RAD,
                              'h' : np.array( directions[r['direction']],
                                              float ) * max( z, 1e-3 ) } )
    return out

def label( dn, f, v ):
    # Names of the six modes (frequencies f, eigenvectors v: rows cation xyz,
    # anion xyz) at a wave vector along direction dn, by their polarisation:
    # along the wave vector (L), across it (T, for [zz0] that along [001],
    # the one in the scattering plane of Buhrer), acoustic (A) the lower and
    # optic (O) the higher of each pair. Returns {name: index}.
    u = np.asarray( directions[dn], float )
    u /= np.linalg.norm( u )
    def weight( w ):
        return np.array( [ sum( abs( w @ v[3*i:3*i+3,j] )**2
                                for i in range( 2 ) ) for j in range( 6 ) ] )
    wl = weight( u )
    lng = sorted( np.argsort( wl )[-2:], key = lambda j: f[j] )
    out = { 'LA' : lng[0], 'LO' : lng[1] }
    rest = [ j for j in range( 6 ) if j not in lng ]
    if dn == '[zz0]':
        wt = weight( np.array( [ 0.0, 0.0, 1.0 ] ) )
        t1 = sorted( sorted( rest, key = lambda j: -wt[j] )[:2],
                     key = lambda j: f[j] )
        out.update( TA = t1[0], TO = t1[1] )
    else:
        t = sorted( rest, key = lambda j: f[j] )
        out.update( TA = t[0], TO = t[3] )
    return out

def at_points( fmodes, pts ):
    # Frequencies (THz) of the measured branches at the measured points, of
    # a calculation fmodes(hs) -> (frequencies, eigenvectors), hs in units
    # of 2pi/a of the cubic cell.
    f, v = fmodes( np.array( [ p['h'] for p in pts ] ) )
    return np.array( [ f[i][label( p['direction'], f[i], v[i] )[
        p['branch']]] for i, p in enumerate( pts ) ] )

def model_modes( p ):
    return lambda hs: rocksalt.modes( p, 2 * np.pi / p['a'] * hs )

def elastic( p, k = 0.005 ):
    # Elastic constants C11, C12, C44 (GPa) from the sound velocities along
    # [100] (LA: C11, TA: C44) and [110] (LA: (C11+C12+2C44)/2), at a wave
    # vector of k (1/Aa, no 2 pi), with the density of the masses of the
    # model.
    rho = 4 * ( p['m1'] + p['m2'] ) * 1.66053906660e-27 / ( 1e-10 * p['a'] )**3
    def vel( d ):
        d = np.asarray( d, dtype = float ) / np.linalg.norm( d )
        f, _ = rocksalt.modes( p, 2 * np.pi * k * d[None,:] )
        return f[0][:3] * 1e12 / ( k * 1e10 ) # m/s, sorted
    v100, v110 = vel( ( 1, 0, 0 ) ), vel( ( 1, 1, 0 ) )
    c11, c44 = rho * v100[2]**2, rho * v100[0]**2
    c12 = 2 * rho * v110[2]**2 - c11 - 2 * c44
    return [ round( float( x ) / 1e9, 2 ) for x in ( c11, c12, c44 ) ]

def eps_inf( p ):
    # High frequency dielectric constant of the point polarisabilities
    # (Clausius-Mossotti, alpha in units of v).
    x = 4 * np.pi / 3 * ( p['alpha1'] + p['alpha2'] )
    return ( 1 + 2 * x ) / ( 1 - x )

def main():
    p = model()
    pts = buhrer()
    calc = at_points( model_modes( p ), pts )
    meas = np.array( [ x['frequency'] for x in pts ] )
    se = RAD * np.sqrt( np.sum( ( calc - meas )**2 ) / ( len( pts ) - 11 ) )
    print( f'model IV against Table 2 ({len( pts )} modes): standard error'
           f' {se:.2f} x 10^12 rad/s (printed 1.35)' )
    rocksalt.write( p, 'shellmodel', 'KF from shell model IV of Buhrer 1970'
                    ' (fitted at room temperature)', matutils.subdir(
                        'input' ) / 'phonondb_mp-463_phonopy_params.yaml.xz',
                    rocksalt.symmetry_points( p['a'] ), n = 40 )
    f = matutils.subdir( 'output' ) / 'shellmodel.json'
    res = json.loads( f.read_text() )
    res.update( elastic_GPa = elastic( p ), eps_inf = round( eps_inf( p ),
                                                             4 ),
                standard_error = round( float( se ), 3 ) )
    f.write_text( json.dumps( res, indent = 1 ) + '\n' )

if __name__ == '__main__':
    main()
