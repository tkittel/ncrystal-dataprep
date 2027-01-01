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
# phonondb and of the Materials Project (DOS, force constants and Born
# charges, needs MATERIALSPROJECT_USER_API_KEY), and the heat capacity and
# entropy of Schliesser et al. 2017, transcribed from its tables (the
# ThermoML archive of NIST TRC has only its NaReO4 data). Also (MORE_TABLES)
# the heat capacity of Komada et al. 1995, the Ueq of Hassan and Grundy
# 1984, the neutron U of McMullan et al. 1996 from 295 to 1200 K and the
# Uiso of Hassan et al. 2004 from 301 to 1255 K. NIST-JANAF has no table of
# sodalite, and EXFOR no measurements of it (see README.md).

import os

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

KOMADA = ( '10.1006/jcht.1995.0116',
           'N. Komada, E. F. Westrum Jr., B. S. Hemingway, M. Yu. Zolotov,'
           ' Y. V. Semenov, I. L. Khodakovsky and L. M. Anovitz, J. Chem.'
           ' Thermodyn. 27 (1995) 1119' )
HASSAN = ( '10.1107/S0108768184001683',
           'I. Hassan and H. D. Grundy, Acta Cryst. B 40 (1984) 6' )
MCMULLAN = ( '10.1107/S0108768196004132',
             'R. K. McMullan, S. Ghose, N. Haga and V. Schomaker, Acta'
             ' Cryst. B 52 (1996) 616' )
MCMULLAN_SAMPLE = '''\
# Sample (pp. 616-618): natural sodalite from Litchfield, Maine (microprobe
# Na 3.98, Si 3.06, Al 2.97, Cl 1.00), single crystal neutron diffraction
# (about 1.05 Aa), P-43n, a = 8.882(1) Aa at 295 K (Table 1). Crystal S1
# at 295 to 700 K, crystal S2 at 800 to 1200 K (S2 without absorption
# correction). Na and Cl refined with third and fourth order terms, O with
# third order terms (and fourth order from 700 K), Si and Al harmonic.
# Occupancies of Na and Cl fixed at 1 below 1200 K. In these tables Si is
# on 6(d) at (1/4,0,1/2) and Al on 6(c) at (1/4,1/2,0), with O at (x,y,z)
# = (0.13925,0.43851,0.14954) at 295 K: the setting of COD 9013320 with y
# and z exchanged. Errors (esd_ columns) in units of the last printed digit.
# unsure: 0 read without doubt.
'''
HASSAN2004 = ( '10.2138/am-2004-2-315',
               'I. Hassan, S. M. Antao and J. B. Parise, Am. Mineral. 89'
               ' (2004) 359' )

# Further tables of publications, transcribed as printed (see the headers).

MORE_TABLES = {
    'komada1995_table1.csv' : ( *KOMADA, '''\
# N. Komada et al., J. Chem. Thermodyn. 27 (1995) 1119, Table 1 (p. 1123):
# measured massic heat capacity cp (J/(K g)) of sodalite by adiabatic
# calorimetry, 15.83 to 344.85 K, series I to XI in the order printed, as
# measured (the inclusions not subtracted, their melting gives the anomaly
# from 225 to 265 K). Footnotes: a not included in the fit for the curvature
# correction, b no curvature correction, c not included in the fit for
# smoothing. IPTS-48 above 90.18 K. Natural sodalite from Mont
# Saint-Hilaire, Na7.99K0.01(Al6.00Si5.96Fe0.04O23.98)Cl1.96(SO4)0.02,
# M = 970.67 g/mol (46 atoms per formula), with NaCl(aq) fluid inclusions
# (about 1e-3 by volume) and acmite (3e-3).
series,T/K,cp/(J K^-1 g^-1),footnotes,unsure
I,118.22,0.4271,,0
I,123.26,0.4435,,0
I,128.31,0.4606,,0
I,133.37,0.4771,,0
I,138.44,0.4933,,0
I,143.51,0.5085,,0
I,148.61,0.5230,,0
I,153.70,0.5385,,0
I,158.80,0.5526,,0
I,163.91,0.5662,,0
I,169.02,0.5799,,0
I,174.14,0.5936,,0
I,179.27,0.6073,,0
I,184.39,0.6209,,0
I,189.53,0.6330,,0
I,194.66,0.6444,,0
I,199.81,0.6538,,0
I,204.97,0.6618,a,0
I,210.12,0.6749,,0
I,215.26,0.6869,,0
I,220.41,0.6971,,0
I,225.56,0.7087,,0
I,230.71,0.7187,,0
I,235.86,0.7312,"a,b,c",0
I,240.99,0.7461,"a,b,c",0
II,220.67,0.6967,,0
II,226.27,0.7095,,0
II,232.43,0.7238,"a,b,c",0
II,238.60,0.7359,"a,b,c",0
II,244.76,0.7552,"a,b,c",0
II,250.87,0.7909,"a,b,c",0
II,257.05,0.7754,"a,b,c",0
II,263.28,0.7829,,0
II,269.46,0.7942,,0
II,275.62,0.8057,,0
II,281.78,0.8177,,0
II,294.09,0.8372,,0
II,300.26,0.8433,,0
II,306.41,0.8490,,0
II,312.59,0.8589,,0
II,318.76,0.8687,,0
II,324.94,0.8773,,0
II,331.11,0.8861,,0
II,337.29,0.8923,a,0
II,343.39,0.9061,,0
III,238.05,0.7330,"a,b,c",0
III,242.65,0.7516,"a,b,c",0
III,245.74,0.7601,"a,b,c",0
III,247.80,0.7812,"a,b,c",0
III,249.84,0.8011,"a,b,c",0
III,251.92,0.7793,"a,b,c",0
III,254.01,0.7783,"a,b,c",0
III,258.17,0.7760,"a,b,c",0
III,264.39,0.7851,,0
III,270.57,0.7963,,0
III,276.75,0.8075,,0
III,282.93,0.8207,,0
III,289.12,0.8309,,0
III,295.32,0.8374,,0
III,301.52,0.8458,,0
III,307.72,0.8538,,0
III,313.91,0.8612,,0
III,320.10,0.8722,,0
III,326.28,0.8816,,0
III,332.47,0.8903,,0
III,338.66,0.8989,,0
III,344.85,0.9091,,0
IV,226.71,0.7115,,0
IV,231.78,0.7219,"a,b,c",0
IV,236.92,0.7320,"a,b,c",0
IV,241.05,0.7396,"a,b,c",0
IV,243.63,0.7443,"a,b,c",0
IV,245.18,0.7531,"a,b,c",0
IV,248.29,0.7565,"a,b,c",0
IV,251.39,0.7653,"a,b,c",0
IV,252.95,0.7639,"a,b,c",0
IV,256.57,0.7706,"a,b,c",0
IV,261.74,0.7788,,0
V,238.67,0.7377,"a,b,c",0
V,239.71,0.7358,"a,b,c",0
V,243.31,0.7490,"a,b,c",0
V,246.91,0.7568,"a,b,c",0
V,247.94,0.7678,"a,b,c",0
V,251.55,0.7813,"a,b,c",0
V,257.76,0.7741,"a,b,c",0
V,261.40,0.7774,,0
V,262.43,0.7796,,0
V,266.05,0.7884,,0
V,272.25,0.7989,,0
V,278.43,0.8094,,0
V,284.10,0.8211,,0
V,289.27,0.8297,,0
V,294.43,0.8365,,0
V,299.60,0.8427,,0
V,304.78,0.8485,,0
V,309.95,0.8557,,0
VI,240.10,0.7413,"a,b,c",0
VI,243.19,0.7476,"a,b,c",0
VI,245.51,0.7574,"a,b,c",0
VI,247.07,0.7592,"a,b,c",0
VI,248.62,0.7656,"a,b,c",0
VI,250.17,0.7739,"a,b,c",0
VI,251.72,0.7759,"a,b,c",0
VI,253.28,0.7754,"a,b,c",0
VI,254.84,0.7704,"a,b,c",0
VI,256.39,0.7714,"a,b,c",0
VI,257.95,0.7746,"a,b,c",0
VI,261.32,0.7790,,0
VII,226.57,0.7105,,0
VII,230.09,0.7158,,0
VII,235.25,0.7269,"a,b,c",0
VII,240.40,0.7415,"a,b,c",0
VII,244.51,0.7491,"a,b,c",0
VII,246.84,0.7596,"a,b,c",0
VII,248.38,0.7714,"a,b,c",0
VII,249.93,0.7813,"a,b,c",0
VII,251.48,0.7800,"a,b,c",0
VII,253.05,0.7671,"a,b,c",0
VII,254.61,0.7702,"a,b,c",0
VII,256.17,0.7701,"a,b,c",0
VII,260.04,0.7762,,0
VII,266.24,0.7872,,0
VII,272.42,0.7967,,0
VII,278.61,0.8088,,0
VII,283.76,0.8188,,0
VII,286.60,0.8235,,0
VII,288.15,0.8274,,0
VII,289.70,0.8285,,0
VII,291.26,0.8296,,0
VII,294.62,0.8347,,0
VII,300.31,0.8418,,0
VII,306.51,0.8511,,0
VII,312.70,0.8583,,0
VII,318.88,0.8678,,0
VII,325.07,0.8755,,0
VII,331.25,0.8840,,0
VII,337.45,0.8926,,0
VII,343.65,0.9019,,0
VIII,70.74,0.2365,,0
VIII,74.02,0.2512,,0
VIII,77.65,0.2681,,0
VIII,81.47,0.2860,,0
VIII,85.47,0.3049,,0
VIII,89.70,0.3222,,0
VIII,94.14,0.3388,,0
VIII,98.82,0.3565,,0
VIII,103.53,0.3739,,0
VIII,108.34,0.3918,,0
VIII,113.34,0.4098,,0
VIII,118.37,0.4270,,0
VIII,123.40,0.4442,,0
VIII,128.45,0.4610,,0
IX,60.71,0.1902,,0
IX,63.50,0.2040,,0
IX,66.59,0.2187,,0
IX,69.83,0.2328,,0
IX,73.25,0.2478,,0
IX,76.83,0.2640,,0
IX,80.60,0.2820,,0
X,15.83,0.00637,,0
X,16.76,0.00778,,0
X,17.66,0.00920,,0
X,18.64,0.0112,,0
X,19.70,0.0134,,0
X,20.76,0.0160,,0
X,21.83,0.0188,,0
X,22.92,0.0219,,0
X,24.13,0.0256,,0
X,25.47,0.0299,,0
X,26.82,0.0345,,0
X,28.18,0.0392,,0
X,29.55,0.0446,,0
X,31.15,0.0506,,0
X,32.96,0.0581,,0
X,34.77,0.0660,,0
X,36.61,0.0743,,0
X,38.46,0.0825,,0
X,40.54,0.0924,,0
X,42.85,0.1033,,0
X,45.18,0.1146,,0
X,47.52,0.1261,,0
X,49.89,0.1373,,0
X,52.30,0.1490,,0
X,54.80,0.1616,,0
X,57.43,0.1737,,0
X,60.20,0.1879,,0
X,63.10,0.2022,,0
X,66.16,0.2167,,0
XI,230.50,0.7184,,0
XI,235.57,0.7313,"a,b,c",0
XI,240.70,0.7454,"a,b,c",0
XI,244.30,0.7535,"a,b,c",0
XI,246.37,0.7651,"a,b,c",0
XI,248.42,0.7864,"a,b,c",0
XI,250.48,0.7970,"a,b,c",0
XI,252.56,0.7756,"a,b,c",0
XI,254.65,0.7702,"a,b,c",0
XI,256.73,0.7741,"a,b,c",0
''' ),
    'komada1995_table2.csv' : ( *KOMADA, '''\
# N. Komada et al., J. Chem. Thermodyn. 27 (1995) 1119, Table 2 (p. 1124):
# measured massic heat capacity cp (J/(K g)) of sodalite by DSC (23.55 mg),
# 340 to 1000 K, series in the order printed. Footnote a: not included in
# the fit for smoothing (Eq. 1, standard deviation 0.51%). Natural sodalite
# from Mont Saint-Hilaire,
# Na7.99K0.01(Al6.00Si5.96Fe0.04O23.98)Cl1.96(SO4)0.02, M = 970.67 g/mol (46
# atoms per formula), with NaCl(aq) fluid inclusions (about 1e-3 by volume)
# and acmite (3e-3).
series,T/K,cp/(J K^-1 g^-1),footnotes,unsure
I,340.2,0.8844,,0
I,360.2,0.9138,,0
I,380.1,0.9385,,0
I,400.1,0.9615,,0
II,340.2,0.8848,,0
II,360.2,0.9107,,0
II,380.1,0.9349,,0
II,400.1,0.9563,,0
II,420.1,0.9776,,0
III,449.9,0.9904,,0
III,454.9,0.9951,,0
III,479.9,1.010,,0
III,499.8,1.024,,0
III,509.8,1.028,,0
III,517.3,1.030,,0
IV,519.8,1.039,,0
IV,539.7,1.050,,0
IV,559.7,1.061,,0
IV,579.6,1.072,,0
IV,598.6,1.088,,0
V,519.8,1.034,,0
V,539.7,1.048,,0
V,559.7,1.056,,0
V,579.6,1.068,,0
V,599.6,1.080,,0
V,619.5,1.090,,0
V,639.5,1.101,,0
V,648.5,1.112,,0
VI,519.8,1.041,,0
VI,539.7,1.055,,0
VI,559.7,1.068,,0
VI,579.6,1.081,,0
VI,598.6,1.092,,0
VII,659.4,1.105,,0
VII,679.4,1.117,,0
VII,699.3,1.118,,0
VII,719.3,1.123,,0
VII,739.3,1.134,,0
VII,748.2,1.140,,0
VIII,798.1,1.157,,0
IX,819.1,1.178,,0
IX,829.0,1.184,,0
IX,839.0,1.188,,0
IX,848.0,1.189,,0
X,819.1,1.172,,0
X,829.0,1.178,,0
X,839.0,1.189,,0
X,848.0,1.190,,0
XI,868.9,1.190,,0
XI,888.9,1.200,,0
XI,897.9,1.201,,0
XII,947.8,1.232,,0
XIII,997.5,1.243,,0
XIV,539.7,1.041,a,0
XIV,558.7,1.059,,0
''' ),
    'komada1995_table5.csv' : ( *KOMADA, '''\
# N. Komada et al., J. Chem. Thermodyn. 27 (1995) 1119, Table 5 (p. 1129):
# smoothed molar thermodynamic functions of sodalite, Cp/R, S/R, H/(R K) and
# Phi/R (R = 8.31451 J/(K mol)) per mol of the sample formula, 0 to 1000 K,
# with the contributions of the inclusions subtracted (p. 1128) and not
# adjusted to the end member. The values at 5 and 10 K are printed in
# parentheses (extrapolated). Natural sodalite from Mont Saint-Hilaire,
# Na7.99K0.01(Al6.00Si5.96Fe0.04O23.98)Cl1.96(SO4)0.02, M = 970.67 g/mol (46
# atoms per formula), with NaCl(aq) fluid inclusions (about 1e-3 by volume)
# and acmite (3e-3).
T/K,"Cp,m/R",S/R,H/(R K),Phi/R,unsure
0,0,0,0,0,0
5,(0.02),(0.01),(0.02),(0.00),0
10,(0.16),(0.05),(0.39),(0.01),0
15,0.62,0.19,2.14,0.05,0
20,1.64,0.49,7.49,0.11,0
25,3.29,1.02,19.58,0.24,0
30,5.37,1.80,41.08,0.43,0
40,10.45,4.02,119.4,1.03,0
50,16.07,6.95,251.9,1.91,0
60,21.77,10.38,441.0,3.03,0
70,27.23,14.15,686.2,4.35,0
80,32.52,18.14,985.2,5.82,0
90,37.54,22.26,1336,7.42,0
100,42.15,26.46,1735,9.11,0
120,50.44,34.89,2662,12.71,0
140,58.01,43.24,3748,16.47,0
160,64.83,51.44,4977,20.33,0
180,70.97,59.44,6336,24.24,0
200,76.40,67.20,7811,28.15,0
220,81.20,74.71,9388,32.04,0
240,85.92,81.98,11060,35.90,0
260,90.18,89.03,12820,39.72,0
280,94.53,95.87,14670,43.49,0
298.15,97.70,101.9,16410,46.86,0
300,97.97,102.5,16600,47.20,0
320,101.2,108.9,18590,50.86,0
350,106.4,118.2,21700,56.24,0
400,111.0,132.7,27110,64.90,0
450,115.9,146.1,32780,73.18,0
500,119.9,158.5,38680,81.10,0
550,123.3,170.1,44770,88.66,0
600,126.4,180.9,51010,95.94,0
650,129.0,191.1,57390,102.9,0
700,131.4,200.8,63900,109.5,0
750,133.7,209.9,70530,115.9,0
800,136.0,218.6,77270,122.1,0
850,138.4,226.9,84130,128.0,0
900,140.8,235.0,91110,133.7,0
950,143.3,242.6,98220,139.3,0
1000,146.1,250.0,105500,144.6,0
''' ),
    'hassan1984_table1.csv' : ( *HASSAN, '''\
# I. Hassan and H. D. Grundy, Acta Cryst. B 40 (1984) 6, Table 1 (p. 9):
# positions and Ueq (1e-4 Aa^2, one third of the trace of U) of natural
# sodalite from the Princess Mine, Bancroft, Ontario, single crystal X-ray
# (Mo K-alpha, 157 observed reflections, R = 0.017), P-43n, a = 8.882(1) Aa.
# The temperature is not stated (room temperature). Esds of Ueq are not
# given, the anisotropic U only deposited. Errors in units of the last
# digits, as printed.
atom,occupancy,site,x,x err,y,y err,z,z err,Ueq (A^2 x 10^4),unsure
Na,1.0,8(e),0.1778,2,0.1778,,0.1778,,198,0
Cl,1.0,2(a),0,,0,,0,,249,0
Si,1.0,6(c),1/4,,1/2,,0,,79,0
Al,1.0,6(d),1/4,,0,,1/2,,81,0
O,1.0,24(i),0.1390,3,0.1494,3,0.4383,2,122,0
''' ),
    'mcmullan1996_table3_uij.csv' : ( *MCMULLAN, '''\
# R. K. McMullan, S. Ghose, N. Haga and V. Schomaker, Acta Cryst. B 52
# (1996) 616, Table 3 (p. 620): anisotropic displacements Uij (1e-4 Aa^2)
# at 295, 500, 600, 700, 900 and 1200 K. Site symmetry fixes the others:
# Na U22 = U33 = U11, U13 = U23 = U12, Si and Al U33 = U22 and no
# off-diagonal terms, Cl isotropic. flag: U11(Cl) at 700 K is printed
# 690(5), but Table 7(a) gives U1(Cl) = 0.0590(10) Aa^2 at 700 K (all
# other temperatures agree), so one of them is a misprint. At 1200 K the
# principal values of Na from U11 and U12 (0.0796 and 0.2206 Aa^2) differ
# from those of Table 7(a) (0.0867 and 0.2267).
''' + MCMULLAN_SAMPLE + '''\
parameter,295K,esd_295K,500K,esd_500K,600K,esd_600K,700K,esd_700K,900K,\
esd_900K,1200K,esd_1200K,flag,unsure
U11(O),111,2,172,3,200,4,228,3,334,5,430,6,,0
U22(O),111,2,168,2,197,2,229,2,355,2,556,4,,0
U33(O),111,2,168,3,193,4,225,3,323,3,449,6,,0
U12(O),9,2,12,3,14,3,16,3,23,4,35,4,,0
U13(O),50,1,81,2,94,2,112,2,167,2,230,2,,0
U23(O),0,2,4,3,6,3,4,3,7,4,18,4,,0
U11(Na),208,6,341,10,407,10,462,9,793,18,1266,40,,0
U12(Na),12,8,2,11,16,12,30,12,101,24,470,45,,0
U11(Si),59,4,81,6,96,6,110,5,139,7,207,8,,0
U22(Si)=U33,68,3,98,4,109,4,126,3,193,5,248,5,,0
U11(Al),67,5,92,7,101,7,118,6,171,9,201,10,,0
U22(Al)=U33,70,3,100,4,119,4,136,4,192,6,248,6,,0
U11(Cl),257,5,405,7,479,7,690,5,1247,16,1963,17,"700 K: 690(5) as \
printed, Table 7(a) U1(Cl) = 0.0590(10)",0
''' ),
    'mcmullan1996_table7a.csv' : ( *MCMULLAN, '''\
# R. K. McMullan, S. Ghose, N. Haga and V. Schomaker, Acta Cryst. B 52
# (1996) 616, Table 7(a) (p. 625): principal components of the msd (Aa^2)
# computed from the Uij of Table 3, at 295 to 1200 K. U1(Al), U1(Si) along
# the 4-fold axis (once), U3 twice. U1(Na) twice, U3(Na) along [111]
# (once). flag: U1(Cl) at 700 K, 0.0590(10), against U11(Cl) = 690(5)
# (1e-4 Aa^2) of Table 3. The esd of U1(Na) at 700 K is printed (1), out
# of line with the others (probably 10).
''' + MCMULLAN_SAMPLE + '''\
parameter,295K,esd_295K,500K,esd_500K,600K,esd_600K,700K,esd_700K,900K,\
esd_900K,1200K,esd_1200K,flag,unsure
U1(Al),0.0067,5,0.0092,7,0.0101,7,0.0118,6,0.0171,9,0.0205,11,,0
U3(Al),0.0070,3,0.0100,4,0.0119,4,0.0136,4,0.0192,6,0.0252,6,,0
U1(Si),0.0059,4,0.0081,5,0.0096,5,0.0110,5,0.0139,7,0.0209,9,,0
U3(Si),0.0068,2,0.0098,3,0.0109,4,0.0126,5,0.0193,4,0.0251,5,,0
U1(O),0.0060,1,0.0088,2,0.0103,2,0.0114,3,0.0161,2,0.0213,3,,0
U2(O),0.0111,1,0.0167,2,0.0196,2,0.0228,3,0.0353,3,0.0549,4,,0
U3(O),0.0161,2,0.0252,2,0.0293,3,0.0340,4,0.0498,4,0.0687,4,,0
U1(Na),0.0195,5,0.0339,7,0.0391,8,0.0431,1,0.0692,17,0.0867,39,"700 K \
esd printed (1)",0
U3(Na),0.0232,6,0.0345,8,0.0438,9,0.0522,10,0.0995,20,0.2267,20,,0
U1(Cl),0.0257,5,0.0405,7,0.0479,7,0.0590,10,0.1247,16,0.1963,17,"700 K: \
0.0590(10) against Table 3 U11(Cl) = 690(5)",0
''' ),
    'mcmullan1996_table7b.csv' : ( *MCMULLAN, '''\
# R. K. McMullan, S. Ghose, N. Haga and V. Schomaker, Acta Cryst. B 52
# (1996) 616, Table 7(b) (p. 625): least-squares fits of the msd of Table
# 7(a) (all six temperatures) to U = A + B T, A in 1e-3 Aa^2, B in 1e-5
# Aa^2/K, wR, the mean |U(obs) - U(calc)| (Aa^2) and its mean over sigma.
# The ninth row is printed U1(Na) a second time: it is U3(Na) (text, p.
# 625). flag: the last two rows, A = 14.9 and 23.3, reproduce the printed
# mean |U(obs) - U(calc)| (0.0257 and 0.0200) only with a minus sign
# (with the printed sign 0.0381 and 0.0387), although the text (p. 625)
# quotes 0.0149 and 0.0233 Aa^2 at 0 K: these two fits are not used.
''' + MCMULLAN_SAMPLE + '''\
parameter,A_x1e3,esd_A,B_x1e5,esd_B,wR,mean_abs_Delta_A2,\
mean_Delta_over_sigma,flag,unsure
U1(Al),1.6,7,1.54,11,0.062,0.0007,0.9,,0
U3(Al),0.6,4,1.98,6,0.051,0.0007,1.5,,0
U1(Si),0.9,6,1.51,9,0.062,0.0007,1.1,,0
U3(Si),0.5,3,1.94,5,0.075,0.0010,3.2,,0
U1(O),1.0,3,1.63,3,0.045,0.0005,1.8,,0
U2(O),-1.7,3,3.97,3,0.135,0.0031,11.4,,0
U3(O),-2.6,4,5.59,4,0.061,0.0021,6.6,,0
U1(Na),-0.9,9,6.8,2,0.072,0.0034,2.2,,0
U1(Na),14.9,11,10.9,2,0.218,0.0257,16.1,"printed U1(Na), is U3(Na); A \
reproduces the residual only as -14.9",0
U1(Cl),23.3,10,13.4,1,0.276,0.0200,16.7,"A reproduces the residual only \
as -23.3",0
''' ),
    'hassan2004_table2.csv' : ( *HASSAN2004, '''\
# I. Hassan, S. M. Antao and J. B. Parise, Am. Mineral. 89 (2004) 359,
# Table 2 (p. 361): positions and Uiso (1e-2 Aa^2) of natural sodalite
# (Bancroft, Ontario) at 28 to 982 C (as printed, 301 to 1255 K), from
# Rietveld refinements of synchrotron X-ray powder data (0.92007 Aa, NSLS
# X7B), heated at about 9.5 C/min, occupancies fixed to the ideal formula,
# U(Al) = U(Si) imposed. Printed with parameters as rows: here one row per
# temperature. The first row (SC20) is the single crystal refinement at
# 20 C of Hassan and Grundy 1984. Al at (1/4,0,1/2), Si at (1/4,1/2,0)
# (footnote), Na at (x,x,x), Cl at (0,0,0). The esd of O y at 588 C is
# printed (0), Na x at 982 C is printed 0.1868(2)) with a stray bracket.
# Errors (esd_ columns) in units of the last printed digit. unsure: 0 read
# without doubt.
T_degC,U_AlSi_x100_A2,esd_U_AlSi_x100_A2,O_x,esd_O_x,O_y,esd_O_y,O_z,\
esd_O_z,U_O_x100_A2,esd_U_O_x100_A2,Na_x,esd_Na_x,U_Na_x100_A2,\
esd_U_Na_x100_A2,U_Cl_x100_A2,esd_U_Cl_x100_A2,unsure
20 (SC20),0.79,5,0.1390,3,0.1494,3,0.4383,2,1.20,4,0.1778,2,1.96,5,2.47,5,0
28,0.51,4,0.13974,1,0.15013,1,0.43895,1,0.24,5,0.1779,1,1.77,5,2.40,6,0
43,0.491,34,0.13946,1,0.14984,1,0.43876,1,0.18,5,0.1781,1,1.66,5,2.38,6,0
58,0.498,33,0.13979,1,0.15017,1,0.43908,1,0.26,4,0.1781,1,1.82,5,2.55,6,0
104,0.604,35,0.14038,1,0.15074,1,0.43992,1,0.44,5,0.1782,1,2.28,6,3.11,7,0
164,0.66,4,0.14064,1,0.15099,1,0.44052,1,0.57,5,0.1785,1,2.61,6,3.63,7,0
270,0.90,4,0.14122,1,0.15155,1,0.44178,1,0.92,5,0.1788,2,3.47,7,4.65,8,0
376,0.83,4,0.14165,1,0.15194,1,0.44303,1,1.04,6,0.1798,2,3.87,8,5.71,9,0
482,1.16,4,0.14229,1,0.15255,1,0.44450,1,1.49,6,0.1800,2,4.97,8,7.00,10,0
588,1.06,4,0.14272,1,0.15294,0,0.44612,1,1.71,6,0.1816,2,5.41,8,8.65,11,0
694,1.22,4,0.14333,1,0.15351,1,0.44772,1,2.07,6,0.1822,2,6.31,9,10.16,12,0
800,1.30,5,0.14369,1,0.15384,1,0.44922,1,2.38,7,0.1835,2,6.92,11,12.00,15,0
906,1.50,5,0.14428,1,0.15438,1,0.45155,1,2.96,8,0.1854,2,8.13,12,14.98,18,0
967,1.55,5,0.14471,1,0.15479,1,0.45286,1,3.24,8,0.1864,2,8.66,13,16.67,20,0
982,1.64,6,0.14460,1,0.15467,1,0.45305,1,3.34,8,0.1868,2,8.92,14,17.17,21,0
''' ),
}

def more_tables( p ):
    for fn, ( doi, origin, text ) in MORE_TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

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
    fetch.phonondb( p, 23145, 'c191b6f9-8353-48db-9ec5-ba9d31d89159',
                    note = 'uij used' )
    mp = ( 'mp-23145.cif', 'mp-23145_phonon_dos.json',
           'mp-23145_force_constants.json.xz', 'mp-23145_born.json' )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 23145, note = 'DFT' )
        fetch.mp_phonon_dos( p, 23145, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell' ) )
        fetch.mp_force_constants( p, 23145, note = 'VDOS candidate' )
        fetch.mp_born( p, 23145 )
    else:
        for f in mp:
            if f in p.old:
                p.entries[f] = p.old[f]
    tables( p )
    more_tables( p )
    p.write()

if __name__ == '__main__':
    main()
