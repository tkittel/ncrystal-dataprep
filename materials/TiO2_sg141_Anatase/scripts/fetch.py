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
# structures compared (Horn et al. 1972 used), the phonons of phonondb and the
# force constants of the Materials Project (VDOS curves and uij), and the
# NIST-JANAF table of anatase.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'TiO2_sg141_Anatase.ncmat' )
    fetch.cod_cif( p, 9008213, note = ( 'Horn et al. 1972, 25C, structure '
                                        'used' ) )
    fetch.cod_cif( p, 9015929, note = ( 'Howard et al. 1991, neutron, '
                                        'displacements compared (the uij '
                                        'columns are mixed up)' ) )
    fetch.cod_cif( p, 5000223, note = 'Horn et al. 1972, 300C, compared' )
    fetch.cod_cif( p, 7206075, note = 'Rezaee et al. 2011, compared' )
    fetch.mp_cif( p, 390, note = 'DFT' )
    fetch.mp_force_constants( p, 390, note = ( 'DFT (VASP, pheasy), at its '
                                               'relaxed cell' ) )
    fetch.mp_born( p, 390 )
    fetch.phonondb( p, 390, 'a241b2c3-70d6-4e0a-9230-952b44c6acf1',
                    note = 'compared' )
    fetch.janaf( p, 'O-042', note = 'anatase' )
    p.write()

if __name__ == '__main__':
    main()
