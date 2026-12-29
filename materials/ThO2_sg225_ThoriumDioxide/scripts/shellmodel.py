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



# Phonons of ThO2 from the shell model of K. Clausen et al., J. Chem. Soc.,
# Faraday Trans. 2 83 (1987) 1109, fitted to the phonon dispersion they
# measured at 293 K by inelastic neutron scattering and to the zone centre
# energies of optical spectroscopy. Parameters of their Table 1 in the
# notation of Elcombe and Pryor (J. Phys. C 3 (1970) 492): short-range force
# constants A, B in units of e^2/v (v: volume of the primitive cell) between
# the shells, for 1 Th-O (nearest neighbours), 2 O-O (nearest, a/2), 3 Th-Th
# (a/sqrt2) and 4 O-O (second, a/sqrt2), the electrical polarisabilities
# alpha (Aa^3) and the mechanical polarisabilities d (e) of Th and O, and the
# charge of Th, Z = 4 (O: -2). As in ncdataprep.rocksalt, alpha = Y^2/(k+R)
# and d = -R Y/(k+R) with R the on-site short-range force constant of the
# nearest neighbours: this gives the shell charges Y and core-shell constants
# k of the table (checked below). Cores and shells are point charges, with
# Ewald sums for the Coulomb terms (ncdataprep.rocksalt.ewald, the same fcc
# lattice). The lattice parameter is the room temperature one (Osborne and
# Westrum: 5.597 Aa), the masses those of NCrystal.
# Written to output/: the VDOS per element (vdos_clausen.txt) and
# shellmodel.json: the quantities the table derives from the parameters
# (shell charges, core-shell constants, elastic constants from the sound
# velocities, LO and TO energies, dielectric constants) beside those of
# the table, frequencies at the symmetry points, sound velocities, the
# limiting Debye temperature, msd per element and the branches along
# (xi,0,0), (xi,xi,0) and (xi,xi,xi) (as scripts/phonons.py).

import csv
import json

import NCrystal as NC
import numpy as np
from scipy.optimize import linear_sum_assignment

from ncdataprep import matutils, phonons, rocksalt

E2 = rocksalt.E2
THZ = rocksalt.THZ
THZ2EV = 4.135667696e-3
KB = 8.617333262e-5
A_CELL = 5.597
# Pairs of the short-range force constants: (ion types, distance / a).
SHELLS = { 1 : ( ( 'M', 'O' ), np.sqrt( 3 ) / 4 ), 2 : ( ( 'O', 'O' ), 0.5 ),
           3 : ( ( 'M', 'M' ), np.sqrt( 0.5 ) ),
           4 : ( ( 'O', 'O' ), np.sqrt( 0.5 ) ) }
TYPES = ( 'M', 'O', 'O' )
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

def table():
    # {parameter: value} of input/clausen1987_table1.csv, column ThO2.
    lines = [ ln for ln in ( matutils.subdir( 'input' )
                             / 'clausen1987_table1.csv' ).read_text()
              .splitlines() if not ln.startswith( '#' ) ]
    return { r['parameter'] : float( r['ThO2'] )
             for r in csv.DictReader( lines ) if r['ThO2'] }

def model():
    t = table()
    p = { 'a' : A_CELL, 'Z' : t['Z_cat'],
          'alpha' : ( t['alpha_M'], t['alpha_O'] ),
          'd' : ( t['d_M'], t['d_O'] ),
          'm' : ( NC.atomDB( 'Th' ).averageMassAMU(),
                  NC.atomDB( 'O' ).averageMassAMU() ) }
    for i in SHELLS:
        p[f'A{i}'], p[f'B{i}'] = t[f'A{i}'], t[f'B{i}']
    return p

def basis( a ):
    return [ np.zeros( 3 ), a / 4 * np.ones( 3 ), -a / 4 * np.ones( 3 ) ]

def pairs( a ):
    # {shell: [(i, j, vectors from ion i to its neighbours of type j)]}.
    tau = basis( a )
    A, _ = rocksalt.cell( a )
    r = np.arange( -3, 4 )
    R = np.array( np.meshgrid( r, r, r, indexing = 'ij' ) ).reshape(
        3, -1 ).T @ A
    out = {}
    for i in range( 3 ):
        for j in range( 3 ):
            x = R + tau[j] - tau[i]
            d = np.linalg.norm( x, axis = 1 )
            for s, ( types, dist ) in SHELLS.items():
                if ( TYPES[i], TYPES[j] ) in ( types, types[::-1] ):
                    sel = np.abs( d - dist * a ) < 1e-6
                    if sel.any():
                        out.setdefault( s, [] ).append( ( i, j, x[sel] ) )
    return out

def shells( p ):
    # Shell charge Y (e) and core-shell constant k (e^2/v) of Th and O.
    a = p['a']
    v = a**3 / 4
    R = { 'M' : 8 * ( p['A1'] + 2 * p['B1'] ) / 3,
          'O' : 4 * ( p['A1'] + 2 * p['B1'] ) / 3 }
    out = {}
    for n, t in enumerate( ( 'M', 'O' ) ):
        al = p['alpha'][n] / v
        Y = -R[t] * al / p['d'][n]
        out[t] = ( Y, Y**2 / al - R[t] )
    return out

def dynmat( p, qs, full = False ):
    # Dynamical matrices (n,9,9) in eV/Aa^2 (not mass weighted) of the ions
    # (Th, O, O) at wave vectors qs (n,3, 1/Aa), shells eliminated (full:
    # also the matrix with shells and the list of particles).
    a = p['a']
    u = E2 / ( a**3 / 4 ) # e^2/v [eV/Aa^2]
    e = np.eye( 3 )
    tau = basis( a )
    ys = shells( p )
    parts, springs = [], []
    for ion, t in enumerate( TYPES ):
        q = p['Z'] if t == 'M' else -p['Z'] / 2
        Y, k = ys[t]
        parts += [ ( ion, q - Y, False ), ( ion, Y, True ) ]
        springs.append( ( len( parts ) - 2, len( parts ) - 1, u * k ) )
    G = { ( i, j ) : rocksalt.ewald( a, qs, tau[j] - tau[i] )
          for i in range( 3 ) for j in range( 3 ) }
    G0 = { k : rocksalt.ewald( a, np.zeros( ( 1, 3 ) ),
                               tau[k[1]] - tau[k[0]] )[0] for k in G }
    npart, nq = len( parts ), len( qs )
    D = np.zeros( ( nq, npart, npart, 3, 3 ), complex )
    for i, ( ii, ci, _ ) in enumerate( parts ):
        for j, ( ij, cj, _ ) in enumerate( parts ):
            D[:,i,j] -= E2 * ci * cj * G[ii,ij]
            D[:,i,i] += E2 * ci * cj * G0[ii,ij].real
    shell = [ next( i for i, pt in enumerate( parts ) if pt[0] == ion
                    and pt[2] ) for ion in range( 3 ) ]
    for s, lst in pairs( a ).items():
        for i, j, x in lst:
            f = u * rocksalt._pair( x, p[f'A{s}'], p[f'B{s}'] )
            D[:,shell[i],shell[j]] -= np.einsum(
                'qn,nab->qab', np.exp( 1j * qs @ x.T ), f )
            D[:,shell[i],shell[i]] += f.sum( 0 )
    for i, j, k in springs:
        D[:,i,i] += k * e
        D[:,j,j] += k * e
        D[:,i,j] -= k * e
        D[:,j,i] -= k * e
    D = D.transpose( 0, 1, 3, 2, 4 ).reshape( nq, 3 * npart, 3 * npart )
    sh = np.concatenate( [ np.arange( 3 * i, 3 * i + 3 ) for i in shell ] )
    co = np.setdiff1d( np.arange( 3 * npart ), sh )
    Dcs, Dss = D[:,co][:,:,sh], D[:,sh][:,:,sh]
    Dcc = D[:,co][:,:,co] - Dcs @ np.linalg.solve(
        Dss, np.conj( np.transpose( Dcs, ( 0, 2, 1 ) ) ) )
    if full:
        return Dcc, D, parts, sh
    return Dcc

def modes( p, qs ):
    # Frequencies (n,9, THz) and mass weighted eigenvectors (n,9,9).
    m = np.repeat( [ p['m'][0], p['m'][1], p['m'][1] ], 3 )
    D = dynmat( p, qs ) / np.sqrt( np.outer( m, m ) )
    w2, v = np.linalg.eigh( 0.5 * ( D + np.conj( np.transpose(
        D, ( 0, 2, 1 ) ) ) ) )
    return np.sign( w2 ) * np.sqrt( np.abs( w2 ) ) * THZ, v

def eps_inf( p ):
    # High frequency dielectric constant: polarisation of the shells by a
    # macroscopic field with the cores held (Ewald sums without the G=0
    # term at q=0, i.e. with the local field).
    _, D, parts, sh = dynmat( p, np.zeros( ( 1, 3 ) ), full = True )
    Dss = D[0][np.ix_( sh, sh )].real
    Y = np.concatenate( [ np.eye( 3 ) * parts[i // 3][1]
                          for i in sh[::3] ] )
    al = E2 * Y.T @ np.linalg.solve( Dss, Y )
    return float( 1 + 4 * np.pi * al[0, 0] / ( p['a']**3 / 4 ) )

def density( p ):
    # kg/m^3.
    return ( p['m'][0] + 2 * p['m'][1] ) * 1.66053906660e-27 / (
        p['a']**3 / 4 * 1e-30 )

def acoustic( p, d, k ):
    # Frequencies (THz) and mass weighted mean displacements of the three
    # acoustic modes at the wave vector k d (1/Aa, with 2 pi).
    m = np.sqrt( np.repeat( [ p['m'][0], p['m'][1], p['m'][1] ], 3 ) )
    f, v = modes( p, np.array( [ k * np.asarray( d ) ] ) )
    u = [ ( m[:,None] * v[0][:, i:i+1] ).reshape( 3, 3 ).sum( 0 )
          for i in range( 3 ) ]
    return f[0][:3], u

def sound( p, k = 0.01 ):
    # Sound velocities (km/s) of SOUND, from the acoustic branch with the
    # largest overlap with the polarisation.
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, float ) / np.linalg.norm( dirn )
        pp = np.array( pol, float ) / np.linalg.norm( pol )
        f, u = acoustic( p, d, k )
        w = [ abs( np.vdot( pp, x ) )**2 / np.vdot( x, x ).real for x in u ]
        out.append( [ name, plbl, round( float(
            2 * np.pi * f[int( np.argmax( w ) )] / k / 10 ), 4 ) ] )
    return out

def elastic( p, snd ):
    # c11, c12, c44 (GPa) from the sound velocities along [100] and [110].
    s = { ( a, b ) : 1e3 * v for a, b, v in snd }
    rho = density( p )
    c11 = rho * s['[100]', '[100]']**2 / 1e9
    c44 = rho * s['[100]', '[010]']**2 / 1e9
    c12 = 2 * rho * s['[110]', '[110]']**2 / 1e9 - c11 - 2 * c44
    return { 'c11' : c11, 'c12' : c12, 'c44' : c44 }

def debye0( p, k = 0.01, n = 200 ):
    # Limiting Debye temperature (K) from the acoustic branches in n
    # directions, as in scripts/phonons.py.
    i = np.arange( n ) + 0.5
    z = 1 - 2 * i / n
    phi = np.pi * ( 1 + 5**0.5 ) * i
    dirs = np.c_[ np.sqrt( 1 - z * z ) * np.cos( phi ),
                  np.sqrt( 1 - z * z ) * np.sin( phi ), z ]
    f, _ = modes( p, k * dirs )
    v = 2 * np.pi * f[:, :3] * 1e12 / ( k * 1e10 )
    inv3 = np.mean( ( v**-3.0 ).sum( 1 ) )
    nv = 3 / ( p['a']**3 / 4 ) * 1e30
    return float( 6.62607015e-34 / 1.380649e-23
                  * ( 9 * nv / ( 4 * np.pi * inv3 ) )**( 1 / 3 ) )

def bands( p ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi (units of 2 pi/a
    # of the cubic cell), followed through crossings by the overlap of the
    # eigenvectors at neighbouring wave vectors, and per direction the
    # largest second difference of any branch. At xi=0 the wave vector is
    # 1e-4 along the direction (the non-analytic term of the direction).
    a = p['a']
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        q = np.outer( np.maximum( xi, 1e-4 ), h ) * 2 * np.pi / a
        f, v = modes( p, q )
        for n in range( 1, len( xi ) ):
            # assignment by eigenvector overlap, with a small term for the
            # change of frequency, which decides within degenerate pairs
            # (whose eigenvectors are arbitrary)
            ov = np.abs( np.conj( v[n - 1] ).T @ v[n] )**2
            cost = 0.1 * np.abs( f[n - 1][:, None] - f[n][None, :] ) - ov
            _, nxt = linear_sum_assignment( cost )
            v[n] = v[n][:, nxt]
            f[n] = f[n][nxt]
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def mesh( a, n ):
    # n^3 wave vectors (1/Aa) of a mesh shifted by half a step (no Gamma).
    _, B = rocksalt.cell( a )
    r = ( np.arange( n ) + 0.5 ) / n
    f = np.array( np.meshgrid( r, r, r, indexing = 'ij' ) ).reshape( 3, -1 ).T
    return f @ B

def analyse( p, n, temps, de = 0.0005, sigma = 0.0003, chunk = 800 ):
    # VDOS of Th and O (normalised to 1/eV, Gaussian broadening sigma eV,
    # grid step de eV) and msd per element (Aa^2) at temps, on a shifted
    # n^3 mesh.
    qs = mesh( p['a'], n )
    E, w = [], []
    for i in range( 0, len( qs ), chunk ):
        f, v = modes( p, qs[i:i+chunk] )
        E.append( f * THZ2EV )
        w.append( np.stack( [ ( np.abs( v[:, 0:3, :] )**2 ).sum( 1 ),
                              0.5 * ( np.abs( v[:, 3:9, :] )**2 ).sum( 1 )
                              ] ) )
    E = np.concatenate( E ).ravel()
    w = np.concatenate( w, axis = 1 ).reshape( 2, -1 )
    if E.min() <= 0:
        raise SystemExit( f'unstable modes: lowest {E.min()} eV' )
    egrid = np.arange( 0.0, E.max() * 1.05 + de, de )
    curves, msd = { 'egrid' : egrid }, {}
    for k, ( el, m ) in enumerate( ( ( 'Th', p['m'][0] ),
                                     ( 'O', p['m'][1] ) ) ):
        g = np.zeros_like( egrid )
        for i in range( 0, len( E ), 100000 ):
            g += ( w[k, i:i+100000, None] * np.exp( -0.5 * ( (
                egrid[None, :] - E[i:i+100000, None] ) / sigma )**2 ) ).sum( 0 )
        curves[el] = g / np.trapezoid( g, egrid )
        hb2m = ( 1.054571817e-34**2 / ( 2 * m * 1.66053906660e-27 )
                 / 1.602176634e-19 * 1e20 ) # [eV Aa^2]
        msd[el] = [ round( float( hb2m * np.sum( w[k] / E / np.tanh(
            E / ( 2 * KB * t ) ) ) / len( qs ) / 3 ), 6 ) for t in temps ]
    return curves, msd

def main():
    p = model()
    t = table()
    a = p['a']
    meV = 1e3 * THZ2EV
    ys = shells( p )
    snd = sound( p )
    c = elastic( p, snd )
    pts = { 'Gamma' : ( 0, 0, 0 ), 'Gamma (LO, [100])' : ( 1e-4, 0, 0 ),
            'X' : ( 1, 0, 0 ), 'W' : ( 1, 0.5, 0 ), 'L' : ( 0.5, 0.5, 0.5 ) }
    freqs = { k : [ round( float( x ), 4 ) for x in modes(
        p, 2 * np.pi / a * np.array( [ q ], float ) )[0][0] ]
              for k, q in pts.items() }
    to = sorted( freqs['Gamma'] )[3]
    lo = max( freqs['Gamma (LO, [100])'] )
    ei = eps_inf( p )
    derived = {
        'Y_M' : ( ys['M'][0], t.get( 'Y_M' ) ),
        'Y_O' : ( ys['O'][0], t.get( 'Y_O' ) ),
        'k_M' : ( ys['M'][1], t.get( 'k_M' ) ),
        'k_O' : ( ys['O'][1], t.get( 'k_O' ) ),
        'c11' : ( c['c11'] / 10, t.get( 'c11' ) ),
        'c12' : ( c['c12'] / 10, t.get( 'c12' ) ),
        'c44' : ( c['c44'] / 10, t.get( 'c44' ) ),
        'omega_LO' : ( lo * meV, t.get( 'omega_LO' ) ),
        'omega_TO' : ( to * meV, t.get( 'omega_TO' ) ),
        'eps_inf' : ( ei, t.get( 'eps_inf' ) ),
        'eps_0' : ( ei * ( lo / to )**2, t.get( 'eps_0' ) ) }
    for k, ( x, y ) in derived.items():
        print( f'{k}: model {x:.4g}, Table 1 of Clausen et al. {y}' )
    temps = ( 0.0, *range( 25, 1301, 25 ), 293.0, 293.15 )
    curves, msd = analyse( p, 40, [ max( x, 0.01 ) for x in temps ] )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_clausen.txt', { 'curves' : curves },
                          'ThO2 from the shell model of Clausen et al. 1987' )
    res = { 'model' : dict( p ), 'mesh' : 40,
            'cell' : a,
            'derived' : { k : [ round( float( x ), 4 ), y ]
                          for k, ( x, y ) in derived.items() },
            'frequencies_THz' : freqs, 'sound' : snd,
            'elastic_GPa' : { k : round( float( v ), 2 )
                              for k, v in c.items() },
            'debye0' : round( debye0( p ), 1 ),
            'msd' : { 'temperatures' : list( temps ), **msd },
            'bands' : bands( p ) }
    ( out / 'shellmodel.json' ).write_text( json.dumps( res, indent = 1 )
                                            + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
