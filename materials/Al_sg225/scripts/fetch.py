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
# structures compared, a pseudopotential for own DFT, and the heat capacity
# from the NIST-JANAF tables.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Al_sg225.ncmat' )
    for c in ( 9008460, 9012428, 9011602, 9012002 ):
        fetch.cod_cif( p, c )
    fetch.mp_cif( p, 134 )
    fetch.sg15( p, 'Al' )
    fetch.janaf( p, 'Al-001', note = 'Cp of crystalline Al' )
    fetch.exfor( p, [ '11782004', '21017002', '21017003', '21017004',
                      '11468002', '30528002', '11361003', '30206002',
                      '41323002', '10501003' ] )
    p.write()

if __name__ == '__main__':
    main()
