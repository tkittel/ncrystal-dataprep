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

# Phonons of Ca(OH)2 from phonondb (P-3m1 and C2) and from the Materials
# Project (pheasy force constants with Born charges): VDOS curves per element
# and msd at 293K, for comparisons and the candidate data files (all three
# are unstable, imaginary modes left out).
# The force constants are symmetrised first: without that phonopy's thermal
# displacements fail for these calculations. With phonopy 4.15 they still
# fail for the P-3m1 calculations (phonondb mp-23879 and the Materials
# Project) unless the modes below 0.3 THz are left out (0.05 THz for C2).
# Their msd depend on that choice.

import json

from ncdataprep import matutils, phonons

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, ph, title, fmin in (
            ( 'phonondb', phonons.load(
                inp / 'phonondb_mp-23879_phonopy_params.yaml.xz' ),
              'Ca(OH)2 from phonondb mp-23879 (P-3m1, PBEsol)', 0.3 ),
            ( 'c2', phonons.load(
                inp / 'phonondb_mp-626644_phonopy_params.yaml.xz' ),
              'Ca(OH)2 from phonondb mp-626644 (C2, PBEsol)', 0.05 ),
            ( 'mp', phonons.load_mp( inp / 'mp-23879_force_constants.json.xz' ),
              'Ca(OH)2 from the force constants of mp-23879 (Materials '
              'Project, pheasy, with Born charges)', 0.3 ) ):
        ph.symmetrize_force_constants()
        res[key] = phonons.analyse( ph, temperature = 293.0, sites = {},
                                    freq_min = fmin )
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
