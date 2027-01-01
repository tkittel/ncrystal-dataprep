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
# structures compared, the heat capacity from the NIST-JANAF tables and the
# total cross sections of Joki et al. 1955 from EXFOR, and tables of
# publications (transcribed as printed, in CSV files). phonondb has no
# phonons of K, those of the Materials Project are not used (see README.md).

from ncdataprep import fetch

BEDNARZ = ( '10.1107/S0567739482000023',
            'B. Bednarz and D. W. Field, Acta Cryst. A38 (1982) 3' )

COWLEY = ( '10.1103/PhysRev.150.487',
           'R. A. Cowley, A. D. B. Woods and G. Dolling, Phys. Rev. 150 '
           '(1966) 487' )

LB = ( '10.1007/b19988',
       'H. R. Schober and P. H. Dederichs, Landolt-Boernstein III/13a '
       '(Springer, 1981) 1' )

SCHOUTEN = ( '10.1103/PhysRevB.10.2175',
             'D. R. Schouten and C. A. Swenson, Phys. Rev. B 10 (1974) 2175' )

TABLES = {
    'bednarz1982_table2.csv' : ( *BEDNARZ, '''\
# Bednarz and Field, Acta Cryst. A38 (1982) 3, Table 2 (p. 7): parameters
# of the one-particle potential refined from the X-ray intensities of
# crystal 1 (207 to 308K), models 1 to 4 (gamma_G fixed at 1.34 or
# refined, gamma fixed at 0 or refined). alpha in eV/nm^2, gamma and delta
# in eV/nm^4, u_rms (3D) at 293K in nm, R and R' in %. The authors judge
# model 2 the best (p. 9). Columns: quantity, value and error per model,
# unsure (0: read without doubt).
quantity,model1,model1_sd,model2,model2_sd,model3,model3_sd,model4,model4_sd,unsure
gamma_G,1.34,,1.34,,1.80,,1.80,,0
alpha_0 (eV nm^-2),18.7,0.1,19.2,0.1,20.6,0.1,20.6,0.1,0
gamma (eV nm^-4),0.0,,-39,6,0.0,,0,5,0
delta (eV nm^-4),37,10,36,10,38,8,38,8,0
k_s,9540,300,10290,600,8980,200,8980,500,0
R (%),5.96,,5.29,,4.76,,4.76,,0
R' (%),6.62,,5.92,,5.52,,5.52,,0
alpha_293 (eV nm^-2),15.0,0.1,15.4,0.1,15.2,0.1,15.2,0.1,0
u_rms at 293 K (nm),0.0710,0.0002,0.0729,0.0006,0.0706,0.0002,0.0706,0.0002,0
r,1.667,,1.704,0.003,1.667,,1.667,0.003,0
''' ),
    'bednarz1982_table3.csv' : ( *BEDNARZ, '''\
# Bednarz and Field, Acta Cryst. A38 (1982) 3, Table 3 (p. 7): as Table 2,
# for crystal 2 (297 to 337K, absolute scale measured).
quantity,model1,model1_sd,model2,model2_sd,model3,model3_sd,model4,model4_sd,unsure
gamma_G,1.34,,1.34,,1.93,,1.93,,0
alpha_0 (eV nm^-2),18.6,0.1,18.4,0.1,21.0,0.1,21.0,0.1,0
gamma (eV nm^-4),0.0,,-51,8,0.0,,-22,8,0
delta (eV nm^-4),49,5,45,4,49,4,47,4,0
k_s,4040,120,5680,500,4050,100,4660,400,0
R (%),5.12,,4.04,,4.08,,3.86,,0
R' (%),9.47,,8.93,,8.90,,8.82,,0
alpha_293 (eV nm^-2),14.9,0.1,14.8,0.1,15.1,0.1,15.1,0.1,0
u_rms at 293 K (nm),0.0712,0.0002,0.0753,0.0008,0.0708,0.0002,0.0725,0.0011,0
r,1.667,,1.710,0.004,1.667,,1.691,0.001,0
''' ),
    'bednarz1982_text_values.csv' : ( *BEDNARZ, '''\
# Bednarz and Field, Acta Cryst. A38 (1982) 3, values stated in the text
# (abstract, p. 3, and p. 9). B is the harmonic B = 8 pi^2 <u^2>/3 of the
# mean alpha at 293K, the same as kT/alpha (0.1318 nm^2). The u_rms of the
# abstract does not match it (it would give 0.145 nm^2): it is the mean of
# the model 2 values of Tables 2 and 3, with the anharmonic term gamma.
quantity,value,sd,unit,page,unsure
gamma (average of two crystals),-45,5,eV nm^-4,3,0
delta (average of two crystals),41,5,eV nm^-4,3,0
alpha at 293 K (average),15.1,0.3,eV nm^-2,3,0
u_rms at 293 K,0.0741,0.0012,nm,3,0
B (harmonic),0.132,0.003,nm^2,9,0
Debye temperature (X-ray),81,1,K,9,0
''' ),
    'cowley1966_table1.csv' : ( *COWLEY, '''\
# Cowley, Woods and Dolling, Phys. Rev. 150 (1966) 487, Table I (p. 488):
# phonon frequencies of potassium measured by inelastic neutron scattering
# at 9K, in 10^12 cps (THz), with errors. The caption gives the reduced
# wave vector zeta "in units of (a/2pi)": read as 2pi/a (a the cubic
# cell), as in Fig. 1. q = (0,0,zeta), (zeta,zeta,zeta), (1/2,1/2,zeta),
# (zeta,zeta,0) or (zeta,zeta,1) in units of 2pi/a (column xi). Branch
# labels as printed (Lambda3_F3 is one column, F1 continues Lambda1 beyond
# zeta = 0.5). Digits printed as subscript 5 are written as a third
# decimal (0.02 with subscript 5 as 0.025). Entries printed as ... are
# left out. Columns: direction, xi, branch, frequency and error, unsure (0:
# read without doubt).
direction,xi,branch,nu_1e12cps,err_1e12cps,unsure
[00zeta],0.15,Delta1,0.66,0.04,0
[00zeta],0.20,Delta1,0.89,0.025,0
[00zeta],0.25,Delta1,1.08,0.05,0
[00zeta],0.30,Delta1,1.21,0.03,0
[00zeta],0.35,Delta1,1.35,0.04,0
[00zeta],0.40,Delta1,1.53,0.03,0
[00zeta],0.45,Delta1,1.63,0.03,0
[00zeta],0.50,Delta1,1.74,0.035,0
[00zeta],0.55,Delta1,1.81,0.04,0
[00zeta],0.60,Delta1,1.89,0.03,0
[00zeta],0.65,Delta1,1.96,0.06,0
[00zeta],0.70,Delta1,1.965,0.04,0
[00zeta],0.75,Delta1,2.085,0.03,0
[00zeta],0.80,Delta1,2.11,0.025,0
[00zeta],0.85,Delta1,2.15,0.03,0
[00zeta],0.90,Delta1,2.19,0.025,0
[00zeta],0.95,Delta1,2.21,0.025,0
[00zeta],1.00,Delta1,2.21,0.02,0
[00zeta],0.15,Delta5,0.52,0.03,0
[00zeta],0.20,Delta5,0.68,0.025,0
[00zeta],0.25,Delta5,0.82,0.03,0
[00zeta],0.30,Delta5,0.99,0.02,0
[00zeta],0.35,Delta5,1.15,0.03,0
[00zeta],0.40,Delta5,1.28,0.025,0
[00zeta],0.45,Delta5,1.44,0.03,0
[00zeta],0.50,Delta5,1.57,0.02,0
[00zeta],0.55,Delta5,1.69,0.02,0
[00zeta],0.60,Delta5,1.79,0.025,0
[00zeta],0.65,Delta5,1.89,0.02,0
[00zeta],0.70,Delta5,1.99,0.02,0
[00zeta],0.75,Delta5,2.07,0.03,0
[00zeta],0.80,Delta5,2.11,0.025,0
[00zeta],0.85,Delta5,2.19,0.04,0
[00zeta],0.90,Delta5,2.20,0.03,0
[00zeta],0.95,Delta5,2.21,0.04,0
[zetazetazeta],0.20,Lambda3_F3,0.77,0.05,0
[zetazetazeta],0.25,Lambda3_F3,1.00,0.06,0
[zetazetazeta],0.30,Lambda3_F3,1.20,0.06,0
[zetazetazeta],0.40,Lambda3_F3,1.53,0.05,0
[zetazetazeta],0.45,Lambda3_F3,1.68,0.04,0
[zetazetazeta],0.50,Lambda3_F3,1.785,0.02,0
[zetazetazeta],0.55,Lambda3_F3,1.91,0.04,0
[zetazetazeta],0.60,Lambda3_F3,2.00,0.04,0
[zetazetazeta],0.65,Lambda3_F3,2.05,0.06,0
[zetazetazeta],0.70,Lambda3_F3,2.09,0.03,0
[zetazetazeta],0.75,Lambda3_F3,2.12,0.04,0
[zetazetazeta],0.80,Lambda3_F3,2.16,0.03,0
[zetazetazeta],0.85,Lambda3_F3,2.19,0.03,0
[zetazetazeta],0.90,Lambda3_F3,2.18,0.025,0
[zetazetazeta],0.95,Lambda3_F3,2.22,0.03,0
[1/2 1/2 zeta],0.10,D1,1.52,0.04,0
[1/2 1/2 zeta],0.20,D1,1.62,0.04,0
[1/2 1/2 zeta],0.30,D1,1.69,0.04,0
[1/2 1/2 zeta],0.40,D1,1.72,0.04,0
[1/2 1/2 zeta],0.10,D3,2.35,0.06,0
[1/2 1/2 zeta],0.20,D3,2.30,0.035,0
[1/2 1/2 zeta],0.30,D3,2.20,0.05,0
[1/2 1/2 zeta],0.40,D3,2.01,0.04,0
[1/2 1/2 zeta],0.10,D4,0.70,0.03,0
[1/2 1/2 zeta],0.20,D4,0.97,0.03,0
[1/2 1/2 zeta],0.30,D4,1.27,0.03,0
[1/2 1/2 zeta],0.40,D4,1.55,0.04,0
[zetazeta0],0.10,Sigma1,0.74,0.02,0
[zetazeta0],0.15,Sigma1,1.08,0.03,0
[zetazeta0],0.20,Sigma1,1.41,0.02,0
[zetazeta0],0.25,Sigma1,1.69,0.05,0
[zetazeta0],0.30,Sigma1,1.94,0.03,0
[zetazeta0],0.35,Sigma1,2.08,0.05,0
[zetazeta0],0.40,Sigma1,2.25,0.035,0
[zetazeta0],0.45,Sigma1,2.33,0.06,0
[zetazeta0],0.50,Sigma1,2.40,0.04,0
[zetazeta0],0.15,Sigma3,0.67,0.03,0
[zetazeta0],0.20,Sigma3,0.93,0.03,0
[zetazeta0],0.25,Sigma3,1.11,0.03,0
[zetazeta0],0.30,Sigma3,1.23,0.03,0
[zetazeta0],0.35,Sigma3,1.36,0.03,0
[zetazeta0],0.40,Sigma3,1.44,0.025,0
[zetazeta0],0.45,Sigma3,1.49,0.05,0
[zetazeta0],0.50,Sigma3,1.50,0.025,0
[zetazetazeta],0.05,Lambda1,0.53,0.03,0
[zetazetazeta],0.10,Lambda1,0.95,0.02,0
[zetazetazeta],0.15,Lambda1,1.34,0.04,0
[zetazetazeta],0.20,Lambda1,1.695,0.02,0
[zetazetazeta],0.25,Lambda1,1.95,0.04,0
[zetazetazeta],0.30,Lambda1,2.10,0.025,0
[zetazetazeta],0.35,Lambda1,2.19,0.05,0
[zetazetazeta],0.40,Lambda1,2.15,0.025,0
[zetazetazeta],0.45,Lambda1,2.03,0.06,0
[zetazeta1],0.05,G1,2.22,0.05,0
[zetazeta1],0.10,G1,2.14,0.04,0
[zetazeta1],0.15,G1,2.01,0.06,0
[zetazeta1],0.20,G1,1.78,0.03,0
[zetazeta1],0.25,G1,1.55,0.04,0
[zetazeta1],0.30,G1,1.31,0.04,0
[zetazeta1],0.35,G1,1.07,0.04,0
[zetazeta1],0.40,G1,0.81,0.03,0
[zetazeta1],0.45,G1,0.61,0.03,0
[zetazeta1],0.50,G1,0.53,0.02,0
[zetazeta1],0.05,G3,2.18,0.05,0
[zetazeta1],0.10,G3,2.13,0.04,0
[zetazeta1],0.15,G3,2.10,0.035,0
[zetazeta1],0.20,G3,2.02,0.035,0
[zetazeta1],0.25,G3,1.895,0.03,0
[zetazeta1],0.30,G3,1.78,0.025,0
[zetazeta1],0.35,G3,1.70,0.04,0
[zetazeta1],0.40,G3,1.57,0.03,0
[zetazeta1],0.45,G3,1.53,0.04,0
[zetazetazeta],0.55,F1,1.55,0.04,0
[zetazetazeta],0.58,F1,1.38,0.05,0
[zetazetazeta],0.60,F1,1.24,0.03,0
[zetazetazeta],0.62,F1,1.17,0.03,0
[zetazetazeta],0.65,F1,1.04,0.025,0
[zetazetazeta],0.68,F1,1.005,0.025,0
[zetazetazeta],0.70,F1,1.02,0.03,0
[zetazetazeta],0.72,F1,1.06,0.03,0
[zetazetazeta],0.75,F1,1.20,0.03,0
[zetazetazeta],0.78,F1,1.36,0.03,0
[zetazetazeta],0.80,F1,1.47,0.02,0
[zetazetazeta],0.85,F1,1.77,0.03,0
[zetazetazeta],0.90,F1,1.99,0.03,0
[zetazetazeta],0.95,F1,2.19,0.04,0
''' ),
    'cowley1966_table2.csv' : ( *COWLEY, '''\
# Cowley, Woods and Dolling, Phys. Rev. 150 (1966) 487, Table II (p. 490):
# force constants of model A (axially symmetric, five neighbour shells,
# fitted to the phonons of Table I and the measured elastic constants), in
# dyn/cm: radial and tangential, and the Born-von Karman constants
# alpha_i and beta_i derived from them. Neighbours 1 to 5 at (1,1,1),
# (2,0,0), (2,2,0), (3,1,1) and (2,2,2) in units of a/2. beta_4 is printed
# -4, while the radial and tangential values give -3.4 (rounding, kept as
# printed). Columns: neighbour, radial, tangential, alpha, beta, unsure.
neighbor_i,radial_dyn_per_cm,tangential_dyn_per_cm,alpha_dyn_per_cm,beta_dyn_per_cm,unsure
1,2576,-109,786,895,0
2,432,29,432,29,0
3,-95,12,-41,12,0
4,3,-4,2,-4,0
5,15,2,6,4,0
''' ),
    'lb1981_table3k.csv' : ( *LB, '''\
# Schober and Dederichs, Landolt-Boernstein III/13a (1981), Table 3 K (p.
# 70): Born-von Karman force constants Phi^m_ij of potassium at 9K, in N/m,
# of Dolling and Meyer 1977 (reference 77Do1 there: J. Phys. F 7, 775) and
# of Cowley et al. 1966 (66Co1, model A), both axially symmetric models.
# m is the neighbour at (m1,m2,m3) a/2, printed once per neighbour and
# repeated here on every row. 311 xx is 0.0213 and 0.002 in the two
# columns, as printed (each fits the axial symmetry of its column).
# Columns: m, ij, Phi of 77Do1 and of 66Co1, unsure (0: read without
# doubt).
m,ij,phi_77Do1_N_per_m,phi_66Co1_N_per_m,unsure
111,xx,0.7688,0.786,0
111,xy,0.8805,0.895,0
200,xx,0.4042,0.432,0
200,yy,0.0296,0.029,0
220,xx,-0.0418,-0.041,0
220,zz,0.0038,0.012,0
220,xy,-0.0455,-0.054,0
311,xx,0.0213,0.002,0
311,yy,-0.0029,-0.004,0
311,yz,0.0030,0.001,0
311,xz,0.0091,0.002,0
222,xx,0.0091,0.006,0
222,xy,0.0062,0.004,0
''' ),
    'lb1981_table5k.csv' : ( *LB, '''\
# Schober and Dederichs, Landolt-Boernstein III/13a (1981), Table 5 K (p.
# 75): "Phonon spectrum at 9 K calculated from the Born-von Karman force
# constants of Table 3 K [77Do1]", frequency nu in THz (steps of 0.025)
# and g(nu) in 1/THz (printed in three blocks, given here in reading order,
# the last value printed 0.0). The sum of g times 0.025 THz is 1.0018.
# Columns: nu, g, unsure (0: read without doubt).
nu_THz,g_per_THz,unsure
0.025,0.000,0
0.050,0.001,0
0.075,0.002,0
0.100,0.004,0
0.125,0.006,0
0.150,0.009,0
0.175,0.013,0
0.200,0.016,0
0.225,0.020,0
0.250,0.026,0
0.275,0.032,0
0.300,0.039,0
0.325,0.046,0
0.350,0.055,0
0.375,0.065,0
0.400,0.078,0
0.425,0.090,0
0.450,0.105,0
0.475,0.124,0
0.500,0.146,0
0.525,0.172,0
0.550,0.226,0
0.575,0.259,0
0.600,0.272,0
0.625,0.285,0
0.650,0.300,0
0.675,0.314,0
0.700,0.330,0
0.725,0.346,0
0.750,0.360,0
0.775,0.379,0
0.800,0.398,0
0.825,0.417,0
0.850,0.438,0
0.875,0.461,0
0.900,0.487,0
0.925,0.511,0
0.950,0.544,0
0.975,0.575,0
1.000,0.616,0
1.025,0.541,0
1.050,0.486,0
1.075,0.457,0
1.100,0.438,0
1.125,0.424,0
1.150,0.415,0
1.175,0.410,0
1.200,0.405,0
1.225,0.403,0
1.250,0.403,0
1.275,0.404,0
1.300,0.410,0
1.325,0.415,0
1.350,0.422,0
1.375,0.436,0
1.400,0.449,0
1.425,0.467,0
1.450,0.491,0
1.475,0.525,0
1.500,0.582,0
1.525,0.660,0
1.550,0.644,0
1.575,0.628,0
1.600,0.618,0
1.625,0.608,0
1.650,0.598,0
1.675,0.587,0
1.700,0.579,0
1.725,0.568,0
1.750,0.560,0
1.775,0.549,0
1.800,0.531,0
1.825,0.515,0
1.850,0.505,0
1.875,0.499,0
1.900,0.494,0
1.925,0.493,0
1.950,0.494,0
1.975,0.501,0
2.000,0.510,0
2.025,0.526,0
2.050,0.549,0
2.075,0.584,0
2.100,0.634,0
2.125,0.718,0
2.150,0.915,0
2.175,1.018,0
2.200,1.141,0
2.225,1.557,0
2.250,1.041,0
2.275,0.827,0
2.300,0.676,0
2.325,0.541,0
2.350,0.411,0
2.375,0.244,0
2.400,0.0,0
''' ),
    'schouten1974_table1.csv' : ( *SCHOUTEN, '''\
# Schouten and Swenson, Phys. Rev. B 10 (1974) 2175, Table I (p. 2179):
# smoothed thermodynamic functions of potassium at zero pressure, from 0 to
# 320K: the linear thermal expansion coefficient alpha (1/K) and molar
# volume V (cm^3/mol) measured there, the adiabatic bulk modulus B_S (kbar)
# and lattice heat capacity C_P^lat = C_P - (2.08e-3 J/(K^2 mol)) T (J/(K
# mol)) from other work (C_P of Filby and Martin 1965 and of Krier et al.
# 1957), and the lattice Grueneisen parameter. Powers of ten of alpha and
# C_P^lat are printed only where they change, and applied here to every
# row. The 0K row prints errors: V 43.212(0.02), B_S 37.3(0.5), gamma
# 0.90(0.02). C_P^lat at 4K, 2.06e-1, fits alpha and gamma less well than
# the rows around it (about 2.10e-1 would), kept as printed. Columns: T,
# alpha, V, B_S, C_P^lat, gamma, unsure (0: read without doubt).
T_K,alpha_per_K,V_cm3_per_mol,BS_kbar,Cp_lat_J_per_K_mol,gamma_lat,unsure
0,0,43.212,37.3,0,0.90,0
2,4.899e-8,43.212,37.3,2.24e-2,0.930,0
3,1.768e-7,43.212,37.3,8.21e-2,0.989,0
4,4.601e-7,43.212,37.3,2.06e-1,1.029,0
5,9.491e-7,43.212,37.3,4.29e-1,1.049,0
6,1.645e-6,43.212,37.3,7.45e-1,1.055,0
7,2.514e-6,43.212,37.3,1.145,1.052,0
8,3.547e-6,43.213,37.3,1.628,1.046,0
9,4.718e-6,43.213,37.3,2.171,1.044,0
10,6.006e-6,43.214,37.3,2.77,1.043,0
11,7.392e-6,43.215,37.3,3.41,1.043,0
13,1.039e-5,43.217,37.3,4.76,1.051,0
15,1.357e-5,43.220,37.3,6.17,1.059,0
20,2.172e-5,43.232,37.3,9.80,1.069,0
25,2.924e-5,43.249,37.3,12.88,1.095,0
30,3.553e-5,43.269,37.2,15.35,1.114,0
35,4.044e-5,43.294,37.2,17.30,1.126,0
40,4.411e-5,43.322,37.2,18.73,1.135,0
50,4.908e-5,43.382,37.1,20.78,1.137,0
60,5.246e-5,43.449,37.0,22.10,1.140,0
70,5.496e-5,43.519,36.9,22.98,1.147,0
80,5.685e-5,43.592,36.8,23.63,1.152,0
100,5.952e-5,43.745,36.5,24.45,1.159,0
120,6.149e-5,43.904,36.2,25.03,1.163,0
140,6.327e-5,44.069,35.8,25.48,1.166,0
160,6.500e-5,44.239,35.5,25.89,1.173,0
180,6.669e-5,44.414,35.1,26.21,1.179,0
200,6.832e-5,44.594,34.8,26.54,1.188,0
220,7.042e-5,44.779,34.4,26.91,1.196,0
240,7.243e-5,44.971,34.1,27.31,1.207,0
260,7.455e-5,45.170,33.9,27.73,1.220,0
280,7.687e-5,45.376,33.6,28.28,1.228,0
290,7.818e-5,45.481,33.5,28.60,1.234,0
300,7.964e-5,45.589,33.4,28.98,1.239,0
310,8.127e-5,45.699,33.3,29.46,1.243,0
320,8.311e-5,45.812,33.2,30.09,1.244,0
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
    fetch.upstream_ncmat( p, 'K_sg229.ncmat' )
    fetch.cod_cif( p, 9011970, note = ( 'Liu 1986, bcc at zero pressure '
                                        '(room temperature), used' ) )
    fetch.cod_cif( p, 9008540, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, 78K' ) )
    fetch.cod_cif( p, 9011007, note = 'Barrett 1956, 78K' )
    fetch.cod_cif( p, 9011005, note = 'Barrett 1956, 5K' )
    fetch.mp_cif( p, 58, note = 'DFT' )
    fetch.janaf( p, 'K-002', note = 'Cp of crystalline K' )
    fetch.exfor( p, [ '11443003' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
