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
# total cross sections of Joki et al. 1955 from EXFOR. phonondb and the
# Materials Project have no phonons of Rb (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Rb_sg229.ncmat' )
    fetch.cod_cif( p, 9012876, note = ( 'Kelly and Pearson 1955, 297K, '
                                        'used' ) )
    fetch.cod_cif( p, 9012879, note = 'Kelly and Pearson 1955, 297K' )
    fetch.cod_cif( p, 9008550, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, 78K' ) )
    fetch.cod_cif( p, 9011009, note = 'Barrett 1956, 78K' )
    fetch.cod_cif( p, 9011008, note = 'Barrett 1956, 5K' )
    fetch.janaf( p, 'Rb-002', note = 'Cp of crystalline Rb' )
    fetch.exfor( p, [ '11443004' ] )
    p.write()

if __name__ == '__main__':
    main()
