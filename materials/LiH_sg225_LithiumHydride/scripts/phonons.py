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



# Phonons of LiH in phonondb (PBEsol, with Born charges): VDOS per element,
# msd and mean phonon energies, to check the VDOS curves of the data file.
# Both sites are cubic (m-3m), so the displacements are isotropic and no
# per-axis curves are kept.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'LiH_sg225_LithiumHydride.ncmat'
sites = { 'Li' : ( 0, 0, 0 ), 'H' : ( 0, 0, 0.5 ) }

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-23703_phonopy_params.yaml.xz' )
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    R, t = phonons.match_setting( ph, info )
    res = phonons.analyse( ph, temperature = 293.0, rotation = R, shift = t,
                           sites = sites )
    for k in [ k for k in res['curves'] if '[' in k ]:
        del res['curves'][k]
    for s in res['sites'].values():
        del s['axes']
    res['cell'] = ph.unitcell.cell.round( 5 ).tolist()
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'LiH from phonondb mp-23703 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
