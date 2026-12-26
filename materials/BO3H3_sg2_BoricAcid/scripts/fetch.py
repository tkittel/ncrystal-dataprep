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
# structures compared (with the displacements measured at several
# temperatures), and the calorimetry of Johnston and Kerr (1950),
# transcribed as printed.

from ncdataprep import fetch

# CIF files of the supporting information of Z. Wu et al., Angew. Chem. Int.
# Ed. 61 (2022) e202200599 (open access, CC BY 4.0), from the open access
# collection of PubMed Central (PMC9305524).
_pmc = 'https://pmc-oa-opendata.s3.amazonaws.com/PMC9305524.1/'
_wu = ( ( 'wu2022_100K.cif', 'ANIE-61-0-s001.cif', 'X-ray, 100K' ),
        ( 'wu2022_296K.cif', 'ANIE-61-0-s005.cif', 'X-ray, 296K' ) )

# H. L. Johnston and E. C. Kerr, J. Am. Chem. Soc. 72 (1950) 4733, p. 4736.
johnston1 = """\
# Johnston and Kerr, J. Am. Chem. Soc. 72 (1950) 4733, Table I (p. 4736):
# molar heat capacity of boric acid (H3BO3, 0.7992 mol, recrystallised and
# dried), in the order printed (left column, then right). Temperatures
# assigned to 0.02 to 0.05K, intervals to 0.002 to 0.005K. 1 cal = 4.1833
# international joules (p. 4735).
# Columns: mean T (K), Delta T (K), Cp (cal/(mol deg)).
T,dT,Cp
16.72,2.666,0.449
18.53,1.898,0.666
20.00,1.944,0.793
21.82,2.285,1.014
24.02,1.831,1.256
25.84,3.463,1.587
27.71,3.488,1.686
30.49,3.787,2.029
31.14,3.404,2.095
33.54,3.445,2.387
34.32,3.073,2.505
36.74,4.080,2.812
37.17,2.657,2.850
39.79,2.713,3.183
40.98,4.912,3.270
43.44,4.640,3.595
48.46,5.441,4.231
50.54,3.982,4.464
54.27,3.412,4.933
57.49,3.040,5.269
60.41,2.754,5.633
62.47,5.314,5.829
67.45,4.624,6.236
72.81,6.040,6.719
78.50,5.284,7.160
83.54,4.758,7.529
88.10,4.377,7.897
93.85,6.989,8.223
99.23,6.413,8.508
106.84,8.885,8.984
116.42,10.396,9.596
126.18,9.277,10.10
136.59,11.905,10.67
146.02,7.254,11.19
152.97,9.496,11.59
166.68,8.979,12.35
176.46,10.761,12.85
186.36,12.251,13.34
196.18,11.568,13.87
198.02,11.237,13.92
208.71,10.414,14.49
217.01,9.834,15.42
219.64,11.871,15.11
232.39,13.234,15.79
245.33,12.245,16.47
256.65,11.604,17.26
267.68,10.099,17.77
277.62,9.504,18.37
284.84,9.134,18.72
291.66,8.795,19.10
301.34,4.090,19.61
"""

johnston2 = """\
# Johnston and Kerr, J. Am. Chem. Soc. 72 (1950) 4733, Table II (p. 4736):
# thermodynamic functions of boric acid (H3BO3) from the heat capacities
# of Table I (graphical integration, Debye T^3 below 17K with theta 167.8K,
# 0.18 cal/(mol deg) of the entropy at 298.16K extrapolated below 17K, an
# uncertainty of 0.1 cal/(mol deg) there). Without a possible frozen-in
# disorder entropy of 0.69 cal/(mol deg) (p. 4736). Only T, Cp and S.
# 1 cal = 4.1833 international joules.
# Columns: T (K), Cp (cal/(mol deg)), S (cal/(mol deg)).
T,Cp,S
17,0.480,0.176
25,1.370,0.517
50,4.418,2.400
75,6.888,4.702
100,8.585,6.927
125,10.025,9.002
150,11.42,10.95
175,12.80,12.82
200,14.04,14.61
225,15.36,16.34
250,16.76,18.03
275,18.16,19.69
298.16,19.44,21.21
300,19.54,21.33
"""

def tables( p ):
    # The tables above, with their provenance.
    doi = '10.1021/ja01166a107'
    for fn, text in ( ( 'johnston1950_table1.csv', johnston1 ),
                      ( 'johnston1950_table2.csv', johnston2 ) ):
        p.add( fn, origin = ( 'H. L. Johnston and E. C. Kerr, J. Am. Chem.'
                              ' Soc. 72 (1950) 4733' ),
               url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'BO3H3_sg2_BoricAcid.ncmat' )
    fetch.cod_cif( p, 9007675, note = 'Gajhede et al. 1986, X-ray, 105K' )
    fetch.cod_cif( p, 7134159, note = 'X-ray, 167K' )
    fetch.cod_cif( p, 9014010, note = 'Zachariasen 1934' )
    fetch.mp_cif( p, 23791, note = 'DFT' )
    for fn, src, note in _wu:
        p.add( fn, origin = ( 'Supporting information of Z. Wu et al.,'
                              ' Angew. Chem. Int. Ed. 61 (2022) e202200599' ),
               url = _pmc + src, doi = '10.1002/anie.202200599',
               terms = 'CC-BY-4.0',
               licence_stated_at = 'https://doi.org/10.1002/anie.202200599',
               note = note ).write_bytes( fetch.download( _pmc + src ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
