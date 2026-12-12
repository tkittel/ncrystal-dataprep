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
# structures compared, and the phonons of MgH2 in phonondb.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgD2_sg136_MagnesiumDeuteride.ncmat' )
    fetch.cod_cif( p, 2310994, note = 'Zachariasen et al. 1963, used' )
    fetch.cod_cif( p, 2310000, note = ( 'Zachariasen et al. 1963, with the '
                                        'cell of MgH2, used before' ) )
    fetch.cod_cif( p, 4124639, note = 'MgH2, Ellinger et al. 1955' )
    fetch.mp_cif( p, 23710, note = 'MgH2, DFT' )
    fetch.phonondb( p, 23710, '2cb18663-55e1-413f-8819-63887550d29f',
                    note = 'MgH2' )
    p.write()

if __name__ == '__main__':
    main()
