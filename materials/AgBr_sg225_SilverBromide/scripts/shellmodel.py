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


# Phonons of AgBr from a shell model (ncdataprep.rocksalt, the form of Cowley,
# Cochran, Brockhouse and Woods, Phys. Rev. 131 (1963) 1030, without the
# quadrupolar and rotational terms of the model of Dorner et al.) fitted here
# to the phonon frequencies of AgBr measured at 85 K by Dorner, von der Osten
# and Buhrer, J. Phys. C 9 (1976) 723 (their Table 1, along [xi00], [xixi0]
# and [xixixi]), and to the high frequency dielectric constant of Lowndes and
# Martin 1969. Writes the fitted parameters and residuals
# (output/shellmodel_fit.json), and the VDOS per element and the msd of the
# model (output/vdos_shellmodel.txt, output/shellmodel.json). Also the
# helpers to name the modes of the model and of phonopy at the measured wave
# vectors, used by plots.py.

import csv
import functools
import json

import numpy as np
from scipy.optimize import least_squares

from ncdataprep import matutils, rocksalt

# The cell of the data file (room temperature): the model is fitted at it.
a = 5.7745

# Per direction of Table 1 of Dorner et al.: the wave vector at xi (units of
# 2 pi/a) is start + xi * step, the unit vector along the line (for L), and
# the polarisation of the T1 modes (None where the two transverse modes are
# degenerate).
directions = {
    'xi00' : ( ( 0, 0, 0 ), ( 1, 0, 0 ), ( 1, 0, 0 ), None ),
    'xixi0' : ( ( 0, 0, 0 ), ( 1, 1, 0 ), ( 1, 1, 0 ), ( 0, 0, 1 ) ),
    'xixixi' : ( ( 0, 0, 0 ), ( 1, 1, 1 ), ( 1, 1, 1 ), None ),
    '1xi0' : ( ( 1, 0, 0 ), ( 0, 1, 0 ), ( 0, 1, 0 ), ( 0, 0, 1 ) ) }
# Directions used in the fit (along [1xi0] the polarisations mix).
fitted = ( 'xi00', 'xixi0', 'xixixi' )

def dorner():
    # Measured frequencies of Table 1: list of dicts with direction, branch,
    # xi, frequency, err, and h (wave vector, units 2pi/a, slightly off
    # Gamma at xi=0 for the LO modes).
    f = matutils.subdir( 'input' ) / 'dorner1976_table1.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )
    out = []
    for r in rows:
        dn, xi = r['direction'], float( r['xi'] )
        h0, step, _, _ = directions[dn]
        out.append( { 'direction' : dn, 'branch' : r['branch'], 'xi' : xi,
                      'frequency' : float( r['frequency_THz'] ),
                      'err' : float( r['err_THz'] ),
                      'h' : np.array( h0, float ) + np.array( step, float )
                      * max( xi, 1e-3 ) } )
    return out

def unique( pts ):
    # The measured points with each mode once: the zone centre modes only
    # along [xi00], X only along [xi00] (it is also the end of [xixi0] and
    # both ends of [1xi0]).
    out = []
    for p in pts:
        if p['xi'] < 1e-6 and p['direction'] != 'xi00':
            continue
        if p['direction'] == 'xixi0' and p['xi'] > 0.999:
            continue
        if p['direction'] == '1xi0' and ( p['xi'] < 1e-6 or p['xi'] > 0.999 ):
            continue
        out.append( p )
    return out

def _unit( v ):
    v = np.asarray( v, float )
    return v / np.linalg.norm( v )

def label( dn, f, v ):
    # Names of the six modes (frequencies f, eigenvectors v: rows cation xyz,
    # anion xyz) at a wave vector of direction dn, by their polarisation:
    # along the line (L), along the T1 polarisation (T1), and the rest (T2),
    # acoustic (A) the lower and optic (O) the higher of each pair. Where the
    # transverse modes are degenerate, TA and TO name one of each pair.
    # Returns {name: index}.
    _, _, u, t1 = directions[dn]
    def weight( w ):
        w = _unit( w )
        return np.array( [ sum( abs( w @ v[3*i:3*i+3,j] )**2
                                for i in range( 2 ) ) for j in range( 6 ) ] )
    wl = weight( u )
    lng = sorted( np.argsort( wl )[-2:], key = lambda j: f[j] )
    out = { 'LA' : lng[0], 'LO' : lng[1] }
    rest = [ j for j in range( 6 ) if j not in lng ]
    if t1 is not None:
        wt = weight( t1 )
        a1 = sorted( sorted( rest, key = lambda j: -wt[j] )[:2],
                     key = lambda j: f[j] )
        a2 = sorted( ( j for j in rest if j not in a1 ), key = lambda j: f[j] )
        out.update( T1A = a1[0], T1O = a1[1], T2A = a2[0], T2O = a2[1] )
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

masses = { 'm1' : 107.8682, 'm2' : 79.904 }
names = ( 'A', 'B', 'A2', 'B2', 'Z', 'alpha1', 'd1', 'alpha2', 'd2' )

def model_of( x ):
    return dict( el1 = 'Ag', el2 = 'Br', a = a, A1 = 0.0, B1 = 0.0,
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
    f = matutils.subdir( 'input' ) / 'lowndes1969_agbr.csv'
    with f.open() as fh:
        return { int( r['T_K'] ) : r for r in csv.DictReader(
            line for line in fh if not line.startswith( '#' ) ) }

def fit_points():
    return [ p for p in unique( dorner() ) if p['direction'] in fitted ]

def fit():
    pts = fit_points()
    meas = np.array( [ p['frequency'] for p in pts ] )
    err = np.array( [ p['err'] for p in pts ] )
    ei = float( lowndes()[2]['eps_inf'] )
    def resid( x ):
        p = model_of( x )
        return np.append( ( at_points( model_modes( p ), pts ) - meas ) / err,
                          ( eps_inf( p ) - ei ) / ( 0.01 * ei ) )
    x0 = np.array( [ 11.0, -1.5, 2.0, -0.2, 0.9, 0.02, -0.04, 0.06, 0.1 ] )
    lo = [ 0, -5, -2, -3, 0.5, 0, -1, 0, -1 ]
    hi = [ 40, 5, 6, 3, 1.2, 0.2, 1, 0.2, 1 ]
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
    rocksalt.write( p, 'shellmodel', 'AgBr from a shell model fitted to the'
                    ' phonon frequencies of Dorner et al. 1976 (85 K)',
                    matutils.subdir( 'input' )
                    / 'phonondb_mp-23231_phonopy_params.yaml.xz', qs, n = 36 )

if __name__ == '__main__':
    main()
