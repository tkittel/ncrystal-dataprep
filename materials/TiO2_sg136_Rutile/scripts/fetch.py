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
# structures compared (Meagher and Lager 1979 used), the phonons of phonondb
# and the force constants of the Materials Project (VDOS curves and uij),
# and the NIST-JANAF table of rutile. EXFOR has no thermal cross sections of
# TiO2 (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'TiO2_sg136_Rutile.ncmat' )
    fetch.cod_cif( p, 9004141, note = ( 'Meagher and Lager 1979, 25C, '
                                        'structure used' ) )
    fetch.cod_cif( p, 9015662, note = ( 'Howard et al. 1991, neutron, '
                                        'displacements compared (the uij '
                                        'columns are mixed up)' ) )
    fetch.cod_cif( p, 9001681, note = ( 'Swope et al. 1995, synthetic, '
                                        '300K, displacements compared' ) )
    fetch.cod_cif( p, 9007531, note = 'Baur and Khan 1971, compared' )
    fetch.cod_cif( p, 1534781, note = ( 'Seki et al. 1984, listed by the '
                                        'old file, compared' ) )
    fetch.mp_cif( p, 2657, note = 'DFT' )
    fetch.phonondb( p, 2657, '52c93f4e-c19d-4dec-8d63-616f19207388',
                    note = 'compared' )
    fetch.mp_force_constants( p, 2657, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell' ) )
    fetch.janaf( p, 'O-043', note = 'rutile' )
    p.write()

if __name__ == '__main__':
    main()
