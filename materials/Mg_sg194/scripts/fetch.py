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


# Fetches the input files: the data file as it was, the CIF files of the
# structures compared, the force constants of the Materials Project, the
# heat capacity of NIST-JANAF and the total cross sections of EXFOR shown
# in the README. input/materialsproject.md (search across materials) is
# kept.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Mg_sg194.ncmat' )
    fetch.cod_cif( p, 9008506, note = ( 'Wyckoff 1963 (AMCSD 0011183), '
                                        'structure of the file' ) )
    fetch.cod_cif( p, 9012001, note = 'Straumanis 1949, compared' )
    fetch.mp_cif( p, 153, note = 'DFT' )
    fetch.mp_force_constants( p, 153, note = ( 'DFT (VASP, pheasy), at its '
                                              'relaxed cell' ) )
    fetch.janaf( p, 'Mg-002', note = 'Cp and S of crystalline Mg' )
    fetch.exfor( p, [ '11145004', '21660014', '11026008', '10500008',
                      '11782003', '20582002' ] )
    p.write()

if __name__ == '__main__':
    main()
