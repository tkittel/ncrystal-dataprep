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
# structures compared (with the measured displacements of Saw et al. 1983)
# and the total cross sections of EXFOR shown in the README. NIST-JANAF has
# no Sc, and the Materials Project no phonons of Sc. input/materialsproject.md
# (search across materials) is kept.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Sc_sg194.ncmat' )
    fetch.cod_cif( p, 9008514, note = ( 'Wyckoff 1963 (AMCSD 0011192), '
                                        'cited by the file' ) )
    fetch.cod_cif( p, 9010985, note = ( 'Spedding et al. 1956, structure of '
                                        'the file' ) )
    fetch.cod_cif( p, 9011704, note = ( 'Saw et al. 1983, neutron single '
                                        'crystal, measured uij' ) )
    fetch.mp_cif( p, 67, note = 'DFT' )
    fetch.exfor( p, [ '10488003', '10687003', '22241010', '20965002',
                      '21280002', '21280003' ] )
    p.write()

if __name__ == '__main__':
    main()
