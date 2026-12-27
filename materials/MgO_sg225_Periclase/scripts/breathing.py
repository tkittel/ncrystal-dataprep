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


# Phonons of MgO from the breathing shell model of M. J. L. Sangster, G.
# Peckham and D. H. Saunderson, J. Phys. C 3 (1970) 1026: rigid Mg ions,
# O ions with a shell (charge Y, core-shell spring K) that can also change
# its radius (breathing, spring G). Short-range forces act between the
# shells of nearest neighbours (A radial, B tangential) and of O second
# neighbours (A' radial, B' tangential in the (100) plane of the bond, D'
# normal to it), in units of e^2/2v, K and G in units of e^2/v (v: volume
# of the primitive cell). A breathing shell moves the part of it nearest a
# neighbour along the bond, so it adds to the radial stretch of its bonds.
# Without breathing (G infinite) and with D'=B' this is the shell model of
# ncdataprep.rocksalt (checked in shellmodel.py). Coulomb terms with the
# Ewald sums of ncdataprep.rocksalt.

import numpy as np

from ncdataprep import rocksalt

E2 = rocksalt.E2

def _bonds( a ):
    # Nearest neighbour (Mg at 0 to O) and O-O bonds: (vector, radial unit,
    # in-plane tangential unit, unit normal to the plane of the bond or
    # None for the two tangential directions of a nearest neighbour bond).
    e = np.eye( 3 )
    nn = [ s * e[i] for i in range( 3 ) for s in ( 1, -1 ) ]
    oo = []
    for i in range( 3 ):
        for j in range( i + 1, 3 ):
            k = 3 - i - j
            for s in ( 1, -1 ):
                for t in ( 1, -1 ):
                    r = s * e[i] + t * e[j]
                    n = r / np.sqrt( 2 )
                    oo.append( ( 0.5 * a * r, n, np.cross( n, e[k] ), e[k] ) )
    return [ 0.5 * a * r for r in nn ], oo

def dynmat( p, qs ):
    # Dynamical matrices (n,6,6) in eV/Aa^2 (not mass weighted) of the ions
    # (Mg, O) at wave vectors qs (n,3, 1/Aa), shell and breathing
    # eliminated. p: a, A, B, A', B', D', K, G (None: no breathing), Z, Y.
    a, nq = p['a'], len( qs )
    v = a**3 / 4
    u = E2 / ( 2 * v ) # e^2/2v [eV/Aa^2]
    breathe = p['G'] is not None
    nd = 10 if breathe else 9 # Mg (3), O core (3), O shell (3), breathing
    MG, OC, OS, BR = slice( 0, 3 ), slice( 3, 6 ), slice( 6, 9 ), 9
    D = np.zeros( ( nq, nd, nd ), complex )

    def spring( k, L ):
        # Adds k |L.x|^2 / 2 for linear forms L (nq, nd).
        D[:] += k * np.einsum( 'qi,qj->qij', L.conj(), L )

    nn, oo = _bonds( a )
    for r in nn:
        ph = np.exp( 1j * qs @ r )
        n = r / np.linalg.norm( r )
        t = np.linalg.svd( n[None,:] )[2][1:]
        for d, k, br in ( ( n, p['A'], True ), ( t[0], p['B'], False ),
                          ( t[1], p['B'], False ) ):
            L = np.zeros( ( nq, nd ), complex )
            L[:,OS] = ph[:,None] * d
            L[:,MG] = -d
            if br and breathe:
                L[:,BR] = -ph
            spring( u * k, L )
    for r, n, t1, t2 in oo:
        ph = np.exp( 1j * qs @ r )
        for d, k, br in ( ( n, p['A1'], True ), ( t1, p['B1'], False ),
                          ( t2, p['D1'], False ) ):
            L = np.zeros( ( nq, nd ), complex )
            L[:,OS] = ( ph - 1 )[:,None] * d
            if br and breathe:
                L[:,BR] = -( ph + 1 )
            # each O-O bond is counted from both ends
            spring( 0.5 * u * k, L )
    for i in range( 3 ):
        L = np.zeros( ( nq, nd ), complex )
        L[:,6+i], L[:,3+i] = 1, -1
        spring( p['K'] * 2 * u, L )
    if breathe:
        D[:,BR,BR] += p['G'] * 2 * u
    # Coulomb: Mg (Z), O core (-Z-Y), O shell (Y).
    tau = ( np.zeros( 3 ), np.array( [ 0.5 * a, 0, 0 ] ) )
    parts = ( ( MG, 0, p['Z'] ), ( OC, 1, -p['Z'] - p['Y'] ),
              ( OS, 1, p['Y'] ) )
    for si, ii, ci in parts:
        for sj, ij, cj in parts:
            G = rocksalt.ewald( a, qs, tau[ij] - tau[ii] )
            G0 = rocksalt.ewald( a, np.zeros( ( 1, 3 ) ),
                                 tau[ij] - tau[ii] )[0].real
            D[:,si,sj] -= E2 * ci * cj * G
            D[:,si,si] += E2 * ci * cj * G0
    c, s = np.arange( 6 ), np.arange( 6, nd )
    Dcs = D[:,c][:,:,s]
    return D[:,c][:,:,c] - Dcs @ np.linalg.solve(
        D[:,s][:,:,s], np.conj( np.transpose( Dcs, ( 0, 2, 1 ) ) ) )

def modes( p, qs ):
    # Frequencies (n,6, THz) and mass weighted eigenvectors (n,6,6).
    m = np.repeat( [ p['m1'], p['m2'] ], 3 )
    D = dynmat( p, qs ) / np.sqrt( np.outer( m, m ) )
    w2, vec = np.linalg.eigh( 0.5 * ( D + np.conj( np.transpose(
        D, ( 0, 2, 1 ) ) ) ) )
    return np.sign( w2 ) * np.sqrt( np.abs( w2 ) ) * rocksalt.THZ, vec
