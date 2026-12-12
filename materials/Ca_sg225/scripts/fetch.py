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



# Fetches the input files: the data file as it was, CIF files of the
# structures compared, the phonon DOS of the Materials Project, the heat
# capacity from the NIST-JANAF tables and total cross sections from EXFOR.
# phonondb has no entry for Ca (see README.md).

import json
import os

from ncdataprep import fetch

def mp_phonon_dos( p, mpid, note ):
    # Phonon DOS of a Materials Project entry (needs
    # MATERIALSPROJECT_USER_API_KEY, see docs/sources.md), as frequencies
    # (THz) and densities, with the cell it was calculated for.
    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        d = m.materials.phonon.get_dos_from_material_id( f'mp-{mpid}' )
    s = d.structure
    out = { 'material_id' : f'mp-{mpid}',
            'spacegroup' : s.get_space_group_info()[0],
            'conventional_a' : s.to_conventional().lattice.a,
            'frequencies_THz' : [ float( x ) for x in d.frequencies ],
            'densities' : [ float( x ) for x in d.densities ] }
    fn = f'mp-{mpid}_phonon_dos.json'
    p.add( fn, origin = f'Materials Project phonons of mp-{mpid}',
           url = f'{fetch._mp}mp-{mpid}', terms = 'CC-BY-4.0',
           licence_stated_at = ( 'https://next-gen.materialsproject.org/'
                                 'about/terms' ),
           note = note ).write_text( json.dumps( out, indent = 1 ) + '\n' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Ca_sg225.ncmat' )
    fetch.cod_cif( p, 9011033, note = 'Bernstein and Smith 1959, 26C, used' )
    fetch.cod_cif( p, 9008464, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, no temperature' ) )
    fetch.cod_cif( p, 9012731, note = 'Schottmiller et al. 1958, 25C' )
    fetch.mp_cif( p, 45, note = 'DFT' )
    mp_phonon_dos( p, 45, note = 'DFT (VASP, pheasy), at its relaxed cell' )
    fetch.janaf( p, 'Ca-002', note = 'Cp of crystalline alpha-Ca (fcc)' )
    fetch.exfor( p, [ '30467002', '23531002' ] )
    p.write()

if __name__ == '__main__':
    main()
