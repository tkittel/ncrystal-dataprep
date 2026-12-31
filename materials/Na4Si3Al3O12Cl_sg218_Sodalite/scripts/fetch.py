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
# structures compared (with measured displacements), the phonons of
# phonondb and of the Materials Project, and the heat capacity and entropy
# of Schliesser et al. 2017, transcribed from its tables (the ThermoML
# archive of NIST TRC has only its NaReO4 data). NIST-JANAF has no table of
# sodalite, and EXFOR no measurements of it (see README.md).

from ncdataprep import fetch

# Tables of Schliesser et al. 2017 (all rows needed, digits as printed),
# from the text layer of its accepted manuscript (public at
# https://www.osti.gov/biblio/1361348), checked against its page images.

ORIGIN = ( 'J. Schliesser, K. Lilova, E. M. Pierce, L. Wu, D. M. Missimer,'
           ' B. F. Woodfield and A. Navrotsky, J. Chem. Thermodyn. 114 (2017)'
           ' 14' )
DOI = '10.1016/j.jct.2017.05.035'

TABLES = {
    'schliesser2017_table6_cl_sodalite.csv' : '''\
# J. Schliesser, K. Lilova, E. M. Pierce, L. Wu, D. M. Missimer, B. F.
# Woodfield and A. Navrotsky, J. Chem. Thermodyn. 114 (2017) 14, Table 6
# (pp. 32-33 of the accepted manuscript): heat capacity Cp (J per K and mol
# of Na8.04Al6.06Si5.94O24Cl1.92.7.33H2O, M = 1099.28 g/mol, the water
# included) of synthetic Cl-sodalite at temperature T (K), relaxation
# calorimetry (PPMS) at 1.2 mPa, runs 1 and 2 as printed. Expanded
# uncertainties (about 95%) as given: 2% from 2 to 10 K, 1% from 10 to
# 302 K.
T_K,Cp_J_per_K_mol,run
1.9248,0.020520,1
2.0608,0.023281,1
2.2036,0.027243,1
2.3454,0.032446,1
2.4889,0.035969,1
2.6310,0.039279,1
2.7726,0.043740,1
2.9102,0.047822,1
3.0487,0.053385,1
3.1866,0.056492,1
3.3262,0.063976,1
3.4660,0.069614,1
3.6054,0.077723,1
3.7432,0.084305,1
3.8863,0.093226,1
4.0263,0.10191,1
4.1673,0.10967,1
4.3050,0.11710,1
4.4483,0.12860,1
4.5827,0.13909,1
4.7212,0.15583,1
4.8606,0.16636,1
4.9994,0.17669,1
5.1371,0.19158,1
5.2751,0.20327,1
5.4112,0.21961,1
5.5510,0.24047,1
5.6892,0.25538,1
5.8272,0.27504,1
5.9667,0.28949,1
6.1000,0.31016,1
6.2417,0.32895,1
6.3815,0.34963,1
6.5203,0.37761,1
6.6601,0.39956,1
6.7984,0.42185,1
6.9355,0.44980,1
7.0749,0.47335,1
7.2128,0.50805,1
7.3519,0.53771,1
7.4897,0.56982,1
7.6265,0.60089,1
7.7615,0.63736,1
7.9055,0.67108,1
8.0486,0.70829,1
8.1859,0.75537,1
8.3243,0.80012,1
8.4634,0.84664,1
8.6009,0.88793,1
8.7399,0.93889,1
8.8774,0.98663,1
9.0157,1.0396,1
9.1536,1.0970,1
9.2917,1.1527,1
9.4277,1.2192,1
9.6652,1.3109,1
10.750,1.8980,1
11.913,2.7905,1
13.245,4.0996,1
14.728,6.0386,1
16.378,8.8073,1
18.227,12.790,1
20.267,17.864,1
22.561,24.408,1
25.073,33.709,1
27.888,44.540,1
31.011,58.427,1
34.479,75.492,1
38.348,94.969,1
42.655,118.68,1
47.435,144.36,1
52.757,173.57,1
58.674,205.75,1
65.258,241.16,1
72.580,279.69,1
80.729,323.89,1
89.798,370.32,1
99.873,415.92,1
111.10,462.20,1
121.22,500.69,1
131.29,537.94,1
141.35,574.43,1
151.49,606.99,1
161.58,637.48,1
171.63,666.92,1
181.77,697.10,1
191.85,726.37,1
201.96,765.73,1
212.06,802.31,1
222.14,830.94,1
232.22,861.19,1
242.30,881.05,1
252.33,904.58,1
262.40,922.40,1
272.55,937.60,1
282.61,955.57,1
292.61,971.56,1
302.77,990.34,1
175.10,679.14,2
178.46,688.59,2
185.09,709.08,2
188.54,716.93,2
195.18,739.35,2
198.64,753.67,2
205.27,781.12,2
208.74,793.02,2
215.35,811.02,2
218.82,820.67,2
225.44,842.88,2
228.90,851.34,2
235.51,865.14,2
238.97,869.00,2
245.68,887.00,2
249.06,895.07,2
255.76,911.43,2
259.14,915.05,2
265.85,927.38,2
269.22,931.13,2
275.84,944.36,2
279.30,948.84,2
285.93,963.66,2
289.36,969.54,2
296.08,979.80,2
299.53,987.40,2
''',
    'schliesser2017_table13_cl_sodalite.csv' : '''\
# J. Schliesser, K. Lilova, E. M. Pierce, L. Wu, D. M. Missimer, B. F.
# Woodfield and A. Navrotsky, J. Chem. Thermodyn. 114 (2017) 14, Table 13
# (pp. 45-46 of the accepted manuscript): smoothed heat capacity Cp and
# entropy S(T) - S(0) (J per K and mol of Na8.04Al6.06Si5.94O24Cl1.92.7.33H2O,
# M = 1099.28 g/mol, the water included) of synthetic Cl-sodalite at
# temperature T (K), from fits to the measured Cp of Table 6 (with the
# transition from 188 to 303 K). Expanded uncertainties (about 95%) as
# given: 2% from 2 to 10 K, 1% from 10 to 302 K. Rows from 2 to 300 K
# (those at 1 and 305 K lie outside the measurements).
T_K,Cp_J_per_K_mol,S_J_per_K_mol
2,0.02279,0.01688
3,0.05096,0.03088
4,0.09984,0.05165
5,0.17765,0.08167
6,0.29432,0.12369
7,0.46265,0.18095
8,0.69998,0.25731
9,1.0327,0.35790
10,1.4879,0.48907
15,6.4351,1.8586
20,17.088,5.0246
25,33.354,10.492
30,53.849,18.332
35,77.496,28.370
40,104.11,40.424
45,130.84,54.223
50,158.03,69.414
60,212.90,103.07
70,267.34,139.99
80,319.97,179.16
90,369.64,219.74
100,415.77,261.11
110,458.32,302.76
120,497.62,344.34
130,534.19,385.64
140,568.57,426.49
150,601.24,466.84
160,632.59,506.65
170,662.87,545.92
180,692.28,584.64
190,721.37,622.84
200,759.00,660.76
210,796.67,698.76
220,824.97,736.47
230,854.34,773.80
240,874.77,810.62
250,897.81,846.78
260,917.76,882.41
270,933.75,917.34
273.15,939.23,928.21
280,951.27,951.62
290,968.42,985.31
298.15,982.39,1012.3
300,985.63,1018.4
''' }

def tables( p ):
    for fn, text in TABLES.items():
        p.add( fn, origin = ORIGIN, url = f'https://doi.org/{DOI}',
               terms = 'publication-values', doi = DOI, note = (
                   'values transcribed from the table, as printed in the'
                   ' accepted manuscript (public at'
                   ' https://www.osti.gov/biblio/1361348), which may differ'
                   ' from the published version' ) ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Na4Si3Al3O12Cl_sg218_Sodalite.ncmat' )
    fetch.cod_cif( p, 9013320, note = ( 'Antao et al. 2008 (AMCSD 0006211), '
                                        'used' ) )
    fetch.cod_cif( p, 2101556, note = ( 'McMullan et al. 1996, neutron, '
                                        'room temperature' ) )
    fetch.cod_cif( p, 1000028, note = 'Hassan and Grundy 1984' )
    fetch.cod_cif( p, 1011185, note = 'Pauling 1930' )
    fetch.cod_cif( p, 9003318, note = 'Hassan et al. 2004, at 301K' )
    fetch.cod_cif( p, 9003323, note = 'Hassan et al. 2004, at 543K' )
    fetch.mp_cif( p, 23145, note = 'DFT' )
    fetch.phonondb( p, 23145, 'c191b6f9-8353-48db-9ec5-ba9d31d89159',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 23145, note = ( 'DFT (VASP, pheasy), at its '
                                            'relaxed cell' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
