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
# structures compared (the cited Wyckoff entry, precision cells near room
# temperature, the neutron refinement of Houben et al. 2023), the structure
# and phonons of the Materials Project, and total cross sections of carbon
# above 1 eV from EXFOR (see README.md).
# input/materialsproject.md is kept.

from ncdataprep import fetch

EXFOR = [ '11026005', '11361002', '11020003', '21144002' ]

def main():
    p = fetch.Provenance()
    # Written by a search across materials, kept as it is.
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'C_sg227_Diamond.ncmat' )
    fetch.cod_cif( p, 9008564, note = 'Wyckoff 1963 (AMCSD 0011242), cited' )
    fetch.cod_cif( p, 9012290, note = 'Straumanis and Aka 1951, 293.15K' )
    fetch.cod_cif( p, 9011997, note = 'Hom et al. 1975, 298.15K' )
    fetch.cod_cif( p, 2300702, note = ( 'Houben et al. 2023, neutron powder, '
                                        '293K, Uiso' ) )
    fetch.mp_cif( p, 66, note = 'DFT' )
    fetch.mp_phonon_dos( p, 66, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                         'cell' ) )
    fetch.exfor( p, EXFOR )
    p.write()

if __name__ == '__main__':
    main()
