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

# Fetches the input files: the data file as it was, the CIF file of its
# structure (Papiernik et al. 1982) and of the Materials Project, the phonons
# of phonondb (unstable, the source of the curves of the data file), the
# force constants of the Materials Project for alpha-ZrF4 (mp-561384) and
# for monoclinic beta-ZrF4 (mp-1194272, whose heat capacity was measured),
# the NIST-JANAF table of ZrF4 and the free-atom cross section of F measured
# by Koester et al. EXFOR has no measurements on ZrF4 (see README.md). Also
# lists the tables transcribed from publications, kept in input/.

import json
import os

from ncdataprep import fetch

def mp_nac( prov, mpid ):
    # Born effective charges and dielectric tensor of the pheasy phonon
    # document of a Materials Project entry (needs
    # MATERIALSPROJECT_USER_API_KEY), with the species and positions of its
    # cell (that of fetch.mp_force_constants), in mp-<id>_nac.json.
    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        doc = next( d for d in m.materials.phonon.search(
            material_ids = [ f'mp-{mpid}' ] )
                    if str( getattr( d.phonon_method, 'value',
                                     d.phonon_method ) ) == 'pheasy' )
    s = doc.structure
    out = { 'material_id' : f'mp-{mpid}', 'phonon_method' : 'pheasy',
            'species' : [ str( x ) for x in s.species ],
            'frac_coords' : s.frac_coords.tolist(),
            'born' : [ [ list( r ) for r in b ] for b in doc.born ],
            'dielectric' : [ list( r ) for r in doc.epsilon_static ] }
    prov.add( f'mp-{mpid}_nac.json',
              origin = f'Materials Project phonons of mp-{mpid}',
              url = f'https://www.materialsproject.org/materials/mp-{mpid}',
              terms = 'CC-BY-4.0',
              licence_stated_at = ( 'https://next-gen.materialsproject.org/'
                                    'about/terms' ),
              note = ( 'Born effective charges and dielectric tensor of the '
                       'pheasy phonons' ) ).write_text(
                           json.dumps( out, indent = 1 ) + '\n' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZrF4-beta_sg84.ncmat' )
    fetch.cod_cif( p, 2108041, note = 'Papiernik et al. 1982, used' )
    fetch.mp_cif( p, 561384, note = 'DFT' )
    fetch.phonondb( p, 561384, 'a65b2458-7a6a-4922-8c8d-dcba2bc3e376',
                    note = 'compared, 1x1x2 supercell, unstable' )
    fetch.mp_force_constants( p, 561384, note = (
        'DFT (VASP, pheasy, PBE), at its relaxed cell, VDOS and uij of the '
        'proposed data file' ) )
    fetch.mp_force_constants( p, 1194272, note = (
        'DFT (VASP, pheasy, PBE), monoclinic beta-ZrF4, compared with the '
        'calorimetry of Westrum 1965' ) )
    mp_nac( p, 561384 )
    mp_nac( p, 1194272 )
    fetch.janaf( p, 'F-144', note = 'Cp and S of crystalline ZrF4, per mol '
                 'of ZrF4 (Westrum 1965 below 300 K, monoclinic beta-ZrF4)' )
    fetch.exfor( p, [ '21660016' ], note = 'free-atom scattering cross '
                 'section of F, from MgF2' )
    tables = (
        ( 'papiernik1982_table1.csv', '10.1107/S0567740882008760',
          'R. Papiernik, D. Mercurio and B. Frit, Acta Cryst. B38 (1982) '
          '2347' ),
        ( 'westrum1965_table2.csv', '10.1021/je60025a021',
          'E. F. Westrum, Jr., J. Chem. Eng. Data 10 (1965) 140' ) )
    for fn, doi, origin in tables:
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' )
    p.write()

if __name__ == '__main__':
    main()
