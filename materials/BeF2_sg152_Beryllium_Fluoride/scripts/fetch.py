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
# structures compared, the phonons of phonondb and of the Materials
# Project, and the heat capacity from the NIST-JANAF tables. EXFOR has no
# measurements of BeF2 (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'BeF2_sg152_Beryllium_Fluoride.ncmat' )
    fetch.cod_cif( p, 4324085, note = 'Ghalsasi and Ghalsasi 2011, at 100K, '
                   'used' )
    fetch.cod_cif( p, 1537223, note = 'Lacks and Gordon 1993, calculated' )
    fetch.mp_cif( p, 15951, note = 'DFT' )
    fetch.phonondb( p, 15951, 'f6e6320b-bd90-4fa5-aa66-d94c4c99d73b',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 15951, note = ( 'DFT (VASP, pheasy), at its '
                                            'relaxed cell' ) )
    fetch.janaf( p, 'Be-019', note = ( 'Cp of crystalline BeF2 (quartz '
                                       'forms), per mol of BeF2' ) )
    p.write()

if __name__ == '__main__':
    main()
