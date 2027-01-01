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
# structures compared (Antao et al. 2008 used), the phonons of phonondb (of
# the mirror image, P3_121) and the force constants of the Materials Project
# (VDOS curves and uij), the NIST-JANAF table of quartz, measured total
# cross sections from EXFOR, and tables of publications (transcribed):
# displacements, heat capacities and the phonon dispersion.

from ncdataprep import fetch

KIHARA1990_TABLE1 = """\
# K. Kihara, Eur. J. Mineral. 2 (1990) 63, Table 1 (p. 65): cell of the
# natural quartz crystal (a, c in Aa, V in Aa^3) against the temperature.
# Alpha quartz rows only (298 to 838 K): the 9 rows 848 to 1078 K (beta
# quartz) of the table are left out.
T_K,a_A,c_A,V_A3
298,4.9137(8),5.4047(12),113.01(5)
398,4.9209(4),5.4091(5),113.43(2)
498,4.9297(7),5.4151(10),113.97(4)
597,4.9384(7),5.4213(10),114.50(4)
697,4.9509(8),5.4285(11),115.23(5)
773,4.9628(9),5.4360(13),115.95(5)
813,4.9728(9),5.4425(12),116.56(5)
838,4.9841(12),5.4500(17),117.25(7)
"""

KIHARA1990_TABLE3 = """\
# K. Kihara, Eur. J. Mineral. 2 (1990) 63, Table 3 (p. 69): extinction
# parameter g' (x1e4), positions x, y, z and anisotropic b^ij (x1e4) of Si
# at (x,0,0) and O at (x,y,z) of alpha-quartz (P3_221, origin as in COD
# 9005017: z+2/3 gives the standard setting), as printed. Si: b12 = b22/2,
# b13 = b23/2. Si b23 at 773K: the minus sign is faint on the page, and
# -2 agrees with U23 = -0.00024 of COD 9005022 (the same refinement).
T_K,g',Si_x,Si_b11,Si_b22,Si_b33,Si_b23,O_x,O_y,O_z,O_b11,O_b22,O_b33,O_b12,O_b13,O_b23
298,2.8(2),4697(1),80(2),61(3),45(2),-3(2),4133(3),2672(3),1188(2),179(5),130(5),85(3),102(4),-26(3),-41(3)
398,2.5(1),4709(1),105(2),81(3),57(2),-2(2),4138(4),2654(3),1206(2),232(6),175(6),109(3),134(5),-32(4),-54(3)
498,1.9(1),4723(1),124(2),98(2),67(1),-3(1),4141(3),2630(3),1224(2),282(5),208(5),131(3),162(4),-39(3),-68(3)
597,0.8(1),4740(1),148(2),117(2),82(2),-1(2),4149(4),2600(3),1246(2),334(6),260(6),162(3),195(5),-43(4),-86(4)
697,0.8(1),4764(1),176(3),135(3),95(2),-1(2),4157(4),2555(4),1281(3),394(9),316(7),196(4),228(6),-50(5),-113(5)
773,0.8(1),4791(2),198(3),152(4),107(2),-2(2),4159(5),2503(5),1321(3),451(11),364(10),233(5),262(8),-51(6),-133(6)
813,0.7(1),4816(2),219(3),172(4),118(2),4(2),4173(5),2474(5),1363(3),487(11),417(10),262(5),286(8),-48(6),-150(6)
838,0.3(1),4855(2),237(4),192(4),123(2),3(2),4174(5),2397(5),1422(4),515(13),481(12),302(5),312(10),-48(7),-182(7)
"""

WRIGHT1981_TABLE1 = """\
# A. F. Wright and M. S. Lehmann, J. Solid State Chem. 36 (1981) 371,
# Table I (p. 375), room temperature (25C) columns: neutron diffraction on
# a single crystal (this work) and the X-ray refinement of Le Page and
# Donnay (1976) as quoted there. Same origin as Kihara (1990). Uij in Aa^2.
# O x of this work is printed with a stray parenthesis, "(0.4136(1)".
Parameter,This work,Le Page and Donnay (1)
Si x,0.4701(1),0.46987(9)
Si B,,
Si U11,0.0056(2),0.0066(1)
Si U22,0.0039(2),0.0051(2)
Si U33,0.0052(2),0.0060(1)
Si U12,1/2 U22,1/2 U22
Si U13,1/2 U23,1/2 U23
Si U23,-0.0006(2),-0.0003(1)
O x,0.4136(1),0.4141(2)
O y,0.2676(1),0.2681(2)
O z,0.1191(1),0.1188(1)
O U11,0.0137(2),0.0156(4)
O U22,0.0093(2),0.0115(3)
O U33,0.0109(1),0.0119(3)
O U12,0.0078(1),0.0092(3)
O U13,-0.0030(1),-0.0029(3)
O U23,-0.0048(1),-0.0046(2)
R %,1.9,1.6
"a (A) (footnote, room temperature)",4.9134,4.9134
"c (A) (footnote, room temperature)",5.4052,5.4052
"Space group (footnote, room temperature)",P3_2 21,P3_2 21
"""

LEVIEN1980_TABLE3 = """\
# L. Levien, C. T. Prewitt and D. J. Weidner, Am. Mineral. 65 (1980) 920,
# Table 3 (p. 921), column 1 atm: X-ray diffraction on a single crystal at
# room temperature. beta_ij x1e2 as printed (Si: beta12 = beta22/2,
# beta23 = 2 beta13). Same origin as Kihara (1990).
Parameter,1 atm
x(Si),0.4697(1)
x(O),0.4135(3)
y(O),0.2669(2)
z(O),0.1191(2)
B(Si),0.62(2)
B(O),1.05(2)
beta11(Si) x1e2,0.93(2)
beta22(Si) x1e2,0.78(2)
beta33(Si) x1e2,0.49(2)
beta13(Si) x1e2,-0.001(7)
beta11(O) x1e2,1.90(6)
beta22(O) x1e2,1.44(5)
beta33(O) x1e2,0.83(3)
beta12(O) x1e2,1.06(5)
beta13(O) x1e2,-0.25(3)
beta23(O) x1e2,-0.35(3)
"""

CORRUCCINI1960_QUARTZ = """\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 17), columns Quartz, SiO2: smoothed specific heat Cp (J/(g
# K)) and enthalpy H-H0 (J/g) from 10 to 300K, from Anderson (1936) and
# Westrum (1955, as in Lord and Morrow 1957). Stated accuracy at best about
# 1% up to 20K and 0.2% above 40K.
T (K),Cp (J/(g K)),H-H0 (J/g)
10,0.0007,0.001
15,.0040,.012
20,.0113,.049
25,.0221,.131
30,.0353,.273
40,.0653,.773
50,.0969,1.583
60,.129,2.71
70,.162,4.17
80,.195,5.95
90,.228,8.07
100,.261,10.51
120,.325,16.37
140,.385,23.48
160,.441,31.75
180,.494,41.1
200,.543,51.5
220,.588,62.8
240,.631,75.0
260,.671,88.0
280,.709,101.8
300,.745,116.4
"""

HEMINGWAY1987_TABLE2 = """\
# B. S. Hemingway, Am. Mineral. 72 (1987) 273, Table 2 (p. 274):
# experimental DSC heat capacities of quartz (NBS SRM 1654, powder), all
# series. alpha-beta transition near 847K.
series,T (K),Cp (J/(mol K))
1,340.3,48.78
1,350.1,49.48
1,359.9,50.24
1,369.6,50.93
1,379.4,51.68
1,389.2,52.41
1,399.0,53.06
1,408.8,53.76
1,418.6,54.44
1,428.4,55.10
1,438.3,55.72
1,448.3,56.30
1,458.3,56.86
1,468.2,57.56
1,478.2,58.28
1,488.1,58.88
1,498.1,59.54
1,508.0,60.18
1,518.0,60.93
1,527.9,61.76
1,537.9,62.26
1,546.9,62.93
2,528.5,61.83
2,538.4,62.00
2,548.4,62.17
2,558.3,62.68
2,568.3,63.46
2,578.2,63.94
2,588.1,64.44
2,597.1,64.88
3,537.9,62.03
3,547.8,62.50
3,557.8,62.94
3,567.8,63.51
3,577.7,63.96
3,587.7,64.52
3,596.6,65.08
4,797.7,74.36
4,807.7,75.14
4,817.6,77.14
4,827.6,79.51
4,837.5,85.14
4,845.4,236.0
5,587.7,64.74
5,597.6,65.19
5,607.6,65.45
5,617.5,66.00
5,627.5,66.28
5,637.4,66.74
5,647.4,67.14
5,657.4,67.54
5,667.3,68.19
5,677.3,68.60
5,687.2,69.12
5,696.2,69.61
6,587.7,64.93
6,597.6,65.37
6,607.6,65.56
6,617.5,66.08
6,627.5,66.43
6,637.4,66.84
6,647.4,67.06
6,657.4,67.60
6,667.3,68.22
6,677.3,68.82
6,687.2,69.32
6,696.2,69.55
7,687.2,69.64
7,697.2,69.79
7,707.1,69.95
8,717.1,70.27
8,727.0,70.83
8,737.0,71.43
8,745.7,71.57
9,746.9,71.58
9,756.9,71.81
9,766.9,72.64
9,776.8,72.63
9,786.8,73.40
10,796.7,73.98
10,806.7,74.82
10,816.6,76.90
10,826.6,79.32
11,816.1,77.32
11,821.1,77.41
11,826.1,78.73
11,831.0,80.46
11,836.0,82.62
11,838.5,85.98
11,840.9,88.33
11,841.9,90.52
11,842.9,92.93
11,843.9,99.91
11,844.9,186.3
11,845.9,282.0
11,846.9,116.7
11,847.9,76.61
11,848.9,71.61
11,850.9,70.50
11,855.5,69.36
11,860.1,68.48
11,865.1,68.56
11,873.7,68.44
12,864.7,68.96
12,874.4,68.08
12,884.0,68.96
12,892.7,69.25
13,865.2,68.40
13,874.9,68.62
14,796.7,73.97
14,806.7,74.81
14,816.6,76.87
14,826.6,79.31
15,913.5,68.29
15,932.8,68.31
15,941.5,68.64
16,913.5,68.41
16,923.1,68.67
16,932.8,68.23
16,941.5,69.02
17,989.6,69.25
"""

STRAUCH1993_TABLE1 = """\
# D. Strauch and B. Dorner, J. Phys.: Condens. Matter 5 (1993) 6149, Table
# 1 (p. 6150): Delta1 phonon frequencies (THz) at 20K for q = [0,0,xi] along
# Gamma-A ([0,0,0.5] is the zone boundary), branches nu1 to nu9.
xi,nu1,nu2,nu3,nu4,nu5,nu6,nu7,nu8,nu9
0.0,,6.53,10.44,12.36,14.09,15.80,,32.48,36.70
0.1,,6.56,9.94,12.10,13.99,16.40,,32.39,
0.2,2.10,6.64,9.21,12.50,14.00,16.77,,32.46,
0.3,2.91,6.40,8.52,12.66,13.92,16.96,,32.45,36.76
0.4,3.31,,8.09,12.75,13.87,17.21,,32.48,36.59
0.5,3.77,,8.12,12.80,13.93,17.57,,32.48,36.41
"""

STRAUCH1993_TABLE2 = """\
# D. Strauch and B. Dorner, J. Phys.: Condens. Matter 5 (1993) 6149, Table
# 2 (p. 6151): Delta2 phonon frequencies (THz) at 20K for q = [0,0,xi] along
# Gamma-A ([0,0,0.5] is the zone boundary), branches nu1 to nu9.
xi,nu1,nu2,nu3,nu4,nu5,nu6,nu7,nu8,nu9
0.0,,3.84,7.95,11.82,13.50,20.91,23.85,32.16,34.86
0.1,,3.76,8.26,,,20.23,,,35.29
0.2,1.86,3.71,,,,19.57,,,35.55
0.3,3.30,3.82,8.38,,,18.88,,,35.82
0.4,3.70,4.38,8.42,13.14,14.00,18.12,,,36.15
0.5,3.77,,8.12,12.80,13.93,17.57,,32.48,36.41
"""

STRAUCH1993_TABLE3 = """\
# D. Strauch and B. Dorner, J. Phys.: Condens. Matter 5 (1993) 6149, Table
# 3 (p. 6151): Delta3 phonon frequencies (THz) at 20K for q = [0,0,xi] along
# Gamma-A ([0,0,0.5] is the zone boundary), branches nu1 to nu9.
xi,nu1,nu2,nu3,nu4,nu5,nu6,nu7,nu8,nu9
0.0,,3.84,7.95,11.82,13.50,20.91,23.85,32.16,34.86
0.1,0.81,4.05,7.80,11.58,13.55,21.86,,,34.57
0.2,1.25,4.32,,11.58,13.24,22.28,,,34.22
0.3,1.47,4.69,6.80,11.62,12.87,23.19,23.67,,34.07
0.4,1.53,5.13,6.40,11.89,12.57,23.15,23.54,,33.92
0.5,1.90,5.15,6.07,12.31,12.60,23.45,,,33.94
"""

STRAUCH1993_TABLE4 = """\
# D. Strauch and B. Dorner, J. Phys.: Condens. Matter 5 (1993) 6149, Table
# 4 (p. 6151): T1 phonon frequencies (THz) at 20K for q = [xi,0,0] along
# Gamma-K-M ([0.5,0,0] is the M point), branches nu1 to nu13.
xi,nu1,nu2,nu3,nu4,nu5,nu6,nu7,nu8,nu9,nu10,nu11,nu12,nu13
0.0,,3.84,6.21,7.95,10.68,12.03,13.92,15.27,20.91,24.21,32.55,34.86,37.05
0.05,,,,8.12,10.76,12.16,14.1,16.09,,,32.66,35.50,37.40
0.10,1.95,4.52,6.53,8.55,10.13,12.43,13.90,16.10,,24.60,32.74,35.00,37.10
0.15,,,6.60,8.94,9.83,12.80,13.73,16.15,22.13,24.53,,,
0.20,3.07,5.66,6.79,9.08,10.00,12.63,13.64,16.29,22.08,24.75,32.66,35.50,37.00
0.25,,6.05,6.86,8.77,10.60,12.40,13.78,16.70,22.31,24.88,32.54,36.13,
0.30,3.81,6.17,6.83,8.79,11.21,12.22,13.88,16.94,22.60,24.60,32.60,35.50,
0.35,,6.13,6.9,,11.60,12.00,14.13,17.70,22.50,24.29,,,
0.40,4.27,5.90,7.06,,11.12,12.39,14.18,18.67,22.43,24.29,32.63,35.00,
0.45,,,7.26,,10.59,12.60,14.27,19.10,21.90,24.35,,,
0.50,4.29,5.48,7.22,,10.30,12.76,14.20,19.30,21.60,24.50,33.00,35.00,
"""

REFS = {
    'kihara1990' : ( 'K. Kihara, Eur. J. Mineral. 2 (1990) 63',
                     '10.1127/ejm/2/1/0063' ),
    'wright1981' : ( 'A. F. Wright and M. S. Lehmann, J. Solid State Chem. '
                     '36 (1981) 371', '10.1016/0022-4596(81)90449-7' ),
    'levien1980' : ( 'L. Levien, C. T. Prewitt and D. J. Weidner, Am. '
                     'Mineral. 65 (1980) 920',
                     'https://www.minsocam.org/ammin/AM65/AM65_920.pdf' ),
    'corruccini1960' : ( 'R. J. Corruccini and J. J. Gniewek, NBS Monograph '
                         '21 (1960)', '10.6028/NBS.MONO.21' ),
    'hemingway1987' : ( 'B. S. Hemingway, Am. Mineral. 72 (1987) 273',
                        'https://www.minsocam.org/ammin/AM72/AM72_273.pdf' ),
    'strauch1993' : ( 'D. Strauch and B. Dorner, J. Phys.: Condens. Matter 5 '
                      '(1993) 6149', '10.1088/0953-8984/5/34/003' ) }

def tables( p ):
    for fn, text, key in (
            ( 'kihara1990_table1.csv', KIHARA1990_TABLE1, 'kihara1990' ),
            ( 'kihara1990_table3.csv', KIHARA1990_TABLE3, 'kihara1990' ),
            ( 'wright1981_table1.csv', WRIGHT1981_TABLE1, 'wright1981' ),
            ( 'levien1980_table3.csv', LEVIEN1980_TABLE3, 'levien1980' ),
            ( 'corruccini1960_quartz.csv', CORRUCCINI1960_QUARTZ,
              'corruccini1960' ),
            ( 'hemingway1987_table2.csv', HEMINGWAY1987_TABLE2,
              'hemingway1987' ),
            ( 'strauch1993_table1.csv', STRAUCH1993_TABLE1, 'strauch1993' ),
            ( 'strauch1993_table2.csv', STRAUCH1993_TABLE2, 'strauch1993' ),
            ( 'strauch1993_table3.csv', STRAUCH1993_TABLE3, 'strauch1993' ),
            ( 'strauch1993_table4.csv', STRAUCH1993_TABLE4, 'strauch1993' ) ):
        # (publications without a DOI: the address of the free PDF)
        origin, ref = REFS[key]
        doi = None if ref.startswith( 'https:' ) else ref
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}' if doi
               else ref, terms = 'publication-values',
               note = 'values transcribed from the table',
               **( { 'doi' : doi } if doi else {} ) ).write_text( text )

# EXFOR subentries of quartz: single crystals (Harvey et al., ORELA, and
# Rustad et al.), a powder or crystals at epithermal energies (Waschkowski,
# Rayburn) and vitreous silica (Blostein et al., not a crystal).
EXFOR = ( '14225002', '11586002', '20603002', '11026013', '31503002' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'SiO2-alpha_sg154_AlphaQuartz.ncmat' )
    fetch.cod_cif( p, 9013321, note = ( 'Antao et al. 2008, X-ray powder, '
                                        'structure used' ) )
    fetch.cod_cif( p, 9005017, note = ( 'Kihara 1990, X-ray single crystal, '
                                        '298K, compared' ) )
    fetch.cod_cif( p, 2300370, note = ( 'Lignie et al. 2012, X-ray single '
                                        'crystal, 298K, compared' ) )
    fetch.cod_cif( p, 9000775, note = 'Levien et al. 1980, compared' )
    fetch.cod_cif( p, 5000035, note = 'Will et al. 1988, compared' )
    fetch.cod_cif( p, 2100188, note = ( 'Caspi et al. 2005, quartz refined '
                                        'along in a study of aragonite, '
                                        'compared' ) )
    fetch.mp_cif( p, 6930, note = 'DFT' )
    fetch.mp_force_constants( p, 6930, note = ( 'DFT (VASP, pheasy), at '
                                                'its relaxed cell' ) )
    fetch.mp_born( p, 6930 )
    fetch.phonondb( p, 7000, 'ee371b43-32fd-4451-a705-f02fe8f2fb2d',
                    note = 'P3_121 (other hand), compared' )
    fetch.janaf( p, 'O-037', note = 'quartz' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
