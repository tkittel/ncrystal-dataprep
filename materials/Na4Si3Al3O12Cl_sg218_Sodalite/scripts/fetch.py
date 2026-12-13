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
# structures compared (with measured displacements), and the phonons of
# phonondb and of the Materials Project. NIST-JANAF has no table of
# sodalite, and EXFOR no measurements of it (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Na4Si3Al3O12Cl_sg218_Sodalite.ncmat' )
    fetch.cod_cif( p, 9013320, note = ( 'Antao et al. 2008 (AMCSD 0006211), '
                                        'used' ) )
    fetch.cod_cif( p, 2101556, note = ( 'McMullan et al. 1996, neutron, '
                                        'room temperature' ) )
    fetch.cod_cif( p, 1000028, note = 'Hassan and Grundy 1984' )
    fetch.cod_cif( p, 1011185, note = 'Pauling 1930' )
    fetch.cod_cif( p, 9003318, note = 'Hassan et al. 2004, at 301K' )
    fetch.cod_cif( p, 9003323, note = 'Hassan et al. 2004, at 543K' )
    fetch.mp_cif( p, 23145, note = 'DFT' )
    fetch.phonondb( p, 23145, 'c191b6f9-8353-48db-9ec5-ba9d31d89159',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 23145, note = ( 'DFT (VASP, pheasy), at its '
                                            'relaxed cell' ) )
    p.write()

if __name__ == '__main__':
    main()
