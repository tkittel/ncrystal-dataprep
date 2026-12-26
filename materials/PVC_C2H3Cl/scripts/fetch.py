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


# Fetches the input files: the data file as it was, and the heat capacity
# recommended by Gaur, Wunderlich and Wunderlich (1983), transcribed as
# printed.

from ncdataprep import fetch

# U. Gaur, B. B. Wunderlich and B. Wunderlich, J. Phys. Chem. Ref. Data 12
# (1983) 29, Table 31 (p. 52).
gaur = """\
# Gaur, Wunderlich and Wunderlich, J. Phys. Chem. Ref. Data 12 (1983) 29,
# Table 31 (p. 52): recommended heat capacity of amorphous poly(vinyl
# chloride) per mol of C2H3Cl units, all rows (0 to 380K), without the
# columns of enthalpy and entropy. Phase: glass up to the row 354.0(Tg),
# liquid from the second row at 354.0K. The row at 310.0K is printed with a
# line through it, its values are consistent with the rows around it.
# Glassy values from 340 to 354K are extrapolated (p. 52).
# Columns: T (K), Cp (J/(K mol)), phase.
T,Cp,phase
0.0,0.0,glass
5.0,0.3820,glass
6.0,0.5969,glass
7.0,0.8528,glass
8.0,1.144,glass
9.0,1.466,glass
10.0,1.812,glass
12.0,2.564,glass
14.0,3.370,glass
16.0,4.208,glass
18.0,5.059,glass
20.0,5.913,glass
25.0,7.999,glass
30.0,9.950,glass
40.0,13.38,glass
50.0,16.28,glass
60.0,18.77,glass
70.0,20.99,glass
80.0,23.05,glass
90.0,24.98,glass
100.0,26.82,glass
110.0,28.59,glass
120.0,30.29,glass
130.0,31.94,glass
140.0,33.56,glass
150.0,35.15,glass
160.0,36.73,glass
170.0,38.31,glass
180.0,39.88,glass
190.0,41.45,glass
200.0,43.03,glass
210.0,44.61,glass
220.0,46.21,glass
230.0,47.79,glass
240.0,49.37,glass
250.0,50.99,glass
260.0,52.63,glass
270.0,54.29,glass
273.15,54.81,glass
280.0,55.95,glass
290.0,57.64,glass
298.15,59.03,glass
300.0,59.35,glass
310.0,61.11,glass
320.0,62.94,glass
330.0,64.88,glass
340.0,66.96,glass
350.0,68.85,glass
354.0,69.62,glass
354.0,88.99,liquid
360.0,91.08,liquid
370.0,94.56,liquid
380.0,98.05,liquid
"""

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'PVC_C2H3Cl.ncmat' )
    doi = '10.1063/1.555677'
    p.add( 'gaur1983_table31.csv', origin = ( 'U. Gaur, B. B. Wunderlich and'
                                              ' B. Wunderlich, J. Phys. Chem.'
                                              ' Ref. Data 12 (1983) 29' ),
           url = f'https://doi.org/{doi}', doi = doi,
           terms = 'publication-values',
           note = 'values transcribed from the table' ).write_text( gaur )
    p.write()

if __name__ == '__main__':
    main()
