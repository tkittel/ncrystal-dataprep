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



# Phonons of a rock salt crystal from a shell model (dipole approximation) in
# the form of R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods,
# Phys. Rev. 131 (1963) 1030, with the parameters as defined in the appendix
# of W. J. L. Buyers, Phys. Rev. 153 (1967) 923: short-range force constants
# A, B (nearest neighbours), A1, B1 (cation-cation) and A2, B2 (anion-anion)
# in units of e^2/2v (v: volume of the primitive cell), acting between the
# shells, ionic charge Z (e), and per ion the electrical polarisability alpha
# (units of v) and the short-range polarisability d (e). An ion with alpha=0
# is rigid. Cores and shells are point charges, with Ewald sums for the
# Coulomb terms. The same file is in the scripts of LiF and NaF (to become a
# module of ncdataprep).

import json

import NCrystal as NC
import numpy as np
from scipy.special import erfc

from ncdataprep import matutils, phonons

E2 = 14.3996454784 # e^2/(4 pi epsilon0) [eV Aa]
# sqrt(eV/(Aa^2 u)) in THz (angular frequency to frequency)
THZ = np.sqrt( 1.602176634e-19 / 1e-20 / 1.66053906660e-27 ) / ( 2e12 * np.pi )
KB = 8.617333262e-5 # [eV/K]

def cell( a ):
    # Primitive cell (rows) and reciprocal vectors (rows, with 2 pi).
    A = 0.5 * a * np.array( [ [ 0, 1, 1 ], [ 1, 0, 1 ], [ 1, 1, 0 ] ], float )
    return A, 2 * np.pi * np.linalg.inv( A ).T

def ewald( a, qs, d, n = 4 ):
    # sum_l dd(1/r)(x) exp(i q.x) over x = R_l + d (x=0 left out), for each
    # q of qs (n,3): array (n,3,3). Without the G=0 term at q=0.
    A, B = cell( a )
    V = a**3 / 4
    eta = 2.0 / a
    r = np.arange( -n, n + 1 )
    idx = np.array( np.meshgrid( r, r, r, indexing = 'ij' ) ).reshape( 3, -1 ).T
    x = idx @ A + d
    rr = np.linalg.norm( x, axis = 1 )
    x, rr = x[ rr > 1e-9 ], rr[ rr > 1e-9 ]
    ex = 2 * eta / np.sqrt( np.pi ) * np.exp( -( eta * rr )**2 )
    h1 = -erfc( eta * rr ) / rr**2 - ex / rr
    h2 = 2 * erfc( eta * rr ) / rr**3 + ex * ( 2 / rr**2 + 2 * eta**2 )
    T = ( np.einsum( 'na,nb->nab', x, x ) / rr[:,None,None]**2
          * ( h2 - h1 / rr )[:,None,None]
          + np.eye( 3 ) * ( h1 / rr )[:,None,None] )
    out = np.einsum( 'qn,nab->qab', np.exp( 1j * qs @ x.T ), T )
    G = idx @ B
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

def _pair( vecs, A, B ):
    n = vecs / np.linalg.norm( vecs, axis = 1 )[:,None]
    return ( A - B ) * np.einsum( 'na,nb->nab', n, n ) + B * np.eye( 3 )

def dynmat( p, qs ):
    # Dynamical matrices (n,6,6) in eV/Aa^2 (not mass weighted) of the ions
    # (cation, anion) at wave vectors qs (n,3, 1/Aa), shells eliminated.
    a = p['a']
    u = E2 / ( 2 * a**3 / 4 ) # e^2/2v [eV/Aa^2]
    e = np.eye( 3 )
    n1 = 0.5 * a * np.concatenate( [ e, -e ] )
    n2 = 0.5 * a * np.array( [ s * e[i] + t * e[j] for i in range( 3 )
                               for j in range( i + 1, 3 )
                               for s in ( 1, -1 ) for t in ( 1, -1 ) ] )
    T0 = u * ( 2 * p['A'] + 4 * p['B'] ) # (T_kk) at q=0 [eV/Aa^2]
    # Particles: per ion its core (or the rigid ion) and maybe its shell.
    parts = [] # ( ion, charge, is_outer )
    springs = []
    for ion, sgn, al, d in ( ( 0, 1, p['alpha1'], p['d1'] ),
                             ( 1, -1, p['alpha2'], p['d2'] ) ):
        if al:
            # alpha = Y^2/(k+T0), d = -T0 Y/(k+T0), alpha in Aa^3 and T0, k
            # in e^2/Aa^3 here: Y = -T0 alpha/d, k = Y^2/alpha - T0.
            alv = al * a**3 / 4
            Y = -T0 / E2 * alv / d
            k = ( Y**2 / alv - T0 / E2 ) * E2 # [eV/Aa^2]
            parts += [ ( ion, sgn * p['Z'] - Y, False ), ( ion, Y, True ) ]
            springs.append( ( len( parts ) - 2, len( parts ) - 1, k ) )
        else:
            parts.append( ( ion, sgn * p['Z'], True ) )
    tau = ( np.zeros( 3 ), np.array( [ 0.5 * a, 0, 0 ] ) )
    G = { ( i, j ) : ewald( a, qs, tau[j] - tau[i] )
          for i in range( 2 ) for j in range( 2 ) }
    G0 = { k : ewald( a, np.zeros( ( 1, 3 ) ), tau[k[1]] - tau[k[0]] )[0]
           for k in G }
    npart, nq = len( parts ), len( qs )
    D = np.zeros( ( nq, npart, npart, 3, 3 ), complex )
    for i, ( ii, ci, _ ) in enumerate( parts ):
        for j, ( ij, cj, _ ) in enumerate( parts ):
            D[:,i,j] -= E2 * ci * cj * G[ii,ij]
            D[:,i,i] += E2 * ci * cj * G0[ii,ij].real
    outer = [ next( i for i, pt in enumerate( parts ) if pt[0] == ion
                    and pt[2] ) for ion in range( 2 ) ]
    f1 = u * _pair( n1, p['A'], p['B'] )
    ph = np.exp( 1j * qs @ n1.T )
    o1, o2 = outer
    D[:,o1,o2] -= np.einsum( 'qn,nab->qab', ph, f1 )
    D[:,o2,o1] -= np.einsum( 'qn,nab->qab', ph.conj(), f1 )
    D[:,o1,o1] += f1.sum( 0 )
    D[:,o2,o2] += f1.sum( 0 )
    for o, A2, B2 in ( ( o1, p['A1'], p['B1'] ), ( o2, p['A2'], p['B2'] ) ):
        f2 = u * _pair( n2, A2, B2 )
        D[:,o,o] += f2.sum( 0 ) - np.einsum( 'qn,nab->qab',
                                             np.exp( 1j * qs @ n2.T ), f2 )
    for i, j, k in springs:
        D[:,i,i] += k * e
        D[:,j,j] += k * e
        D[:,i,j] -= k * e
        D[:,j,i] -= k * e
    D = D.transpose( 0, 1, 3, 2, 4 ).reshape( nq, 3 * npart, 3 * npart )
    core = np.concatenate( [ np.arange( 3 * i, 3 * i + 3 )
                             for i, pt in enumerate( parts )
                             if not ( pt[2] and any( s[1] == i
                                                     for s in springs ) ) ] )
    shell = np.setdiff1d( np.arange( 3 * npart ), core )
    Dcc = D[:,core][:,:,core]
    if len( shell ):
        Dcs, Dss = D[:,core][:,:,shell], D[:,shell][:,:,shell]
        Dcc = Dcc - Dcs @ np.linalg.solve( Dss, np.conj(
            np.transpose( Dcs, ( 0, 2, 1 ) ) ) )
    return Dcc

def modes( p, qs ):
    # Frequencies (n,6, THz) and mass weighted eigenvectors (n,6,6).
    m = np.repeat( [ p['m1'], p['m2'] ], 3 )
    D = dynmat( p, qs ) / np.sqrt( np.outer( m, m ) )
    w2, v = np.linalg.eigh( 0.5 * ( D + np.conj( np.transpose( D, ( 0, 2,
                                                                   1 ) ) ) ) )
    return np.sign( w2 ) * np.sqrt( np.abs( w2 ) ) * THZ, v

def symmetry_points( a ):
    # Wave vectors (1/Aa) of Gamma (TO: q=0, LO: small q along [100]), X,
    # W and L.
    q = { 'Gamma' : ( 0, 0, 0 ), 'Gamma (LO)' : ( 1e-4, 0, 0 ),
          'X' : ( 1, 0, 0 ), 'W' : ( 1, 0.5, 0 ), 'L' : ( 0.5, 0.5, 0.5 ) }
    return { k : 2 * np.pi / a * np.array( v, float ) for k, v in q.items() }

def mesh( a, n ):
    # n^3 wave vectors (1/Aa) of a mesh shifted by half a step (no Gamma).
    _, B = cell( a )
    r = ( np.arange( n ) + 0.5 ) / n
    f = np.array( np.meshgrid( r, r, r, indexing = 'ij' ) ).reshape( 3, -1 ).T
    return f @ B

def analyse( p, n = 36, temps = ( 293.0, ), de = 0.0005, sigma = 0.0003,
             chunk = 1500 ):
    # Partial VDOS of cation and anion (normalised to 1/eV, Gaussian
    # broadening sigma eV, grid step de eV) and msd per direction (Aa^2) at
    # temps, on a shifted n^3 mesh.
    qs = mesh( p['a'], n )
    E, w = [], []
    for i in range( 0, len( qs ), chunk ):
        f, v = modes( p, qs[i:i+chunk] )
        E.append( f * 4.135667696e-3 )
        w.append( np.stack( [ ( np.abs( v[:,3*k:3*k+3,:] )**2 ).sum( 1 )
                              for k in range( 2 ) ] ) )
    E = np.concatenate( E ).ravel()
    w = np.concatenate( w, axis = 1 ).reshape( 2, -1 )
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    out = { 'egrid' : egrid }
    msd = {}
    for k, m in ( ( 0, p['m1'] ), ( 1, p['m2'] ) ):
        g = np.zeros_like( egrid )
        for i in range( 0, len( E ), 200000 ):
            g += ( w[k,i:i+200000,None] * np.exp( -0.5 * ( (
                egrid[None,:] - E[i:i+200000,None] ) / sigma )**2 ) ).sum( 0 )
        out[k] = g / np.trapezoid( g, egrid )
        # msd = hbar^2/(2 m) <coth(E/2kT)/E> / 3 per direction
        hb2m = ( 1.054571817e-34**2 / ( 2 * m * 1.66053906660e-27 )
                 / 1.602176634e-19 * 1e20 ) # [eV Aa^2]
        msd[k] = [ float( hb2m * np.sum( w[k] / E / np.tanh(
            E / ( 2 * KB * t ) ) ) / len( qs ) / 3 ) for t in temps ]
    return out, msd

def phonopy_points( ph, a, qs ):
    # Sorted frequencies (THz) of a phonopy object (cubic cell scaled to a)
    # at the wave vectors qs (dict of cartesian vectors, 1/Aa, for a).
    ap = 2 * ph.primitive.cell[0][1]
    q = { k : ph.primitive.cell @ ( v * a / ap ) / ( 2 * np.pi )
          for k, v in qs.items() }
    ph.run_qpoints( list( q.values() ) )
    return { k : [ round( float( x ), 3 ) for x in sorted( f ) ]
             for k, f in zip( q, ph.qpoints.frequencies, strict = True ) }

def write( model, key, title, phonondb, qs, n = 40,
           temps = ( 0.0, *range( 25, 1001, 25 ) ) ):
    # Writes output/vdos_<key>.txt (VDOS per element, with the masses of
    # NCrystal) and output/shellmodel.json (frequencies at the wave vectors
    # qs of the model, with the masses of model, and of phonondb, and msd per
    # element at temps), for the material of the running script.
    els = [ NC.atomDB( model[k] ) for k in ( 'el1', 'el2' ) ]
    p = dict( model, m1 = els[0].averageMassAMU(),
              m2 = els[1].averageMassAMU() )
    pts = { k : [ round( float( x ), 3 ) for x in modes( model, q[None,:]
                                                         )[0][0] ]
            for k, q in qs.items() }
    curves, msd = analyse( p, n = n, temps = [ max( t, 0.01 )
                                               for t in temps ] )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / f'vdos_{key}.txt', {
        'curves' : { 'egrid' : curves['egrid'], model['el1'] : curves[0],
                     model['el2'] : curves[1] } }, title )
    res = { 'model' : model, 'mesh' : n, 'frequencies_THz' : {
        'model' : pts,
        'phonondb' : phonopy_points( phonons.load( phonondb ), model['a'],
                                     qs ) },
            'msd' : { 'temperatures' : list( temps ),
                      model['el1'] : [ round( x, 6 ) for x in msd[0] ],
                      model['el2'] : [ round( x, 6 ) for x in msd[1] ] } }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )
