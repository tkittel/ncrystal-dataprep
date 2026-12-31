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

# Born-von Karman model of Shaw and Muhlestein 1971 (Table I,
# input/shaw1971_table1.csv: fourth neighbour force constants fitted to the
# phonons measured at room temperature), for the natural mass: its VDOS
# curve on a 96^3 mesh in output/vdos_shaw1971.txt (for produce.py), and
# the model itself for plots.py.

import csv

import numpy as np

from ncdataprep import bvk, matutils

# Neighbours of the shells of a bcc lattice (units a/2), in the order of the
# columns of Table I.
neighbour = ( ( 1, 1, 1 ), ( 2, 0, 0 ), ( 2, 2, 0 ), ( 3, 1, 1 ) )

def table( name ):
    # Rows (dicts) of a CSV file in input/, comment lines left out.
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def shaw_shells():
    # Shells (bvk.shell, N/m) of Table I. An entry printed as a symbol
    # ("Phi_xx") is equal to that component of the same column.
    rows = { r['component'][4:] : r for r in table( 'shaw1971_table1.csv' ) }
    out = []
    for i, n in enumerate( neighbour ):
        col = f'shell{i + 1}'
        def val( k, col = col ):
            v = rows[k][col]
            return val( v[4:] ) if v.startswith( 'Phi_' ) else float( v )
        out.append( bvk.shell( n, **{ k : val( k ) for k in rows } ) )
    return out

def mass():
    import NCrystal as NC
    return NC.atomDB( 'Cr' ).averageMassAMU()

def shaw_mesh( n = 96 ):
    # Mesh energies and weights of the model, for the natural mass.
    return bvk.mesh_energies( shaw_shells(), mass(), 'bcc', n, n // 8, 4 )

def main():
    for r, m in shaw_shells():
        print( f'shell {r.tolist()}: {np.round( m, 3 ).tolist()} N/m' )
    Ew = shaw_mesh()
    E, g = bvk.curve( Ew )
    o = matutils.subdir( 'output', create = True )
    np.savetxt( o / 'vdos_shaw1971.txt', np.c_[E, g], fmt = '%.10g',
                header = ( 'VDOS of the Born-von Karman model of Shaw and '
                           'Muhlestein 1971, Table I (bvk.curve, 96^3 mesh)\n'
                           'Columns: E (eV), density (1/eV)' ) )
    print( f'Highest energy {Ew[0].max():.3f} meV '
           f'({Ew[0].max() / 4.135667696:.3f} THz), B at 293K '
           f'{8 * np.pi**2 * bvk.msd( Ew, mass(), 293.0 ):.4f} Aa^2' )
    matutils.record_versions( o )

if __name__ == '__main__':
    main()
