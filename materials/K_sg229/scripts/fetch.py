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
# structures compared, the heat capacity from the NIST-JANAF tables and the
# total cross sections of Joki et al. 1955 from EXFOR. phonondb has no
# phonons of K, those of the Materials Project are not used (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'K_sg229.ncmat' )
    fetch.cod_cif( p, 9011970, note = ( 'Liu 1986, bcc at zero pressure '
                                        '(room temperature), used' ) )
    fetch.cod_cif( p, 9008540, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, 78K' ) )
    fetch.cod_cif( p, 9011007, note = 'Barrett 1956, 78K' )
    fetch.cod_cif( p, 9011005, note = 'Barrett 1956, 5K' )
    fetch.mp_cif( p, 58, note = 'DFT' )
    fetch.janaf( p, 'K-002', note = 'Cp of crystalline K' )
    fetch.exfor( p, [ '11443003' ] )
    p.write()

if __name__ == '__main__':
    main()
