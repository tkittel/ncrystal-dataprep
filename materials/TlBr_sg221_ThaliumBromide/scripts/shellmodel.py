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


# Phonons of TlBr from the shell model "model 14" of E. R. Cowley and A.
# Okazaki, Proc. R. Soc. Lond. A 300 (1967) 45, with their parameters (Table
# 2, fitted to the phonon frequencies they measured at 100 K, Table 1) and
# the matrix elements of their appendix: short range force constants A12,
# B12 (nearest neighbours Tl-Br), A11, B11 (Tl-Tl) and A22, B22 (Br-Br) in
# units of e^2/2v (v = a^3), ionic charge Z, per ion the electronic and short
# range polarisabilities alpha (1e-24 cm^3) and d (e), and S0/R0, gamma_T,
# gamma_S, which scale the short range couplings of the shell deformations.
# Coulomb terms by Ewald sums. Writes the frequencies of the model at the
# measured wave vectors and the dielectric constant (output/shellmodel.json),
# and its VDOS per element and msd (output/vdos_shellmodel.txt). Also the
# helpers to name the modes of a calculation at the measured wave vectors,
# used by plots.py.

import csv
import json

import NCrystal as NC
import numpy as np
from scipy.special import erfc

from ncdataprep import matutils, phonons

E2 = 14.3996454784 # e^2/(4 pi epsilon0) [eV Aa]
# sqrt(eV/(Aa^2 u)) in THz (angular frequency to frequency)
THZ = np.sqrt( 1.602176634e-19 / 1e-20 / 1.66053906660e-27 ) / ( 2e12 * np.pi )
KB = 8.617333262e-5 # [eV/K]
THZ2EV = 4.135667696e-3
# Lattice parameter of the model (100 K, Cowley and Okazaki, p. 51).
A100 = 3.948

def table( name ):
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def model14():
    # The parameters of model 14 (Table 2), with the cell and the masses of
    # NCrystal.
    p = { r['parameter'] : float( r['model_14'] )
          for r in table( 'cowley1967_table2.csv' ) }
    return dict( p, a = A100, m1 = NC.atomDB( 'Tl' ).averageMassAMU(),
                 m2 = NC.atomDB( 'Br' ).averageMassAMU() )

def ewald( a, qs, d, n = 4 ):
    # sum_l dd(1/r)(x) exp(i q.x) over x = R_l + d of the simple cubic
    # lattice R_l (x=0 left out), for each q of qs (n,3, 1/Aa): array
    # (n,3,3), without the G=0 term at q=0 (as ncdataprep.rocksalt.ewald for
    # the fcc lattice).
    V = a**3
    eta = np.sqrt( np.pi ) / a
    r = np.arange( -n, n + 1 )
    idx = np.array( np.meshgrid( r, r, r, indexing = 'ij' ) ).reshape( 3, -1 ).T
    x = a * idx + d
    rr = np.linalg.norm( x, axis = 1 )
    x, rr = x[ rr > 1e-9 ], rr[ rr > 1e-9 ]
    ex = 2 * eta / np.sqrt( np.pi ) * np.exp( -( eta * rr )**2 )
    h1 = -erfc( eta * rr ) / rr**2 - ex / rr
    h2 = 2 * erfc( eta * rr ) / rr**3 + ex * ( 2 / rr**2 + 2 * eta**2 )
    T = ( np.einsum( 'na,nb->nab', x, x ) / rr[:,None,None]**2
          * ( h2 - h1 / rr )[:,None,None]
          + np.eye( 3 ) * ( h1 / rr )[:,None,None] )
    out = np.einsum( 'qn,nab->qab', np.exp( 1j * qs @ x.T ), T )
    G = 2 * np.pi / a * idx
    k = G[None,:,:] - qs[:,None,:]
    kk = np.einsum( 'qna,qna->qn', k, k )
    with np.errstate( divide = 'ignore', invalid = 'ignore' ):
        f = np.where( kk > 1e-12, 4 * np.pi / kk
                      * np.exp( -kk / ( 4 * eta**2 ) ), 0.0 )
    out -= np.einsum( 'qna,qnb,qn->qab', k, k,
                      f * np.exp( 1j * G @ d )[None,:] ) / V
    if np.allclose( d, 0 ):
        out += 4 * eta**3 / ( 3 * np.sqrt( np.pi ) ) * np.eye( 3 )
    return out

def short_range( p, hs ):
    # R, T and S (n,6,6) of the appendix, in units of e^2/v, at wave vectors
    # hs (units of 2pi/a). Rows and columns: Tl xyz, Br xyz. The force
    # constants of Table 2 (stated in units of e^2/2v) go into the formulas
    # of the appendix as printed: so they reproduce eps_inf (4.718, paper
    # 4.74) and the measured frequencies, while halved they give imaginary
    # modes. The first of the two printed "R_xy(22)" is read as R_xx(22)
    # (the diagonal, like R_xx(11)), the other is 0.
    C = np.cos( np.pi * hs )
    S = np.sin( np.pi * hs )
    C2 = np.cos( 2 * np.pi * hs )
    n = len( hs )
    nn = 4 / 3 * ( p['A12'] + 2 * p['B12'] )
    R, T, Sm = ( np.zeros( ( n, 6, 6 ) ) for _ in range( 3 ) )
    cyc = ( ( 0, 1, 2 ), ( 1, 2, 0 ), ( 2, 0, 1 ) )
    for x, y, z in cyc:
        for k, A, B in ( ( 0, p['A11'], p['B11'] ), ( 1, p['A22'],
                                                      p['B22'] ) ):
            v = ( nn + A + 2 * B - A * C2[:,x] - B * ( C2[:,y] + C2[:,z] ) )
            for M in ( R, T, Sm ):
                M[:,3*k+x,3*k+x] = v
        r12 = -nn * C[:,0] * C[:,1] * C[:,2]
        for M, f in ( ( R, 1.0 ), ( T, 1.0 ), ( Sm, p['S0/R0'] ) ):
            M[:,x,3+x] = M[:,3+x,x] = f * r12
    for x, y, z in cyc:
        for i, j in ( ( x, y ), ( y, x ) ):
            r = 4 / 3 * ( p['A12'] - p['B12'] ) * S[:,x] * S[:,y] * C[:,z]
            for M, f in ( ( R, 1.0 ), ( T, p['gamma_T'] ),
                          ( Sm, p['S0/R0'] * p['gamma_S'] ) ):
                M[:,i,3+j] = M[:,3+j,i] = f * r
    return R, T, Sm

def charges( p ):
    # Ionic charges, shell charges Y (e) and core-shell force constants k
    # (eV/Aa^2) per ion, from alpha = Y^2 e^2/(k+T0) (the appendix prints
    # Y e^2, a square missing as the units show) and d = -T0 Y/(k+T0),
    # T0 = 4/3 (e^2/v) (A12+2B12).
    T0 = 4 / 3 * E2 / p['a']**3 * ( p['A12'] + 2 * p['B12'] )
    Z = np.array( [ p['Z'], -p['Z'] ] )
    Y = np.array( [ -T0 * p[f'alpha{i}'] / ( p[f'd{i}'] * E2 )
                    for i in ( 1, 2 ) ] )
    k = Y**2 * E2 / np.array( [ p['alpha1'], p['alpha2'] ] ) - T0
    return Z, Y, k

def coulomb( a, qs ):
    # Coulomb coefficients (n,6,6) for unit charges [eV/Aa^2], and the same
    # at q=0 (6,6) for the self terms.
    tau = ( np.zeros( 3 ), np.full( 3, 0.5 * a ) )
    out = []
    for q in ( qs, np.zeros( ( 1, 3 ) ) ):
        C = np.zeros( ( len( q ), 6, 6 ), complex )
        for i in range( 2 ):
            for j in range( 2 ):
                C[:,3*i:3*i+3,3*j:3*j+3] = -E2 * ewald( a, q, tau[j] - tau[i] )
        out.append( C )
    return out[0], out[1][0].real

def blocks( p, hs ):
    # The matrices of the equations of motion in eV/Aa^2: (R + ZCZ),
    # (T + ZCY), (S + k + YCY), at wave vectors hs (units 2pi/a).
    a = p['a']
    u = E2 / a**3
    R, T, S = ( u * M for M in short_range( p, hs ) )
    Z, Y, k = charges( p )
    C, C0 = coulomb( a, 2 * np.pi / a * hs )
    z, y = np.repeat( Z, 3 ), np.repeat( Y, 3 )
    # Field gradients at the ions from the static ionic charges (zero for
    # these cubic sites, kept as a check of the sums): 3x3 per ion.
    grad = np.zeros( ( 6, 6 ) )
    for i in range( 2 ):
        grad[3*i:3*i+3,3*i:3*i+3] = sum(
            C0[3*i:3*i+3,3*j:3*j+3] * Z[j] for j in range( 2 ) )
    def cc( c1, c2, cs ):
        # Coulomb part for the charges c1 (rows), c2 (columns), with the
        # self terms of the charges cs in the field gradients.
        return ( c1[None,:,None] * C * c2[None,None,:]
                 - cs[:,None] * grad )
    return ( R + cc( z, z, z ), T + cc( z, y, y ),
             S + np.diag( np.repeat( k, 3 ) ) + cc( y, y, y ) )

def dynmat( p, hs ):
    # Dynamical matrices (n,6,6, eV/Aa^2, not mass weighted) of the ions,
    # shells eliminated.
    D, T, S = blocks( p, hs )
    Th = np.conj( np.transpose( T, ( 0, 2, 1 ) ) )
    return D - T @ np.linalg.solve( S, Th )

def modes( p, hs ):
    # Frequencies (n,6, THz) and mass weighted eigenvectors (n,6,6) at wave
    # vectors hs (units of 2pi/a).
    m = np.repeat( [ p['m1'], p['m2'] ], 3 )
    D = dynmat( p, np.asarray( hs, float ) ) / np.sqrt( np.outer( m, m ) )
    w2, v = np.linalg.eigh( 0.5 * ( D + np.conj( np.transpose( D, ( 0, 2,
                                                                   1 ) ) ) ) )
    return np.sign( w2 ) * np.sqrt( np.abs( w2 ) ) * THZ, v

def eps_inf( p ):
    # High frequency dielectric constant: the shells in a macroscopic field
    # (the Coulomb sums without their G=0 term).
    _, _, S = blocks( p, np.zeros( ( 1, 3 ) ) )
    _, Y, _ = charges( p )
    y = np.repeat( Y, 3 )
    e = np.tile( np.eye( 3 ), ( 2, 1 ) ) * y[:,None]
    w = np.linalg.solve( S[0].real, e ) # shell displacements per unit field
    pol = E2 * ( e.T @ w )[0, 0] # polarisability per cell [Aa^3]
    return 1 + 4 * np.pi * pol / p['a']**3

# The paths of the measured modes: name, wave vector at xi (units of 2pi/a)
# as a function of xi, and the largest xi (Cowley and Okazaki give the zone
# edges X-R and M-R as (z,z,1/2) and (1/2,1/2,z)).
paths = { 'Gamma-X' : ( lambda x: ( 0, 0, x ), 0.5 ),
          'Gamma-M' : ( lambda x: ( x, x, 0 ), 0.5 ),
          'Gamma-R' : ( lambda x: ( x, x, x ), 0.5 ),
          'X-R' : ( lambda x: ( x, x, 0.5 ), 0.5 ),
          'M-R' : ( lambda x: ( 0.5, 0.5, x ), 0.5 ) }
# The branches of each path (two of each kind along the zone edges, named
# by the published label and "(lower)" or "(upper)").
branch_names = {
    'Gamma-X' : ( 'TA', 'LA', 'TO', 'LO' ),
    'Gamma-M' : ( 'TA', 'TA2', 'LA', 'TO', 'TO2', 'LO' ),
    'Gamma-R' : ( 'TA', 'LA', 'TO', 'LO' ),
    'X-R' : ( 'S1 (lower)', 'S4 (lower)', 'S4 (upper)', 'S1 (upper)' ),
    'M-R' : ( 'T1', 'T5 (lower)', "T2'", 'T5 (upper)' ) }

def path_of( h ):
    # Path and xi of a measured wave vector h (units of 2pi/a).
    x, y, z = h
    if x == y == z == 0:
        return 'Gamma', 0.0
    if x == y == 0:
        return 'Gamma-X', z
    if x == y and z == 0:
        return 'Gamma-M', x
    if x == y == z:
        return 'Gamma-R', x
    if x == y and z == 0.5:
        return 'X-R', x
    if x == y == 0.5:
        return 'M-R', z
    raise ValueError( f'wave vector {h} not on a path' )

def measured():
    # The frequencies measured at 100 K (Table 1): list of dicts with h,
    # path, xi, branch (as in branch_names), frequency, err, and shift
    # nu(100 K) - nu(295 K) and its err (None where not measured).
    rows = table( 'cowley1967_table1.csv' )
    out, seen = [], {}
    for r in rows:
        h = tuple( float( r[k] ) for k in 'hkl' )
        path, xi = path_of( h )
        br = r['branch']
        if path in ( 'X-R', 'M-R' ) and br in ( 'S1', 'S4', 'T5' ):
            n = seen.get( ( h, br ), 0 )
            seen[h, br] = n + 1
            br = f'{br} ({( "lower", "upper" )[n]})'
        out.append( { 'h' : np.array( h ), 'path' : path, 'xi' : xi,
                      'branch' : br, 'frequency' : float( r['frequency_THz'] ),
                      'err' : float( r['err_THz'] ),
                      'shift' : float( r['shift_THz'] ) if r['shift_THz']
                      else None,
                      'shift_err' : float( r['shift_err_THz'] )
                      if r['shift_err_THz'] else None } )
    return out

def label( path, f, v, tl = 0 ):
    # Names of the six modes (frequencies f, mass weighted eigenvectors v:
    # rows of ion tl xyz and the other ion xyz) at a wave vector on a path,
    # by their polarisation: along the symmetry directions along the wave
    # vector (L) or across it (T, for Gamma-M that along [001], as measured,
    # T2 that along [1-10]), acoustic (A) the lower and optic (O) the higher
    # of each pair. On the zone edges by the polarisations of Cowley and
    # Okazaki: S1 Tl along [110] and Br along [001], S4 the reverse (X-R), T1
    # Tl along [001], T2' Br along [001], T5 both across [001] (M-R). At
    # Gamma, the transverse and longitudinal modes along [001]. Returns
    # {name: index}.
    br = 1 - tl
    n = lambda *x: np.array( x, float ) / np.linalg.norm( x ) # noqa: E731
    def weight( ion, w ):
        return np.abs( w @ v[3*ion:3*ion+3,:] )**2
    def both( w ):
        return weight( tl, w ) + weight( br, w )
    def pair( idx, names ):
        return dict( zip( names, sorted( idx, key = lambda j: f[j] ),
                          strict = True ) )
    def top( w, k, among = range( 6 ) ):
        return sorted( among, key = lambda j: -w[j] )[:k]
    if path in ( 'Gamma', 'Gamma-X', 'Gamma-R' ):
        u = n( 1, 1, 1 ) if path == 'Gamma-R' else n( 0, 0, 1 )
        lng = top( both( u ), 2 )
        t = sorted( ( j for j in range( 6 ) if j not in lng ),
                    key = lambda j: f[j] )
        return { **pair( lng, ( 'LA', 'LO' ) ), 'TA' : t[0], 'TO' : t[3] }
    if path == 'Gamma-M':
        lng = top( both( n( 1, 1, 0 ) ), 2 )
        rest = [ j for j in range( 6 ) if j not in lng ]
        t1 = top( both( n( 0, 0, 1 ) ), 2, rest )
        t2 = [ j for j in rest if j not in t1 ]
        return { **pair( lng, ( 'LA', 'LO' ) ), **pair( t1, ( 'TA', 'TO' ) ),
                 **pair( t2, ( 'TA2', 'TO2' ) ) }
    if path == 'X-R':
        s1 = top( weight( tl, n( 1, 1, 0 ) ) + weight( br, n( 0, 0, 1 ) ), 2 )
        rest = [ j for j in range( 6 ) if j not in s1 ]
        s4 = top( weight( tl, n( 0, 0, 1 ) ) + weight( br, n( 1, 1, 0 ) ), 2,
                  rest )
        return { **pair( s1, ( 'S1 (lower)', 'S1 (upper)' ) ),
                 **pair( s4, ( 'S4 (lower)', 'S4 (upper)' ) ) }
    if path == 'M-R':
        z = n( 0, 0, 1 )
        t1 = top( weight( tl, z ), 1 )
        t2 = top( weight( br, z ), 1, [ j for j in range( 6 )
                                         if j not in t1 ] )
        t5 = sorted( ( j for j in range( 6 ) if j not in t1 + t2 ),
                     key = lambda j: f[j] )
        return { 'T1' : t1[0], "T2'" : t2[0], 'T5 (lower)' : t5[0],
                 'T5 (upper)' : t5[3] }
    raise ValueError( path )

def at_points( fmodes, pts, tl = 0 ):
    # Frequencies (THz) of the measured branches at the measured points, of
    # a calculation fmodes(hs) -> (frequencies, eigenvectors), hs in units
    # of 2pi/a, ion tl being Tl. The zone centre from along [001] (the LO
    # mode with the LO-TO splitting).
    hs = np.array( [ p['h'] if p['path'] != 'Gamma' else ( 0, 0, 1e-4 )
                     for p in pts ] )
    f, v = fmodes( hs )
    return np.array( [ f[i][label( p['path'], f[i], v[i], tl )[p['branch']]]
                       for i, p in enumerate( pts ) ] )

def model_modes( p ):
    return lambda hs: modes( p, hs )

def octant( n ):
    # Wave vectors (units of 2pi/a) of the positive octant of a shifted n^3
    # mesh (n even) of the simple cubic zone: the other octants are its
    # mirror images (m-3m), with the same frequencies and partial weights.
    r = ( np.arange( n // 2, n ) + 0.5 ) / n - 0.5
    return np.array( np.meshgrid( r, r, r, indexing = 'ij' ) ).reshape( 3,
                                                                       -1 ).T

def analyse( p, n = 60, temps = ( 293.0, ), de = 0.0001, sigma = 0.0001,
             chunk = 500 ):
    # Partial VDOS of Tl and Br (normalised to 1/eV, Gaussian broadening
    # sigma eV, grid step de eV) and msd per direction (Aa^2) at temps.
    hs = octant( n )
    E, w = [], []
    for i in range( 0, len( hs ), chunk ):
        f, v = modes( p, hs[i:i+chunk] )
        E.append( f * THZ2EV )
        w.append( np.stack( [ ( np.abs( v[:,3*k:3*k+3,:] )**2 ).sum( 1 )
                              for k in range( 2 ) ] ) )
    E = np.concatenate( E ).ravel()
    w = np.concatenate( w, axis = 1 ).reshape( 2, -1 )
    egrid = np.arange( 0.0, round( E.max() * 1.05, 3 ) + de / 2, de )
    curves, msd = { 'egrid' : egrid }, {}
    for k, el, m in ( ( 0, 'Tl', p['m1'] ), ( 1, 'Br', p['m2'] ) ):
        g = np.zeros_like( egrid )
        for i in range( 0, len( E ), 100000 ):
            g += ( w[k,i:i+100000,None] * np.exp( -0.5 * ( (
                egrid[None,:] - E[i:i+100000,None] ) / sigma )**2 ) ).sum( 0 )
        curves[el] = g / np.trapezoid( g, egrid )
        # msd = hbar^2/(2 m) <coth(E/2kT)/E> / 3 per direction
        hb2m = ( 1.054571817e-34**2 / ( 2 * m * 1.66053906660e-27 )
                 / 1.602176634e-19 * 1e20 ) # [eV Aa^2]
        msd[el] = [ float( hb2m * np.sum( w[k] / E / np.tanh(
            E / ( 2 * KB * t ) ) ) / len( hs ) / 3 ) for t in temps ]
    return curves, msd

def main():
    p = model14()
    temps = ( 0.01, *range( 25, 1001, 25 ) )
    n = 100
    curves, msd = analyse( p, n = n, temps = temps )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_shellmodel.txt', { 'curves' : curves },
                          'TlBr from model 14 of Cowley and Okazaki 1967' )
    f, _ = modes( p, np.array( [ [ 0, 0, 1e-4 ], [ 0, 0, 0 ] ] ) )
    res = { 'model' : p, 'mesh' : n, 'eps_inf' : eps_inf( p ),
            'frequencies_Gamma_THz' : [ round( float( x ), 4 )
                                        for x in f[0] ],
            'msd' : { 'temperatures' : [ round( t ) for t in temps ],
                      **{ el : [ round( x, 6 ) for x in v ]
                          for el, v in msd.items() } } }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
