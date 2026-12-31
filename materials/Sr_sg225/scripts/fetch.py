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
    'alcock1993_table5-12.csv' : ( '10.1063/1.555935', (
        'C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. '
        'Ref. Data 22 (1993) 1' ), '''\
# Alcock, Chase and Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1, Table
# 5-12 (p. 63): heat capacities of Sr measured by J. Boerio and E. F.
# Westrum Jr., J. Chem. Thermodyn. 10 (1978) 1, doi
# 10.1016/0021-9614(78)90142-8 (adiabatic calorimetry, sublimed Sr, 10 to
# 24 ppm H, 423 ppm Ca, 615 ppm Ba, accuracy stated as 5% at 10K, 0.1% at
# 25K and 0.06% from 25 to 350K, p. 55), as quoted there (the original was
# not read). excluded = 1 for the values marked with an asterisk ("The
# values excluded from fitting to equations"). As printed, with these
# misprints: Series I, 58.55K, Cp 18.836 (19.836 lies on the smoothed
# curve of Table 5-13, 18.836 is 5% below), Series V, 128.10K (138.10 fits
# the spacing of the series and puts Cp on the smoothed curve). The text
# (p. 55) gives 83 points, the table 82 (Series III jumps from 232.49 to
# 253.01K). The first value of Series IV (6.28K) is hard to read on the
# scan. Columns: series, T (K), Cp (J/(K mol)), excluded.
series,T,Cp,excluded
I,50.09,18.677,1
I,53.20,18.895,0
I,58.55,18.836,0
I,64.55,20.761,0
I,71.77,21.686,1
I,79.55,22.246,0
I,88.47,22.945,0
I,99.16,23.460,0
I,110.68,23.916,0
II,112.25,23.991,0
II,122.73,24.376,0
II,132.88,24.644,0
II,143.18,24.916,0
II,153.68,25.117,0
II,164.00,25.271,0
II,174.35,25.439,0
II,184.77,25.547,0
III,182.13,25.799,1
III,192.14,25.652,0
III,202.36,25.740,0
III,212.48,25.853,0
III,222.52,26.041,0
III,232.49,26.137,0
III,253.01,26.393,0
III,263.58,26.522,0
III,274.09,26.627,0
III,284.68,26.719,0
III,295.33,26.865,1
III,305.75,26.845,0
III,316.13,26.882,0
III,326.58,27.096,1
III,337.03,27.217,1
III,346.42,27.188,1
IV,6.28,0.280,0
IV,6.82,0.347,0
IV,7.65,0.460,0
IV,8.61,0.619,0
IV,9.67,0.849,0
IV,10.81,1.222,0
IV,12.06,1.602,0
IV,13.38,2.113,0
IV,14.79,2.820,0
IV,16.38,3.586,0
IV,18.07,4.548,0
IV,19.92,5.636,0
IV,22.01,6.845,0
IV,24.32,8.226,0
IV,26.85,9.619,0
IV,29.60,11.046,0
IV,32.66,12.539,0
IV,35.96,13.954,0
IV,39.52,15.297,0
IV,43.64,16.598,0
IV,48.31,17.845,0
IV,52.47,18.753,0
IV,57.20,19.610,0
IV,63.61,20.610,0
IV,70.74,21.397,0
V,106.90,23.761,0
V,117.40,24.142,0
V,127.77,24.493,0
V,128.10,24.761,0
V,148.33,24.999,0
V,158.50,25.171,0
V,168.67,25.380,0
V,178.86,25.460,0
V,189.12,25.564,0
V,199.43,25.648,0
V,209.61,25.778,0
V,219.84,25.966,0
V,230.12,26.016,0
V,240.43,26.213,0
V,250.76,26.309,0
V,261.02,26.435,0
V,271.22,26.585,0
V,281.52,26.694,0
V,291.91,26.761,0
V,302.28,26.794,0
V,312.61,26.878,0
V,322.91,26.916,0
V,333.19,26.974,0
V,343.42,27.054,0
''' ),
    'alcock1993_table5-13.csv' : ( '10.1063/1.555935', (
        'C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. '
        'Ref. Data 22 (1993) 1' ), '''\
# Alcock, Chase and Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1, Table
# 5-13 (p. 63): smoothed heat capacities of Sr of J. Boerio and E. F.
# Westrum Jr., J. Chem. Thermodyn. 10 (1978) 1, doi
# 10.1016/0021-9614(78)90142-8, from their fit to the measured values of
# Table 5-12, as quoted there (the original was not read). Lowest measured
# point 6.28K. Columns: T (K), Cp (J/(K mol)).
T,Cp
5,0.172
10,0.954
15,2.895
20,5.669
25,8.615
30,11.276
35,13.535
40,15.422
45,16.970
50,18.234
60,20.100
70,21.359
80,22.259
90,22.941
100,23.481
110,23.916
120,24.275
130,24.573
140,24.815
150,25.025
160,25.200
170,25.355
180,25.493
190,25.610
200,25.719
210,25.828
220,25.937
230,26.058
240,26.192
250,26.330
260,26.468
270,26.585
273.15,26.619
280,26.681
290,26.748
298.15,26.786
300,26.794
310,26.845
320,26.907
330,26.978
340,27.024
350,27.033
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
