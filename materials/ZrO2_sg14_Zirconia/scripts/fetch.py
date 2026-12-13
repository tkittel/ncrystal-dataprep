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
# structures compared (Howard et al. 1988 used), the phonons of phonondb
# (uij) and of the Materials Project, and the NIST-JANAF table of ZrO2.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZrO2_sg14_Zirconia.ncmat' )
    fetch.cod_cif( p, 9016714, note = ( 'Howard et al. 1988, neutron powder,'
                                        ' structure used' ) )
    fetch.cod_cif( p, 1528984, note = ( 'cited by the old file (same '
                                        'positions, another cell)' ) )
    fetch.cod_cif( p, 9007485, note = ( 'Smith and Newkirk 1965, single '
                                        'crystal, compared only' ) )
    fetch.cod_cif( p, 2300296, note = ( 'Suzuki-Muresan et al. 2010, '
                                        'powder at 298K, compared only' ) )
    fetch.mp_cif( p, 2858, note = 'DFT' )
    fetch.phonondb( p, 2858, '3e0ffbae-6aa5-4053-964b-f33279abc6db',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 2858, note = 'total phonon DOS' )
    fetch.janaf( p, 'O-052', note = 'ZrO2, monoclinic to 1478K' )
    p.write()

if __name__ == '__main__':
    main()
