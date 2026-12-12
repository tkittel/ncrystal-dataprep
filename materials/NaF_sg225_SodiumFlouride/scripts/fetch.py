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
# structures compared, the phonons of phonondb and the heat capacity from
# the NIST-JANAF tables. EXFOR has no total cross sections of NaF in the
# thermal range (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'NaF_sg225_SodiumFlouride.ncmat' )
    fetch.cod_cif( p, 9007457, note = ( 'Deshpande 1961 (via AMCSD), at '
                                        '29.6C, used' ) )
    fetch.cod_cif( p, 9008679, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, a=4.62' ) )
    fetch.cod_cif( p, 1562978, note = ( 'Shirako et al. 2012, NaF at 300K '
                                        'with Uiso' ) )
    fetch.cod_cif( p, 1011141, note = 'Barth and Lunde 1927, villiaumite' )
    fetch.mp_cif( p, 682, note = 'DFT' )
    fetch.phonondb( p, 682, '5cd3f5f6-cf68-4b2e-a68c-260039764f96' )
    fetch.janaf( p, 'F-033', note = 'Cp of crystalline NaF, per mol of NaF' )
    p.write()

if __name__ == '__main__':
    main()
