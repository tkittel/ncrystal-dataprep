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
# structures compared (Fujino et al. 1981 used), the phonons of phonondb
# (uij) and of the Materials Project, the NIST-JANAF table of Mg2SiO4, and
# the heat capacities of Robie et al. 1982 from tables of the publication.

from ncdataprep import fetch

# Values transcribed from tables of publications (two independent readings
# of the page images, checked against them).

ROBIE = ( 'R. A. Robie, B. S. Hemingway and H. Takei, Am. Mineral. 67 (1982)'
          ' 470', None, 'https://www.minsocam.org/ammin/AM67/AM67_470.pdf' )

robie2 = """\
# R. A. Robie, B. S. Hemingway and H. Takei, Am. Mineral. 67 (1982) 470,
# Table 2 (p. 472): measured heat capacity of synthetic single crystals of
# forsterite (Czochralski, 46.537 g) by adiabatic calorimetry, series 1 to
# 11 as printed, in J/(g K) as in the column heads (the caption says
# molar). Formula weight 140.694 g/mol (p. 472). The calorimeter is 88% of
# the measured heat capacity at 10 K, so the lowest points scatter (7.66 K
# is printed lower than 6.23 K, 17.22 K about 15% below its neighbours).
""" + """series,T_K,cp_J_per_g_K,unsure
1,299.45,0.8451,0
1,304.80,0.8552,0
1,310.61,0.8651,0
1,316.37,0.8751,0
1,322.09,0.8839,0
1,327.77,0.8935,0
1,333.56,0.9024,0
2,335.44,0.9053,0
2,341.31,0.9134,0
2,346.97,0.9224,0
3,351.06,0.9259,0
3,355.20,0.9324,0
3,360.95,0.9407,0
3,367.13,0.9494,0
3,373.75,0.9575,0
3,380.31,0.9654,0
4,52.87,0.04915,0
4,58.53,0.06511,0
4,63.54,0.08114,0
4,68.82,0.09976,0
4,74.21,0.1203,0
4,79.63,0.1421,0
4,85.16,0.1652,0
4,90.77,0.1892,0
4,96.41,0.2137,0
4,101.99,0.2380,0
4,107.50,0.2622,0
4,112.83,0.2854,0
4,118.02,0.3080,0
4,123.10,0.3298,0
4,128.25,0.3516,0
5,133.64,0.3741,0
5,139.17,0.3967,0
5,144.73,0.4189,0
5,150.28,0.4405,0
5,155.65,0.4609,0
5,161.00,0.4808,0
5,166.55,0.5008,0
5,172.15,0.5207,0
5,177.63,0.5395,0
6,175.31,0.5315,0
6,180.79,0.5499,0
6,186.41,0.5685,0
6,192.02,0.5862,0
6,197.73,0.6039,0
6,203.46,0.6211,0
6,209.08,0.6375,0
7,207.86,0.6338,0
7,213.42,0.6495,0
7,219.11,0.6655,0
7,224.92,0.6811,0
7,230.62,0.6961,0
7,236.40,0.7107,0
7,242.25,0.7249,0
7,248.01,0.7389,0
7,253.84,0.7527,0
7,259.74,0.7662,0
7,265.56,0.7783,0
8,270.34,0.7885,0
8,276.20,0.8005,0
8,282.08,0.8124,0
8,287.71,0.8234,0
8,293.46,0.8343,0
8,299.14,0.8444,0
9,7.66,0.000018,0
9,9.14,0.000149,0
9,10.10,0.000215,0
9,11.11,0.000306,0
9,12.35,0.000401,0
9,13.82,0.000578,0
9,15.47,0.000830,0
9,17.22,0.001004,0
9,19.18,0.001698,0
9,21.46,0.002463,0
9,23.71,0.003402,0
9,25.85,0.004524,0
10,6.23,0.000037,0
10,7.56,0.000086,0
10,8.44,0.000117,0
11,26.04,0.004621,0
11,28.68,0.006425,0
11,31.43,0.008845,0
11,34.70,0.01244,0
11,38.25,0.01732,0
11,41.85,0.02330,0
11,45.88,0.03133,0
11,50.12,0.04158,0
"""

robie5 = """\
# R. A. Robie, B. S. Hemingway and H. Takei, Am. Mineral. 67 (1982) 470,
# Table 5 (p. 475): smoothed molar Cp, S, (H-H0)/T and -(G-H0)/T (J/(K mol
# Mg2SiO4)) of forsterite from 5 to 380 K.
""" + """T_K,Cp,S,H_over_T,minus_G_over_T,unsure
5,0.0032,0.0010,0.0007,0.0003,0
10,0.0284,0.0088,0.0066,0.0022,0
15,0.106,0.0327,0.0249,0.0078,0
20,0.275,0.0834,0.0637,0.0197,0
25,0.570,0.1736,0.1329,0.0407,0
30,1.059,0.3169,0.2429,0.0740,0
35,1.809,0.533,0.410,0.123,0
40,2.843,0.839,0.646,0.193,0
45,4.171,1.247,0.961,0.286,0
50,5.787,1.768,1.361,0.407,0
60,9.804,3.163,2.419,0.744,0
70,14.69,5.032,3.814,1.217,0
80,20.20,7.347,5.513,1.835,0
90,26.12,10.07,7.471,2.595,0
100,32.26,13.13,9.642,3.492,0
110,38.44,16.50,11.98,4.520,0
120,44.55,20.11,14.44,5.667,0
130,50.51,23.91,16.99,6.923,0
140,56.27,27.86,19.59,8.276,0
150,61.81,31.94,22.22,9.717,0
160,67.12,36.10,24.86,11.24,0
170,72.19,40.32,27.50,12.82,0
180,77.02,44.58,30.12,14.47,0
190,81.60,48.87,32.71,16.17,0
200,85.95,53.17,35.26,17.91,0
210,90.07,57.46,37.77,19.69,0
220,93.98,61.74,40.24,21.50,0
230,97.70,66.00,42.66,23.35,0
240,101.3,70.24,45.03,25.21,0
250,104.6,74.44,47.34,27.10,0
260,107.8,78.61,49.61,29.00,0
270,110.9,82.73,51.82,30.91,0
280,113.7,86.82,53.98,32.84,0
290,116.4,90.85,56.09,34.77,0
300,119.1,94.85,58.14,36.70,0
310,121.6,98.79,60.15,38.64,0
320,124.0,102.7,62.11,40.58,0
330,126.2,106.5,64.01,42.52,0
340,128.3,110.3,65.87,44.46,0
350,130.2,114.1,67.68,46.40,0
360,132.1,117.8,69.45,48.33,0
370,134.1,121.4,71.17,50.26,0
380,135.8,125.0,72.85,52.18,0
273.15,111.8,84.02,52.51,31.52,0
298.15,118.6,94.11,57.77,36.34,0
"""

kirfel2 = """\
# A. Kirfel, T. Lippmann, P. Blaha, K. Schwarz, D. F. Cox, K. M. Rosso and
# G. V. Gibbs, Phys. Chem. Minerals 32 (2005) 301, Table 2 (p. 304), column
# (HO, 0.7): diagonal displacements U11, U22, U33 (Aa^2, Pbnm axes, with
# the errors in the last digit printed) of synthetic forsterite by
# synchrotron X-ray diffraction on a single crystal (100.6 keV, room
# temperature not stated, no correction for thermal diffuse scattering).
# Multiplicities of the sites in Pbnm. The first row of O2 is labelled u12
# in the table, but is U11. U23 of O3 is printed -0.01044(2) in this
# column and -0.000146(2) in the MOD1 column (not used here).
site,multiplicity,U11,U11_sd,U22,U22_sd,U33,U33_sd
Mg1,4,0.00408,0.00003,0.00643,0.00003,0.00426,0.00002
Mg2,4,0.00507,0.00003,0.00425,0.00003,0.00526,0.00003
Si,4,0.00247,0.00003,0.00369,0.00004,0.00360,0.00003
O1,4,0.00278,0.00003,0.00622,0.00004,0.00530,0.00004
O2,4,0.00458,0.00004,0.00369,0.00004,0.00568,0.00004
O3,8,0.00475,0.00003,0.00599,0.00003,0.00468,0.00003
"""

TABLES = {
    'kirfel2005_table2.csv' : (
        kirfel2, 'A. Kirfel, T. Lippmann, P. Blaha, K. Schwarz, D. F. Cox, K.'
        ' M. Rosso and G. V. Gibbs, Phys. Chem. Minerals 32 (2005) 301',
        '10.1007/s00269-005-0468-5', None ),
    'robie1982_table2.csv' : ( robie2, *ROBIE ),
    'robie1982_table5.csv' : ( robie5, *ROBIE ) }

def tables( p ):
    for fn, ( text, origin, doi, url ) in TABLES.items():
        p.add( fn, origin = origin, url = url or f'https://doi.org/{doi}',
               **( { 'doi' : doi } if doi else {} ),
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Mg2SiO4_sg62_MagnesiumSilicate.ncmat' )
    fetch.cod_cif( p, 9016385, note = ( 'Fujino et al. 1981, single crystal,'
                                        ' structure used (setting Pbnm)' ) )
    fetch.cod_cif( p, 9015658, note = ( 'Yamazaki and Toraya 1999, powder, '
                                        'cited by the old file' ) )
    fetch.cod_cif( p, 9013093, note = ( 'Takeuchi et al. 1984, single '
                                        'crystal at 298K, compared only' ) )
    fetch.cod_cif( p, 9007377, note = ( 'Kirfel et al. 2005, single crystal,'
                                        ' compared only' ) )
    fetch.mp_cif( p, 2895, note = 'DFT' )
    fetch.phonondb( p, 2895, '0995462c-07bb-441d-8ce3-833074139ad0',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 2895, note = 'total phonon DOS' )
    fetch.janaf( p, 'Mg-028', note = 'Mg2SiO4 (forsterite)' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
