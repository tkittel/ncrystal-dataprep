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
# structures compared, the phonons of MgH2 in phonondb and in the Materials
# Project, and the heat capacity and entropy of NIST-JANAF.

from ncdataprep import fetch

_granada = ( 'https://raw.githubusercontent.com/tkittel/ncrystal-datalib/main/'
             '3rdparty/literature/granada2021_mgh2.json' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgH2_sg136_MagnesiumHydride.ncmat' )
    fetch.cod_cif( p, 4124639, note = 'Ellinger et al. 1955, used' )
    fetch.cod_cif( p, 2310994, note = ( 'MgD2, Zachariasen et al. 1963 '
                                        '(neutron), compared' ) )
    fetch.mp_cif( p, 23710, note = 'DFT' )
    fetch.phonondb( p, 23710, '2cb18663-55e1-413f-8819-63887550d29f',
                    note = 'uij and VDOS candidate' )
    fetch.mp_force_constants( p, 23710, note = ( 'DFT (VASP, pheasy), at its '
                                                 'relaxed cell, compared' ) )
    fetch.mp_born( p, 23710 )
    fetch.janaf( p, 'H-056', note = 'MgH2 (cr)' )
    p.add( 'granada2021_mgh2.json', origin = (
        'ncrystal-datalib: total cross sections of MgH2 at 20 and 293K '
        'measured by Granada et al. 2021 (VESUVIO, ISIS)' ), url = _granada,
           terms = 'CC-BY-SA-4.0', doi = '10.3233/JNR-210013',
           licence_stated_at = 'https://arxiv.org/abs/2103.09145',
           note = 'compared' ).write_bytes( fetch.download( _granada ) )
    p.write()

if __name__ == '__main__':
    main()
