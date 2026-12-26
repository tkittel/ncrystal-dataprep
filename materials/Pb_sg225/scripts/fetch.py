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
# structures compared, the heat capacity from the NIST-JANAF tables, total
# cross sections from EXFOR, and tables of publications (transcribed as
# printed, in CSV files). phonondb and the Materials Project have no
# phonons of fcc Pb (see README.md).

from ncdataprep import fetch

STEDMAN = ( '10.1103/PhysRev.162.549', (
    'R. Stedman, L. Almqvist and G. Nilsson, Phys. Rev. 162 (1967) 549' ) )
GILAT = ( '10.1016/0038-1098(65)90232-2', (
    'G. Gilat, Solid State Commun. 3 (1965) 101' ) )

PENG = ( '10.1107/S010876739600089X', (
    'L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52'
    ' (1996) 456, deposited supplement (IUCr deposit ZH0008)' ) )

TABLES = {
    'stedman1967_table1.csv' : ( *STEDMAN, '''\
# Stedman, Almqvist and Nilsson, Phys. Rev. 162 (1967) 549, Table I (p.
# 551): phonon frequencies of Pb at 80K, for the q vectors (q1,q2,q3) of a
# grid of 0.1 (units 2pi/a) in the tetrahedron (0,0,0), (1,0,0), (1,1,0),
# (0.5,0.5,0.5) of reciprocal space. Columns: 10q1, 10q2, 10q3, then the
# three frequencies (10^10 rad/s, in decreasing order as printed), each with
# a flag: m for italic (measured), i for upright (interpolated).
q1,q2,q3,w1,w1_flag,w2,w2_flag,w3,w3_flag
0,0,1,274,m,157,m,157,m
0,0,2,554,m,309,m,309,m
0,0,3,796,m,447,m,447,m
0,0,4,1001,m,567,m,567,m
0,0,5,1155,m,655,m,655,m
0,0,6,1272,m,696,m,696,m
0,0,7,1366,m,702,m,702,m
0,0,8,1391,m,680,m,680,m
0,0,9,1316,m,633,m,633,m
0,0,10,1184,m,576,m,576,m
0,1,1,434,m,230,m,125,m
0,1,2,642,m,346,i,246,i
0,1,3,850,i,469,i,409,i
0,1,4,1026,i,586,i,529,i
0,1,5,1165,m,674,i,623,m
0,1,6,1253,i,711,i,682,i
0,1,7,1341,i,711,i,699,m
0,1,8,1366,i,686,m,686,m
0,1,9,1322,i,671,i,642,i
0,1,10,1240,m,667,m,623,m
0,2,2,818,m,441,m,233,m
0,2,3,963,i,541,i,337,i
0,2,4,1089,m,642,i,453,m
0,2,5,1162,i,730,i,541,i
0,2,6,1228,m,771,i,636,m
0,2,7,1278,i,768,i,689,i
0,2,8,1303,m,743,m,735,m
0,2,9,1322,i,787,i,718,i
0,2,10,1322,m,806,m,711,m
0,3,3,1064,m,623,m,337,m
0,3,4,1118,i,724,i,428,i
0,3,5,1171,m,825,i,519,m
0,3,6,1221,m,907,m,617,m
0,3,7,1272,m,910,i,705,m
0,3,8,1291,i,856,m,793,i
0,3,9,1303,i,863,m,815,i
0,3,10,1310,m,894,m,806,m
0,4,4,1168,m,818,m,482,m
0,4,5,1228,i,910,i,560,i
0,4,6,1297,m,991,i,645,m
0,4,7,1316,i,1026,i,743,i
0,4,8,1284,m,1014,m,837,m
0,4,9,1234,i,951,i,891,i
0,4,10,1215,m,926,m,919,m
0,5,5,1303,m,988,m,589,m
0,5,6,1341,i,1077,i,655,i
0,5,7,1354,m,1133,i,756,m
0,5,8,1265,i,1152,m,847,i
0,5,9,1149,m,1102,m,894,m
0,5,10,1089,m,1089,m,926,m
0,6,6,1354,m,1143,m,674,m
0,6,7,1300,i,1190,i,743,i
0,6,8,1218,m,1184,i,831,m
0,6,9,1218,i,1007,i,881,i
0,7,7,1234,m,1212,m,743,m
0,7,8,1281,i,1064,i,787,i
0,7,9,1303,i,944,i,796,m
0,8,8,1297,m,963,m,756,m
0,8,9,1316,m,850,i,718,i
0,9,9,1278,m,749,m,617,m
1,1,1,523,m,186,m,186,m
1,1,2,708,i,290,i,283,i
1,1,3,913,i,428,i,422,i
1,1,4,1061,m,560,i,541,i
1,1,5,1171,m,674,m,630,m
1,1,6,1247,m,711,m,661,m
1,1,7,1328,m,711,m,680,m
1,1,8,1354,i,727,m,667,m
1,1,9,1322,m,724,m,623,m
1,2,2,863,i,365,i,277,i
1,2,3,1001,i,491,i,371,i
1,2,4,1108,i,592,i,460,i
1,2,5,1174,i,693,i,545,i
1,2,6,1231,i,756,i,630,i
1,2,7,1284,i,781,i,680,i
1,2,8,1309,i,800,i,727,i
1,2,9,1322,i,837,i,724,i
1,3,3,1089,m,573,i,375,i
1,3,4,1146,i,674,i,447,i
1,3,5,1187,i,768,i,526,i
1,3,6,1240,i,863,i,611,i
1,3,7,1291,m,932,m,708,m
1,3,8,1291,i,932,i,784,i
1,3,9,1303,i,938,i,803,i
1,4,4,1203,m,768,i,478,i
1,4,5,1240,i,863,i,532,i
1,4,6,1297,i,944,i,617,i
1,4,7,1316,i,1014,i,715,i
1,4,8,1284,i,1020,i,803,i
1,4,9,1234,i,1014,i,856,i
1,5,5,1306,m,944,m,554,m
1,5,6,1344,i,1014,i,620,i
1,5,7,1350,i,1077,i,705,i
1,5,8,1284,i,1108,i,803,i
1,5,9,1202,i,1108,i,866,i
1,6,6,1354,i,1064,m,648,m
1,6,7,1306,i,1127,i,711,i
1,6,8,1247,i,1133,i,793,i
1,7,7,1291,m,1165,i,737,m
1,7,8,1303,i,1070,i,778,i
1,8,8,1322,m,957,i,749,m
2,2,2,985,m,359,m,359,m
2,2,3,1089,i,428,i,419,i
2,2,4,1162,i,504,i,482,i
2,2,5,1209,m,604,m,541,m
2,2,6,1237,i,774,m,614,m
2,2,7,1265,i,881,i,671,m
2,2,8,1297,m,944,m,730,m
2,3,3,1159,m,478,i,444,i
2,3,4,1206,i,548,i,485,i
2,3,5,1234,i,636,i,523,i
2,3,6,1256,i,793,i,592,i
2,3,7,1278,i,935,i,677,i
2,3,8,1297,i,1033,i,740,i
2,4,4,1253,m,630,m,497,m
2,4,5,1278,i,711,i,523,i
2,4,6,1310,i,825,i,592,i
2,4,7,1322,i,951,i,655,i
2,4,8,1297,i,1051,i,718,i
2,5,5,1335,m,787,i,545,m
2,5,6,1360,i,869,i,595,i
2,5,7,1360,i,963,i,652,i
2,5,8,1322,m,1039,m,705,m
2,6,6,1360,m,951,i,630,m
2,6,7,1316,i,1007,i,667,i
2,7,7,1288,m,1064,i,705,i
3,3,3,1221,m,472,m,472,m
3,3,4,1253,i,501,m,491,m
3,3,5,1265,m,586,m,510,m
3,3,6,1269,i,724,i,567,m
3,3,7,1275,i,916,m,636,m
3,4,4,1294,i,519,m,510,m
3,4,5,1306,i,592,i,529,i
3,4,6,1328,i,702,i,573,i
3,4,7,1347,i,869,i,617,i
3,5,5,1335,m,630,m,545,m
3,5,6,1360,i,724,i,573,i
3,5,7,1366,i,850,i,614,i
3,6,6,1373,i,793,i,595,m
4,4,4,1325,m,513,m,513,m
4,4,5,1322,m,563,m,545,m
4,4,6,1366,m,661,m,573,m
4,5,5,1354,m,586,m,548,m
4,5,6,1379,i,636,i,563,i
5,5,5,1385,m,554,m,554,m
''' ),
    'stedman1967_table3.csv' : ( *STEDMAN, '''\
# Stedman, Almqvist and Nilsson, Phys. Rev. 162 (1967) 549, Table III (p.
# 557): heat capacity of Pb (J/(K mol)). C_calc: harmonic heat capacity of
# their frequency distribution at 80K. Cp-Ce: heat capacity at constant
# pressure without the electronic part, calculated (anharmonic correction
# from the measured frequency shifts) and measured (van der Hoeven and
# Keesom 1965 at 4K, NBS tables at 10K, Meads et al. 1941 from 15 to 300K,
# Douglas and Dever 1954 at 400 and 500K). Ce: electronic heat capacity
# adopted there. Cv-Ce: at constant volume, from the measured values with
# Cp-Cv from expansion and compressibility data, and calculated. Theta:
# effective Debye temperature (K) of Cv-Ce calc. Blank cells are blank as
# printed.
T,C_calc,Cp-Ce_calc,Cp-Ce_expt,Ce,Cv-Ce_expt,Cv-Ce_calc,Theta_calc
0,,,,,,,103.5
4,0.13,0.13,0.13,0.01,0.13,0.13,98.0
10,2.92,2.93,2.78,0.03,2.78,2.93,85.2
15,7.06,7.07,7.18,0.05,7.18,7.06,87.2
20,10.93,10.95,10.94,0.07,10.92,10.92,89.2
25,14.05,14.08,13.99,0.07,13.95,14.03,90.5
30,16.38,16.43,16.43,0.07,16.36,16.36,91.2
35,18.11,18.18,18.21,0.07,18.12,18.08,92.1
40,19.41,19.50,19.50,0.07,19.38,19.37,92.8
50,21.14,21.28,21.26,0.08,21.07,21.09,94
60,22.20,22.39,22.34,0.09,22.09,22.13,95
80,23.33,23.60,23.56,0.12,23.18,23.24,97
100,23.89,24.25,24.27,0.15,23.78,23.78,98
150,24.46,25.02,25.04,0.22,24.28,24.28,
200,24.66,25.42,25.57,0.30,24.50,24.42,
250,24.76,25.72,25.99,0.37,24.62,24.45,
300,24.81,25.97,26.40,0.45,24.69,24.45,
400,24.86,,26.85,0.60,24.56,24.37,
500,24.89,,27.67,0.75,24.61,24.27,
''' ),
    'gilat1965_table1.csv' : ( *GILAT, '''\
# Gilat, Solid State Commun. 3 (1965) 101, Table 1 (p. 102): force constants
# (dyn/cm) of the general Born-von Karman model with eight neighbour shells
# fitted to the phonon dispersion of Pb measured at 100K by Brockhouse et
# al. (Phys. Rev. 128 (1962) 1099). Columns: position of the neighbour (in
# units of a/2), symbol and component as printed, value. The symbol of the
# last component of the seventh shell is hand-written (zeta).
position,symbol,value
"1/2 a(1,1,0)","alpha_1 <x,x>",3970
"1/2 a(1,1,0)","beta_1 <z,z>",-1110
"1/2 a(1,1,0)","gamma_1 <x,y>",4990
"1/2 a(2,0,0)","alpha_2 <x,x>",1540
"1/2 a(2,0,0)","beta_2 <y,y>",387
"1/2 a(2,1,1)","alpha_3 <x,x>",-126
"1/2 a(2,1,1)","beta_3 <y,y>",13
"1/2 a(2,1,1)","gamma_3 <y,z>",5
"1/2 a(2,1,1)","delta_3 <x,y>",-77
"1/2 a(2,2,0)","alpha_4 <x,x>",736
"1/2 a(2,2,0)","beta_4 <z,z>",127
"1/2 a(2,2,0)","gamma_4 <x,y>",616
"1/2 a(3,1,0)","alpha_5 <x,x>",-362
"1/2 a(3,1,0)","beta_5 <y,y>",-450
"1/2 a(3,1,0)","gamma_5 <z,z>",-482
"1/2 a(3,1,0)","delta_5 <x,y>",63
"1/2 a(2,2,2)","alpha_6 <x,x>",2
"1/2 a(2,2,2)","beta_6 <x,y>",4
"1/2 a(3,2,1)","alpha_7 <x,x>",-11
"1/2 a(3,2,1)","beta_7 <y,y>",108
"1/2 a(3,2,1)","gamma_7 <z,z>",33
"1/2 a(3,2,1)","delta_7 <y,z>",75
"1/2 a(3,2,1)","epsilon_7 <z,x>",-62
"1/2 a(3,2,1)","zeta_7 <x,y>",17
"1/2 a(4,0,0)","alpha_8 <x,x>",620
"1/2 a(4,0,0)","beta_8 <y,y>",467
''' ),
}

TABLES['peng1996_table1_pb.csv'] = ( *PENG, '''\
# Peng, Ren, Dudarev and Whelan, Acta Cryst. A52 (1996) 456, deposited
# supplement (IUCr deposit ZH0008), Table 1 (p. 4), column Pb (FCC): Debye-
# Waller factor B (Aa^2) calculated with the model of Sears and Shelley
# (Acta Cryst. A47 (1991) 441) for the frequency distribution of Stedman et
# al. (1967) at 80K. T in K.
T,B
1.0,0.1594
2.0,0.1597
3.0,0.1602
4.0,0.1610
5.0,0.1620
6.0,0.1632
7.0,0.1646
8.0,0.1662
9.0,0.1681
10.0,0.1701
15.0,0.1837
20.0,0.2027
25.0,0.1833
30.0,0.2200
40.0,0.2933
50.0,0.3665
60.0,0.4398
65.0,0.4764
70.0,0.5130
75.0,0.5496
77.0,0.5642
80.0,0.5862
85.0,0.6228
90.0,0.6593
100.0,0.7324
110.0,0.8055
120.0,0.8784
130.0,0.9514
140.0,1.0242
150.0,1.0970
160.0,1.1697
170.0,1.2423
180.0,1.3148
190.0,1.3873
200.0,1.4596
210.0,1.5318
220.0,1.6040
230.0,1.6760
240.0,1.7478
250.0,1.8196
260.0,1.8912
270.0,1.9627
280.0,2.0341
290.0,2.1053
293.0,2.1266
295.0,2.1408
300.0,2.1763
310.0,2.2472
320.0,2.3180
330.0,2.3885
340.0,2.4589
350.0,2.5291
375.0,2.7038
400.0,2.8773
450.0,3.2203
500.0,3.5574
600.0,4.2112
''' )

LISHER = ( '10.1107/S0567739476001101', (
    'E. J. Lisher, Acta Cryst. A32 (1976) 506' ) )
DAY = ( '10.1103/PhysRevB.52.168', (
    'J. T. Day, J. G. Mullen and R. C. Shukla, Phys. Rev. B 52 (1995) 168' ) )

TABLES['lisher1976_table1.csv'] = ( *LISHER, '''\
# Lisher, Acta Cryst. A32 (1976) 506, Table 1 (p. 507): Debye-Waller factor
# B (Aa^2) of Pb from Wilson plots of neutron powder diffraction (1.3649 Aa,
# ten reflexions, 222 left out), accurate to +-0.05 Aa^2 as stated there.
# B_a0: before correction for thermal diffuse scattering (TDS). B_ap_as:
# TDS corrected with the isotropic models of Paskin (1959) and Suortti
# (1967), one column as printed. B_aWC and B_aAWC: corrected with the
# anisotropic method of Walker and Chipman (1972), full and approximate.
# B_calc: calculated from the anharmonic pair potential fitted there. T in K.
T,B_a0,B_ap_as,B_aWC,B_aAWC,B_calc
296,2.06,2.19,2.21,2.22,2.21
396,3.13,3.29,3.31,3.32,3.35
445,3.82,4.07,4.08,4.09,4.03
495,4.64,4.89,4.91,4.93,4.83
550,5.46,5.75,5.78,5.79,5.86
''' )

TABLES['day1995_table1.csv'] = ( *DAY, '''\
# Day, Mullen and Shukla, Phys. Rev. B 52 (1995) 168, Table I (p. 173):
# parameters of the Debye-Waller factor from gamma-ray diffraction on single
# crystals (Cu and Ag 82K to 1086 and 1211K, Pb 82 to 507K), as printed,
# uncertainties in the last digits in brackets. Model (Eq. 2): <u_Q^2> =
# 3 hbar^2 T/(M k_B Theta^2) + m2 T^2 + m3 T^3. m4(h00) is the anisotropic
# term of Eq. 3. Units: Theta K, m2 Aa^2/K^2, m3 Aa^2/K^3, m4 Aa^4/K^3. The
# m2 of Pb is printed so in the table and in the text (p. 173).
crystal,Theta,m2,m3,m4_h00
Cu,312(3),4.1(1)e-9,5(6)e-13,2(3)e-13
Ag,214(4),38(10)e-10,7.4(9)e-12,1(2)e-12
Pb,83(10),61(16)e-9,3.8(3)e-11,4(6)e-12
''' )

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

# EXFOR subentries compared in README.md (total cross sections of solid
# lead, see there).
EXFOR = [ '14141002', '13761010', '11782007', '41323008', '20756002',
          '20756006', '30528007', '11361009', '14692003', '32912002',
          '22716005', '22104002', '20603006', '11947005' ]

def main():
    p = fetch.Provenance()
    # Kept: the note of the search across materials (made elsewhere).
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Pb_sg225.ncmat' )
    fetch.cod_cif( p, 9008477, note = ( 'Wyckoff 1963 (AMCSD 0011154), cited'
                                        ' by the old file, used' ) )
    fetch.cod_cif( p, 9012004, note = 'Straumanis 1949, 298.15K' )
    fetch.mp_cif( p, 20483, note = 'DFT' )
    fetch.janaf( p, 'Pb-002', note = 'Cp and S of crystalline Pb' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
