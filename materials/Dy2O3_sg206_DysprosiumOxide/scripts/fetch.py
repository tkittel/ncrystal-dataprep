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
# structures compared (with the Y2-xDyxO3 series of the cited study, for its
# lattice parameters), the phonons of phonondb, and measured total cross
# sections of Dy from Dy2O3 samples (EXFOR, oxygen subtracted). The Materials
# Project has no phonons of mp-2345, NIST-JANAF no table of Dy2O3, and EXFOR
# no total cross sections of Dy2O3 itself (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Dy2O3_sg206_DysprosiumOxide.ncmat' )
    fetch.cod_cif( p, 1539592, note = ( 'Antic et al. 1993, Dy2O3 (x=2), '
                                        'cited by the old file' ) )
    for codid, x in ( ( 1539587, '0.2' ), ( 1539588, '0.5' ),
                      ( 1539589, '0.74' ), ( 1539590, '1.4' ),
                      ( 1539591, '1.8' ) ):
        fetch.cod_cif( p, codid, note = f'Antic et al. 1993, Y2-xDyxO3, x={x}' )
    fetch.mp_cif( p, 2345, note = 'DFT, positions used' )
    fetch.phonondb( p, 2345, '96fcb480-6949-4c69-bb9f-5f3df69dc851' )
    fetch.exfor( p, [ '21025002' ], note = ( 'Brunner and Widder 1967, '
                                            'Dy2O3 powder, O subtracted' ) )
    p.write()

if __name__ == '__main__':
    main()
