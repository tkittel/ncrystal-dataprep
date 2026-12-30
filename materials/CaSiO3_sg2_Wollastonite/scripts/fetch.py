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
# structures compared (wollastonite-1A, and wollastonite-2M for its
# displacements), the force constants of the Materials Project for mp-4429
# (VDOS and uij used), and the phonons of phonondb for wollastonite-2M
# (mp-5733, second opinion). NIST-JANAF has no table of CaSiO3, and EXFOR
# no measurements of it (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaSiO3_sg2_Wollastonite.ncmat' )
    fetch.cod_cif( p, 9012890, note = 'Ito et al. 1969, cited by the old '
                   'file' )
    fetch.cod_cif( p, 9005777, note = ( 'Ohashi 1984, wollastonite-1A, '
                                        'used' ) )
    fetch.cod_cif( p, 9011452, note = ( 'Hesse 1984, wollastonite-2M, '
                                        'displacements compared' ) )
    fetch.mp_cif( p, 4429, note = 'DFT' )
    fetch.mp_force_constants( p, 4429, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell, VDOS and uij '
                                                'used' ) )
    fetch.mp_born( p, 4429 )
    fetch.phonondb( p, 5733, '11475495-e836-4aea-b16a-8d5295d27347',
                    note = 'wollastonite-2M, compared' )
    p.write()

if __name__ == '__main__':
    main()
