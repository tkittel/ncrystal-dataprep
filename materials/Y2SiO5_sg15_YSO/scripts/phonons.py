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


# Phonons of Y2SiO5 in phonondb (PBEsol, no Born charges): VDOS per element
# and per principal axis of the displacements of each site, the
# displacements (uij) at 293K, and the relaxed positions of the sites (used
# in the data file, in the same setting). Sites are found near the positions
# of the data file of NCrystal 4.4.6 (a relaxation of mp-3520 with 890Aa^3).
# Also compares the files of phonondb of 2018-04-17, from which the VDOS
# curves of NCrystal 4.4.6 were made, with the NIMS entry.

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np

from ncdataprep import matutils, phonons

old_sites = { 'Y1' : ( .036959, .255706, .467598 ),
              'Y2' : ( .1426405, .3819525, .837488 ),
              'Si' : ( .181775, .090107, .305678 ),
              'O1' : ( .016665, .406207, .895776 ),
              'O2' : ( .090702, .009143, .137565 ),
              'O3' : ( .120599, .283547, .324225 ),
              'O4' : ( .201181, .072992, .931958 ),
              'O5' : ( .202969, .351974, .676306 ) }

def compare_2018( tarball, ph ):
    # The phonondb files of 2018-04-17 (VASP inputs, FORCE_SETS, BORN, its
    # phonopy.conf) against the phonopy object ph of the NIMS entry, on the
    # same mesh: functional (GGA of INCAR-force, PS is PBEsol), volume, and
    # the largest relative differences of msd (293K) and Cv (10 to 300K).
    import phonopy
    with tempfile.TemporaryDirectory() as t:
        with tarfile.open( tarball ) as tf:
            tf.extractall( t, filter = 'data' )
        d = next( Path( t ).glob( '*/phonopy.conf' ) ).parent
        conf = { k.strip() : v.split() for k, v in (
            line.split( '=' ) for line in
            ( d / 'phonopy.conf' ).read_text().splitlines() if '=' in line ) }
        gga = next( line.split( '=' )[1].strip() for line in
                    ( d / 'INCAR-force' ).read_text().splitlines()
                    if line.strip().startswith( 'GGA' ) )
        born = d / 'BORN'
        mat = lambda k: ( None if k not in conf else np.array( # noqa: E731
            [ float( Fraction( x ) ) for x in conf[k] ] ).reshape( 3, -1 ) )
        dim = mat( 'DIM' )
        old = phonopy.load(
            unitcell_filename = str( d / 'POSCAR-unitcell' ),
            supercell_matrix = dim if dim.shape == ( 3, 3 ) else np.diag(
                dim.ravel() ), primitive_matrix = mat( 'PRIMITIVE_AXIS' ),
            force_sets_filename = str( d / 'FORCE_SETS' ),
            born_filename = str( born ) if born.exists() else None,
            is_nac = born.exists(), log_level = 0 )
    T = [ 10, 20, 50, 100, 300 ]
    res = {}
    for lbl, p in ( ( '2018', old ), ( 'nims', ph ) ):
        p.run_mesh( phonons.mesh_numbers( p, 40.0 ), is_gamma_center = True,
                    with_eigenvectors = True, is_mesh_symmetry = False )
        p.run_thermal_properties( temperatures = T )
        p.run_thermal_displacements( temperatures = [ 293.0 ],
                                     freq_min = 0.05 )
        u = p.thermal_displacements.thermal_displacements[0]
        res[lbl] = ( p.thermal_properties.heat_capacity,
                     u.reshape( -1, 3 ).mean( axis = 1 ),
                     abs( np.linalg.det( p.unitcell.cell ) ) )
    rel = lambda a, b: float( np.abs( a / b - 1 ).max() ) # noqa: E731
    return { 'gga' : gga, 'volume_2018' : res['2018'][2],
             'volume_nims' : res['nims'][2],
             'max_rel_diff_msd' : rel( res['2018'][1], res['nims'][1] ),
             'max_rel_diff_cv' : rel( res['2018'][0], res['nims'][0] ) }

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-3520_phonopy_params.yaml.xz' )
    res_2018 = compare_2018(
        matutils.subdir( 'input' )
        / 'phonondb_2018_materials-id-3520-y2sio5-c2-c-15.tar.lzma',
        phonons.load( matutils.subdir( 'input' )
                      / 'phonondb_mp-3520_phonopy_params.yaml.xz' ) )
    res = phonons.analyse( ph, temperature = 293.0, sites = old_sites )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'Y2SiO5 from phonondb mp-3520 (PBEsol)' )
    del res['curves']
    res['phonondb_2018'] = res_2018
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
