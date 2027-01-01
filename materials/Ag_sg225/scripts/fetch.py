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
# structure (COD) and of the Materials Project entry, and the total cross
# sections shown on the validation page (EXFOR). The note materialsproject.md
# was written by a search across materials and is kept with its entry. Also
# the phonons and force constants of silver of Drexel 1972 and the force
# constants of Table 5 of Dutton et al. 1972 and of Kamitakahara and
# Brockhouse 1969, and the low temperature heat
# capacity and elastic constants compiled by Smith and Fickett 1995,
# transcribed from the tables.

from ncdataprep import fetch

DREXEL = ( 'W. Drexel, Z. Physik 255 (1972) 281', '10.1007/BF01392533' )
SMITH = ( 'D. R. Smith and F. R. Fickett, J. Res. Natl. Inst. Stand.'
          ' Technol. 100 (1995) 119', '10.6028/jres.100.012' )
KAMITAKAHARA = ( 'W. A. Kamitakahara and B. N. Brockhouse, Phys. Lett. A 29'
                 ' (1969) 639', '10.1016/0375-9601(69)91142-6' )
DUTTON = ( 'D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys.'
           ' 50 (1972) 2915', '10.1139/p72-385' )
TABLES = {
    'kamitakahara1969_table1.csv' : ( *KAMITAKAHARA, '''\
# W. A. Kamitakahara and B. N. Brockhouse, Phys. Lett. A 29 (1969) 639,
# Table 1 (p. 639): atomic force constants of silver and copper at 296 K
# (10^4 dyn/cm) with errors (not defined there). Ag_present: fourth
# neighbour general force Born-von Karman fit to the triple axis neutron
# data of the paper. Ag_Drexel: Drexel et al., Phys. Lett. 28A (1969) 531
# (three neighbours). Cu_Svensson: Svensson et al., Phys. Rev. 155 (1967)
# 619. The sign of 3YZ of Ag_present is printed as a dot before 0.005, read
# as -0.005.
AFC,Ag_Drexel,Ag_Drexel_err,Ag_present,Ag_present_err,Cu_Svensson,Cu_Svensson_err
1XX,0.95,0.04,1.071,0.017,1.314,0.011
1ZZ,-0.05,0.06,-0.175,0.020,-0.123,0.015
1XY,1.09,0.09,1.232,0.032,1.498,0.020
2XX,0.12,0.10,0.006,0.029,0.006,0.022
2YY,-0.08,0.05,-0.023,0.019,-0.011,0.014
3XX,0.03,0.04,0.052,0.010,0.044,0.007
3YY,0.01,0.01,0.021,0.009,0.032,0.006
3YZ,0.003,0.02,-0.005,0.012,-0.018,0.008
3XZ,0.03,0.02,0.030,0.007,0.036,0.005
4XX,,,-0.013,0.010,-0.006,0.006
4ZZ,,,-0.014,0.015,-0.046,0.011
4XY,,,0.001,0.018,0.007,0.009
''' ),
    'smith1995_table7.csv' : ( *SMITH, '''\
# D. R. Smith and F. R. Fickett, J. Res. Natl. Inst. Stand. Technol. 100
# (1995) 119, Table 7 (p. 125): heat capacity Cp of silver (99.999%) from 3
# to 30 K, measured by D. L. Martin, Phys. Rev. 141 (1966) 576, in J/(kg K),
# J/(K mol) and cal/(K mol) (mol: gram-atom), with the calorimetric Debye
# temperature, as compiled there.
T_K,Cp_J_per_kgK,Cp_J_per_K_mol,Cp_cal_per_K_mol,theta_cal_K
3,0.0598,0.00645,0.001541,226.6
4,0.1230,0.01327,0.003172,226.6
5,0.2234,0.02410,0.005760,226.6
6,0.3711,0.04004,0.009569,226.4
7,0.5786,0.06243,0.01492,225.8
8,0.8587,0.09263,0.02214,224.9
9,1.2256,0.1322,0.03160,223.8
10,1.6980,0.1832,0.04378,222.4
11,2.2879,0.2468,0.05899,221.0
12,3.0158,0.3253,0.07776,219.5
13,3.9055,0.4213,0.1007,217.9
14,4.9604,0.5351,0.1279,216.4
15,6.2093,0.6699,0.1601,214.9
16,7.6714,0.8276,0.1978,213.4
17,9.3081,1.0042,0.2400,212.3
18,11.1387,1.2016,0.2872,211.4
19,13.1361,1.4171,0.3387,210.8
20,15.3196,1.6527,0.3950,210.3
21,17.6816,1.9075,0.4559,209.9
22,20.1792,2.1769,0.5203,209.7
23,22.8165,2.4614,0.5883,209.6
24,25.6090,2.7627,0.6603,209.5
25,28.5100,3.0757,0.7351,209.5
26,31.4925,3.3974,0.8120,209.6
27,34.5758,3.7300,0.8915,209.7
28,37.7289,4.0702,0.9728,209.9
29,40.9557,4.4183,1.056,210.0
30,44.2136,4.7698,1.140,210.2
''' ),
    'smith1995_table9.csv' : ( *SMITH, '''\
# D. R. Smith and F. R. Fickett, J. Res. Natl. Inst. Stand. Technol. 100
# (1995) 119, Table 9 (p. 128): adiabatic elastic constants of silver (GPa)
# from 0 to 300 K, from J. R. Neighbours and G. A. Alers, Phys. Rev. 111
# (1958) 707. Cprime = (C11-C12)/2, B = (C11+2C12)/3, CL = (C11+C12+2C44)/2,
# E Young modulus (H. Ledbetter, private communication).
T_K,C11_GPa,C12_GPa,C44_GPa,Cprime_GPa,B_GPa,CL_GPa,E_GPa
0,131.49,97.33,51.09,17.08,108.72,165.50,91.23
10,131.44,97.30,51.08,17.07,108.68,165.45,91.21
25,131.41,97.33,50.98,17.04,108.69,165.35,91.05
50,131.12,97.26,50.72,16.93,108.55,164.91,90.55
75,130.54,97.04,50.28,16.75,108.21,164.07,89.82
100,129.80,96.66,49.82,16.57,107.71,163.05,88.979
125,129.08,96.28,49.36,16.40,107.21,162.04,88.154
150,128.35,95.91,48.90,16.22,106.72,161.03,87.327
175,127.62,95.54,48.44,16.04,106.23,160.02,86.500
200,126.91,95.17,47.97,15.87,105.75,159.01,85.681
225,126.19,94.81,47.50,15.69,105.27,158.00,84.843
250,125.46,94.44,47.04,15.51,104.78,156.99,84.015
275,124.73,94.05,46.58,15.34,104.28,155.97,83.202
300,123.99,93.67,46.12,15.16,103.78,154.95,82.372
''' ),
    'drexel1972_table1.csv' : ( *DREXEL, '''\
# W. Drexel, Z. Physik 255 (1972) 281, Table 1 (p. 286): phonon frequencies
# of silver at room temperature by inelastic neutron scattering (time of
# flight, FR2 Karlsruhe, single crystals), along [001], [011] and [111],
# wave vector q (1/Aa) and omega with its error (10^13 rad/s), as printed.
# misprint = 1 marks three printed values that can not be right: [011] T2
# omega 0.123 at q 0.950 (neighbours 1.16 and 1.73), [111] T omega 10.8 at q
# 0.860 (neighbours 1.08 and 1.36), and [111] T q 1.117 after 1.180 (out of
# order).
direction,branch,q_invA,omega_1e13rad_s,omega_err,misprint
[001],L,0.400,1.39,0.10,0
[001],L,0.800,2.30,0.15,0
[001],L,1.119,2.96,0.15,0
[001],L,1.189,2.85,0.15,0
[001],L,1.522,3.19,0.20,0
[001],T,0.350,0.73,0.05,0
[001],T,0.500,1.05,0.05,0
[001],T,0.770,1.40,0.10,0
[001],T,1.350,2.01,0.15,0
[001],T,1.420,2.10,0.15,0
[011],L,0.300,1.00,0.05,0
[011],L,0.500,1.70,0.10,0
[011],L,0.950,2.49,0.15,0
[011],L,1.700,2.30,0.15,0
[011],L,1.910,2.22,0.15,0
[011],L,2.007,2.14,0.10,0
[011],L,2.010,2.23,0.07,0
[011],L,2.102,2.08,0.10,0
[011],L,2.139,2.08,0.10,0
[011],T2,0.700,0.87,0.05,0
[011],T2,0.810,1.06,0.10,0
[011],T2,0.880,1.16,0.10,0
[011],T2,0.950,0.123,0.10,1
[011],T2,1.450,1.73,0.15,0
[011],T1,0.280,0.58,0.05,0
[011],T1,0.460,0.96,0.10,0
[011],T1,0.520,1.00,0.10,0
[011],T1,0.753,1.56,0.08,0
[011],T1,0.840,1.62,0.15,0
[011],T1,0.894,1.71,0.09,0
[011],T1,0.981,1.85,0.08,0
[011],T1,1.040,1.83,0.15,0
[011],T1,1.081,2.05,0.07,0
[011],T1,1.225,2.21,0.20,0
[011],T1,1.400,2.47,0.20,0
[011],T1,1.480,2.58,0.20,0
[011],T1,1.520,2.75,0.15,0
[011],T1,1.580,2.77,0.15,0
[011],T1,1.640,2.82,0.15,0
[011],T1,1.750,2.88,0.15,0
[011],T1,1.800,2.88,0.15,0
[111],L,0.400,1.44,0.10,0
[111],L,0.530,2.00,0.15,0
[111],L,0.600,2.02,0.15,0
[111],L,0.880,2.78,0.25,0
[111],L,1.067,2.78,0.15,0
[111],L,1.086,3.09,0.15,0
[111],T,0.330,0.49,0.05,0
[111],T,0.400,0.56,0.05,0
[111],T,0.530,0.80,0.05,0
[111],T,0.650,0.92,0.10,0
[111],T,0.740,1.08,0.10,0
[111],T,0.860,10.8,0.11,1
[111],T,1.180,1.36,0.15,0
[111],T,1.117,1.40,0.05,1
''' ),
    'drexel1972_table2.csv' : ( *DREXEL, '''\
# W. Drexel, Z. Physik 255 (1972) 281, Table 2 (p. 289): force constants
# (10^3 dyn/cm, printed as 10^3 dyn cm) of Born-von Karman models of silver
# with lmax = 1 to 4 neighbour shells fitted to the phonons of Table 1, with
# errors. Q^2: mean squared error of the fit.
l,Phi,lmax1,lmax1_err,lmax2,lmax2_err,lmax3,lmax3_err,lmax4,lmax4_err
1,Phi_xx,10.1,0.2,10.3,0.3,10.4,0.2,10.4,0.3
1,Phi_zz,-1.8,0.3,-1.8,0.3,-0.4,0.5,-1.0,0.9
1,Phi_xy,11.3,0.3,11.6,0.4,12.3,0.5,12.1,0.6
2,Phi_xx,,,0.8,0.5,2.1,0.6,1.6,1.0
2,Phi_yy,,,-0.7,0.2,-0.7,0.3,-0.5,0.6
3,Phi_xx,,,,,-0.3,0.3,-0.1,0.5
3,Phi_yy,,,,,-0.2,0.1,0.3,0.2
3,Phi_yz,,,,,0.1,0.1,0.0,0.2
3,Phi_xz,,,,,0.1,0.1,0.1,0.2
4,Phi_xx,,,,,,,0.3,0.3
4,Phi_zz,,,,,,,-0.3,0.4
4,Phi_xy,,,,,,,0.2,0.4
,Q^2,16.5,,14.1,,10.6,,10.2,
''' ),
    'dutton1972_table5.csv' : ( *DUTTON, '''\
# D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys. 50 (1972)
# 2915, Table 5 (p. 2922): atomic force constants (dyn/cm) of eighth
# neighbour Born-von Karman models of Pt, Pd, Ag and Cu (sixth neighbour for
# Ni), compared there. The paper does not state the origin of the constants
# of Ag, Cu and Ni. Blank: not printed. Probable misprint: 7YZ of Ag is
# printed 0, while constraint [3] under Table 4, 3(7YZ) = 7XY, gives 44/3
# (Pt, Pd and Cu meet it within 1 dyn/cm).
AFC,Pt,Pd,Ag,Cu,Ni
1XX,26358,19337,10808,13160,17319
1ZZ,-7040,-2832,-1815,-1489,-436
1XY,30317,22423,12394,14880,19100
2XX,4926,1424,506,453,1044
2YY,-537,210,-340,-345,-780
3XX,1886,744,546,573,842
3YY,24,249,247,321,263
3YZ,1321,163,322,252,-109
3XZ,953,708,262,342,424
4XX,-2643,-1142,-22,99,402
4ZZ,-240,-223,63,-190,-185
4XY,-2347,-1370,156,424,660
5XX,-107,-6,-155,-121,-85
5YY,-102,-207,-60,15,7
5ZZ,-101,-232,-47,32,18
5XY,-2,76,-36,-51,-35
6XX,222,154,-105,-111,-
6YZ,-701,330,-362,-337,-
7XX,276,70,15,31,-
7YY,-56,67,-2,39,-
7ZZ,93,-20,-36,-89,-
7YZ,68,-22,0,9,-
7XZ,101,-32,22,13,-
7XY,203,-65,44,26,-
8XX,520,72,-39,-201,-
8YY,66,6,176,54,-
''' ),
}

def tables( p ):
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Ag_sg225.ncmat' )
    fetch.cod_cif( p, 9008459, note = ( 'Wyckoff 1963 (AMCSD 0011135), '
                                        'structure of the file' ) )
    fetch.mp_cif( p, 124, note = 'DFT' )
    fetch.exfor( p, [ '11762003', '11139004', '31550002', '11947002',
                      '30852002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
