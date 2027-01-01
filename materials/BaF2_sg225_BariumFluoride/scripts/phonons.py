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


# Phonons of BaF2 from phonondb (mp-1029, PBEsol, with Born charges) and
# from the force constants of the Materials Project (mp-1029, pheasy, with
# its Born charges): VDOS per element and msd at 293K (both sites are cubic, so
# no uij), frequencies at Gamma, sound velocities along [100], [110] and
# [111], the limiting Debye temperature from the sound velocities in all
# directions, and the branches along (xi,0,0), (xi,xi,0) and (xi,xi,xi).
# Also the branches of phonondb without its Born charges (from which the
# VDOS curves of NCrystal 4.4.6 were made), and the msd of phonondb at 293K
# on finer meshes, to see its convergence.

import json

import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Ba' : ( 0, 0, 0 ), 'F' : ( 0.25, 0.25, 0.25 ) }

# Wave vector and polarisation (cartesian) of the sound waves.
SOUND = ( ( '[100]', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( '[100]', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( '[110]', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( '[110]', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( '[110]', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( '[111]', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( '[111]', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )

# Directions of the branches, in units of 2 pi/a of the cubic cell, with
# the largest xi (X at (1,0,0) and (1,1,0), L at (0.5,0.5,0.5)).
DIRECTIONS = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }

def gamma( ph ):
    # Frequencies (THz) at Gamma by representation (phonopy's labels), and
    # the LO frequency with the non-analytic term along [100].
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-3 )
    ir = ph.irreps
    out = [ [ lbl, round( float( ir.frequencies[d[0]] ), 4 ) ]
            for lbl, d in zip( ir._ir_labels, ir._degenerate_sets,
                               strict = True ) if lbl ]
    to = np.sort( ir.frequencies )
    ph.run_qpoints( [ ph.primitive.cell @ np.array( [ 1e-4, 0, 0 ] ) ] )
    f = np.sort( ph.qpoints.frequencies[0] )
    # (none without Born charges: then LO and TO coincide)
    lo = [ round( float( x ), 4 ) for x in f if np.abs( to - x ).min() > 0.01 ]
    return { 'modes' : out, 'lo_100' : lo }

def acoustic( ph, d, k ):
    # Frequencies (THz) and mass weighted mean displacements of the three
    # acoustic modes at the wave vector k d (1/Aa, no 2 pi, d a unit vector).
    m = np.sqrt( np.array( ph.primitive.masses ) )[:, None]
    ph.run_qpoints( [ ph.primitive.cell @ ( k * d ) ],
                    with_eigenvectors = True )
    ev = ph.qpoints.eigenvectors[0]
    u = [ ( m * ev[:, i].reshape( -1, 3 ) ).sum( 0 ) for i in range( 3 ) ]
    return ph.qpoints.frequencies[0][:3], u

def sound( ph, k = 0.005 ):
    # Sound velocities (km/s) of SOUND, from the acoustic branch with the
    # largest overlap with the polarisation.
    out = []
    for name, plbl, dirn, pol in SOUND:
        d = np.array( dirn, float ) / np.linalg.norm( dirn )
        p = np.array( pol, float ) / np.linalg.norm( pol )
        f, u = acoustic( ph, d, k )
        w = [ abs( np.vdot( p, x ) )**2 / np.vdot( x, x ).real for x in u ]
        out.append( [ name, plbl, round( float( f[int( np.argmax( w ) )]
                                                / k / 10 ), 4 ) ] )
    return out

def debye0( ph, k = 0.005, n = 400 ):
    # Limiting Debye temperature (K) from the acoustic branches at k (1/Aa)
    # in n directions (Fibonacci sphere): theta0 = h/kB (9 N / (4 pi V)
    # / sum over branches of the mean 1/v^3)^(1/3), N/V atoms per volume.
    i = np.arange( n ) + 0.5
    z = 1 - 2 * i / n
    phi = np.pi * ( 1 + 5**0.5 ) * i
    dirs = np.c_[ np.sqrt( 1 - z * z ) * np.cos( phi ),
                  np.sqrt( 1 - z * z ) * np.sin( phi ), z ]
    inv3 = np.mean( [ np.sum( ( acoustic( ph, d, k )[0] * 1e12 / ( k * 1e10 )
                                )**-3.0 ) for d in dirs ] )
    nv = len( ph.primitive.masses ) / abs( np.linalg.det(
        ph.primitive.cell ) ) * 1e30
    return float( 6.62607015e-34 / 1.380649e-23
                  * ( 9 * nv / ( 4 * np.pi * inv3 ) )**( 1 / 3 ) )

def bands( ph, a ):
    # Branches (THz) along DIRECTIONS in steps of 0.01 of xi, followed
    # through crossings by the eigenvector overlap of neighbouring wave
    # vectors (phonopy's band connection), and per direction the largest
    # second difference of any branch. The non-analytic term at xi=0 is
    # that of the direction.
    out = {}
    for name, ( h, xmax ) in DIRECTIONS.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        q = np.outer( xi, h ) @ ph.primitive.cell.T / a
        ph.run_band_structure( [ q ], is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def cubic_a( ph ):
    # Lattice parameter (Aa) of the cubic cell (four primitive cells).
    return float( ( 4 * abs( np.linalg.det( ph.primitive.cell ) ) )**( 1 / 3 ) )

def msd_convergence( ph, meshes = ( 41, 61, 81, 121 ), temperature = 293.0,
                     freq_min = 0.05 ):
    # msd (Aa^2) per element of phonopy at temperature on Gamma centred
    # meshes of n x n x n (primitive cell), for the extrapolation in 1/n.
    # The mean over the atoms of an element is invariant under the symmetry
    # operations, so the irreducible points with their weights suffice.
    out = {}
    syms = list( ph.primitive.symbols )
    kT = phonons._kB * temperature
    for n in meshes:
        ph.run_mesh( [ n, n, n ], is_mesh_symmetry = True,
                     with_eigenvectors = True, is_gamma_center = True )
        f, ev = ph.mesh.frequencies, ph.mesh.eigenvectors
        w = ph.mesh.weights / ph.mesh.weights.sum()
        good = f > freq_min
        E = np.where( good, f, 1.0 ) * phonons.THZ2EV
        fac = np.where( good, 1 / E / np.tanh( E / ( 2 * kT ) ), 0.0 )
        res = {}
        for el in dict.fromkeys( syms ):
            ks = [ k for k, s in enumerate( syms ) if s == el ]
            res[el] = float( np.mean( [
                phonons._hbar2_2amu / ph.masses[k] / 3 * (
                    w[:, None] * fac * ( np.abs( ev[:, 3*k:3*k+3, :] )**2 )
                    .sum( axis = 1 ) ).sum() for k in ks ] ) )
        out[n] = res
    return out

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, ph, title in (
            ( 'phonondb', phonons.load(
                inp / 'phonondb_mp-1029_phonopy_params.yaml.xz' ),
              'BaF2 from phonondb mp-1029 (PBEsol)' ),
            ( 'mp', phonons.load_mp( inp / 'mp-1029_force_constants.json.xz' ),
              'BaF2 from the force constants of mp-1029 (Materials Project,'
              ' pheasy)' ) ):
        # VDOS on a grid of 0.25 meV: the smearing (half a bin by default)
        # then falls to 0.15 meV, which otherwise raises the curves near
        # their first point (2 meV) by 4% above the E^2 law of the sound
        # velocities.
        r = phonons.analyse( ph, temperature = 293.0, sites = sites,
                             length = 160.0, de = 0.00025 )
        r['cell'] = cubic_a( ph )
        r['gamma'] = gamma( ph )
        r['sound'] = sound( ph )
        r['debye0'] = round( debye0( ph ), 1 )
        r['bands'] = bands( ph, r['cell'] )
        if key == 'phonondb':
            r['msd_meshes'] = msd_convergence( ph )
        phonons.write_curves( out / f'vdos_{key}.txt', r, title )
        del r['curves']
        res[key] = r
    # phonondb without the non-analytic term (no LO-TO splitting):
    ph = phonons.load( inp / 'phonondb_mp-1029_phonopy_params.yaml.xz' )
    ph.nac_params = None
    res['phonondb_nonac'] = { 'cell' : cubic_a( ph ), 'gamma' : gamma( ph ),
                              'sound' : sound( ph ),
                              'debye0' : round( debye0( ph ), 1 ),
                              'bands' : bands( ph, cubic_a( ph ) ) }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
