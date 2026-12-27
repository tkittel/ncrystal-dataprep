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
# structures compared (the cited Wyckoff entry and precision cells near room
# temperature), the structure and phonons of the Materials Project, and
# total cross sections of Ge from EXFOR (see README.md).
# input/materialsproject.md is kept.

from ncdataprep import fetch

EXFOR = [ '22036002', '22036003', '22036004', '30528006', '30668002',
          '30668003', '30231002', '30905002', '41323006', '22046018' ]

def main():
    p = fetch.Provenance()
    # Written by a search across materials, kept as it is.
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Ge_sg227.ncmat' )
    fetch.cod_cif( p, 9008567, note = 'Wyckoff 1963 (AMCSD 0011245), cited' )
    fetch.cod_cif( p, 9011050, note = 'Cooper 1962, 297.75K' )
    fetch.cod_cif( p, 9011629, note = 'Smakula and Kalnajs 1955, 298.15K' )
    fetch.cod_cif( p, 9011999, note = 'Hom et al. 1975, 298.15K' )
    fetch.mp_cif( p, 32, note = 'DFT' )
    fetch.mp_phonon_dos( p, 32, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                         'cell' ) )
    fetch.exfor( p, EXFOR )
    p.write()

if __name__ == '__main__':
    main()
