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
