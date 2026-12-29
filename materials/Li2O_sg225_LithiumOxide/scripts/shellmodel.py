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


# Phonons of the shell model of T. W. D. Farley, W. Hayes, S. Hull, R. Ward,
# M. T. Hutchings and M. Alba, Solid State Ionics 28-30 (1988) 189, fitted to
# their inelastic neutron scattering data of 7Li2O at 293 K and to the zone
# centre frequencies of Osaka and Shindo (1984), with the parameters of their
# Table 1 as defined in the appendix of M. M. Elcombe, J. Phys. C 5 (1972)
# 2702 (the model of Elcombe and Pryor). Here O takes the place of Sr, Li
# that of F. Short-range forces (radial A, tangential B, in e^2/v with v the
# volume of the primitive cell) act between the shells: O-Li (A1, B1), Li-Li
# at a/2 (A2, B2), O-O (A3, B3) and Li-Li at a/sqrt(2) (A4, B4). Charges
# -2z (O) and z (Li), cores and shells point charges with Ewald sums
# (ncdataprep.rocksalt.ewald). Polarisabilities alpha = Y^2/(k+T) and
# d = -T Y/(k+T), with Y the shell charge, k the core-shell spring and
# T = 8/3 (A1+2B1) for O, 4/3 (A1+2B1) for Li.
#
# Three signs differ from those printed (see README.md): d(O) = +0.76 and
# d(Li) = -0.02 e (printed -0.76 and 0.02: with the printed signs the model
# is unstable, and the paper states no sign convention for d), and B2 =
# +0.09 e^2/v (printed -0.09: only so does the model give the elastic
# constants stated in the same paper and the Raman frequency it was fitted
# to).
#
# Writes the VDOS per element (natural Li), msd at several temperatures,
# elastic constants, frequencies at the zone centre and the branches along
# (xi,0,0), (xi,xi,0) and (xi,xi,xi).

import csv
import json

import NCrystal as NC
import numpy as np
from scipy.optimize import linear_sum_assignment

from ncdataprep import matutils, phonons
from ncdataprep.rocksalt import E2, THZ, cell, ewald, mesh

THZ_MEV = 4.135667696
KB = 8.617333262e-5 # eV/K
GPA = 160.21766208 # eV/Aa^3 in GPa
SQ3 = np.sqrt( 3 )

# Lattice parameter of 7Li2O at 293 K (S. Hull et al., J. Nucl. Mater. 160
# (1988) 125, eq. (4)), the temperature of the fit.
a = 4.611

DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }

def parameters():
    # The model of Table 1 with the two changes described above.
    with ( matutils.subdir( 'input' ) / 'farley1988_table1.csv' ).open() as f:
        r = { x['parameter'] : float( x['value'] ) for x in csv.DictReader(
            line for line in f if not line.startswith( '#' ) ) }
    p = { k : r[k] for k in ( 'A1', 'B1', 'A2', 'B2', 'A3', 'B3', 'A4',
                              'B4' ) }
    assert r['B2'] == -0.09
    p['B2'] = 0.09
    p.update( a = a, z = r['z(Li)'], alpha_O = r['alpha(O)'],
              d_O = -r['d(O)'], alpha_Li = r['alpha(Li)'],
              d_Li = -r['d(Li)'] )
    return p

def neighbours( d0, dist ):
    # Vectors R + d0 (R of the fcc lattice) of length dist.
    A, _ = cell( a )
    r = np.arange( -3, 4 )
    x = np.array( np.meshgrid( r, r, r, indexing = 'ij' ) ).reshape(
        3, -1 ).T @ A + d0
    return x[ np.abs( np.linalg.norm( x, axis = 1 ) - dist ) < 1e-6 ]

def dynmat( p, qs ):
    # Dynamical matrices (n,9,9, eV/Aa^2, not mass weighted) of O, Li1, Li2
    # at the wave vectors qs (n,3, 1/Aa), shells eliminated.
    v = a**3 / 4
    u = E2 / v # e^2/v in eV/Aa^2
    tau = ( np.zeros( 3 ), a / 4 * np.ones( 3 ), -a / 4 * np.ones( 3 ) )
    charge = ( -2 * p['z'], p['z'], p['z'] )
    T1 = p['A1'] + 2 * p['B1']
    shells = ( ( p['alpha_O'], p['d_O'], 8 / 3 * T1 ),
               ( p['alpha_Li'], p['d_Li'], 4 / 3 * T1 ),
               ( p['alpha_Li'], p['d_Li'], 4 / 3 * T1 ) )
    parts, springs = [], [] # parts: ( ion, charge, outer )
    for ion, ( alpha, d, T ) in enumerate( shells ):
        al = alpha / v
        Y = -T * al / d
        parts += [ ( ion, charge[ion] - Y, False ), ( ion, Y, True ) ]
        springs.append( ( len( parts ) - 2, len( parts ) - 1,
                          ( Y**2 / al - T ) * u ) )
    G = { ( i, j ) : ewald( a, qs, tau[j] - tau[i] ) for i in range( 3 )
          for j in range( 3 ) }
    G0 = { k : ewald( a, np.zeros( ( 1, 3 ) ), tau[k[1]] - tau[k[0]] )[0]
           for k in G }
    n, nq = len( parts ), len( qs )
    D = np.zeros( ( nq, n, n, 3, 3 ), complex )
    for i, ( ii, ci, _ ) in enumerate( parts ):
        for j, ( ij, cj, _ ) in enumerate( parts ):
            D[:,i,j] -= E2 * ci * cj * G[ii,ij]
            D[:,i,i] += E2 * ci * cj * G0[ii,ij].real
    outer = [ next( i for i, pt in enumerate( parts ) if pt[0] == ion
                    and pt[2] ) for ion in range( 3 ) ]
    pairs = ( ( 0, 1, a * SQ3 / 4, 1 ), ( 0, 2, a * SQ3 / 4, 1 ),
              ( 1, 0, a * SQ3 / 4, 1 ), ( 2, 0, a * SQ3 / 4, 1 ),
              ( 1, 2, a / 2, 2 ), ( 2, 1, a / 2, 2 ),
              ( 0, 0, a / np.sqrt( 2 ), 3 ), ( 1, 1, a / np.sqrt( 2 ), 4 ),
              ( 2, 2, a / np.sqrt( 2 ), 4 ) )
    for ii, jj, dist, k in pairs:
        r = neighbours( tau[jj] - tau[ii], dist )
        e = r / np.linalg.norm( r, axis = 1 )[:,None]
        A, B = p[f'A{k}'], p[f'B{k}']
        f = u * ( ( A - B ) * np.einsum( 'na,nb->nab', e, e )
                  + B * np.eye( 3 ) )
        D[:,outer[ii],outer[jj]] -= np.einsum( 'qn,nab->qab',
                                             np.exp( 1j * qs @ r.T ), f )
        D[:,outer[ii],outer[ii]] += f.sum( 0 )
    for i, j, k in springs:
        for x, y, s in ( ( i, i, 1 ), ( j, j, 1 ), ( i, j, -1 ),
                         ( j, i, -1 ) ):
            D[:,x,y] += s * k * np.eye( 3 )
    D = D.transpose( 0, 1, 3, 2, 4 ).reshape( nq, 3 * n, 3 * n )
    core = np.concatenate( [ np.arange( 3 * i, 3 * i + 3 )
                             for i, pt in enumerate( parts ) if not pt[2] ] )
    shell = np.setdiff1d( np.arange( 3 * n ), core )
    Dcs = D[:,core][:,:,shell]
    return D[:,core][:,:,core] - Dcs @ np.linalg.solve(
        D[:,shell][:,:,shell], np.conj( np.transpose( Dcs, ( 0, 2, 1 ) ) ) )

def modes( p, qs, masses ):
    # Frequencies (n,9, THz) and mass weighted eigenvectors (n,9,9), with
    # masses (O, Li) in u.
    m = np.repeat( [ masses[0], masses[1], masses[1] ], 3 )
    D = dynmat( p, qs ) / np.sqrt( np.outer( m, m ) )
    w2, ev = np.linalg.eigh( 0.5 * ( D + np.conj( np.transpose( D, ( 0, 2,
                                                                    1 ) ) ) ) )
    return np.sign( w2 ) * np.sqrt( np.abs( w2 ) ) * THZ, ev

def elastic( p, masses ):
    # C11, C12, C44 (GPa) from the sound velocities at small q along [100]
    # and [110] (mass independent: rho v^2).
    k = 0.002
    rho = ( masses[0] + 2 * masses[1] ) / ( a**3 / 4 ) # u/Aa^3
    v2 = {}
    for name, d in ( ( '100', ( 1, 0, 0 ) ), ( '110', ( 1, 1, 0 ) ) ):
        f = np.sort( modes( p, ( k * np.array( d ) / np.linalg.norm( d ) )
                            [None,:], masses )[0][0] )[:3]
        v2[name] = ( f / THZ / k )**2 # eV/u
    c11 = rho * v2['100'][2]
    c44 = rho * v2['100'][0]
    c12 = 2 * rho * v2['110'][2] - c11 - 2 * c44
    return { 'C11' : GPA * c11, 'C12' : GPA * c12, 'C44' : GPA * c44 }

def gamma( p, masses ):
    # Frequencies (THz) at the zone centre: TO (T1u), Raman (T2g) and LO
    # (along [100]).
    f0 = modes( p, np.zeros( ( 1, 3 ) ), masses )[0][0]
    f1 = modes( p, np.array( [ [ 1e-5, 0, 0 ] ] ), masses )[0][0]
    return { 'TO' : float( f0[3] ), 'Raman' : float( f0[6] ),
             'LO' : float( f1[-1] ) }

def bands( p, masses ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi, followed
    # through crossings by the overlap of the eigenvectors at neighbouring
    # wave vectors, and the largest second difference along a branch. At
    # xi=0 the non-analytic term is that of the direction.
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        q = np.outer( np.maximum( xi, 1e-5 ), h ) * 2 * np.pi / a
        f, ev = modes( p, q, masses )
        order = [ np.arange( 9 ) ]
        for i in range( 1, len( xi ) ):
            o = np.abs( np.einsum( 'ab,ac->bc', ev[i-1][:,order[-1]].conj(),
                                   ev[i] ) )**2
            order.append( linear_sum_assignment( -o )[1] )
        b = np.array( [ f[i][order[i]] for i in range( len( xi ) ) ] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in y ]
                           for y in b.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( b, 2, axis = 0 ) ).max() ), 4 ) }
    return out

TEMPS = ( 0.0, *range( 25, 1001, 25 ), 293.15, 873.0 )

def analyse( p, masses, n = 40, de = 0.0005, sigma = 0.0003 ):
    # Partial VDOS per element (normalised to 1/eV) and msd (Aa^2) at TEMPS,
    # on a shifted n^3 mesh.
    qs = mesh( a, n )
    E, w = [], []
    for i in range( 0, len( qs ), 500 ):
        f, ev = modes( p, qs[i:i+500], masses )
        E.append( f * THZ_MEV * 1e-3 )
        w.append( np.stack( [ ( np.abs( ev[:,3*k:3*k+3,:] )**2 ).sum( 1 )
                              for k in range( 3 ) ] ) )
    E = np.concatenate( E ).ravel()
    w = np.concatenate( w, axis = 1 ).reshape( 3, -1 )
    w = { 'O' : w[0], 'Li' : 0.5 * ( w[1] + w[2] ) }
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves = { 'egrid' : egrid }
    msd = { 'temperatures' : list( TEMPS ) }
    for el, m in ( ( 'O', masses[0] ), ( 'Li', masses[1] ) ):
        g = np.zeros_like( egrid )
        for i in range( 0, len( E ), 20000 ):
            g += ( w[el][i:i+20000,None] * np.exp( -0.5 * ( (
                egrid[None,:] - E[i:i+20000,None] ) / sigma )**2 ) ).sum( 0 )
        curves[el] = g / np.trapezoid( g, egrid )
        hb2m = ( 1.054571817e-34**2 / ( 2 * m * 1.66053906660e-27 )
                 / 1.602176634e-19 * 1e20 ) # eV Aa^2
        msd[el] = [ round( float( hb2m * np.sum( w[el] / E / np.tanh(
            E / ( 2 * KB * max( t, 0.01 ) ) ) ) / len( qs ) / 3 ), 6 )
                    for t in TEMPS ]
    return curves, msd, float( E.min() ), float( E.max() )

def mass_effect( p, nat, li7 ):
    # msd of Li at 293.15K with 7Li / that with natural Li (16^3 mesh).
    i = TEMPS.index( 293.15 )
    m = [ analyse( p, masses, n = 16 )[1]['Li'][i] for masses in ( nat,
                                                                  li7 ) ]
    return m[1] / m[0]

def main():
    p = parameters()
    nat = ( NC.atomDB( 'O' ).averageMassAMU(),
            NC.atomDB( 'Li' ).averageMassAMU() )
    li7 = ( nat[0], NC.atomDB( 'Li7' ).averageMassAMU() )
    curves, msd, emin, emax = analyse( p, nat )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_farley.txt', { 'curves' : curves },
                          'Li2O from the shell model of Farley et al. 1988' )
    printed = dict( p, B2 = -0.09, d_O = -p['d_O'], d_Li = -p['d_Li'] )
    res = { 'model' : p, 'cell' : a, 'masses' : { 'natural' : nat,
                                                    '7Li' : li7 },
            'elastic_GPa' : { k : round( x, 2 ) for k, x in
                              elastic( p, nat ).items() },
            'elastic_GPa_B2_as_printed' : { k : round( x, 2 ) for k, x in
                                            elastic( dict( p, B2 = -0.09 ),
                                                     nat ).items() },
            'gamma_THz' : { k : round( x, 4 ) for k, x in
                            gamma( p, nat ).items() },
            'gamma_THz_7Li' : { k : round( x, 4 ) for k, x in
                                gamma( p, li7 ).items() },
            'gamma_THz_B2_as_printed' : { k : round( x, 4 ) for k, x in
                                          gamma( dict( p, B2 = -0.09 ),
                                                 nat ).items() },
            'printed_d_stable' : bool( modes( printed, np.zeros( ( 1, 3 ) ),
                                              nat )[0].min() > -0.01 ),
            'msd_Li_293.15K_7Li_over_natural' : round(
                mass_effect( p, nat, li7 ), 5 ),
            'mesh' : 40, 'energy_range_eV' : [ round( emin, 5 ),
                                               round( emax, 5 ) ],
            'msd' : msd, 'bands' : bands( p, nat ) }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
