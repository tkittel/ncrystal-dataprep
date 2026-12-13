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
# structures compared, the phonons of phonondb and of the Materials Project,
# and the heat capacity from the NIST-JANAF tables.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'LiH_sg225_LithiumHydride.ncmat' )
    fetch.cod_cif( p, 2102764, note = ( 'Wu et al. 2007, LiD (minor phase), '
                                        'cited by the old file' ) )
    fetch.cod_cif( p, 1010895, note = 'Zintl and Harder 1935, LiH' )
    fetch.cod_cif( p, 9008668, note = 'Wyckoff 1963, LiH, a=4.0271' )
    fetch.mp_cif( p, 23703, note = 'DFT' )
    fetch.phonondb( p, 23703, 'adb9283f-09c8-4d2a-b40c-1a0a5b5229f1' )
    fetch.mp_phonon_dos( p, 23703, note = 'total phonon DOS' )
    fetch.janaf( p, 'H-014', note = 'Cp and S of crystalline LiH, per mol '
                 'of LiH' )
    p.write()

if __name__ == '__main__':
    main()
