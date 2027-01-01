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


# Fetches the input files: CIF files of the structures compared (COD and
# Materials Project), the heat capacity of NIST-JANAF and the total cross
# sections of EXFOR. The force constants of Svensson et al. 1979 (as
# tabulated in Landolt-Boernstein) and the elastic constants of McSkimin
# 1955 are transcriptions, and the dispersion of Wakabayashi et al. 1982
# points digitised once from a figure, kept in input/ with their own
# provenance entries (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    keep = ( 'mcskimin1955_elastic.csv', 'svensson1979_table3.csv',
             'wakabayashi1982_fig4.csv' )
    for k in keep:
        if k in p.old:
            p.entries[k] = p.old[k]
    fetch.cod_cif( p, 9010967, note = ( 'Taylor and Floyd 1950, hcp, '
                                        'structure of the file' ) )
    fetch.cod_cif( p, 9008492, note = 'Wyckoff 1963 (AMCSD), compared' )
    fetch.cod_cif( p, 9012950, note = ( 'Owen and Madoc Jones 1954, fine '
                                        'grained sample, compared' ) )
    fetch.cod_cif( p, 9011615, note = 'Marick 1936, compared' )
    fetch.cod_cif( p, 9010968, note = ( 'Taylor and Floyd 1950, fcc, cell '
                                        'of the fcc phonon calculations' ) )
    fetch.mp_cif( p, 54, note = 'DFT (ferromagnetic), compared' )
    fetch.janaf( p, 'Co-002', note = ( 'Cp and S of crystalline Co (hcp to '
                                       '700K)' ) )
    fetch.exfor( p, [ '30468005', '11745003', '20823004', '20607004',
                      '22451022', '11751031', '20823006' ] )
    p.write()

if __name__ == '__main__':
    main()
