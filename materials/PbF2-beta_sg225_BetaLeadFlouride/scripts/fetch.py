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
# and the heat capacity from the NIST-JANAF tables.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'PbF2-beta_sg225_BetaLeadFlouride.ncmat' )
    fetch.cod_cif( p, 9014557, note = ( 'Achary and Tyagi 2005, synthetic '
                                        'beta-PbF2, used' ) )
    fetch.cod_cif( p, 9015789, note = ( 'Mills et al. 2011, natural '
                                        'fluorocronite, cited by the old '
                                        'file' ) )
    fetch.cod_cif( p, 9009027, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 1530196, note = 'Koto et al. 1980' )
    fetch.mp_cif( p, 315, note = 'DFT' )
    fetch.phonondb( p, 315, 'acc82c86-f753-41e8-8e9a-628b2f7b91b3' )
    fetch.mp_phonon_dos( p, 315, note = 'total phonon DOS' )
    fetch.janaf( p, 'F-092', note = 'Cp and S of beta-PbF2, per mol of PbF2' )
    p.write()

if __name__ == '__main__':
    main()
