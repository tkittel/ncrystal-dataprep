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


# Phonons of the shell model of J. P. Hurrell and V. J. Minkiewicz, Solid
# State Commun. 8 (1970) 463, fitted to their inelastic neutron scattering
# data of BaF2 at room temperature (parameters of their Table 2, lattice
# parameter 6.2 Aa as in the publication). The model is that of
# ncdataprep.rocksalt (R. A. Cowley et al. 1963, the parameters as defined by
# W. J. L. Buyers 1967) for the fluorite structure: axially symmetric
# short-range forces between the shells (A, B in units of e^2/2v, v the
# volume of the primitive cell) of Ba-F, F-F and Ba-Ba neighbours, ionic
# charges Z (Ba) and -Z/2 (F), and per ion the electrical polarisability
# alpha (units of v) and the short-range polarisability d (e), with alpha =
# Y^2/(k+T0) and d = -T0 Y/(k+T0), Y the shell charge, k the core-shell
# constant and T0 the self term of all short-range forces on the shell.
# Written: output/vdos_shellmodel.txt (VDOS per element, masses of NCrystal)
# and output/shellmodel.json (frequencies at Gamma, sound velocities, the
# limiting Debye temperature, the branches along (xi,0,0), (xi,xi,0) and
# (xi,xi,xi), and the msd per element against temperature).

import csv
import json

import NCrystal as NC
import numpy as np
import spglib
from scipy.optimize import linear_sum_assignment

from ncdataprep import matutils, phonons
from ncdataprep.rocksalt import E2, THZ, _pair, cell, ewald

def table2():
    # Parameters of Table 2 of Hurrell and Minkiewicz (1970), from input/.
    # A1, B1: Ba-F, A2, B2: F-F (fluorine 1 - fluorine 2), A3, B3: Ba-Ba,
    # alpha1, alpha2, d1, d2: polarisabilities of Ba and F, Z: ionic charge.
    f = matutils.subdir( 'input' ) / 'hurrell1970_table2.csv'
    r = csv.DictReader( line for line in f.read_text().splitlines()
                        if not line.startswith( '#' ) )
    return { x['symbol'] : float( x['value'] ) for x in r }

model = { 'a' : 6.2, **table2() }
THZ_EV = 4.135667696e-3
KB = 8.617333262e-5
# Directions of the branches, as in scripts/phonons.py.
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )

def masses():
    return [ NC.atomDB( e ).averageMassAMU() for e in ( 'Ba', 'F', 'F' ) ]

def _lattice_vector( v, a ):
    # Whether v (Aa) is a vector of the fcc lattice of the cubic cell a.
    x = v / ( a / 2 )
    return np.allclose( x, np.round( x ) ) and round( x.sum() ) % 2 == 0

def dynmat( p, qs ):
    # Dynamical matrices (n,9,9) in eV/Aa^2 (not mass weighted) of the ions
    # (Ba, F1, F2) at wave vectors qs (n,3, 1/Aa), shells eliminated.
    a = p['a']
    u = E2 / ( 2 * a**3 / 4 ) # e^2/2v [eV/Aa^2]
    e = np.eye( 3 )
    tau = [ np.zeros( 3 ), np.full( 3, a / 4 ), np.full( 3, 3 * a / 4 ) ]
    charge = [ p['Z'], -p['Z'] / 2, -p['Z'] / 2 ]
    sgn = ( 1, -1 )
    n_bf = 0.25 * a * np.array( [ ( s, t, w ) for s in sgn for t in sgn
                                  for w in sgn ], float )
    n_ff = 0.5 * a * np.concatenate( [ e, -e ] )
    n_bb = 0.5 * a * np.array( [ s * e[i] + t * e[j] for i in range( 3 )
                                 for j in range( i + 1, 3 ) for s in sgn
                                 for t in sgn ] )
    # Self terms (q=0) of the short-range forces on the shells, per ion.
    t0 = { 0 : u * ( ( 8 * p['A1'] + 16 * p['B1'] ) / 3
                     + 4 * p['A3'] + 8 * p['B3'] ),
           1 : u * ( ( 4 * p['A1'] + 8 * p['B1'] ) / 3
                     + 2 * p['A2'] + 4 * p['B2'] ) }
    parts, springs = [], [] # parts: ( ion, charge ), core then shell
    for ion in range( 3 ):
        k = min( ion, 1 )
        al = p[f'alpha{k + 1}'] * a**3 / 4
        Y = -t0[k] / E2 * al / p[f'd{k + 1}']
        kc = ( Y**2 / al - t0[k] / E2 ) * E2 # [eV/Aa^2]
        parts += [ ( ion, charge[ion] - Y ), ( ion, Y ) ]
        springs.append( ( 2 * ion, 2 * ion + 1, kc ) )
    G = { ( i, j ) : ewald( a, qs, tau[j] - tau[i] )
          for i in range( 3 ) for j in range( 3 ) }
    G0 = { k : ewald( a, np.zeros( ( 1, 3 ) ), tau[k[1]] - tau[k[0]] )[0]
           for k in G }
    npart, nq = len( parts ), len( qs )
    D = np.zeros( ( nq, npart, npart, 3, 3 ), complex )
    for i, ( ii, ci ) in enumerate( parts ):
        for j, ( ij, cj ) in enumerate( parts ):
            D[:,i,j] -= E2 * ci * cj * G[ii,ij]
            D[:,i,i] += E2 * ci * cj * G0[ii,ij].real

    def pairs( i, j, vecs, A, B ):
        # Short-range forces between the shells of ion i and its neighbours
        # of sublattice j among vecs (from ion i).
        vs = np.array( [ v for v in vecs
                         if _lattice_vector( v - ( tau[j] - tau[i] ), a ) ] )
        f = u * _pair( vs, A, B )
        D[:,2*i+1,2*j+1] -= np.einsum( 'qn,nab->qab',
                                       np.exp( 1j * qs @ vs.T ), f )
        D[:,2*i+1,2*i+1] += f.sum( 0 )
    for j in ( 1, 2 ):
        pairs( 0, j, n_bf, p['A1'], p['B1'] )
        pairs( j, 0, n_bf, p['A1'], p['B1'] )
    pairs( 1, 2, n_ff, p['A2'], p['B2'] )
    pairs( 2, 1, n_ff, p['A2'], p['B2'] )
    pairs( 0, 0, n_bb, p['A3'], p['B3'] )
    for i, j, k in springs:
        D[:,i,i] += k * e
        D[:,j,j] += k * e
        D[:,i,j] -= k * e
        D[:,j,i] -= k * e
    D = D.transpose( 0, 1, 3, 2, 4 ).reshape( nq, 3 * npart, 3 * npart )
    core = np.concatenate( [ np.arange( 6 * i, 6 * i + 3 )
                             for i in range( 3 ) ] )
    shell = np.setdiff1d( np.arange( 3 * npart ), core )
    Dcs, Dss = D[:,core][:,:,shell], D[:,shell][:,:,shell]
    return D[:,core][:,:,core] - Dcs @ np.linalg.solve(
        Dss, np.conj( np.transpose( Dcs, ( 0, 2, 1 ) ) ) )

def modes( p, qs, chunk = 400 ):
    # Frequencies (n,9, THz) and mass weighted eigenvectors (n,9,9).
    m = np.repeat( masses(), 3 )
    fs, vs = [], []
    for i in range( 0, len( qs ), chunk ):
        D = dynmat( p, qs[i:i+chunk] ) / np.sqrt( np.outer( m, m ) )
        w2, v = np.linalg.eigh( 0.5 * ( D + np.conj( np.transpose(
            D, ( 0, 2, 1 ) ) ) ) )
        fs.append( np.sign( w2 ) * np.sqrt( np.abs( w2 ) ) * THZ )
        vs.append( v )
    return np.concatenate( fs ), np.concatenate( vs )

def cart( p, h ):
    # Wave vector (1/Aa) of h in units of 2 pi/a of the cubic cell.
    return 2 * np.pi / p['a'] * np.asarray( h, float )

def gamma( p ):
    # Frequencies (THz) at Gamma (TO and Raman, q=0) and of the LO mode
    # (small q along [100]).
    f0 = modes( p, cart( p, [ [ 0, 0, 0 ] ] ) )[0][0]
    f1 = modes( p, cart( p, [ [ 1e-4, 0, 0 ] ] ) )[0][0]
    return { 'TO' : round( float( f0[3] ), 4 ),
             'Raman' : round( float( f0[6] ), 4 ),
             'LO' : round( float( f1[-1] ), 4 ) }

def sound( p, k = 0.005 ):
    # Sound velocities (km/s) of SOUND, from the acoustic branch with the
    # largest overlap with the polarisation (k in 1/Aa, no 2 pi).
    m = np.sqrt( np.repeat( masses(), 3 ).reshape( 3, 3 ) )
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, float ) / np.linalg.norm( dirn )
        pp = np.array( pol, float ) / np.linalg.norm( pol )
        f, v = modes( p, ( 2 * np.pi * k * d )[None,:] )
        w = []
        for i in range( 3 ):
            x = ( m * v[0][:,i].reshape( 3, 3 ) ).sum( 0 )
            w.append( abs( np.vdot( pp, x ) )**2 / np.vdot( x, x ).real )
        out.append( [ name, plbl, round( float(
            f[0][int( np.argmax( w ) )] / k / 10 ), 4 ) ] )
    return out

def debye0( p, k = 0.005, n = 400 ):
    # Limiting Debye temperature (K) from the acoustic branches at k (1/Aa,
    # no 2 pi) in n directions, as in scripts/phonons.py.
    i = np.arange( n ) + 0.5
    z = 1 - 2 * i / n
    phi = np.pi * ( 1 + 5**0.5 ) * i
    dirs = np.c_[ np.sqrt( 1 - z * z ) * np.cos( phi ),
                  np.sqrt( 1 - z * z ) * np.sin( phi ), z ]
    f = modes( p, 2 * np.pi * k * dirs )[0][:,:3]
    inv3 = np.mean( np.sum( ( f * 1e12 / ( k * 1e10 ) )**-3.0, axis = 1 ) )
    nv = 3 / ( p['a']**3 / 4 ) * 1e30
    return float( 6.62607015e-34 / 1.380649e-23
                  * ( 9 * nv / ( 4 * np.pi * inv3 ) )**( 1 / 3 ) )

def bands( p ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi, followed
    # through crossings by the overlap of the eigenvectors at neighbouring
    # wave vectors, and per direction the largest second difference of any
    # branch. The non-analytic term at xi=0 is that of the direction.
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        f, v = modes( p, cart( p, np.outer( np.maximum( xi, 1e-4 ), h ) ) )
        br = [ f[0] ]
        for i in range( 1, len( xi ) ):
            # assignment with the largest total overlap (degenerate modes
            # share a frequency, so their order among them does not matter)
            ov = np.abs( np.conj( v[i - 1] ).T @ v[i] )**2
            order = linear_sum_assignment( -ov )[1]
            v[i] = v[i][:, order]
            f[i] = f[i][order]
            br.append( f[i] )
        br = np.array( br )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in br.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( br, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def mesh( p, n ):
    # Irreducible wave vectors (1/Aa) of a Gamma centred n^3 mesh of the
    # primitive cell, and their weights (normalised), with Gamma left out.
    A, B = cell( p['a'] )
    a = p['a']
    m, grid = spglib.get_ir_reciprocal_mesh(
        [ n ] * 3, ( A, [ [ 0, 0, 0 ], [ 0.25 ] * 3, [ 0.75 ] * 3 ],
                     [ 56, 9, 9 ] ), is_shift = [ 0, 0, 0 ] )
    ir, w = np.unique( m, return_counts = True )
    keep = np.any( grid[ir] != 0, axis = 1 )
    assert a == p['a']
    return ( grid[ir][keep] / n ) @ B, w[keep] / w.sum()

def analyse( p, n = 48, de = 0.0005, sigma = 0.0003,
             temps = ( 0.01, *range( 25, 1001, 25 ) ) ):
    # Partial VDOS of Ba and F (normalised to 1/eV, Gaussian broadening
    # sigma eV, grid step de eV) and msd (Aa^2, mean over directions) at
    # temps, on the irreducible part of a Gamma centred n^3 mesh (the mean
    # over the atoms of an element is invariant under the symmetry
    # operations).
    qs, w = mesh( p, n )
    f, v = modes( p, qs )
    E = f * THZ_EV
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves, msd = { 'egrid' : egrid }, {}
    ms = masses()
    for el, ks in ( ( 'Ba', ( 0, ) ), ( 'F', ( 1, 2 ) ) ):
        wk = sum( ( np.abs( v[:,3*k:3*k+3,:] )**2 ).sum( 1 ) for k in ks )
        wk = w[:,None] * wk / len( ks )
        g = ( wk.ravel()[None,:] * np.exp( -0.5 * ( (
            egrid[:,None] - E.ravel()[None,:] ) / sigma )**2 ) ).sum( 1 )
        curves[el] = g / np.trapezoid( g, egrid )
        hb2m = phonons._hbar2_2amu / ms[ks[0]]
        msd[el] = [ round( float( hb2m / 3 * ( wk / E / np.tanh(
            E / ( 2 * KB * t ) ) ).sum() ), 7 ) for t in temps ]
    return curves, { 'temperatures' : list( temps ), **msd }

def main():
    p = model
    curves, msd = analyse( p )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_shellmodel.txt', { 'curves' : curves },
                          'BaF2 from the shell model of Hurrell and'
                          ' Minkiewicz 1970' )
    res = { 'model' : model, 'mesh' : 48, 'gamma' : gamma( p ),
            'sound' : sound( p ), 'debye0' : round( debye0( p ), 1 ),
            'bands' : bands( p ), 'msd' : msd }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
