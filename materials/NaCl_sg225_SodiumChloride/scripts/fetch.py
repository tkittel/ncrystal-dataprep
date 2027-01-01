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
# structures compared (with the two single crystal refinements giving
# displacements, COD 7132177 and 2108652), the phonons of phonondb (its NIMS
# entry, and its files of 2018-04-17, from which the VDOS curves of NCrystal
# 4.4.6 were made, as kept by the WMD group) and of the Materials Project,
# the heat capacity and entropy of NIST-JANAF, total cross sections in EXFOR
# (epithermal points of NaCl, Na and Cl of Koester et al., chlorine of
# Brugger et al. 1956, sodium metal of Joki et al. 1955), and the values
# transcribed from tables of publications.

from ncdataprep import fetch

TABLES = {
    'butt1993_table1_nacl.csv' : ( '10.1107/S0108767392006974', (
        'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993)'
        ' 171' ), '''\
# Butt, Bashir and Khan, Acta Cryst. A49 (1993) 171, Table 1 (p. 172), row
# NaCl: recommended temperature factors at room temperature (293 K), Aa^2,
# weighted means (weights 1/sigma^2) of ten literature values (their
# references 1, 20, 27, 52, 71, 72, 77, 82, 108, 131), with and without
# corrections for thermal diffuse scattering: B of the cation (Na), of the
# anion (Cl), mass weighted mean, and the Debye temperature (K) from it.
compound,B_plus,err_plus,B_minus,err_minus,B_mean,err_mean,theta_K,err_theta_K
NaCl,1.72,0.02,1.41,0.01,1.53,0.02,278,2
''' ),
    'lowndes1969_nacl.csv' : ( '10.1098/rspa.1969.0021', (
        'R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969)'
        ' 473' ), '''\
# Lowndes and Martin, Proc. R. Soc. Lond. A 308 (1969) 473, NaCl: static
# dielectric constant eps0 (Table 2, p. 481, accurate to better than 0.5%),
# transverse optic frequency omega0 (cm^-1) from the transmission minimum of
# thin films (Table 3, p. 482, uncertainty about 0.5%) and eps_inf (Table 6,
# p. 483, from the Sellmeier fits of Table 5 at 4 K and 290 K), and the
# Szigeti charge e*/e (Table 7, p. 484, uncertainty about 1%), at 2 K and
# 290 K.
T_K,eps0,omega_TO_invcm,eps_inf,szigeti
2,5.45,178,2.35,0.76
290,5.90,164,2.33,0.77
''' ),
    'archer1992_table2a.csv' : ( '10.1063/1.555913', (
        'D. G. Archer, J. Phys. Chem. Ref. Data 21 (1992) 1' ), '''\
# Archer 1992, Table 2a (pp. 7-9), block Morrison and Patterson (1956):
# measured Cp (J/(K mol NaCl)), T (K) and the standard error sigma
# assumed by Archer (J/(K mol)), "*" (as printed) for the points left out
# of his fit (242 to 266.5 K).
T_K,Cp_J_per_K_mol,sigma_J_per_K_mol
2.951,0.003222,0.00008
3.405,0.005021,0.00013
3.825,0.007117,0.00013
4.254,0.009594,0.00014
4.531,0.011912,0.00018
4.763,0.013539,0.00021
5.539,0.021548,0.00032
5.539,0.021309,0.00032
6.511,0.034213,0.00050
6.514,0.034585,0.00050
7.456,0.05058,0.00075
7.457,0.05138,0.00075
8.394,0.07280,0.00075
8.395,0.07284,0.00075
9.327,0.10180,0.00100
9.330,0.10108,0.00100
10.291,0.13891,0.00138
10.297,0.13828,0.00138
11.287,0.18715,0.00188
11.295,0.18648,0.00188
12.288,0.24815,0.00247
12.298,0.24539,0.00247
12.460,0.26359,0.00264
12.747,0.28368,0.00285
13.292,0.32618,0.00326
14.326,0.4201,0.00418
15.301,0.5217,0.00523
15.377,0.5318,0.00531
15.727,0.5766,0.00577
16.478,0.6766,0.00678
17.075,0.7523,0.00753
17.534,0.8351,0.00753
18.134,0.9301,0.00920
18.347,0.9795,0.00962
18.525,1.0104,0.01004
19.557,1.2138,0.01213
19.970,1.3008,0.01297
20.573,1.4385,0.01423
20.930,1.5238,0.01506
22.451,1.9230,0.01925
23.754,2.3045,0.02301
24.399,2.5033,0.02510
26.522,3.2329,0.03222
26.861,3.3673,0.03347
29.176,4.289,0.04184
30.076,4.678,0.04184
33.237,6.134,0.06276
34.667,6.841,0.06694
36.292,7.673,0.07531
39.674,9.468,0.09623
43.397,11.510,0.11715
46.860,13.422,0.13389
50.090,15.230,0.15062
52.367,16.477,0.16318
55.588,18.150,0.17991
58.746,19.803,0.19665
61.842,21.297,0.21338
64.911,22.803,0.23012
67.957,24.142,0.24267
71.009,25.447,0.25522
73.046,26.213,0.26359
76.010,27.388,0.27196
78.990,28.556,0.28451
79.065,28.543,0.28451
82.067,29.706,0.29706
84.673,30.585,0.30543
87.324,31.493,0.31380
89.896,32.225,0.32217
92.648,32.941,0.32635
95.573,33.794,0.33472
135.505,41.258,0.33472
138.937,41.685,0.33472
142.509,42.158,0.33472
146.224,42.614,0.33472
150.994,43.179,0.33472
154.626,43.535,0.33472
158.219,44.003,0.33472
161.771,44.359,0.33472
190.225,46.292,0.33472
193.523,46.547,0.33472
196.794,46.698,0.33472
200.048,46.886,0.33472
203.282,47.120,0.33472
206.497,47.262,0.33472
209.696,47.447,0.33472
242.093,48.844,*
245.549,49.003,*
248.990,49.183,*
252.915,49.350,*
256.333,49.497,*
259.737,49.543,*
263.128,49.585,*
266.504,49.718,*
''' ),
    'archer1992_table4.csv' : ( '10.1063/1.555913', (
        'D. G. Archer, J. Phys. Chem. Ref. Data 21 (1992) 1' ), '''\
# Archer 1992, Table 4 (p. 15): Cp (J/(K mol)), S (J/(K mol)) and
# H(T)-H(0 K) (kJ/mol) of NaCl(cr) from the spline fit, at T (K).
T_K,Cp_J_per_K_mol,S_J_per_K_mol,H_kJ_per_mol
20,1.31,.39,.006
40,9.75,3.49,.105
60,20.69,9.55,.411
80,29.14,16.73,.915
100,34.91,23.89,1.559
120,39.08,30.65,2.301
140,42.07,36.91,3.114
160,44.20,42.67,3.978
180,45.74,47.97,4.878
200,46.89,52.85,5.805
220,47.78,57.36,6.752
240,48.52,61.55,7.715
260,49.16,65.46,8.692
280,49.71,69.13,9.681
298.15,50.16,72.27,10.587
300,50.21,72.58,10.680
320,50.65,75.83,11.689
340,51.06,78.91,12.706
360,51.45,81.84,13.731
380,51.82,84.63,14.764
400,52.17,87.30,15.804
420,52.52,89.86,16.851
440,52.87,92.31,17.905
460,53.21,94.66,18.966
480,53.55,96.94,20.033
500,53.88,99.13,21.107
520,54.20,101.25,22.188
540,54.52,103.30,23.275
560,54.83,105.29,24.369
580,55.14,107.22,25.468
600,55.45,109.09,26.574
620,55.76,110.92,27.686
640,56.09,112.69,28.805
660,56.42,114.42,29.930
680,56.77,116.11,31.062
700,57.14,117.76,32.201
720,57.53,119.38,33.347
740,57.95,120.96,34.502
760,58.39,122.51,35.665
780,58.85,124.03,36.838
800,59.35,125.53,38.020
820,59.88,127.00,39.212
840,60.45,128.45,40.415
860,61.04,129.88,41.630
880,61.67,131.29,42.857
900,62.33,132.68,44.097
920,63.01,134.06,45.351
940,63.73,135.42,46.618
960,64.48,136.77,47.900
980,65.25,138.11,49.197
1000,66.06,139.44,50.510
1020,66.89,140.75,51.840
1040,67.76,142.06,53.186
1060,68.65,143.36,54.550
1073.80,69.29,144.25,55.502
''' ),
    'raunio1969_table1.csv' : ( '10.1103/PhysRev.178.1496', (
        'G. Raunio, L. Almqvist and R. Stedman, Phys. Rev. 178 (1969)'
        ' 1496' ), '''\
# Raunio, Almqvist and Stedman 1969, Table I (p. 1497): phonon
# frequencies of NaCl at 80 K (1e13 rad/s) along [100], [110] and [111],
# wave vector xi (2 pi/a) times (1,0,0), (1,1,0) or (1,1,1), one row per
# printed value (empty cells left out). No errors are printed: the caption
# gives about 0.5% or better except for the higher frequencies, the text
# 0.5 to 1% for some LO phonons.
direction,xi,branch,omega
[100],0.2,TA,0.541
[100],0.2,LA,1.14
[100],0.2,TO,3.26
[100],0.2,LO,4.8
[100],0.4,TA,0.999
[100],0.4,LA,2.15
[100],0.4,TO,3.31
[100],0.4,LO,4.32
[100],0.6,TA,1.35
[100],0.6,LA,2.94
[100],0.6,TO,3.34
[100],0.6,LO,3.76
[100],0.7,LA,3.19
[100],0.8,TA,1.54
[100],0.8,LA,2.97
[100],0.8,TO,3.38
[100],0.8,LO,3.46
[100],1.0,TA,1.64
[100],1.0,LA,2.67
[100],1.0,TO,3.39
[100],1.0,LO,3.62
[110],0.1,T1O,3.25
[110],0.2,T1A,0.799
[110],0.2,T2A,1.04
[110],0.2,LA,1.45
[110],0.2,T1O,3.27
[110],0.2,LO,4.82
[110],0.4,T1A,1.53
[110],0.4,T2A,1.93
[110],0.4,LA,2.58
[110],0.4,T1O,3.36
[110],0.4,LO,4.23
[110],0.5,T2A,2.26
[110],0.5,LA,2.96
[110],0.6,T1A,2.24
[110],0.6,T2A,2.25
[110],0.6,LA,3.04
[110],0.6,T1O,3.48
[110],0.6,T2O,2.77
[110],0.6,LO,3.51
[110],0.7,LA,2.71
[110],0.8,T1A,2.56
[110],0.8,T2A,1.82
[110],0.8,LA,2.26
[110],0.8,T1O,3.58
[110],0.8,T2O,3.23
[110],0.8,LO,3.46
[110],0.9,LA,1.81
[110],1.0,T1A,2.68
[110],1.0,T2A,1.64
[110],1.0,LA,1.64
[110],1.0,T1O,3.62
[110],1.0,T2O,3.39
[110],1.0,LO,3.39
[111],0.1,TA,0.584
[111],0.1,LA,0.913
[111],0.1,TO,3.23
[111],0.2,TA,1.12
[111],0.2,LA,1.72
[111],0.2,TO,3.12
[111],0.2,LO,4.73
[111],0.3,TA,1.6
[111],0.3,LA,2.48
[111],0.3,TO,3.0
[111],0.3,LO,4.58
[111],0.4,TA,2.03
[111],0.4,LA,3.09
[111],0.4,TO,2.82
[111],0.5,TA,2.27
[111],0.5,LA,3.36
[111],0.5,TO,2.68
[111],0.5,LO,4.33
''' ),
    'raunio1969_table2.csv' : ( '10.1103/PhysRev.178.1496', (
        'G. Raunio, L. Almqvist and R. Stedman, Phys. Rev. 178 (1969)'
        ' 1496' ), '''\
# Raunio, Almqvist and Stedman 1969, Table II (p. 1499): frequencies of
# zone boundary phonons (and Gamma) of NaCl measured in that work
# (1e13 rad/s) at 300 K and 80 K, with errors (columns "This expt.").
q,branch,omega_300K,err_300K,omega_80K,err_80K
1 0 0,LO,3.51,0.015,3.62,0.015
1 0 0,TO,3.26,0.01,3.39,0.01
1 0 0,LA,2.69,0.015,2.67,0.015
1 0 0,TA,1.61,0.01,1.64,0.01
0.5 0.5 0.5,TO,2.59,0.015,2.68,0.015
0.5 0.5 0.5,LA,3.25,0.015,3.36,0.01
0.5 0.5 0.5,TA,2.19,0.01,2.27,0.01
0 0 0,LO,,,4.98,0.05
0 0 0,TO,,,3.25,0.02
''' ),
    'raunio1969_table3.csv' : ( '10.1103/PhysRev.178.1496', (
        'G. Raunio, L. Almqvist and R. Stedman, Phys. Rev. 178 (1969)'
        ' 1496' ), '''\
# Raunio, Almqvist and Stedman 1969, Table III (p. 1499): frequencies at
# the point W (1, 0.5, 0) of NaCl measured at 80 K (1e13 rad/s, column
# "This expt.").
mode,omega_80K,err
TA,2.267,0.004
LA,2.65,0.01
TO,3.00,0.015
LO,3.51,0.015
''' ),
    'raunio1970_table1.csv' : ( '10.1103/PhysRevB.2.2098', (
        'G. Raunio and S. Rolandson, Phys. Rev. B 2 (1970) 2098' ), '''\
# Raunio and Rolandson 1970, Table I (p. 2100), NaCl columns: shell
# model parameters of models 1, 2 and 3 with their errors, as printed (the
# erratum, Phys. Rev. B 6 (1972) 2511, exchanges A11 with A22 and B11 with
# B22: applied in shellmodel.py). Force constants in e^2/2v (v = 2 r0^3),
# Z, d1, d2 in e, alpha1, alpha2 in 1e-24 cm^3, r0 in Aa (given for model
# 1 only), SE in 1e13 rad/s. Empty: not in the model.
parameter,model1,model1_err,model2,model2_err,model3,model3_err
A12,9.75,0.47,9.77,0.49,11.86,0.49
A11,0.56,0.15,0.56,0.17,,
B11,0.012,0.024,-0.006,0.04,,
A22,,,-0.006,0.15,-0.058,0.18
B22,,,0.004,0.04,0.009,0.033
B'',0.066,0.028,0.055,0.032,0.029,0.034
Z,0.89,0.03,0.89,0.03,1.03,0.03
alpha1,0.29,0.34,0.18,0.32,0.83,0.13
alpha2,2.33,0.13,2.35,0.13,2.81,0.13
d1,-0.030,0.032,-0.031,0.035,-0.015,0.016
d2,0.124,0.014,0.131,0.029,0.192,0.035
r0,2.80,,,,,
SE,0.035,,0.034,,0.039,
chi2,3.00,,2.69,,5.20,
''' ),
    'merisalo1967_table2.csv' : ( '10.1107/S0365110X67004384', (
        'M. Merisalo and T. Paakkari, Acta Cryst. 23 (1967) 1107' ), '''\
# Merisalo and Paakkari 1967, Table 2 (p. 1108): Debye-Waller factors
# (Aa^2) of NaCl at room temperature: B(Na), B(Cl), mass weighted mean M,
# and the reference as printed. Only the first row (that work, X-ray
# powder at 300 K, corrected for thermal diffuse scattering) is used.
B_Na,B_Cl,M,reference
1.84,1.44,1.60,Present work
1.64,1.33,1.45,"Single-crystal, X-rays (Abrahams & Bernstein, 1965)"
1.63,1.42,1.50,"Single-crystal, neutrons (Levy et al., 1963)"
1.29,1.15,1.20,"Polycrystal, X-rays (Vihinen, 1960)"
1.25,1.00,1.10,"Single-crystal, X-rays (Witte & Wolfel, 1955)"
1.25,1.12,1.17,"Single-crystal, X-rays (Renninger, 1952)"
''' ),
    'schmunk1970_table1.csv' : ( '10.1016/0022-3697(70)90294-5', (
        'R. E. Schmunk and D. R. Winder, J. Phys. Chem. Solids 31 (1970)'
        ' 131' ), '''\
# Schmunk and Winder 1970, Table 1 (p. 135): phonon frequencies (1e12 Hz)
# of NaCl at the symmetry points Gamma, X and L measured by inelastic
# neutron scattering at 300 K, with errors, and the values at 80 K of
# Almqvist et al. as they quote them. Empty: not given.
point,mode,nu_300K,err_300K,nu_80K,err_80K
Gamma,TO,4.90,0.10,5.17,0.03
Gamma,LO,7.85,0.20,7.83,0.06
X,LO,5.46,0.12,5.79,0.03
X,TO,5.22,0.10,5.41,0.03
X,LA,4.28,0.08,4.23,0.016
X,TA,2.60,0.07,2.63,0.016
L,LO,6.77,0.20,6.89,0.06
L,TO,,,4.28,0.03
L,LA,5.22,0.10,5.36,0.03
L,TA,3.53,0.08,3.63,0.03
''' ),
    'schmunk1970_table2.csv' : ( '10.1016/0022-3697(70)90294-5', (
        'R. E. Schmunk and D. R. Winder, J. Phys. Chem. Solids 31 (1970)'
        ' 131' ), '''\
# Schmunk and Winder 1970, Table 2 (p. 136): parameters of the models
# fitted to the dispersion at 300 K: I rigid ion (7 parameters), II shell
# model (11), III shell model (14, with gamma, beta(12), beta(21) of Cochran
# et al. for PbTe). Force constants in e^2/2v, Z and d in e, alpha in units
# of v (printed "1/v"), v the volume of the primitive cell. chi: fitting
# error, epsilon (eps_inf) and C11, C12, C44 (1e11 dyn/cm^2) given by the
# models. Empty: not in the model.
parameter,I,II,III
A,6.276,10.264,5.885
B,-0.127,-0.971,-0.734
A',0.750,-0.427,0.106
B',-0.140,0.022,-0.122
A'',0.646,0.597,1.581
B'',-0.003,-0.025,0.241
Z,0.630,0.968,0.664
alpha1,,0.011,0
d1,,-0.035,-0.019
alpha2,,0.058,0.079
d2,,0.194,0.054
gamma,,,-4.191
beta(12),,,10.921
beta(21),,,-1.889
chi,2.82,1.13,0.950
epsilon,1.00,2.19,2.30
C11,5.021,5.149,4.964
C12,1.164,1.164,1.259
C44,1.250,1.371,1.291
''' ),
    'schmunk1970_text.csv' : ( '10.1016/0022-3697(70)90294-5', (
        'R. E. Schmunk and D. R. Winder, J. Phys. Chem. Solids 31 (1970)'
        ' 131' ), '''\
# Schmunk and Winder 1970, text of p. 136: the elastic constants of NaCl at
# room temperature that they fitted (averages of five measured sets, their
# reference 20), with errors, 1e11 dyn/cm^2, and the measured eps_inf they
# compare with.
quantity,value,err
C11,4.94,0.05
C12,1.28,0.05
C44,1.280,0.011
eps_inf,2.31,
''' ),
    'fugate1966_table1.csv' : ( '10.1016/0022-3697(66)90191-0', (
        'R. Q. Fugate and D. E. Schuele, J. Phys. Chem. Solids 27 (1966)'
        ' 493' ), '''\
# Fugate and Schuele 1966, Table 1 (p. 495): lattice constant (Aa), X-ray
# density (g/cm^3) and linear thermal expansion (1e-6/K) of NaCl at 295,
# 77.3 and 4.2 K (the last two from thermal expansion data), length of the
# [110] crystal (mm) and the isothermal bulk modulus (1e11 dyn/cm^2) at
# 295 K.
quantity,T295,T77,T4
a_AA,5.6393,5.5983,5.5953
density_g_per_cm3,2.1644,2.2123,2.2159
expansion_1e-6_per_K,39.9,19.7,0.01
length_110_mm,19.068,18.930,18.920
bulk_isothermal,2.339,,
''' ),
    'fugate1966_table2.csv' : ( '10.1016/0022-3697(66)90191-0', (
        'R. Q. Fugate and D. E. Schuele, J. Phys. Chem. Solids 27 (1966)'
        ' 493' ), '''\
# Fugate and Schuele 1966, Table 2 (p. 496): sound velocities (1e5 cm/s)
# along [110] and adiabatic elastic constants (1e11 dyn/cm^2) of NaCl at
# 77.3 and 4.2 K: longitudinal C'L = (C11+C12+2C44)/2, transverse polarised
# along [1-10] C' = (C11-C12)/2 and along [001] C44, and Bs = (C11+2C12)/3.
# Absolute uncertainty no more than 0.5% (p. 496).
T_K,quantity,CL,Cprime,C44,Bs
77.3,velocity,4.661,3.205,2.457,
77.3,elastic_constant,4.807,2.272,1.335,2.715
4.2,velocity,4.678,3.236,2.457,
4.2,elastic_constant,4.850,2.321,1.337,2.739
''' ),
    'fugate1966_table3.csv' : ( '10.1016/0022-3697(66)90191-0', (
        'R. Q. Fugate and D. E. Schuele, J. Phys. Chem. Solids 27 (1966)'
        ' 493' ), '''\
# Fugate and Schuele 1966, Table 3 (p. 497): C11, C12, C44 and Bs (1e11
# dyn/cm^2) of NaCl at 4.2 K, this work (Authors) and as quoted from Lewis
# et al. and Overton and Swim.
investigator,C11,C12,C44,Bs
Authors,5.834,1.192,1.337,2.739
Lewis et al.,5.733,1.123,1.331,2.660
Overton and Swim,5.750,0.986,1.327,2.574
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, doi = doi, url = f'https://doi.org/{doi}',
               terms = 'publication-values',
               note = 'values transcribed from the text'
               if fn.endswith( '_text.csv' )
               else 'values transcribed from the table' ).write_text( text )

def phonondb_2018( p, name, note ):
    # The files of an entry of phonondb of 2018-04-17 (VASP inputs,
    # FORCE_SETS, BORN), as archived in https://github.com/WMD-group/phonondb.
    fn = f'materials-id-{name}.tar.lzma'
    url = ( 'https://raw.githubusercontent.com/WMD-group/phonondb/HEAD/'
            f'phonon_db_tarred/{fn}' )
    p.add( f'phonondb_2018_{fn}', origin = (
        'phonondb (A. Togo), version 2018-04-17, as archived by the WMD group'
        ' (Imperial College London)' ), url = url, terms = 'CC-BY-4.0',
           licence_stated_at = 'https://github.com/WMD-group/phonondb',
           note = note ).write_bytes( fetch.download( url ) )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'NaCl_sg225_SodiumChloride.ncmat' )
    fetch.cod_cif( p, 9003308, note = ( 'Walker et al. 2004, at 25C, cited by'
                                        ' the data file' ) )
    fetch.cod_cif( p, 9008678, note = 'Wyckoff 1963, a=5.64056' )
    fetch.cod_cif( p, 9006374, note = ( 'Wang and Reeber 1996, at 300 K' ) )
    fetch.cod_cif( p, 1000041, note = ( 'Abrahams and Bernstein 1965, single'
                                        ' crystal X-ray' ) )
    fetch.cod_cif( p, 7132177, note = ( 'Mettler et al. 2023, single crystal'
                                        ' X-ray at 295 K, with Uiso' ) )
    fetch.cod_cif( p, 2108652, note = ( 'Tsirelson and Stash 2020, single'
                                        ' crystal X-ray, with Uiso' ) )
    fetch.phonondb( p, 22862, '73f13b8a-e94f-433c-8457-02c6a9ddfaac',
                    note = 'VDOS of a candidate' )
    phonondb_2018( p, '22862-nacl-fm-3m-225', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.mp_cif( p, 22862, note = 'DFT structure, cited by the data file' )
    fetch.mp_force_constants( p, 22862, note = 'VDOS of a candidate' )
    fetch.mp_born( p, 22862 )
    fetch.janaf( p, 'Cl-053', note = ( 'Cp and S of crystalline NaCl, per mol'
                                       ' of NaCl' ) )
    fetch.exfor( p, [ '21660012', '21660017' ], note = (
        'Koester et al. 1979, total cross section of NaCl powder, and of Na'
        ' from it' ) )
    fetch.exfor( p, [ '20759002' ], note = (
        'Koester et al. 1977, total cross section of Cl from NaCl powder' ) )
    fetch.exfor( p, [ '11317003' ], note = (
        'Brugger et al. 1956, total cross section of chlorine, to check the'
        ' Cl data of NCrystal' ) )
    fetch.exfor( p, [ '11443002' ], note = (
        'Joki et al. 1955, total cross section of sodium metal, to check the'
        ' Na data of NCrystal' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
