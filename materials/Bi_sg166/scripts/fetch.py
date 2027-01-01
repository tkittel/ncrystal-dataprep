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
# structures compared (with the uij of Wei et al. 2019), mp-23152, the total
# cross sections from EXFOR, and tables of publications (transcribed as
# printed, in CSV files). phonondb and the Materials Project have no phonons
# of Bi (see README.md).

from ncdataprep import fetch

URL = { '10.2172/4497956' : 'https://www.osti.gov/servlets/purl/4497956' }

TABLES = {
    'yarnell1964_table1.csv' : ( '10.1147/rd.83.0234', (
        'J. L. Yarnell, J. L. Warren, R. G. Wenzel and S. H. Koenig, IBM '
        'J. Res. Dev. 8 (1964) 234' ), '''\
# Yarnell, Warren, Wenzel and Koenig, IBM J. Res. Dev. 8 (1964) 234,
# Table 1: phonon frequencies of Bi (single crystal) measured by inelastic
# neutron scattering, in 1e13 rad/s, against the reduced wave vector z
# along the trigonal axis [001] (to the zone boundary T at z=1) at 75 and
# 300K, and longitudinal branches along the binary axis [100] at 75K.
# Empty: not given.
z,TA001_75K,TA001_300K,TO001_75K,TO001_300K,LA001_75K,LA001_300K,LO001_75K,LO001_300K,LA100_75K,LO100_75K
0.0,,,1.40,1.36,,,1.90,1.88,,1.40
0.1,,,1.42,1.41,,,1.89,1.89,,
0.2,,,1.51,1.51,,,1.92,1.87,,1.61
0.3,,,1.61,1.61,,,1.97,1.93,,1.74
0.4,0.354,0.36,1.71,1.71,0.622,0.62,2.01,1.97,0.95,1.83
0.5,0.435,0.44,1.79,1.78,0.765,0.77,2.04,2.00,0.98,1.85
0.6,0.523,0.52,1.88,1.84,0.883,0.88,2.05,2.05,0.92,1.86
0.7,0.603,0.60,1.88,1.86,0.984,0.97,2.06,2.02,0.75,1.84
0.8,0.665,0.66,1.91,1.87,1.04,1.04,2.05,2.01,0.61,1.80
0.9,0.706,0.69,1.92,1.91,1.11,1.10,2.03,1.99,0.54,1.73
1.0,0.730,0.70,1.91,1.89,1.13,1.13,2.04,2.02,0.50,1.68
''' ),
    'yarnell1964_table2.csv' : ( '10.1147/rd.83.0234', (
        'J. L. Yarnell, J. L. Warren, R. G. Wenzel and S. H. Koenig, IBM '
        'J. Res. Dev. 8 (1964) 234' ), '''\
# Yarnell, Warren, Wenzel and Koenig, IBM J. Res. Dev. 8 (1964) 234,
# Table 2 (p. 239): interplanar force constants (1e3 dyn/cm, i.e. N/m) for
# waves along the trigonal axis, transverse T(001) and longitudinal L(001),
# fitted to Table 1 at 75 and 300 K. Each case has three acceptable sets
# (set 1 to 3, in the printed order, each row used together). K_2, K_4 and
# the standard deviation SD_K from the scatter of the points are printed
# once per case (the authors put the real uncertainty two or three times
# higher). Mass per atom used: 3.470e-22 g (p. 238). unsure: 0 read without
# doubt.
mode,T_K,set,K_L1,K_R1,K_2,K_L3,K_R3,K_4,SD_K,unsure
T(001),75,1,41.28,-23.09,9.68,12.95,2.89,1.48,0.14,0
T(001),75,2,46.84,3.87,,-14.01,-2.67,,,0
T(001),75,3,47.97,-0.28,,-9.86,-3.80,,,0
T(001),300,1,40.56,-22.60,9.35,12.60,2.52,1.72,0.22,0
T(001),300,2,45.10,5.79,,-15.78,-2.01,,,0
T(001),300,3,47.34,-2.51,,-7.49,-4.25,,,0
L(001),75,1,55.51,17.11,7.99,-11.20,0.33,1.09,0.24,0
L(001),75,2,56.08,-10.04,,15.95,-0.23,,,0
L(001),75,3,58.88,4.69,,1.22,-3.04,,,0
L(001),300,1,53.08,17.61,7.80,-11.65,1.10,0.97,0.40,0
L(001),300,2,55.17,-7.07,,13.03,-0.99,,,0
L(001),300,3,56.86,1.16,,4.81,-2.68,,,0
''' ),
    'smith1967_table1.csv' : ( '10.2172/4497956', (
        'H. G. Smith, Los Alamos Scientific Laboratory report LA-3773 '
        '(1967)' ), '''\
# Smith, LA-3773 (1967), Table 1: lattice parameters of Bi (hexagonal
# axes) and the positional parameter u at 298, 78 and 4.2K. Empty: not
# given.
parameter,T298K,T78K,T4.2K
alpha (deg),57.23,57.30,
u,0.23398,0.23400,0.23407
c_H(A),11.862,11.814,11.797
a_H(A),4.546,4.535,
''' ),
    'smith1967_table8.csv' : ( '10.2172/4497956', (
        'H. G. Smith, Los Alamos Scientific Laboratory report LA-3773 '
        '(1967)' ), '''\
# Smith, LA-3773 (1967), Table 8: phonon frequencies of Bi measured on
# a single crystal at 75K by inelastic neutron scattering, for propagation
# along the binary direction (Gamma-X), in 1e13 rad/s, against the
# reduced wave vector z (q = z times half the first reciprocal lattice
# vector along the direction). Columns: the branches of the
# representations Sigma1 (three) and Sigma2 (three), in the order printed.
# Empty: not measured.
z,S1a,S1b,S1c,S2a,S2b,S2c
0,,1.40,1.90,,,1.40
0.1,,,,,,
0.2,0.69,,,,,
0.3,0.94,,,0.33,0.45,
0.4,1.05,1.79,,0.40,0.53,1.80
0.5,1.03,1.85,,,0.60,
0.6,0.93,1.88,,0.56,0.59,1.80
0.7,0.80,1.84,,,,
0.8,0.72,1.75,,,0.64,1.80
0.9,,1.68,,0.56,,
1.0,0.60,1.67,1.90,0.50,0.65,1.80
''' ),
    'smith1967_table9.csv' : ( '10.2172/4497956', (
        'H. G. Smith, Los Alamos Scientific Laboratory report LA-3773 '
        '(1967)' ), '''\
# Smith, LA-3773 (1967), Table 9: phonon frequencies of Bi measured on
# a single crystal at 75K by inelastic neutron scattering, for propagation
# along Gamma-X in the mirror plane (the direction Smith calls rx, towards
# the same point X as the binary direction), in 1e13 rad/s, against the
# reduced wave vector z. Columns: the branches of the representations
# sigma1 (four) and sigma2 (TA and TO), in the order printed. Empty: not
# measured.
z,s1a,s1b,s1c,s1d,s2TA,s2TO
0,,,1.40,1.90,,1.40
0.1,,,1.50,,,
0.2,,,1.68,1.88,,1.58
0.3,,0.76,,,,
0.4,0.37,0.91,1.83,1.87,0.40,1.65
0.5,0.46,0.96,1.85,,,
0.6,0.52,0.92,1.82,1.85,0.47,1.68
0.7,,0.84,,,,
0.8,0.59,0.73,1.79,1.90,0.49,1.69
0.9,,0.66,,1.85,,
1.0,0.60,0.65,1.80,1.90,0.50,1.67
''' ),
    'smith1967_table12.csv' : ( '10.2172/4497956', (
        'H. G. Smith, Los Alamos Scientific Laboratory report LA-3773 '
        '(1967)' ), '''\
# Smith, LA-3773 (1967), Table 12: force constants of the
# second-neighbour Born-von Karman model of Bi fitted to the phonons
# measured along the trigonal direction (Yarnell et al. 1964), in 1e4
# dyn/cm, with their standard deviations.
constant,value,error
1K11,0.208,0.004
1K22,2.489,0.011
1K23,2.072,0.008
1K33,1.725,0.012
2K11,0.144,0.005
2K22,0.397,0.005
2K23,-0.030,0.003
2K33,0.757,0.007
''' ),
    'smith1967_table13.csv' : ( '10.2172/4497956', (
        'H. G. Smith, Los Alamos Scientific Laboratory report LA-3773 '
        '(1967)' ), '''\
# Smith, LA-3773 (1967), Table 13: force constants of the
# fourth-neighbour axially symmetric model of Bi, in 1e4 dyn/cm, with
# their standard deviations (empty where the value was fixed by the
# constraints of the model).
constant,value,error,fixed
1K11,-0.046,0.008,
1K22,2.981,0.008,
1K23,2.360,0.008,
1K33,1.878,,yes
2K11,-0.689,0.003,
2K22,0.021,0.003,
2K23,0.422,0.004,
2K33,0.210,,yes
A3,0.114,0.005,
B3,-0.002,,yes
A4,-0.032,0.001,
B4,0.337,,yes
''' ),
    'cetas1969_table3.csv' : ( '10.1103/PhysRev.182.679', (
        'T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 '
        '(1969) 679' ), '''\
# Cetas, Holste and Swenson, Phys. Rev. 182 (1969) 679, Table III
# (p. 681), column Bi: total heat capacity Cp of Bi as measured
# (mJ/(K mol)) and the Debye temperature Theta (K) from
# Cp - a1 T = D(Theta/T), 1 to 4.2K (T58 scale).
T_K,cp_mJ_per_K_mol,theta_K
1.0,1.117,120.5
1.5,3.784,120.3
2.0,9.284,118.8
2.5,19.15,116.7
3.0,35.64,113.8
3.5,61.87,110.5
3.8,83.84,108.4
4.0,101.7,107.0
4.2,122.7,105.5
''' ),
    'cetas1969_table4.csv' : ( '10.1103/PhysRev.182.679', (
        'T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 '
        '(1969) 679' ), '''\
# Cetas, Holste and Swenson, Phys. Rev. 182 (1969) 679, Table IV,
# column Bi: total heat capacity Cp of Bi as measured (mJ/(K mol)) and the
# Debye temperature Theta (K), electronic term neglected, 3.8 to 30K.
# Rows printed as dots are left out, digit groups printed with spaces
# (e.g. 10 190) are joined.
T_K,cp_mJ_per_K_mol,theta_K
3.8,83.21,108.7
4.0,101.00,107.2
4.2,121.7,105.8
5.0,237.3,100.8
6.0,464.0,96.7
7.0,783.8,94.7
8.0,1188,94.0
9.0,1656,94.3
10.0,2164,95.3
11.0,2695,96.7
12.0,3236,98.4
13.0,3777,100.3
14.0,4314,102.2
15.0,4846,104.2
16.0,5372,106.2
17.0,5892,108.0
18.0,6406,109.9
19.0,6912,111.6
20.0,7408,113.3
21.0,7892,114.9
22.0,8364,116.4
23.0,8828,117.9
24.0,9286,119.3
25.0,9741,120.5
26.0,10190,121.6
27.0,10640,122.7
28.0,11060,123.7
29.0,11480,124.6
30.0,11890,125.4
''' ),
    'cetas1969_table6.csv' : ( '10.1103/PhysRev.182.679', (
        'T. C. Cetas, J. C. Holste and C. A. Swenson, Phys. Rev. 182 '
        '(1969) 679' ), '''\
# Cetas, Holste and Swenson, Phys. Rev. 182 (1969) 679, Table VI:
# coefficients of C = a1 T + a3 T^3 + a5 T^5 for Bi (a1 in uJ/(K^2 mol),
# a3 in uJ/(K^4 mol), a5 in nJ/(K^6 mol) as printed) and Theta0 (K), from
# Phillips (0.4-2K, as deduced by Cetas et al.), Taylor, and Cetas et al.
# (1.1-2K).
source,a1,a3,a5,theta0_K
Phillips,21,1114,16.7,120.4
Taylor,7,1108,-12,120.6
Cetas,51,1037,27.4,123.4
''' ),
    'anderson1930_table2.csv' : ( '10.1021/ja01370a019', (
        'C. T. Anderson, J. Am. Chem. Soc. 52 (1930) 2720' ), '''\
# Anderson, J. Am. Chem. Soc. 52 (1930) 2720, Table II, columns Bi: heat
# capacity Cp of Bi in calories (1 cal = 4.184 J) per gram formula weight,
# in the order printed (the row 63.4K is printed so, between 64.7 and
# 71.1K).
T_K,cp_cal_per_K_mol
60.8,4.631
64.7,4.771
63.4,4.851
71.1,5.040
74.6,5.216
101.3,5.464
111.2,5.674
125.1,5.813
137.2,5.761
150.2,5.817
162.5,5.869
176.8,5.899
187.7,5.924
198.9,5.976
208.8,5.974
218.8,5.980
258.1,5.874
266.3,6.058
272.8,6.083
285.3,6.139
295.2,6.089
298.2,6.104
''' ),
    'anderson1930_table3.csv' : ( '10.1021/ja01370a019', (
        'C. T. Anderson, J. Am. Chem. Soc. 52 (1930) 2720' ), '''\
# Anderson, J. Am. Chem. Soc. 52 (1930) 2720, Table III, column Bi:
# entropy (cal/(K mol)) from 0 to 56.2K (extrapolated with a Debye
# function of 147K), from 56.2 to 298.1K (graphical integration of the
# measured Cp), and S298 (uncertainty 0.3).
part,s_cal_per_K_mol
extrapolated 0-56.2K,3.13
measured 56.2-298.1K,9.31
S298,12.4
''' ),
    'keinert1992_table.csv' : ( '10.1515/kern-1992-570412', (
        'J. Keinert, S. Kaefer and M. Mattes, Kerntechnik 57 (1992) 233' ), '''\
# Keinert, Kaefer and Mattes, Kerntechnik 57 (1992) 233, table of the
# effective temperatures and Debye-Waller integrals of their phonon
# spectrum of Bi: T (K), effective temperature Tbar (K), Tbar/T, I_DW
# (1/eV) and I_DW/M (1/(eV u)).
T_K,Tbar_K,Tbar_over_T,I_DW_per_eV,I_DW_over_M
77.0,88.87,1.154,533.0805,2.55086
293.6,296.85,1.011,1946.324,9.31343
500.0,501.91,1.004,3307.256,15.8257
''' ),
}

# EXFOR subentries of total cross sections compared in scripts/plots.py.
EXFOR = [ '12243002', '12243005', '12675002', '12675003', '13761011',
          '30528008', '21278021', '21278022', '21278023', '13733010',
          '14689008', '30747003', '22716006', '41382009', '32848002',
          '32911002', '32911004' ]

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, doi = doi,
               url = URL.get( doi, f'https://doi.org/{doi}' ),
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Bi_sg166.ncmat' )
    fetch.cod_cif( p, 2310889, note = ( 'Cucka and Barrett 1962, room'
                                        ' temperature, cited by the data'
                                        ' file, used' ) )
    fetch.cod_cif( p, 7123352, note = ( 'Wei et al. 2019, 298K, uij (shape'
                                        ' used)' ) )
    fetch.cod_cif( p, 7123351, note = 'Wei et al. 2019, 100K, uij' )
    for codid in ( 5000215, 9008576 ):
        fetch.cod_cif( p, codid, note = 'cited as compatible by the data file' )
    fetch.mp_cif( p, 23152, note = 'DFT (PBE), no phonons' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
