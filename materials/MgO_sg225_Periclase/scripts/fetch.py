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
# structures compared and of measured displacements, the phonons of
# phonondb and the force constants of the Materials Project (VDOS
# candidates), the NIST-JANAF table, EXFOR total cross sections and
# tables of publications.

from ncdataprep import fetch

# Tables of publications, transcribed as printed (decimal points printed
# raised are written "."), in CSV files.

sangster1 = """\
# M. J. L. Sangster, G. Peckham and D. H. Saunderson, J. Phys. C 3 (1970)
# 1026, Table 1 (p. 1031): experimental and calculated LO frequencies (THz)
# of MgO at room temperature, measured by inelastic neutron scattering
# (triple-axis spectrometer with the DIDO hot source, 28 cm^3 single
# crystal). q in units of 2 pi/a along (q00), (qq0) and (qqq). Models A to
# G of Tables 2 and 3.
direction,q,experiment_THz,experiment_err_THz,A,B,C,D,E,F,G
(q00),0.40,19.82,0.25,19.8,19.5,19.6,19.5,19.5,19.8,19.6
(q00),0.60,18.07,0.15,17.9,17.4,17.8,17.5,17.5,18.1,17.9
(q00),0.80,16.78,0.20,16.1,15.7,16.2,16.1,16.2,16.8,16.6
(q00),1.00,16.61,0.20,15.4,15.2,15.7,15.9,16.0,16.5,16.4
(qq0),1.0,13.29,0.20,12.8,12.8,14.2,13.4,13.4,13.5,13.5
(qq0),0.97,13.42,0.07,12.8,12.8,14.2,13.4,13.4,13.5,13.6
(qq0),0.90,13.56,0.20,12.8,13.1,14.1,13.7,13.7,13.7,13.8
(qq0),0.80,14.30,0.20,13.2,13.7,13.9,14.2,14.3,14.4,14.4
(qq0),0.70,15.18,0.10,13.9,14.3,14.5,14.9,14.9,15.2,15.2
(qq0),0.60,16.16,0.15,16.7,16.2,16.3,16.2,16.2,16.5,16.4
(qq0),0.40,19.05,0.15,19.8,19.4,19.4,19.2,19.2,19.4,19.3
(qq0),0.20,20.87,0.10,21.2,21.1,21.1,21.0,21.0,21.1,21.0
(qq0),0.10,21.00,0.20,21.5,21.5,21.4,21.4,21.4,21.5,21.4
(qqq),0.05,22.12,0.20,21.5,21.5,21.5,21.5,21.5,21.5,21.5
(qqq),0.10,21.73,0.25,21.5,21.5,21.5,21.4,21.4,21.5,21.4
(qqq),0.20,20.72,0.20,21.3,21.2,21.1,21.1,21.1,21.1,21.0
(qqq),0.30,19.87,0.20,21.0,20.6,20.5,20.4,20.4,20.4,20.3
(qqq),0.40,18.40,0.15,20.5,19.8,19.6,19.3,19.3,19.2,19.0
"""

sangster3 = """\
# M. J. L. Sangster, G. Peckham and D. H. Saunderson, J. Phys. C 3 (1970)
# 1026, Tables 2 and 3 (p. 1032): parameters of the shell models of MgO.
# A, B (nearest neighbours), A1, B1, D1 (A', B', D': O-O second
# neighbours) in e^2/2V, K2 (core-shell spring of O) and G2 (breathing of
# O) in e^2/V (footnote: "in I the units of k are incorrectly specified as
# e^2/2V"), Z and Y2 (shell charge of O) in e, residual error in 1e-2. G2
# printed as infinity (no breathing) is written inf. N: parameters fitted
# to the neutron results (Table 2), the others to the elastic constants,
# the dielectric constants and the infrared frequency. Mg is rigid.
# Assumptions of the models (Table 2): A: Z = 2, D' = B', G2 infinite. B:
# D' = B', G2 infinite. C: D' = B' = 0, B = -(2/3) alpha_M Z^2 (central
# forces). D: D' = B'. E: D' = B', B + 2B' = -(2/3) alpha_M Z^2 (central
# forces). F: G2 infinite, not fitted to the macroscopic constants. G:
# none, not fitted to the macroscopic constants.
model,A,B,A1,B1,D1,K2,G2,Z,Y2,residual,N
A,32.43,-4.26,-2.490,0.370,0.370,60.00,inf,2.0,-2.81,0.603,0
B,29.13,-3.51,-1.353,0.256,0.256,75.97,inf,1.885,-3.04,0.477,1
C,33.58,-4.72,-0.722,0.0,0.0,58.89,345.2,2.013,-2.80,0.427,0
D,30.74,-4.08,0.061,-0.055,-0.055,70.69,367.8,1.918,-2.96,0.200,2
E,30.81,-4.11,0.228,-0.089,-0.089,70.69,339.8,1.918,-2.96,0.201,1
F,24.85,-2.67,0.913,0.017,0.093,88.70,inf,1.713,-2.72,0.130,8
G,25.93,-2.91,0.870,-0.036,0.060,85.04,639.6,1.749,-2.81,0.110,9
"""

sangster4 = """\
# M. J. L. Sangster, G. Peckham and D. H. Saunderson, J. Phys. C 3 (1970)
# 1026, Table 4 (p. 1034): macroscopic parameters of MgO, elastic
# constants in 1e12 dyn/cm^2 (100 GPa), static and high frequency
# dielectric constants.
source,C11,C12,C44,eps0,eps_inf
Experiment,2.8917,0.8796,1.5461,9.86,2.9565
Model F,3.1619,1.0752,1.5790,7.3108,2.2082
Model G,2.9341,0.8566,1.5797,7.7690,2.3770
"""

zuo = """\
# J. M. Zuo, M. O'Keeffe, P. Rez and J. C. H. Spence, Phys. Rev. Lett. 78
# (1997) 4777: Debye-Waller factors B (Aa^2) of Mg and O in MgO at room
# temperature, from convergent beam electron diffraction (low orders) with
# the X-ray structure factors of Lawrence (1973) from (511) up. Text p.
# 4777, and Table II (p. 4779) for the experimental structure factors
# (Expt.) and the multipole model fitted to them (m = 9, n = 6). Text p.
# 4779: "The averaged Debye-Waller factor is 0.319 A^2, slightly larger
# than 0.308(3) obtained from thermodynamic measurement". Uncertainties of
# the last digits in brackets.
where,B_Mg_AA2,B_O_AA2,note
text p. 4777,0.305(2),0.340(3),Bav = 0.319
Table II Expt.,0.306,0.340,
"Table II m = 9, n = 6",0.306,0.339,
"""

tsirelson = """\
# V. G. Tsirelson, A. S. Avilov, Yu. A. Abramov, E. L. Belokoneva, R.
# Kitaneh and D. Feil, Acta Cryst. B54 (1998) 8: displacements U (Aa^2) of
# Mg and O in MgO from X-ray diffraction (Mo Ka, single crystal, 293 K)
# and electron diffraction. Table 1 (p. 9, spherical ions, high orders,
# sin(theta)/lambda > 0.7 1/Aa), text p. 9 (all reflections), Table 2 (p.
# 10, kappa model), text p. 11 (electron diffraction, high orders) and
# text p. 13 (values of others quoted). Uncertainties of the last digits
# in brackets.
where,U_Mg_AA2,U_O_AA2,note
Table 1,0.0040(7),0.0043(8),X-ray high orders
text p. 9,0.0034(2),0.0037(2),X-ray all reflections (R = 0.01)
Table 2 Experiment,0.0040(1),0.0042(1),X-ray kappa model
text p. 11,0.0042(2),0.0044(2),electron diffraction high orders (R = 0.047)
text p. 13,0.0038,0.0042,quoted: shell model of Gupta and Haridasan (1973)
text p. 13,0.0038(1),0.0043(1),quoted: X-ray of Lawrence (1973a)
text p. 13,0.0039(1),0.0046(1),quoted: X-ray of Sasaki et al. (1979)
"""

sasaki = """\
# S. Sasaki, K. Fujino and Y. Takeuchi, Proc. Japan Acad. B 55 (1979) 43:
# X-ray diffraction (Mo Ka) on a sphere of synthetic MgO at 23.5(5) C,
# a = 4.217(1) Aa (p. 43), isotropic B (Aa^2) refined with scale and
# extinction (p. 44), no correction for thermal diffuse scattering.
# Uncertainties of the last digits in brackets.
where,B_Mg_AA2,B_O_AA2
p. 44,0.312(7),0.362(8)
"""

barron_app = """\
# T. H. K. Barron, W. T. Berg and J. A. Morrison, Proc. R. Soc. A 250
# (1959) 70, Appendix (p. 83): measured heat capacities of a single crystal
# of MgO (adiabatic calorimetry), in printed order (no series marked). T in
# K, Cp in cal/(K mol MgO), thermochemical calorie of 4.184 J (p. 73).
T,Cp
9.759,0.001042
9.799,0.001055
9.844,0.001072
10.849,0.001396
10.878,0.001441
10.914,0.001446
11.892,0.001861
11.911,0.001875
12.138,0.002002
12.898,0.002245
12.906,0.002381
13.450,0.002666
13.905,0.003000
14.686,0.003532
14.898,0.003707
15.471,0.004200
15.696,0.004731
15.896,0.004540
16.019,0.004530
16.873,0.005402
16.909,0.005412
17.921,0.006453
18.101,0.006650
18.123,0.006729
18.851,0.007500
18.932,0.007606
19.194,0.008076
19.937,0.008910
20.263,0.009491
20.548,0.009770
21.500,0.01142
23.104,0.01416
24.216,0.01647
25.867,0.02034
27.247,0.02400
28.823,0.02879
30.419,0.03431
32.262,0.04167
33.692,0.04842
36.005,0.06131
37.264,0.06924
39.501,0.08476
40.904,0.09581
42.940,0.1143
44.504,0.1303
46.547,0.1536
48.208,0.1745
50.287,0.2037
51.740,0.2263
54.183,0.2672
55.670,0.2948
57.902,0.3398
59.175,0.3671
61.092,0.4108
62.701,0.4502
64.358,0.4933
66.494,0.5516
67.915,0.5918
70.232,0.6605
71.463,0.6989
73.910,0.7794
74.978,0.8162
77.430,0.9024
79.223,0.9686
80.845,1.033
82.406,1.095
85.494,1.221
88.488,1.348
91.417,1.474
92.052,1.501
95.624,1.662
99.306,1.831
102.902,2.003
106.484,2.178
110.069,2.353
113.639,2.521
117.191,2.706
120.730,2.885
124.263,3.062
127.625,3.230
129.700,3.327
133.280,3.515
136.904,3.692
140.559,3.873
144.252,4.050
147.803,4.220
148.840,4.269
152.216,4.428
155.549,4.582
158.847,4.730
162.244,4.885
165.739,5.035
169.320,5.192
172.989,5.341
175.409,5.446
178.719,5.580
182.142,5.725
185.672,5.850
189.309,5.991
192.864,6.124
196.348,6.248
199.765,6.367
201.580,6.433
204.901,6.544
208.165,6.656
211.376,6.760
214.540,6.863
217.813,6.958
221.192,7.068
224.522,7.167
226.412,7.221
229.672,7.318
232.890,7.408
236.068,7.494
239.351,7.582
242.736,7.672
246.081,7.759
249.388,7.812
250.498,7.868
253.750,7.948
256.967,8.037
260.152,8.100
263.308,8.177
266.436,8.242
269.793,8.316
"""

barron_t2 = """\
# T. H. K. Barron, W. T. Berg and J. A. Morrison, Proc. R. Soc. A 250
# (1959) 70, Table 2 (p. 73): Cp and Cp-Cv at rounded temperatures, in
# cal/(K mol MgO). Values in brackets as printed (2.5 and 5K, extrapolated
# below the measurements). Cp-Cv is not printed below 75K.
T,Cp,CpCv
2.5,(0.0000171),
5,(0.000137),
10,0.001106,
15,0.003776,
20,0.009120,
30,0.03287,
40,0.08876,
50,0.1994,
75,0.8169,0.0008
100,1.866,0.002
125,3.097,0.006
150,4.324,0.014
175,5.429,0.025
200,6.370,0.042
225,7.180,0.057
250,7.856,0.069
270,8.322,0.077
"""

barker = """\
# J. G. Barker, D. F. R. Mildner, J. A. Rodriguez and P. Thiyagarajan, J.
# Appl. Cryst. 41 (2008) 1003, Table 3 (p. 1007): parameters of the Freund
# model of the total cross section of single crystal filters, eq. (7):
# Sigma = A lambda + Sigma_fa [1 - exp(-B/lambda^2 - D/lambda^4)], in 1/m
# for lambda in nm (A in 1/(m nm), Sigma_fa in 1/m, B in 1e-3 nm^2, D in
# 1e-5 nm^4). Those of MgO at 77K are taken from P. Thiyagarajan, R.
# K. Crawford and D. F. R. Mildner, J. Appl. Cryst. 31 (1998) 841
# (transmission of a single crystal, pulsed source), not held, so the
# wavelengths of the measurement are not known. Table 2 (p. 1005): N, the
# number of MgO per b m, and A_abs (1/(m nm)), the part of A from
# absorption.
material,T_K,A,Sigma_fa,B,D,N,A_abs
MgO,77,2.62(24),38.4(2),1.3(1),0,5.357(2),1.88(9)
"""

butt = """\
# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171, Table
# 1 (p. 172), row MgO: recommended temperature factors B (Aa^2) at room
# temperature (293 K) of the cation (Mg), the anion (O), their mass weighted
# mean, and the Debye temperature (K) from it, with esd in the last digits.
# Combined from all diffraction data of the sources (with and without
# correction for thermal diffuse scattering, p. 171), as means weighted by
# 1/sigma^2 (p. 174): [9] Baldwin and Tompson 1964, [13] Beg 1976, [25]
# Burley 1965, [32] Chopelas and Nicol 1982, [70] Lawrence 1973, [100]
# Raccah and Arnott 1967, [104] Sabine, Von Dreele and Jorgensen 1988, [106]
# Sanger 1969, [107] Sangster, Peckham and Saunderson 1970, [129]
# Vidal-Valat, Vidal and Kurki-Suonio 1978.
quantity,value,esd
B+ (Mg),0.37,0.01
B- (O),0.33,0.01
B mean,0.35,0.01
Theta_K,697,10
"""

gmelin_cp = """\
# E. Gmelin, Z. Naturforsch. A 24 (1969) 1794, heat capacity table (p.
# 1799; the text calls it Table 4, the captions of Tables 4 and 5 are
# interchanged on the page): smoothed heat capacity Cp of MgO in mJ/(mol K),
# adiabatic calorimetry on a sintered powder (1.3038 mol, impurities below
# 1000 ppm, Table 3), total uncertainty of the smoothed curve below 0.8%
# (Table 2). Flags: blank, no value printed at 5 K. duplicate, the row of 6
# K printed a second time (0.9953 then 0.9952). misprint, 1820 at 150 K
# between 16300 at 140 K and 20510 at 160 K (18200 meant). irregular, steps
# that break the smooth curve (180 K: 1360, 2020, 1340 from 170 to 190 K.
# 210 K: 330 then 2320 from 200 to 220 K). All four left out.
T_K,Cp_mJ_per_K_mol,flag
4,0.2936,
5,,blank
6,0.9953,
6,0.9952,duplicate
7,1.592,
8,2.415,
9,3.421,
10,4.750,
15,15.95,
20,38.22,
25,76.65,
30,137.2,
40,368.4,
50,829.2,
60,1612,
70,2809,
80,4398,
90,6327,
100,8281,
110,10200,
120,12300,
130,14290,
140,16300,
150,1820,misprint
160,20510,
170,21870,
180,23890,irregular
190,25230,
200,26750,
210,27080,irregular
220,29400,
230,30650,
240,31750,
250,32810,
260,33880,
270,34760,
280,35660,
290,36550,
300,37390,
310,38100,
320,38770,
"""

gmelin_text = """\
# E. Gmelin, Z. Naturforsch. A 24 (1969) 1794: Debye temperature of MgO at
# 0 K from the T^3 law fitted from 1.2 to 4.2 K (p. 1797), and the entropy
# of MgO at 273.15 K (entropy table, p. 1798, printed with the caption of
# Table 4; the abstract gives 27.19), J/(mol K).
quantity,value,error,unit
Theta0,945,1,K
S_273.15K,27.2,0.1,J/(K mol)
"""

yoneda4 = """\
# A. Yoneda, J. Phys. Earth 38 (1990) 19, Table 4 (p. 31): adiabatic elastic
# constants of MgO at 1 bar (C0, GPa), first (C') and second (C'', 1/GPa)
# pressure derivatives (two fits, #1 and #2) and the parameters xi_c and
# eta_c, with earlier ultrasonic results as quoted (Jackson and Niesler
# 1982, whose C'' are twice those of their paper according to a personal
# communication, Spetzler 1970, Chang and Barsch 1969, Anderson and
# Andreatch 1966). Ks = (C11 + 2 C12)/3, Cs = (C11 - C12)/2. Uncertainties
# printed with +- in the _sd columns. unsure: 0 read without doubt.
# Sample (p. 22): single crystal of MgO (Tateho Chemical), stoichiometric by
# electron microprobe, a = 421.17 pm and density 3584 kg/m3 from powder
# X-ray diffraction. Ultrasonic pulse echo travel times to 7.78 GPa at room
# temperature (temperature not stated).
source,fit_set,quantity,Ks,Ks_sd,Cs,Cs_sd,C44,C44_sd,C11,C11_sd,C12,C12_sd,KT,KT_sd,unsure
Present work,,C0 (GPa),162.7,0.2,101.3,0.13,155.8,0.15,297.8,,95.1,,160.4,,0
Present work,#1,C',4.13,0.30,3.48,0.18,1.31,0.17,8.76,,1.81,,4.21,,0
Present work,#1,C'',0.001,0.10,-0.02,0.07,-0.09,0.05,-0.03,,0.02,,0.008,,0
Present work,#1,xi_c,0.072,0.29,1.50,0.28,-2.7,0.17,0.72,,-0.94,,0.21,,0
Present work,#1,eta_c,4.7,17,-4.8,17,-2.6,9,0.4,,11.5,,5.4,,0
Present work,#2,C',4.24,0.07,3.38,0.03,1.29,0.04,8.75,,1.99,,4.32,,0
Present work,#2,C'',-0.029,,-0.006,,-0.075,,-0.038,,-0.026,,-0.022,,0
Present work,#2,xi_c,0.18,0.07,1.35,0.05,-2.68,0.04,0.71,,-0.65,,0.32,,0
Jackson and Niesler (1982),,C0,162.5,,100.8,,155.8,,296.8,,95.3,,,,0
Jackson and Niesler (1982),,C',4.13,,3.78,,1.11,,9.17,,1.61,,,,0
Jackson and Niesler (1982),,C''*,-0.058,,-0.045,,-0.032,,-0.118,,-0.028,,,,0
Spetzler (1970),,C0,162.8,,100.9,,156.2,,297.4,,95.6,,,,0
Spetzler (1970),,C',3.85,,3.64,,1.09,,8.70,,1.42,,,,0
Chang and Barsch (1969),,C0,162.3,,100.8,,155.8,,296.6,,95.1,,,,0
Chang and Barsch (1969),,C',4.27,,3.67,,1.12,,9.16,,1.82,,,,0
Anderson and Andreatch (1966),,C0,162.3,,100.8,,156.0,,296.7,,95.1,,,,0
Anderson and Andreatch (1966),,C',4.49,,3.75,,1.16,,9.48,,1.99,,,,0
"""

def tables( p ):
    gmelin = ( 'E. Gmelin, Z. Naturforsch. A 24 (1969) 1794',
               '10.1515/zna-1969-1120' )
    sangster = ( 'M. J. L. Sangster, G. Peckham and D. H. Saunderson, J. '
                 'Phys. C 3 (1970) 1026', '10.1088/0022-3719/3/5/017' )
    barron = ( 'T. H. K. Barron, W. T. Berg and J. A. Morrison, Proc. R. '
               'Soc. A 250 (1959) 70', '10.1098/rspa.1959.0051' )
    for fn, text, ( origin, doi ) in (
            ( 'sangster1970_table1.csv', sangster1, sangster ),
            ( 'sangster1970_table3.csv', sangster3, sangster ),
            ( 'sangster1970_table4.csv', sangster4, sangster ),
            ( 'zuo1997.csv', zuo, ( 'J. M. Zuo, M. O\'Keeffe, P. Rez and '
                                    'J. C. H. Spence, Phys. Rev. Lett. 78 '
                                    '(1997) 4777',
                                    '10.1103/PhysRevLett.78.4777' ) ),
            ( 'tsirelson1998.csv', tsirelson,
              ( 'V. G. Tsirelson, A. S. Avilov, Yu. A. Abramov, E. L. '
                'Belokoneva, R. Kitaneh and D. Feil, Acta Cryst. B54 (1998) '
                '8', '10.1107/S0108768197008963' ) ),
            ( 'barron1959_appendix.csv', barron_app, barron ),
            ( 'barron1959_table2.csv', barron_t2, barron ),
            ( 'sasaki1979.csv', sasaki, ( 'S. Sasaki, K. Fujino and Y. '
                                          'Takeuchi, Proc. Japan Acad. B 55 '
                                          '(1979) 43', '10.2183/pjab.55.43' ) ),
            ( 'barker2008_table3.csv', barker,
              ( 'J. G. Barker, D. F. R. Mildner, J. A. Rodriguez and P. '
                'Thiyagarajan, J. Appl. Cryst. 41 (2008) 1003',
                '10.1107/S0021889808032858' ) ),
            ( 'gmelin1969_cp.csv', gmelin_cp, gmelin ),
            ( 'gmelin1969_text.csv', gmelin_text, gmelin ),
            ( 'yoneda1990_table4.csv', yoneda4,
              ( 'A. Yoneda, J. Phys. Earth 38 (1990) 19',
                '10.4294/jpe1952.38.19' ) ),
            ( 'butt1993_table1_mgo.csv', butt,
              ( 'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49'
                ' (1993) 171', '10.1107/S0108767392006974' ) )
            ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the tables and text'
               ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgO_sg225_Periclase.ncmat' )
    fetch.cod_cif( p, 9000490, note = ( 'Hazen 1976, 24C, cited by the '
                                        'data file (AMCSD 0000501)' ) )
    fetch.cod_cif( p, 9000500, note = 'Hazen 1976, 77K' )
    fetch.cod_cif( p, 9000501, note = 'Hazen 1976, 23C, another mount' )
    fetch.cod_cif( p, 9000493, note = ( 'Hazen 1976, 300C, listed as '
                                        'compatible by the data file' ) )
    fetch.cod_cif( p, 1011117, note = 'Wyckoff 1925' )
    fetch.cod_cif( p, 1000053, note = 'Sasaki et al. 1979' )
    fetch.cod_cif( p, 9005513, note = 'Boiocchi et al. 2001' )
    fetch.cod_cif( p, 9007058, note = 'Merli et al. 2002' )
    fetch.cod_cif( p, 9006456, note = 'Dubrovinsky and Saxena 1997, 298K' )
    fetch.mp_cif( p, 1265, note = 'DFT' )
    fetch.phonondb( p, 1265, 'ff262e33-6acb-4d33-b084-7764a54eca35' )
    fetch.mp_force_constants( p, 1265 )
    fetch.mp_born( p, 1265 )
    fetch.janaf( p, 'Mg-008', note = 'Cp and S of crystalline MgO, per mol '
                 'of MgO' )
    fetch.exfor( p, [ '13761005', '13761004' ],
                 note = 'Harvey et al. 1977, single crystals of MgO' )
    fetch.exfor( p, [ '11026035' ], note = 'Rayburn and Wollan 1965' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
