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
# structures compared, a pseudopotential for own DFT, the heat capacity from
# the NIST-JANAF tables, and measured cross sections from EXFOR, and writes
# the values of the heat capacity table of NBS Monograph 21.

from ncdataprep import fetch

MONO21 = ( '10.6028/NBS.MONO.21', (
    'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)' ) )

TABLES = {
    'corruccini1960_zinc.csv' : ( *MONO21, '''\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 14), columns Zinc: smoothed specific heat Cp (J/(g K)) and
# enthalpy H-H0 (J/g) from 1 to 300K, from Bronson and Wilson 1936, Clusius
# and Harteck 1928, Silvidi and Daunt 1950 and Smith 1955. Stated accuracy
# at best about 1% up to 20K and 0.2% above 40K. The rows from 1 to 6K
# have two figures. Table 3 (p. 6) gives gamma = 0.63 mJ/(K^2 g-atom) and
# the Debye temperature at 0K as 300K (up to 4K).
T (K),Cp (J/(g K)),H-H0 (J/g)
1,.000011,.000005
2,.000028,.000023
3,.000058,.000065
4,.00011,.00014
6,.00029,.00053
8,.00096,.0016
10,.0025,.0050
15,.011,.034
20,.026,.125
25,.049,.31
30,.076,.62
40,.125,1.62
50,.171,3.11
60,.208,5.01
70,.236,7.23
80,.258,9.70
90,.277,12.38
100,.293,15.24
120,.319,21.38
140,.337,27.96
160,.350,34.85
180,.360,41.95
200,.367,49.22
220,.373,56.62
240,.378,64.12
260,.382,71.71
280,.386,79.39
300,.390,87.15
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Zn_sg194.ncmat' )
    fetch.cod_cif( p, 9008522, note = 'Wyckoff 1963, AMCSD entry 0011200' )
    for c in ( 9011599, 9012435 ):
        fetch.cod_cif( p, c )
    fetch.mp_cif( p, 79 )
    fetch.sg15( p, 'Zn' )
    fetch.janaf( p, 'Zn-001', note = 'Cp of crystalline Zn' )
    fetch.exfor( p, [ '11732005', '30547002', '30217002', '30528005' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
