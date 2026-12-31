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
# structures compared, the phonons of phonondb (uij used), the force
# constants of the Materials Project (second opinion), and the heat
# capacity from the NIST-JANAF tables, and the values transcribed from
# tables of publications. EXFOR has no thermal cross sections of Cu2O (see
# README.md).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

hu = ( '10.1021/ja01154a017', 'J.-H. Hu and H. L. Johnston, J. Am. Chem.'
       ' Soc. 73 (1951) 4550' )

beg = ( '10.1103/PhysRevB.13.1728', 'M. M. Beg and S. M. Shapiro, Phys.'
        ' Rev. B 13 (1976) 1728' )

TABLES = {
    'hu1951_table1.csv' : ( *hu, '''\
# J.-H. Hu and H. L. Johnston, J. Am. Chem. Soc. 73 (1951) 4550, Table I
# (p. 4551): heat capacity Cp (cal/(K mol), per mol of Cu2O, M = 143.14)
# measured by adiabatic calorimetry at the mean temperatures T (K) of the
# runs, in the order printed (two column blocks). The paper states neither
# the calorie nor the temperature scale, nor an uncertainty of Cp, and
# found no transition from 14 to 303 K. Sample: 112.282 g (0.7844 mol) of
# powder precipitated from Fehling solution with dextrose, 99.80% Cu2O,
# cuprite X-ray pattern. The text layer of the PDF gives 8.063 at 82.80 K,
# the page 8.663.
T_K,Cp_cal_per_K_mol
14.72,0.697
16.47,0.864
18.99,1.156
21.31,1.472
23.49,1.793
25.22,2.073
26.00,2.190
28.22,2.567
28.75,2.642
30.53,2.960
31.31,3.087
32.84,3.359
35.70,3.879
38.89,4.419
40.87,4.695
42.72,5.007
43.39,5.072
46.69,5.527
47.04,5.602
50.34,5.961
51.84,6.187
54.00,6.410
57.01,6.751
57.82,6.813
60.65,7.133
61.65,7.176
64.01,7.404
69.44,7.830
76.39,8.304
82.80,8.663
88.31,8.952
94.28,9.254
101.73,9.575
109.75,9.856
116.62,10.12
124.00,10.39
131.66,10.70
138.81,10.97
145.42,11.21
153.63,11.48
160.73,11.73
166.88,11.92
174.06,12.15
181.20,12.37
187.89,12.57
194.89,12.78
203.79,12.99
212.62,13.26
220.84,13.47
229.00,13.71
236.16,13.87
243.54,14.03
252.12,14.22
259.67,14.43
269.67,14.65
275.47,14.78
283.67,14.95
291.67,15.09
299.64,15.22
''' ),
    'hu1951_table2.csv' : ( *hu, '''\
# J.-H. Hu and H. L. Johnston, J. Am. Chem. Soc. 73 (1951) 4550, Table II
# (p. 4551): thermodynamic functions of Cu2O per mol of Cu2O, smoothed: Cp,
# S, (H-H0)/T and -(F-H0)/T in cal/(K mol), H-H0 in cal/mol, at T (K).
# S(298.16 K) = 22.44(7) cal/(K mol), of which 0.41 from the extrapolation
# below 16 K, which holds 0.04 of the uncertainty (p. 4551).
T_K,Cp,S,H_H0,H_H0_T,F_H0_T
16,0.807,0.4065,4.398,0.2749,0.1316
25,2.022,1.0014,16.803,0.6721,0.3293
50,5.966,3.6809,119.28,2.3856,1.2953
75,8.205,6.5718,299.42,3.9923,2.5795
100,9.485,9.1226,521.84,5.2184,3.9042
125,10.452,11.345,771.30,6.1704,5.175
150,11.360,13.332,1044.0,6.9600,6.372
175,12.180,15.146,1338.5,7.6486,7.497
200,12.917,16.821,1652.3,8.2615,8.560
225,13.584,18.381,1983.7,8.8164,9.565
250,14.197,19.845,2331.1,9.3244,10.521
275,14.756,21.225,2693.1,9.7931,11.432
298.16,15.210,22.436,3040.3,10.197,12.239
300,15.242,22.530,3068.3,10.228,12.302
''' ),
    'beg1976_tableI.csv' : ( *beg, '''\
# M. M. Beg and S. M. Shapiro, Phys. Rev. B 13 (1976) 1728, Table I (pp.
# 1730-1731): mean phonon energies omega (meV) by inelastic neutron
# scattering on a single crystal at 20 C (two slightly misoriented grains),
# with their errors, along [00z] (zeta = aq/2pi), [zz0] (zeta = aq/2pi/sqrt2)
# and [zzz] (zeta = aq/2pi/sqrt3), in the order printed. Two blocks are
# headed "Sigma3 from Gamma15" (the second marked here). The rows of [00z]TA
# at zeta 0.20 to 0.50 repeat those of [00z]LA (a misprint: c44 of Table III
# gives 2.9 meV at zeta 0.20), so only its first row is used. [zzz]TA is
# printed "from Gamma25", the acoustic modes come from Gamma15. Energies
# above about 25 meV near the zone boundary are uncertain (p. 1731).
direction,symmetry_label,zeta,omega (meV),omega_sd,unsure
[00z]TA,Delta5 from Gamma15,0.136,2.0,0.1,0
[00z]TA,Delta5 from Gamma15,0.20,8.5,0.1,0
[00z]TA,Delta5 from Gamma15,0.340,11.7,0.1,0
[00z]TA,Delta5 from Gamma15,0.475,13.0,0.1,0
[00z]TA,Delta5 from Gamma15,0.50,13.3,0.1,0
[00z]LA,Delta1 from Gamma15,0.136,6.2,0.1,0
[00z]LA,Delta1 from Gamma15,0.20,8.5,0.1,0
[00z]LA,Delta1 from Gamma15,0.340,11.7,0.1,0
[00z]LA,Delta1 from Gamma15,0.475,13.0,0.1,0
[00z]LA,Delta1 from Gamma15,0.50,13.3,0.1,0
[00z]O,Delta5 from Gamma25,0.0,10.8,0.2,0
[00z]O,Delta5 from Gamma25,0.068,10.6,0.2,0
[00z]O,Delta5 from Gamma25,0.20,10.7,0.2,0
[00z]O,Delta5 from Gamma25,0.272,10.8,0.2,0
[00z]O,Delta5 from Gamma25,0.340,10.7,0.2,0
[00z]O,Delta5 from Gamma25,0.410,11.1,0.3,0
[00z]O,Delta5 from Gamma25,0.475,11.2,0.2,0
[00z]O,Delta2' from Gamma12',0.0,13.0,0.4,0
[00z]O,Delta2' from Gamma12',0.068,12.9,0.2,0
[00z]O,Delta2' from Gamma12',0.20,12.8,0.2,0
[00z]O,Delta2' from Gamma12',0.340,12.8,0.2,0
[00z]O,Delta2' from Gamma12',0.475,12.8,0.2,0
[00z]O,Delta2' from Gamma12',0.50,13.3,0.1,0
[00z]O,Delta5 from Gamma15,0.0,18.0,0.1,0
[00z]O,Delta5 from Gamma15,0.068,17.9,0.3,0
[00z]O,Delta5 from Gamma15,0.136,18.0,0.1,0
[00z]O,Delta5 from Gamma15,0.20,17.5,0.5,0
[00z]O,Delta5 from Gamma15,0.272,17.5,0.5,0
[00z]O,Delta5 from Gamma15,0.340,17.5,0.5,0
[00z]O,Delta5 from Gamma15,0.475,18.0,1.0,0
[00z]O,Delta1 from Gamma15,0.0,18.0,0.1,0
[00z]O,Delta1 from Gamma15,0.20,20.0,0.2,0
[00z]O,Delta1 from Gamma15,0.340,23.3,0.5,0
[00z]O,Delta1 from Gamma15,0.475,26.6,0.8,0
[zz0]TA,Sigma4 from Gamma15,0.096,1.6,0.1,0
[zz0]TA,Sigma4 from Gamma15,0.192,3.1,0.1,0
[zz0]TA,Sigma4 from Gamma15,0.240,3.9,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.096,2.0,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.144,2.9,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.192,3.9,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.240,4.9,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.288,6.0,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.408,6.5,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.432,6.7,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.480,6.4,0.1,0
[zz0]TA,Sigma3 from Gamma15,0.50,6.3,0.1,0
[zz0]LA,Sigma1 from Gamma15,0.096,6.0,0.2,0
[zz0]LA,Sigma1 from Gamma15,0.144,9.0,0.1,0
[zz0]LA,Sigma1 from Gamma15,0.192,10.2,0.1,0
[zz0]LA,Sigma1 from Gamma15,0.240,11.1,0.1,0
[zz0]LA,Sigma1 from Gamma15,0.360,12.2,0.1,0
[zz0]LA,Sigma1 from Gamma15,0.384,12.0,0.1,0
[zz0]LA,Sigma1 from Gamma15,0.480,12.2,0.2,0
[zz0]O,Sigma1;Sigma4 from Gamma25,0.0,10.8,0.2,0
[zz0]O,Sigma1;Sigma4 from Gamma25,0.048,11.0,0.2,0
[zz0]O,Sigma1;Sigma4 from Gamma25,0.144,11.0,0.2,0
[zz0]O,Sigma1;Sigma4 from Gamma25,0.240,11.0,0.1,0
[zz0]O,Sigma1;Sigma4 from Gamma25,0.384,12.0,0.1,0
[zz0]O,Sigma1;Sigma4 from Gamma25,0.480,12.4,0.1,0
[zz0]O,Sigma3 from Gamma12',0.0,13.0,0.4,0
[zz0]O,Sigma3 from Gamma12',0.048,13.4,0.1,0
[zz0]O,Sigma3 from Gamma12',0.192,13.3,0.1,0
[zz0]O,Sigma3 from Gamma12',0.336,13.2,0.1,0
[zz0]O,Sigma3 from Gamma12',0.408,13.0,0.1,0
[zz0]O,Sigma3 from Gamma12',0.480,12.4,0.1,0
[zz0]O,Sigma3 from Gamma15,0.0,18.0,0.1,0
[zz0]O,Sigma3 from Gamma15,0.048,17.4,0.1,0
[zz0]O,Sigma3 from Gamma15,0.120,17.0,0.5,0
[zz0]O,Sigma3 from Gamma15,0.144,17.0,0.5,0
[zz0]O,Sigma3 from Gamma15,0.240,18.5,0.1,0
[zz0]O,Sigma3 from Gamma15,0.288,19.2,0.2,0
[zz0]O,Sigma3 from Gamma15,0.432,20.5,0.5,0
[zz0]O,Sigma3 from Gamma15,0.480,19.5,0.5,0
[zz0]O,Sigma3 from Gamma15 (second block),0.0,18.0,0.1,0
[zz0]O,Sigma3 from Gamma15 (second block),0.144,19.5,0.2,0
[zz0]O,Sigma3 from Gamma15 (second block),0.192,19.5,0.3,0
[zz0]O,Sigma3 from Gamma15 (second block),0.240,21.2,0.2,0
[zz0]O,Sigma3 from Gamma15 (second block),0.336,25.5,0.2,0
[zz0]O,Sigma3 from Gamma15 (second block),0.384,27.2,1.0,0
[zz0]O,Sigma3 from Gamma15 (second block),0.50,28.0,0.1,0
[zzz]TA,Lambda3 from Gamma25,0.117,2.5,0.1,0
[zzz]TA,Lambda3 from Gamma25,0.196,4.3,0.1,0
[zzz]TA,Lambda3 from Gamma25,0.294,6.8,0.3,0
[zzz]TA,Lambda3 from Gamma25,0.352,7.5,0.3,0
[zzz]TA,Lambda3 from Gamma25,0.392,8.6,0.1,0
[zzz]TA,Lambda3 from Gamma25,0.431,9.0,0.3,0
[zzz]TA,Lambda3 from Gamma25,0.489,9.0,0.1,0
[zzz]TA,Lambda3 from Gamma25,0.497,9.6,0.4,0
[zzz]TA,Lambda3 from Gamma25,0.50,8.8,0.2,0
[zzz]LA,Lambda1 from Gamma15,0.078,6.3,0.1,0
[zzz]LA,Lambda1 from Gamma15,0.117,8.8,0.1,0
[zzz]LA,Lambda1 from Gamma15,0.157,10.1,0.1,0
[zzz]LA,Lambda1 from Gamma15,0.235,11.8,0.3,0
[zzz]LA,Lambda1 from Gamma15,0.274,12.3,0.2,0
[zzz]LA,Lambda1 from Gamma15,0.313,11.3,0.3,0
[zzz]LA,Lambda1 from Gamma15,0.352,10.9,0.1,0
[zzz]LA,Lambda1 from Gamma15,0.392,9.5,0.2,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.0,10.8,0.2,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.039,11.0,0.1,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.157,11.2,0.1,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.235,11.8,0.3,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.274,12.3,0.2,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.392,11.3,0.2,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.431,10.8,0.3,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.450,10.8,0.2,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.489,10.6,0.2,0
[zzz]O,Lambda1;Lambda3 from Gamma25,0.497,10.8,0.2,0
[zzz]O,Lambda3 from Gamma12',0.0,13.0,0.4,0
[zzz]O,Lambda3 from Gamma12',0.039,13.4,0.1,0
[zzz]O,Lambda3 from Gamma12',0.157,13.2,0.1,0
[zzz]O,Lambda3 from Gamma12',0.274,15.7,0.3,0
[zzz]O,Lambda3 from Gamma12',0.352,16.0,0.2,0
[zzz]O,Lambda3 from Gamma12',0.392,15.8,0.2,0
[zzz]O,Lambda3 from Gamma12',0.431,16.2,0.1,0
[zzz]O,Lambda3 from Gamma12',0.450,16.2,0.1,0
[zzz]O,Lambda3 from Gamma12',0.489,16.1,0.1,0
[zzz]O,Lambda3 from Gamma12',0.497,16.3,0.1,0
[zzz]O,Lambda3 from Gamma15,0.0,18.0,0.1,0
[zzz]O,Lambda3 from Gamma15,0.039,18.0,0.3,0
[zzz]O,Lambda3 from Gamma15,0.078,18.3,0.1,0
[zzz]O,Lambda3 from Gamma15,0.117,18.2,0.5,0
[zzz]O,Lambda3 from Gamma15,0.176,17.0,1.0,0
[zzz]O,Lambda3 from Gamma15,0.235,18.0,0.2,0
[zzz]O,Lambda3 from Gamma15,0.274,17.6,0.3,0
[zzz]O,Lambda3 from Gamma15,0.352,18.2,0.1,0
[zzz]O,Lambda3 from Gamma15,0.392,17.5,0.2,0
[zzz]O,Lambda3 from Gamma15,0.431,16.2,0.2,0
[zzz]O,Lambda1 from Gamma15,0.078,18.3,0.1,0
[zzz]O,Lambda1 from Gamma15,0.117,19.0,0.4,0
[zzz]O,Lambda1 from Gamma15,0.176,19.7,0.4,0
[zzz]O,Lambda1 from Gamma15,0.196,19.3,0.5,0
[zzz]O,Lambda1 from Gamma15,0.235,20.5,0.6,0
[zzz]O,Lambda1 from Gamma15,0.274,20.8,0.5,0
[zzz]O,Lambda1 from Gamma15,0.392,23.5,0.5,0
[zzz]O,Lambda1 from Gamma15,0.470,25.0,1.0,0
''' ),
    'beg1976_tableIII.csv' : ( *beg, '''\
# M. M. Beg and S. M. Shapiro, Phys. Rev. B 13 (1976) 1728, Table III (p.
# 1733): elastic constants of Cu2O at 20 C (1e11 dyn/cm2), density 6.07
# g/cm3. II: from the acoustic slopes, c11, c12 and c44 fitted. III: the
# same with c44 fixed (its error printed in parentheses). IV: by pulse echo
# (their Ref. 21, Hallberg and Hanson 1970).
constant,II,II_sd,III,III_sd,IV pulse-echo,IV_sd,unsure
c11,12.61,0.12,12.61,0.12,11.65,0.50,0
c12,10.86,1.14,10.53,1.17,10.0,0.4,0
c44,1.36,0.04,1.30,0.04,1.21,0.03,0
c11-c12,1.75,0.05,2.08,0.28,,,0
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Cu2O_sg224_Cuprite.ncmat' )
    fetch.cod_cif( p, 9007497, note = 'Kirfel and Eichhorn 1990, used' )
    fetch.cod_cif( p, 9005769, note = 'Hafner and Nagel 1983' )
    fetch.cod_cif( p, 1000063, note = 'Neuburger 1930' )
    fetch.mp_cif( p, 361, note = 'DFT' )
    fetch.phonondb( p, 361, '68971256-6919-4e62-96cd-8c806ce3f528',
                    note = 'uij used' )
    fetch.mp_force_constants( p, 361, note = ( 'DFT (VASP, pheasy), at its '
                                               'relaxed cell' ) )
    fetch.mp_born( p, 361 )
    fetch.janaf( p, 'Cu-019', note = 'Cp of crystalline Cu2O' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
