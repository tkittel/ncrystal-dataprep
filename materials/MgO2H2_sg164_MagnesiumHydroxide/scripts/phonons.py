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

# Phonons of Mg(OH)2 from phonondb (P-3m1 and C2): VDOS curves per element
# and msd at 293K, for comparisons and the candidate data files (both are
# unstable, imaginary modes left out). The force constants are symmetrised
# first, and modes below 0.5 THz are left out of the msd: otherwise
# phonopy's thermal displacements fail for these calculations (0.03% of the
# modes, between 0.05 and 0.5 THz).

import json

from ncdataprep import matutils, phonons

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, mpid, title in (
            ( 'phonondb', 30247, 'Mg(OH)2 from phonondb mp-30247 (P-3m1, '
              'PBEsol)' ),
            ( 'c2', 626143, 'Mg(OH)2 from phonondb mp-626143 (C2, PBEsol)' ) ):
        ph = phonons.load( inp / f'phonondb_mp-{mpid}_phonopy_params.yaml.xz' )
        ph.symmetrize_force_constants()
        res[key] = phonons.analyse( ph, temperature = 293.0, sites = {},
                                    freq_min = 0.5 )
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
