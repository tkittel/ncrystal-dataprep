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




# Shell model of BaO fitted to the phonon frequencies measured by Chang et
# al., J. Phys. Chem. Solids 36 (1975) 769 (Table 1, room temperature),
# with ncdataprep.rocksalt at a=5.5391Aa (Zollweg 1955, 25C). The model
# of Chang et al. (15 parameters, Table 2) is not in the form of
# rocksalt.py and its three body model (Table 3) neither, so the
# parameters are fitted here: short-range forces between the shells of
# nearest neighbours (A radial, B tangential) and of second neighbours
# (Ba-Ba: A1, B1, O-O: A2, B2), ionic charge Z, and the polarisabilities
# alpha and short-range polarisabilities d of both ions (rocksalt.py
# defines them), weighted by the uncertainties of Table 1 (twice the
# standard deviation there) and the sound velocities of the elastic
# constants of Vetter and Bartels (1973). Branches are matched to the
# labels of Table 1 by the polarisation of the modes (along [110]: the
# two transverse polarisations, [001] and [1-10], both ways, the better
# kept). Then on a Gamma-centred mesh reduced by the cubic symmetry: VDOS
# per element, msd against the temperature, frequencies at Gamma, sound
# velocities, elastic constants and branches along [q00], [qq0] and [qqq],
# and the spread of the msd and of the heat capacity over parameter sets
# drawn from the covariance of the fit.

import csv
import functools
import json

import NCrystal as NC
import numpy as np
from scipy.optimize import least_squares, linear_sum_assignment

from ncdataprep import matutils, phonons, rocksalt

a = 5.5391 # Aa, as the data file
KB = 8.617333262e-5 # [eV/K]
R = 8.314462618 # [J/(K mol)]
MASSES = [ NC.atomDB( el ).averageMassAMU() for el in ( 'Ba', 'O' ) ]
BASE = { 'el1' : 'Ba', 'el2' : 'O', 'a' : a, 'm1' : MASSES[0],
         'm2' : MASSES[1], 'A1' : 0.0, 'B1' : 0.0, 'A2' : 0.0, 'B2' : 0.0,
         'alpha1' : 0.0, 'd1' : 0.0, 'alpha2' : 0.0, 'd2' : 0.0 }
# Free parameters of the models fitted. Each is fitted in two steps: as a
# rigid ion model (alpha and d zero) from RIGID, then with the shells from
# the result and each of SHELLS.
MODELS = {
    'O-O' : ( 'A', 'B', 'A2', 'B2', 'Z', 'alpha1', 'd1', 'alpha2', 'd2' ),
    'Ba-Ba' : ( 'A', 'B', 'A1', 'B1', 'Z', 'alpha1', 'd1', 'alpha2', 'd2' ),
    'both' : ( 'A', 'B', 'A1', 'B1', 'A2', 'B2', 'Z', 'alpha1', 'd1',
               'alpha2', 'd2' ) }
RIGID = { 'A' : 30.0, 'B' : -3.0, 'Z' : 1.8 }
SHELLS = ( { 'alpha1' : 0.02, 'd1' : 0.02, 'alpha2' : 0.05, 'd2' : 0.05 },
           { 'alpha1' : 0.04, 'd1' : -0.05, 'alpha2' : 0.07, 'd2' : 0.4 },
           { 'alpha1' : 0.08, 'd1' : 0.1, 'alpha2' : 0.03, 'd2' : 0.02 } )
KEEP = 'O-O' # the model of the data file
SIGMA_FLOOR = 0.03 # THz
SIGMA_E = 0.1 # THz

# The Ewald sums depend on the wave vectors only, not on the parameters:
# kept between the calls of rocksalt.dynmat during the fits.
_ewald = rocksalt.ewald

@functools.lru_cache( maxsize = 256 )
def _ewald_cached( a_, qb, shape, db, n ):
    return _ewald( a_, np.frombuffer( qb ).reshape( shape ),
                   np.frombuffer( db ), n )

def ewald( a_, qs, d, n = 4 ):
    qs = np.ascontiguousarray( qs, dtype = float )
    d = np.ascontiguousarray( d, dtype = float )
    return _ewald_cached( a_, qs.tobytes(), qs.shape, d.tobytes(), n )

rocksalt.ewald = ewald

# Sound velocities: wave vector and polarisation (as in phonons.py).
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0, '[100]' ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0, '[110]' ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5, '[111]' ) }
# Polarisations of the classes of modes along each direction (cartesian),
# and the labels of Table 1: (class, acoustic 0 or optic 1).
CLASSES = {
    '[100]' : { 'L' : [ ( 1, 0, 0 ) ], 'T' : [ ( 0, 1, 0 ), ( 0, 0, 1 ) ] },
    '[111]' : { 'L' : [ ( 1, 1, 1 ) ],
                'T' : [ ( 1, -1, 0 ), ( 1, 1, -2 ) ] },
    '[110]' : { 'L' : [ ( 1, 1, 0 ) ], 'T001' : [ ( 0, 0, 1 ) ],
                'T1-10' : [ ( 1, -1, 0 ) ] } }
LABELS = { 'LA' : ( 'L', 0 ), 'LO' : ( 'L', 1 ), 'TA' : ( 'T', 0 ),
           'TO' : ( 'T', 1 ) }
# The two ways to match the transverse branches along [110] (Table 1:
# TA, TO and TA1, TO1).
T110 = ( { 'TA' : 'T001', 'TO' : 'T001', 'TA1' : 'T1-10', 'TO1' : 'T1-10' },
         { 'TA' : 'T1-10', 'TO' : 'T1-10', 'TA1' : 'T001', 'TO1' : 'T001' } )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def measured():
    # Points of Table 1: (direction, label, xi in units of 2 pi/a along the
    # direction vector, frequency THz, standard deviation THz). The standard
    # deviation is half the printed dnu, with SIGMA_FLOOR added in
    # quadrature (systematic errors, not in dnu: as low as 0.005 THz for
    # some acoustic phonons), and SIGMA_E for the constant energy scans (no
    # dnu printed).
    out = []
    for r in rows( 'chang1975_table1.csv' ):
        s = ( SIGMA_E if not r['dnu_THz'] else
              float( np.hypot( float( r['dnu_THz'] ) / 2, SIGMA_FLOOR ) ) )
        out.append( ( r['direction'], r['branch'], float( r['xi'] ),
                      float( r['nu_THz'] ), s ) )
    return out

def elastic_measured():
    # Adiabatic elastic constants (GPa) and standard uncertainties of
    # Vetter and Bartels (Table 1, 1 Mbar = 100 GPa): C11, C12 and C44 from
    # C44, C' = (C11-C12)/2 and Bs = (C11+2 C12)/3.
    r = { x['quantity'] : ( 100 * float( x['value_Mbar'] ),
                            100 * float( x['err_Mbar'] ) )
          for x in rows( 'vetter1973_table1.csv' ) }
    c44, cp, bs = r['C44'], r["C'"], r['Bs']
    return { 'C11' : bs[0] + 4 * cp[0] / 3, 'C12' : bs[0] - 2 * cp[0] / 3,
             'C44' : c44[0], 'err' : r }

def density():
    # kg/m3 at a.
    return 4 * sum( MASSES ) * 1.66053906660e-27 / ( 1e-10 * a )**3

def elastic_velocities():
    # Sound velocities (km/s) of the measured elastic constants, with their
    # uncertainties (from those of C44, C' and Bs, and of C'11 for the
    # longitudinal wave along [110]): [(direction, polarisation, v, dv)].
    c = elastic_measured()
    e = c['err']
    c11, c12, c44 = c['C11'], c['C12'], c['C44']
    rho = density()
    v = { ( '[100]', '[100]' ) : ( c11, np.hypot( e['Bs'][1],
                                                 4 * e["C'"][1] / 3 ) ),
          ( '[100]', '[010]' ) : ( c44, e['C44'][1] ),
          ( '[110]', '[110]' ) : ( ( c11 + c12 + 2 * c44 ) / 2,
                                   e["C'11"][1] ),
          ( '[110]', '[1-10]' ) : ( ( c11 - c12 ) / 2, e["C'"][1] ),
          ( '[110]', '[001]' ) : ( c44, e['C44'][1] ),
          ( '[111]', '[111]' ) : ( ( c11 + 2 * c12 + 4 * c44 ) / 3,
                                   np.hypot( e['Bs'][1],
                                             4 * e['C44'][1] / 3 ) ),
          ( '[111]', '[1-10]' ) : ( ( c11 - c12 + c44 ) / 3,
                                    np.hypot( 2 * e["C'"][1],
                                              e['C44'][1] ) / 3 ) }
    return [ ( d, p, np.sqrt( 1e9 * x / rho ) / 1e3,
               0.5 * np.sqrt( 1e9 * x / rho ) / 1e3 * dx / x )
             for ( d, p ), ( x, dx ) in v.items() ]

def unit( v ):
    v = np.asarray( v, dtype = float )
    return v / np.linalg.norm( v )

def classified( p, direction, xis ):
    # {(class, 0 or 1): frequency} at each xi along direction: the modes of
    # each class of polarisation sorted, the lower half acoustic.
    h = np.array( DIRECTIONS[next( k for k, v in DIRECTIONS.items()
                                   if v[2] == direction )][0], float )
    f, v = rocksalt.modes( p, 2 * np.pi / a * np.outer(
        np.maximum( xis, 1e-4 ), h ) )
    cl = { c : [ unit( x ) for x in e ]
           for c, e in CLASSES[direction].items() }
    out = []
    for i in range( len( xis ) ):
        lab = []
        for j in range( 6 ):
            u = v[i][:,j].reshape( 2, 3 )
            w = { c : sum( float( ( np.abs( u @ x )**2 ).sum() ) for x in e )
                  for c, e in cl.items() }
            lab.append( max( w, key = w.get ) )
        res = {}
        for c in cl:
            fs = sorted( f[i][k] for k in range( 6 ) if lab[k] == c )
            n = len( fs ) // 2
            if n:
                res[c, 0] = float( np.mean( fs[:n] ) )
                res[c, 1] = float( np.mean( fs[n:] ) )
        out.append( res )
    return out

def model_points( p, pts, t110 ):
    # Frequencies (THz) of p at the points pts of measured().
    out = np.full( len( pts ), np.nan )
    for d in { x[0] for x in pts }:
        idx = [ i for i, x in enumerate( pts ) if x[0] == d ]
        xs = sorted( { pts[i][2] for i in idx } )
        m = dict( zip( xs, classified( p, d, np.array( xs ) ),
                       strict = True ) )
        for i in idx:
            lbl = pts[i][1]
            c, o = ( t110[lbl], int( lbl[1] == 'O' ) ) if d == '[110]' \
                and lbl[0] == 'T' else LABELS[lbl]
            out[i] = m[pts[i][2]].get( ( c, o ), np.nan )
    return out

def sound( p, k = 0.01 ):
    # Sound velocities (km/s) as in phonons.py, at a wave vector of k (1/Aa,
    # no 2 pi).
    m = np.array( [ p['m1'], p['m2'] ] )
    out = []
    f, v = rocksalt.modes( p, 2 * np.pi * k * np.array(
        [ unit( x[2] ) for x in SOUND ] ) )
    for j, ( name, plbl, _, pol ) in enumerate( SOUND ):
        pv = unit( pol )
        best = None
        for i in range( 3 ):
            u = ( np.sqrt( m )[:,None] * v[j][:,i].reshape( 2, 3 ) ).sum( 0 )
            w = abs( np.vdot( pv, u ) )**2 / np.vdot( u, u ).real
            if best is None or w > best[0]:
                best = ( w, f[j][i] )
        out.append( [ name, plbl, round( float( best[1] / k / 10 ), 4 ) ] )
    return out

def elastic( s ):
    # Elastic constants (GPa) from the sound velocities s (km/s) of
    # sound(): C11 and C44 from [100], C12 from the slow transverse wave
    # along [110] ((C11-C12)/2).
    v = { ( d, pol ) : x * 1e3 for d, pol, x in s }
    rho = density()
    c11 = rho * v['[100]','[100]']**2
    c44 = rho * v['[100]','[010]']**2
    c12 = c11 - 2 * rho * v['[110]','[1-10]']**2
    return { k : round( x / 1e9, 2 ) for k, x in ( ( 'C11', c11 ),
                                                   ( 'C12', c12 ),
                                                   ( 'C44', c44 ) ) }

def stable( p, n = 8 ):
    # True if p has no imaginary modes on a coarse mesh and along the
    # directions.
    q = rocksalt.mesh( a, n )
    if rocksalt.modes( p, q )[0].min() < 0:
        return False
    return all( rocksalt.modes( p, 2 * np.pi / a * np.outer(
        np.linspace( 0.02, x, 25 ), h ) )[0].min() >= 0
        for h, x, _ in DIRECTIONS.values() )

def residuals( p, pts, t110, ev ):
    # (calculated - measured) / standard deviation of the points of Table 1
    # and of the sound velocities.
    nu = np.array( [ x[3] for x in pts ] )
    sig = np.array( [ x[4] for x in pts ] )
    r = ( model_points( p, pts, t110 ) - nu ) / sig
    s = sound( p )
    rs = [ ( x[2] - v ) / dv for x, ( _, _, v, dv ) in zip( s, ev,
                                                           strict = True ) ]
    out = np.concatenate( [ r, rs ] )
    return np.where( np.isfinite( out ), out, 1e3 )

def fit( names, start, pts, t110, ev ):
    # Least squares fit of the parameters names from start.
    def mk( x ):
        return dict( BASE, **dict( zip( names, map( float, x ),
                                        strict = True ) ) )
    def res( x ):
        try:
            return residuals( mk( x ), pts, t110, ev )
        except ( np.linalg.LinAlgError, ZeroDivisionError ):
            return np.full( len( pts ) + len( ev ), 1e3 )
    # Polarisabilities are not negative.
    lo = [ 0.0 if k.startswith( 'alpha' ) else -np.inf for k in names ]
    x0 = [ max( start.get( k, 0.0 ), 1e-4 ) if k.startswith( 'alpha' )
           else start.get( k, 0.0 ) for k in names ]
    r = least_squares( res, x0, x_scale = 'jac', max_nfev = 400,
                       bounds = ( lo, np.inf ) )
    return mk( r.x ), r

def covariance( r ):
    # Covariance of the fitted parameters, scaled by the reduced chi^2 if
    # above 1.
    dof = len( r.fun ) - len( r.x )
    chi2 = float( r.fun @ r.fun ) / dof
    c = np.linalg.pinv( r.jac.T @ r.jac ) * max( chi2, 1.0 )
    return c, chi2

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

def mesh_modes( p, n, chunk = 1500 ):
    # Energies (eV) and weights per element (2, modes) of the modes on the
    # mesh of irreducible(n), and the number of mesh points.
    qs, cnt = irreducible( n )
    E, w = [], []
    for i in range( 0, len( qs ), chunk ):
        f, v = rocksalt.modes( p, qs[i:i+chunk] )
        E.append( f * 4.135667696e-3 )
        w.append( np.stack( [ ( np.abs( v[:,3*k:3*k+3,:] )**2 ).sum( 1 )
                              for k in range( 2 ) ] ) )
    E = np.concatenate( E )
    w = np.concatenate( w, axis = 1 ) * cnt[None,:,None]
    return E.ravel(), w.reshape( 2, -1 ), cnt.sum() + 1

def msd_cv( p, E, w, nq, temps ):
    # msd per direction (Aa^2) per element and harmonic Cv (J/(K mol
    # atoms)) at temps from the modes of mesh_modes.
    msd = {}
    for k, el in enumerate( ( 'Ba', 'O' ) ):
        # msd = hbar^2/(2 m) <coth(E/2kT)/E> / 3 per direction
        hb2m = ( 1.054571817e-34**2 / ( 2 * p[f'm{k+1}'] * 1.66053906660e-27 )
                 / 1.602176634e-19 * 1e20 ) # [eV Aa^2]
        msd[el] = [ float( hb2m * np.sum( w[k] / E / np.tanh(
            E / ( 2 * KB * t ) ) ) / nq / 3 ) for t in temps ]
    cv = []
    for t in temps:
        x = E / ( KB * t )
        cv.append( float( 3 * R * np.sum( x**2 * np.exp( -x )
                                          / ( 1 - np.exp( -x ) )**2 )
                          / ( 6 * nq ) ) )
    return msd, cv

def analyse( p, n, temps, de = 0.0005, sigma = 0.0003 ):
    # Partial VDOS of Ba and O (normalised to 1/eV, Gaussian broadening
    # sigma eV, grid step de eV) and msd and Cv at temps.
    E, w, nq = mesh_modes( p, n )
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves = { 'egrid' : egrid }
    for k, el in enumerate( ( 'Ba', 'O' ) ):
        g = np.zeros_like( egrid )
        for i in range( 0, len( E ), 20000 ):
            g += ( w[k,i:i+20000,None] * np.exp( -0.5 * ( (
                egrid[None,:] - E[i:i+20000,None] ) / sigma )**2 ) ).sum( 0 )
        curves[el] = g / np.trapezoid( g, egrid )
    msd, cv = msd_cv( p, E, w, nq, temps )
    return curves, msd, cv

def spread( p, names, cov, temps, n = 24, samples = 40 ):
    # Standard deviations of the msd and Cv at temps over parameter sets
    # drawn from the covariance of the fit (unstable sets left out).
    rng = np.random.default_rng( 1 )
    x0 = np.array( [ p[k] for k in names ] )
    res = []
    for x in rng.multivariate_normal( x0, cov, size = 4 * samples ):
        q = dict( p, **dict( zip( names, map( float, x ), strict = True ) ) )
        if not stable( q ):
            continue
        E, w, nq = mesh_modes( q, n )
        if E.min() <= 0:
            continue
        m, c = msd_cv( q, E, w, nq, temps )
        res.append( [ *m['Ba'], *m['O'], *c ] )
        if len( res ) == samples:
            break
    s = np.std( np.array( res ), axis = 0 )
    k = len( temps )
    return { 'samples' : len( res ), 'temperatures' : list( temps ),
             'Ba' : s[:k].round( 6 ).tolist(),
             'O' : s[k:2*k].round( 6 ).tolist(),
             'cv' : s[2*k:].round( 4 ).tolist() }

def bands( p ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi, followed
    # through crossings by the largest overlap of the eigenvectors at
    # neighbouring wave vectors, and the largest second difference along a
    # branch. At xi=0 the limit along the direction (xi=1e-4: LO split).
    out = {}
    for name, ( h, xmax, _ ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        f, v = rocksalt.modes( p, 2 * np.pi / a * np.outer(
            np.maximum( xi, 1e-4 ), h ) )
        fb = [ f[0] ]
        for i in range( 1, len( xi ) ):
            ov = np.abs( np.conj( v[i-1] ).T @ v[i] )**2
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

def main():
    out = matutils.subdir( 'output', create = True )
    pts = measured()
    ev = elastic_velocities()
    temps = ( 0.0, *range( 5, 50, 5 ), *range( 50, 1001, 25 ) )
    tt = [ max( t, 0.01 ) for t in temps ]
    res = { 'a' : a, 'elastic_velocities' : [ list( x ) for x in ev ],
            'models' : {} }
    for key, names in MODELS.items():
        best = None
        for t110 in range( 2 ):
            rigid = [ k for k in names if k not in SHELLS[0] ]
            p0, _ = fit( rigid, RIGID, pts, T110[t110], ev )
            for st in SHELLS:
                p, r = fit( names, dict( p0, **st ), pts, T110[t110], ev )
                if not stable( p ):
                    continue
                if best is None or r.cost < best[1].cost:
                    best = ( p, r, t110 )
        p, r, t110 = best
        cov, chi2 = covariance( r )
        calc = model_points( p, pts, T110[t110] )
        n = 100 if key == KEEP else 40
        curves, msd, cv = analyse( p, n, tt )
        phonons.write_curves( out / f'vdos_shell_{key}.txt',
                              { 'curves' : curves },
                              f'BaO from the shell model ({key} second'
                              f' neighbour forces) fitted to Chang et al.'
                              f' 1975 ({n}^3 mesh)' )
        g, _ = rocksalt.modes( p, 2 * np.pi / a * np.array(
            [ [ 0, 0, 0 ], [ 1e-4, 0, 0 ] ] ) )
        s = sound( p )
        res['models'][key] = {
            'parameters' : p, 'free' : list( names ),
            'errors' : dict( zip( names, np.sqrt( np.diag( cov ) ).round(
                5 ).tolist(), strict = True ) ),
            'chi2_reduced' : round( chi2, 3 ),
            'transverse_110' : T110[t110], 'mesh' : n,
            'gamma' : { 'TO' : round( float( g[0][-1] ), 4 ),
                        'LO' : round( float( g[1][-1] ), 4 ) },
            'sound' : s, 'elastic_GPa' : elastic( s ),
            'points' : [ [ *x[:4], round( float( c ), 3 ) ]
                         for x, c in zip( pts, calc, strict = True ) ],
            'rms_THz' : round( float( np.sqrt( np.mean(
                ( calc - np.array( [ x[3] for x in pts ] ) )**2 ) ) ), 4 ),
            'msd' : { 'temperatures' : list( temps ),
                      **{ el : [ round( x, 6 ) for x in v ]
                          for el, v in msd.items() } },
            'cv' : [ round( x, 4 ) for x in cv ],
            'bands' : bands( p ) }
        if key == KEEP:
            res['models'][key]['spread'] = spread(
                p, names, cov, ( 10.0, 50.0, 100.0, 293.0 ) )
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
