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
# structures compared (including the B11C(CBC) model of mp-1238815), the
# phonons of phonondb (VDOS and uij used), the force constants of the
# Materials Project for both models (second opinion), and the heat
# capacity from the NIST-JANAF tables. EXFOR has no thermal cross sections
# of boron carbide (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'B4C_sg166_BoronCarbide.ncmat' )
    fetch.mp_cif( p, 696746, note = ( 'DFT (PBE), B12 icosahedra and C-C-C '
                                      'chains, cited by the old file' ) )
    fetch.mp_cif( p, 1238815, note = ( 'DFT (PBE), B11C icosahedra and '
                                       'C-B-C chains' ) )
    fetch.cod_cif( p, 4124697, note = ( 'Clark and Hoard 1943, B12 '
                                        'icosahedra and C-C-C chains, '
                                        'cell used' ) )
    fetch.cod_cif( p, 2235962, note = 'Sologub et al. 2012, B12.88C1.99, '
                   '293K' )
    fetch.phonondb( p, 696746, '39169759-a255-4e4e-b235-b609a52a6148',
                    note = 'VDOS, positions and uij used' )
    fetch.mp_force_constants( p, 696746, note = ( 'DFT (VASP, pheasy), at '
                                                  'its relaxed cell' ) )
    fetch.mp_born( p, 696746 )
    fetch.mp_force_constants( p, 1238815, note = ( 'DFT (VASP, pheasy), at '
                                                   'its relaxed cell' ) )
    fetch.mp_born( p, 1238815 )
    fetch.janaf( p, 'C-008', note = 'Cp of crystalline B4C' )
    p.write()

if __name__ == '__main__':
    main()
