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
# structures compared (Boher et al. 1985 used), the phonons of phonondb
# (VDOS curves and uij: the Materials Project has no phonons of mp-19921),
# and the NIST-JANAF table of red PbO. EXFOR has no thermal cross sections
# of PbO (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'PbO-alpha_sg129_Litharge.ncmat' )
    fetch.cod_cif( p, 9012701, note = ( 'Boher et al. 1985, 295K, single '
                                        'crystal, structure used' ) )
    fetch.cod_cif( p, 9012700, note = ( 'Boher et al. 1985, 295K, powder, '
                                        'compared' ) )
    fetch.cod_cif( p, 9012697, note = ( 'Boher et al. 1985, 300K, neutron, '
                                        'in Cmma, displacements compared' ) )
    fetch.cod_cif( p, 2310434, note = ( 'Leciejewicz 1961, cited by the old '
                                        'file' ) )
    fetch.mp_cif( p, 19921, note = 'DFT' )
    fetch.phonondb( p, 19921, 'f4723f6f-8050-49d9-909c-68196ed68b1b',
                    note = 'VDOS curves and uij' )
    fetch.janaf( p, 'O-005', note = 'red PbO (litharge)' )
    p.write()

if __name__ == '__main__':
    main()
