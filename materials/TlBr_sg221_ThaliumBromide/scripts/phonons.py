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


# Phonons of TlBr in phonondb (mp-22875, PBEsol, with Born charges) and in
# Materials Project (mp-22875, pheasy force constants, without Born charges):
# VDOS per element, msd and mean phonon energies, for the candidate VDOS
# curves. Both sites are cubic (m-3m), so the displacements are isotropic and
# no per-axis curves are kept. Also the files of phonondb of 2018-04-17, from
# which the VDOS curves of NCrystal 4.4.6 were made: their force constants
# against those of the NIMS entry, and their VDOS without the non-analytic
# term (NAC).

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Tl' : ( 0, 0, 0 ), 'Br' : ( 0.5, 0.5, 0.5 ) }

# A long mesh for the msd (they converge slowly with it), and a grid of
# 0.1meV for the curves, which end below 15meV (a smaller mesh for the
# curves than the default, to keep the memory use under 1 GB).
settings = { 'temperature' : 293.0, 'sites' : sites, 'length' : 200.0,
             'de' : 0.0001, 'sigma_thz' : 0.02, 'dos_qmax' : 1.5e6 }

def load_2018( tarball, nac ):
    # A phonopy object from the phonondb files of 2018-04-17 (POSCAR-unitcell,
    # FORCE_SETS, the DIM of phonopy.conf, with BORN if nac), and the tags of
    # its phonopy.conf.
    import phonopy
    with tempfile.TemporaryDirectory() as t:
        with tarfile.open( tarball ) as tf:
            tf.extractall( t, filter = 'data' )
        d = next( Path( t ).glob( '*/phonopy.conf' ) ).parent
        conf = { k.strip() : v.split() for k, v in (
            line.split( '=' ) for line in
            ( d / 'phonopy.conf' ).read_text().splitlines() if '=' in line ) }
        mat = lambda k: np.array( # noqa: E731
            [ float( Fraction( x ) ) for x in conf[k] ] ).reshape( 3, 3 )
        ph = phonopy.load(
            unitcell_filename = str( d / 'POSCAR-unitcell' ),
            supercell_matrix = mat( 'DIM' ),
            primitive_matrix = ( mat( 'PRIMITIVE_AXIS' )
                                 if 'PRIMITIVE_AXIS' in conf else None ),
            force_sets_filename = str( d / 'FORCE_SETS' ),
            born_filename = str( d / 'BORN' ) if nac else None,
            is_nac = nac, log_level = 0 )
    return ph, sorted( conf )

def strip( res ):
    for k in [ k for k in res['curves'] if '[' in k ]:
        del res['curves'][k]
    for s in res['sites'].values():
        del s['axes']
    return res

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-22875_phonopy_params.yaml.xz' )
    res = strip( phonons.analyse( ph, **settings ) )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'TlBr from phonondb mp-22875 (PBEsol, with NAC)' )
    del res['curves']
    res['cell_a'] = float( ph.unitcell.cell[0][0] )
    tarball = inp / 'phonondb_2018_materials-id-22875-tlbr-pm-3m-221.tar.lzma'
    old, conf = load_2018( tarball, nac = False )
    res['phonondb_2018'] = {
        'phonopy_conf_tags' : conf,
        'cell_a' : float( old.unitcell.cell[0][0] ),
        'max_abs_diff_force_constants' : float( np.abs(
            ph.force_constants - old.force_constants ).max() ),
        'max_abs_force_constant' : float( np.abs(
            ph.force_constants ).max() ) }
    r = strip( phonons.analyse( old, **settings ) )
    phonons.write_curves( out / 'vdos_phonondb_nonac.txt', r,
                          'TlBr from phonondb mp-22875 of 2018-04-17 (PBEsol,'
                          ' without NAC)' )
    res['phonondb_2018']['elements_without_nac'] = r['elements']
    mp = phonons.load_mp( inp / 'mp-22875_force_constants.json.xz' )
    r = strip( phonons.analyse( mp, **settings ) )
    phonons.write_curves( out / 'vdos_mp.txt', r, 'TlBr from Materials'
                          ' Project mp-22875 (pheasy, without NAC)' )
    del r['curves']
    r['cell_a'] = float( np.linalg.norm( mp.unitcell.cell[0] ) )
    res['materials_project'] = r
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
