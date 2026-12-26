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


# Phonons of GaSe in phonondb (mp-1943, PBEsol): VDOS per element and per
# principal axis of the displacements of each site, and the displacements
# (uij) at 293K of the sites of the data file (Benazeth et al. 1988, matched
# onto the phonondb cell, whose c is 3.3% larger). Also compares the files of
# phonondb of 2018-04-17, from which the VDOS curves of NCrystal 4.4.6 were
# made, with the NIMS entry. A long mesh (250Aa), as the msd of this layered
# crystal converge slowly with it.

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import matutils, phonons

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
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-1943_phonopy_params.yaml.xz' )
    res_2018 = compare_2018(
        inp / 'phonondb_2018_materials-id-1943-gase-p6-3-mmc-194.tar.lzma',
        phonons.load( inp / 'phonondb_mp-1943_phonopy_params.yaml.xz' ) )
    c = produce.composer( '' )
    for el in produce.benazeth:
        c.set_dyninfo_debyetemp( el, 300 )
    info = NC.directMultiCreate( c.create_ncmat() ).info
    rot, shift = phonons.match_setting( ph, info )
    sites = { el : ( 1 / 3, 2 / 3, z )
              for el, ( z, _ ) in produce.benazeth.items() }
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift, length = 250.0 )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : np.round( shift, 5 ).tolist() }
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'GaSe from phonondb mp-1943 (PBEsol)' )
    del res['curves']
    res['phonondb_2018'] = res_2018
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
