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

# Born-von Karman model of Stassis et al. 1979 (Table II,
# input/stassis1979_table2.csv: sixth-neighbour modified axially symmetric
# model fitted to the dispersion measured at 295 K, the row printed
# C_BZ(6,1-2) taken as C_BZ(5,1-2)), for the cell of the data file and the
# natural mass: its VDOS curve on a 96^3 mesh in output/vdos_stassis1979.txt
# (for produce.py), and the model itself for plots.py.

import csv

import numpy as np

from ncdataprep import bvk, matutils

cell = ( 2.95, 4.686 )

def table( name ):
    # Rows (dicts) of a CSV file in input/, comment lines left out.
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def stassis_constants():
    # Force constants (N/m) of Table II for bvk.hcp_mas: neighbour -> ( K,
    # C_Bx, C_Bz ), with K + C_Bz of the fourth neighbours as K. The row
    # printed C_BZ(6,1-2) (0.02) stands where C_BZ(5,1-2) belongs: so read
    # (it changes the frequencies of Table I by under 0.1%).
    v = { r['constant'] : float( r['value_as_printed_1e3_dyn_cm'] )
          for r in table( 'stassis1979_table2.csv' ) }
    v['C_BZ(5,1-2)'] = v.pop( 'C_BZ(6,1-2)' )
    out = {}
    for n in range( 1, 7 ):
        s = f'{n},1-{1 if n % 2 == 0 else 2}'
        out[n] = ( v[f'K({s})+C_BZ({s})'] if n == 4 else v[f'K({s})'],
                   v[f'C_BX({s})'], 0.0 if n == 4 else v[f'C_BZ({s})'] )
    return out

def stassis_model():
    # The model (bvk.hcp) of Table II for the cell of the file.
    return bvk.hcp( *cell, bvk.hcp_mas( *cell, stassis_constants() ) )

def mass():
    import NCrystal as NC
    return NC.atomDB( 'Ti' ).averageMassAMU()

def stassis_mesh( n = 96 ):
    # Mesh energies and weights of the model, for the natural mass.
    return bvk.hcp_mesh_energies( stassis_model(), mass(), n, n // 8, 4 )

def main():
    Ew = stassis_mesh()
    E, g = bvk.curve( Ew )
    o = matutils.subdir( 'output', create = True )
    np.savetxt( o / 'vdos_stassis1979.txt', np.c_[E, g], fmt = '%.10g',
                header = ( 'VDOS of the Born-von Karman model of Stassis et '
                           'al. 1979, Table II (bvk.curve, 96^3 mesh)\n'
                           'Columns: E (eV), density (1/eV)' ) )
    print( f'Highest energy {Ew[0].max():.3f} meV, B at 293K '
           f'{8 * np.pi**2 * bvk.msd( Ew, mass(), 293.0 ):.4f} Aa^2' )
    matutils.record_versions( o )

if __name__ == '__main__':
    main()
