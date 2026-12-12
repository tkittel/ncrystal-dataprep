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
# structures compared and the heat capacity from the NIST-JANAF tables.
# EXFOR has no measurements on bcc Ca, and phonondb and the Materials
# Project no phonons of it (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Ca_sg229_Calcium-gamma.ncmat' )
    fetch.cod_cif( p, 9011034, note = ( 'Bernstein and Smith 1959, 467C, '
                                        'used' ) )
    fetch.cod_cif( p, 9008530, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, 773K' ) )
    fetch.cod_cif( p, 9012732, note = 'Schottmiller et al. 1958, 615C' )
    fetch.mp_cif( p, 21, note = 'DFT' )
    fetch.janaf( p, 'Ca-003', note = 'Cp of crystalline beta-Ca (bcc)' )
    p.write()

if __name__ == '__main__':
    main()
