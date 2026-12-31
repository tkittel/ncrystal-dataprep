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
# structures compared, a pseudopotential for own DFT, the heat capacity from
# the NIST-JANAF tables, and measured cross sections from EXFOR, and writes
# the values of tables of publications (heat capacity of NBS Monograph 21
# and of Cetas et al. 1969, phonon frequencies of Almqvist and Stedman
# 1971).

from ncdataprep import fetch

MONO21 = ( '10.6028/NBS.MONO.21', (
    'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)' ) )

CETAS = ( '10.1103/PhysRev.182.679', (
    'T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 (1969) 679' ) )
ALMQVIST = ( '10.1088/0305-4608/1/6/312', (
    'L. Almqvist and R. Stedman, J. Phys. F 1 (1971) 785' ) )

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
    fetch.sg15( p, 'Zn' )
    fetch.janaf( p, 'Zn-001', note = 'Cp of crystalline Zn' )
    fetch.exfor( p, [ '11732005', '30547002', '30217002', '30528005' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
