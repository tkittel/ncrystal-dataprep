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
# structures compared, the heat capacity and entropy of NIST-JANAF, total
# cross sections from EXFOR, and tables of publications (transcribed as
# printed, in CSV files). No phonons from DFT are used (see README.md).

import json

from ncdataprep import fetch

BUTT = ( '10.1107/S0108767387011929', (
    'N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44'
    ' (1988) 396' ) )
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )
DESAI = ( '10.1063/1.555794', (
    'P. D. Desai, J. Phys. Chem. Ref. Data 16 (1987) 91' ) )
POWELL = ( '10.1139/p77-204', (
    'B. M. Powell, P. Martel and A. D. B. Woods, Can. J. Phys. 55 (1977)'
    ' 1601' ) )
FN = ( '10.1103/PhysRev.130.1324', (
    'F. H. Featherston and J. R. Neighbours, Phys. Rev. 130 (1963) 1324' ) )

# Free reprints of the publications, where the table was read.
REPRINTS = {
    'desai1987_table9.csv' : 'https://srd.nist.gov/jpcrdreprint/1.555794.pdf',
}

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row Mo: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), averages of the
# measurements of Table 2. The other rows left out.
element,B_AA2,u_rms_AA,theta_K
Mo,0.25(2),0.098(4),388(15)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row Mo (bcc) of Table 1
# (p. 444): coefficients of their model of the Debye-Waller factor (nu_m in
# THz, T_m in K, the others dimensionless), fitted to the phonon density of
# states of their reference (aa), and of Table 2 (p. 445): B (Aa^2) at 293K
# of the model and measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
Mo,95.94,7.96,382,1.841,2.607,1.461,0.578,0.220(7),0.25(2)
''' ),
    'desai1987_table9.csv' : ( *DESAI, '''\
# Desai, Thermodynamic properties of manganese and molybdenum, J. Phys.
# Chem. Ref. Data 16 (1987) 91, Table 9 (p. 98): recommended low-temperature
# heat capacity Cp (J/(K mol)) of molybdenum in the normal state (below
# 0.912 K the column "nonsuperconductor in magnetic field", the
# superconducting values left out), all other rows. Below the table:
# electronic heat capacity gamma T with gamma = 1.85 +- 0.02 mJ/(K^2 mol),
# H(298.15 K) - H(0 K) = 4585 +- 10 J/mol and S(298.15 K) = 28.592 +- 0.08
# J/(K mol). Text of p. 98: Debye temperature at 0 K 430 +- 20 K (Table 8),
# the values below 4 K from Cp = gamma T + (1943.75/theta_D^3) T^3. Text of
# p. 101: uncertainty of Cp 3% below 10 K and 1.5% from 10 to 298.15 K.
T_K,Cp
0.4,0.000741
0.5,0.000928
0.6,0.00112
0.8,0.00149
0.912,0.00171
1,0.00187
2,0.00390
3,0.00621
4,0.00896
5,0.0121
6,0.0156
7,0.0194
8,0.0237
9,0.0284
10,0.0341
15,0.0834
20,0.213
25,0.428
30,0.770
35,1.265
40,1.909
50,3.698
60,5.912
70,8.079
75,9.112
80,10.094
90,11.910
100,13.498
110,14.875
120,16.101
125,16.658
130,17.178
140,18.099
150,18.889
160,19.571
170,20.154
175,20.420
180,20.662
190,21.113
200,21.521
210,21.890
220,22.228
225,22.388
230,22.540
240,22.821
250,23.064
260,23.275
270,23.461
273.15,23.515
280,23.626
290,23.777
298.15,23.900
''' ),
    'powell1977_table8.csv' : ( *POWELL, '''\
# Powell, Martel and Woods, Can. J. Phys. 55 (1977) 1601, Table 8 (pp.
# 1606-1608): phonon frequencies (THz) of Mo at 296 K measured by coherent
# inelastic neutron scattering, with their errors, along [xi00], [xixi0] and
# [xixixi] (xi in units of 2pi/a), branch names as printed (Sigma3
# polarised along [001], Sigma4 along [1-10], Lambda1(F1) and Lambda3(F3)
# continue beyond P at xi = 0.5 as F1 and F3). One line per printed value.
direction,branch,xi,frequency_THz,err_THz
[z00],Delta1,0.20,4.04,0.04
[z00],Delta1,0.30,5.68,0.08
[z00],Delta1,0.34,6.07,0.05
[z00],Delta1,0.36,6.30,0.07
[z00],Delta1,0.38,6.50,0.05
[z00],Delta1,0.40,6.72,0.05
[z00],Delta1,0.42,6.80,0.07
[z00],Delta1,0.44,6.93,0.07
[z00],Delta1,0.46,7.04,0.07
[z00],Delta1,0.50,7.32,0.10
[z00],Delta1,0.60,7.61,0.08
[z00],Delta1,0.70,7.60,0.10
[z00],Delta1,0.76,7.29,0.09
[z00],Delta1,0.80,7.17,0.07
[z00],Delta1,0.82,7.04,0.10
[z00],Delta1,0.84,6.88,0.20
[z00],Delta1,0.86,6.52,0.15
[z00],Delta1,0.88,6.43,0.20
[z00],Delta1,0.90,6.32,0.08
[z00],Delta1,0.92,5.95,0.07
[z00],Delta1,0.94,5.75,0.07
[z00],Delta1,0.96,5.57,0.07
[z00],Delta1,0.98,5.51,0.05
[z00],Delta1,1.00,5.52,0.04
[z00],Delta5,0.20,1.98,0.04
[z00],Delta5,0.40,3.93,0.06
[z00],Delta5,0.50,4.64,0.06
[z00],Delta5,0.60,5.18,0.05
[z00],Delta5,0.70,5.65,0.07
[z00],Delta5,0.80,6.00,0.08
[z00],Delta5,0.85,6.05,0.08
[z00],Delta5,0.90,5.92,0.07
[z00],Delta5,0.92,5.82,0.08
[z00],Delta5,0.94,5.72,0.08
[z00],Delta5,0.95,5.60,0.10
[z00],Delta5,0.96,5.59,0.08
[z00],Delta5,1.00,5.52,0.04
[zzz],Lambda1(F1),0.10,3.40,0.10
[zzz],Lambda1(F1),0.14,4.50,0.10
[zzz],Lambda1(F1),0.16,5.01,0.07
[zzz],Lambda1(F1),0.18,5.45,0.07
[zzz],Lambda1(F1),0.20,5.85,0.05
[zzz],Lambda1(F1),0.22,6.15,0.05
[zzz],Lambda1(F1),0.24,6.33,0.04
[zzz],Lambda1(F1),0.26,6.46,0.05
[zzz],Lambda1(F1),0.28,6.64,0.05
[zzz],Lambda1(F1),0.30,6.79,0.05
[zzz],Lambda1(F1),0.32,6.99,0.07
[zzz],Lambda1(F1),0.34,7.08,0.07
[zzz],Lambda1(F1),0.36,7.18,0.07
[zzz],Lambda1(F1),0.38,7.23,0.10
[zzz],Lambda1(F1),0.40,7.26,0.08
[zzz],Lambda1(F1),0.42,7.15,0.10
[zzz],Lambda1(F1),0.44,7.08,0.10
[zzz],Lambda1(F1),0.46,6.97,0.10
[zzz],Lambda1(F1),0.47,6.80,0.14
[zzz],Lambda1(F1),0.48,6.64,0.04
[zzz],Lambda1(F1),0.49,6.57,0.06
[zzz],Lambda1(F1),0.50,6.49,0.05
[zzz],Lambda1(F1),0.51,6.36,0.07
[zzz],Lambda1(F1),0.52,6.32,0.06
[zzz],Lambda1(F1),0.54,6.25,0.06
[zzz],Lambda1(F1),0.56,6.24,0.04
[zzz],Lambda1(F1),0.58,6.20,0.08
[zzz],Lambda1(F1),0.60,6.22,0.08
[zzz],Lambda1(F1),0.62,6.20,0.08
[zzz],Lambda1(F1),0.64,6.18,0.10
[zzz],Lambda1(F1),0.66,6.17,0.10
[zzz],Lambda1(F1),0.68,6.15,0.10
[zzz],Lambda1(F1),0.70,6.18,0.06
[zzz],Lambda1(F1),0.72,6.18,0.06
[zzz],Lambda1(F1),0.74,6.20,0.05
[zzz],Lambda1(F1),0.75,6.22,0.06
[zzz],Lambda1(F1),0.76,6.21,0.05
[zzz],Lambda1(F1),0.78,6.14,0.05
[zzz],Lambda1(F1),0.80,6.08,0.05
[zzz],Lambda1(F1),0.82,6.08,0.05
[zzz],Lambda1(F1),0.84,6.12,0.07
[zzz],Lambda1(F1),0.86,6.17,0.10
[zzz],Lambda1(F1),0.88,6.20,0.08
[zzz],Lambda1(F1),0.90,6.25,0.08
[zzz],Lambda1(F1),0.92,6.30,0.08
[zzz],Lambda1(F1),0.93,6.28,0.10
[zzz],Lambda1(F1),0.94,6.23,0.10
[zzz],Lambda1(F1),0.95,6.18,0.10
[zzz],Lambda1(F1),0.96,6.00,0.10
[zzz],Lambda1(F1),0.97,5.88,0.10
[zzz],Lambda1(F1),0.98,5.62,0.10
[zzz],Lambda1(F1),0.99,5.62,0.10
[zzz],Lambda1(F1),1.00,5.52,0.04
[zzz],Lambda3(F3),0.10,1.88,0.06
[zzz],Lambda3(F3),0.20,3.84,0.08
[zzz],Lambda3(F3),0.30,5.40,0.10
[zzz],Lambda3(F3),0.34,5.85,0.05
[zzz],Lambda3(F3),0.36,6.01,0.05
[zzz],Lambda3(F3),0.38,6.10,0.05
[zzz],Lambda3(F3),0.40,6.22,0.03
[zzz],Lambda3(F3),0.42,6.29,0.04
[zzz],Lambda3(F3),0.44,6.34,0.04
[zzz],Lambda3(F3),0.46,6.39,0.07
[zzz],Lambda3(F3),0.48,6.50,0.07
[zzz],Lambda3(F3),0.50,6.49,0.05
[zzz],Lambda3(F3),0.52,6.56,0.05
[zzz],Lambda3(F3),0.54,6.65,0.05
[zzz],Lambda3(F3),0.56,6.74,0.05
[zzz],Lambda3(F3),0.58,6.78,0.07
[zzz],Lambda3(F3),0.60,6.82,0.08
[zzz],Lambda3(F3),0.70,7.08,0.08
[zzz],Lambda3(F3),0.80,6.90,0.10
[zzz],Lambda3(F3),0.85,6.52,0.10
[zzz],Lambda3(F3),0.90,6.20,0.07
[zzz],Lambda3(F3),0.95,5.80,0.10
[zzz],Lambda3(F3),1.00,5.52,0.04
[zz0],Sigma1,0.10,2.92,0.07
[zz0],Sigma1,0.20,5.13,0.07
[zz0],Sigma1,0.25,6.00,0.06
[zz0],Sigma1,0.30,6.74,0.10
[zz0],Sigma1,0.35,7.25,0.10
[zz0],Sigma1,0.36,7.28,0.15
[zz0],Sigma1,0.38,7.42,0.15
[zz0],Sigma1,0.40,7.62,0.10
[zz0],Sigma1,0.42,7.73,0.10
[zz0],Sigma1,0.44,7.85,0.15
[zz0],Sigma1,0.45,8.00,0.20
[zz0],Sigma1,0.46,8.05,0.15
[zz0],Sigma1,0.48,8.12,0.15
[zz0],Sigma1,0.50,8.14,0.10
[zz0],Sigma3,0.10,1.40,0.04
[zz0],Sigma3,0.20,2.84,0.05
[zz0],Sigma3,0.30,4.12,0.06
[zz0],Sigma3,0.35,4.59,0.09
[zz0],Sigma3,0.40,4.82,0.08
[zz0],Sigma3,0.45,4.76,0.10
[zz0],Sigma3,0.50,4.56,0.06
[zz0],Sigma4,0.15,2.47,0.05
[zz0],Sigma4,0.25,3.93,0.08
[zz0],Sigma4,0.35,5.05,0.10
[zz0],Sigma4,0.45,5.70,0.10
[zz0],Sigma4,0.50,5.73,0.06
''' ),
    'powell1977_table9_mo.csv' : ( *POWELL, '''\
# Powell, Martel and Woods, Can. J. Phys. 55 (1977) 1601, Table 9 (p.
# 1609), column Mo: force constants (N/m) of the seventh-neighbour tensor
# Born-von Karman model fitted to Table 8 (296 K), with their errors, in
# the notation of Woods et al. (1962): neighbour position in units of a/2
# and the component of the force constant matrix. The alloy columns left
# out.
neighbour,constant,component,value_N_per_m,err_N_per_m
(111)a/2,alpha1,xx,16.51,0.41
(111)a/2,beta1,xy,11.78,0.54
(200)a/2,alpha2,xx,44.57,0.89
(200)a/2,beta2,yy,-2.69,0.42
(220)a/2,alpha3,xx,3.60,0.22
(220)a/2,beta3,zz,0.69,0.47
(220)a/2,gamma3,xy,1.72,0.37
(311)a/2,alpha4,xx,-2.65,0.42
(311)a/2,beta4,yy,-0.43,0.26
(311)a/2,gamma4,yz,0.71,0.32
(311)a/2,delta4,xy,0.26,0.24
(222)a/2,alpha5,xx,0.57,0.23
(222)a/2,beta5,xy,0.69,0.30
(400)a/2,alpha6,xx,3.97,0.56
(400)a/2,beta6,yy,0.85,0.43
(133)a/2,alpha7,xx,-0.75,0.21
(133)a/2,beta7,yy,0.29,0.16
(133)a/2,gamma7,yz,0.16,0.27
(133)a/2,delta7,xy,-0.06,0.20
''' ),
    'featherston1963_table4.csv' : ( *FN, '''\
# Featherston and Neighbours, Phys. Rev. 130 (1963) 1324, Table IV (p.
# 1327): elastic constants of Mo (1e12 dyn/cm^2) from 0 to 300 K by
# ultrasonic pulse echo along [110]: rho V^2 of the three waves along
# [110], (C11 + C12)/2 + C44, C44 and (C11 - C12)/2, read from smooth curves
# through the measured points, and C11, C12, the bulk modulus B and C12 -
# C44 derived from them.
T_K,rhoV1sq,rhoV2sq_C44,rhoV3sq,C11,C12,B,C12_minus_C44
0,4.3650,1.2503,1.3855,4.5002,1.7292,2.6529,0.4789
20,4.3639,1.2497,1.3855,4.4997,1.7287,2.6524,0.4790
40,4.3600,1.2488,1.3850,4.4962,1.7262,2.6495,0.4774
60,4.3557,1.2479,1.3840,4.4918,1.7238,2.6465,0.4759
80,4.3548,1.2468,1.3820,4.4900,1.7260,2.6473,0.4792
100,4.3495,1.2456,1.3807,4.4846,1.7232,2.6437,0.4776
120,4.3389,1.2446,1.3770,4.4713,1.7173,2.6353,0.4727
140,4.3292,1.2429,1.3719,4.4582,1.7144,2.6290,0.4715
160,4.3212,1.2402,1.3672,4.4482,1.7138,2.6253,0.4736
180,4.3160,1.2368,1.3662,4.4454,1.7130,2.6238,0.4762
200,4.3146,1.2333,1.3638,4.4451,1.7175,2.6267,0.4842
220,4.3127,1.2296,1.3595,4.4426,1.7236,2.6299,0.4940
240,4.3061,1.2257,1.3540,4.4344,1.7264,2.6291,0.5007
260,4.2988,1.2220,1.3487,4.4255,1.7281,2.6272,0.5061
280,4.2905,1.2188,1.3444,4.4161,1.7273,2.6236,0.5085
300,4.2825,1.2165,1.3417,4.4077,1.7243,2.6188,0.5078
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin,
               url = REPRINTS.get( fn, f'https://doi.org/{doi}' ), doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

# Total cross sections of Mo in EXFOR (see README.md for the search).
EXFOR = [ '30413002', '21278015', '21376005', '31594002', '11915002',
          '30795002', '31603002' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Mo_sg229.ncmat' )
    fetch.cod_cif( p, 9008543, note = 'Wyckoff 1963, cited by the file, used' )
    fetch.cod_cif( p, 9012432, note = 'Jette and Foote 1935, 298K' )
    fetch.mp_cif( p, 129, note = 'DFT' )
    fetch.janaf( p, 'Mo-002', note = 'Cp and S of crystalline Mo' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
