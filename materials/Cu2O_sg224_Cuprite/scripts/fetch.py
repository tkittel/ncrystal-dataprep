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
# structures compared, the phonons of phonondb (uij used), the force
# constants of the Materials Project (second opinion), and the heat
# capacity from the NIST-JANAF tables. EXFOR has no thermal cross sections
# of Cu2O (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Cu2O_sg224_Cuprite.ncmat' )
    fetch.cod_cif( p, 9007497, note = 'Kirfel and Eichhorn 1990, used' )
    fetch.cod_cif( p, 9005769, note = 'Hafner and Nagel 1983' )
    fetch.cod_cif( p, 1000063, note = 'Neuburger 1930' )
    fetch.mp_cif( p, 361, note = 'DFT' )
    fetch.phonondb( p, 361, '68971256-6919-4e62-96cd-8c806ce3f528',
                    note = 'uij used' )
    fetch.mp_force_constants( p, 361, note = ( 'DFT (VASP, pheasy), at its '
                                               'relaxed cell' ) )
    fetch.mp_born( p, 361 )
    fetch.janaf( p, 'Cu-019', note = 'Cp of crystalline Cu2O' )
    p.write()

if __name__ == '__main__':
    main()
