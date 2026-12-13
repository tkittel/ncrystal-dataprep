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
# structures compared, and the phonons of phonondb and of the Materials
# Project.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZnS_sg216_Sphalerite.ncmat' )
    fetch.cod_cif( p, 9000107, note = ( 'Skinner 1961, synthetic ZnS, '
                                        'a=5.4093 at 25C, used' ) )
    fetch.cod_cif( p, 1100043, note = ( 'Jumpertz 1955, a=5.4145(90), cited '
                                        'by the old file' ) )
    fetch.cod_cif( p, 1538617, note = 'Juza et al. 1956' )
    fetch.mp_cif( p, 10695, note = 'DFT' )
    fetch.phonondb( p, 10695, 'e55ae1b3-b556-49b8-a1bd-83a061435410' )
    fetch.mp_phonon_dos( p, 10695, note = 'total phonon DOS' )
    p.write()

if __name__ == '__main__':
    main()
