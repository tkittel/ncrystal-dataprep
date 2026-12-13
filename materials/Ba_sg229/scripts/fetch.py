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
# total cross sections of Havens 1952 from EXFOR. phonondb and the
# Materials Project have no phonons of bcc Ba (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Ba_sg229.ncmat' )
    fetch.cod_cif( p, 9008529, note = ( 'Wyckoff 1963, 300K, cited by the '
                                        'old file, used' ) )
    fetch.cod_cif( p, 9008528, note = 'Wyckoff 1963, 5K' )
    fetch.cod_cif( p, 9012729, note = 'Hirst et al. 1956, 25C' )
    fetch.mp_cif( p, 122, note = 'DFT' )
    fetch.janaf( p, 'Ba-002', note = 'Cp of crystalline Ba' )
    fetch.exfor( p, [ '11361007' ] )
    p.write()

if __name__ == '__main__':
    main()
