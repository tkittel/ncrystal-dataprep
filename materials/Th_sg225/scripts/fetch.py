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
# structure (COD) and of the Materials Project entry, and the total cross
# sections of Th metal shown on the validation page (EXFOR). The note
# materialsproject.md was written by a search across materials and is kept
# with its entry.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Th_sg225.ncmat' )
    fetch.cod_cif( p, 9008485, note = ( 'Wyckoff 1963 (AMCSD 0011162), '
                                        'structure of the file' ) )
    fetch.mp_cif( p, 37, note = 'DFT' )
    fetch.exfor( p, [ '10956002', '10973002', '21964002', '21759002',
                      '12247002' ] )
    p.write()

if __name__ == '__main__':
    main()
