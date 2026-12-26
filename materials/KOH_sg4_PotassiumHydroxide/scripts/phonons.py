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


# Phonons of KOH in phonondb (PBEsol, with Born charges): for the ordered
# DFT structure (mp-626716, sites below: its positions, in the cell of
# Ibers et al. 1960), VDOS per element and per principal axis of the
# displacements of each site, and the displacements (uij) at 293K. For the
# antiferroelectric low temperature phase (mp-642817), VDOS per element,
# for comparison. phonondb has another origin and hand than the setting
# used here (found by phonons.match_setting), and its own cell (beta 111
# instead of 103.6 degrees): the uij are given relative to its lattice
# vectors. Also the phonondb files of 2018-04-17 (of the VDOS curves of the
# file) against those of NIMS: functional, cell, msd and heat capacity.

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

sites = { 'K' : ( .1428, .2583, .2780 ), 'O' : ( .3861, .2395, .7943 ),
          'H' : ( .4666, .4016, .9362 ) }
cell = { 'a' : 3.95, 'b' : 4.00, 'c' : 5.73, 'alpha' : 90, 'beta' : 103.6,
         'gamma' : 90 }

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
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '4:b' )
    c.set_atomsites( [ ( el, *p ) for el, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    info = NC.directMultiCreate( c.create_ncmat() ).info
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-626716_phonopy_params.yaml.xz' )
    res_2018 = compare_2018(
        inp / 'phonondb_2018_materials-id-626716-kho-p2-1-4.tar.lzma',
        phonons.load( inp / 'phonondb_mp-626716_phonopy_params.yaml.xz' ) )
    rot, shift = phonons.match_setting( ph, info )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'KOH from phonondb mp-626716 (PBEsol)' )
    del res['curves']
    ph = phonons.load( inp / 'phonondb_mp-642817_phonopy_params.yaml.xz' )
    afe = phonons.analyse( ph, temperature = 293.0, sites = {} )
    phonons.write_curves( out / 'vdos_phonondb_mp-642817.txt', afe,
                          'KOH from phonondb mp-642817 (PBEsol)' )
    del afe['curves']
    res['mp-642817'] = afe
    res['phonondb_2018'] = res_2018
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
