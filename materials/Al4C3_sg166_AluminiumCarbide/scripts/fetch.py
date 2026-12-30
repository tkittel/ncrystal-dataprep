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



# Fetches the input files: the data file as it is in NCrystal, CIF files of
# the structures compared, the phonons of phonondb and the force constants
# of the Materials Project, and the heat capacity and entropy from the
# NIST-JANAF tables. Also writes the values transcribed from tables of
# publications: the structure refinement of Gesing and Jeitschko 1995
# (lattice parameters from the text, positions and displacement parameters
# from Table II) and the heat capacity and entropy of Furukawa et al. 1965
# (Table 3 and the Appendix). EXFOR has no cross sections of Al4C3 (see
# README.md).

from ncdataprep import fetch

# T. M. Gesing and W. Jeitschko, Z. Naturforsch. B 50 (1995) 196: lattice
# parameters of Al4C3 from Guinier powder data (p. 196, text) and Table II
# (p. 198), rows of Al4C3 (R-3m, hexagonal setting). B in Aa^2 (the table
# gives B x 100 in nm^2). B22 = B11, B12 = B11/2, B13 = B23 = 0 (site
# symmetry 3m). Temperature not stated (room temperature).
gesing = """\
# T. M. Gesing and W. Jeitschko, Z. Naturforsch. B 50 (1995) 196.
# Lattice parameters (pm) of Al4C3 from Guinier powder data with
# alpha-quartz as internal standard (p. 196): a = 333.5(1), c = 2496.7(3).
# Table I (p. 197): V = 0.2405 nm^3, Z = 3, calculated density 2.98 g/cm3.
# No temperature is given (room temperature).
# Table II (p. 198): positions and displacement parameters of Al4C3 in
# R-3m (hexagonal setting), single crystal X-ray data (MoKa, R = 0.033).
# B in Aa^2 (B x 100 in nm^2 in the table), anisotropic for Al (B22 = B11,
# B12 = B11/2, B13 = B23 = 0), isotropic or equivalent isotropic Beq.
# Uncertainties of the last digits in a separate column (empty: none).
site,wyckoff,x,y,z,z_err,B11,B11_err,B33,B33_err,Beq,Beq_err
Al1,6c,0,0,0.29422,6,0.55,3,0.48,5,0.52,4
Al2,6c,0,0,0.12967,7,0.40,4,0.94,5,0.58,4
C1,3a,0,0,0,,,,,,0.54,9
C2,6c,0,0,0.2168,2,,,,,0.23,6
"""

# Furukawa et al. 1965 (see the comments in the strings).
furukawa_table3 = """\
# G. T. Furukawa, T. B. Douglas, W. G. Saba and A. C. Victor, J. Res.
# Natl. Bur. Stand. 69A (1965) 423, Table 3 (p. 426): observed heat
# capacity of aluminum carbide (Al4C3), adiabatic calorimetry, per mol of
# Al4C3 (143.9594 g). Corrected by the authors for the impurities of the
# sample and the helium gas, curvature corrections where significant.
# Rows as printed (run 3 is not in temperature order). The first T of run
# 9 is printed "202, 6976" (comma for the decimal point).
# run: number of the series of measurements, T in K, Cp in J/(K mol).
run,T_K,Cp_J_per_K_mol
1,80.9304,19.039
1,87.5349,22.750
1,95.5198,27.145
1,102.6529,31.166
1,109.1860,34.903
1,115.2630,38.389
1,120.9611,41.644
1,126.3603,44.702
2,83.3668,20.442
2,83.7841,20.682
2,92.0007,25.212
2,99.2987,29.260
2,105.9164,33.041
2,112.1039,36.581
2,118.3925,40.182
2,125.2915,44.100
2,132.5943,48.216
2,140.0859,52.360
2,148.2666,56.796
2,156.8223,61.313
2,165.0743,65.555
2,173.0867,69.543
2,181.1510,73.440
2,189.9219,77.545
2,199.0012,81.640
3,208.2596,85.650
3,194.8391,79.768
3,204.7784,84.152
3,214.3612,88.195
3,223.6167,91.931
3,232.5986,95.409
3,241.3449,98.662
3,250.2226,101.831
3,259.2433,104.929
4,19.4395,0.154
4,21.2826,0.214
4,23.1934,0.298
4,26.1223,0.468
4,28.9497,0.690
4,31.8285,0.978
4,34.7029,1.356
4,37.9361,1.897
5,18.3556,0.125
5,20.5917,0.194
5,22.9086,0.286
5,25.3911,0.425
5,28.2211,0.628
5,31.0744,0.900
5,34.2214,1.292
5,38.0580,1.925
5,42.2987,2.823
6,32.2736,1.037
6,35.9656,1.554
6,39.9007,2.283
6,44.3825,3.329
6,48.7699,4.578
6,53.7296,6.250
6,60.1927,8.834
6,67.1891,12.007
7,47.9512,4.334
7,53.8036,6.274
7,60.2681,8.859
7,67.1238,11.979
7,74.4382,15.603
7,82.5811,20.002
8,53.6690,6.221
8,59.9095,8.700
8,67.0407,11.949
8,73.8189,15.264
8,80.9261,19.085
8,88.8040,23.473
8,96.7037,27.812
8,104.9602,32.491
8,113.3395,37.293
9,202.6976,83.252
9,212.7334,87.532
9,222.8071,91.600
9,233.1927,95.614
9,244.9902,99.979
9,257.7564,104.411
9,270.1210,108.507
9,282.1421,112.178
10,228.2582,93.736
10,238.8640,97.746
10,249.4063,101.545
10,260.0404,105.168
10,282.9258,112.385
11,287.5948,113.747
11,299.1951,117.040
11,310.6701,120.112
11,322.1925,122.999
12,280.8853,111.785
12,291.7646,114.978
12,303.4013,118.188
12,314.9180,121.232
12,326.3407,124.053
12,337.6879,126.647
12,348.8494,129.087
13,332.8417,125.529
13,344.3231,128.107
13,355.7442,130.520
13,367.1535,132.793
14,332.3944,125.383
14,338.2360,126.747
14,349.3925,129.181
14,354.7007,130.379
14,365.6101,132.607
14,376.3752,134.648
"""

furukawa_appendix = """\
# G. T. Furukawa, T. B. Douglas, W. G. Saba and A. C. Victor, J. Res.
# Natl. Bur. Stand. 69A (1965) 423, Appendix (pp. 436-437):
# thermodynamic functions of aluminum carbide (Al4C3), solid, in joules,
# per mol of Al4C3 (143.9594 g), rows from 0 to 400 K. Smoothed values,
# from a Debye extrapolation below the lowest measurement (18 K).
# Columns: T (K), Cp (J/(K mol)), H-H0 (J/mol), (H-H0)/T (J/(K mol)),
# S (J/(K mol)), -(G-H0) (J/mol), -(G-H0)/T (J/(K mol)), H0 the
# enthalpy of the solid at 0 K. Numbers as printed.
T_K,Cp_J_per_K_mol,H_minus_H0_J_per_mol,H_minus_H0_over_T_J_per_K_mol,S_J_per_K_mol,minus_G_minus_H0_J_per_mol,minus_G_minus_H0_over_T_J_per_K_mol
0.00,0.000,0.000,0.000,0.000,0.000,0.000
5.00,.003,.003,.001,.001,.001,.000
10.00,.020,.051,.005,.007,.017,.002
15.00,.069,.259,.017,.023,.086,.006
20.00,.170,.817,.041,.054,.272,.014
25.00,.397,2.177,.087,.114,.679,.027
30.00,.786,5.052,.168,.218,1.488,.050
35.00,1.398,10.402,.297,.382,2.958,.085
40.00,2.299,19.525,.488,.624,5.436,.136
45.00,3.484,33.866,.753,.960,9.356,.208
50.00,4.950,54.838,1.097,1.401,15.215,.304
55.00,6.707,83.854,1.525,1.953,23.551,.428
60.00,8.716,122.33,2.039,2.621,34.937,.582
65.00,10.929,171.36,2.636,3.405,49.954,.769
70.00,13.351,231.98,3.314,4.302,69.175,.988
75.00,15.902,305.05,4.067,5.310,93.159,1.242
80.00,18.564,391.18,4.890,6.420,122.44,1.531
85.00,21.294,490.81,5.774,7.627,157.52,1.853
90.00,24.073,604.21,6.713,8.923,198.86,2.210
95.00,26.878,731.57,7.701,10.300,246.89,2.599
100.00,29.702,873.02,8.730,11.750,301.98,3.020
105.00,32.537,1028.6,9.796,13.268,364.50,3.471
110.00,35.381,1198.4,10.895,14.847,434.76,3.952
115.00,38.232,1382.4,12.021,16.483,513.06,4.461
120.00,41.085,1580.7,13.173,18.170,599.67,4.997
125.00,43.929,1793.3,14.346,19.905,694.84,5.559
130.00,46.755,2020.0,15.538,21.683,798.80,6.145
135.00,49.552,2260.8,16.746,23.500,911.74,6.754
140.00,52.314,2515.4,17.967,25.352,1033.9,7.385
145.00,55.037,2783.8,19.199,27.236,1165.3,8.037
150.00,57.719,3065.8,20.438,29.147,1306.3,8.708
155.00,60.361,3361.0,21.684,31.083,1456.8,9.399
160.00,62.959,3669.3,22.933,33.040,1617.1,10.107
165.00,65.513,3990.5,24.185,35.017,1787.3,10.832
170.00,68.022,4324.3,25.437,37.010,1967.3,11.572
175.00,70.485,4670.6,26.689,39.017,2157.4,12.328
180.00,72.902,5029.1,27.940,41.037,2357.5,13.097
185.00,75.273,5399.6,29.187,43.067,2567.8,13.880
190.00,77.598,5781.8,30.430,45.105,2788.2,14.675
195.00,79.873,6175.5,31.669,47.150,3018.8,15.481
200.00,82.098,6580.4,32.902,49.201,3259.7,16.298
205.00,84.271,6996.4,34.129,51.255,3510.8,17.126
210.00,86.394,7423.0,35.348,53.311,3772.2,17.963
215.00,88.466,7860.2,36.559,55.368,4043.9,18.809
220.00,90.492,8307.6,37.762,57.425,4325.9,19.663
225.00,92.471,8765.1,38.956,59.481,4618.2,20.525
230.00,94.407,9232.3,40.140,61.535,4920.7,21.394
235.00,96.300,9709.1,41.315,63.586,5233.5,22.270
240.00,98.154,10195.,42.480,65.632,5556.6,23.152
245.00,99.968,10691.,43.635,67.675,5889.9,24.040
250.00,101.74,11195.,44.779,69.713,6233.3,24.933
255.00,103.48,11708.,45.913,71.745,6587.0,25.831
260.00,105.17,12230.,47.037,73.770,6950.8,26.734
265.00,106.82,12760.,48.149,75.789,7324.7,27.640
270.00,108.42,13298.,49.251,77.801,7708.6,28.551
273.15,109.42,13641.,49.939,79.064,7955.7,29.126
275.00,109.99,13844.,50.341,79.805,8102.7,29.464
280.00,111.51,14397.,51.419,81.800,8506.7,30.381
285.00,112.99,14959.,52.487,83.787,8920.6,31.301
290.00,114.44,15527.,53.542,85.765,9344.5,32.223
295.00,115.87,16103.,54.587,87.733,9778.3,33.147
298.15,116.77,16469.,55.239,88.969,10057.,33.730
300.00,117.30,16686.,55.620,89.693,10222.,34.073
310.00,120.06,17873.,57.655,93.584,11138.,35.930
320.00,122.65,19087.,59.646,97.437,12093.,37.792
330.00,125.08,20325.,61.592,101.25,13087.,39.657
340.00,127.36,21588.,63.493,105.02,14118.,41.524
350.00,129.50,22872.,65.349,108.74,15187.,43.392
360.00,131.53,24177.,67.159,112.42,16293.,45.258
370.00,133.44,25502.,68.925,116.05,17435.,47.122
373.15,134.02,25923.,69.472,117.18,17803.,47.709
380.00,135.24,26846.,70.647,119.63,18614.,48.983
390.00,136.93,28207.,72.325,123.16,19828.,50.840
400.00,138.51,29584.,73.960,126.65,21077.,52.692
"""

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Al4C3_sg166_AluminiumCarbide.ncmat' )
    fetch.cod_cif( p, 1540874, note = ( 'von Stackelberg and Schnorrenberg'
                                        ' 1934, cited by the data file' ) )
    fetch.cod_cif( p, 2310414, note = ( 'Jeffrey and Wu 1966 (R3m,'
                                        ' rhombohedral axes), compared' ) )
    fetch.mp_cif( p, 1591, note = 'DFT, compared' )
    fetch.phonondb( p, 1591, '476a167f-09d6-4154-95b2-61e7296f901c' )
    fetch.mp_force_constants( p, 1591, note = ( 'DFT (pheasy), at its'
                                                ' relaxed cell' ) )
    fetch.mp_born( p, 1591 )
    fetch.janaf( p, 'C-139', note = ( 'Cp and S of crystalline Al4C3, per'
                                      ' mol of Al4C3' ) )
    fur = ( 'G. T. Furukawa, T. B. Douglas, W. G. Saba and A. C. Victor,'
            ' J. Res. Natl. Bur. Stand. 69A (1965) 423' )
    for fn, text, origin, doi in (
            ( 'gesing1995.csv', gesing, 'T. M. Gesing and W. Jeitschko,'
              ' Z. Naturforsch. B 50 (1995) 196', '10.1515/znb-1995-0206' ),
            ( 'furukawa1965_table3.csv', furukawa_table3, fur,
              '10.6028/jres.069a.045' ),
            ( 'furukawa1965_appendix.csv', furukawa_appendix, fur,
              '10.6028/jres.069a.045' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the text and tables'
              ).write_text( text )
    p.write()

if __name__ == '__main__':
    main()
