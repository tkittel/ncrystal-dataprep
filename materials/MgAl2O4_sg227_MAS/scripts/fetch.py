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
# phonondb and of the Materials Project, the heat capacity from the
# NIST-JANAF tables, and the values transcribed from tables of Klemme and
# Ahrens 2007 and King 1955 (measured heat capacity and entropy) and of
# Ishii et al. 1982 (zone centre phonon frequencies). EXFOR has no
# measurements of MgAl2O4 (see README.md).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

KLEMME = ( '10.1007/s00269-006-0128-4', 'S. Klemme and M. Ahrens, Phys.'
           ' Chem. Miner. 34 (2007) 59' )
KLEMME_SAMPLE = """\
# Sample (p. 60): synthetic polycrystalline MgAl2O4 from MgO (99.999%) and
# Al2O3 (99.99%), fired in CO2 at 1773 K for 24 h, cooled slowly to 1373 K
# (24 h) and to 973 K (held 24 h, "to avoid uncontrolled degree of
# structural disorder"), drop-quenched in water, a0 = 8.0848(90) Aa, no
# impurities by X-ray diffraction. The degree of Mg-Al inversion is not
# stated (p. 70: samples quenched from above 1000C freeze the disorder
# of about 900 to 1000C, and Chamberlin et al. 1995 found Cp and S298 not
# significantly affected by it). Quasi-adiabatic (isoperibol) step-heating
# calorimetry of small thin disks (pp. 60, 69), corrected for the empty
# calorimeter and the grease, uncertainty 0.5% (p. 69). Mass and molar mass
# not stated.
"""
KING = ( '10.1021/j150525a005', 'E. G. King, J. Phys. Chem. 59 (1955) 218' )
KING_SAMPLE = """\
# Sample (p. 218): MgO.Al2O3 from pure hydrated alumina and reagent grade
# magnesia, heated for several periods, including 15 hours at 1480-1500C,
# 28.33% MgO and 71.62% Al2O3 (theory 28.34 and 71.66), X-ray pattern as in
# the ASTM catalogue, 147.77 g, mol. wt. 142.28. Adiabatic calorimetry, 51 to
# 298 K. Defined calorie: 1 cal = 4.1840 absolute joules (p. 218). The degree
# of Mg-Al inversion is not stated (Klemme and Ahrens 2007, p. 70, estimate
# 0.35 from the synthesis).
"""

ISHII = ( '10.1007/BF00309015', 'M. Ishii, J. Hiraishi and T. Yamanaka,'
          ' Phys. Chem. Miner. 8 (1982) 64' )
ISHII_SAMPLES = """\
# Samples (p. 64): MgO.3Al2O3 single crystal (Czochralski, 11.56 wt% MgO,
# 88.44 wt% Al2O3), measured here (infrared reflection, Kramers-Kronig
# analysis of the (110) face, p. 65, Raman at 300, 180 and 70 K,
# essentially identical, p. 66). The values of stoichiometric MgO.Al2O3 are
# quoted from O'Horo et al. 1973 (TO, Raman at 180 K) and Grimes et al. 1978
# (LO).
"""
TABLES = {
    'ishii1982_table3.csv' : ( *ISHII, """\
# Ishii et al., Phys. Chem. Miner. 8 (1982) 64, Table 3 (p. 66): TO and LO
# frequencies (cm^-1) of the infrared active F1u modes, eps0 and eps_inf of
# MgO.3Al2O3 and of stoichiometric MgO.Al2O3 (TO and eps of O'Horo et al.
# 1973, column a, LO and eps0 = 8.42 of Grimes et al. 1978, column b). The
# single eps values printed under each compound are in its TO column. The
# TO at 428 cm^-1 of MgO.Al2O3 is very weak (p. 66). Its LO at 428 and 309
# cm^-1 are not measured: 428 assumed (no splitting), 309 from an
# oscillator fit of Striefler and Boldish 1978 (p. 67), and not listed
# here. unsure: 0 read without doubt.
""" + ISHII_SAMPLES + """\
mode,MgO.3Al2O3_TO,MgO.3Al2O3_LO,MgO.Al2O3_TO(a),MgO.Al2O3_LO(b),unsure
v1,308,313,305,,0
v2,494,609,428,,0
v3,569,570,485,630,0
v4,685,878,670,855,0
eps0,9.49,,8.42,,0
eps_inf,3.57,,2.96,,0
eps0/eps_inf,2.66,,2.84,,0
Pi(vL/vT)^2,2.59,,2.75,,0
""" ),
    'ishii1982_table4.csv' : ( *ISHII, """\
# Ishii et al., Phys. Chem. Miner. 8 (1982) 64, Table 4 (p. 66): Raman
# frequencies (cm^-1) at 180 K of MgO.3Al2O3 and of stoichiometric
# MgO.Al2O3 (O'Horo et al. 1973, column a), with the assignment. Excitation
# 488 nm (Fig. 4). The F2g at 492 cm^-1 is a very weak peak (p. 68).
# unsure: 0 read without doubt.
""" + ISHII_SAMPLES + """\
MgO.3Al2O3_cm-1,MgO.Al2O3(a)_cm-1,assignment,unsure
769,772,A1g,0
725,727,2nd order Raman line,0
668,671,F2g,0
490,492,F2g,0
410,410,Eg,0
310,311,F2g,0
223,,,0
""" ),
    'ishii1982_table5_frequencies.csv' : ( *ISHII, """\
# Ishii et al., Phys. Chem. Miner. 8 (1982) 64, Table 5 (p. 67), first
# block: frequencies (cm^-1) of stoichiometric MgAl2O4, observed (from
# Tables 3 and 4) and of their rigid ion model in two fits, calc (I) (the
# weak 492 F2g, 428 TO and 428 LO weighted 1/10, p. 68) and calc (II)
# (equal weights). Symmetry species repeated on each row. measured (added,
# from the text p. 67): 0 for the LO at 428 cm^-1 (assumed equal to the TO)
# and at 309 cm^-1 (from an oscillator fit of Striefler and Boldish 1978),
# 1 otherwise. unsure: 0 read without doubt.
""" + ISHII_SAMPLES + """\
species,obs,calc_I,calc_II,measured,unsure
A1g,772,772,772,1,0
Eg,410,410,410,1,0
F2g,671,670,670,1,0
F2g,492,492,492,1,0
F2g,311,311,311,1,0
F1u(TO),670,672,672,1,0
F1u(TO),485,485,485,1,0
F1u(TO),428,426,427,1,0
F1u(TO),305,304,304,1,0
F1u(LO),855,855,855,1,0
F1u(LO),630,630,630,1,0
F1u(LO),428,429,429,0,0
F1u(LO),309,310,310,0,0
""" ),
    'klemme2007_table1_mgal2o4.csv' : ( *KLEMME, """\
# Klemme and Ahrens, Phys. Chem. Miner. 34 (2007) 59, Table 1 (pp. 61-68),
# MgAl2O4 columns (the solid solutions with Cr left out): heat capacity Cp
# (J per mol of MgAl2O4 and K) at T (K, scale not stated), 4.33 to 305.2 K,
# in the order printed. About a smooth curve the points scatter by 7% (rms)
# below 8 K, 2% from 8 to 16 K and up to 1.5% above 90 K, as printed.
""" + KLEMME_SAMPLE + """\
T_K,Cp_J_per_K_mol
4.33,0.0057
4.39,0.0056
4.46,0.0056
4.54,0.0063
4.62,0.0073
4.68,0.0062
4.75,0.0062
4.84,0.0061
4.91,0.0067
5.01,0.0051
5.11,0.0059
5.19,0.0063
5.29,0.0061
5.39,0.0066
5.48,0.0068
5.58,0.0070
5.68,0.0070
5.78,0.0070
5.87,0.0070
5.98,0.0073
6.08,0.0077
6.18,0.0086
6.30,0.0091
6.41,0.0086
6.51,0.0099
6.69,0.0093
6.81,0.0094
6.92,0.0100
7.04,0.0104
7.16,0.0106
7.28,0.0107
7.41,0.0117
7.53,0.0113
7.65,0.0126
7.78,0.0129
7.91,0.0131
8.03,0.0140
8.15,0.0148
8.29,0.0153
8.41,0.0157
8.54,0.0165
8.68,0.0173
8.81,0.0178
8.94,0.0192
9.07,0.0197
9.22,0.0205
9.35,0.0214
9.47,0.0222
9.57,0.0218
9.72,0.0243
9.93,0.0260
10.1,0.0270
10.3,0.0284
10.4,0.0299
10.6,0.0311
10.8,0.0325
11.0,0.0345
11.1,0.0356
11.3,0.0374
11.5,0.0392
11.7,0.0412
11.9,0.0428
12.1,0.0445
12.2,0.0462
12.4,0.0482
12.6,0.0501
12.8,0.0524
13.0,0.0542
13.1,0.0564
13.3,0.0586
13.5,0.0607
13.7,0.0631
13.8,0.0656
14.0,0.0680
14.2,0.0697
14.3,0.0718
14.5,0.0740
14.6,0.0769
14.8,0.0785
14.9,0.0834
15.0,0.0875
15.2,0.0857
15.3,0.0930
15.5,0.0905
15.6,0.0979
15.8,0.0960
15.9,0.103
16.0,0.105
16.1,0.109
16.4,0.107
16.5,0.110
16.8,0.118
17.2,0.125
17.5,0.132
17.9,0.140
18.2,0.149
18.6,0.158
19.0,0.168
19.3,0.178
19.7,0.190
20.1,0.201
20.5,0.214
21.0,0.227
21.4,0.241
21.8,0.257
22.2,0.272
22.7,0.290
23.2,0.307
23.6,0.325
24.1,0.346
24.6,0.368
25.1,0.392
25.6,0.415
26.1,0.441
26.6,0.467
27.1,0.494
27.6,0.523
28.1,0.553
28.6,0.582
29.1,0.614
29.6,0.646
30.1,0.681
30.6,0.718
31.1,0.753
31.6,0.792
32.1,0.835
32.6,0.876
33.1,0.916
33.6,0.966
34.1,1.005
34.6,1.052
35.1,1.103
35.6,1.150
36.1,1.196
36.6,1.261
37.1,1.320
37.6,1.371
38.1,1.431
38.6,1.493
39.1,1.553
39.6,1.618
40.1,1.687
40.6,1.750
41.1,1.812
41.6,1.894
42.1,1.955
42.6,2.039
43.1,2.111
43.6,2.185
44.1,2.267
44.6,2.361
45.1,2.433
45.6,2.525
46.1,2.594
46.6,2.693
47.1,2.792
47.6,2.871
48.1,2.971
48.6,3.070
49.1,3.171
49.6,3.267
50.1,3.377
50.6,3.475
51.1,3.584
51.6,3.706
52.1,3.819
52.6,3.902
53.1,4.045
53.6,4.141
54.1,4.466
54.6,4.393
55.4,4.577
56.3,4.828
57.3,5.095
58.3,5.362
59.3,5.641
60.3,5.947
61.3,6.249
62.3,6.540
63.3,6.858
64.3,7.173
65.3,7.517
66.3,7.860
67.3,8.184
68.3,8.528
69.3,8.922
70.3,9.270
71.3,9.657
72.3,10.0
73.3,10.4
74.3,10.8
75.3,11.2
76.3,11.6
77.3,12.0
78.3,12.5
79.3,12.9
80.3,13.3
81.3,13.8
82.3,14.2
83.3,14.7
84.3,15.1
85.3,15.6
86.3,16.0
87.3,16.5
88.3,17.0
89.3,17.5
90.3,17.9
91.3,18.4
92.3,18.5
93.3,19.2
94.3,19.8
95.2,20.4
96.2,20.8
97.3,21.4
98.2,21.9
99.3,22.4
100.3,22.8
101.6,23.2
102.6,23.7
103.6,24.3
104.6,24.8
105.6,25.3
106.6,25.9
107.6,26.4
108.5,27.0
109.5,27.5
110.5,28.1
111.5,28.7
112.5,29.2
113.5,29.7
114.5,30.3
115.5,30.9
116.5,31.5
117.5,32.0
118.5,32.6
119.5,33.2
120.5,33.7
121.5,34.3
122.5,34.9
123.5,35.5
124.5,36.0
125.5,36.6
126.4,37.2
127.4,37.8
128.4,38.4
129.4,39.0
130.4,39.5
131.4,40.1
132.4,40.7
133.4,41.2
134.4,41.8
135.4,42.4
136.4,43.0
137.4,43.6
138.4,44.1
139.4,44.7
140.4,45.3
141.4,45.9
142.4,46.5
143.3,47.1
144.3,47.6
145.3,48.2
146.3,48.7
147.3,49.4
148.3,50.0
149.3,50.6
150.3,51.2
151.3,51.8
152.3,52.4
153.3,52.8
154.3,53.4
155.3,54.1
156.3,54.7
157.3,55.1
158.2,55.8
159.2,56.0
160.2,56.9
161.3,57.4
162.2,58.0
163.2,58.7
164.2,59.1
165.2,59.8
166.2,60.3
167.2,60.9
168.2,61.3
169.2,62.0
170.2,62.5
171.2,63.0
172.2,63.7
173.2,64.3
174.2,64.8
175.2,65.4
176.2,65.9
177.2,66.4
178.2,67.0
179.1,67.4
180.1,68.2
181.1,68.7
182.1,69.1
183.1,69.7
184.1,70.2
185.1,70.9
186.1,71.4
187.1,71.9
188.1,72.4
189.1,72.7
190.1,73.5
191.1,73.9
192.0,74.5
193.0,74.9
194.0,75.4
195.0,76.0
196.0,76.3
197.0,77.2
198.0,77.5
199.0,78.0
200.0,78.6
201.0,79.1
202.0,79.8
203.0,80.4
203.9,80.5
204.9,81.2
205.9,81.8
206.9,82.3
207.9,82.4
208.9,83.3
209.9,83.7
210.9,83.9
211.9,84.8
212.9,84.9
213.8,85.7
214.8,86.0
215.8,86.8
216.8,87.1
217.8,87.3
218.8,88.1
219.8,88.6
220.8,89.0
221.8,89.6
222.7,89.7
223.7,90.6
224.7,90.9
225.7,91.5
226.7,91.7
227.7,92.4
228.7,92.5
229.7,93.4
230.6,93.7
231.6,94.2
232.6,94.4
233.6,95.2
234.6,94.8
235.6,95.6
236.6,96.9
237.6,96.4
238.5,96.7
239.5,97.4
240.5,97.8
241.5,97.7
242.5,98.8
243.5,99.2
244.5,99.4
245.4,99.7
246.4,100.8
247.4,100.6
248.4,100.9
249.4,100.4
250.4,101.6
251.3,102.2
252.3,102.8
253.3,101.6
254.3,103.3
255.3,103.8
256.3,104.1
257.2,104.3
258.2,105.5
259.2,106.0
260.2,107.1
261.2,107.5
262.2,106.1
263.1,106.9
264.1,107.1
265.1,107.8
266.1,107.7
267.1,107.7
268.0,108.6
269.0,109.1
270.0,109.6
271.0,109.4
272.0,109.3
272.9,110.1
273.9,110.2
274.9,110.2
275.9,111.2
276.9,111.5
277.8,112.2
278.8,112.5
279.8,112.5
280.8,113.7
281.8,112.8
282.7,113.4
283.7,114.2
284.7,114.5
285.7,114.0
286.7,115.3
287.6,116.2
288.6,116.4
289.6,116.2
290.6,117.4
291.5,117.1
292.5,118.0
293.5,118.3
294.5,118.2
295.4,118.7
296.4,119.8
297.4,120.0
298.4,120.3
299.3,120.3
300.3,120.8
301.3,121.8
302.3,121.8
303.2,121.5
304.2,121.9
305.2,123.9
""" ),
    'klemme2007_s298_mgal2o4.csv' : ( *KLEMME, """\
# Klemme and Ahrens, Phys. Chem. Miner. 34 (2007) 59, Table 3 (p. 70), row
# MgAl2O4, and Table 2 (p. 70), row King (1955): entropy S298 (J per mol of
# MgAl2O4 and K) at 298.15 K, from the integrated Cp/T with a T^3 law below
# the data (less than 0.01% of S298, p. 69), with the uncertainty. The
# value of King 1955 as Table 2 quotes it (his 19.26(10) cal/(K mol)).
""" + KLEMME_SAMPLE + """\
source,S298_J_per_K_mol,err_J_per_K_mol
Klemme and Ahrens 2007,80.9,0.6
King 1955 as quoted,80.6,0.4
""" ),
    'king1955_table1_mgal2o4.csv' : ( *KING, """\
# King, J. Phys. Chem. 59 (1955) 218, Table I (p. 219), MgO.Al2O3 block (the
# calcium aluminates left out): heat capacity Cp (cal per mol of MgAl2O4 and
# K, "cal./deg. mole") at T (K, scale not stated). The last row, printed in
# parentheses, is not a measured point, marked smooth=1.
""" + KING_SAMPLE + """\
T_K,Cp_cal_per_K_mol,smooth
53.55,1.060,0
57.72,1.283,0
62.19,1.591,0
66.84,1.953,0
71.51,2.341,0
76.17,2.759,0
80.80,3.211,0
85.02,3.660,0
94.43,4.736,0
105.62,6.181,0
114.95,7.384,0
124.87,8.737,0
135.89,10.29,0
146.36,11.69,0
156.37,13.11,0
165.90,14.43,0
175.91,15.74,0
185.86,16.98,0
196.21,18.22,0
206.36,19.38,0
216.32,20.51,0
228.03,21.75,0
237.36,22.69,0
245.85,23.47,0
256.37,24.41,0
266.66,25.27,0
276.12,26.03,0
286.54,26.89,0
296.31,27.52,0
298.16,27.71,1
""" ),
    'king1955_table2_mgal2o4.csv' : ( *KING, """\
# King, J. Phys. Chem. 59 (1955) 218, Table II (p. 219), row MgO.Al2O3:
# entropy (cal per mol of MgAl2O4 and K) from 0 to 51 K (extrapolated with
# the function D(397/T) + 2E(527/T) + 2E(667/T) + 2E(1040/T) of p. 218, D
# and E Debye and Einstein functions, which fits the measured points from 51
# to 298.16 K within 1.1%), from 51 to 298.16 K (from the measured points),
# and the sum S(298.16 K) with its uncertainty.
""" + KING_SAMPLE + """\
part,S_cal_per_K_mol,err_cal_per_K_mol
0-51K extrapolated,0.32,
51-298.16K measured,18.94,
S298.16,19.26,0.10
""" ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgAl2O4_sg227_MAS.ncmat' )
    fetch.cod_cif( p, 9005767, note = 'Ishii et al. 1982, used' )
    fetch.cod_cif( p, 5000120, note = 'Yamanaka 1983' )
    fetch.cod_cif( p, 9007115, note = ( 'Carbonin et al. 2002, single '
                                        'crystal X-ray at 298K' ) )
    fetch.cod_cif( p, 9001364, note = ( 'Peterson et al. 1991, neutron '
                                        'powder at 293K' ) )
    fetch.mp_cif( p, 3536, note = 'DFT' )
    fetch.phonondb( p, 3536, '3ea18722-a4c2-4189-a560-cef0d58f4d0f',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 3536, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    fetch.janaf( p, 'Al-089', note = ( 'Cp of crystalline MgAl2O4, per mol '
                                       'of MgAl2O4' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
