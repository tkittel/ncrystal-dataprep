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


# Phonons of KBr from a shell model (ncdataprep.rocksalt, the form of Cowley,
# Cochran, Brockhouse and Woods, Phys. Rev. 131 (1963) 1030) fitted here to
# the phonon frequencies of KBr measured at 90 K by Woods, Brockhouse, Cowley
# and Cochran, Phys. Rev. 131 (1963) 1025 (their Table III), and to the high
# frequency dielectric constant at 2 K of Lowndes and Martin 1969. Writes the
# fitted parameters and residuals (output/shellmodel_fit.json), and the VDOS
# per element and the msd of the model (output/vdos_shellmodel.txt,
# output/shellmodel.json). Also the helpers to name the modes of the model
# and of phonondb at the measured wave vectors, used by plots.py.

import csv
import functools
import json

import numpy as np
from scipy.optimize import least_squares

from ncdataprep import matutils, rocksalt

# The cell of the data file (room temperature): the model is fitted at it.
a = 6.6

# Wave vector at reduced wave vector 1 (units of 2 pi/a) of each direction,
# and the factor from the printed length s = aq/2pi to the coordinate z.
directions = { '00z' : ( ( 0, 0, 1 ), 1.0 ), 'zz0' : ( ( 1, 1, 0 ),
                                                    np.sqrt( 2 ) ),
               'zzz' : ( ( 1, 1, 1 ), np.sqrt( 3 ) ) }
# Exact symmetry points for the rounded lengths printed at X and L.
exact = { ( 'zz0', 1.41 ) : 1.0, ( 'zzz', 0.87 ) : 0.5 }

def woods():
    # Measured frequencies of Table III: list of dicts with direction,
    # branch, s, z, frequency, err, star, and h (wave vector, units 2pi/a).
    f = matutils.subdir( 'input' ) / 'woods1963_table3.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )
    out = []
    for r in rows:
        dn, s = r['direction'], float( r['s'] )
        h, fac = directions[dn]
        z = exact.get( ( dn, s ), s / fac )
        out.append( { 'direction' : dn, 'branch' : r['branch'], 's' : s,
                      'z' : round( z, 4 ),
                      'frequency' : float( r['frequency_THz'] ),
                      'err' : float( r['err_THz'] ),
                      'star' : r['star'] == '1',
                      'h' : np.array( h, float ) * max( z, 1e-3 ) } )
    return out

def unique( pts ):
    # The measured points without the repeats marked with an asterisk (the
    # same mode on more than one branch: Gamma, X).
    seen, out = set(), []
    for p in pts:
        k = ( p['frequency'], p['err'], round( float( np.linalg.norm(
            p['h'] ) ), 3 ) if p['z'] > 0.01 else 0.0 )
        if p['star'] and k in seen:
            continue
        seen.add( k )
        out.append( p )
    return out

def label( dn, f, v ):
    # Names of the six modes (frequencies f, eigenvectors v: rows cation xyz,
    # anion xyz) at a wave vector along direction dn, by their polarisation,
    # which is pure along the symmetry directions of the rock salt structure:
    # along the wave vector (L), and across it (T, for [zz0] that along
    # [001], as measured by Woods et al., T2 that along [1-10]), acoustic (A)
    # the lower and optic (O) the higher of each pair. Returns {name: index}
    # with TA and TO for one of the two degenerate transverse modes along
    # [00z] and [zzz].
    u = np.asarray( directions[dn][0], float )
    u /= np.linalg.norm( u )
    def weight( w ):
        return np.array( [ sum( abs( w @ v[3*i:3*i+3,j] )**2
                                for i in range( 2 ) ) for j in range( 6 ) ] )
    wl = weight( u )
    lng = sorted( np.argsort( wl )[-2:], key = lambda j: f[j] )
    out = { 'LA' : lng[0], 'LO' : lng[1] }
    rest = [ j for j in range( 6 ) if j not in lng ]
    if dn == 'zz0':
        wt = weight( np.array( [ 0.0, 0.0, 1.0 ] ) )
        t1 = sorted( sorted( rest, key = lambda j: -wt[j] )[:2],
                     key = lambda j: f[j] )
        t2 = sorted( ( j for j in rest if j not in t1 ), key = lambda j: f[j] )
        out.update( TA = t1[0], TO = t1[1], TA2 = t2[0], TO2 = t2[1] )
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

@functools.cache
def _ewald( a, q, d, n ):
    return _ewald0( a, np.frombuffer( q ).reshape( -1, 3 ),
                    np.frombuffer( d ), n )

_ewald0 = rocksalt.ewald
def _ewald_cached( a, qs, d, n = 4 ):
    return _ewald( a, np.ascontiguousarray( qs, float ).tobytes(),
                   np.ascontiguousarray( d, float ).tobytes(), n )

masses = { 'm1' : 39.0983, 'm2' : 79.904 }
names = ( 'A', 'B', 'A2', 'B2', 'Z', 'alpha1', 'd1', 'alpha2', 'd2' )

def model_of( x ):
    return dict( el1 = 'K', el2 = 'Br', a = a, A1 = 0.0, B1 = 0.0,
                 **dict( zip( names, ( float( y ) for y in x ),
                              strict = True ) ), **masses )

def model_modes( p ):
    return lambda hs: rocksalt.modes( p, 2 * np.pi / a * hs )

def eps_inf( p ):
    # High frequency dielectric constant of the point polarisabilities
    # (Clausius-Mossotti, alpha in units of v).
    x = 4 * np.pi / 3 * ( p['alpha1'] + p['alpha2'] )
    return ( 1 + 2 * x ) / ( 1 - x )

def lowndes():
    f = matutils.subdir( 'input' ) / 'lowndes1969_kbr.csv'
    with f.open() as fh:
        return { int( r['T_K'] ) : r for r in csv.DictReader(
            line for line in fh if not line.startswith( '#' ) ) }

def fit():
    pts = unique( woods() )
    meas = np.array( [ p['frequency'] for p in pts ] )
    err = np.array( [ p['err'] for p in pts ] )
    ei = float( lowndes()[2]['eps_inf'] )
    def resid( x ):
        p = model_of( x )
        return np.append( ( at_points( model_modes( p ), pts ) - meas ) / err,
                          ( eps_inf( p ) - ei ) / ( 0.005 * ei ) )
    x0 = np.array( [ 10.0, -1.0, 0.3, -0.05, 0.9, 0.01, 0.01, 0.06, 0.15 ] )
    lo = [ 0, -5, -2, -2, 0.5, 0, -1, 0, -1 ]
    hi = [ 40, 5, 5, 2, 1.2, 0.05, 1, 0.15, 1 ]
    rocksalt.ewald = _ewald_cached
    try:
        r = least_squares( resid, x0, bounds = ( lo, hi ), x_scale = 'jac',
                           max_nfev = 400 )
    finally:
        rocksalt.ewald = _ewald0
    p = model_of( r.x )
    calc = at_points( model_modes( p ), pts )
    dev = calc / meas - 1
    return p, { 'points' : len( pts ), 'chi2_per_point' : float(
        np.sum( ( ( calc - meas ) / err )**2 ) / len( pts ) ),
                'mean_deviation' : float( dev.mean() ),
                'rms_deviation' : float( np.sqrt( np.mean( dev**2 ) ) ),
                'max_deviation' : float( dev[np.argmax( np.abs( dev ) )] ),
                'eps_inf' : eps_inf( p ), 'nfev' : int( r.nfev ),
                'status' : int( r.status ) }

def main():
    p, res = fit()
    print( 'fitted:', { k : round( p[k], 4 ) for k in names } )
    print( 'fit:', res )
    out = matutils.subdir( 'output', create = True )
    ( out / 'shellmodel_fit.json' ).write_text( json.dumps(
        { 'model' : p, 'fit' : res }, indent = 1 ) + '\n' )
    qs = rocksalt.symmetry_points( a )
    rocksalt.write( p, 'shellmodel', 'KBr from a shell model fitted to the'
                    ' phonon frequencies of Woods et al. 1963 (90 K)',
                    matutils.subdir( 'input' )
                    / 'phonondb_mp-23251_phonopy_params.yaml.xz', qs, n = 36 )

if __name__ == '__main__':
    main()
