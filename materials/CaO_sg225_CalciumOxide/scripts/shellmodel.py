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

# Phonons of the shell models I and II of D. H. Saunderson and G. E.
# Peckham, J. Phys. C 4 (1971) 2009 (Table 3), with ncdataprep.rocksalt
# at the lattice parameter a (room temperature): VDOS per element, msd
# against the temperature, frequencies at the wave vectors of their Table
# 1, at Gamma, sound velocities and elastic constants, and branches along
# [q00], [qq0] and [qqq]. Model I: rigid Ca, parameters set by the
# measured elastic and dielectric constants and the infrared frequency.
# Model II: both ions polarisable, fitted to the measured phonons, the
# elastic constants and the dielectric constants. Short-range forces act
# between the shells of nearest neighbours (A radial, B tangential) and
# of O second neighbours (A', B', axially symmetric), with the full ionic
# charge Z = 2. Table 3 gives the force constants per bond in 1e3 dyn/cm:
# converted here to the units of rocksalt.py (e^2/2v for A, B, A', B' and
# e^2/v for the core-shell springs, v the volume of the primitive cell,
# a^3/4), and the shell of each ion to its polarisability and short-range
# polarisability d (as rocksalt.py defines them). The unit e^2/2v of the
# conversion is the one that the column B_nc of model I implies (B_nc = B
# + 2B' + 1.166 Z^2 in e^2/2v): that of a=4.78Aa, not of the room
# temperature cell. With it model I gives back the elastic constants and
# the ratio of the dielectric constants it was set by (with the unit of
# the room temperature cell C11 would be 5% high). The dynamics are
# calculated at the room temperature cell. Meshes are centred at Gamma and
# reduced by the cubic symmetry, which keeps the curves smooth at low
# energies. Also the MgO row of Table 3 (model B of Sangster et al. 1970)
# converted in the same way, to check the units against Sangster et al.,
# Table 3 (given in e^2/2V there).

import csv
import json

import NCrystal as NC
import numpy as np
from scipy.optimize import brentq, linear_sum_assignment

from ncdataprep import matutils, phonons, rocksalt

a = 4.81072 # Aa, as the data file (COD 7200686, 298K)
E2CGS = 4.80320471e-10**2 # e^2 [erg cm]
KB = 8.617333262e-5 # [eV/K]

# Sound velocities: wave vector and polarisation (as in phonons.py).
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0, '[q00]' ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0, '[qq0]' ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5, '[qqq]' ) }
# Reduced wave vector zeta of Table 1 at the zone boundary (q/qmax), in
# units of 2 pi/a times these vectors.
ZETA = { '[q00]' : ( 1, 0, 0 ), '[qq0]' : ( 1, 1, 0 ),
         '[qqq]' : ( 0.5, 0.5, 0.5 ) }

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def unit_sr( a_ ):
    # e^2/2v in dyn/cm (v = a^3/4, a in Aa).
    return E2CGS / ( 2 * ( a_ * 1e-8 )**3 / 4 )

def converted( r, a_ ):
    # Parameters of a row of Table 3 in the units of rocksalt.py at a_:
    # A, B, A1 (A'), B1 (B') in e^2/2v, K1, K2 in e^2/v (None: rigid ion).
    u = unit_sr( a_ )
    def f( k ):
        return 1e3 * float( r[k] ) / u
    out = { k : f( c ) for k, c in ( ( 'A', 'A' ), ( 'B', 'B' ),
                                     ( 'A1', 'A1' ), ( 'B1', 'B1' ) ) }
    for i in ( 1, 2 ):
        k = float( r[f'k{i}'] )
        out[f'K{i}'] = None if np.isinf( k ) else 1e3 * k / ( 2 * u )
        out[f'Y{i}'] = float( r[f'Y{i}'] )
    return out

def model_params( r, a_ ):
    # Parameters for rocksalt.py (Ca first) of a row of Table 3, its force
    # constants converted to e^2/2v at a_, for the dynamics at a: per ion
    # alpha = Y^2/(K+R) (units of v) and d = -R Y/(K+R), R = A+2B (as in
    # rocksalt.py, where the shell charge and spring are recovered from
    # them exactly). A' and B' act between anions only.
    c = converted( r, a_ )
    R = c['A'] + 2 * c['B']
    p = { 'a' : a, 'A' : c['A'], 'B' : c['B'], 'A1' : 0.0, 'B1' : 0.0,
          'A2' : c['A1'], 'B2' : c['B1'], 'Z' : 2.0, 'el1' : 'Ca',
          'el2' : 'O' }
    for i in ( 1, 2 ):
        K, Y = c[f'K{i}'], c[f'Y{i}']
        if K is None or Y == 0:
            p[f'alpha{i}'], p[f'd{i}'] = 0.0, 0.0
        else:
            p[f'alpha{i}'] = Y**2 / ( K + R )
            p[f'd{i}'] = -R * Y / ( K + R )
    p['m1'], p['m2'] = ( NC.atomDB( el ).averageMassAMU()
                         for el in ( 'Ca', 'O' ) )
    return p, c

def polarisabilities( r ):
    # Polarisabilities (1e-24 cm^3) of the shells in the crystal, Y^2 e^2 /
    # (k + 2A + 4B) with the force constants per bond of Table 3, to check
    # against its columns alpha1 and alpha2.
    out = []
    for i in ( 1, 2 ):
        k = float( r[f'k{i}'] )
        if np.isinf( k ):
            out.append( 0.0 )
            continue
        t0 = 2 * float( r['A'] ) + 4 * float( r['B'] )
        out.append( round( float( r[f'Y{i}'] )**2 * E2CGS / ( 1e3 * ( k + t0 ) )
                           * 1e24, 3 ) )
    return out

def b_nc( r, a_ = a ):
    # Non-central part of B (1e3 dyn/cm), B + 2B' + 1.166 Z^2 (Z = 2, the
    # last term in units of e^2/2v at a_), to check against Table 3.
    return round( float( r['B'] ) + 2 * float( r['B1'] )
                  + 1.166 * 4 * unit_sr( a_ ) / 1e3, 3 )

def conversion_a( r ):
    # Lattice parameter (Aa) whose e^2/2v gives the B_nc of a row of Table
    # 3 from its B and B' (B_nc = B + 2B' + 1.166 Z^2 in units of e^2/2v):
    # the unit in which the force constants were printed.
    return round( float( brentq( lambda x: b_nc( r, x ) - float( r['B_nc'] ),
                                 3.5, 6.0 ) ), 4 )

def irreducible( n ):
    # Wave vectors (1/Aa) of the Gamma-centred n^3 mesh of the reciprocal
    # cell, folded into the Brillouin zone and reduced by the cubic point
    # group (sorted absolute cartesian components), with their numbers of
    # points. Gamma is left out.
    k = 2 * np.arange( n )
    c = np.array( np.meshgrid( k, k, k, indexing = 'ij' ) ).reshape( 3, -1 )
    b = np.array( [ [ -1, 1, 1 ], [ 1, -1, 1 ], [ 1, 1, -1 ] ] )
    q = ( b.T @ c ).T # (cartesian, integers in units of pi/(a n))
    G = 2 * n * np.array( [ s * np.array( v ) for v in (
        ( 1, 1, 1 ), ( 1, 1, -1 ), ( 1, -1, 1 ), ( -1, 1, 1 ), ( 2, 0, 0 ),
        ( 0, 2, 0 ), ( 0, 0, 2 ) ) for s in ( 1, -1 ) ] )
    while True:
        cand = q[:,None,:] + G[None,:,:]
        n2 = ( cand**2 ).sum( -1 )
        j = n2.argmin( 1 )
        better = n2[np.arange( len( q ) ), j] < ( q**2 ).sum( -1 )
        if not better.any():
            break
        q[better] = cand[better, j[better]]
    key, cnt = np.unique( np.sort( np.abs( q ), axis = 1 ), axis = 0,
                          return_counts = True )
    keep = key.any( 1 )
    return np.pi / ( a * n ) * key[keep], cnt[keep]

def analyse( p, n, temps, de = 0.0005, sigma = 0.0003, chunk = 1500 ):
    # Partial VDOS of Ca and O (normalised to 1/eV, Gaussian broadening
    # sigma eV, grid step de eV) and msd per direction (Aa^2) at temps, on
    # the mesh of irreducible(n), as rocksalt.analyse.
    qs, cnt = irreducible( n )
    E, w = [], []
    for i in range( 0, len( qs ), chunk ):
        f, v = rocksalt.modes( p, qs[i:i+chunk] )
        E.append( f * 4.135667696e-3 )
        w.append( np.stack( [ ( np.abs( v[:,3*k:3*k+3,:] )**2 ).sum( 1 )
                              for k in range( 2 ) ] ) )
    E = np.concatenate( E )
    w = np.concatenate( w, axis = 1 ) * cnt[None,:,None]
    E, w = E.ravel(), w.reshape( 2, -1 )
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves, msd = { 'egrid' : egrid }, {}
    for k, el in enumerate( ( 'Ca', 'O' ) ):
        g = np.zeros_like( egrid )
        for i in range( 0, len( E ), 20000 ):
            g += ( w[k,i:i+20000,None] * np.exp( -0.5 * ( (
                egrid[None,:] - E[i:i+20000,None] ) / sigma )**2 ) ).sum( 0 )
        curves[el] = g / np.trapezoid( g, egrid )
        # msd = hbar^2/(2 m) <coth(E/2kT)/E> / 3 per direction
        hb2m = ( 1.054571817e-34**2 / ( 2 * p[f'm{k+1}'] * 1.66053906660e-27 )
                 / 1.602176634e-19 * 1e20 ) # [eV Aa^2]
        msd[el] = [ float( hb2m * np.sum( w[k] / E / np.tanh(
            E / ( 2 * KB * t ) ) ) / ( cnt.sum() + 1 ) / 3 ) for t in temps ]
    return curves, msd

def q_cart( h ):
    # Wave vectors (1/Aa) from units of 2 pi/a.
    return 2 * np.pi / a * np.atleast_2d( np.asarray( h, dtype = float ) )

def sound( p, k = 0.01 ):
    # Sound velocities (km/s) as in phonons.py, at a wave vector of k (1/Aa,
    # no 2 pi).
    m = np.array( [ p['m1'], p['m2'] ] )
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, dtype = float )
        f, v = rocksalt.modes( p, 2 * np.pi * k * ( d / np.linalg.norm( d )
                                                    )[None,:] )
        pv = np.array( pol, dtype = float ) / np.linalg.norm( pol )
        best = None
        for i in range( 3 ):
            u = ( np.sqrt( m )[:,None] * v[0][:,i].reshape( 2, 3 ) ).sum( 0 )
            w = abs( np.vdot( pv, u ) )**2 / np.vdot( u, u ).real
            if best is None or w > best[0]:
                best = ( w, f[0][i] )
        out.append( [ name, plbl, round( float( best[1] / k / 10 ), 3 ) ] )
    return out

def elastic( p, s ):
    # Elastic constants (1e12 dyn/cm^2) from the sound velocities s (km/s)
    # of sound(): C11 and C44 from [100], C12 from the slow transverse wave
    # along [110] ((C11-C12)/2).
    rho = 4 * ( p['m1'] + p['m2'] ) * 1.66053906660e-24 / ( a * 1e-8 )**3
    v = { ( d, pol ) : x * 1e5 for d, pol, x in s } # cm/s
    c11 = rho * v['[100]','[100]']**2
    c44 = rho * v['[100]','[010]']**2
    c12 = c11 - 2 * rho * v['[110]','[1-10]']**2
    return { k : round( x / 1e12, 4 ) for k, x in ( ( 'C11', c11 ),
                                                    ( 'C12', c12 ),
                                                    ( 'C44', c44 ) ) }

def bands( p ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi, followed
    # through crossings by the largest overlap of the eigenvectors at
    # neighbouring wave vectors, and the largest second difference along a
    # branch. At xi=0 the limit along the direction (xi=1e-4: LO split).
    out = {}
    for name, ( h, xmax, _ ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        f, v = rocksalt.modes( p, q_cart( np.outer( np.maximum( xi, 1e-4 ),
                                                    h ) ) )
        order = np.arange( 6 )
        fb = [ f[0] ]
        for i in range( 1, len( xi ) ):
            ov = np.abs( np.conj( v[i-1][:,order] ).T @ v[i] )**2
            _, col = linear_sum_assignment( -ov )
            v[i] = v[i][:,col]
            f[i] = f[i][col]
            fb.append( f[i] )
        fb = np.array( fb )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in fb.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( fb, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def table1( p ):
    # Frequencies (THz, sorted) at the wave vectors of Table 1.
    out = []
    for r in rows( 'saunderson1971_table1.csv' ):
        h = float( r['zeta'] ) * np.array( ZETA[r['direction']] )
        f, _ = rocksalt.modes( p, q_cart( np.maximum( h, 1e-4 ) ) )
        out.append( [ r['branch'], r['direction'], float( r['zeta'] ),
                      [ round( float( x ), 3 ) for x in f[0] ] ] )
    return out

def main():
    out = matutils.subdir( 'output', create = True )
    temps = ( 0.0, *range( 25, 1001, 25 ) )
    res = { 'a' : a, 'models' : {} }
    tab = rows( 'saunderson1971_table3.csv' )
    # The force constants of Table 3 are in 1e3 dyn/cm: they are converted
    # with the e^2/2v that the B_nc of model I implies (model I is set by
    # the macroscopic constants alone, which it then reproduces).
    aconv = conversion_a( next( r for r in tab if r['model'] == 'I' ) )
    res['a_conversion'] = aconv
    res['a_conversion_per_row'] = { r['model'] : conversion_a( r )
                                    for r in tab }
    for r in tab:
        key = r['model']
        if key == 'MgO':
            am = res['a_conversion_per_row']['MgO']
            res['MgO_row'] = {
                'a_conversion' : am, 'converted' : converted( r, am ),
                'converted_at_4.211Aa' : converted( r, 4.211 ),
                'polarisabilities_1e-24cm3' : polarisabilities( r ) }
            continue
        p, c = model_params( r, aconv )
        p_rt, _ = model_params( r, a )
        n = 100
        curves, msd = analyse( p, n, [ max( t, 0.01 ) for t in temps ] )
        phonons.write_curves( out / f'vdos_saunderson{key}.txt',
                              { 'curves' : curves },
                              f'CaO from shell model {key} of Saunderson and '
                              f'Peckham 1971 ({n}^3 mesh)' )
        g, _ = rocksalt.modes( p, q_cart( [ [ 0, 0, 0 ], [ 1e-4, 0, 0 ] ] ) )
        s = sound( p )
        res['models'][key] = {
            'table3_converted' : c, 'parameters' : p, 'mesh' : n,
            'polarisabilities_1e-24cm3' : polarisabilities( r ),
            'B_nc' : b_nc( r ),
            'gamma' : { 'TO' : round( float( g[0][-1] ), 4 ),
                        'LO' : round( float( g[1][-1] ), 4 ) },
            'sound' : s, 'elastic_1e12dyn_cm2' : elastic( p, s ),
            'elastic_if_converted_at_a' : elastic( p_rt, sound( p_rt ) ),
            'table1' : table1( p ),
            'msd' : { 'temperatures' : list( temps ),
                      **{ el : [ round( x, 6 ) for x in v ]
                          for el, v in msd.items() } },
            'bands' : bands( p ) }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
