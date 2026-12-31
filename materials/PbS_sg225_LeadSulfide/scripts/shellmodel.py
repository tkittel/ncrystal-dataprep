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



# Phonons of PbS from a shell model (ncdataprep.rocksalt, the form of Cowley,
# Cochran, Brockhouse and Woods, Phys. Rev. 131 (1963) 1030) fitted here to
# the phonon frequencies of PbS measured at 296 K by Elcombe, Proc. R. Soc.
# Lond. A 300 (1967) 210 (her Table 1), and to the elastic constants and the
# high frequency dielectric constant she fitted her models to (text of p.
# 213). Writes the fitted parameters and residuals
# (output/shellmodel_fit.json), and the VDOS per element and the msd of the
# model (output/vdos_shellmodel.txt, output/shellmodel.json). Also the
# published models I to III of Elcombe (her Table 2) recalculated, against
# her frequencies and her model elastic constants and eps_inf (Table 3),
# written to output/shellmodel_fit.json (model IV has the extra parameters
# alpha_s and beta_T of Cochran et al. for PbTe, which rocksalt does not
# take). Also the helpers to name the modes of the model and of the DFT
# calculations at the measured wave vectors, used by plots.py.

import csv
import functools
import json

import numpy as np
from scipy.optimize import least_squares

from ncdataprep import matutils, rocksalt

# The cell of the data file (the NBS cell at 26 C): the model is fitted at
# it.
a = 5.9362

# Elastic constants (1e11 dyn/cm^2 = 10 GPa) and eps_inf with their
# uncertainties, as used by Elcombe (p. 213): averages of Huntington 1958 and
# Chudinov 1963, and of two values of eps_inf.
ELASTIC = { 'C11' : ( 12.4, 0.6 ), 'C12' : ( 3.3, 0.3 ), 'C44' : ( 2.3, 0.2 ) }
EPS_INF = ( 17.3, 0.6 )

# Wave vector (units of 2 pi/a) at zeta = 1 of each direction.
directions = { '00z' : ( 0, 0, 1 ), 'zz0' : ( 1, 1, 0 ), 'zzz' : ( 1, 1, 1 ) }

def elcombe( fitted = False ):
    # Measured frequencies of Table 1: list of dicts with direction (the
    # points at Gamma taken along [00z]), branch, z, frequency, err, mark and
    # h (wave vector, units 2pi/a). fitted: only the values fitted, as by
    # Elcombe: at Gamma and at (0.1,0.1,0.1) the LO values estimated without
    # free carriers instead of the observed ones.
    f = matutils.subdir( 'input' ) / 'elcombe1967_table1.csv'
    with f.open() as fh:
        rows = list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )
    out = []
    for r in rows:
        dn, z = r['direction'], float( r['zeta'] )
        gamma = dn == '000'
        dn = '00z' if gamma else dn
        out.append( { 'direction' : dn, 'gamma' : gamma,
                      's' : z * float( np.linalg.norm( directions[dn] ) ),
                      'branch' : r['branch'], 'z' : z,
                      'frequency' : float( r['frequency_THz'] ),
                      'err' : float( r['err_THz'] ), 'mark' : r['mark'],
                      'h' : np.array( directions[dn], float )
                      * max( z, 1e-3 ) } )
    if fitted:
        screened = { ( p['direction'], p['z'] ) for p in out
                     if p['mark'] == '+' }
        out = [ p for p in out if p['mark'] == '+' or p['branch'] != 'LO'
                or ( p['direction'], p['z'] ) not in screened ]
    return out

def label( dn, f, v, by_mass = False ):
    # Names of the six modes (frequencies f, eigenvectors v: rows the xyz of
    # the two ions along the cube axes) at a wave vector along direction dn,
    # by their polarisation, which is pure along the symmetry directions of
    # the rock salt structure: along the wave vector (L), and across it (T,
    # for [zz0] that along [001], in the scattering plane of Elcombe, T2 that
    # along [1-10]), acoustic (A) the lower and optic (O) the higher of each
    # pair. With by_mass (for the DFT calculations, which have imaginary
    # modes), or where a pair has an imaginary mode, acoustic is instead the
    # one with the larger weight of the heavy cation (the first three rows of
    # v), as across the whole zone in PbS. Returns {name: index} with TA and
    # TO for one of the two degenerate transverse modes along [00z] and
    # [zzz].
    f = np.asarray( f )
    u = np.asarray( directions[dn], float )
    u /= np.linalg.norm( u )
    def weight( w ):
        return np.array( [ sum( abs( w @ v[3*i:3*i+3,j] )**2
                                for i in range( 2 ) ) for j in range( 6 ) ] )
    def heavy( j ):
        return float( np.sum( np.abs( v[0:3,j] )**2 ) )
    def split( js, n = 1 ):
        # The n acoustic and the n optic modes of js, each by frequency.
        js = list( js )
        if by_mass or f[js].min() < 0:
            js.sort( key = lambda j: -heavy( j ) )
        else:
            js.sort( key = lambda j: f[j] )
        return ( sorted( js[:n], key = lambda j: f[j] ),
                 sorted( js[n:], key = lambda j: f[j] ) )
    wl = weight( u )
    ac, op = split( np.argsort( wl )[-2:] )
    out = { 'LA' : ac[0], 'LO' : op[0] }
    rest = [ j for j in range( 6 ) if j not in out.values() ]
    if dn == 'zz0':
        wt = weight( np.array( [ 0.0, 0.0, 1.0 ] ) )
        t1 = sorted( rest, key = lambda j: -wt[j] )[:2]
        t2 = [ j for j in rest if j not in t1 ]
        ( a1, ), ( o1, ) = split( t1 )
        ( a2, ), ( o2, ) = split( t2 )
        out.update( TA = a1, TO = o1, TA2 = a2, TO2 = o2 )
    else:
        ac, op = split( rest, 2 )
        out.update( TA = ac[0], TO = op[-1] )
    return out

def at_points( fmodes, pts, by_mass = False ):
    # Frequencies (THz) of the measured branches at the measured points, of
    # a calculation fmodes(hs) -> (frequencies, eigenvectors), hs in units
    # of 2pi/a of the cubic cell.
    f, v = fmodes( np.array( [ p['h'] for p in pts ] ) )
    return np.array( [ f[i][label( p['direction'], f[i], v[i], by_mass )[
        p['branch']]] for i, p in enumerate( pts ) ] )

def elastic( fmodes, cell, mass, k = 0.01 ):
    # Elastic constants (1e11 dyn/cm^2) from the sound velocities at a wave
    # vector of k (units of 2pi/a): C11 (LA) and C44 (TA) along [00z],
    # (C11-C12)/2 (TA polarised along [1-10]) along [zz0]. cell in Aa, mass:
    # mass of the formula unit (u).
    f, v = fmodes( np.array( [ [ 0, 0, k ], [ k, k, 0 ] ] ) )
    l0 = label( '00z', f[0], v[0] )
    l1 = label( 'zz0', f[1], v[1] )
    rho = 4 * mass * 1.66053906660e-27 / ( cell * 1e-10 )**3
    c = lambda x, kk: rho * ( x * 1e12 * cell * 1e-10 / kk )**2 / 1e10 # noqa: E731
    c11 = c( f[0][l0['LA']], k )
    c44 = c( f[0][l0['TA']], k )
    cp = c( f[1][l1['TA2']], k * np.sqrt( 2 ) )
    return { 'C11' : c11, 'C12' : c11 - 2 * cp, 'C44' : c44 }

@functools.cache
def _ewald( a, q, d, n ):
    return _ewald0( a, np.frombuffer( q ).reshape( -1, 3 ),
                    np.frombuffer( d ), n )

_ewald0 = rocksalt.ewald
def _ewald_cached( a, qs, d, n = 4 ):
    return _ewald( a, np.ascontiguousarray( qs, float ).tobytes(),
                   np.ascontiguousarray( d, float ).tobytes(), n )

masses = { 'm1' : 207.2, 'm2' : 32.06 }
names = ( 'A', 'B', 'A1', 'B1', 'A2', 'B2', 'Z', 'alpha1', 'd1', 'alpha2',
          'd2' )

def model_of( x ):
    return dict( el1 = 'Pb', el2 = 'S', a = a,
                 **dict( zip( names, ( float( y ) for y in x ),
                              strict = True ) ), **masses )

def model_modes( p ):
    return lambda hs: rocksalt.modes( p, 2 * np.pi / a * hs )

def eps_inf( p ):
    # High frequency dielectric constant of the model: the polarisability of
    # a cell with the cores fixed, from the shell displacements in a uniform
    # local field (core-shell springs k and the nearest neighbour short range
    # force constant T0 between the shells of the two ions), with the Lorentz
    # field of the cubic sites (Clausius-Mossotti). The sum alpha1 + alpha2
    # alone would leave out the coupling of the shells by T0.
    E2 = rocksalt.E2
    v = p['a']**3 / 4
    T0 = E2 / ( 2 * v ) * ( 2 * p['A'] + 4 * p['B'] )
    Y, k = [], []
    for al, d in ( ( p['alpha1'], p['d1'] ), ( p['alpha2'], p['d2'] ) ):
        if al:
            y = -T0 / E2 * al * v / d
            Y.append( y )
            k.append( ( y**2 / ( al * v ) - T0 / E2 ) * E2 )
        else:
            Y.append( 0.0 )
            k.append( 1e30 )
    M = np.array( [ [ k[0] + T0, -T0 ], [ -T0, k[1] + T0 ] ] )
    Y = np.array( Y )
    x = 4 * np.pi / 3 * E2 * Y @ np.linalg.solve( M, Y ) / v
    return ( 1 + 2 * x ) / ( 1 - x )

def model_elastic( p ):
    return elastic( model_modes( p ), a, p['m1'] + p['m2'] )

def fit():
    pts = elcombe( fitted = True )
    meas = np.array( [ p['frequency'] for p in pts ] )
    err = np.array( [ p['err'] for p in pts ] )
    def resid( x ):
        p = model_of( x )
        c = model_elastic( p )
        return np.concatenate( [
            ( at_points( model_modes( p ), pts ) - meas ) / err,
            [ ( c[k] - v ) / e for k, ( v, e ) in ELASTIC.items() ],
            [ ( eps_inf( p ) - EPS_INF[0] ) / EPS_INF[1] ] ] )
    # Two starts: a generic one (Elcombe's form of model III, both ions
    # polarisable, short range forces between the shells), and the best of
    # 25 random starts of a trial fit (scratch, not kept): the better result
    # is kept.
    starts = ( [ 40.0, -7.0, -5.0, 0.5, 0.3, 0.1, 2.0, 0.1, -0.4, 0.12,
                 1.0 ], [ 38.5, -6.4, -4.4, 0.51, 0.59, 0.11, 2.0, 0.087,
                          -0.25, 0.113, 0.93 ] )
    lo = [ 0, -15, -15, -5, -15, -5, 0.5, 0, -3, 0, -3 ]
    hi = [ 80, 15, 15, 5, 15, 5, 3.0, 0.2, 3, 0.25, 3 ]
    rocksalt.ewald = _ewald_cached
    try:
        r = min( ( least_squares( resid, np.array( x0 ), bounds = ( lo, hi ),
                                  x_scale = 'jac', max_nfev = 600 )
                   for x0 in starts ), key = lambda r: r.cost )
    finally:
        rocksalt.ewald = _ewald0
    p = model_of( r.x )
    calc = at_points( model_modes( p ), pts )
    dev = calc / meas - 1
    res = resid( r.x )
    return p, { 'points' : len( pts ),
                'chi2_per_point_frequencies' : float(
                    np.sum( ( ( calc - meas ) / err )**2 ) / len( pts ) ),
                'chi2_per_datum' : float( np.sum( res**2 ) / len( res ) ),
                'mean_deviation' : float( dev.mean() ),
                'rms_deviation' : float( np.sqrt( np.mean( dev**2 ) ) ),
                'max_deviation' : float( dev[np.argmax( np.abs( dev ) )] ),
                'rms_THz' : float( np.sqrt( np.mean( ( calc - meas )**2 ) ) ),
                'eps_inf' : eps_inf( p ), 'elastic' : model_elastic( p ),
                'nfev' : int( r.nfev ), 'status' : int( r.status ) }

def rows( name ):
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def published():
    # Elcombe's models I to III (Table 2) at the cell of the data file:
    # deviations from the fitted frequencies of Table 1, elastic constants
    # and eps_inf against those she gives for them (Table 3).
    t = rows( 'elcombe1967_table2.csv' )
    t3 = { r['constant'] : r for r in rows( 'elcombe1967_table3.csv' ) }
    key = { 'A' : 'A12', 'B' : 'B12', 'A1' : 'A11', 'B1' : 'B11',
            'A2' : 'A22', 'B2' : 'B22' }
    pts = elcombe( fitted = True )
    meas = np.array( [ p['frequency'] for p in pts ] )
    err = np.array( [ p['err'] for p in pts ] )
    out = {}
    for m in ( 'I', 'II', 'III' ):
        v = { r['parameter'] : float( r[m] ) for r in t }
        p = model_of( [ v[key.get( n, n )] for n in names ] )
        calc = at_points( model_modes( p ), pts )
        dev = calc / meas - 1
        out[m] = {
            'rms_deviation' : float( np.sqrt( np.mean( dev**2 ) ) ),
            'mean_deviation' : float( dev.mean() ),
            'chi2_per_point_frequencies' : float(
                np.mean( ( ( calc - meas ) / err )**2 ) ),
            'elastic' : model_elastic( p ),
            'elastic_printed' : { k : float( t3[k][f'model_{m}'] )
                                  for k in ( 'C11', 'C12', 'C44' ) },
            'eps_inf' : eps_inf( p ) if v['alpha1'] or v['alpha2'] else 1.0,
            'eps_inf_printed' : float( t3['eps_inf'][f'model_{m}'] ) }
        print( f'Elcombe model {m}:', out[m] )
    return out

def main():
    p, res = fit()
    print( 'fitted:', { k : round( p[k], 4 ) for k in names } )
    print( 'fit:', res )
    out = matutils.subdir( 'output', create = True )
    ( out / 'shellmodel_fit.json' ).write_text( json.dumps(
        { 'model' : p, 'fit' : res, 'elcombe_models' : published() },
        indent = 1 ) + '\n' )
    qs = rocksalt.symmetry_points( a )
    rocksalt.write( p, 'shellmodel', 'PbS from a shell model fitted to the'
                    ' phonon frequencies of Elcombe 1967 (296 K)',
                    matutils.subdir( 'input' )
                    / 'phonondb_mp-21276_phonopy_params.yaml.xz', qs, n = 36 )

if __name__ == '__main__':
    main()
