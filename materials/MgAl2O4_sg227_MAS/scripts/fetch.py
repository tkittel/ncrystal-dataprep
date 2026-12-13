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
# structures compared (with measured displacements), the phonons of
# phonondb and of the Materials Project, and the heat capacity from the
# NIST-JANAF tables. EXFOR has no measurements of MgAl2O4 (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgAl2O4_sg227_MAS.ncmat' )
    fetch.cod_cif( p, 9005767, note = 'Ishii et al. 1982, used' )
    fetch.cod_cif( p, 5000120, note = 'Yamanaka 1983' )
    fetch.cod_cif( p, 9007115, note = ( 'Carbonin et al. 2002, single '
                                        'crystal X-ray at 298K' ) )
    fetch.cod_cif( p, 9001364, note = ( 'Peterson et al. 1991, neutron '
                                        'powder at 293K' ) )
    fetch.mp_cif( p, 3536, note = 'DFT' )
    fetch.phonondb( p, 3536, '3ea18722-a4c2-4189-a560-cef0d58f4d0f',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 3536, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    fetch.janaf( p, 'Al-089', note = ( 'Cp of crystalline MgAl2O4, per mol '
                                       'of MgAl2O4' ) )
    p.write()

if __name__ == '__main__':
    main()
