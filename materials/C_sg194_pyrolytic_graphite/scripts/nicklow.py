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


# The fourth-neighbour axially symmetric force model of Nicklow, Wakabayashi
# and Smith (Phys. Rev. B 5 (1972) 4951, Table II), fitted to the phonons
# they measured on pyrolytic graphite, as a phonopy object (for
# phonons.analyse). Each bond to a neighbour at r (n = 1, 2, 3 in the basal
# plane, 4 straight along c, which only atoms with atoms above and below
# them have) is a matrix phi_r rr/r^2 + phi_t (1 - rr/r^2) (their Table I).

import csv

import numpy as np

from ncdataprep import matutils

# Cell of the model (their Fig. 7).
A, C = 2.45, 6.70
# 1e5 dyn/cm = 100 N/m, in eV/Aa^2:
UNIT = 100.0 / 16.02176634
SUPERCELL = ( 6, 6, 3 )

def constants():
    # {n: (phi_r, phi_t)} of Table II, in eV/Aa^2.
    f = matutils.subdir( 'input' ) / 'nicklow1972_table2.csv'
    rows = csv.DictReader( line for line in f.read_text().splitlines()
                           if not line.startswith( '#' ) )
    return { int( r['n'] ) : ( float( r['phi_r'] ) * UNIT,
                               float( r['phi_t'] ) * UNIT ) for r in rows }

def phonopy_model():
    # phonopy object of the model, on a supercell large enough that each
    # bond is one pair of atoms.
    import phonopy
    from phonopy.structure.atoms import PhonopyAtoms
    cell = np.array( [ [ A, 0, 0 ], [ -A / 2, A * 3**0.5 / 2, 0 ],
                       [ 0, 0, C ] ] )
    pos = [ ( 0, 0, 0.25 ), ( 0, 0, 0.75 ), ( 1 / 3, 2 / 3, 0.25 ),
            ( 2 / 3, 1 / 3, 0.75 ) ]
    ph = phonopy.Phonopy( PhonopyAtoms( symbols = [ 'C' ] * 4, cell = cell,
                                        scaled_positions = pos ),
                          supercell_matrix = SUPERCELL,
                          primitive_matrix = None, log_level = 0 )
    sc = ph.supercell
    L = sc.cell
    x = sc.scaled_positions
    shells = { 1 : A / 3**0.5, 2 : A, 3 : 2 * A / 3**0.5, 4 : C / 2 }
    k = constants()
    n = len( x )
    fc = np.zeros( ( n, n, 3, 3 ) )
    for i in range( n ):
        d = x - x[i]
        d -= np.round( d )
        r = d @ L
        dist = np.linalg.norm( r, axis = 1 )
        for s, ds in shells.items():
            for j in np.nonzero( np.abs( dist - ds ) < 1e-3 )[0]:
                u = r[j] / dist[j]
                if s == 4 and abs( u[2] ) < 0.999:
                    continue
                pr, pt = k[s]
                fc[i, j] = -( ( pr - pt ) * np.outer( u, u )
                              + pt * np.eye( 3 ) )
        fc[i, i] = -fc[i].sum( axis = 0 )
    ph.force_constants = fc
    return ph
