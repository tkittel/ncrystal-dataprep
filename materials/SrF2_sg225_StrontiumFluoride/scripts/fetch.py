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
# structures compared, the phonons of phonondb and of the Materials Project,
# and the heat capacity from the NIST-JANAF tables. EXFOR has no measurements
# of SrF2 (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'SrF2_sg225_StrontiumFluoride.ncmat' )
    fetch.cod_cif( p, 9009043, note = 'Wyckoff 1963, used' )
    fetch.cod_cif( p, 9016413, note = ( 'Yakovenchuk et al. 2010, natural '
                                        'strontiofluorite' ) )
    fetch.mp_cif( p, 981, note = 'DFT' )
    fetch.phonondb( p, 981, '6b298c45-92b2-43ae-9ed0-b9cbb3dd23ae' )
    fetch.mp_phonon_dos( p, 981, note = ( 'DFT (VASP, pheasy), at its '
                                          'relaxed cell' ) )
    fetch.janaf( p, 'F-102', note = ( 'Cp of crystalline SrF2, per mol of '
                                      'SrF2' ) )
    p.write()

if __name__ == '__main__':
    main()
