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


# Fetches the input files: the data file as it was, and CIF files of the
# structures compared.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'GaSe_sg194_GalliumSelenide.ncmat' )
    fetch.cod_cif( p, 1530863, note = ( 'Tatarinova et al. 1956, cited by '
                                        'the data file of NCrystal 4.4.6' ) )
    fetch.cod_cif( p, 9008968, note = 'Wyckoff 1963' )
    fetch.mp_cif( p, 1943, note = 'DFT' )
    p.write()

if __name__ == '__main__':
    main()
