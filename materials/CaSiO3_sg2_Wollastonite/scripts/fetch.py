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
# structures compared (wollastonite-1A, and wollastonite-2M for its
# displacements), the force constants of the Materials Project for mp-4429
# (VDOS and uij used), and the phonons of phonondb for wollastonite-2M
# (mp-5733, second opinion), and values from tables of publications: heat
# capacities, the isotropic displacements of wollastonite-1A (Ohashi and
# Finger 1978) and its principal rms displacements (Ohashi 1984).
# NIST-JANAF has no table of CaSiO3, and EXFOR no measurements of it (see
# README.md).

from ncdataprep import fetch

# Values transcribed from tables of publications (independent
# transcriptions from the page images, checked against them).

KRUPKA = ( 'K. M. Krupka, R. A. Robie, B. S. Hemingway, D. M. Kerrick and J.'
           ' Ito, Am. Mineral. 70 (1985) 249', None,
           'https://www.minsocam.org/ammin/AM70/AM70_249.pdf' )

krupka7 = """\
# K. M. Krupka, R. A. Robie, B. S. Hemingway, D. M. Kerrick and J. Ito, Am.
# Mineral. 70 (1985) 249, Table 7 (p. 254): measured specific heat Cp
# (J/(g K)) of natural wollastonite from Willsboro, New York (sample mass
# 29.231 g), series 3 to 12 as printed (series 1 and 2 not printed), not
# corrected for the impurities (the smoothed values of Table 13 are). Molar
# mass of CaSiO3 116.164 g/mol (Table 13). The low temperature points of
# series 12 scatter as printed (9.64 and 10.99 K).
""" + """series,T_K,cp_J_per_g_K,unsure
3,298.81,0.7423,0
3,303.86,0.7494,0
3,309.81,0.7572,0
3,315.72,0.7648,0
3,321.68,0.7720,0
3,327.69,0.7795,0
3,333.66,0.7866,0
4,339.66,0.7934,0
4,345.79,0.8002,0
4,351.88,0.8070,0
4,357.93,0.8140,0
4,363.95,0.8197,0
4,369.94,0.8255,0
4,375.90,0.8317,0
4,381.83,0.8370,0
4,386.16,0.8413,0
5,52.83,0.09422,0
5,57.01,0.1102,0
5,61.49,0.1274,0
5,66.30,0.1462,0
5,71.18,0.1656,0
5,76.06,0.1852,0
5,80.95,0.2056,0
5,85.90,0.2254,0
5,90.82,0.2445,0
5,95.64,0.2626,0
5,100.51,0.2810,0
5,105.51,0.2994,0
6,110.49,0.3172,0
6,115.59,0.3353,0
6,120.93,0.3539,0
6,126.09,0.3709,0
7,130.73,0.3862,0
7,135.64,0.4018,0
7,140.56,0.4169,0
7,145.56,0.4318,0
7,150.54,0.4462,0
7,155.51,0.4602,0
7,160.48,0.4739,0
7,165.45,0.4874,0
7,170.51,0.5006,0
8,175.19,0.5123,0
8,180.15,0.5247,0
8,185.16,0.5367,0
8,190.20,0.5486,0
8,195.15,0.5598,0
8,200.14,0.5709,0
8,205.16,0.5817,0
8,210.11,0.5916,0
8,215.10,0.6018,0
9,222.57,0.6172,0
9,226.55,0.6249,0
9,231.68,0.6347,0
9,236.77,0.6445,0
9,241.74,0.6538,0
9,246.67,0.6625,0
10,251.58,0.6700,0
10,256.62,0.6791,0
10,261.63,0.6886,0
10,266.60,0.6973,0
11,271.47,0.7105,0
11,276.50,0.7115,0
11,281.54,0.7182,0
11,286.54,0.7259,0
11,291.51,0.7338,0
11,296.54,0.7397,0
11,301.62,0.7473,0
11,306.67,0.7537,0
11,311.70,0.7600,0
12,6.27,0.000074,0
12,7.47,0.000240,0
12,8.33,0.000281,0
12,9.01,0.000503,0
12,9.64,0.000481,0
12,10.27,0.000692,0
12,10.99,0.000675,0
12,11.85,0.000851,0
12,12.81,0.001104,0
12,13.88,0.001432,0
12,15.05,0.001895,0
12,16.54,0.002596,0
12,18.17,0.003712,0
12,19.78,0.005178,0
12,21.66,0.007197,0
12,23.77,0.01003,0
12,26.15,0.01389,0
12,28.78,0.01897,0
12,31.67,0.02560,0
12,34.95,0.03426,0
12,38.60,0.04486,0
12,42.66,0.05768,0
12,47.35,0.07352,0
12,52.38,0.09205,0
12,57.40,0.1112,0
"""

krupka13 = """\
# K. M. Krupka, R. A. Robie, B. S. Hemingway, D. M. Kerrick and J. Ito, Am.
# Mineral. 70 (1985) 249, Table 13 (p. 258): smoothed molar Cp, S, (H-H0)/T
# and -(G-H0)/T (J/(K mol CaSiO3)) of wollastonite, corrected for the
# impurities. Cp at 110 K is printed 37.60 (unsure = 1): the neighbouring
# rows, the entropy and Table 7 (36.85 J/(K mol) at 110.49 K) imply about
# 36.7, a misprint.
""" + """T_K,Cp,S,H_over_T,minus_G_over_T,unsure
5,0.006,0.0021,0.0016,0.0005,0
10,0.057,0.018,0.014,0.004,0
15,0.217,0.066,0.050,0.016,0
20,0.622,0.175,0.135,0.040,0
25,1.389,0.389,0.302,0.087,0
30,2.522,0.737,0.573,0.164,0
35,4.006,1.233,0.954,0.280,0
40,5.713,1.877,1.439,0.438,0
45,7.625,2.659,2.019,0.640,0
50,9.693,3.568,2.682,0.886,0
60,14.14,5.723,4.216,1.507,0
70,18.78,8.249,5.963,2.286,0
80,23.43,11.06,7.857,3.205,0
90,28.01,14.09,9.843,4.244,0
100,32.44,17.27,11.88,5.386,0
110,37.60,20.56,13.95,6.616,1
120,40.76,23.93,16.01,7.918,0
130,44.60,27.35,18.07,9.281,0
140,48.22,30.79,20.09,10.69,0
150,51.65,34.23,22.08,12.15,0
160,54.90,37.67,24.03,13.64,0
170,57.99,41.09,25.94,15.15,0
180,60.91,44.49,27.80,16.69,0
190,63.67,47.86,29.62,18.24,0
200,66.26,51.19,31.39,19.80,0
210,68.71,54.48,33.11,21.38,0
220,71.05,57.73,34.78,22.95,0
230,73.31,60.94,36.40,24.54,0
240,75.52,64.11,37.99,26.12,0
250,77.66,67.23,39.53,27.70,0
260,79.70,70.32,41.04,29.28,0
270,81.60,73.36,42.51,30.86,0
280,83.34,76.36,43.93,32.43,0
290,84.95,79.32,45.32,34.00,0
300,86.47,82.22,46.67,35.56,0
310,87.95,85.08,47.98,37.11,0
320,89.42,87.90,49.25,38.65,0
330,90.85,90.67,50.49,40.18,0
340,92.21,93.40,51.69,41.71,0
350,93.49,96.10,52.87,43.23,0
360,94.73,98.75,54.02,44.73,0
370,95.93,101.36,55.13,46.23,0
380,97.02,103.93,56.22,47.71,0
273.15,82.17,74.31,42.96,31.35,0
298.15,86.19,81.69,46.42,35.27,0
"""

ohashi5 = """\
# Y. Ohashi and L. W. Finger, Am. Mineral. 63 (1978) 274, Table 5 (pp.
# 278-279), wollastonite columns: positions in the C-1 cell of the
# publication (from the P-1 cell X, Y, Z: x = X/2 + Z/2, y = X/2 - Z/2, z =
# Y + 1/2) and isotropic B (Aa^2) of two natural triclinic wollastonites by
# X-ray diffraction on single crystals (Mo Kalpha, temperature not stated):
# Mn-WO (mn_, Broken Hill, octahedral Ca0.961Mn0.034Fe0.005) and Fe-WO
# (fe_, Scawt Hill, Ca0.949Mn0.005Fe0.036Mg0.010). Standard errors printed
# once for all samples: B 0.01 to 0.03 (Ca), 0.01 to 0.02 (Si), 0.04 to
# 0.07 Aa^2 (O). site_prev: the earlier site names printed in brackets.
""" + """site,site_prev,mn_x,mn_y,mn_z,mn_B,fe_x,fe_y,fe_z,fe_B,unsure
M1,Ca1,0.0208,0.7807,0.0772,0.58,0.0212,0.7800,0.0772,0.71,0
M2,Ca2,0.0171,0.7806,0.5709,0.58,0.0180,0.7803,0.5712,0.73,0
M3,Ca3,0.0144,0.4885,0.2504,0.54,0.0137,0.4889,0.2504,0.67,0
Si1,Si1,0.2265,0.9583,0.8877,0.42,0.2265,0.9585,0.8876,0.53,0
Si2,Si2,0.2267,0.9577,0.4537,0.44,0.2266,0.9576,0.4540,0.54,0
Si3,Si3,0.2264,0.1707,0.2236,0.42,0.2260,0.1711,0.2237,0.52,0
OA1,O3,0.1163,0.5797,0.0381,0.76,0.1164,0.5786,0.0381,1.00,0
OA2,O4,0.1169,0.5814,0.5611,0.76,0.1168,0.5807,0.5612,0.98,0
OA3,O1,0.1149,0.3141,0.7307,0.68,0.1149,0.3142,0.7305,0.81,0
OB1,O5,0.1239,0.8584,0.8745,0.81,0.1248,0.8577,0.8750,1.05,0
OB2,O6,0.1230,0.8577,0.3669,0.88,0.1239,0.8567,0.3657,1.13,0
OB3,O2,0.1152,0.2864,0.2267,0.56,0.1147,0.2874,0.2271,0.67,0
OC1,O9,0.2211,0.9963,0.6785,1.02,0.2201,0.9955,0.6780,1.29,0
OC2,O8,0.1820,0.0886,0.3704,0.70,0.1811,0.0887,0.3703,0.85,0
OC3,O7,0.1827,0.0907,0.0121,0.73,0.1823,0.0912,0.0119,0.84,0
"""

ohashi6 = ( """\
# Y. Ohashi, 'Polysynthetically-twinned structures of enstatite and
# wollastonite', Phys. Chem. Minerals 10, 217-229 (1984)
# Table 6: Equivalent isotropic temperature factors (A^2) and principal root
# mean square amplitudes (A) of thermal ellipsoids in enstatite and
# wollastonite polytypes. Printed p. 221, PDF p. 5.
# Sample: wollastonite-1T (WO1T) from Willsboro, New York; wollastonite-2M
# (WO2M) from Esashi mine, Japan (CaSiO3); clinoenstatite (CLEN) and
# orthoenstatite (OREN) MgSiO3 synthetic flux-grown (J. Ito). Single
# crystals, MoKalpha four-circle X-ray diffraction, room temperature.
# Reordered by polytype: WO1T first, then WO2M, CLEN, OREN (print has the Beq
# block then the rms block, three sites across). _esd in units of last digit.
# 'a' = footnote a: non-positive definite quadratic surface, smallest
# eigenvalue slightly negative close to zero.
# Flag: WO1T OA3 and OB3 Beq appear swapped in print: from the printed rms
# amplitudes Beq = (8 pi^2/3) sum u^2 gives OA3 0.70 and OB3 0.59, printed
# OA3 0.59(3), OB3 0.70(4). Values kept as printed.
# Only the rows of wollastonite (WO1T, WO2M) are kept here (those of
# enstatite left out). unsure = 1 marks the OA3 and OB3 rows of WO1T (flag
# above).
"""
         'polytype,site,Beq (A^2),Beq_esd,rms1 (A),rms1_esd,rms2 (A),'
         'rms2_esd,rms3 (A),rms3_esd,unsure\n'
         """WO1T,M1,0.63,1,0.067,2,0.094,2,0.103,1,0
WO1T,M2,0.66,1,0.065,2,0.094,2,0.108,1,0
WO1T,M3,0.58,1,0.064,2,0.091,2,0.097,1,0
WO1T,Si1,0.49,1,0.057,3,0.087,2,0.089,2,0
WO1T,Si2,0.49,1,0.055,3,0.088,2,0.089,2,0
WO1T,Si3,0.49,1,0.059,3,0.082,2,0.092,2,0
WO1T,OA1,0.74,4,0.085,6,0.100,5,0.106,5,0
WO1T,OA2,0.77,4,0.091,6,0.099,6,0.105,5,0
WO1T,OA3,0.59,3,0.083,6,0.094,6,0.104,5,1
WO1T,OB1,0.91,4,0.082,6,0.099,6,0.135,5,0
WO1T,OB2,0.96,4,0.085,6,0.097,6,0.140,5,0
WO1T,OB3,0.70,4,0.076,6,0.087,6,0.095,6,1
WO1T,OC1,0.98,4,0.064,7,0.117,5,0.139,5,0
WO1T,OC2,0.76,4,0.060,8,0.093,6,0.129,4,0
WO1T,OC3,0.75,4,0.064,8,0.098,6,0.121,5,0
WO2M,M1,0.61,1,0.063,4,0.085,3,0.109,2,0
WO2M,M2,0.56,2,0.053,4,0.091,2,0.102,2,0
WO2M,M3,0.60,1,0.053,4,0.085,2,0.114,2,0
WO2M,Si1,0.47,3,0.064,7,0.074,4,0.091,3,0
WO2M,Si2,0.54,3,0.068,6,0.083,4,0.095,3,0
WO2M,Si3,0.49,2,0.053,5,0.084,3,0.093,3,0
WO2M,OA1,0.63,6,a,,0.102,11,0.117,7,0
WO2M,OA2,0.75,6,0.068,2,0.087,8,0.127,10,0
WO2M,OA3,0.55,5,a,,0.087,9,0.122,9,0
WO2M,OB1,0.70,6,a,,0.097,9,0.138,9,0
WO2M,OB2,0.89,5,0.041,2,0.099,9,0.149,8,0
WO2M,OB3,0.70,5,0.047,2,0.089,8,0.128,8,0
WO2M,OC1,0.95,5,0.076,10,0.107,8,0.137,6,0
WO2M,OC2,0.86,6,0.070,12,0.113,9,0.122,8,0
WO2M,OC3,0.72,6,0.053,16,0.100,9,0.121,8,0
""" )

TABLES = {
    'krupka1985_table7.csv' : ( krupka7, *KRUPKA ),
    'krupka1985_table13.csv' : ( krupka13, *KRUPKA ),
    'ohashi1978_table5.csv' : (
        ohashi5, 'Y. Ohashi and L. W. Finger, Am. Mineral. 63 (1978) 274',
        None, 'https://www.minsocam.org/ammin/AM63/AM63_274.pdf' ),
    'ohashi1984_table6.csv' : (
        ohashi6, 'Y. Ohashi, Phys. Chem. Minerals 10 (1984) 217',
        '10.1007/BF00309314', None ) }

def tables( p ):
    for fn, ( text, origin, doi, url ) in TABLES.items():
        p.add( fn, origin = origin, url = url or f'https://doi.org/{doi}',
               **( { 'doi' : doi } if doi else {} ),
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaSiO3_sg2_Wollastonite.ncmat' )
    fetch.cod_cif( p, 9012890, note = 'Ito et al. 1969, cited by the old '
                   'file' )
    fetch.cod_cif( p, 9005777, note = ( 'Ohashi 1984, wollastonite-1A, '
                                        'used' ) )
    fetch.cod_cif( p, 9011452, note = ( 'Hesse 1984, wollastonite-2M, '
                                        'displacements compared' ) )
    fetch.mp_cif( p, 4429, note = 'DFT' )
    fetch.mp_force_constants( p, 4429, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell, VDOS and uij '
                                                'used' ) )
    fetch.mp_born( p, 4429 )
    fetch.phonondb( p, 5733, '11475495-e836-4aea-b16a-8d5295d27347',
                    note = 'wollastonite-2M, compared' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
