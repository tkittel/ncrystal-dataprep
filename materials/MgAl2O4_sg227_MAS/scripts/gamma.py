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
# Zone centre phonons of MgAl2O4 from the force constants of phonondb mp-3536
# (PBEsol, at its cell, no Born charges, so no LO frequencies): frequency,
# irreducible representation and degeneracy of each mode, for the
# comparison with the measured infrared and Raman frequencies quoted by
# Ishii et al. 1982 (Tables 3 to 5). Also the sound velocities along [100],
# [110] and [111], and the Debye temperature at 0 K of the acoustic branches
# (their mean of v^-3 over directions), for the comparison with the elastic
# constants measured by Yoneda 1990. Writes output/gamma.json.

import json

import numpy as np

from ncdataprep import matutils, phonons

# cm^-1 per THz.
CM_THZ = 1e12 / 2.99792458e10
HBAR, KB = 1.054571817e-34, 1.380649e-23

def directions( n ):
    # n unit vectors spread evenly over the sphere (Fibonacci lattice).
    i = np.arange( n ) + 0.5
    phi, th = np.arccos( 1 - 2 * i / n ), np.pi * ( 1 + 5**0.5 ) * i
    return np.stack( [ np.cos( th ) * np.sin( phi ),
                       np.sin( th ) * np.sin( phi ), np.cos( phi ) ], 1 )

def velocities( ph, d, k = 0.005 ):
    # Sound velocities (km/s, ascending) along the unit vector d (cartesian),
    # from the three lowest branches at a wave vector of k (1/Aa, no 2 pi).
    ph.run_qpoints( [ ph.primitive.cell @ ( k * d ) ] )
    return np.sort( ph.qpoints.frequencies[0] )[:3] / k / 10

def sound( ph, n = 1500 ):
    # Sound velocities along [100], [110], [111], and the Debye temperature
    # at 0 K of the acoustic branches: 3/v^3 is the mean over directions of
    # the sum of v^-3 of the three branches.
    out = { k : [ round( float( v ), 3 ) for v in velocities(
        ph, np.array( d ) / np.linalg.norm( d ) ) ] for k, d in (
            ( '[100]', ( 1, 0, 0 ) ), ( '[110]', ( 1, 1, 0 ) ),
            ( '[111]', ( 1, 1, 1 ) ) ) }
    s = np.mean( [ ( velocities( ph, d )**-3.0 ).sum()
                   for d in directions( n ) ] )
    v = 1e3 * ( s / 3 )**( -1 / 3 )
    cell = ph.primitive.cell
    n_atoms = 1e30 * len( ph.primitive.masses ) / abs( np.linalg.det( cell ) )
    th = HBAR / KB * v * ( 6 * np.pi**2 * n_atoms )**( 1 / 3 )
    return out, round( float( th ), 1 )

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-3536_phonopy_params.yaml.xz' )
    assert ph.nac_params is None
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-3 )
    ir = ph.irreps
    # The labels (Mulliken symbols) have no public accessor in phonopy.
    modes = [ { 'irrep' : lbl, 'degeneracy' : len( d ),
                'THz' : round( float( ir.frequencies[d[0]] ), 4 ),
                'cm-1' : round( float( ir.frequencies[d[0]] ) * CM_THZ, 1 ) }
              for d, lbl in zip( ir.band_indices, ir._ir_labels,
                                 strict = True ) ]
    v, th = sound( ph )
    res = { 'a' : round( 2 * float( ph.primitive.cell[0][1] ), 5 ),
            'modes' : modes, 'sound_km_per_s' : v,
            'debye_temperature_acoustic_K' : th }
    out = matutils.subdir( 'output', create = True )
    ( out / 'gamma.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    for m in modes:
        print( m )
    print( 'sound velocities (km/s):', v, 'Debye temperature of the'
           f' acoustic branches at 0 K: {th} K' )

if __name__ == '__main__':
    main()
