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
# structure (COD 9009004, the only BaF2 entry of COD, and mp-1029), the
# phonons of phonondb and of the Materials Project (VDOS candidates), the
# NIST-JANAF table, and the tables of publications used (transcribed). EXFOR
# has no total cross sections of BaF2 (see README.md). The Materials Project
# files need an API key: without one, earlier copies and their provenance
# are kept.

import os

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

butt = """\
# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
# Table 1 (p. 172): recommended temperature factors of cubic compounds at
# room temperature (293 K), row BaF2: B of the cation (B+), of the anion
# (B-), their mass weighted mean and the Debye temperature, weighted means
# of the values of Cooper, Rouse and Willis (1968), Beg et al. (1974) and
# Srinivasan and Girirajan (1982), with esd in the last digits.
quantity,value,esd
B+ (Ba),0.64,0.01
B- (F),0.99,0.01
B mean,0.72,0.01
Theta_K,287,2
"""

hurrell = """\
# J. P. Hurrell and V. J. Minkiewicz, Solid State Commun. 8 (1970) 463,
# Table 1 (p. 464): phonon energies (meV) of BaF2 at room temperature from
# inelastic neutron scattering along [0,0,zeta], [zeta,zeta,0] and
# [zeta,zeta,zeta] (zeta in units of 2 pi/a), with their uncertainties and
# the branch labels of the column headers (Greek letters spelled out, the
# optic labels printed with a glyph like a zero: (02), (01), (0)). One row
# per value. Delta5(A) at 0.4 is printed with one decimal (6.0). The text
# layer of the PDF gives 0.32 for Lambda1(A) at 0.125, the page 6.32.
block,zeta,branch_label,value,err
"[0,0,zeta]",0.0,Delta5(02),23.07,0.11
"[0,0,zeta]",0.0,Delta5(01),30.10,0.05
"[0,0,zeta]",0.0,Delta1(0),43.94,0.70
"[0,0,zeta]",0.2,Delta5(A),3.23,0.02
"[0,0,zeta]",0.2,Delta1(A),5.72,0.04
"[0,0,zeta]",0.2,Delta5(01),30.24,0.19
"[0,0,zeta]",0.2,Delta2',29.19,0.18
"[0,0,zeta]",0.2,Delta1(0),42.88,0.89
"[0,0,zeta]",0.4,Delta5(A),6.0,0.01
"[0,0,zeta]",0.4,Delta1(A),11.00,0.03
"[0,0,zeta]",0.4,Delta5(02),22.53,0.09
"[0,0,zeta]",0.4,Delta5(01),30.07,0.20
"[0,0,zeta]",0.4,Delta2',26.92,0.14
"[0,0,zeta]",0.5,Delta1(0),41.35,0.67
"[0,0,zeta]",0.6,Delta5(A),8.79,0.01
"[0,0,zeta]",0.6,Delta1(A),15.22,0.04
"[0,0,zeta]",0.6,Delta5(02),22.28,0.07
"[0,0,zeta]",0.6,Delta5(01),29.44,0.21
"[0,0,zeta]",0.6,Delta2',23.43,0.18
"[0,0,zeta]",0.6,Delta1(0),41.84,1.22
"[0,0,zeta]",0.8,Delta5(A),10.86,0.06
"[0,0,zeta]",0.8,Delta1(A),18.21,0.10
"[0,0,zeta]",0.8,Delta5(02),21.86,0.06
"[0,0,zeta]",0.8,Delta2',20.01,0.11
"[0,0,zeta]",0.9,Delta2',19.00,0.11
"[0,0,zeta]",1.0,Delta5(A),11.67,0.12
"[0,0,zeta]",1.0,Delta1(A),19.32,0.28
"[0,0,zeta]",1.0,Delta5(02),21.50,0.08
"[0,0,zeta]",1.0,Delta5(01),29.32,0.16
"[0,0,zeta]",1.0,Delta2',18.64,0.09
"[0,0,zeta]",1.0,Delta1(0),38.56,0.76
"[zeta,zeta,0]",0.25,Sigma3(A),5.67,0.01
"[zeta,zeta,0]",0.25,Sigma1(A),9.71,0.04
"[zeta,zeta,0]",0.25,Sigma3(02),23.32,0.22
"[zeta,zeta,0]",0.25,Sigma1(02),30.59,0.21
"[zeta,zeta,0]",0.25,Sigma3(01),29.14,0.21
"[zeta,zeta,0]",0.25,Sigma1(01),41.71,0.67
"[zeta,zeta,0]",0.50,Sigma3(A),11.52,0.03
"[zeta,zeta,0]",0.50,Sigma1(A),15.84,0.07
"[zeta,zeta,0]",0.50,Sigma3(02),22.36,0.20
"[zeta,zeta,0]",0.50,Sigma1(02),30.83,0.30
"[zeta,zeta,0]",0.50,Sigma3(01),25.03,0.17
"[zeta,zeta,0]",0.50,Sigma1(01),32.55,1.07
"[zeta,zeta,0]",0.75,Sigma3(A),16.93,0.13
"[zeta,zeta,0]",0.75,Sigma1(A),14.95,0.25
"[zeta,zeta,0]",0.75,Sigma3(02),20.60,0.25
"[zeta,zeta,0]",0.75,Sigma1(02),30.04,0.46
"[zeta,zeta,0]",0.75,Sigma3(01),22.25,0.21
"[zeta,zeta,zeta]",0.125,Lambda3(A),3.38,0.03
"[zeta,zeta,zeta]",0.125,Lambda1(A),6.32,0.03
"[zeta,zeta,zeta]",0.125,Lambda3(02),23.30,0.14
"[zeta,zeta,zeta]",0.125,Lambda3(01),29.88,0.10
"[zeta,zeta,zeta]",0.125,Lambda1(02),29.42,0.14
"[zeta,zeta,zeta]",0.250,Lambda3(A),6.06,0.01
"[zeta,zeta,zeta]",0.250,Lambda1(A),11.89,0.04
"[zeta,zeta,zeta]",0.250,Lambda3(02),23.83,0.18
"[zeta,zeta,zeta]",0.250,Lambda3(01),28.95,0.18
"[zeta,zeta,zeta]",0.250,Lambda1(02),28.41,0.10
"[zeta,zeta,zeta]",0.250,Lambda1(01),41.98,1.44
"[zeta,zeta,zeta]",0.375,Lambda3(A),7.84,0.02
"[zeta,zeta,zeta]",0.375,Lambda1(A),16.69,0.18
"[zeta,zeta,zeta]",0.375,Lambda3(02),24.57,0.20
"[zeta,zeta,zeta]",0.375,Lambda3(01),27.86,0.13
"[zeta,zeta,zeta]",0.375,Lambda1(02),27.93,0.10
"[zeta,zeta,zeta]",0.500,Lambda3(A),8.47,0.04
"[zeta,zeta,zeta]",0.500,Lambda1(A),18.42,0.21
"[zeta,zeta,zeta]",0.500,Lambda3(02),25.25,0.50
"[zeta,zeta,zeta]",0.500,Lambda3(01),27.50,0.50
"[zeta,zeta,zeta]",0.500,Lambda1(02),28.32,0.21
"""

hurrell2 = """\
# J. P. Hurrell and V. J. Minkiewicz, Solid State Commun. 8 (1970) 463,
# Table 2 (p. 464): shell model parameters from a least squares fit to the
# neutron data, notation of Dolling, Cowley and Woods, Can. J. Phys. 43
# (1965) 1397, with their uncertainties.
group,symbol,value,err,unit
short-range barium-fluorine,A1,33.28,0.70,e^2/2v
short-range barium-fluorine,B1,-4.04,0.28,e^2/2v
short-range Fluorine 1-fluorine 2,A2,0.74,0.28,e^2/2v
short-range Fluorine 1-fluorine 2,B2,-0.02,0.02,e^2/2v
short-range barium-barium,A3,-0.10,0.12,e^2/2v
short-range barium-barium,B3,0.28,0.20,e^2/2v
electrical polarizability barium,alpha1,0.026,0.004,v
electrical polarizability fluorine,alpha2,0.016,0.002,v
displacement polarizability barium,d1,0.05,0.02,e
displacement polarizability fluorine,d2,0.14,0.03,e
Ionic charge,Z,1.89,0.04,e
"""

hurrell3 = """\
# J. P. Hurrell and V. J. Minkiewicz, Solid State Commun. 8 (1970) 463,
# Table 3 (p. 466): elastic and dielectric constants and zone centre
# frequencies of BaF2: previous measurements (reference numbers: 3 Kaiser
# et al., Phys. Rev. 127 (1962) 1950, 4 Gerlich, Phys. Rev. 135 (1964)
# A1331, 5 Warrier and Krishnan, Naturwiss. 51 (1964) 8), present results
# (neutron) and the shell model. Empty cells are empty in print.
quantity,unit,previous,previous_ref,present,present_err,theory
C11,10^11 dyne/cm^2,8.91,4,,,9.4
C12,10^11 dyne/cm^2,4.00,4,,,3.9
C44,10^11 dyne/cm^2,2.54,4,,,2.6
eps_inf,,2.16,3,,,1.96
eps_0/eps_inf,,3.33,3,3.6,0.1,2.96
nu_TO,cm^-1,184,3,186,1,188
nu_LO,cm^-1,326,3,353,6,323
nu_R,cm^-1,244,5,243,0.5,242
"""

srinivasan = """\
# R. Srinivasan and K. S. Girirajan, Pramana 19 (1982) 203, Table 1
# (p. 210): B factors (Aa^2) of Ba++ and F- in BaF2 against T (K),
# experimental without and with correction for thermal diffuse scattering
# (TDS) and theoretical (harmonic, quasi-harmonic). Rows 1 to 8: X-ray
# powder diffraction of the publication. Rows 9 to 15: single crystal
# neutron diffraction of Cooper et al. (1968), footnote a, printed on the
# B(Ba++) values only (the F values attributed from the text). The last
# column is not printed, it follows from the footnote. _5? marks a small
# subscript digit after the second decimal, probably 5. Row 13 harmonic
# B(Ba++) 1.09 has a damaged last digit. Column names: B without and
# with TDS, harmonic and quasi-harmonic, and the source of the row.
No,T_K,Ba_noTDS,Ba_TDS,F_noTDS,F_TDS,Ba_har,Ba_qhar,F_har,F_qhar,source
1,78.2,0.16,0.17,0.43,0.44,0.17,0.17,0.40,0.40,present x-ray powder
2,101.0,0.20,0.21,0.46,0.47,0.21,0.21,0.44,0.44,present x-ray powder
3,125.8,0.22,0.23_5?,0.47,0.48,0.25,0.25,0.49,0.49,present x-ray powder
4,166.1,0.28_5?,0.30,0.59,0.60,0.32,0.32,0.58,0.59,present x-ray powder
5,200.2,0.36_5?,0.38,0.68,0.69,0.38,0.38,0.67,0.68,present x-ray powder
6,230.8,0.45,0.47,0.79,0.80,0.43,0.44,0.75,0.76,present x-ray powder
7,258.7,0.51_5?,0.54,0.89,0.89,0.48,0.49,0.83,0.84,present x-ray powder
8,298.0,0.57,0.60,0.93,0.94,0.55,0.56,0.93,0.96,present x-ray powder
9,293.0,,0.68^a,,1.05,0.55,0.55,0.94,0.94,Cooper et al. (1968) neutron
10,361.0,,0.79^a,,1.24,0.67,0.68,1.11,1.17,Cooper et al. (1968) neutron
11,432.0,,0.98^a,,1.54,0.80,0.82,1.33,1.39,Cooper et al. (1968) neutron
12,512.0,,1.24^a,,1.92,0.94,0.98,1.54,1.69,Cooper et al. (1968) neutron
13,590.0,,1.44^a,,2.26,1.09,1.15,1.77,2.00,Cooper et al. (1968) neutron
14,671.0,,1.72^a,,2.68,1.23,1.34,2.00,2.38,Cooper et al. (1968) neutron
15,879.0,,2.26^a,,3.68,1.62,1.98,2.61,3.77,Cooper et al. (1968) neutron
"""

koester = """\
# L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 322 (1985) 105,
# Table 4 (p. 110), rows 1 to 3 (BaF2): cross sections (barn) per Ba atom
# at 1.26, 5.19, 18.8 and 132 eV with their uncertainties (u, in units of
# the last digit). Row 1: total per Ba atom, calculated with
# sigma(F2) = 7.28(2) b assumed constant (footnote a). Row 2: scattering of
# the free atom. Row 3: scattering per bound atom (the b of sigma_s^b is
# the symbol of p. 109, not footnote b), with absorption and
# neutron-electron scattering removed.
No,sample,label,E1.26,u1.26,E5.19,u5.19,E18.8,u18.8,E132,u132
1,BaF2,"sigma_t/atom^a",3.48,6,3.47,6,3.49,6,3.46,5
2,BaF2,"sigma_s (free)",3.32,7,3.39,7,3.44,6,3.44,5
3,BaF2,"sigma_s^b",3.29,7,3.35,7,3.40,6,3.40,5
"""

collocott = """\
# S. J. Collocott and J. G. Collins, J. Phys. C: Solid State Phys. 16
# (1983) 6179, Table 1 (p. 6181), BaF2 column: smoothed heat capacity Cp
# (J/(K mol), per mol of BaF2) at rounded temperatures T (K), from a
# seven-term orthogonal polynomial (Table 2) fitted to the measurements,
# which have an rms deviation of 1.27% from it. Measured from 1.7 to 40 K
# by adiabatic heat pulse calorimetry, overall inaccuracy less than 0.5%
# (p. 6180), on optical quality crystals (Harshaw Chemicals, 70.768 g).
# The measured points are only shown in figures.
T_K,Cp_J_per_K_mol
2,0.00198
3,0.00674
4,0.0161
5,0.0319
6,0.0559
7,0.0903
8,0.138
9,0.200
10,0.281
12,0.510
14,0.849
16,1.32
18,1.92
20,2.63
25,4.56
30,6.18
35,9.07
40,13.5
"""

collocott2 = """\
# S. J. Collocott and J. G. Collins, J. Phys. C: Solid State Phys. 16
# (1983) 6179, Table 2 (p. 6181), BaF2 column: coefficients a_n of the
# interpolating polynomial Cp = sum over n = 1 to 7 of a_n (T/10)^(2n+1),
# Cp in J/(K mol) per mol of BaF2, T in K, for 0 to 40 K.
n,a_n
1,2.465e-1
2,3.266e-2
3,4.761e-3
4,-3.292e-3
5,4.1421e-4
6,-2.03543e-5
7,3.5197e-7
"""

collocott3 = """\
# S. J. Collocott and J. G. Collins, J. Phys. C: Solid State Phys. 16
# (1983) 6179, text of pp. 6180-6181 (and abstract): limiting Debye
# temperatures at 0 K of BaF2 per mol of atoms, from the T^3 term of a
# four-term polynomial fitted to the measurements below theta/25
# (calorimetric, with its uncertainty), and as calculated from the elastic
# stiffness measurements of Gerlich (1964b) (elastic, no uncertainty
# printed).
quantity,theta_K,err_K
calorimetric,286.6,1.0
elastic,283,
"""

dandekar = """\
# D. P. Dandekar, J. Fontanella, C. H. Huoh and J. C. Ho, Phys. Rev. B 26
# (1982) 2264, Table I (p. 2265): calorimetric parameters of pure BaF2
# (Harshaw Chemical Co.) and BaF2 with 0.1 at.% Dy (Optovac), about 30 g
# each, measured from 3 to 25 K by adiabatic heat pulse calorimetry with
# germanium thermometry: Debye temperature at 0 K, and the limiting values
# at 20 and 6 K of the Einstein temperature, the Einstein frequency (cm^-1,
# and in 1e12 cps as printed in brackets) and the fraction n of the modes
# in an Einstein term added to the Debye term. No uncertainties printed.
# The heat capacities are only shown in figures.
parameter,T_K_of_fit,BaF2,BaF2_Dy,unit
Theta_D(0),,286,288,K
Theta_E,20,85.6,79.6,K
Theta_E,6,66.3,48.8,K
nu_E,20,59.4,55.3,cm^-1
nu_E,20,1.78,1.66,1e12 cps
nu_E,6,46.0,34.0,cm^-1
nu_E,6,1.38,1.02,1e12 cps
n,20,0.030,0.029,
n,6,0.008,0.002,
"""

dandekar_text = """\
# D. P. Dandekar, J. Fontanella, C. H. Huoh and J. C. Ho, Phys. Rev. B 26
# (1982) 2264, values of the text: the limiting C/T^3 of pure BaF2 below
# about 5 K (per mol of BaF2) and its Debye temperature at 0 K (with 3
# atoms per formula unit) (p. 2264), the Debye temperature at 0 K that
# Gerlich derived from elastic constants, as quoted (p. 2264), and the heat
# capacity at 13.79 K reported by Pitzer, Smith and Latimer (1938) with the
# Debye temperature it implies, as quoted (p. 2266).
quantity,value,unit,page
C/T^3 below about 5 K,0.249,mJ/(mol K^4),2264
Theta_D(0) from C/T^3,286,K,2264
Theta_D(0) of Gerlich (elastic constants),282,K,2264
C at 13.79 K of Pitzer et al. 1938,0.25,cal/(mol K),2266
Theta_D at 13.79 K from that C,240,K,2266
"""

pitzer_head = """\
# K. S. Pitzer, W. V. Smith and W. M. Latimer, J. Am. Chem. Soc. 60 (1938)
# 1826, {what}.
# Sample (p. 1826): BaF2 made by melting barium nitrate with potassium
# fluoride in platinum and extracting with hot water, crystalline under the
# microscope, Ba 99.7(5)% of theoretical, 242.88 g (1.3849 mol). Molal Cp
# and S in defined calories (4.1833 international joules, p. 1826) per K
# and mol of BaF2 (M = 175.37 g), T in K. No uncertainty of Cp is printed.
"""

pitzer = pitzer_head.format(
    what = 'Table I (p. 1826): measured heat capacity, in the order\n'
    '# printed (two column blocks), leading zeros printed as .29, .42 and'
    ' .90' ) + """\
T_K,Cp_cal_per_K_mol
13.79,0.25
15.25,0.29
17.72,0.42
23.23,0.90
26.20,1.20
27.70,1.37
29.35,1.56
30.00,1.65
32.43,1.96
34.73,2.27
38.08,2.72
41.45,3.18
44.96,3.62
49.20,4.20
54.24,4.90
59.34,5.61
64.36,6.34
64.64,6.38
68.65,6.94
74.76,7.79
79.83,8.36
84.72,8.94
89.48,9.49
94.41,9.99
99.52,10.44
104.78,10.98
110.11,11.47
115.03,11.84
119.76,12.19
124.79,12.56
130.01,12.91
134.94,13.22
139.63,13.49
144.10,13.65
149.75,14.01
155.28,14.21
160.66,14.41
166.14,14.62
173.17,14.92
177.59,15.02
178.32,15.13
183.31,15.27
188.17,15.39
193.05,15.54
198.09,15.65
203.93,15.85
210.14,15.96
216.91,16.14
223.27,16.22
229.73,16.32
237.32,16.49
244.95,16.62
252.69,16.68
259.32,16.76
266.35,16.81
272.87,16.89
273.94,16.91
279.44,16.90
293.08,16.90
300.69,16.98
"""

pitzer4 = pitzer_head.format(
    what = 'Table IV (p. 1827), column BaF2: smoothed heat\n# capacity at'
    ' even temperatures' ) + """\
T_K,Cp_cal_per_K_mol
15,0.28
20,0.60
25,1.07
30,1.65
35,2.31
40,2.98
45,3.63
50,4.32
60,5.71
70,7.13
80,8.41
90,9.53
100,10.53
110,11.43
120,12.21
130,12.90
140,13.48
150,13.98
160,14.41
170,14.79
180,15.13
190,15.45
200,15.74
220,16.20
240,16.54
260,16.77
280,16.90
300,16.98
"""

pitzer5 = pitzer_head.format(
    what = 'Table V (p. 1828), column BaF2: entropy at 298.1 K,\n# from a'
    ' Debye extrapolation below 15 K (no Debye temperature stated)\n# and a'
    ' graphical integration of Cp against log T' ) + """\
contribution,S_cal_per_K_mol,err_cal_per_K_mol
0-15 K (Debye extrapolation),0.09,
15-298.1 K (graphical),22.94,
S(298.1 K),23.03,0.1
"""

gerlich = """\
# D. Gerlich, Phys. Rev. 135 (1964) A1331, elastic constants of a BaF2
# single crystal by pulse echo at 15 Mc/s (error 0.2%): at room temperature
# (Table I, p. A1332, present results) and extrapolated to 0 K (abstract,
# p. A1331, from measurements down to 4.2 K), in 1e11 dyn/cm^2 (= 10 GPa).
# Also from the text: the room temperature density used (p. A1332), the
# Debye temperature at 0 K computed from the 0 K constants (abstract and p.
# A1333, procedure of Marcus and Kennedy), and the Debye temperature it
# gives from the heat capacity of Pitzer et al. (1938) at 13.79 K (p.
# A1333). The temperature dependence is only shown in figures.
quantity,c11,c12,c44,unit
room temperature,8.915,4.002,2.535,1e11 dyn/cm^2
0 K,9.810,4.481,2.544,1e11 dyn/cm^2
room temperature density,4.886,,,g/cm^3
Debye temperature at 0 K from the elastic constants,282,,,K
Debye temperature at 13.79 K from the heat capacity,169,,,K
"""

cooper68 = """\
# M. J. Cooper, K. D. Rouse and B. T. M. Willis, Acta Cryst. A24 (1968) 484,
# Table 8 (p. 491): Debye-Waller factors B (Aa^2) of Ba and F in BaF2 with
# their estimated standard deviations, from neutron diffraction (1.038 Aa)
# on a cylindrical single crystal (radius 1.6 mm, length 7.0 mm, axis
# along <110>) refined with anharmonic temperature factors (B = 8 pi^2 kB
# T / alpha, alpha the harmonic coefficient), corrected for thermal
# diffuse scattering, and the estimated maximum error eps of the
# temperature. One column per temperature in C, as printed.
quantity,20,88,159,239,317,398,596
eps_T_C,2,3,3,4,4,5,6
B_Ba,0.678,0.790,0.984,1.237,1.440,1.720,2.255
sigma_B_Ba,0.005,0.006,0.006,0.006,0.007,0.005,0.011
B_F,1.048,1.238,1.537,1.924,2.255,2.684,3.684
sigma_B_F,0.004,0.007,0.007,0.008,0.009,0.008,0.014
"""

def tables( p ):
    for fn, text, origin, doi, note in (
            ( 'butt1993_table1.csv', butt, 'N. M. Butt, J. Bashir and M. '
              'Nasir Khan, Acta Cryst. A49 (1993) 171', '10.1107/'
              'S0108767392006974', 'values transcribed from the table' ),
            ( 'hurrell1970_table1.csv', hurrell, 'J. P. Hurrell and V. J. '
              'Minkiewicz, Solid State Commun. 8 (1970) 463', '10.1016/'
              '0038-1098(67)90140-8', 'values transcribed from the table' ),
            ( 'hurrell1970_table2.csv', hurrell2, 'J. P. Hurrell and V. J. '
              'Minkiewicz, Solid State Commun. 8 (1970) 463', '10.1016/'
              '0038-1098(67)90140-8', 'values transcribed from the table' ),
            ( 'hurrell1970_table3.csv', hurrell3, 'J. P. Hurrell and V. J. '
              'Minkiewicz, Solid State Commun. 8 (1970) 463', '10.1016/'
              '0038-1098(67)90140-8', 'values transcribed from the table' ),
            ( 'srinivasan1982_table1.csv', srinivasan, 'R. Srinivasan and K. '
              'S. Girirajan, Pramana 19 (1982) 203', '10.1007/BF02875462',
              'values transcribed from the table' ),
            ( 'koester1985_table4.csv', koester, 'L. Koester, K. Knopf and W. '
              'Waschkowski, Z. Phys. A 322 (1985) 105', '10.1007/BF01412022',
              'values transcribed from the table' ),
            ( 'collocott1983_table1_baf2.csv', collocott, 'S. J. Collocott and'
              ' J. G. Collins, J. Phys. C: Solid State Phys. 16 (1983) 6179',
              '10.1088/0022-3719/16/32/010', 'values transcribed from the'
              ' table' ),
            ( 'collocott1983_table2_baf2.csv', collocott2, 'S. J. Collocott'
              ' and J. G. Collins, J. Phys. C: Solid State Phys. 16 (1983)'
              ' 6179', '10.1088/0022-3719/16/32/010', 'values transcribed from'
              ' the table' ),
            ( 'collocott1983_debye_baf2.csv', collocott3, 'S. J. Collocott'
              ' and J. G. Collins, J. Phys. C: Solid State Phys. 16 (1983)'
              ' 6179', '10.1088/0022-3719/16/32/010', 'values transcribed from'
              ' the text' ),
            ( 'pitzer1938_table1.csv', pitzer, 'K. S. Pitzer, W. V. Smith'
              ' and W. M. Latimer, J. Am. Chem. Soc. 60 (1938) 1826',
              '10.1021/ja01275a032', 'values transcribed from the table' ),
            ( 'pitzer1938_table4.csv', pitzer4, 'K. S. Pitzer, W. V. Smith'
              ' and W. M. Latimer, J. Am. Chem. Soc. 60 (1938) 1826',
              '10.1021/ja01275a032', 'values transcribed from the table' ),
            ( 'pitzer1938_table5.csv', pitzer5, 'K. S. Pitzer, W. V. Smith'
              ' and W. M. Latimer, J. Am. Chem. Soc. 60 (1938) 1826',
              '10.1021/ja01275a032', 'values transcribed from the table' ),
            ( 'gerlich1964.csv', gerlich, 'D. Gerlich, Phys. Rev. 135 (1964)'
              ' A1331', '10.1103/PhysRev.135.A1331', 'values transcribed from'
              ' the table and the text' ),
            ( 'cooper1968_table8.csv', cooper68, 'M. J. Cooper, K. D. Rouse'
              ' and B. T. M. Willis, Acta Cryst. A24 (1968) 484',
              '10.1107/S0567739468001087', 'values transcribed from the'
              ' table' ),
            ( 'dandekar1982_table1.csv', dandekar, 'D. P. Dandekar, J.'
              ' Fontanella, C. H. Huoh and J. C. Ho, Phys. Rev. B 26 (1982)'
              ' 2264', '10.1103/PhysRevB.26.2264', 'values transcribed from'
              ' the table' ),
            ( 'dandekar1982_text.csv', dandekar_text, 'D. P. Dandekar, J.'
              ' Fontanella, C. H. Huoh and J. C. Ho, Phys. Rev. B 26 (1982)'
              ' 2264', '10.1103/PhysRevB.26.2264', 'values transcribed from'
              ' the text' ), ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'BaF2_sg225_BariumFluoride.ncmat' )
    fetch.cod_cif( p, 9009004, note = ( 'Wyckoff 1963, used (cell of Swanson '
                                        'and Tatge 1953)' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 1029, note = 'DFT' )
        fetch.mp_force_constants( p, 1029, note = 'VDOS candidate' )
        fetch.mp_born( p, 1029 )
    else:
        for f in ( 'mp-1029.cif', 'mp-1029_force_constants.json.xz',
                   'mp-1029_born.json' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.phonondb( p, 1029, '6b7104fb-a7cb-45e1-8654-6833b0cc6a8f',
                    note = 'VDOS candidate' )
    fetch.janaf( p, 'Ba-019', note = ( 'Cp of crystalline BaF2, per mol of '
                                       'BaF2' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
