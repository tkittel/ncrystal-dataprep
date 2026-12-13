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
# structures compared, the phonons of the Materials Project (DOS and force
# constants) and total cross sections from EXFOR. phonondb has no entry for
# Sn (see README.md), NIST-JANAF no table.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Sn_sg141.ncmat' )
    fetch.cod_cif( p, 9012005, note = 'Straumanis 1949, 25C, used' )
    fetch.cod_cif( p, 9008570, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, the cell of Straumanis 1949 '
                                        'in kX units' ) )
    fetch.cod_cif( p, 1534488, note = 'Lee and Raynor 1954' )
    fetch.cod_cif( p, 7040217, note = 'Allison et al. 2016, neutron, 298K' )
    fetch.cod_cif( p, 7222460, note = 'Oehl et al. 2015' )
    fetch.mp_cif( p, 84, note = 'DFT' )
    fetch.mp_phonon_dos( p, 84, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                         'cell' ) )
    fetch.mp_force_constants( p, 84, note = ( 'DFT (VASP, pheasy), at its '
                                              'relaxed cell' ) )
    fetch.exfor( p, [ '30592002', '11355003', '11355004', '11795003',
                      '41323007', '22451016' ] )
    p.write()

if __name__ == '__main__':
    main()
