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
# structures compared (with the measured displacements of Saw et al. 1983),
# the total cross sections of EXFOR shown in the README, and the values
# transcribed from tables of publications (heat capacity of Gerstein et al.
# 1971, the evaluation of Arblaster 2013, electronic heat capacity
# coefficient and Debye temperature of Tsang et al. 1985, Born-von Karman
# force constants of Sc and Ti of Wakabayashi et al. 1982). NIST-JANAF has
# no Sc, and the Materials Project no phonons of Sc.
# input/materialsproject.md (search across materials) is kept, as is
# mp-67.cif when no Materials Project API key is set.

import os

from ncdataprep import fetch

GERSTEIN = ( '10.1063/1.1674747', (
    'B. C. Gerstein, W. A. Taylor, W. D. Schickell and F. H. Spedding, J.'
    ' Chem. Phys. 54 (1971) 4723' ) )
TSANG = ( '10.1103/PhysRevB.31.235', (
    'T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome, Phys.'
    ' Rev. B 31 (1985) 235, erratum Phys. Rev. B 31 (1985) 6095' ) )

ARBLASTER = ( '10.1016/B978-0-444-59536-2.00005-2', (
    'J. W. Arblaster, Handbook on the Physics and Chemistry of Rare Earths'
    ' 43 (2013) 321' ) )

WAKABAYASHI = ( '10.1103/PhysRevB.25.5122', (
    'N. Wakabayashi, R. H. Scherm and H. G. Smith, Phys. Rev. B 25 (1982)'
    ' 5122' ) )

WAKABAYASHI1971 = ( '10.1103/PhysRevB.4.2398', (
    'N. Wakabayashi, S. K. Sinha and F. H. Spedding,'
    ' Phys. Rev. B 4 (1971) 2398' ) )

# Tables of publications, transcribed (all rows, digits as printed).

TABLES = {
    'gerstein1971_table1.csv' : ( *GERSTEIN, '''\
# Gerstein, Taylor, Schickell and Spedding, J. Chem. Phys. 54 (1971) 4723,
# Table I (p. 4724): smoothed thermodynamic functions of scandium, J/(K
# mol), 6 to 350 K (Cp from a smooth curve through the points, corrected for
# curvature, extrapolated to 0 K). Sample: 123.90 g, 44.96 g/mol, sublimed
# and arc cast, 0.10 at.% impurities (Fe 300 at. ppm by mass spectrography,
# 73 by wet chemistry). Stated accuracy (p. 4723) +-0.2% from 40 to 300 K,
# about 0.3% above, +-1% at 20 K, +-2% at 10 K, +-10% at 6 K. S(298.15 K) =
# 34.78(20) J/(K mol) (abstract). At 340 K the printed S (38.17) is not the
# sum of the printed H/T and -G/T (38.19).
T_K,Cp,S,H_H0_over_T,minus_G_H0_over_T
6,0.068,0.055,0.030,0.024
10,0.145,0.106,0.060,0.046
15,0.318,0.194,0.114,0.080
20,0.634,0.327,0.201,0.126
30,1.933,0.799,0.537,0.262
40,4.033,1.633,1.139,0.493
50,6.509,2.795,1.962,0.832
60,9.050,4.208,2.933,1.274
70,11.36,5.781,3.976,1.804
80,13.40,7.433,5.028,2.404
90,15.16,9.115,6.059,3.056
100,16.62,10.79,7.044,3.746
120,18.90,14.03,8.839,5.193
140,20.58,17.08,10.40,6.676
160,21.81,19.91,11.76,8.156
180,22.74,22.54,12.93,9.610
200,23.46,24.97,13.95,11.03
220,24.05,27.24,14.84,12.40
240,24.52,29.35,15.63,13.72
260,24.91,31.33,16.33,15.00
273.15,25.14,32.56,16.74,15.82
280,25.26,33.19,16.95,16.24
298.15,25.51,34.78,17.46,17.31
300,25.52,34.94,17.52,17.43
320,25.80,36.60,18.03,18.57
340,26.06,38.17,18.49,19.70
350,26.18,38.93,18.71,20.22
''' ),
    'gerstein1971_table2.csv' : ( *GERSTEIN, '''\
# Gerstein, Taylor, Schickell and Spedding, J. Chem. Phys. 54 (1971) 4723,
# Table II (pp. 4726-4727): measured heat capacity of scandium, series 1 to
# 14 in the order printed, mean temperature T and interval dT (K), Cp (J/(K
# mol), 44.96 g/mol, not corrected for curvature). Precision (p. 4723): 90%
# of the points within 0.2% of a smooth curve from 40 to 300 K, 0.3% above,
# 0.5% at 15 K and 4% at 6 K. The point of series 13 at 48.763 K (5.554) is
# about 10% below the points of the other series around it, as printed (a
# misprint or an outlier).
series,T_K,dT_K,Cp
1,80.000,5.677,13.40
1,85.844,5.995,14.47
1,91.647,5.606,15.42
1,98.257,7.607,16.35
1,106.356,8.561,17.41
1,114.682,8.084,18.38
1,120.661,5.951,18.96
1,127.234,7.186,19.59
1,135.397,9.129,20.25
1,144.615,9.299,20.89
1,154.029,9.513,21.48
1,163.517,9.457,21.98
1,173.101,9.718,22.45
1,182.723,9.516,22.86
2,192.201,9.648,23.20
2,202.026,10.014,23.53
2,212.306,10.554,23.83
2,222.913,10.680,24.08
2,233.479,10.533,24.34
2,243.926,10.418,24.61
2,254.266,10.293,24.82
2,264.488,10.193,24.98
3,273.990,10.387,25.13
3,284.525,10.744,25.35
3,294.332,11.413,25.50
3,305.634,11.285,25.66
3,316.767,11.117,25.89
3,327.504,11.002,25.96
3,338.364,10.937,26.02
3,349.172,10.853,26.10
4,82.360,4.026,13.87
4,87.817,6.882,14.81
4,94.569,6.614,15.82
4,101.453,7.156,16.83
4,109.293,8.508,17.74
4,117.585,8.076,18.64
4,125.406,7.569,19.38
4,132.841,7.308,20.06
4,140.599,8.203,20.64
4,149.702,10.006,21.23
4,157.457,5.558,21.70
4,166.132,11.792,22.13
4,177.560,11.075,22.63
4,188.058,9.921,23.07
4,197.887,9.745,23.38
5,207.959,10.504,23.69
5,218.355,10.327,23.99
5,228.592,10.166,24.29
5,238.776,10.216,24.55
5,249.071,10.390,24.67
6,53.541,10.354,7.412
6,61.252,5.066,9.335
6,67.059,6.544,10.74
6,73.519,6.353,12.09
6,80.020,6.644,13.54
6,86.915,7.027,14.73
7,52.840,4.739,7.220
7,57.450,4.484,8.402
7,63.513,7.639,9.898
7,70.608,6.532,11.48
7,77.418,7.081,12.89
7,83.801,5.667,14.12
8,4.474,0.222,0.063
8,5.084,0.784,0.057
8,6.195,1.520,0.071
8,8.018,2.141,0.102
8,10.289,2.382,0.152
8,12.431,1.904,0.218
8,14.260,1.724,0.283
8,15.977,1.719,0.366
8,17.755,1.830,0.470
8,19.643,1.933,0.603
8,21.669,2.064,0.763
8,23.830,2.316,1.003
8,26.278,2.569,1.349
8,29.061,2.978,1.762
8,32.199,3.282,2.379
8,35.705,3.710,3.050
8,39.615,4.103,3.955
8,43.967,4.572,4.955
8,48.139,3.767,6.038
8,51.679,3.308,6.934
8,54.885,3.100,7.762
9,5.269,0.369,0.123
9,6.109,1.139,0.070
9,7.471,1.531,0.091
9,9.437,2.259,0.135
9,11.554,1.748,0.177
9,15.136,1.835,0.323
9,16.976,1.719,0.428
9,18.810,1.837,0.548
9,20.828,2.127,0.714
9,22.860,2.227,0.928
9,25.323,2.630,1.215
9,28.107,2.898,1.637
9,31.197,3.257,2.170
9,34.532,3.387,2.798
9,38.135,3.809,3.608
9,42.125,4.158,4.541
9,46.011,3.608,5.500
9,49.774,3.912,6.445
9,53.557,3.631,7.427
9,57.091,3.431,8.322
10,209.745,7.202,23.78
10,218.759,10.846,23.95
10,229.510,10.676,24.25
10,239.895,10.106,24.54
10,249.938,9.990,24.67
10,259.864,9.881,24.89
10,269.686,9.778,25.06
10,279.590,10.048,25.19
10,290.028,10.849,25.44
10,300.803,10.748,25.53
10,311.479,10.646,25.69
10,322.133,10.735,25.82
10,332.766,10.616,26.07
10,343.321,10.575,26.01
11,4.766,0.702,0.053
11,6.654,2.971,0.080
11,10.187,4.067,0.155
11,13.458,2.340,0.256
11,15.613,1.929,0.345
11,17.820,2.477,0.474
11,19.973,1.825,0.635
11,21.167,1.654,0.739
11,22.911,1.832,0.919
11,24.854,2.066,1.146
11,26.945,2.126,1.433
11,29.111,2.209,1.777
11,31.389,2.353,2.198
11,34.700,4.269,2.848
11,39.048,4.413,3.807
11,43.708,4.906,4.909
12,48.166,4.009,6.046
12,50.824,1.307,6.688
12,52.408,1.858,7.146
12,54.340,2.004,7.617
12,56.284,1.884,8.111
12,58.345,2.233,8.647
12,60.972,3.018,9.281
12,64.091,3.219,10.03
12,67.362,3.320,10.78
13,48.763,1.128,5.554
13,50.590,2.522,6.667
13,53.109,2.516,7.320
13,55.532,2.324,7.920
13,57.780,2.170,8.491
13,59.940,2.150,9.002
13,62.404,2.773,9.630
13,65.632,3.684,10.41
13,69.749,4.547,11.30
13,75.241,5.725,12.44
13,81.063,5.917,13.60
13,87.238,6.430,14.71
13,93.797,6.681,15.74
13,100.290,6.300,16.67
14,5.502,1.320,0.088
14,7.409,2.029,0.097
14,9.177,1.408,0.129
14,10.582,1.326,0.155
14,11.724,1.002,0.201
14,12.934,1.344,0.233
14,14.458,1.770,0.294
14,16.646,2.615,0.404
14,18.797,1.654,0.548
14,20.393,1.545,0.666
14,22.171,2.024,0.838
14,23.813,1.282,1.019
14,25.476,2.039,1.234
14,27.834,2.681,1.603
14,29.979,1.608,1.904
14,32.529,3.496,2.432
''' ),
    'tsang1985_table6.csv' : ( *TSANG, '''\
# Tsang, Gschneidner, Schmidt and Thome, Phys. Rev. B 31 (1985) 235, Table
# VI (p. 238): electronic heat capacity coefficient gamma (mJ/(K^2 mol)) and
# Debye temperature at 0 K (K) of scandium, fitted as C/T = gamma + beta T^2
# from 1 to 20 K, for four electrotransport purified samples (a: this study)
# and for all four together (a, b), then the other results listed there
# (reference numbers of the publication, c: from neutron diffraction). The
# erratum (p. 6095) corrects only the abstract (354.3 to 345.3 K). Estimated
# error limit of the intrinsic values +-2% (p. 243). Electron-phonon
# coupling (p. 242): the recommended enhancement factors of scandium are
# lambda_total = 1.90 and lambda_spin = 1.60, with lambda_e-ph = 0.30 (gamma
# = gamma_0 (1 + lambda_total)).
block,gamma_mJ_per_K2_mol,theta_D_K,T_range_K,Fe_at_ppm,reference
this study,10.313+-0.008,344.7+-0.8,1-20,1.6,sample 1 (a)
this study,10.354+-0.004,346.8+-0.4,1-20,0.5,sample 2 (a)
this study,10.331+-0.005,347.9+-1.2,1-20,1.5,sample 3 (a)
this study,10.320+-0.009,343.8+-1.2,1-20,2,sample 4 (a)
this study,10.334+-0.011,345.3+-1.0,1-20,0.5->2,"a,b"
other,11.3+-0.1,470+-80,1.7-4.2,56,15
other,10.3,,,,16
other,10.9+-0.1,344+-25,0.15-3,60,17
other,10.66+-0.1,359+-4,1-23,80,18
other,10.72+-0.3,425+-14,1.14-4.2,95,19
other,10.72+-0.05,359+-9,0.5-4.2,40,20
other,7.5+-0.8,218+-8,3-6,,21
other,,349.4 (c),,,22
''' ),
    'arblaster2013_table8.csv' : ( *ARBLASTER, '''\
# J. W. Arblaster, "Selected values of the thermodynamic properties of
# scandium, yttrium, and the lanthanide elements", Handbook on the Physics
# and Chemistry of Rare Earths 43 (2013) 321, Table 8 (pp. 336-337):
# selected low temperature values of scandium, 5 to 298.15 K, Cp, S and
# -(G-H0)/T in J/(K mol), H-H0 in J/mol. An evaluation, from the equations
# of Swenson 1996 (measurements 1 to 110 K) combined with Gerstein et al.
# 1971 (6 to 350 K), with gamma = 10.38 mJ/(K^2 mol) and the Debye
# temperature at 0 K 352.2 K (Table 1, p. 330). Totals: the electronic part
# is included. The printed -(G-H0)/T at 260 K (14.980) and 280 K (16.211)
# are not S - (H-H0)/T (14.987 and 16.220): misprints in that column.
T_K,Cp,H_H0,S,minus_G_H0_over_T
5,0.0574,0.137,0.0537,0.0264
10,0.148,0.628,0.118,0.0555
15,0.316,1.742,0.206,0.0903
20,0.634,4.041,0.337,0.135
25,1.161,8.434,0.530,0.193
30,1.927,16.06,0.806,0.271
35,2.901,28.05,1.174,0.373
40,4.028,45.32,1.634,0.501
45,5.243,68.48,2.178,0.656
50,6.507,97.84,2.795,0.839
60,9.031,175.6,4.206,1.279
70,11.362,277.8,5.777,1.808
80,13.383,401.8,7.430,2.407
90,15.085,544.4,9.107,3.058
100,16.515,702.6,10.773,3.747
110,17.864,874.6,12.411,4.460
120,18.914,1059,14.012,5.190
130,19.806,1252,15.562,5.928
140,20.568,1454,17.058,6.670
150,21.226,1663,18.500,7.411
160,21.797,1879,19.889,8.148
170,22.296,2099,21.225,8.878
180,22.735,2324,22.512,9.600
190,23.124,2554,23.752,10.312
200,23.469,2787,24.947,11.014
210,23.776,3023,26.100,11.705
220,24.052,3262,27.212,12.385
230,24.301,3504,28.287,13.053
240,24.527,3748,29.326,13.710
250,24.734,3994,30.332,14.355
260,24.926,4243,31.306,14.980
270,25.106,4493,32.250,15.610
280,25.277,4745,33.166,16.211
290,25.440,4998,34.056,16.820
298.15,25.568,5206,34.763,17.301
''' ),
    'wakabayashi1982_table1.csv' : ( *WAKABAYASHI, '''\
# N. Wakabayashi, R. H. Scherm and H. G. Smith, Phys. Rev. B 25 (1982) 5122,
# Table I (p. 5124): force constants (dyn/cm) of the six-neighbour
# Born-von Karman model of Ti fitted to the dispersion they measured at 295
# K (Fig. 1). Matrices of Table II (p. 5125) as for Table V, with
# neighbour 4 at (0, 0, c) diag(alpha4, alpha4, gamma4), 5 at (5a/(2 sqrt3),
# a/2, c/2) and 6 at (a sqrt3, 0, 0) axially symmetric (phi_r radial,
# phi_t tangential). delta1 and delta3 not listed (very large
# uncertainties, p. 5124). Used here only to check the hcp model of
# ncdataprep.bvk against Figs. 1 and 2 of the paper.
constant,dyn_per_cm
alpha1,11800.1
beta1,2163.3
gamma1,10539.7
alpha2,233.6
beta2,22737.3
gamma2,3838.4
epsilon2,3100.0
alpha3,-5629.1
beta3,-1982.3
gamma3,-2399.7
alpha4,323.3
gamma4,11442.0
phi_r5,1606.8
phi_t5,221.2
phi_r6,3536.9
phi_t6,-25.1
''' ),
    'wakabayashi1982_table5.csv' : ( *WAKABAYASHI, '''\
# N. Wakabayashi, R. H. Scherm and H. G. Smith, "Lattice dynamics of Ti,
# Co, Tc, and other hcp transition metals", Phys. Rev. B 25 (1982) 5122,
# Table V (p. 5129), column Sc: force constants (dyn/cm) of the
# third-neighbour Born-von Karman model refitted to the dispersion of
# Wakabayashi, Sinha and Spedding, Phys. Rev. B 4 (1971) 2398 (footnote a:
# Born-von Karman parameters only, no charge fluctuation terms).
# Matrices of Table II (p. 5125), in a frame with z along c, y along the
# lattice vector (0, a, 0) and x towards the first neighbours: neighbour 1
# at (a/sqrt3, 0, c/2) [[alpha1, 0, delta1], [0, beta1, 0], [delta1, 0,
# gamma1]], 2 at (0, a, 0) [[alpha2, epsilon2, 0], [-epsilon2, beta2, 0],
# [0, 0, gamma2]], 3 at (-2a/sqrt3, 0, c/2) as 1 with alpha3, beta3, gamma3,
# delta3. epsilon2 is blank for Sc (not determinable without the T1 and
# T4 branches, p. 5128), delta1 and delta3 are not listed (not determinable
# from data along the symmetry directions, p. 5128). No uncertainties.
constant,dyn_per_cm
alpha1,9281.1
beta1,777.7
gamma1,12338.4
alpha2,3313.0
beta2,15414.2
gamma2,1980.4
alpha3,1302.0
beta3,-3377.2
gamma3,-1297.1
''' ),
    'wakabayashi1971_table1.csv' : ( *WAKABAYASHI1971, '''\
# Wakabayashi, Sinha and Spedding, Phys. Rev. B 4 (1971) 2398, Table I (p.
# 2398): properties of scandium used, all 12 rows: lattice constants (errors
# printed +-2 and +-7 in the last digit, from Gschneidner 1966), cross
# sections (Hughes and Schwartz 1958) and elastic constants at 298 and 4 K
# (10^12 dyn/cm^2, Fisher and Dever 1968, unpublished; "..." not given).
property,value,uncertainty,value_4K,units
a,3.309,2,,angstrom
c,5.268,7,,angstrom
Z,21,,,
mass,44.956,,,amu
sigma_coherent,17.5,1.5,,barn
sigma_incoherent,6.5,,,barn
sigma_absorption,24.0,1.0,,barn
c11 (value = 298 K),0.993,,1.032,10^12 dyn/cm^2
c33 (value = 298 K),1.069,,1.061,10^12 dyn/cm^2
c13 (value = 298 K),0.294,,...,10^12 dyn/cm^2
c44 (value = 298 K),0.277,,0.272,10^12 dyn/cm^2
c66 (value = 298 K),0.268,,0.294,10^12 dyn/cm^2
''' ),
    'wakabayashi1971_table2.csv' : ( *WAKABAYASHI1971, '''\
# Wakabayashi, Sinha and Spedding, Phys. Rev. B 4 (1971) 2398, Table II
# (pp. 2399-2400): phonon frequencies (THz) of scandium at 295 K with their
# errors, measured by inelastic neutron scattering (triple axis) on a
# strain anneal grown single crystal of about 3.5 cm3 (H 7, N 71, O 297 ppm
# by weight), along (0,0,z) in units of 2pi/c, (z,0,0) in units of 4pi/(sqrt3
# a) and (z,z,0) in units of 4pi/a, branches as printed (perp: polarised
# along c, par: in the basal plane), all 132 rows, branch by branch.
q_vector,branch,zeta,nu_THz,err_nu_THz
"(0,0,z) x 2pi/c",Delta1(LA),0.105,1.05,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.128,1.31,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.155,1.59,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.175,1.66,0.03
"(0,0,z) x 2pi/c",Delta1(LA),0.1875,1.94,0.03
"(0,0,z) x 2pi/c",Delta1(LA),0.2,1.98,0.03
"(0,0,z) x 2pi/c",Delta1(LA),0.2125,2.10,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.225,2.25,0.01
"(0,0,z) x 2pi/c",Delta1(LA),0.2375,2.29,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.25,2.38,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.2625,2.65,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.275,2.72,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.282,2.80,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.2875,2.84,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.293,2.95,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.3,2.97,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.3125,3.15,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.325,3.24,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.3375,3.34,0.03
"(0,0,z) x 2pi/c",Delta1(LA),0.35,3.43,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.375,3.69,0.03
"(0,0,z) x 2pi/c",Delta1(LA),0.3875,3.76,0.04
"(0,0,z) x 2pi/c",Delta1(LA),0.4,3.89,0.04
"(0,0,z) x 2pi/c",Delta1(LA),0.425,4.16,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.45,4.23,0.02
"(0,0,z) x 2pi/c",Delta1(LA),0.5,4.74,0.03
"(0,0,z) x 2pi/c",Delta2(LO),0.0,6.91,0.03
"(0,0,z) x 2pi/c",Delta2(LO),0.05,6.89,0.03
"(0,0,z) x 2pi/c",Delta2(LO),0.1,6.83,0.04
"(0,0,z) x 2pi/c",Delta2(LO),0.12,6.69,0.04
"(0,0,z) x 2pi/c",Delta2(LO),0.15,6.66,0.04
"(0,0,z) x 2pi/c",Delta2(LO),0.172,6.51,0.03
"(0,0,z) x 2pi/c",Delta2(LO),0.2,6.58,0.03
"(0,0,z) x 2pi/c",Delta2(LO),0.257,6.29,0.06
"(0,0,z) x 2pi/c",Delta2(LO),0.272,6.08,0.03
"(0,0,z) x 2pi/c",Delta2(LO),0.29,6.09,0.02
"(0,0,z) x 2pi/c",Delta2(LO),0.3,6.01,0.02
"(0,0,z) x 2pi/c",Delta2(LO),0.34,5.78,0.02
"(0,0,z) x 2pi/c",Delta2(LO),0.39,5.50,0.02
"(0,0,z) x 2pi/c",Delta2(LO),0.44,5.15,0.05
"(0,0,z) x 2pi/c",Delta2(LO),0.491,4.75,0.02
"(0,0,z) x 2pi/c",Delta5(TA),0.1,0.62,0.01
"(0,0,z) x 2pi/c",Delta5(TA),0.15,0.89,0.01
"(0,0,z) x 2pi/c",Delta5(TA),0.2,1.17,0.01
"(0,0,z) x 2pi/c",Delta5(TA),0.25,1.47,0.01
"(0,0,z) x 2pi/c",Delta5(TA),0.3,1.83,0.04
"(0,0,z) x 2pi/c",Delta5(TA),0.35,2.05,0.01
"(0,0,z) x 2pi/c",Delta5(TA),0.41,2.38,0.04
"(0,0,z) x 2pi/c",Delta5(TA),0.5,2.87,0.02
"(0,0,z) x 2pi/c",Delta6(TO),0.0,4.04,0.04
"(0,0,z) x 2pi/c",Delta6(TO),0.05,4.04,0.07
"(0,0,z) x 2pi/c",Delta6(TO),0.1,4.14,0.04
"(0,0,z) x 2pi/c",Delta6(TO),0.15,4.09,0.04
"(0,0,z) x 2pi/c",Delta6(TO),0.2,3.92,0.04
"(0,0,z) x 2pi/c",Delta6(TO),0.25,3.83,0.05
"(0,0,z) x 2pi/c",Delta6(TO),0.3,3.68,0.04
"(0,0,z) x 2pi/c",Delta6(TO),0.35,3.51,0.03
"(0,0,z) x 2pi/c",Delta6(TO),0.4,3.35,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.09,1.75,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.1,2.00,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.125,2.43,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.15,2.86,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.175,3.37,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.2,3.77,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.225,4.20,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.25,4.52,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.275,4.87,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.3,5.22,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.35,5.70,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LA),0.5,6.21,0.1
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.0,4.04,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.05,4.08,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.1,4.41,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.15,4.71,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.2,5.22,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.25,5.66,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.3,5.93,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.35,5.92,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.4,6.05,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma1(LO),0.5,6.23,0.05
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TAperp),0.1,1.07,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TAperp),0.15,1.59,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TAperp),0.2,2.10,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TAperp),0.3,3.06,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TAperp),0.4,3.75,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TAperp),0.45,4.08,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TAperp),0.5,3.97,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.0,6.91,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.05,6.70,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.1,6.58,0.06
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.2,6.59,0.06
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.25,6.51,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.3,6.38,0.05
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.4,6.39,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.45,6.11,0.06
"(z,0,0) x 4pi/(sqrt3 a)",Sigma3(TOperp),0.5,6.23,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TApar),0.15,1.60,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TApar),0.2,2.12,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TApar),0.25,2.58,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TApar),0.3,2.96,0.01
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TApar),0.35,3.30,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TApar),0.4,3.49,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TApar),0.45,3.69,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TApar),0.5,3.57,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.0,4.04,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.05,4.11,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.1,4.30,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.15,4.55,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.2,4.88,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.25,5.15,0.04
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.3,5.49,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.35,5.66,0.03
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.4,5.90,0.02
"(z,0,0) x 4pi/(sqrt3 a)",Sigma4(TOpar),0.5,6.11,0.04
"(z,z,0) x 4pi/a",T3(TAperp),0.1,1.83,0.01
"(z,z,0) x 4pi/a",T3(TAperp),0.15,2.79,0.01
"(z,z,0) x 4pi/a",T3(TAperp),0.2,3.61,0.01
"(z,z,0) x 4pi/a",T3(TAperp),0.25,4.32,0.02
"(z,z,0) x 4pi/a",T3(TAperp),0.3,5.00,0.02
"(z,z,0) x 4pi/a",T3(TAperp),0.4,5.86,0.02
"(z,z,0) x 4pi/a",T3(TAperp),0.45,6.16,0.07
"(z,z,0) x 4pi/a",T3(TAperp),0.5,6.23,0.04
"(z,z,0) x 4pi/a",T2(TOperp),0.0,6.91,0.03
"(z,z,0) x 4pi/a",T2(TOperp),0.05,6.87,0.05
"(z,z,0) x 4pi/a",T2(TOperp),0.1,6.85,0.05
"(z,z,0) x 4pi/a",T2(TOperp),0.2,6.41,0.04
"(z,z,0) x 4pi/a",T2(TOperp),0.25,6.08,0.05
"(z,z,0) x 4pi/a",T2(TOperp),0.3,5.67,0.03
"(z,z,0) x 4pi/a",T2(TOperp),0.333,5.35,0.03
"(z,z,0) x 4pi/a",T2(TOperp),0.4,4.68,0.06
"(z,z,0) x 4pi/a",T2(TOperp),0.45,4.19,0.04
"(z,z,0) x 4pi/a",T2(TOperp),0.5,3.97,0.02
''' ),
    'wakabayashi1971_table3.csv' : ( *WAKABAYASHI1971, '''\
# Wakabayashi, Sinha and Spedding, Phys. Rev. B 4 (1971) 2398, Table III
# (p. 2401): force constants (dyn/cm) of the sixth-neighbour modified
# axially symmetric model fitted to the dispersion at 295 K, in the general
# tensor (GTF) and modified axially symmetric (MAS) notation, one row per
# neighbour shell and constant. The symbols are those of the Appendix of
# Sinha et al., Phys. Rev. B 1 (1970) 2430 (not defined in the paper).
neighbor,GTF_symbol,GTF_value_dyn_per_cm,MAS_symbol,MAS_value_dyn_per_cm
1,A1,3421.2,delta1,1999.2
1,B1,-577.2,epsilon1x,-2576.4
1,G1,12641.0,epsilon1z,-2559.9
2,a1,5322.5,alpha2,11793.0
2,b1,11219.0,beta2x,2374.2
2,g1,1525.1,beta2z,1525.1
3,A2,2284.0,delta3,-421.3
3,B2,-4457.5,epsilon3x,2284.0
3,G2,-1222.3,epsilon3z,1981.1
4,a2,-622.7,beta4x,-622.7
4,g2,-609.7,alpha4+beta4z,-609.7
5,A3,1738.6,delta5,99.9
5,B3,2138.4,epsilon5x,539.2
5,G3,111.5,epsilon5z,-648.1
6,a3,-40.5,alpha6,1307.3
6,b3,1266.8,beta6x,-40.5
6,g3,-114.7,beta6z,-114.7
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Sc_sg194.ncmat' )
    fetch.cod_cif( p, 9008514, note = ( 'Wyckoff 1963 (AMCSD 0011192), '
                                        'cited by the file' ) )
    fetch.cod_cif( p, 9010985, note = ( 'Spedding et al. 1956, structure of '
                                        'the file' ) )
    fetch.cod_cif( p, 9011704, note = ( 'Saw et al. 1983, neutron single '
                                        'crystal, measured uij' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 67, note = 'DFT' )
    elif 'mp-67.cif' in p.old:
        p.entries['mp-67.cif'] = p.old['mp-67.cif']
    fetch.exfor( p, [ '10488003', '10687003', '22241010', '20965002',
                      '21280002', '21280003' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
