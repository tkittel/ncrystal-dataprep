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
# structures compared and the phonons of phonondb. The Materials Project has
# no phonons of mp-2652, NIST-JANAF no table of Y2O3, and EXFOR no total
# cross sections of Y2O3 (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Y2O3_sg206_Yttrium_Oxide.ncmat' )
    fetch.cod_cif( p, 1513300, note = 'Ferreira et al. 2005, 295K, used' )
    fetch.cod_cif( p, 7205917, note = ( 'Park et al. 2011, cited by the old '
                                        'file' ) )
    fetch.cod_cif( p, 1009013, note = 'Baldinozzi et al. 1998' )
    fetch.mp_cif( p, 2652, note = 'DFT' )
    fetch.phonondb( p, 2652, '424b8fc4-9b50-4d20-a5c5-2cc0c7fdd995' )
    p.write()

if __name__ == '__main__':
    main()
