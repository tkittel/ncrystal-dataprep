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


# Phonons of KBr in phonondb (mp-23251, PBEsol, with Born charges): VDOS per
# element, msd and mean phonon energies, for the candidate VDOS curves. Both
# sites are cubic (m-3m), so the displacements are isotropic and no per-axis
# curves are kept. Also the files of phonondb of 2018-04-17, from which the
# VDOS curves of NCrystal 4.4.6 were made: their force constants against those
# of the NIMS entry, and their VDOS without the non-analytic term (NAC), as
# the curves of NCrystal 4.4.6 apparently are.

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np

from ncdataprep import matutils, phonons

sites = { 'K' : ( 0, 0, 0 ), 'Br' : ( 0.5, 0.5, 0.5 ) }

# A long mesh for the msd (they converge slowly with it), and a grid of
# 0.25meV for the curves, which end below 20meV.
settings = { 'temperature' : 293.0, 'sites' : sites, 'length' : 200.0,
             'de' : 0.00025, 'sigma_thz' : 0.04 }

def load_2018( tarball, nac ):
    # A phonopy object from the phonondb files of 2018-04-17 (POSCAR-unitcell,
    # FORCE_SETS, the DIM and PRIMITIVE_AXIS of phonopy.conf, with BORN if
    # nac), and the settings of its phonopy.conf.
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
            primitive_matrix = mat( 'PRIMITIVE_AXIS' ),
            force_sets_filename = str( d / 'FORCE_SETS' ),
            born_filename = str( d / 'BORN' ) if nac else None,
            is_nac = nac, log_level = 0 )
    return ph, sorted( conf )

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    ph = phonons.load( inp / 'phonondb_mp-23251_phonopy_params.yaml.xz' )
    res = phonons.analyse( ph, **settings )
    for k in [ k for k in res['curves'] if '[' in k ]:
        del res['curves'][k]
    for s in res['sites'].values():
        del s['axes']
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'KBr from phonondb mp-23251 (PBEsol, with NAC)' )
    del res['curves']
    tarball = inp / 'phonondb_2018_materials-id-23251-kbr-fm-3m-225.tar.lzma'
    old, conf = load_2018( tarball, nac = False )
    fc_new = ph.force_constants
    fc_old = old.force_constants
    res['phonondb_2018'] = {
        'phonopy_conf_tags' : conf,
        'cell_a' : float( old.unitcell.cell[0][0] ),
        'max_abs_diff_force_constants' : float( np.abs(
            fc_new - fc_old ).max() ),
        'max_abs_force_constant' : float( np.abs( fc_new ).max() ) }
    r = phonons.analyse( old, **settings )
    for k in [ k for k in r['curves'] if '[' in k ]:
        del r['curves'][k]
    phonons.write_curves( out / 'vdos_phonondb_nonac.txt', r,
                          'KBr from phonondb mp-23251 of 2018-04-17 (PBEsol,'
                          ' without NAC)' )
    res['phonondb_2018']['elements_without_nac'] = r['elements']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
