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
# structures compared (Antao and Hassan 2009 used), the phonons of phonondb
# and the force constants of the Materials Project (VDOS curves and uij).
# NIST-JANAF has no table of aragonite (Robie and Hemingway 1995 is typed
# into scripts/produce.py), and EXFOR no thermal cross sections (see
# README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaCO3_sg62_Aragonite.ncmat' )
    fetch.cod_cif( p, 9013799, note = ( 'Antao and Hassan 2009, single '
                                        'crystal, structure used' ) )
    fetch.cod_cif( p, 9000229, note = ( 'Dal Negro and Ungaretti 1971, '
                                        'displacements compared' ) )
    fetch.cod_cif( p, 5000085, note = ( 'de Villiers 1971, displacements '
                                        'compared' ) )
    fetch.cod_cif( p, 2103119, note = ( 'Bevan et al. 2002, single crystal '
                                        '(refined in P-1), displacements '
                                        'compared' ) )
    fetch.cod_cif( p, 2100187, note = 'Caspi et al. 2005, compared' )
    fetch.cod_cif( p, 4001361, note = ( 'Pokroy et al. 2007, geological, '
                                        'displacements compared' ) )
    fetch.cod_cif( p, 4001363, note = ( 'Pokroy et al. 2007, geological, '
                                        'annealed, compared' ) )
    fetch.mp_cif( p, 4626, note = 'DFT' )
    fetch.phonondb( p, 4626, '9c201aca-fba6-4c53-9a09-7cca8c931937',
                    note = 'compared' )
    fetch.mp_force_constants( p, 4626, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell' ) )
    fetch.mp_born( p, 4626 )
    p.write()

if __name__ == '__main__':
    main()
