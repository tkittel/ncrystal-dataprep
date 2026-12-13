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
# structures compared (Maksimov et al. 1970 for the cell), the phonons of
# phonondb (positions and uij) and the phonon DOS of the Materials Project.
# NIST-JANAF has no table of Y2SiO5, and EXFOR no measurements of it (see
# README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Y2SiO5_sg15_YSO.ncmat' )
    fetch.cod_cif( p, 1542007, note = 'Maksimov et al. 1970, cell used' )
    fetch.cod_cif( p, 1001838, note = ( 'Michel et al. 1967, cell 3.8% '
                                        'larger, poor Si-O distances' ) )
    fetch.mp_cif( p, 3520, note = ( 'DFT, current relaxation (the old file '
                                    'has an earlier PBE one)' ) )
    fetch.phonondb( p, 3520, '941d3c98-49cb-4c0f-84f0-6d7b6292752b',
                    note = 'positions and uij used' )
    fetch.mp_phonon_dos( p, 3520, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    p.write()

if __name__ == '__main__':
    main()
