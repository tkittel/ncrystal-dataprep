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
# structures compared, the phonons of phonondb and of the Materials Project,
# and the heat capacity from the NIST-JANAF tables. EXFOR has no thermal
# cross sections of SiC (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'SiC-beta_sg216_BetaSiliconCarbide.ncmat' )
    fetch.cod_cif( p, 1010995, note = 'Braekken 1930, cited by the old file' )
    fetch.cod_cif( p, 1011031, note = 'Burdick and Owen 1918' )
    fetch.cod_cif( p, 9008856, note = 'Wyckoff 1963' )
    fetch.mp_cif( p, 8062, note = 'DFT' )
    fetch.mp_phonon_dos( p, 8062, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    fetch.phonondb( p, 8062, '0c24827c-bfb1-4e50-8312-c054ec2069cb' )
    fetch.janaf( p, 'C-101', note = ( 'Cp and S of crystalline beta-SiC, per '
                                      'mol of SiC' ) )
    p.write()

if __name__ == '__main__':
    main()
