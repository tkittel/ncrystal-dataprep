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





# Fetches the input files: the data file as it is in NCrystal, the CIF files
# of the structures compared (with the anisotropic displacements of Hazen
# and Finger from room temperature to 1183K), the phonons of phonondb and
# of the Materials Project (VDOS candidates), NIST-JANAF Be-044, EXFOR total
# cross sections of BeO (Fermi et al. 1947), of Be metal and of O (checks of
# the element data), values given in the text or abstract of publications,
# and values transcribed from tables of publications (heat capacity of
# Furukawa and Reilly 1968, displacements of Downs et al. 1985, phonons of
# Ostheller et al. 1968, and in TABLES the elastic constants of Bosak et al.
# 2008 and the cross sections of Begum et al. 1962 and Zhezherun et al.
# 1963).

from ncdataprep import fetch

# R. M. Hazen and L. W. Finger 1986, single crystal X-ray: COD entry, and
# crystal or temperature as noted in the CIF file.
HAZEN = ( ( 9014120, 'crystal 1 in air, room temperature' ),
          ( 9014858, 'crystal 2 in air, room temperature' ),
          ( 9014411, 'crystal 3 in mount, room temperature' ),
          ( 9014346, 'crystal 1 in pressure cell, room temperature, Uiso' ),
          ( 9015191, 'crystal 2 in pressure cell, room temperature, Uiso' ),
          ( 9015790, '543K' ),
          ( 9015050, '763K' ),
          ( 9016112, '963K' ),
          ( 9014809, '1073K' ),
          ( 9014057, '1183K' ) )

bentle = """\
# G. G. Bentle, J. Am. Ceram. Soc. 49 (1966) 125, abstract: elastic
# constants (stiffnesses) of single crystal BeO at room temperature (pulse
# echo), in units of 1e12 dyn/cm2 (100 GPa).
Cij,value_1e12_dyn_per_cm2
C11,4.70
C12,1.68
C13,1.19
C33,4.94
C44,1.53
"""

ostheller_text = """\
# G. L. Ostheller, R. E. Schmunk and R. J. Kearney, report IN-1129 (1968),
# text of pp. iii, 3 and 19: energies (meV) of the zone centre optical
# phonons. "neutron": the intercept of the two optical branches measured
# along [0001] and [01-10] (40.9 +- 0.75 meV, E2 low). "optical": the
# infrared and Raman values of E. Loh (Phys. Rev. 166 (1968) 673) as quoted
# there, in 1/cm (340 E2, 684 +- 9.5 E2, 725 E1 transverse, 1095 E1
# longitudinal, 1085 A1 longitudinal).
mode,method,value,error,unit
E2 low,neutron,40.9,0.75,meV
E2 low,optical,340,,1/cm
E2 high,optical,684,9.5,1/cm
E1 TO,optical,725,,1/cm
E1 LO,optical,1095,,1/cm
A1 LO,optical,1085,,1/cm
"""

furukawa_text = """\
# G. T. Furukawa and M. L. Reilly, in NBS Report 9905 (1968), pp. 28-47,
# text of pp. 33 to 35: adiabatic calorimetry of sintered BeO (crystallites
# of about 3e-6 m, 77.354 g) from 15.6 to 370 K. Stated uncertainty of the
# smoothed heat capacities 0.1% above 100 K, up to 5 to 10% at 15 K. Debye
# temperature at 0 K of their extrapolation below 15 K (guided by MgO), and
# that reported by Gmelin as quoted there.
quantity,value,error,unit,note
debye_temperature_0K,1269,,K,extrapolation of this study
debye_temperature_0K,1400,10,K,Gmelin as quoted
lowest_temperature,15.6,,K,lowest temperature measured
"""

furukawa_table2 = """\
# G. T. Furukawa and M. L. Reilly, NBS Report 9905 (1968), p. 38, Table 2:
# thermodynamic functions of BeO (solid) from their adiabatic calorimetry
# (smoothed, 15.6 to 370 K measured, below 15 K extrapolated, below 40 K
# adjusted to the extrapolation), 1 mol = 0.0250116 kg, cal = 4.1840 J.
# Columns as printed: -(G-H0)/T, (H-H0)/T and S in cal/(K mol), H-H0 in
# cal/mol, Cp in cal/(K mol), -(G-H0) in cal/mol, H0 and S0 of the solid
# at 0 K. Values as printed (without the leading zero).
T_K,mGH_over_T_cal_per_K_mol,HH_over_T_cal_per_K_mol,S_cal_per_K_mol,H_H0_cal_per_mol,Cp_cal_per_K_mol,mGH_cal_per_mol
.00,.000,.000,.000,.000,.000,.000
5.00,.000,.000,.000,.000,.000,.000
10.00,.000,.000,.000,.001,.000,.000
15.00,.000,.000,.001,.006,.002,.002
20.00,.000,.001,.001,.018,.004,.006
25.00,.001,.002,.002,.045,.007,.015
30.00,.001,.003,.004,.094,.013,.031
35.00,.002,.005,.007,.176,.020,.058
40.00,.002,.008,.010,.304,.031,.099
45.00,.004,.011,.015,.495,.046,.160
50.00,.005,.015,.020,.770,.065,.247
55.00,.007,.021,.028,1.153,.089,.366
60.00,.009,.028,.037,1.674,.120,.526
65.00,.011,.036,.048,2.367,.158,.736
70.00,.014,.047,.061,3.264,.202,1.007
75.00,.018,.059,.077,4.402,.254,1.350
80.00,.022,.073,.095,5.820,.314,1.778
85.00,.027,.089,.116,7.560,.383,2.305
90.00,.033,.107,.140,9.661,.458,2.944
95.00,.039,.128,.167,12.155,.540,3.710
100.00,.046,.151,.197,15.077,.630,4.619
105.00,.054,.176,.230,18.463,.726,5.685
110.00,.063,.203,.266,22.349,.829,6.924
115.00,.073,.233,.305,26.769,.939,8.351
120.00,.083,.265,.348,31.753,1.055,9.983
125.00,.095,.299,.393,37.331,1.177,11.834
130.00,.107,.335,.442,43.532,1.304,13.921
135.00,.120,.373,.494,50.380,1.436,16.259
140.00,.135,.414,.548,57.899,1.572,18.862
145.00,.150,.456,.606,66.108,1.712,21.747
150.00,.166,.500,.666,75.027,1.856,24.926
155.00,.183,.546,.730,84.671,2.002,28.415
160.00,.201,.594,.795,95.053,2.151,32.227
165.00,.220,.644,.864,106.19,2.302,36.374
170.00,.240,.695,.935,118.08,2.455,40.871
175.00,.261,.747,1.008,130.73,2.609,45.728
180.00,.283,.801,1.084,144.16,2.763,50.958
185.00,.306,.856,1.162,158.37,2.918,56.572
190.00,.329,.912,1.242,173.35,3.074,62.580
195.00,.354,.970,1.324,189.10,3.229,68.992
200.00,.379,1.028,1.407,205.63,3.384,75.819
205.00,.405,1.088,1.493,222.94,3.538,83.068
210.00,.432,1.148,1.580,241.01,3.691,90.748
215.00,.460,1.209,1.668,259.84,3.843,98.868
220.00,.488,1.270,1.759,279.44,3.994,107.44
225.00,.518,1.332,1.850,299.78,4.143,116.46
230.00,.548,1.395,1.943,320.86,4.291,125.94
235.00,.578,1.458,2.036,342.68,4.437,135.88
240.00,.610,1.522,2.131,365.23,4.581,146.30
245.00,.642,1.586,2.227,388.50,4.724,157.20
250.00,.674,1.650,2.324,412.47,4.865,168.58
255.00,.708,1.714,2.422,437.14,5.003,180.44
260.00,.742,1.779,2.520,462.50,5.140,192.80
265.00,.776,1.844,2.620,488.54,5.274,205.65
270.00,.811,1.908,2.719,515.24,5.407,218.99
273.15,.833,1.949,2.783,532.40,5.489,227.66
275.00,.847,1.973,2.820,542.60,5.537,232.84
280.00,.883,2.038,2.921,570.61,5.665,247.19
285.00,.919,2.103,3.022,599.25,5.791,262.05
290.00,.957,2.167,3.124,628.51,5.914,277.42
295.00,.994,2.232,3.226,658.38,6.035,293.29
298.15,1.018,2.272,3.291,677.51,6.110,303.55
300.00,1.032,2.296,3.328,688.86,6.154,309.68
305.00,1.071,2.360,3.431,719.92,6.270,326.57
310.00,1.110,2.424,3.534,751.55,6.384,343.99
315.00,1.149,2.488,3.637,783.75,6.495,361.91
320.00,1.189,2.552,3.740,816.50,6.605,380.36
325.00,1.229,2.615,3.843,849.79,6.711,399.32
330.00,1.269,2.678,3.947,883.61,6.816,418.79
335.00,1.310,2.740,4.050,917.95,6.918,438.78
340.00,1.351,2.802,4.153,952.79,7.018,459.29
345.00,1.392,2.864,4.256,988.13,7.116,480.32
350.00,1.434,2.926,4.359,1024.0,7.213,501.86
355.00,1.476,2.987,4.462,1060.3,7.308,523.91
360.00,1.518,3.047,4.565,1097.0,7.401,546.48
365.00,1.560,3.108,4.668,1134.3,7.494,569.56
370.00,1.603,3.167,4.771,1172.0,7.586,593.16
373.15,1.630,3.205,4.835,1195.9,7.645,608.36
"""

downs_table1 = """\
# J. W. Downs, F. K. Ross and G. V. Gibbs, Acta Cryst. B41 (1985) 425, p.
# 428, Table 1: refined structural parameters of a single crystal of BeO
# at room temperature, from neutron diffraction (sin(theta)/lambda 0.21 to
# 0.68 1/Aa) and from gamma-ray diffraction (103 keV) with four models:
# IAM and GSF (0.21 to 1.16 1/Aa), IAM-HO and GSF-HO (high order data, 0.85
# to 1.16 1/Aa). U in Aa^2, z(O) fractional, _err the esds as printed (none
# printed for Beq = (8/3) pi^2 (2 U11 + U33), Aa^2), R(|F|^2), wR(|F|^2)
# and goodness of fit as printed.
refinement,radiation,stl_min,stl_max,z_O,z_O_err,U11_Be,U11_Be_err,U33_Be,U33_Be_err,Beq_Be,U11_O,U11_O_err,U33_O,U33_O_err,Beq_O,R_F2,wR_F2,gof
Neutron,neutron,0.21,0.68,0.377756,0.000691,0.0093,0.0004,0.0022,0.0006,0.55,0.0074,0.0006,0.0074,0.0008,0.58,0.0337,0.0446,3.936
IAM,gamma,0.21,1.16,0.378201,0.000208,0.0046,0.0002,0.0035,0.0003,0.34,0.0026,0.0001,0.0024,0.0001,0.20,0.0353,0.0393,1.994
GSF,gamma,0.21,1.16,0.378199,0.000194,0.0045,0.0002,0.0035,0.0003,0.33,0.00282,0.00008,0.0026,0.0001,0.22,0.0331,0.0367,1.861
IAM-HO,gamma,0.85,1.16,0.378341,0.000142,0.0046,0.0001,0.0042,0.0002,0.35,0.0033,0.0001,0.0031,0.0001,0.25,0.0224,0.0274,1.008
GSF-HO,gamma,0.85,1.16,0.378343,0.000141,0.0045,0.0001,0.0041,0.0002,0.34,0.0033,0.0001,0.0032,0.0001,0.26,0.0223,0.0273,1.005
"""

downs_table3 = """\
# J. W. Downs, F. K. Ross and G. V. Gibbs, Acta Cryst. B41 (1985) 425, p.
# 430, Table 3: structure refinements of BeO compared, z(O) and B of Be
# and O (Aa^2, B = 8 pi^2 Ueq), _err the esds as printed (none printed for
# some). The table gives no method or temperature: method and year are
# from the text (p. 426) and the references of the publication. "This
# study" is its gamma-ray refinement GSF-HO.
study,year,method,z_O,z_O_err,B_Be,B_Be_err,B_O,B_O_err
Jeffrey et al.,1956,single crystal X-ray,0.378,,0.53,,0.20,
Smith et al.,1964,not stated,0.3786,0.0005,0.48,,0.61,
Pryor and Sabine,1964,powder neutron,0.378,0.001,0.35,0.06,0.27,0.05
Sabine and Dawson,1963,powder X-ray,0.374,0.002,0.23,0.18,0.63,0.14
Sabine and Hogg,1969,single crystal neutron,0.379,0.002,0.27,0.08,0.53,0.09
This study (GSF-HO),1985,single crystal gamma-ray,0.37834,0.00014,0.34,,0.26,
"""

ostheller_table1 = """\
# G. L. Ostheller, R. E. Schmunk and R. J. Kearney, report IN-1129 (1968),
# p. 18, Table I: phonons of a single crystal of BeO at room temperature
# measured by inelastic neutron scattering (triple axis), scattering plane
# of [01-10] and [0001]: mode (type and direction), q/qmax, energy transfer
# dE (meV), |q| (1/Aa), omega = dE/hbar (1e13 rad/s), where in reciprocal
# space (rlp), peak over background and peak width (fwhm, meV, not the
# accuracy as the text says). Overbars written as minus signs. qmax is
# 1.3446 1/Aa along [01-10] (Gamma-M) and 0.7177 1/Aa along [0001]
# (Gamma-A). Values as printed: the |q| column of LA(Delta1) [0001] is
# q/qmax x 1.3446 (the value along [01-10]), while the report plots these
# points at q/qmax x 0.7177 (its Figure 4), so a misprint in the table.
type,direction,q_over_qmax,dE_meV,q_abs_invA,omega_1e13radps,rlp,peak_over_background,fwhm_meV
TA(Σ1),[01-10],.2,12.9,.2689,1.96,R(01-15),50,3
TA(Σ1),[01-10],.4,24.7,.5378,3.75,L(01-15),31.3,3
TA(Σ1),[01-10],.6,36.3,.8067,5.51,L(01-15),21,3
TA(Σ1),[01-10],.8,47.2,1.0757,7.17,L(01-15),11,3
TA(Σ1),[01-10],.9,51.7,1.2101,7.85,L(01-15),5,3
TA(Σ1),[01-10],1.0,55.5,1.3446,8.43,L(01-15),3,3.5
LA(Σ1),[01-10],.2,22.5,.2689,3.42,R(03-30),3,6.0
LA(Σ1),[01-10],.4,41.7,.5378,6.34,R(03-30),4,8.2
LA(Σ1),[01-10],.6,59.0,.8067,8.96,R(03-30),5,6
LA(Σ1),[01-10],.8,70.25,1.0757,10.67,R(03-30),3,2.5
LA(Σ1),[01-10],1.0,78.0,1.3446,11.85,R(03-30),2,6.8
LO(Σ1),[01-10],.1,44.25,.1344,6.72,R(03-31),5,6.3
LO(Σ1),[01-10],.2,48.2,.2689,7.32,R(03-31),5,5
LO(Σ1),[01-10],.4,60.2,.5378,9.15,R(03-31),5,4.1
LO(Σ1),[01-10],.6,73.5,.8067,11.17,R(03-31),3,3.8
LO(Σ1),[01-10],.8,81.38,1.075,12.36,R(03-31),2,3.8
LO(Σ1),[01-10],.9,81.38,1.2101,12.36,R(03-31),1.5,3.8
LO(Σ1),[01-10],1.0,79,1.3446,12.0,R(03-31),1.2,6
TA(Δ5),[0001],.2,6.75,.1435,1.03,A(03-30),3,4
TA(Δ5),[0001],.4,13.2,.2871,2.01,A(03-30),48,3
TA(Δ5),[0001],.6,19.88,.4306,3.02,A(03-30),86,3.4
TA(Δ5),[0001],.8,25.55,.5742,3.88,A(03-30),60,2.7
TA(Δ5),[0001],.9,28.2,.6459,4.28,A(03-30),62,2.3
TA(Δ5),[0001],1.0,30.15,.7177,4.58,A(03-30),77,2.4
TO(Δ6),[0001],0,40.9,0,6.21,B(03-3-1),5,6.8
TO(Δ6),[0001],.2,40.1,.1435,6.09,B(03-3-1),6,3.8
TO(Δ6),[0001],.4,39.0,.2871,5.92,B(03-3-1),7,3
TO(Δ6),[0001],.5,38.1,.3588,5.79,B(03-3-1),11,4.2
TO(Δ6),[0001],.6,37.3,.4306,5.67,B(03-3-1),14,3.3
TO(Δ6),[0001],.7,35.7,.5024,5.42,B(03-3-1),10,2.7
TO(Δ6),[0001],.8,34.0,.5742,5.17,B(03-3-1),30,2.6
TO(Δ6),[0001],.9,32.0,.6459,4.86,B(03-3-1),30,2.3
TO(Δ6),[0001],1.0,30.15,.7177,4.58,B(03-3-1),30,2.3
LA(Δ1),[0001],.3,17.35,.4034,2.64,B(01-13),17,5
LA(Δ1),[0001],.4,22.5,.5378,3.42,B(01-15),2.5,6
LA(Δ1),[0001],.5,29.15,.6723,4.43,B(01-13),4,3.8
LA(Δ1),[0001],.6,34.9,.8067,5.30,B(01-13),2,3.8
LA(Δ1),[0001],.8,43.3,1.0757,6.58,A(01-15),2,9.8
LA(Δ1),[0001],.9,48,1.2101,7.29,B(01-15),1.2,5.3
LA(Δ1),[0001],1.0,51,1.3446,7.75,A(01-15),2,9.8
"""

BOSAK = ( 'A. Bosak, K. Schmalzl, M. Krisch, W. van Beek and V. Kolobanov, '
          'Phys. Rev. B 77 (2008) 224303' )
BEGUM = ( 'R. J. Begum, L. Madhav Rao and N. Umakantha, J. Phys. Chem. '
          'Solids 23 (1962) 1747' )
ZHEZHERUN = ( 'I. F. Zhezherun, I. P. Sadikov and A. A. Chernyshov, Soviet '
              'Atomic Energy 13 (1963) 852' )

# Values transcribed from tables of publications that are not open:
# file name: (doi, origin, text).
TABLES = {
    'bosak2008_table2.csv' : ( '10.1103/PhysRevB.77.224303', BOSAK, """\
# Bosak et al., Phys. Rev. B 77 (2008) 224303, Table II (p. 224303-2):
# sound velocities (km/s) of single crystal BeO (flux grown, a = 2.6977(5),
# c = 4.3791(5) Aa) at room temperature from the slopes of the acoustic
# branches measured by inelastic X-ray scattering, with the uncertainties
# as printed. Branch, propagation and polarisation vectors as printed (the
# propagation of branch 4 is [-110]), none printed for the quasi modes.
no,branch,propagation,polarisation,v_km_s,v_err_km_s
1,LA[110],[110],<110>,12.31,0.12
2,LA[001],[001],<001>,12.76,0.13
3,TA[100]<001>,[100],<001>,7.19,0.07
4,TA[100]<1-20>,[-110],<110>,7.85,0.08
5,qLA[203],[203],,12.01,0.12
6,qTA[203],[203],,8.11,0.08
""" ),
    'bosak2008_table3.csv' : ( '10.1103/PhysRevB.77.224303', BOSAK, """\
# Bosak et al., Phys. Rev. B 77 (2008) 224303, Table III (p. 224303-3):
# elastic constants and bulk modulus B of BeO (GPa). "present" are those of
# the sound velocities of Table II (measured), "ultrasonic a" and
# "ultrasonic b" previous measurements (their refs. 21 and 22, b is Bentle
# 1966), "xray" the bulk modulus of single crystal X-ray diffraction (ref.
# 23), "dft" a calculation (ref. 14). _err the uncertainties as printed
# (none printed for the previous measurements).
source,kind,C11,C11_err,C12,C12_err,C13,C13_err,C33,C33_err,C44,C44_err,C66,C66_err,B,B_err
present,measured,454,10,85,16,77,5,488,10,155,3,185,4,208,9
ultrasonic a,measured,460.6,,126.5,,88.5,,491.6,,147.7,,167.0,,224,
ultrasonic b,measured,470,,168,,119,,494,,153,,152,,249,
xray,measured,,,,,,,,,,,,,212,3
dft,calculated,439.1,0.3,105,2,72,1,463,2,142.1,0.5,167,2,204,1
""" ),
    'begum1962_table1.csv' : ( '10.1016/0022-3697(62)90213-5', BEGUM, """\
# Begum et al., J. Phys. Chem. Solids 23 (1962) 1747, Table 1 (p. 1749):
# constants of their calculations. E the mean energy of the incident cold
# neutrons (5.55 Aa), s the bound cross sections (barn) and m the masses
# (neutron masses) of Be, O and of the molecule, (s/m^n) of BeO (barn).
symbol,value,unit
E,0.00265,eV
s_Be,7.54,barn
s_O,4.24,barn
m_Be,9,neutron mass
m_O,16,neutron mass
s/m BeO,1.093,barn
s/m^2 BeO,0.1096,barn
s/m^3 BeO,0.01134,barn
s BeO,10.90,barn
m BeO,9.969,neutron mass
""" ),
    'begum1962_text.csv' : ( '10.1016/0022-3697(62)90213-5', BEGUM, """\
# Begum et al., J. Phys. Chem. Solids 23 (1962) 1747, text (pp. 1749-1750)
# and caption of Fig. 1: total cross section of a sintered BeO brick for
# filtered cold neutrons (mean wavelength 5.55(15) Aa) from 100 to 1000 K.
# Temperature independent part (intercept of a straight line fitted to the
# cross section against T^(7/2)) and its absorption and small angle
# scattering shares, the Debye temperature of the slope of that line (with
# their eq. (1)), and the Debye temperatures they compare with.
quantity,value,error,unit
intercept,0.221,0.006,barn per molecule
absorption,0.03,,barn per molecule
small angle scattering,0.19,,barn per molecule
small angle scattering estimated directly (at least),0.16,,barn per molecule
debye temperature of the T^(7/2) slope,1220,15,K
debye temperature of the heat capacity (their ref. 12),1175,,K
debye temperature of the multiphonon curve fitting at high T,1100,,K
mean wavelength,5.55,0.15,Aa
""" ),
    'zhezherun1963_table1.csv' : ( '10.1007/BF01488911', ZHEZHERUN, """\
# Zhezherun et al., Soviet Atomic Energy 13 (1963) 852 (translated from
# Atomnaya Energiya 13 (1962) 250), Table 1 (p. 855): total cross section
# (barn per BeO molecule) of sintered BeO (density 2.80 to 2.85 g/cm3,
# extruded, grains mostly 10 to 20 um) measured at 290 to 1500 K, averaged
# over a Maxwell spectrum of neutron temperature Tn: the mean (mean) and
# the inverse of the mean of 1/sigma (harmonic). Stated error of the means
# 1 to 2% (p. 855).
T_K,Tn,mean_barn,harmonic_barn,harmonic_Tn_eq_T_barn
290,T+100K,9.56,8.56,8.53
800,T+100K,10.09,10.26,10.12
1300,T+100K,10.42,10.68,10.62
1500,T+100K,10.32,10.5,10.4
""" ),
    'zhezherun1963_table2.csv' : ( '10.1007/BF01488911', ZHEZHERUN, """\
# Zhezherun et al., Soviet Atomic Energy 13 (1963) 852, Table 2 (p. 859):
# Maxwell averages of the total cross section of sintered BeO samples at
# 290 K with their grain sizes (um, predominant and mean): mean of sigma
# and of 1/sigma (neutron temperature 390 K as the note says) and inverse
# of the mean of 1/sigma (290 K). Samples as numbered in the table.
sample,grain_predominant_um,grain_mean_um,mean_barn,mean_inverse_per_barn,harmonic_barn
2,40,29,9.44,0.1204,8.31
3,10-20,13,9.56,0.1172,8.53
4,,13.8,9.70,0.1142,8.76
1,10-15,8,9.97,0.1096,9.13
""" ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def typed( p ):
    # Values given in the abstract, text or tables of publications.
    for fn, text, origin, url, doi, note in (
            ( 'bentle1966_abstract.csv', bentle, 'G. G. Bentle, J. Am. '
              'Ceram. Soc. 49 (1966) 125',
              'https://doi.org/10.1111/j.1151-2916.1966.tb15389.x',
              '10.1111/j.1151-2916.1966.tb15389.x',
              'values given in the abstract' ),
            ( 'ostheller1968_text.csv', ostheller_text, 'G. L. Ostheller, '
              'R. E. Schmunk and R. J. Kearney, Phonon dispersion relation '
              'of beryllium oxide, report IN-1129, Idaho Nuclear '
              'Corporation (1968)', 'https://www.osti.gov/biblio/4508063',
              '10.2172/4508063', 'values given in the text' ),
            ( 'furukawa1968_text.csv', furukawa_text, 'G. T. Furukawa and '
              'M. L. Reilly, Heat capacity and thermodynamic properties of '
              'beryllium oxide, BeO, from 15 to 370 K, NBS Report 9905 '
              '(1968) 28', 'https://nvlpubs.nist.gov/nistpubs/Legacy/RPT/'
              'nbsreport9905.pdf', '10.6028/nbs.rpt.9905',
              'values given in the text' ),
            ( 'furukawa1968_table2.csv', furukawa_table2, 'G. T. Furukawa '
              'and M. L. Reilly, Heat capacity and thermodynamic properties '
              'of beryllium oxide, BeO, from 15 to 370 K, NBS Report 9905 '
              '(1968) 28', 'https://nvlpubs.nist.gov/nistpubs/Legacy/RPT/'
              'nbsreport9905.pdf', '10.6028/nbs.rpt.9905',
              'values transcribed from Table 2 (p. 38)' ),
            ( 'downs1985_table1.csv', downs_table1, 'J. W. Downs, F. K. '
              'Ross and G. V. Gibbs, The effects of extinction on the refined '
              'structural parameters of crystalline BeO: a neutron and '
              'gamma-ray diffraction study, Acta Cryst. B41 (1985) 425', 'https://doi.org/10.1107/S0108768185002403',
              '10.1107/S0108768185002403',
              'values transcribed from Table 1 (p. 428)' ),
            ( 'downs1985_table3.csv', downs_table3, 'J. W. Downs, F. K. '
              'Ross and G. V. Gibbs, The effects of extinction on the refined '
              'structural parameters of crystalline BeO: a neutron and '
              'gamma-ray diffraction study, Acta Cryst. B41 (1985) 425', 'https://doi.org/10.1107/S0108768185002403',
              '10.1107/S0108768185002403',
              'values transcribed from Table 3 (p. 430), method and year '
              'from the text' ),
            ( 'ostheller1968_table1.csv', ostheller_table1, 'G. L. '
              'Ostheller, R. E. Schmunk and R. J. Kearney, Phonon '
              'dispersion relation of beryllium oxide, report IN-1129, '
              'Idaho Nuclear Corporation (1968)',
              'https://www.osti.gov/biblio/4508063', '10.2172/4508063',
              'values transcribed from Table I (p. 18)' ) ):
        p.add( fn, origin = origin, url = url, doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'BeO_sg186.ncmat' )
    fetch.cod_cif( p, 9008861, note = ( 'Wyckoff 1963, the structure of the '
                                        'data file' ) )
    fetch.cod_cif( p, 1010943, note = 'Aminoff 1925' )
    fetch.cod_cif( p, 1010526, note = 'Zachariasen 1925' )
    for codid, what in HAZEN:
        fetch.cod_cif( p, codid, note = ( 'Hazen and Finger 1986, single '
                                          f'crystal X-ray, {what}' ) )
    fetch.mp_cif( p, 2542, note = 'DFT' )
    fetch.phonondb( p, 2542, '5a14f80b-4436-4bad-845a-57362adef6b6' )
    fetch.mp_force_constants( p, 2542, note = ( 'DFT (VASP, pheasy), at '
                                                'its relaxed cell, VDOS '
                                                'candidate' ) )
    fetch.mp_born( p, 2542 )
    fetch.janaf( p, 'Be-044', note = 'alpha-BeO' )
    fetch.exfor( p, [ '11248002', '11248003' ],
                 note = 'Fermi et al. 1947, microcrystalline BeO powder' )
    fetch.exfor( p, [ '13733002' ], note = ( 'Harvey et al. 1982, sintered '
                                             'Be metal' ) )
    fetch.exfor( p, [ '11150005' ], note = 'Melkonian 1949, O' )
    typed( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
