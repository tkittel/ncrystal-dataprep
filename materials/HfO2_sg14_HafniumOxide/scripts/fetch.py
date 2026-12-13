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
# structures compared (Ruh and Corfield 1970 for the cell), the phonons of
# phonondb (positions and uij) and of the Materials Project, and measured
# total cross sections of Hf metal (for the absorption). NIST-JANAF has no
# table of HfO2.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'HfO2_sg14_HafniumOxide.ncmat' )
    fetch.cod_cif( p, 9013470, note = ( 'Ruh and Corfield 1970, single '
                                        'crystal, cell used' ) )
    fetch.cod_cif( p, 1528988, note = ( 'cited by the old file, positions '
                                        'used' ) )
    fetch.cod_cif( p, 4001331, note = ( 'Henderson et al. 2007, compared '
                                        'only' ) )
    fetch.mp_cif( p, 352, note = 'DFT' )
    fetch.phonondb( p, 352, 'cf4daeab-4022-461b-927b-d8a2b08666d9',
                    note = 'positions and uij used' )
    fetch.mp_phonon_dos( p, 352, note = 'total phonon DOS' )
    fetch.exfor( p, [ '11635007', '12083004' ], note = (
        'Joki et al. 1961 and Moore 1961, natural Hf metal' ) )
    p.write()

if __name__ == '__main__':
    main()
