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
# structures compared (Howard et al. 1988 used), the phonons of phonondb
# (uij) and of the Materials Project, the NIST-JANAF table of ZrO2, and the
# heat capacity of Tojo et al. 1999 transcribed from its tables.

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

TOJO = ( '10.1006/jcht.1998.0481', (
    'T. Tojo, T. Atake, T. Mori and H. Yamamura, J. Chem. Thermodyn. 31'
    ' (1999) 831' ) )
TABLES = {
    'tojo1999_table1.csv' : ( *TOJO, '''\
# Tojo, Atake, Mori and Yamamura, J. Chem. Thermodyn. 31 (1999) 831, Table 1
# (pp. 834-835): molar heat capacity Cp (J/(K mol ZrO2)) of pure monoclinic
# ZrO2 (series 1), adiabatic calorimetry, temperatures on ITS-90. Powder from
# ZrOCl2.8H2O (Tosoh), calcined at 1770 K, 38.318 g (0.31097 mol), mass
# fractions SiO2 5e-5, Fe2O3 5e-5, Na2O 7e-5, Al2O3 below 1e-5 (pp. 832-833).
# Standard deviation within 0.3% at 50 K and 0.1% above 100 K (p. 833). The
# caption gives M = 123.233 g/mol, Table 3 123.223 (the sample mass over the
# amount gives 123.22).
T_K,Cp_J_per_K_mol
14.286,0.10036
15.273,0.12159
16.350,0.14769
17.525,0.18027
18.806,0.22268
20.187,0.28075
21.606,0.35401
22.974,0.43761
24.328,0.53434
25.585,0.63593
26.884,0.75458
28.397,0.90918
29.927,1.0830
31.466,1.2764
33.038,1.4913
34.660,1.7321
36.341,2.0004
38.001,2.2831
39.664,2.5843
41.411,2.9162
43.190,3.2729
44.945,3.6389
46.766,4.0329
48.666,4.4589
50.568,4.9008
52.453,5.3492
54.387,5.8229
56.339,6.3105
58.263,6.8008
60.152,7.2927
62.032,7.7876
63.926,8.2940
65.750,8.7883
67.589,9.2908
69.464,9.8088
71.282,10.315
73.068,10.817
74.912,11.339
76.797,11.875
78.656,12.408
80.535,12.946
82.455,13.499
84.397,14.059
86.378,14.632
88.380,15.215
90.347,15.783
92.263,16.337
94.131,16.878
96.023,17.429
97.962,17.987
99.877,18.540
101.82,19.107
103.78,19.666
105.82,20.249
107.94,20.859
110.04,21.462
112.12,22.045
114.21,22.628
116.29,23.210
118.37,23.789
120.52,24.380
122.68,24.972
124.80,25.573
126.89,26.115
128.95,26.668
130.97,27.209
132.97,27.728
134.94,28.244
136.88,28.755
138.80,29.251
140.72,29.747
142.64,30.225
144.64,30.728
146.71,31.244
148.76,31.748
150.79,32.235
152.79,32.726
154.77,33.202
156.73,33.658
158.67,34.123
160.59,34.561
162.49,35.010
164.38,35.434
166.25,35.846
168.10,36.261
169.93,36.665
171.81,37.076
173.76,37.497
175.75,37.923
177.72,38.340
179.71,38.736
181.71,39.162
183.71,39.571
185.73,39.968
187.74,40.365
189.73,40.753
191.70,41.144
193.69,41.523
195.69,41.910
197.71,42.282
199.74,42.647
201.76,43.045
203.80,43.408
205.85,43.760
207.88,44.116
209.97,44.487
212.10,44.853
214.23,45.201
216.33,45.555
218.43,45.944
220.51,46.242
222.58,46.575
224.64,46.902
226.69,47.209
228.73,47.526
230.75,47.837
232.77,48.148
234.77,48.441
236.77,48.733
238.76,49.028
240.73,49.298
242.70,49.574
244.66,49.853
246.61,50.125
248.61,50.398
250.66,50.679
252.74,50.945
254.87,51.221
257.02,51.504
259.20,51.783
261.41,52.061
263.61,52.337
265.79,52.603
267.97,52.864
270.14,53.123
272.30,53.374
274.48,53.610
276.70,53.862
278.90,54.108
281.10,54.362
283.28,54.598
285.46,54.832
287.63,55.081
289.83,55.314
292.05,55.539
294.27,55.753
296.48,55.970
298.68,56.188
300.88,56.416
''' ),
    'tojo1999_table3.csv' : ( *TOJO, '''\
# Tojo, Atake, Mori and Yamamura, J. Chem. Thermodyn. 31 (1999) 831, Table 3
# (p. 838): thermodynamic functions of pure monoclinic ZrO2 per mol of ZrO2,
# smoothed from the measurements of Table 1, below 13 K from a graphical
# extrapolation to 0 K: Cp, H(T) - H(0), S(T) - S(0) and Phi = S - H/T.
T_K,Cp_J_per_K_mol,H_J_per_mol,S_J_per_K_mol,Phi_J_per_K_mol
15,0.115,0.448,0.0403,0.0104
20,0.272,1.369,0.0922,0.0238
30,1.092,7.559,0.3322,0.08021
40,2.647,25.69,0.8431,0.2008
50,4.767,62.34,1.653,0.4054
60,7.251,122.2,2.737,0.7002
70,9.959,208.1,4.056,1.083
80,12.79,321.8,5.570,1.547
90,15.68,464.2,7.243,2.086
100,18.58,635.5,9.046,2.691
110,21.44,835.7,10.95,3.355
120,24.23,1064,12.94,4.070
130,26.95,1320,14.98,4.830
140,29.56,1603,17.08,5.630
150,32.05,1911,19.20,6.464
160,34.43,2243,21.35,7.327
170,36.68,2599,23.50,8.215
180,38.81,2977,25.66,9.125
190,40.82,3375,27.81,10.05
200,42.71,3792,29.96,11.00
210,44.49,4229,32.08,11.95
220,46.16,4682,34.19,12.91
230,47.73,5151,36.28,13.88
240,49.20,5636,38.34,14.86
250,50.58,6135,40.38,15.84
260,51.88,6647,42.39,16.82
270,53.10,7172,44.37,17.80
280,54.24,7709,46.32,18.79
290,55.32,8257,48.24,19.77
298.15,56.14,8711,49.79,20.57
300,56.33,8815,50.13,20.75
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZrO2_sg14_Zirconia.ncmat' )
    fetch.cod_cif( p, 9016714, note = ( 'Howard et al. 1988, neutron powder,'
                                        ' structure used' ) )
    fetch.cod_cif( p, 1528984, note = ( 'cited by the old file (same '
                                        'positions, another cell)' ) )
    fetch.cod_cif( p, 9007485, note = ( 'Smith and Newkirk 1965, single '
                                        'crystal, compared only' ) )
    fetch.cod_cif( p, 2300296, note = ( 'Suzuki-Muresan et al. 2010, '
                                        'powder at 298K, compared only' ) )
    fetch.mp_cif( p, 2858, note = 'DFT' )
    fetch.phonondb( p, 2858, '3e0ffbae-6aa5-4053-964b-f33279abc6db',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 2858, note = 'total phonon DOS' )
    fetch.janaf( p, 'O-052', note = 'ZrO2, monoclinic to 1478K' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
