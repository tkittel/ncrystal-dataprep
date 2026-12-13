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
# structures compared (Catti et al. 1995 used), phonons of phonondb (the
# P-3m1 entry and a C2 one with H off the 3-fold axis), and the NIST-JANAF
# table of Mg(OH)2. The Materials Project has no phonons of brucite.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgO2H2_sg164_MagnesiumHydroxide.ncmat' )
    fetch.cod_cif( p, 9006330, note = ( 'Catti et al. 1995, neutron powder, '
                                        'structure used' ) )
    fetch.cod_cif( p, 2101438, note = ( 'Desgranges et al. 1996, neutron, '
                                        '298K, H disordered, compared' ) )
    fetch.cod_cif( p, 2101439, note = ( 'Desgranges et al. 1996, neutron, '
                                        '70K, compared' ) )
    fetch.cod_cif( p, 1000054, note = ( 'Zigan and Rothbauer 1967, neutron, '
                                        'compared' ) )
    fetch.mp_cif( p, 30247, note = 'DFT' )
    fetch.phonondb( p, 30247, '0cd371ad-3813-43ea-ba14-8aae0c0872b0',
                    note = 'P-3m1, compared' )
    fetch.phonondb( p, 626143, 'fd71244d-b8f1-48b8-908c-21e598d29d8b',
                    note = 'C2, H off the 3-fold axis, compared' )
    fetch.janaf( p, 'H-057', note = 'Mg(OH)2 crystal' )
    fetch.janaf( p, 'Mg-008', note = 'MgO crystal, for the decomposition' )
    fetch.janaf( p, 'H-064', note = 'H2O gas, for the decomposition' )
    p.write()

if __name__ == '__main__':
    main()
