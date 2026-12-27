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



# Fetches the input files: the data file as it was, CIF files of the structures
# compared, the heat capacity from the NIST-JANAF tables and the total cross
# sections from EXFOR shown on the validation page. phonondb has no elemental
# metals and the Materials Project no phonons of Ni. The note
# materialsproject.md was written by a search across materials and is kept with
# its entry.

from ncdataprep import fetch

exfor = [ '11762002', '11355002', '21070002', '11468003', '11732004',
          '21282003', '10501015', '41323003', '30776005' ]

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Ni_sg225.ncmat' )
    fetch.cod_cif( p, 9008476, note = 'Wyckoff 1963 (AMCSD 0011153), used' )
    fetch.cod_cif( p, 9012427, note = 'Jette and Foote 1935, 25C, in kX' )
    fetch.cod_cif( p, 9013024, note = 'Suh et al. 1988, 293K' )
    fetch.mp_cif( p, 23, note = 'DFT' )
    fetch.janaf( p, 'Ni-001', note = 'Cp of crystalline Ni' )
    fetch.exfor( p, exfor )
    p.write()

if __name__ == '__main__':
    main()
