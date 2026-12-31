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



# Fetches the input files: the data file as it was, CIF files of the structures
# compared, the heat capacity from the NIST-JANAF tables and the total cross
# sections from EXFOR shown on the validation page. phonondb has no elemental
# metals and the Materials Project no phonons of Ni. Also writes the values of
# a table of a publication (the heat capacity from 1 to 300K of Corruccini and
# Gniewek 1960). The note materialsproject.md was written by a search across
# materials and is kept with its entry.

from ncdataprep import fetch

TABLES = {
    'corruccini1960_nickel.csv' : (
        'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)',
        '10.6028/NBS.MONO.21', '''\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 11), columns Nickel: smoothed specific heat Cp (J/(g K)) and
# enthalpy H-H0 (J/g) from 1 to 300K, from Busey and Giauque 1952, Keesom
# and Clark 1935 and Rayne and Kemp 1956. Stated accuracy at best about 1%
# up to 20K and 0.2% above 40K. Table 3 (printed p. 6) gives Cp = gamma T +
# alpha T^3 below 4K, with gamma = 7.0 mJ/(K^2 g-atom) and the Debye
# temperature at 0K 440K.
T (K),Cp (J/(g K)),H-H0 (J/g)
1,.000120,.000060
2,.000242,.000241
3,.000369,.000546
4,.000503,.00098
6,.00082,.00228
8,.00119,.00428
10,.00162,.0071
15,.0031,.0185
20,.0058,.041
25,.0101,.079
30,.0167,.145
40,.0381,.413
50,.0682,.937
60,.103,1.79
70,.139,3.00
80,.173,4.56
90,.204,6.45
100,.232,8.63
120,.278,13.76
140,.314,19.70
160,.342,26.28
180,.365,33.35
200,.383,40.82
220,.397,48.6
240,.410,56.7
260,.422,65.0
280,.433,73.6
300,.445,82.4
''' ) }

def tables( p ):
    # Numbers of publications, transcribed as printed (see the headers).
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

exfor = [ '11762002', '11355002', '21070002', '11468003', '11732004',
          '21282003', '10501015', '41323003', '30776005' ]

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Ni_sg225.ncmat' )
    fetch.cod_cif( p, 9008476, note = 'Wyckoff 1963 (AMCSD 0011153), used' )
    fetch.cod_cif( p, 9012427, note = 'Jette and Foote 1935, 25C, in kX' )
    fetch.cod_cif( p, 9013024, note = 'Suh et al. 1988, 293K' )
    fetch.mp_cif( p, 23, note = 'DFT' )
    fetch.janaf( p, 'Ni-001', note = 'Cp of crystalline Ni' )
    fetch.exfor( p, exfor )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
