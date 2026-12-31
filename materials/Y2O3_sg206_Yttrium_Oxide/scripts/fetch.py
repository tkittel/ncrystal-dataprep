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
# structures compared and the phonons of phonondb. The Materials Project has
# no phonons of mp-2652, NIST-JANAF no table of Y2O3, and EXFOR no total
# cross sections of Y2O3 (see README.md). Also the heat capacities of
# Goldstein et al. 1959, transcribed from its tables.

from ncdataprep import fetch

GOLDSTEIN = ( 'H. W. Goldstein, E. F. Neilson, P. N. Walsh and D. White,'
              ' J. Phys. Chem. 63 (1959) 1445', '10.1021/j150579a028' )
TABLES = {
    'goldstein1959_table1.csv' : ( *GOLDSTEIN, '''\
# H. W. Goldstein, E. F. Neilson, P. N. Walsh and D. White, J. Phys. Chem.
# 63 (1959) 1445, Table I (p. 1446): heat capacity Cp of Y2O3 measured by
# adiabatic calorimetry from 16 to 298 K, per mol of Y2O3 (M = 225.84), in
# thermochemical calories (4.1840 J), digits as printed. Sample: 60.868 g of
# cubic Y2O3 (Mn2O3 type by X-ray), purity above 99.9% (Gd2O3 and Dy2O3
# below 0.01%, Ho2O3 below 0.02%), heated in air at 950 C.
T_K,Cp_cal_per_K_mol
15.96,0.345
18.37,.367
20.45,.401
21.63,.453
23.87,.527
26.01,.583
30.85,.801
33.86,1.098
36.67,1.417
40.93,1.855
44.34,2.145
47.86,2.512
52.15,2.931
56.33,3.536
65.78,4.753
70.75,5.391
76.13,6.011
80.83,6.653
81.81,6.782
91.08,8.014
93.81,8.300
97.02,8.798
100.06,9.179
102.83,9.547
106.21,9.914
108.42,10.23
112.44,10.74
118.75,11.57
125.23,12.33
131.89,13.02
138.96,13.85
146.21,14.64
153.27,15.39
160.92,16.13
166.50,16.64
173.02,17.28
176.95,17.52
184.37,18.21
186.58,18.41
193.37,18.91
200.19,19.52
207.07,19.97
212.86,20.27
214.27,20.30
219.22,20.63
225.62,20.93
232.05,21.29
238.41,21.67
240.33,21.78
246.77,22.10
253.61,22.48
263.59,23.06
266.48,23.05
276.56,23.57
279.94,23.83
283.31,23.87
292.36,24.41
298.26,24.48
''' ),
    'goldstein1959_table2.csv' : ( *GOLDSTEIN, '''\
# H. W. Goldstein, E. F. Neilson, P. N. Walsh and D. White, J. Phys. Chem.
# 63 (1959) 1445, Table II (p. 1446): Cp from smooth curves through Table I
# and the derived entropy S, H-H0 and -(F-H0)/T of Y2O3, per mol of Y2O3, in
# thermochemical calories. S(298.16 K) = 23.693(70) cal/(K mol), of which
# 0.112 from a Debye extrapolation below 16 K (theta 178 K), with an
# uncertainty of 0.02 (text, p. 1446).
T_K,Cp_cal_per_K_mol,S_cal_per_K_mol,H_H0_cal_per_mol,minus_F_H0_over_T_cal_per_K_mol
16,0.323,0.1120,1.342,0.02812
20,.405,.1928,2.796,.05300
30,.777,.4120,8.320,.1347
40,1.717,.7575,20.56,.2436
50,2.796,1.255,43.06,.3941
60,3.966,1.867,76.77,.5873
70,5.236,2.572,122.71,.8194
80,6.545,3.357,181.61,1.0867
90,7.854,4.204,252.88,1.3937
100,9.152,5.098,338.66,1.7117
120,11.66,6.991,547.07,2.4324
140,13.96,8.965,803.70,3.2240
160,16.03,10.966,1103.9,4.0666
180,17.86,12.963,1443.3,4.9443
200,19.37,14.925,1816.1,5.8447
220,20.64,16.833,2216.6,6.7573
240,21.75,18.677,2640.6,7.6742
260,22.77,20.459,3086.1,8.5895
280,23.70,22.181,3550.9,9.4992
298.16,24.50,23.693,3989.3,10.313
300,24.58,23.846,4033.7,10.400
''' ),
}

def tables( p ):
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Y2O3_sg206_Yttrium_Oxide.ncmat' )
    fetch.cod_cif( p, 1513300, note = 'Ferreira et al. 2005, 295K, used' )
    fetch.cod_cif( p, 7205917, note = ( 'Park et al. 2011, cited by the old '
                                        'file' ) )
    fetch.cod_cif( p, 1009013, note = 'Baldinozzi et al. 1998' )
    fetch.mp_cif( p, 2652, note = 'DFT' )
    fetch.phonondb( p, 2652, '424b8fc4-9b50-4d20-a5c5-2cc0c7fdd995' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
