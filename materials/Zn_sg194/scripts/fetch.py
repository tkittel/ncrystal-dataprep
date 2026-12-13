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
# structures compared, a pseudopotential for own DFT, the heat capacity from
# the NIST-JANAF tables, and measured cross sections from EXFOR.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Zn_sg194.ncmat' )
    fetch.cod_cif( p, 9008522, note = 'Wyckoff 1963, AMCSD entry 0011200' )
    for c in ( 9011599, 9012435 ):
        fetch.cod_cif( p, c )
    fetch.mp_cif( p, 79 )
    fetch.sg15( p, 'Zn' )
    fetch.janaf( p, 'Zn-001', note = 'Cp of crystalline Zn' )
    fetch.exfor( p, [ '11732005', '30547002', '30217002', '30528005' ] )
    p.write()

if __name__ == '__main__':
    main()
