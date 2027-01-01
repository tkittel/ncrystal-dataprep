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
# structures compared, the force constants of the phonons of the Materials
# Project (mp-79), a pseudopotential for own DFT, the heat capacity from
# the NIST-JANAF tables, and measured cross sections from EXFOR, and writes
# the values of tables of publications (heat capacity of NBS Monograph 21
# and of Cetas et al. 1969, phonon frequencies of Almqvist and Stedman
# 1971 and of McDonald et al. 1969 with the elastic constants they cite,
# and the mean square amplitudes of Merisalo and Larsen 1977).

from ncdataprep import fetch

MONO21 = ( '10.6028/NBS.MONO.21', (
    'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)' ) )

CETAS = ( '10.1103/PhysRev.182.679', (
    'T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 (1969) 679' ) )
ALMQVIST = ( '10.1088/0305-4608/1/6/312', (
    'L. Almqvist and R. Stedman, J. Phys. F 1 (1971) 785' ) )
MCDONALD = ( '10.1088/0022-3719/2/10/320', (
    'D. L. McDonald, M. M. Elcombe and A. W. Pryor, J. Phys. C 2 (1969)'
    ' 1857' ) )
MERISALO = ( '10.1107/S0567739477000965', (
    'M. Merisalo and F. K. Larsen, Acta Cryst. A33 (1977) 351' ) )

TABLES = {
    'corruccini1960_zinc.csv' : ( *MONO21, '''\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 14), columns Zinc: smoothed specific heat Cp (J/(g K)) and
# enthalpy H-H0 (J/g) from 1 to 300K, from Bronson and Wilson 1936, Clusius
# and Harteck 1928, Silvidi and Daunt 1950 and Smith 1955. Stated accuracy
# at best about 1% up to 20K and 0.2% above 40K. The rows from 1 to 6K
# have two figures. Table 3 (p. 6) gives gamma = 0.63 mJ/(K^2 g-atom) and
# the Debye temperature at 0K as 300K (up to 4K).
T (K),Cp (J/(g K)),H-H0 (J/g)
1,.000011,.000005
2,.000028,.000023
3,.000058,.000065
4,.00011,.00014
6,.00029,.00053
8,.00096,.0016
10,.0025,.0050
15,.011,.034
20,.026,.125
25,.049,.31
30,.076,.62
40,.125,1.62
50,.171,3.11
60,.208,5.01
70,.236,7.23
80,.258,9.70
90,.277,12.38
100,.293,15.24
120,.319,21.38
140,.337,27.96
160,.350,34.85
180,.360,41.95
200,.367,49.22
220,.373,56.62
240,.378,64.12
260,.382,71.71
280,.386,79.39
300,.390,87.15
''' ),
    'cetas1969_table3_zn.csv' : ( *CETAS, '''\
# T. C. Cetas, J. C. Holste and C. A. Swenson, "Heat capacities from 1 to 30
# K of Zn, Cd, Sn, Bi, and Y", Phys. Rev. 182 (1969) 679, Table III (p.
# 681), columns Zn: smoothed heat capacity Cp (mJ/(K mol), total, as
# measured) and the equivalent Debye temperature of Cp - a1 T (K), 1 to
# 4.2 K (T58 scale). Single crystal, 99.999+%, accuracy about 0.5%. Table
# II (p. 681): a1 = 643.3(10) microJ/(K^2 mol), Debye temperature at 0 K
# 325.4(3.5) K (fit from 1 to 4 K).
T_K,Cp_mJ_per_K_mol,Theta_K
1.0,0.7004,324.1
1.5,1.161,322.4
2.0,1.760,320.2
2.5,2.559,317.3
3.0,3.625,313.8
3.5,5.043,310.3
3.8,6.102,307.8
4.0,6.910,306.2
4.2,7.809,304.4
''' ),
    'cetas1969_table4_zn.csv' : ( *CETAS, '''\
# T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 (1969) 679,
# Table IV (p. 681), columns Zn: smoothed heat capacity Cp (mJ/(K mol),
# total) and the equivalent Debye temperature of Cp - a1 T (K), 3.8 to 25 K
# (T618 scale).
T_K,Cp_mJ_per_K_mol,Theta_K
3.8,6.097,308.9
4.0,6.908,307.0
4.2,7.809,305.1
5.0,12.52,297.2
6.0,21.96,285.5
7.0,37.56,272.4
8.0,62.45,259.1
9.0,100.20,246.8
10.0,154.2,236.1
11.0,227.4,227.4
12.0,320.7,220.6
13.0,435.7,215.4
14.0,572.4,211.5
15.0,731.3,208.6
16.0,912.7,206.4
17.0,1116,204.8
18.0,1339,203.7
19.0,1578,203.1
20.0,1829,202.9
21.0,2091,203.1
22.0,2368,203.4
23.0,2660,203.7
24.0,2948,204.4
25.0,3246,205.2
''' ),
    'almqvist1971_table1.csv' : ( *ALMQVIST, '''\
# L. Almqvist and R. Stedman, "Phonons in zinc at 80 K", J. Phys. F 1
# (1971) 785, Table 1 (pp. 787-788): phonon frequencies nu (THz) measured by
# inelastic neutron scattering at 80 K, with their errors (counting
# statistics, printed in units of the last digit). Branches in the
# notation of Herring (their Fig. 2): along qx Gamma-K (T, 0 to 1) and on to
# M (T', 1 to 1.5), and on the plane qz = 1 A-H (S, 0 to 1) and on to L (S',
# 1 to 1.5); along qy Gamma-M (Sigma) and A-L (R, qz = 1); along qz
# Gamma-A (Delta), and at qz = 0.5 on M-L (U) and K-H (P). Reduced
# coordinates, 1 at the zone boundary of each axis. Cell at 80 K: a =
# 2.6596 Aa, c = 4.8784 Aa (p. 785).
q_axis,q,branch,nu_THz,nu_err_THz
qx,0.10,T1/T1' lower,1.26,0.01
qx,0.10,T1/T1' upper,2.34,0.01
qx,0.10,T2,4.51,0.03
qx,0.10,T3,0.59,0.01
qx,0.10,T4/T4' lower,0.71,0.01
qx,0.10,T4/T4' upper,2.50,0.01
qx,0.20,T1/T1' upper,2.52,0.01
qx,0.20,T2,4.35,0.03
qx,0.20,T3,0.94,0.01
qx,0.20,T4/T4' lower,1.25,0.01
qx,0.20,T4/T4' upper,3.01,0.01
qx,0.20,S1/S1' lower,2.00,0.02
qx,0.20,S1/S1' upper,3.55,0.02
qx,0.30,T1/T1' lower,2.66,0.01
qx,0.30,T1/T1' upper,3.43,0.02
qx,0.30,T2,4.13,0.02
qx,0.30,T3,1.18,0.01
qx,0.30,T4/T4' lower,1.70,0.01
qx,0.30,T4/T4' upper,3.61,0.02
qx,0.40,T1/T1' lower,2.95,0.01
qx,0.40,T1/T1' upper,4.32,0.02
qx,0.40,T2,3.84,0.02
qx,0.40,T3,1.34,0.01
qx,0.40,T4/T4' lower,2.18,0.01
qx,0.40,T4/T4' upper,4.31,0.02
qx,0.40,S1/S1' lower,2.49,0.02
qx,0.40,S1/S1' upper,4.63,0.02
qx,0.50,T1/T1' lower,3.30,0.01
qx,0.50,T1/T1' upper,5.03,0.01
qx,0.50,T2,3.47,0.02
qx,0.50,T3,1.45,0.01
qx,0.50,T4/T4' lower,2.67,0.01
qx,0.50,T4/T4' upper,4.97,0.02
qx,0.60,T1/T1' lower,3.68,0.01
qx,0.60,T1/T1' upper,5.52,0.01
qx,0.60,T2,3.09,0.02
qx,0.60,T3,1.52,0.01
qx,0.60,T4/T4' lower,3.14,0.01
qx,0.60,T4/T4' upper,5.43,0.02
qx,0.60,S1/S1' lower,2.52,0.02
qx,0.60,S1/S1' upper,5.60,0.02
qx,0.70,T1/T1' lower,4.06,0.01
qx,0.70,T1/T1' upper,5.76,0.02
qx,0.70,T2,2.59,0.01
qx,0.70,T3,1.55,0.01
qx,0.70,T4/T4' lower,3.61,0.01
qx,0.70,T4/T4' upper,5.65,0.02
qx,0.80,T1/T1' lower,4.43,0.01
qx,0.80,T1/T1' upper,5.78,0.02
qx,0.80,T2,2.17,0.02
qx,0.80,T3,1.61,0.01
qx,0.80,T4/T4' lower,4.08,0.01
qx,0.80,T4/T4' upper,5.62,0.02
qx,0.80,S1/S1' lower,2.38,0.02
qx,0.80,S1/S1' upper,5.77,0.03
qx,0.90,T1/T1' lower,4.78,0.02
qx,0.90,T1/T1' upper,5.67,0.03
qx,0.90,T2,1.89,0.01
qx,0.90,T3,1.69,0.01
qx,0.90,T4/T4' lower,4.48,0.02
qx,0.90,T4/T4' upper,5.29,0.02
qx,0.90,S1/S1' upper,5.57,0.03
qx,1.00,T1/T1' lower,5.04,0.03
qx,1.00,T1/T1' upper,5.55,0.03
qx,1.00,T3,1.79,0.02
qx,1.00,T4/T4' lower,4.89,0.03
qx,1.00,S1/S1' lower,2.32,0.02
qx,1.10,T1/T1' lower,4.98,0.02
qx,1.10,T1/T1' upper,5.69,0.02
qx,1.10,T2,1.74,0.02
qx,1.10,T3,1.81,0.02
qx,1.10,T4/T4' lower,4.39,0.02
qx,1.10,T4/T4' upper,5.28,0.02
qx,1.10,S1/S1' middle,4.78,0.02
qx,1.20,T1/T1' lower,4.62,0.02
qx,1.20,T1/T1' upper,5.97,0.02
qx,1.20,T2,1.78,0.01
qx,1.20,T3,2.17,0.02
qx,1.20,T4/T4' lower,4.00,0.02
qx,1.20,T4/T4' upper,5.63,0.02
qx,1.20,S1/S1' lower,2.35,0.02
qx,1.20,S1/S1' middle,4.38,0.02
qx,1.30,T1/T1' lower,4.17,0.02
qx,1.30,T1/T1' upper,6.18,0.02
qx,1.30,T2,1.86,0.01
qx,1.30,T3,2.49,0.01
qx,1.30,T4/T4' lower,3.75,0.02
qx,1.30,T4/T4' upper,5.88,0.02
qx,1.40,T1/T1' lower,3.89,0.02
qx,1.40,T1/T1' upper,6.31,0.03
qx,1.40,T2,1.97,0.02
qx,1.40,T3,2.65,0.02
qx,1.40,T4/T4' lower,3.63,0.03
qx,1.40,T4/T4' upper,6.02,0.03
qx,1.50,S1/S1' lower,2.37,0.01
qx,1.50,S1/S1' middle,3.55,0.03
qx,1.50,S1/S1' upper,6.39,0.02
qy,0.00,Sigma1 upper,2.29,0.02
qy,0.00,Sigma3 upper,4.57,0.02
qy,0.10,Sigma1 lower,1.05,0.02
qy,0.10,Sigma1 upper,2.44,0.02
qy,0.10,Sigma3 lower,0.50,0.01
qy,0.10,Sigma3 upper,4.54,0.02
qy,0.20,Sigma1 lower,2.02,0.02
qy,0.20,Sigma1 upper,2.88,0.02
qy,0.20,Sigma3 lower,0.85,0.01
qy,0.20,Sigma3 upper,4.41,0.02
qy,0.20,Sigma4 lower,1.24,0.01
qy,0.20,Sigma4 upper,2.41,0.01
qy,0.20,R1+R3 lower,1.91,0.02
qy,0.20,R1+R3 upper,3.39,0.02
qy,0.30,Sigma1 lower,2.87,0.02
qy,0.30,Sigma1 upper,3.36,0.02
qy,0.30,Sigma3 lower,1.12,0.01
qy,0.30,Sigma3 upper,4.25,0.01
qy,0.30,Sigma4 lower,1.75,0.01
qy,0.30,Sigma4 upper,2.60,0.01
qy,0.40,Sigma1 lower,3.71,0.02
qy,0.40,Sigma1 upper,3.94,0.02
qy,0.40,Sigma3 lower,1.32,0.01
qy,0.40,Sigma3 upper,4.02,0.01
qy,0.40,Sigma4 lower,2.18,0.01
qy,0.40,Sigma4 upper,2.79,0.01
qy,0.40,R1+R3 lower,2.41,0.02
qy,0.40,R1+R3 upper,4.29,0.02
qy,0.50,Sigma1 lower,4.42,0.02
qy,0.50,Sigma1 upper,4.58,0.02
qy,0.50,Sigma3 lower,1.47,0.01
qy,0.50,Sigma3 upper,3.72,0.01
qy,0.50,Sigma4 lower,2.55,0.01
qy,0.50,Sigma4 upper,3.00,0.01
qy,0.60,Sigma1 lower,5.04,0.02
qy,0.60,Sigma1 upper,5.24,0.03
qy,0.60,Sigma3 lower,1.57,0.01
qy,0.60,Sigma3 upper,3.38,0.01
qy,0.60,Sigma4 lower,2.87,0.01
qy,0.60,Sigma4 upper,3.22,0.01
qy,0.60,R1+R3 lower,2.52,0.02
qy,0.60,R1+R3 upper,5.33,0.02
qy,0.70,Sigma1 lower,5.52,0.02
qy,0.70,Sigma1 upper,5.73,0.03
qy,0.70,Sigma3 lower,1.68,0.01
qy,0.70,Sigma3 upper,3.13,0.01
qy,0.70,Sigma4 lower,3.15,0.01
qy,0.70,Sigma4 upper,3.45,0.02
qy,0.80,Sigma1 lower,5.82,0.03
qy,0.80,Sigma1 upper,6.11,0.03
qy,0.80,Sigma3 lower,1.82,0.01
qy,0.80,Sigma3 upper,2.93,0.01
qy,0.80,Sigma4 lower,3.36,0.01
qy,0.80,Sigma4 upper,3.60,0.02
qy,0.80,R1+R3 lower,2.43,0.01
qy,0.80,R1+R3 upper,6.10,0.02
qy,0.90,Sigma1 lower,6.05,0.04
qy,0.90,Sigma1 upper,6.39,0.03
qy,0.90,Sigma3 lower,1.94,0.01
qy,0.90,Sigma3 upper,2.77,0.02
qy,0.90,Sigma4 lower,3.48,0.02
qy,0.90,Sigma4 upper,3.70,0.02
qy,1.00,Sigma1 lower,6.11,0.02
qy,1.00,Sigma1 upper,6.44,0.03
qy,1.00,Sigma3 lower,2.02,0.02
qy,1.00,Sigma3 upper,2.70,0.02
qy,1.00,Sigma4 lower,3.52,0.02
qy,1.00,Sigma4 upper,3.72,0.02
qz,0.10,Delta2,4.56,0.02
qz,0.10,Delta5,2.29,0.02
qz,0.20,Delta2,4.51,0.02
qz,0.20,Delta5,2.28,0.02
qz,0.30,Delta1,0.95,0.01
qz,0.30,Delta2,4.40,0.02
qz,0.30,Delta6,0.74,0.01
qz,0.30,Delta5,2.26,0.01
qz,0.40,Delta1,1.22,0.02
qz,0.40,Delta2,4.29,0.02
qz,0.40,Delta6,0.95,0.01
qz,0.40,Delta5,2.24,0.01
qz,0.50,Delta1,1.47,0.01
qz,0.50,Delta2,4.13,0.02
qz,0.50,Delta6,1.16,0.01
qz,0.50,Delta5,2.21,0.01
qz,0.50,U1,2.46,0.02
qz,0.50,U2,2.13,0.02
qz,0.50,P3,2.26,0.02
qz,0.50,P1/P3,4.99,0.03
qz,0.60,Delta1,1.72,0.01
qz,0.60,Delta2,3.92,0.02
qz,0.60,Delta6,1.33,0.01
qz,0.60,Delta5,2.16,0.01
qz,0.70,Delta1,1.98,0.02
qz,0.70,Delta2,3.71,0.02
qz,0.70,Delta6,1.48,0.01
qz,0.70,Delta5,2.10,0.01
qz,0.80,Delta1,2.23,0.02
qz,0.80,Delta2,3.46,0.02
qz,0.80,Delta6,1.62,0.01
qz,0.80,Delta5,2.03,0.01
qz,0.90,Delta1,2.59,0.02
qz,0.90,Delta2,3.22,0.02
qz,0.90,Delta6,1.74,0.01
qz,0.90,Delta5,1.94,0.01
qz,1.00,Delta1,2.92,0.02
qz,1.00,Delta6,1.86,0.01
''' ),
    'mcdonald1969_table1.csv' : ( *MCDONALD, '''\
# D. L. McDonald, M. M. Elcombe and A. W. Pryor, J. Phys. C 2 (1969) 1857,
# Table 1 (printed pp. 1860-1861): phonon frequencies of zinc (THz) with
# standard deviations (from peak widths and counting statistics, blank
# where none is printed), (a) along Delta (Gamma-A) and Sigma (Gamma-M),
# (b) along T and T' (Gamma-K-M, K at q/qmax 0.667), by inelastic neutron
# scattering on a single crystal (cylinder about 3 cm by 3 cm, triple axis
# at HIFAR, 1.08 Aa), temperature not stated (room temperature implied;
# their Table 3 compares elastic constants at 300 K). Source a: this work,
# b: Borgonovi et al. 1963, c: Iyengar et al. 1965, as printed beside them.
# label: the Greek letter the table gives to frequencies equal by symmetry
# (measured independently). Branch names as printed. In part (a) at q/qmax
# 0 Sigma3(TO_perp) is printed "as for Delta2(LO)" (no row here).
part,branch,q_qmax,source,nu_THz,sigma_THz,label
a,Delta1(LA),0.2,b,0.67,0.11,
a,Delta1(LA),0.3,c,0.84,,
a,Delta1(LA),0.4,a,1.05,0.05,
a,Delta1(LA),0.4,b,1.15,0.10,
a,Delta1(LA),0.4,c,1.09,,
a,Delta1(LA),0.5,a,1.24,0.08,
a,Delta1(LA),0.5,c,1.40,,
a,Delta1(LA),0.6,a,1.56,0.08,
a,Delta1(LA),0.6,b,1.68,0.08,
a,Delta1(LA),0.6,c,1.71,,
a,Delta1(LA),0.7,a,1.71,0.05,
a,Delta1(LA),0.7,b,1.81,0.09,
a,Delta1(LA),0.7,c,1.91,,
a,Delta1(LA),0.8,a,2.08,0.08,
a,Delta1(LA),0.8,b,2.22,0.09,
a,Delta1(LA),0.8,c,2.10,0.04,
a,Delta1(LA),0.9,a,2.33,0.08,
a,Delta1(LA),0.9,b,2.52,0.10,
a,Delta1(LA),0.9,c,2.51,,
a,Delta1(LA),1.0,a,2.90,0.09,
a,Delta1(LA),1.0,b,2.90,0.10,
a,Delta1(LA),1.0,c,2.82,,
a,Delta2(LO),0.0,a,4.75,0.11,
a,Delta2(LO),0.0,b,4.64,0.07,eta
a,Delta2(LO),0.2,a,4.45,0.12,
a,Delta2(LO),0.2,b,4.50,0.05,
a,Delta2(LO),0.4,a,4.10,0.19,
a,Delta2(LO),0.4,b,4.22,0.05,
a,Delta2(LO),0.6,a,3.84,0.10,
a,Delta2(LO),0.6,b,3.91,0.06,
a,Delta2(LO),0.8,a,3.49,0.09,
a,Delta2(LO),0.8,b,3.42,0.06,
a,Delta2(LO),0.9,a,3.13,0.07,
a,Delta2(LO),1.0,a,2.90,0.09,
a,Delta2(LO),1.0,b,2.90,0.10,
a,Delta5(TA),0.4,a,0.87,0.08,
a,Delta5(TA),0.4,b,1.00,0.07,
a,Delta5(TA),0.6,a,1.34,0.08,
a,Delta5(TA),0.6,b,1.35,0.07,
a,Delta5(TA),0.8,a,1.63,0.09,
a,Delta5(TA),0.8,b,1.63,0.09,
a,Delta5(TA),1.0,a,1.81,0.09,
a,Delta5(TA),1.0,b,1.83,0.06,
a,Delta6(TO),0.0,a,2.21,0.08,zeta
a,Delta6(TO),0.0,b,2.26,0.08,zeta
a,Delta6(TO),0.2,a,2.13,0.09,
a,Delta6(TO),0.2,b,2.21,0.07,
a,Delta6(TO),0.4,a,2.04,0.08,
a,Delta6(TO),0.4,b,2.13,0.06,
a,Delta6(TO),0.6,a,1.99,0.04,
a,Delta6(TO),0.6,b,2.12,0.06,
a,Delta6(TO),0.8,a,1.86,0.08,
a,Delta6(TO),0.8,b,2.02,0.06,
a,Delta6(TO),1.0,a,1.81,0.09,
a,Delta6(TO),1.0,b,1.83,0.06,
a,Sigma1(LA),0.2,a,1.91,0.03,
a,Sigma1(LA),0.2,b,1.74,0.10,
a,Sigma1(LA),0.3,a,2.72,0.08,
a,Sigma1(LA),0.3,b,2.85,0.05,
a,Sigma1(LA),0.4,a,3.64,0.12,
a,Sigma1(LA),0.4,b,3.61,0.07,
a,Sigma1(LA),0.5,a,4.22,0.07,
a,Sigma1(LA),0.5,b,4.33,0.07,
a,Sigma1(LA),0.6,a,4.73,0.12,
a,Sigma1(LA),0.6,b,4.84,0.07,
a,Sigma1(LA),0.7,a,5.35,0.09,
a,Sigma1(LA),0.7,b,5.32,0.09,
a,Sigma1(LA),0.8,b,5.65,0.10,
a,Sigma1(LA),0.9,b,5.86,0.10,
a,Sigma1(LA),1.0,b,6.05,0.08,epsilon
a,Sigma1(LO),0.0,b,2.20,0.06,zeta
a,Sigma1(LO),0.1,b,2.41,0.06,
a,Sigma1(LO),0.2,a,2.63,0.10,
a,Sigma1(LO),0.2,b,2.66,0.05,
a,Sigma1(LO),0.3,a,3.16,0.09,
a,Sigma1(LO),0.3,b,3.19,0.05,
a,Sigma1(LO),0.4,a,3.85,0.07,
a,Sigma1(LO),0.4,b,3.88,0.06,
a,Sigma1(LO),0.5,b,4.50,0.08,
a,Sigma1(LO),0.6,a,5.08,0.09,
a,Sigma1(LO),0.6,b,5.14,0.10,
a,Sigma1(LO),0.7,b,5.70,0.05,
a,Sigma1(LO),0.8,a,5.99,0.12,
a,Sigma1(LO),0.8,b,6.09,0.05,
a,Sigma1(LO),0.9,b,6.20,0.08,
a,Sigma1(LO),1.0,a,6.24,0.15,
a,Sigma1(LO),1.0,b,6.25,0.06,
a,Sigma3(TA_perp),0.1,c,0.51,,
a,Sigma3(TA_perp),0.2,a,1.00,0.04,
a,Sigma3(TA_perp),0.2,b,0.95,0.12,
a,Sigma3(TA_perp),0.2,c,0.99,,
a,Sigma3(TA_perp),0.3,a,1.20,0.07,
a,Sigma3(TA_perp),0.3,b,1.09,0.11,
a,Sigma3(TA_perp),0.3,c,1.30,,
a,Sigma3(TA_perp),0.4,a,1.28,0.10,
a,Sigma3(TA_perp),0.4,b,1.32,0.11,
a,Sigma3(TA_perp),0.4,c,1.42,,
a,Sigma3(TA_perp),0.5,a,1.50,0.09,
a,Sigma3(TA_perp),0.5,b,1.47,0.09,
a,Sigma3(TA_perp),0.5,c,1.63,,
a,Sigma3(TA_perp),0.6,a,1.60,0.09,
a,Sigma3(TA_perp),0.6,b,1.51,0.08,
a,Sigma3(TA_perp),0.6,c,1.72,,
a,Sigma3(TA_perp),0.7,a,1.72,0.09,
a,Sigma3(TA_perp),0.7,b,1.70,0.10,
a,Sigma3(TA_perp),0.7,c,1.73,,
a,Sigma3(TA_perp),0.8,a,1.77,0.12,
a,Sigma3(TA_perp),0.8,b,1.84,0.09,
a,Sigma3(TA_perp),0.8,c,2.00,,
a,Sigma3(TA_perp),0.9,a,1.97,0.08,
a,Sigma3(TA_perp),0.9,b,2.03,0.09,
a,Sigma3(TA_perp),0.9,c,2.15,,
a,Sigma3(TA_perp),1.0,a,1.98,0.11,
a,Sigma3(TA_perp),1.0,b,2.04,0.07,alpha
a,Sigma3(TA_perp),1.0,c,2.25,,
a,Sigma3(TO_perp),0.1,b,4.67,0.08,
a,Sigma3(TO_perp),0.2,a,4.41,0.12,
a,Sigma3(TO_perp),0.2,b,4.57,0.06,
a,Sigma3(TO_perp),0.3,b,4.28,0.09,
a,Sigma3(TO_perp),0.4,a,3.90,0.07,
a,Sigma3(TO_perp),0.4,b,4.00,0.07,
a,Sigma3(TO_perp),0.5,b,3.65,0.06,
a,Sigma3(TO_perp),0.6,a,3.31,0.12,
a,Sigma3(TO_perp),0.6,b,3.30,0.05,
a,Sigma3(TO_perp),0.7,b,3.10,0.07,
a,Sigma3(TO_perp),0.8,a,2.77,0.12,
a,Sigma3(TO_perp),0.8,b,2.91,0.07,
a,Sigma3(TO_perp),0.9,a,2.60,0.10,
a,Sigma3(TO_perp),0.9,b,2.69,0.06,
a,Sigma3(TO_perp),1.0,a,2.37,0.10,beta
a,Sigma3(TO_perp),1.0,b,2.46,0.05,beta
a,Sigma4(TA_par),0.3,b,1.59,0.08,
a,Sigma4(TA_par),0.4,a,2.22,0.04,
a,Sigma4(TA_par),0.4,b,2.10,0.08,
a,Sigma4(TA_par),0.5,a,2.46,0.06,
a,Sigma4(TA_par),0.5,b,2.50,0.08,
a,Sigma4(TA_par),0.6,a,2.88,0.06,
a,Sigma4(TA_par),0.6,b,2.85,0.08,
a,Sigma4(TA_par),0.7,a,3.14,0.07,
a,Sigma4(TA_par),0.7,b,3.07,0.08,
a,Sigma4(TA_par),0.8,a,3.28,0.10,
a,Sigma4(TA_par),0.8,b,3.35,0.07,
a,Sigma4(TA_par),0.9,a,3.49,0.15,
a,Sigma4(TA_par),0.9,b,3.46,0.06,
a,Sigma4(TA_par),1.0,a,3.41,0.15,gamma
a,Sigma4(TA_par),1.0,b,3.47,0.08,gamma
a,Sigma4(TO_par),0.0,a,2.20,0.10,zeta
a,Sigma4(TO_par),0.0,b,2.19,0.06,zeta
a,Sigma4(TO_par),0.1,a,2.23,0.10,
a,Sigma4(TO_par),0.1,b,2.19,0.08,
a,Sigma4(TO_par),0.2,a,2.35,0.09,
a,Sigma4(TO_par),0.2,b,2.36,0.12,
a,Sigma4(TO_par),0.3,a,2.41,0.09,
a,Sigma4(TO_par),0.3,b,2.46,0.06,
a,Sigma4(TO_par),0.4,a,2.62,0.14,
a,Sigma4(TO_par),0.4,b,2.67,0.05,
a,Sigma4(TO_par),0.5,a,2.83,0.10,
a,Sigma4(TO_par),0.5,b,2.92,0.05,
a,Sigma4(TO_par),0.6,a,3.15,0.08,
a,Sigma4(TO_par),0.6,b,3.17,0.08,
a,Sigma4(TO_par),0.7,a,3.35,0.12,
a,Sigma4(TO_par),0.7,b,3.40,0.08,
a,Sigma4(TO_par),0.8,a,3.46,0.11,
a,Sigma4(TO_par),0.8,b,3.63,0.10,
a,Sigma4(TO_par),0.9,a,3.57,0.14,
a,Sigma4(TO_par),0.9,b,3.63,0.08,
a,Sigma4(TO_par),1.0,a,3.65,0.14,delta
a,Sigma4(TO_par),1.0,b,3.68,0.05,delta
b,"T1(TA_par),T1'(A)",0.10,a,1.07,0.05,
b,"T1(TA_par),T1'(A)",0.133,a,1.42,0.06,
b,"T1(TA_par),T1'(A)",0.166,a,1.54,0.06,
b,"T1(TA_par),T1'(A)",0.20,a,1.73,0.07,
b,"T1(TA_par),T1'(A)",0.30,a,2.40,0.06,
b,"T1(TA_par),T1'(A)",0.40,a,3.10,0.06,
b,"T1(TA_par),T1'(A)",0.50,a,3.82,0.05,
b,"T1(TA_par),T1'(A)",0.60,a,4.39,0.12,
b,"T1(TA_par),T1'(A)",0.667,a,4.80,0.10,
b,"T1(TA_par),T1'(A)",0.733,a,4.29,0.12,
b,"T1(TA_par),T1'(A)",0.80,a,3.92,0.10,
b,"T1(TA_par),T1'(A)",0.90,a,3.60,0.15,
b,"T1(TA_par),T1'(A)",1.00,a,3.29,0.15,gamma
b,"T1(LO),T1'(O)",0.10,a,2.60,0.09,
b,"T1(LO),T1'(O)",0.20,a,3.40,0.07,
b,"T1(LO),T1'(O)",0.30,a,4.53,0.09,
b,"T1(LO),T1'(O)",0.40,a,5.44,0.15,
b,"T1(LO),T1'(O)",0.50,a,5.62,0.13,
b,"T1(LO),T1'(O)",0.60,a,5.26,0.12,
b,"T1(LO),T1'(O)",0.733,a,5.15,0.11,
b,"T1(LO),T1'(O)",0.80,a,5.55,0.14,
b,"T1(LO),T1'(O)",0.90,a,5.98,0.12,
b,"T1(LO),T1'(O)",1.00,a,6.08,0.18,epsilon
b,"T2(TO_perp),T2'",0.0,a,4.73,0.12,eta
b,"T2(TO_perp),T2'",0.10,a,4.41,0.12,
b,"T2(TO_perp),T2'",0.20,a,4.14,0.09,
b,"T2(TO_perp),T2'",0.30,a,3.60,0.11,
b,"T2(TO_perp),T2'",0.40,a,2.99,0.08,
b,"T2(TO_perp),T2'",0.50,a,2.26,0.09,
b,"T2(TO_perp),T2'",0.60,a,1.83,0.10,
b,"T2(TO_perp),T2'",0.667,a,1.66,0.11,
b,"T2(TO_perp),T2'",0.733,a,1.81,0.09,
b,"T2(TO_perp),T2'",0.80,a,2.19,0.07,
b,"T2(TO_perp),T2'",0.90,a,2.42,0.16,
b,"T2(TO_perp),T2'",1.00,a,2.50,0.16,beta
b,"T3(TA_perp),T3'",0.20,a,1.24,0.11,
b,"T3(TA_perp),T3'",0.30,a,1.30,0.10,
b,"T3(TA_perp),T3'",0.40,a,1.38,0.12,
b,"T3(TA_perp),T3'",0.50,a,1.46,0.11,
b,"T3(TA_perp),T3'",0.60,a,1.57,0.12,
b,"T3(TA_perp),T3'",0.667,a,1.64,0.12,
b,"T3(TA_perp),T3'",0.733,a,1.63,0.11,
b,"T3(TA_perp),T3'",0.80,a,1.71,0.11,
b,"T3(TA_perp),T3'",0.90,a,1.75,0.13,
b,"T3(TA_perp),T3'",1.00,a,1.83,0.12,alpha
b,"T4(LA),T4'(A)",0.066,a,1.12,0.07,
b,"T4(LA),T4'(A)",0.10,a,1.73,0.08,
b,"T4(LA),T4'(A)",0.133,a,2.27,0.08,
b,"T4(LA),T4'(A)",0.166,a,2.29,0.10,
b,"T4(LA),T4'(A)",0.20,a,2.59,0.07,
b,"T4(LA),T4'(A)",0.30,a,2.98,0.06,
b,"T4(LA),T4'(A)",0.40,a,3.41,0.10,
b,"T4(LA),T4'(A)",0.50,a,3.96,0.09,
b,"T4(LA),T4'(A)",0.60,a,4.58,0.15,
b,"T4(LA),T4'(A)",0.667,a,5.09,0.13,
b,"T4(LA),T4'(A)",0.733,a,4.92,0.13,
b,"T4(LA),T4'(A)",0.80,a,4.49,0.11,
b,"T4(LA),T4'(A)",0.90,a,3.87,0.09,
b,"T4(LA),T4'(A)",1.00,a,3.61,0.12,delta
b,"T4(TO_par),T4'(O)",0.066,a,2.31,0.11,
b,"T4(TO_par),T4'(O)",0.133,a,2.60,0.09,
b,"T4(TO_par),T4'(O)",0.166,a,2.77,0.07,
b,"T4(TO_par),T4'(O)",0.20,a,3.28,0.07,
b,"T4(TO_par),T4'(O)",0.30,a,4.63,0.11,
b,"T4(TO_par),T4'(O)",0.40,a,5.46,0.13,
b,"T4(TO_par),T4'(O)",0.50,a,5.62,0.13,
b,"T4(TO_par),T4'(O)",0.60,a,5.56,0.20,
b,"T4(TO_par),T4'(O)",0.70,a,5.43,0.12,
b,"T4(TO_par),T4'(O)",0.80,a,5.72,0.12,
b,"T4(TO_par),T4'(O)",0.90,a,6.15,0.20,
''' ),
    'mcdonald1969_table3.csv' : ( *MCDONALD, '''\
# D. L. McDonald, M. M. Elcombe and A. W. Pryor, J. Phys. C 2 (1969) 1857,
# Table 3 (p. 1864): elastic constants of zinc at 300 K (1e11 dyn/cm^2),
# column Experiment (Alers and Neighbours 1958). The columns DWL (De Wames
# et al. 1965) and Best fit (their force constant fit) are left out.
elastic_constant,value_1e11_dyn_per_cm2
C11,16.4
C33,6.35
C44,3.88
C12,3.64
C13,5.30
''' ),
    'merisalo1977_table3.csv' : ( *MERISALO, '''\
# M. Merisalo and F. K. Larsen, Acta Cryst. A33 (1977) 351, Table 3
# (p. 354): mean square amplitudes of zinc (Aa^2) along the principal axes,
# x in the basal plane (U11), z along the hexagonal axis (U33), from
# elastic neutron scattering on a single crystal (2.4 x 3.2 x 4.4 mm,
# 1.070 Aa, Risoe) at 295 K, corrected for extinction, absorption and
# thermal diffuse scattering: their harmonic refinement (R 1.45%) and two
# anharmonic models (R 1.18%). Standard deviations in the last digits in
# brackets as printed in the table (the text, p. 353, gives the harmonic
# values as 0.0107(2) and 0.0273(3), and calls them parallel and
# perpendicular to the hexagonal axis, the reverse of Table 3 and of its
# own axes). The rows for Barron and Munn 1967
# (calculated) and Skelton and Katz 1968 (X-ray) are left out.
model,ux2_AA2,uz2_AA2
harmonic,0.0107(3),0.0273(5)
anharmonic 1,0.0113(3),0.0260(5)
anharmonic 2,0.0114(3),0.0257(5)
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
    fetch.upstream_ncmat( p, 'Zn_sg194.ncmat' )
    fetch.cod_cif( p, 9008522, note = 'Wyckoff 1963, AMCSD entry 0011200' )
    for c in ( 9011599, 9012435 ):
        fetch.cod_cif( p, c )
    fetch.mp_cif( p, 79 )
    fetch.mp_force_constants( p, 79, note = ( 'DFT (VASP, pheasy), at its'
                                              ' relaxed cell, VDOS'
                                              ' candidate' ) )
    fetch.sg15( p, 'Zn' )
    fetch.janaf( p, 'Zn-001', note = 'Cp of crystalline Zn' )
    fetch.exfor( p, [ '11732005', '30547002', '30217002', '30528005' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
