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
# structures compared, the total cross sections of EXFOR shown in the
# README, and the values transcribed from tables of publications (heat
# capacity of Jennings et al. 1960 and of Cetas et al. 1969, the evaluation of
# Arblaster 2013, electronic heat capacity coefficient and Debye temperature
# of Tsang et al. 1985, Born-von Karman force constants of Wakabayashi et
# al. 1982). NIST-JANAF has no Y, and the Materials Project no phonons of Y.
# input/materialsproject.md (search across materials) is kept, as is
# mp-112.cif when no Materials Project API key is set.

import os

from ncdataprep import fetch

JENNINGS = ( '10.1063/1.1731516', (
    'L. D. Jennings, R. E. Miller and F. H. Spedding, J. Chem. Phys. 33'
    ' (1960) 1849' ) )
TSANG = ( '10.1103/PhysRevB.31.235', (
    'T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome, Phys.'
    ' Rev. B 31 (1985) 235, erratum Phys. Rev. B 31 (1985) 6095' ) )

ARBLASTER = ( '10.1016/B978-0-444-59536-2.00005-2', (
    'J. W. Arblaster, Handbook on the Physics and Chemistry of Rare Earths'
    ' 43 (2013) 321' ) )
CETAS = ( '10.1103/PhysRev.182.679', (
    'T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 (1969)'
    ' 679' ) )

WAKABAYASHI = ( '10.1103/PhysRevB.25.5122', (
    'N. Wakabayashi, R. H. Scherm and H. G. Smith, Phys. Rev. B 25 (1982)'
    ' 5122' ) )

SINHA = ( '10.1103/PhysRevB.1.2430', (
    'S. K. Sinha, T. O. Brun, L. D. Muhlestein and J. Sakurai,'
    ' Phys. Rev. B 1 (1970) 2430' ) )

# Tables of publications, transcribed (all rows, digits as printed).

TABLES = {
    'jennings1960_table1.csv' : ( *JENNINGS, '''\
# Jennings, Miller and Spedding, J. Chem. Phys. 33 (1960) 1849, Table I (p.
# 1850): smoothed thermodynamic functions of yttrium, J/(K g-atom), from
# smooth curves through the measured points (not printed, deposited as ADI
# Document No. 6320), extrapolated below about 13 K, corrected for 0.44% Ta
# and 0.97% yttrium oxyfluoride (net 0 to 0.6% of Cp, the oxyfluoride
# estimated). Sample: 214.79 g, up to about 0.5% of Dy, Gd, Ca, Mg and Cr
# (not corrected). Stated (p. 1851): Cp error not above about 0.3% above 30
# K, precision 2% at 15 K, 0.3% at 20 K and 350 K, entropy at room
# temperature within 0.25 J/(K g-atom). The abstract gives the Debye
# temperature reproducing the lattice entropy near room temperature, 213.7
# K, and gamma = 85e-4 J/(K^2 g-atom), chosen so that the lattice curves of
# La, Lu and Y coincide (not measured at low temperatures). The printed
# -(F-H0)/T at 200 K (17.057) and 300 K (24.640) are not S - (H-H0)/T
# (17.047 and 24.600): suspected misprints.
T_K,Cp,S,H_H0_over_T,minus_F_H0_over_T
5,0.06,0.064,0.026,0.038
10,0.23,0.150,0.081,0.069
15,0.79,0.322,0.197,0.125
20,1.89,0.693,0.476,0.217
30,5.29,2.063,1.479,0.584
40,8.95,4.121,2.892,1.229
50,12.19,6.478,4.439,2.039
60,14.80,8.953,5.965,2.988
70,16.84,11.398,7.379,4.019
80,18.43,13.757,8.664,5.093
90,19.71,16.006,9.822,6.184
100,20.71,18.136,10.862,7.274
120,22.14,22.054,12.631,9.423
140,23.17,25.541,14.065,11.476
160,23.98,28.686,15.255,13.431
180,24.63,31.547,16.259,15.288
200,25.10,34.169,17.122,17.057
220,25.46,36.577,17.862,18.715
240,25.78,38.805,18.508,20.297
260,26.05,40.880,19.079,21.801
273.15,26.24,42.169,19.422,22.747
280,26.31,42.820,19.587,23.233
298.15,26.52,44.476,20.005,24.471
300,26.54,44.643,20.043,24.640
320,26.74,46.362,20.455,25.907
340,26.92,47.989,20.830,27.159
''' ),
    'tsang1985_table7.csv' : ( *TSANG, '''\
# Tsang, Gschneidner, Schmidt and Thome, Phys. Rev. B 31 (1985) 235, Table
# VII (p. 239): electronic heat capacity coefficient gamma (mJ/(K^2 mol))
# and Debye temperature at 0 K (K) of electrotransport purified yttrium
# (this study, fit C/T = gamma + beta T^2, 1 to 20 K), then the other
# results listed there (reference numbers of the publication, a: from
# elastic constants, b: from neutron scattering). Estimated error limit of
# the intrinsic values +-2% (p. 243). Electron-phonon coupling (p. 242):
# the recommended enhancement factors of yttrium are lambda_total = 0.74
# and lambda_spin = 0.44, with lambda_e-ph = 0.30 (gamma = gamma_0 (1 +
# lambda_total)).
block,gamma_mJ_per_K2_mol,theta_D_K,reference
this study,7.878+-0.004,244.4+-0.5,this study
other,8.2+-0.1,248+-3,23
other,8.75+-1,276,24
other,9.4,232,25
other,10.5,330,26
other,10,235,27
other,10.2,300+-10,15
other,,258 (a),28
other,,245 (b),29
''' ),
    'arblaster2013_table20.csv' : ( *ARBLASTER, '''\
# J. W. Arblaster, "Selected values of the thermodynamic properties of
# scandium, yttrium, and the lanthanide elements", Handbook on the Physics
# and Chemistry of Rare Earths 43 (2013) 321, Table 20 (pp. 349-350):
# selected low temperature values of yttrium, 5 to 298.15 K, Cp, S and
# -(G-H0)/T in J/(K mol), H-H0 in J/mol. An evaluation, based on the heat
# capacities of Tsang et al. 1985 and Berezovskii et al. 1989 (8 to 296 K,
# p. 342), with gamma = 7.851 mJ/(K^2 mol) and the Debye temperature at 0 K
# 244.1 K (Table 12, p. 342, Tsang et al. revised). Totals: the electronic
# part is included.
T_K,Cp,H_H0,S,minus_G_H0_over_T
5,0.0561,0.119,0.0448,0.0210
10,0.232,0.752,0.126,0.0508
15,0.769,3.035,0.304,0.102
20,1.891,9.418,0.664,0.193
25,3.502,22.81,1.254,0.342
30,5.314,44.78,2.051,0.558
35,7.220,76.11,3.013,0.838
40,9.098,116.9,4.100,1.177
45,10.860,166.9,5.275,1.566
50,12.457,225.3,6.503,1.998
60,15.131,363.7,9.021,2.959
70,17.230,526.0,11.517,4.004
80,18.827,706.7,13.928,5.095
90,20.035,901.2,16.218,6.205
100,20.995,1107,18.380,7.315
110,21.785,1321,20.420,8.415
120,22.445,1542,22.344,9.496
130,22.988,1769,24.163,10.555
140,23.425,2001,25.883,11.589
150,23.786,2237,27.512,12.597
160,24.131,2477,29.058,13.578
170,24.421,2720,30.530,14.532
180,24.673,2965,31.933,15.460
190,24.887,3213,33.273,16.362
200,25.070,3463,34.554,17.240
210,25.233,3714,35.781,18.094
220,25.391,3967,36.959,18.925
230,25.549,4222,38.091,19.734
240,25.695,4478,39.181,20.522
250,25.829,4736,40.233,21.289
260,25.950,4995,41.249,22.037
270,26.058,5255,42.230,22.767
280,26.152,5516,43.179,23.479
290,26.232,5778,44.099,24.175
298.15,26.287,5992,44.826,24.729
''' ),
    'cetas1969_table7.csv' : ( *CETAS, '''\
# T. C. Cetas, J. C. Holste and C. A. Swenson, "Heat capacities from 1 to
# 30 K of Zn, Cd, Sn, Bi, and Y", Phys. Rev. 182 (1969) 679, Table VII (p.
# 684): coefficients of C = a_-2 T^-2 + sum a_n T^n for yttrium, C in mJ/(K
# mol). The first fit (4 to 10 K) gives Theta0 = 276(3) K, the second forces
# a3 to the Debye temperature at 0 K from elastic constants, 256 K (footnote
# d, their Refs. 31 and 32). The row label 10^6 x a6 is as printed (the text
# says T^7 term). Sample (Table I): 99.5% Y with magnetic impurities.
coefficient,graphical_2.3_4.2K,first_fit_4_10K,second_fit_4_10K,Montgomery_and_Pells,Morin_and_Maita
a_-2,7.4+-0.5,7.4+-1,28.5+-3,,
a1,8.78+-0.02,8.748,8.180,10.1,10
a3,,0.0925,0.1159 (d),0.072,0.150
10^4 x a5,,4.917,1.471,,
10^6 x a6,,,1.686,,
rms deviation,,0.15%,0.25%,,
Theta0 (K),,276+-3,256 (d),300+-10,235
''' ),
    'cetas1969_table8.csv' : ( *CETAS, '''\
# T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 (1969) 679,
# Table VIII (p. 684): smoothed Cp (mJ/(K mol)) and equivalent Debye
# temperature (K, from Cp - a1 T) of yttrium for the first (Theta0 = 276 K)
# and second (Theta0 = 256 K) analysis of Table VII, 1 to 26 K. Cp excludes
# the anomalous (magnetic impurity) contribution and includes the electronic
# part. Below 4 K extrapolations omitting the anomaly. Stated accuracy about
# 0.5% (p. 679).
T_K,first_Cp,first_Theta,second_Cp,second_Theta
1.0,8.841,275.5,8.295,255.9
2.0,18.25,274.1,17.29,255.5
3.0,28.86,271.7,27.71,254.9
4.0,41.42,268.6,40.31,254.0
5.0,56.84,264.7,55.97,252.6
6.0,76.29,260.3,75.72,250.7
7.0,101.2,255.5,100.9,248.2
8.0,133.5,250.3,133.1,245.0
9.0,175.2,244.9,174.9,241.0
10.0,229.2,239.4,229.3,236.2
11.0,297.6,234.3,297.6,231.9
12.0,383.4,229.4,383.4,227.6
13.0,489.0,224.9,489.0,223.5
14.0,616.4,221.0,616.4,219.9
15.0,766.9,217.7,766.9,216.7
16.0,941.2,214.8,941.2,214.0
17.0,1139,212.5,1139,211.8
18.0,1360,210.7,1360,210.1
19.0,1602,209.2,1602,208.7
20.0,1864,208.1,1864,207.7
21.0,2146,207.3,2146,206.9
22.0,2445,206.7,2445,206.2
23.0,2761,206.2,2761,205.8
24.0,3091,205.8,3091,205.4
25.0,3433,205.6,3433,205.2
26.0,3784,205.5,3784,205.1
''' ),
    'wakabayashi1982_table5.csv' : ( *WAKABAYASHI, '''\
# N. Wakabayashi, R. H. Scherm and H. G. Smith, "Lattice dynamics of Ti,
# Co, Tc, and other hcp transition metals", Phys. Rev. B 25 (1982) 5122,
# Table V (p. 5129), column Y: force constants (dyn/cm) of the
# third-neighbour Born-von Karman model refitted to the dispersion of
# Sinha, Brun, Muhlestein and Sakurai, Phys. Rev. B 1 (1970) 2430 (footnote
# a: Born-von Karman parameters only, no charge fluctuation terms).
# Matrices of Table II (p. 5125), in a frame with z along c, y along the
# lattice vector (0, a, 0) and x towards the first neighbours: neighbour 1
# at (a/sqrt3, 0, c/2) [[alpha1, 0, delta1], [0, beta1, 0], [delta1, 0,
# gamma1]], 2 at (0, a, 0) [[alpha2, epsilon2, 0], [-epsilon2, beta2, 0],
# [0, 0, gamma2]], 3 at (-2a/sqrt3, 0, c/2) as 1 with alpha3, beta3, gamma3,
# delta3. epsilon2 is blank for Y (not determinable without the T1 and
# T4 branches, p. 5128), delta1 and delta3 are not listed (not determinable
# from data along the symmetry directions, p. 5128). No uncertainties.
constant,dyn_per_cm
alpha1,8355.8
beta1,0.3
gamma1,11188.7
alpha2,2824.3
beta2,12691.5
gamma2,900.2
alpha3,-9.9
beta3,-1236.0
gamma3,-921.0
''' ),
    'sinha1970_table1.csv' : ( *SINHA, '''\
# Sinha, Brun, Muhlestein and Sakurai, Phys. Rev. B 1 (1970) 2430, Table I
# (p. 2434): phonon frequencies (THz) of yttrium at 295 K with their
# errors, measured by inelastic neutron scattering (triple axis, constant
# Q) on a strain annealed single crystal of about 4 cm3, along (0,0,z) in
# units of 2pi/c, (z,0,0) in units of 4pi/(sqrt3 a) and (z,z,0) in units
# of 4pi/a (z printed zeta), branches as printed (perp: polarised along c,
# par: in the basal plane). All 91 rows, block by block.
q,branch,zeta,nu_THz,sd_THz
"(0,0,z)2pi/c",Delta1(LA),0.2,1.37,0.02
"(0,0,z)2pi/c",Delta1(LA),0.225,1.54,0.02
"(0,0,z)2pi/c",Delta1(LA),0.25,1.71,0.02
"(0,0,z)2pi/c",Delta1(LA),0.275,1.90,0.02
"(0,0,z)2pi/c",Delta1(LA),0.3,2.05,0.02
"(0,0,z)2pi/c",Delta1(LA),0.325,2.21,0.02
"(0,0,z)2pi/c",Delta1(LA),0.35,2.35,0.02
"(0,0,z)2pi/c",Delta1(LA),0.375,2.52,0.02
"(0,0,z)2pi/c",Delta1(LA),0.4,2.66,0.02
"(0,0,z)2pi/c",Delta1(LA),0.425,2.82,0.03
"(0,0,z)2pi/c",Delta1(LA),0.45,2.96,0.03
"(0,0,z)2pi/c",Delta1(LA),0.475,3.05,0.03
"(0,0,z)2pi/c",Delta1(LA),0.5,3.20,0.04
"(0,0,z)2pi/c",Delta2(LO),0.0,4.64,0.05
"(0,0,z)2pi/c",Delta2(LO),0.05,4.65,0.06
"(0,0,z)2pi/c",Delta2(LO),0.1,4.60,0.05
"(0,0,z)2pi/c",Delta2(LO),0.2,4.40,0.05
"(0,0,z)2pi/c",Delta2(LO),0.225,4.27,0.05
"(0,0,z)2pi/c",Delta2(LO),0.25,4.28,0.05
"(0,0,z)2pi/c",Delta2(LO),0.275,4.24,0.04
"(0,0,z)2pi/c",Delta2(LO),0.3,4.10,0.05
"(0,0,z)2pi/c",Delta2(LO),0.325,4.07,0.05
"(0,0,z)2pi/c",Delta2(LO),0.35,3.88,0.04
"(0,0,z)2pi/c",Delta2(LO),0.375,3.79,0.03
"(0,0,z)2pi/c",Delta2(LO),0.4,3.84,0.04
"(0,0,z)2pi/c",Delta2(LO),0.45,3.66,0.02
"(0,0,z)2pi/c",Delta2(LO),0.475,3.42,0.03
"(0,0,z)2pi/c",Delta5(TA),0.25,0.95,0.02
"(0,0,z)2pi/c",Delta5(TA),0.275,1.05,0.02
"(0,0,z)2pi/c",Delta5(TA),0.4,1.67,0.04
"(0,0,z)2pi/c",Delta5(TA),0.425,1.80,0.05
"(0,0,z)2pi/c",Delta6(TO),0.0,2.68,0.03
"(0,0,z)2pi/c",Delta6(TO),0.1,2.69,0.02
"(0,0,z)2pi/c",Delta6(TO),0.2,2.48,0.03
"(0,0,z)2pi/c",Delta6(TO),0.25,2.47,0.03
"(0,0,z)2pi/c",Delta6(TO),0.3,2.27,0.05
"(0,0,z)2pi/c",Delta6(TO),0.35,2.23,0.05
"(0,0,z)2pi/c",Delta6(TO),0.4,2.20,0.02
"(0,0,z)2pi/c",Delta6(TO),0.5,1.96,0.02
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.1,1.19,0.02
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.15,1.93,0.05
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.2,2.48,0.06
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.25,3.19,0.06
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.3,3.45,0.06
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.35,3.80,0.05
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.4,3.83,0.04
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.45,3.91,0.04
"(z,0,0)4pi/sqrt3 a",Sigma1(LA),0.5,4.02,0.05
"(z,0,0)4pi/sqrt3 a",Sigma3(TOperp),0.0,4.64,0.05
"(z,0,0)4pi/sqrt3 a",Sigma3(TOperp),0.1,4.65,0.06
"(z,0,0)4pi/sqrt3 a",Sigma3(TOperp),0.2,4.58,0.06
"(z,0,0)4pi/sqrt3 a",Sigma3(TOperp),0.3,4.42,0.04
"(z,0,0)4pi/sqrt3 a",Sigma3(TOperp),0.4,4.28,0.04
"(z,0,0)4pi/sqrt3 a",Sigma3(TOperp),0.5,4.14,0.04
"(z,0,0)4pi/sqrt3 a",Sigma3(TAperp),0.3,2.25,0.05
"(z,0,0)4pi/sqrt3 a",Sigma3(TAperp),0.4,2.45,0.03
"(z,0,0)4pi/sqrt3 a",Sigma3(TAperp),0.5,2.67,0.04
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.0,2.68,0.03
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.05,2.71,0.05
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.075,2.86,0.03
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.1,2.94,0.02
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.125,3.12,0.03
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.15,3.23,0.05
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.175,3.33,0.03
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.2,3.53,0.05
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.225,3.66,0.04
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.25,3.72,0.08
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.275,3.83,0.04
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.3,3.78,0.05
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.35,3.99,0.05
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.4,4.08,0.05
"(z,0,0)4pi/sqrt3 a",Sigma1(LO),0.45,4.10,0.05
"(z,0,0)4pi/sqrt3 a",Sigma4(TApar),0.3,2.03,0.02
"(z,0,0)4pi/sqrt3 a",Sigma4(TApar),0.4,2.29,0.03
"(z,0,0)4pi/sqrt3 a",Sigma4(TApar),0.5,2.30,0.05
"(z,0,0)4pi/sqrt3 a",Sigma4(TOpar),0.3,3.53,0.04
"(z,0,0)4pi/sqrt3 a",Sigma4(TOpar),0.4,3.90,0.05
"(z,0,0)4pi/sqrt3 a",Sigma4(TOpar),0.5,4.04,0.05
"(z,z,0)4pi/a",T3(TAperp),0.2,2.36,0.02
"(z,z,0)4pi/a",T3(TAperp),0.302,3.19,0.02
"(z,z,0)4pi/a",T3(TAperp),0.406,3.73,0.03
"(z,z,0)4pi/a",T3(TAperp),0.5,4.14,0.04
"(z,z,0)4pi/a",T2(TOperp),0.0,4.64,0.05
"(z,z,0)4pi/a",T2(TOperp),0.1,4.53,0.05
"(z,z,0)4pi/a",T2(TOperp),0.2,4.31,0.03
"(z,z,0)4pi/a",T2(TOperp),0.25,4.06,0.02
"(z,z,0)4pi/a",T2(TOperp),0.3,3.69,0.02
"(z,z,0)4pi/a",T2(TOperp),0.333,3.43,0.02
"(z,z,0)4pi/a",T2(TOperp),0.36,3.25,0.02
"(z,z,0)4pi/a",T2(TOperp),0.4,2.91,0.02
"(z,z,0)4pi/a",T2(TOperp),0.5,2.67,0.04
''' ),
    'sinha1970_table3.csv' : ( *SINHA, '''\
# Sinha, Brun, Muhlestein and Sakurai, Phys. Rev. B 1 (1970) 2430, Table
# III (p. 2436): force constants (dyn/cm) of the sixth-neighbour modified
# axially symmetric model fitted to the dispersion at 295 K, in the general
# tensor (GTF) and the modified axially symmetric (MAS) notation of the
# Appendix (pp. 2440-2441), one row per neighbour shell and constant. G3 is
# printed -290.9 with a subscript 5.
neighbor,GTF_symbol,GTF_value_dyn_per_cm,MAS_symbol,MAS_value_dyn_per_cm
1,A1,4513.1,delta1,2047.2
1,B1,418.8,eps1x,-1628.4
1,G1,11518.7,eps1z,-3640.7
2,a1,3986.7,alpha2,10124.0
2,b1,9048.7,beta2x,1455.7
2,g1,510.36,beta2z,510.36
3,A2,1211.5,delta3,-273.15
3,B2,-3159.0,eps3x,1211.5
3,G2,-512.16,eps3z,1510.6
4,a2,-178.3,beta4x,-178.3
4,g2,-83.0,alpha4+beta4z,-83.0
5,A3,928.0,delta5,39.31
5,B3,1085.2,eps5x,456.3
5,G3,-290.95,eps5z,-582.0
6,a3,-93.00,alpha6,1855.9
6,b3,1762.9,beta6x,-93.00
6,g3,592.7,beta6z,592.7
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
    fetch.upstream_ncmat( p, 'Y_sg194.ncmat' )
    fetch.cod_cif( p, 9008521, note = ( 'Wyckoff 1963 (AMCSD 0011199), '
                                        'cited by the file' ) )
    fetch.cod_cif( p, 9010984, note = ( 'Spedding et al. 1956, structure of '
                                        'the file' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 112, note = 'DFT' )
    elif 'mp-112.cif' in p.old:
        p.entries['mp-112.cif'] = p.old['mp-112.cif']
    fetch.exfor( p, [ '11886007', '21842022', '11788005', '11634004' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
