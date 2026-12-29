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

# Fetches the input files: the data file as it is in NCrystal, the CIF files
# of the three UF6 structures in COD (Levy et al. 1976, single crystal

# Fetches the input files: the data file as it is in NCrystal, the CIF files
# of the structure (COD 7222775, Reckeweg et al. 2003, and Materials Project
# mp-18337), the phonons of phonondb and the force constants of the
# Materials Project (VDOS candidates and uij), the NIST-JANAF table of
# Be3N2, and EXFOR total cross sections of N2 gas and Be metal (checks of the
# element data: EXFOR has no data of Be3N2 below 0.1 MeV). Also records the
# tables transcribed from publications, placed in input/ by hand.

import json
import os

from ncdataprep import fetch

def mp_born( p, mpid ):
    # Born effective charges and electronic dielectric tensor of the pheasy
    # phonon calculation of the Materials Project (not kept by
    # fetch.mp_force_constants), with the species and positions of its cell
    # (the same as of the force constants) to check the order of the atoms.
    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        doc = next( d for d in m.materials.phonon.search(
            material_ids = [ f'mp-{mpid}' ] )
                    if str( getattr( d.phonon_method, 'value',
                                     d.phonon_method ) ) == 'pheasy' )
    s = doc.structure
    out = { 'material_id' : f'mp-{mpid}', 'phonon_method' : 'pheasy',
            'species' : [ str( x ) for x in s.species ],
            'frac_coords' : s.frac_coords.round( 8 ).tolist(),
            'born' : [ [ [ float( x ) for x in r ] for r in z ]
                       for z in doc.born ],
            'epsilon' : [ [ float( x ) for x in r ]
                          for r in doc.epsilon_static ] }
    p.add( f'mp-{mpid}_born.json',
           origin = f'Materials Project phonons of mp-{mpid}',
           url = f'https://www.materialsproject.org/materials/mp-{mpid}',
           terms = 'CC-BY-4.0',
           licence_stated_at = ( 'https://next-gen.materialsproject.org/'
                                 'about/terms' ),
           note = ( 'Born effective charges and dielectric tensor '
                    '(epsilon_static of the phonon document, used as the '
                    'electronic one) of the pheasy calculation' )
          ).write_text( json.dumps( out, indent = 1 ) + '\n' )

def transcribed( p ):
    # Tables transcribed from publications (independent transcriptions,
    # checked against the page), placed in input/ by hand.
    for fn, origin, doi, what in (
            ( 'furukawa1970_table4.csv', 'G. T. Furukawa and M. L. Reilly, '
              'J. Res. Natl. Bur. Stand. 74A (1970) 617',
              '10.6028/jres.074A.049', 'Table 4' ),
            ( 'reckeweg2003_table2.csv', 'O. Reckeweg, C. Lind, A. Simon '
              'and F. J. DiSalvo, Z. Naturforsch. B 58 (2003) 159',
              '10.1515/znb-2003-0124', 'Table 2' ) ):
        f = p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
                   doi = doi, terms = 'publication-values',
                   note = f'values transcribed from {what}' )
        if not f.exists():
            raise SystemExit( f'missing transcription {f}' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Be3N2_sg206_BerylliumNitride.ncmat' )
    fetch.cod_cif( p, 7222775, note = ( 'Reckeweg et al. 2003, X-ray powder '
                                        'at 293K, the structure of the data '
                                        'file' ) )
    fetch.mp_cif( p, 18337, note = 'DFT' )
    fetch.phonondb( p, 18337, '0d487846-2d76-4a7e-8dfa-a44dac59b913' )
    fetch.mp_force_constants( p, 18337, note = ( 'DFT (VASP, pheasy), at '
                                                 'its relaxed cell, VDOS '
                                                 'candidate' ) )
    mp_born( p, 18337 )
    fetch.janaf( p, 'Be-061', note = 'Be3N2 (cr), alpha phase' )
    fetch.exfor( p, [ '11150004' ], note = 'Melkonian 1949, N2 gas' )
    fetch.exfor( p, [ '13728002' ], note = 'Harvey et al. 1991, N2 gas' )
    fetch.exfor( p, [ '13733002' ], note = 'Harvey et al., Be metal' )
    transcribed( p )
    p.write()

if __name__ == '__main__':
    main()
