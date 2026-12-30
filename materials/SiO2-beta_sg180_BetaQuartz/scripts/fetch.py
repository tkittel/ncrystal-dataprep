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
# structures compared (Kihara 1990 at 848K used, with its uij), the phonons of
# phonondb and the force constants of the Materials Project (both of the
# unstable 0K structure), those of alpha-quartz from phonondb, and the
# NIST-JANAF table of quartz.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'SiO2-beta_sg180_BetaQuartz.ncmat' )
    fetch.cod_cif( p, 9005025, note = ( 'Kihara 1990, X-ray single crystal, '
                                        '848K, structure and uij used' ) )
    fetch.cod_cif( p, 9005029, note = 'Kihara 1990, 891K, compared' )
    fetch.cod_cif( p, 9005033, note = 'Kihara 1990, 1078K, compared' )
    fetch.cod_cif( p, 1100019, note = ( 'Wright and Lehmann 1981, neutron, '
                                        'O split, compared' ) )
    fetch.cod_cif( p, 1011200, note = 'Wyckoff 1926, used by the old file' )
    fetch.mp_cif( p, 6922, note = 'DFT' )
    fetch.mp_force_constants( p, 6922, note = ( 'DFT (VASP, pheasy), at '
                                                'its relaxed cell' ) )
    fetch.mp_born( p, 6922 )
    fetch.phonondb( p, 6922, '93d8ebae-5983-49de-b34c-61e055f72d0b',
                    note = 'compared' )
    fetch.phonondb( p, 7000, 'ee371b43-32fd-4451-a705-f02fe8f2fb2d',
                    note = 'alpha-quartz (P3_121), compared' )
    fetch.janaf( p, 'O-037', note = 'quartz (beta above 847K)' )
    p.write()

if __name__ == '__main__':
    main()
