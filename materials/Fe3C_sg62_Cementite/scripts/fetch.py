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


# Fetches the input files: CIF files of the structures compared (Wood et
# al. 2004, neutron, at 4.2, 300 and 600K, and two older refinements), the
# Materials Project entry mp-510623 through its public OPTIMADE interface
# (the API with phonons needs MATERIALSPROJECT_USER_API_KEY, not at hand),
# and the SG15 pseudopotentials of Fe and C (for scripts/dft.py). phonondb
# has no entry for Fe3C (see README.md).

import json

from ncdataprep import fetch

WOOD = ( 'Wood et al. 2004, time-of-flight neutron powder diffraction '
         '(HRPD, ISIS)' )

def optimade( p, mpid ):
    # Structure of a Materials Project entry from its OPTIMADE interface
    # (no key needed), as returned.
    url = f'https://optimade.materialsproject.org/v1/structures/mp-{mpid}'
    d = json.loads( fetch.download( url ) )
    p.add( f'mp-{mpid}_optimade.json',
           origin = f'Materials Project entry mp-{mpid} (OPTIMADE)',
           url = url, terms = 'CC-BY-4.0',
           licence_stated_at = fetch._mp_terms,
           note = 'PBE (GGA) structure, cell in the Pbnm setting'
          ).write_text(
                        json.dumps( d, indent = 1, sort_keys = True ) + '\n' )

def main():
    p = fetch.Provenance()
    fetch.cod_cif( p, 2300076, note = f'{WOOD}, 300K, used' )
    fetch.cod_cif( p, 2300061, note = f'{WOOD}, 4.2K' )
    fetch.cod_cif( p, 2300091, note = f'{WOOD}, 600K (paramagnetic)' )
    fetch.cod_cif( p, 9016584, note = ( 'Herbstein and Smuts 1964, X-ray '
                                        'and neutron powder refinements' ) )
    fetch.cod_cif( p, 1008725, note = ( 'Fruchart et al. 1984, neutron '
                                        'powder diffraction' ) )
    optimade( p, 510623 )
    fetch.sg15( p, 'Fe' )
    fetch.sg15( p, 'C' )
    p.write()

if __name__ == '__main__':
    main()
