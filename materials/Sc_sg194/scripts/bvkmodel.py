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

# Born-von Karman model of Wakabayashi et al. 1971 (Table III,
# input/wakabayashi1971_table3.csv: sixth-neighbour modified axially
# symmetric model fitted to the dispersion measured at 295 K), for the cell
# of the data file and the natural mass: its VDOS curve on a 96^3 mesh in
# output/vdos_wakabayashi1971.txt (for produce.py), and the model itself
# for plots.py.

import csv

import numpy as np

from ncdataprep import bvk, matutils

cell = ( 3.309, 5.2733 )
# Cell of the publication (Table I), for the relations of its constants.
cell_paper = ( 3.309, 5.268 )

def table( name ):
    # Rows (dicts) of a CSV file in input/, comment lines left out.
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def wak_constants():
    # Force constants (N/m) of the MAS columns of Table III for
    # bvk.hcp_mas: neighbour -> ( K, C_Bx, C_Bz ), as for Y in Sinha et al.
    # 1970, whose Appendix defines the symbols: for like atoms (2, 4, 6)
    # alpha, beta_x, beta_z are K, C_Bx, C_Bz (alpha4 + beta4z for the
    # fourth), for unlike atoms (1, 3, 5) K = delta (4 + 3 g^2), delta (16 +
    # 3 g^2), delta (28 + 3 g^2) with g = c/a of the publication, and
    # epsilon_x, epsilon_z are C_Bx, C_Bz. This gives back the GTF columns
    # within their rounding (gtf_check).
    v = { r['MAS_symbol'] : 1e-3 * float( r['MAS_value_dyn_per_cm'] )
          for r in table( 'wakabayashi1971_table3.csv' ) }
    g2 = ( cell_paper[1] / cell_paper[0] )**2
    return { 1 : ( v['delta1'] * ( 4 + 3 * g2 ), v['epsilon1x'],
                   v['epsilon1z'] ),
             2 : ( v['alpha2'], v['beta2x'], v['beta2z'] ),
             3 : ( v['delta3'] * ( 16 + 3 * g2 ), v['epsilon3x'],
                   v['epsilon3z'] ),
             4 : ( v['alpha4+beta4z'], v['beta4x'], 0.0 ),
             5 : ( v['delta5'] * ( 28 + 3 * g2 ), v['epsilon5x'],
                   v['epsilon5z'] ),
             6 : ( v['alpha6'], v['beta6x'], v['beta6z'] ) }

def gtf_check():
    # The general tensors of the model for the neighbours of the Appendix of
    # Sinha et al. 1970 (x along a, cell of the publication) against the GTF
    # column of Table III (dyn/cm): (symbol, printed, model) for the
    # diagonal constants A, B, G (unlike) and a, b, g (like) of each shell.
    a, c = cell_paper
    s3 = np.sqrt( 3 )
    pos = ( ( a / 2, a / ( 2 * s3 ), c / 2 ), ( a / 2, s3 * a / 2, 0 ),
            ( 0, 2 * a / s3, c / 2 ), ( 0, 0, c ), ( a, 2 * a / s3, c / 2 ),
            ( 0, s3 * a, 0 ) )
    gtf = { r['GTF_symbol'] : float( r['GTF_value_dyn_per_cm'] )
            for r in table( 'wakabayashi1971_table3.csv' ) }
    out = []
    for n, ( k, cx, cz ) in sorted( wak_constants().items() ):
        u = np.array( pos[n - 1] ) / np.linalg.norm( pos[n - 1] )
        M = 1e3 * ( k * np.outer( u, u ) + np.diag( [ cx, cx, cz ] ) )
        i = ( n + 1 ) // 2
        for j, sym in enumerate( 'ABG' if n % 2 else 'abg' ):
            if f'{sym}{i}' in gtf:
                out.append( ( f'{sym}{i}', gtf[f'{sym}{i}'], M[j, j] ) )
    return out

def wak_model():
    # The model (bvk.hcp) of Table III for the cell of the file.
    return bvk.hcp( *cell, bvk.hcp_mas( *cell, wak_constants() ) )

def mass():
    import NCrystal as NC
    return NC.atomDB( 'Sc' ).averageMassAMU()

def wak_mesh( n = 96 ):
    # Mesh energies and weights of the model, for the natural mass.
    return bvk.hcp_mesh_energies( wak_model(), mass(), n, n // 8, 4 )

def main():
    for s, p, m in gtf_check():
        print( f'GTF {s}: Table III {p}, model {m:.1f} dyn/cm' )
    Ew = wak_mesh()
    E, g = bvk.curve( Ew )
    o = matutils.subdir( 'output', create = True )
    np.savetxt( o / 'vdos_wakabayashi1971.txt', np.c_[E, g], fmt = '%.10g',
                header = ( 'VDOS of the Born-von Karman model of Wakabayashi '
                           'et al. 1971, Table III (bvk.curve, 96^3 mesh)\n'
                           'Columns: E (eV), density (1/eV)' ) )
    print( f'Highest energy {Ew[0].max():.3f} meV, B at 300K '
           f'{8 * np.pi**2 * bvk.msd( Ew, mass(), 300.0 ):.4f} Aa^2' )
    matutils.record_versions( o )

if __name__ == '__main__':
    main()
