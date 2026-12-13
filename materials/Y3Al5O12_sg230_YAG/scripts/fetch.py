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
# structures compared (with measured displacements), and the phonons of
# phonondb (the Materials Project has none for mp-3050). NIST-JANAF has no
# table of Y3Al5O12, and EXFOR no measurements of it (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Y3Al5O12_sg230_YAG.ncmat' )
    fetch.cod_cif( p, 2003066, note = 'Nakatsuka et al. 1999, used' )
    fetch.cod_cif( p, 4312142, note = ( 'Dobrzycki et al. 2004, pure YAG '
                                        '(block y100), a=11.990' ) )
    fetch.cod_cif( p, 4312143, note = ( 'Dobrzycki et al. 2004, pure YAG '
                                        '(block y100), a=12.0003' ) )
    fetch.cod_cif( p, 1529037, note = 'Yoder and Keith 1950, cell only' )
    fetch.mp_cif( p, 3050, note = 'DFT' )
    fetch.phonondb( p, 3050, 'f100a92e-74a1-4050-95b9-974bef0ac861',
                    note = 'uij used' )
    p.write()

if __name__ == '__main__':
    main()
