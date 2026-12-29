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

# Phonons of bcc Ta from the force constants of the machine-learned
# potentials (scripts/mlip.py, output/mlip_*/): VDOS and msd at 293K (the
# site is cubic, so the displacements are isotropic), into
# output/vdos_<model>.txt and output/phonons.json.

import json

from ncdataprep import matutils, phonons

def main():
    out = matutils.subdir( 'output' )
    summary = {}
    for d in sorted( out.glob( 'mlip_*' ) ):
        tag = d.name[5:]
        ph = phonons.load( d / 'phonopy_params.yaml.xz' )
        res = phonons.analyse( ph, temperature = 293.0, length = 120.0,
                               de = 0.00025, sites = { 'Ta' : ( 0, 0, 0 ) } )
        phonons.write_curves( out / f'vdos_{tag}.txt', res,
                              f'bcc Ta, {tag} (harmonic, a=3.30256 Aa)' )
        del res['curves']
        summary[tag] = res
        print( f'{tag}: msd(293K) {res["elements"]["Ta"]["msd"]:.5f} Aa^2,'
               f' mean energy {1e3 * res["elements"]["Ta"]["mean_energy"]:.2f}'
               f' meV, imaginary {res["n_imaginary"]}' )
    ( out / 'phonons.json' ).write_text( json.dumps( summary, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
