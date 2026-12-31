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


# Fetches the input files: the data file as it was, the CIF files of the
# structure (COD), of a compatible measurement at 298K and of the Materials
# Project entry, the heat capacity from the NIST-JANAF tables, and a table
# of a publication (transcribed as printed, in a CSV file). EXFOR has no
# total cross sections of Sr below 1 eV (see README.md). The note
# materialsproject.md was written by a search across materials and is kept
# with its entry.

from ncdataprep import fetch

TABLES = {
    'alcock1993_table5-8.csv' : ( '10.1063/1.555935', (
        'C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. '
        'Ref. Data 22 (1993) 1' ), '''\
# Alcock, Chase and Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1, Table 5-8
# (p. 62): adopted thermodynamic functions of fcc (alpha) Sr below
# 298.15K, from their Eqs. 5-1 to 5-5 (p. 56, and Sec. 5.7): fits to
# Roberts 1957 below 5K (gamma 3.64(18) mJ/(K^2 mol), Debye temperature
# 147.0(12)K) and from 5 to 20K, a joining equation from 20 to 30K, and
# fits to Boerio and Westrum 1978 from 30K. A second Cp value printed in
# parentheses at 5, 20, 30, 100 and 298.15K (that of the equation of the
# next interval, where the fits join) is in its own column. Columns: T (K),
# Cp, Cp in parentheses (J/(K mol)), H-H0 (J/mol), S (J/(K mol)).
T,Cp,Cp_bracket,H_minus_H0,S
5,0.0947,0.1106,0.1411,0.0437
10,0.7648,,1.8631,0.2569
15,2.3662,,9.3317,0.8408
20,4.8141,4.785,26.934,1.8368
25,8.024,,58.724,3.2420
30,11.173,11.237,107.024,4.9945
35,13.600,,169.371,6.9120
40,15.460,,242.191,8.8540
45,16.966,,323.382,10.7648
50,18.206,,411.411,12.6186
60,20.086,,603.451,16.1147
70,21.388,,811.220,19.3149
80,22.299,,1029.914,22.2338
90,22.969,,1256.393,24.9006
100,23.533,23.596,1488.935,27.3502
120,24.250,,1967.629,31.7121
140,24.773,,2458.057,35.4911
160,25.188,,2957.826,38.8272
180,25.515,,3464.979,41.8136
200,25.777,,3977.989,44.5159
220,25.995,,4495.768,46.9832
240,26.192,,5017.659,49.2536
260,26.388,,5543.442,51.3577
280,26.606,,6073.329,53.3211
298.15,26.841,26.815,6558.289,54.9992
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
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Sr_sg225.ncmat' )
    fetch.cod_cif( p, 9008484, note = ( 'Wyckoff 1963 (AMCSD 0011161), '
                                        'structure of the file' ) )
    fetch.cod_cif( p, 9012726, note = 'Hirst, King and Kanda 1956, 298K' )
    fetch.mp_cif( p, 76, note = 'DFT' )
    fetch.janaf( p, 'Sr-002', note = 'Cp of crystalline (alpha) Sr' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
