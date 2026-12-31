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


# Fetches the input files: the data file as it was, the CIF file of its
# structure, the force constants of the Materials Project, the heat
# capacity of NIST-JANAF, the total cross sections of EXFOR shown in the
# README, and the heat capacity of Skinner and Johnston 1951 transcribed
# from its tables. input/materialsproject.md (search across materials) is
# kept, as are the Materials Project files when no API key is set.

import os

from ncdataprep import fetch

SKINNER = ( '10.1021/ja01154a016', (
    'G. B. Skinner and H. L. Johnston, J. Am. Chem. Soc. 73 (1951) 4549' ) )

STASSIS = ( '10.1103/PhysRevB.18.2632', (
    'C. Stassis, J. Zarestky, D. Arch, O. D. McMasters and B. N. Harmon,'
    ' Phys. Rev. B 18 (1978) 2632' ) )

# Tables of publications, transcribed (all rows, digits as printed).

TABLES = {
    'skinner1951_table1.csv' : ( *SKINNER, '''\
# Skinner and Johnston, J. Am. Chem. Soc. 73 (1951) 4549, Table I (p.
# 4550): measured heat capacity of zirconium, mean temperature (K) and Cp
# (cal/(K mol), the calorie not defined there, 91.22 g/mol), in the order
# printed (left then right column). Sample: 93.461 g, 1.0204 mol Zr with
# 0.0069 mol Fe (0.67 mole% Fe, 0.15 C, 0.026 N, 0.025 Hf, 0.082 others, O
# not analysed), Cp corrected for the Fe (additive, at most 0.3%). Only two
# points above 60 K deviate by more than 0.3% from a smooth curve (p.
# 4550).
T_K,Cp_cal
14.38,0.095
16.51,0.150
18.86,0.208
20.93,0.308
23.06,0.405
25.46,0.522
27.98,0.647
31.07,0.839
34.07,1.050
37.55,1.321
41.43,1.611
44.97,1.860
48.52,2.108
53.59,2.435
58.91,2.799
64.62,3.122
70.33,3.400
76.04,3.647
82.86,3.920
89.22,4.129
95.48,4.328
101.97,4.512
108.61,4.680
115.03,4.814
122.09,4.943
128.70,5.035
135.50,5.122
142.59,5.215
149.94,5.299
157.56,5.383
165.96,5.455
173.99,5.510
183.07,5.579
191.77,5.646
199.90,5.704
208.14,5.739
215.00,5.784
221.10,5.813
227.40,5.832
234.19,5.836
239.89,5.894
245.00,5.869
250.43,5.912
255.74,5.929
261.35,5.963
265.96,5.967
270.30,5.989
274.16,5.995
278.18,5.988
282.00,5.974
286.07,5.991
290.11,6.000
293.81,6.006
298.23,6.004
''' ),
    'skinner1951_table2.csv' : ( *SKINNER, '''\
# Skinner and Johnston, J. Am. Chem. Soc. 73 (1951) 4549, Table II (p.
# 4550): smoothed thermal functions of zirconium, cal/(K mol) and cal/mol
# (the calorie not defined there), Cp, S, H-H0, (H-H0)/T, -(F-H0)/T. Below
# 14 K a Debye T^3 extrapolation with theta = 242 K (footnote a), 0.03 cal/(K
# mol) of S(298.16 K) = 9.29(4) cal/(K mol) (three times the probable
# error, p. 4550).
T_K,Cp_cal,S_cal,H_H0_cal,H_H0_over_T_cal,minus_F_H0_over_T_cal
14,0.090,0.030,0.31,0.022,0.008
25,0.489,0.169,3.16,0.126,0.043
50,2.212,1.016,36.0,0.720,0.296
75,3.609,2.200,110.2,1.469,0.730
100,4.460,3.362,211.7,2.117,1.245
125,4.986,4.421,330.5,2.644,1.776
150,5.299,5.359,459.3,3.062,2.297
175,5.525,6.193,594.8,3.399,2.795
200,5.691,6.942,735.1,3.675,3.267
225,5.824,7.621,879.1,3.907,3.714
250,5.918,8.240,1025.6,4.103,4.137
275,5.981,8.807,1174.5,4.271,4.536
298.16,6.012,9.292,1313.3,4.405,4.887
300,6.014,9.329,1324.4,4.415,4.914
''' ),
    'stassis1978_table1.csv' : ( *STASSIS, '''\
# Stassis, Zarestky, Arch, McMasters and Harmon, Phys. Rev. B 18 (1978)
# 2632, Table I (pp. 2634-2635): measured phonon energies (meV) of hcp Zr
# with their errors at 5.5, 295, 773 and 1007 K (inelastic neutron
# scattering, triple axis, constant Q), along [00xi], [xi00] and [xixi0]
# (xi the reduced wave vector), branches as printed (perp and par:
# polarised perpendicular and parallel to the basal plane). Rows printed
# without values are kept. As printed: the zone centre B1g mode at 5.5 K is
# 17.50(62) in LO [00xi] and 17.95(62) in TO(perp) [xi00], and the E2g mode
# at 295 K 10.59 in TO [00xi] and TO(par) [xi00] but 10.54 in LO [xi00]: in
# each case one is a misprint. Sample: strain annealed single crystal of 3
# to 4 cm3, Hf below 100 ppm.
branch,xi,E_5.5K_meV,sd_5.5K,E_295K_meV,sd_295K,E_773K_meV,sd_773K,E_1007K_meV,sd_1007K
TA [00xi],0.10,,,1.86,0.04,1.41,0.12,1.36,0.04
TA [00xi],0.20,,,3.43,0.04,3.18,0.08,2.98,0.04
TA [00xi],0.25,,,4.22,0.08,,,,
TA [00xi],0.30,,,4.92,0.04,4.63,0.08,4.38,0.08
TA [00xi],0.40,,,6.37,0.08,5.91,0.08,5.67,0.08
TA [00xi],0.50,7.86,0.17,7.49,0.08,6.95,0.17,6.70,0.17
LO [00xi],0,17.50,0.62,19.07,0.17,20.14,0.33,20.10,0.25
LO [00xi],0.10,18.41,0.41,18.94,0.25,,,20.27,0.33
LO [00xi],0.20,18.61,0.41,18.98,0.25,18.32,0.62,19.52,0.33
LO [00xi],0.30,19.23,0.41,19.07,0.33,19.52,0.50,19.60,0.33
LO [00xi],0.40,18.20,0.33,,,,,18.41,0.33
LO [00xi],0.50,17.37,0.21,17.16,0.25,16.83,0.12,16.67,0.12
TO [00xi],0,11.00,0.08,10.59,0.12,9.60,0.62,8.93,0.25
TO [00xi],0.10,,,10.59,0.12,9.26,0.21,8.60,0.17
TO [00xi],0.20,,,9.97,0.12,8.89,0.17,8.27,0.12
TO [00xi],0.30,,,9.14,0.08,8.31,0.17,7.98,0.17
TO [00xi],0.40,,,8.44,0.08,7.82,0.12,7.44,0.12
TO [00xi],0.50,7.86,0.17,7.49,0.08,6.95,0.17,6.70,0.17
TA(perp) [xi00],0.10,,,3.23,0.04,2.94,0.08,2.77,0.04
TA(perp) [xi00],0.15,,,4.88,0.04,,,,
TA(perp) [xi00],0.20,,,6.49,0.04,5.79,0.08,5.42,0.04
TA(perp) [xi00],0.30,,,9.14,0.08,8.27,0.08,7.78,0.04
TA(perp) [xi00],0.40,,,10.84,0.08,9.97,0.12,9.51,0.12
TA(perp) [xi00],0.50,,,11.29,0.17,10.88,0.21,10.26,0.17
LA [00xi],0.10,,,4.18,0.12,3.97,0.12,3.93,0.12
LA [00xi],0.20,,,8.02,0.12,7.65,0.17,7.53,0.08
LA [00xi],0.30,,,11.66,0.12,11.13,0.17,10.92,0.12
LA [00xi],0.40,,,,,,,14.39,0.17
LA [00xi],0.50,17.37,0.21,17.16,0.25,16.83,0.12,16.67,0.12
LA [xi00],0.10,,,6.95,0.12,6.33,0.21,6.33,0.08
LA [xi00],0.20,,,13.36,0.12,12.45,0.25,11.95,0.17
LA [xi00],0.30,,,17.29,0.12,16.71,0.41,16.42,0.17
LA [xi00],0.40,,,,,,,19.15,0.25
LA [xi00],0.50,,,21.26,0.17,19.77,0.41,19.56,0.33
TA(par) [xi00],0.10,,,3.43,0.04,,,,
TA(par) [xi00],0.20,,,6.33,0.04,,,,
TA(par) [xi00],0.30,,,8.15,0.25,,,,
TA(par) [xi00],0.40,,,9.14,0.12,,,,
TA(par) [xi00],0.50,,,9.64,0.25,,,,
LO [xi00],0,11.00,0.08,10.54,0.12,9.60,0.62,8.93,0.25
LO [xi00],0.10,,,,,,,11.42,0.41
LO [xi00],0.20,,,17.25,0.25,14.56,0.83,14.89,0.62
LO [xi00],0.30,,,20.76,0.25,,,,
LO [xi00],0.40,,,21.96,0.25,20.02,0.74,19.69,0.62
LO [xi00],0.50,,,22.17,0.21,20.80,0.62,21.34,0.62
TO(perp) [xi00],0,17.95,0.62,19.07,0.17,20.14,0.33,20.10,0.25
TO(perp) [xi00],0.10,,,19.03,0.21,,,20.10,0.33
TO(perp) [xi00],0.20,,,,,,,19.81,0.33
TO(perp) [xi00],0.30,,,19.65,0.29,19.48,0.41,19.48,0.41
TO(perp) [xi00],0.40,,,,,,,19.11,0.41
TO(perp) [xi00],0.50,,,20.06,0.32,19.36,0.41,18.45,0.33
TA(perp) [xixi0],0.05,,,2.94,0.04,,,,
TA(perp) [xixi0],0.10,,,5.79,0.04,,,4.84,0.08
TA(perp) [xixi0],0.20,,,10.46,0.08,,,9.18,0.17
TA(perp) [xixi0],0.30,,,14.52,0.17,,,,
TA(perp) [xixi0],0.33,,,16.05,0.33,,,15.22,0.25
TA(perp) [xixi0],0.40,,,18.69,0.25,,,17.33,0.41
TA(perp) [xixi0],0.50,,,19.94,0.25,,,18.12,0.25
TO(par) [xi00],0,11.00,0.08,10.59,0.12,,,,
TO(par) [xi00],0.10,,,12.33,0.08,,,,
TO(par) [xi00],0.20,,,14.85,0.17,,,,
TO(par) [xi00],0.30,,,17.70,0.21,,,,
TO(par) [xi00],0.40,,,,,,,,
TO(par) [xi00],0.50,,,19.44,0.25,,,,
LA [xixi0],0.05,,,6.20,0.08,,,,
LA [xixi0],0.10,,,10.88,0.17,,,,
LA [xixi0],0.20,,,15.30,0.25,,,,
LA [xixi0],0.33,,,17.87,0.41,,,,
LA [xixi0],0.40,,,18.82,0.25,,,,
LA [xixi0],0.45,,,19.11,0.25,,,,
LA [xixi0],0.50,,,19.44,0.25,,,,
TA(par) [xixi0],0.05,,,3.23,0.04,,,,
TA(par) [xixi0],0.10,,,6.66,0.08,,,,
TA(par) [xixi0],0.20,,,13.15,0.08,,,,
TA(par) [xixi0],0.30,,,14.89,0.41,,,,
TA(par) [xixi0],0.35,,,15.30,0.25,,,,
TA(par) [xixi0],0.40,,,13.98,0.25,,,,
TA(par) [xixi0],0.45,,,10.75,0.25,,,,
TA(par) [xixi0],0.50,,,9.10,0.17,,,,
TO(par) [xixi0],0,,,10.67,0.33,,,,
TO(par) [xixi0],0.10,,,14.48,0.17,,,,
TO(par) [xixi0],0.15,,,18.24,0.17,,,,
TO(par) [xixi0],0.20,,,20.43,0.25,,,,
TO(par) [xixi0],0.30,,,20.68,0.41,,,,
TO(par) [xixi0],0.35,,,,,,,,
TO(par) [xixi0],0.50,,,22.17,0.21,20.80,0.62,21.34,0.62
TO(perp) [xixi0],0,,,19.11,0.33,,,20.10,0.33
TO(perp) [xixi0],0.10,,,19.11,0.33,,,19.56,0.33
TO(perp) [xixi0],0.20,,,19.40,0.33,,,,
TO(perp) [xixi0],0.30,,,17.37,0.25,,,,
TO(perp) [xixi0],0.33,,,16.21,0.33,,,15.22,0.25
TO(perp) [xixi0],0.40,,,12.90,0.41,,,11.45,0.25
TO(perp) [xixi0],0.50,,,11.04,0.25,,,9.84,0.25
LO [xixi0],0,,,10.67,0.33,,,,
LO [xixi0],0.05,,,12.61,0.41,,,,
LO [xixi0],0.10,,,16.13,0.21,,,,
LO [xixi0],0.15,,,19.19,0.17,,,,
LO [xixi0],0.20,,,20.43,0.25,,,19.65,0.33
LO [xixi0],0.30,,,19.19,0.33,,,,
LO [xixi0],0.45,,,20.47,0.50,,,,
LO [xixi0],0.50,,,21.26,0.17,19.77,0.41,19.56,0.33
''' ),
    'stassis1978_table2.csv' : ( *STASSIS, '''\
# Stassis, Zarestky, Arch, McMasters and Harmon, Phys. Rev. B 18 (1978)
# 2632, Table II (p. 2637): force constants (10^3 dyn/cm = N/m) of the
# modified axially symmetric model of DeWames et al. (notation of that
# paper) fitted to the dispersion measured at 295 K. K(n,i-j) is the bond
# stretching and C_Bx, C_Bz the bond bending constants of the n-th
# neighbours (1-2 on the other sublattice, 1-1 on the same), as written in
# Table 3 Zr of Landolt-Boernstein III/13a (p. 177): Phi_ij = K R_i R_j /
# R^2 + C_B delta_ij, C_B = C_Bx for i = j = x, y and C_Bz for i = j = z.
constant,value_1e3_dyn_per_cm
"K(1,1-2)",39.74
"C_Bx(1,1-2)",-3.77
"C_Bz(1,1-2)",-12.88
"K(2,1-1)",22.80
"C_Bx(2,1-1)",-0.70
"C_Bz(2,1-1)",3.28
"K(3,1-2)",-4.60
"C_Bx(3,1-2)",-0.39
"C_Bz(3,1-2)",-1.45
"K(4,1-1)+C_Bz(4,1-1)",8.40
"C_Bx(4,1-1)",0.43
"K(5,1-2)",1.95
"C_Bx(5,1-2)",0.28
"C_Bz(5,1-2)",-0.26
"K(6,1-1)",1.48
"C_Bx(6,1-1)",1.71
"C_Bz(6,1-1)",0.10
''' ),
}

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Zr_sg194.ncmat' )
    fetch.cod_cif( p, 9008523, note = ( 'Wyckoff 1963 (AMCSD 0011201), '
                                        'structure of the file' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 131, note = 'DFT' )
        fetch.mp_force_constants( p, 131, note = ( 'DFT (VASP, pheasy), at '
                                                  'its relaxed cell' ) )
    else:
        for f in ( 'mp-131.cif', 'mp-131_force_constants.json.xz' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.janaf( p, 'Zr-002', note = 'Cp and S of crystalline alpha-Zr' )
    fetch.exfor( p, [ '11635006', '10501018', '21842023', '21144003',
                      '30468008', '11782006', '30726002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
