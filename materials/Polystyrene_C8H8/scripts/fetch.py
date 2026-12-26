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


# Fetches the input files: the data file as it was, the total cross
# sections of polystyrene plates measured at RPI (Fritz et al. 2023) from
# EXFOR, and the heat capacity recommended by Gaur and Wunderlich (1982),
# transcribed as printed.

from ncdataprep import fetch

# U. Gaur and B. Wunderlich, J. Phys. Chem. Ref. Data 11 (1982) 313, Table 3
# (pp. 322 and 323).
gaur = """\
# Gaur and Wunderlich, J. Phys. Chem. Ref. Data 11 (1982) 313, Table 3 (pp.
# 322 and 323): recommended heat capacity of amorphous polystyrene per mol
# of C8H8 units, the rows of the glass, from 0 to 373.0K (Tg). The rows of
# the liquid above Tg (373.0 to 600K) are not transcribed, nor the columns
# of enthalpy and entropy. The values are smoothed (p. 321): from 0.1 to
# 5K by their equation 3, from 10 to 220K by equation 4, and from 230K to Tg
# by equation 5 (whence the change of slope between 220 and 230K).
# Columns: T (K), Cp (J/(K mol)).
T,Cp
0.0,0.0
0.1,0.0000633
0.2,0.000132
0.3,0.000269
0.4,0.000496
0.5,0.000838
0.6,0.00133
0.7,0.00200
0.8,0.00288
0.9,0.00401
1.0,0.00543
1.2,0.00929
1.4,0.01480
1.6,0.02231
1.8,0.03217
2.0,0.04477
3.0,0.1622
4.0,0.4058
5.0,0.8215
10.0,3.33
15.0,7.03
20.0,10.77
25.0,14.26
30.0,17.47
40.0,23.13
50.0,28.01
60.0,32.37
70.0,36.38
80.0,40.17
90.0,43.81
100.0,47.37
110.0,50.88
120.0,54.38
130.0,57.89
140.0,61.43
150.0,65.01
160.0,68.65
170.0,72.36
180.0,76.14
190.0,80.01
200.0,83.97
210.0,88.03
220.0,92.19
230.0,96.01
240.0,100.2
250.0,104.4
260.0,108.9
270.0,113.4
273.15,114.8
280.0,118.0
290.0,122.6
298.15,126.5
300.0,127.4
310.0,132.2
320.0,137.0
330.0,141.9
340.0,146.8
350.0,151.8
360.0,156.8
370.0,161.8
373.0,163.4
"""

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Polystyrene_C8H8.ncmat' )
    fetch.exfor( p, [ '14813006', '14813007', '14813008', '14813009' ] )
    doi = '10.1063/1.555663'
    p.add( 'gaur1982_table3.csv', origin = ( 'U. Gaur and B. Wunderlich, J.'
                                             ' Phys. Chem. Ref. Data 11'
                                             ' (1982) 313' ),
           url = f'https://doi.org/{doi}', doi = doi,
           terms = 'publication-values',
           note = 'values transcribed from the table' ).write_text( gaur )
    p.write()

if __name__ == '__main__':
    main()
