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



# Fetches the input files: CIF files of the structures compared, the SG15
# pseudopotential and the all-electron PBE equation of state of bcc Cs (for
# the own calculation), the heat capacity of the NIST-JANAF tables and the
# total cross sections of EXFOR, and the structure and phonons (force
# constants) of the Materials Project entry mp-1 (needs
# MATERIALSPROJECT_USER_API_KEY). phonondb has no entry for Cs (see
# README.md).

import hashlib
import io
import json
import zipfile

from ncdataprep import fetch

def acwf( p ):
    # All-electron PBE equation of state of bcc Cs (average of WIEN2k and
    # FLEUR, Bosoni et al., Nat. Rev. Phys. 6 (2024) 45), to check the
    # pseudopotential. Only the Cs entries are kept from the 20 MB archive
    # (sha256 checked).
    url = ( 'https://archive.materialscloud.org/records/yf0rj-w3r97/files/'
            'ACWF-verification-data-and-scripts.zip?download=1' )
    raw = fetch.download( url )
    sha = 'b92255790ce222c6d6f429e907819cb6e8903b4bcd2592609d9d34ec4feb9242'
    assert hashlib.sha256( raw ).hexdigest() == sha
    name = ( 'ACWF-verification-data-and-scripts/reference-dataset/'
             'results-unaries-verification-PBE-v1-AE-average.json' )
    with zipfile.ZipFile( io.BytesIO( raw ) ) as z:
        d = json.loads( z.read( name ) )
    out = { k : { s : v for s, v in d[k].items() if s.startswith( 'Cs-' ) }
            for k in ( 'BM_fit_data', 'num_atoms_in_sim_cell' ) }
    p.add( 'acwf_ae_pbe_cs.json', origin = (
        'ACWF verification data (Bosoni et al., Nat. Rev. Phys. 6 (2024) 45,'
        ' https://doi.org/10.1038/s42254-023-00655-3), file ' + name +
        ' of the archive (sha256 ' + sha + '), Cs entries only (volume per'
        ' atom in Aa^3, bulk modulus in eV/Aa^3)' ),
           url = url, doi = '10.24435/materialscloud:s4-3h',
           terms = 'CC-BY-4.0' ).write_text(
               json.dumps( out, indent = 1, sort_keys = True ) + '\n' )

def main():
    p = fetch.Provenance()
    fetch.cod_cif( p, 9011011, note = 'Barrett 1956, 78K, used' )
    fetch.cod_cif( p, 9011010, note = 'Barrett 1956, 5K' )
    fetch.cod_cif( p, 9008533, note = 'Wyckoff 1963, 78K (from Barrett)' )
    fetch.cod_cif( p, 9008532, note = 'Wyckoff 1963, 5K (from Barrett)' )
    fetch.mp_cif( p, 1, note = 'bcc Cs, PBE' )
    fetch.mp_force_constants( p, 1, note = 'pheasy, 3x3x3 supercell of 27'
                              ' atoms, a=6.011Aa' )
    fetch.sg15( p, 'Cs' )
    acwf( p )
    fetch.janaf( p, 'Cs-002', note = 'Cp of crystalline Cs' )
    fetch.exfor( p, [ '12004002', '12087002' ] )
    p.write()

if __name__ == '__main__':
    main()
