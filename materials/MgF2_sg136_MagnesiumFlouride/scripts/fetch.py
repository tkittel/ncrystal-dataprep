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
# structures compared, the phonons of phonondb and the force constants of
# the Materials Project (VDOS candidates and uij), the NIST-JANAF table,
# EXFOR total cross sections, tables of publications (transcribed as
# printed, in CSV files) and points digitised from figures.

from ncdataprep import fetch

todd = """\
# S. S. Todd, J. Am. Chem. Soc. 71 (1949) 4115, Table I (p. 4115): heat
# capacity Cp of MgF2 in cal/(deg mol) (1 cal = 4.1840 J, mol. wt. 62.32),
# by adiabatic calorimetry on 102 g of a powder made from MgO and HF. The
# 298.16 K row is extrapolated (printed in brackets). Accuracy 0.3% on
# average, precision under 0.1% (p. 4116). Entropy at 298.16 K (p. 4116):
# 13.68(7) cal/(deg mol), of which 0.54 is extrapolated below 51 K.
T_K,Cp_cal_per_deg_mol,note
54.22,1.577,
58.05,1.836,
62.12,2.131,
66.64,2.467,
71.12,2.818,
75.72,3.188,
80.20,3.552,
83.62,3.852,
94.70,4.754,
104.30,5.547,
114.54,6.380,
124.76,7.169,
135.83,8.007,
146.10,8.707,
155.72,9.339,
166.02,9.951,
176.0,10.51,
186.0,11.02,
196.0,11.49,
206.3,11.94,
216.7,12.37,
226.4,12.74,
236.2,13.06,
246.1,13.38,
256.2,13.73,
266.3,13.98,
276.2,14.23,
286.5,14.47,
296.5,14.67,
298.16,14.72,extrapolated
"""

vidalvalat = """\
# G. Vidal-Valat, J.-P. Vidal, C. M. E. Zeyen and K. Kurki-Suonio, Acta
# Cryst. B35 (1979) 1584, Tables 3 (300 K) and 4 (52 K) (p. 1586): refined
# parameters of a MgF2 single crystal from neutron diffraction (D9 at the
# ILL, 0.5894 Aa), isotropic extinction and anisotropic thermal motion, for
# three extinction models: (1) variable g (Type I), (3) variables g and r
# (Types I, II, P), (2) variable r (Type II). Model (1) is the result of
# the authors (p. 1589). U in Aa^2 (U11 = U22, printed "U11 = U22"), g and
# r/lambda x1e4, esd in the last digits. Mg at 0,0,0 and F at x,x,0. F
# U11 of model (2) at 300 K is printed 0.074(3), a misprint for 0.0074
# (Table 9): kept as printed. Empty cells left out.
row_label,model,value,esd,T_K
R,Model (1),0.010,,300
R,Model (3),0.010,,300
R,Model (2),0.012,,300
Rw,Model (1),0.014,,300
Rw,Model (3),0.013,,300
Rw,Model (2),0.015,,300
x,Model (1),0.3032,2,300
x,Model (3),0.3032,1,300
x,Model (2),0.3031,2,300
Mg U11,Model (1),0.0053,3,300
Mg U11,Model (3),0.0050,3,300
Mg U11,Model (2),0.0038,3,300
Mg U33,Model (1),0.0036,3,300
Mg U33,Model (3),0.0033,3,300
Mg U33,Model (2),0.0023,3,300
Mg U12,Model (1),-0.0004,2,300
Mg U12,Model (3),-0.0005,2,300
Mg U12,Model (2),-0.0006,2,300
F U11,Model (1),0.0087,2,300
F U11,Model (3),0.0084,2,300
F U11,Model (2),0.074,3,300
F U33,Model (1),0.0062,2,300
F U33,Model (3),0.0058,2,300
F U33,Model (2),0.0048,2,300
F U12,Model (1),-0.0034,2,300
F U12,Model (3),-0.0033,2,300
F U12,Model (2),-0.0033,2,300
g,Model (1),0.78,3,300
g,Model (3),0.58,6,300
r/λ,Model (3),12,1,300
r/λ,Model (2),1.59,8,300
Scale factor,Model (1),7.50,5,300
Scale factor,Model (3),7.46,5,300
Scale factor,Model (2),7.25,6,300
Lowest y,Model (1),0.47,,300
Lowest y,Model (3),0.49,,300
Lowest y,Model (2),0.58,,300
R,Model (1),0.012,,52
R,Model (3),0.012,,52
R,Model (2),0.013,,52
Rw,Model (1),0.016,,52
Rw,Model (3),0.016,,52
Rw,Model (2),0.018,,52
x,Model (1),0.3031,2,52
x,Model (3),0.3030,2,52
x,Model (2),0.3030,2,52
Mg U11,Model (1),0.0023,3,52
Mg U11,Model (3),0.0020,4,52
Mg U11,Model (2),0.0006,4,52
Mg U33,Model (1),0.0020,3,52
Mg U33,Model (3),0.0016,4,52
Mg U33,Model (2),0.0004,4,52
Mg U12,Model (1),0.0003,2,52
Mg U12,Model (3),0.0003,3,52
Mg U12,Model (2),0.0001,3,52
F U11,Model (1),0.0041,2,52
F U11,Model (3),0.0038,3,52
F U11,Model (2),0.0026,3,52
F U33,Model (1),0.0030,2,52
F U33,Model (3),0.0026,3,52
F U33,Model (2),0.0014,3,52
F U12,Model (1),-0.0005,2,52
F U12,Model (3),-0.0005,2,52
F U12,Model (2),-0.0004,2,52
g,Model (1),0.72,4,52
g,Model (3),0.58,8,52
r/λ,Model (3),9,2,52
r/λ,Model (2),1.32,8,52
Scale factor,Model (1),7.46,7,52
Scale factor,Model (3),7.41,7,52
Scale factor,Model (2),7.13,6,52
Lowest y,Model (1),0.48,,52
Lowest y,Model (3),0.50,,52
Lowest y,Model (2),0.61,,52
"""

vidalvalat9 = """\
# G. Vidal-Valat, J.-P. Vidal, C. M. E. Zeyen and K. Kurki-Suonio, Acta
# Cryst. B35 (1979) 1584, Table 9 (p. 1589): principal mean-square
# amplitudes (Aa^2) of MgF2 at 300 and 52 K: their models (1), (3), (2)
# (isotropic extinction) and (1a) to (4a) (anisotropic extinction), the
# X-ray values of Niederauer and Gottlicher (1970) and of Baur and Khan
# (1971), and the lattice dynamics of Galtier (1978). Ubar is the mean U
# (Ueq), U parallel and perpendicular are along [110] and [1-10], Uz =
# U33. Esd in the last digits (model (1) only). The 52 K Mg values of
# Galtier are not consistent with each other as printed (mean 0.0025, not
# 0.0027, and the sign of -U12). Empty cells left out.
row_label,model,value,esd,T_K
Mg U∥,Model (1),0.0049,5,300
Mg U∥,Model (3),0.0045,,300
Mg U∥,Model (2),0.0032,,300
Mg U∥,Model (1a),0.0049,,300
Mg U∥,Model (2a),0.0033,,300
Mg U∥,Model (3a),0.0045,,300
Mg U∥,Model (4a),0.0044,,300
Mg U∥,Baur & Khan (1971) (X-ray),0.0079,,300
Mg U∥,Galtier (1978),0.0060,,300
Mg U⊥,Model (1),0.0057,5,300
Mg U⊥,Model (3),0.0055,,300
Mg U⊥,Model (2),0.0044,,300
Mg U⊥,Model (1a),0.0057,,300
Mg U⊥,Model (2a),0.0043,,300
Mg U⊥,Model (3a),0.0055,,300
Mg U⊥,Model (4a),0.0054,,300
Mg U⊥,Baur & Khan (1971) (X-ray),0.0091,,300
Mg U⊥,Galtier (1978),0.0071,,300
Mg Uz = U33,Model (1),0.0036,3,300
Mg Uz = U33,Model (3),0.0033,,300
Mg Uz = U33,Model (2),0.0023,,300
Mg Uz = U33,Model (1a),0.0036,,300
Mg Uz = U33,Model (2a),0.0020,,300
Mg Uz = U33,Model (3a),0.0033,,300
Mg Uz = U33,Model (4a),0.0033,,300
Mg Uz = U33,Baur & Khan (1971) (X-ray),0.0077,,300
Mg Uz = U33,Galtier (1978),0.0046,,300
Mg Ubar,Model (1),0.0047,3,300
Mg Ubar,Model (3),0.0044,,300
Mg Ubar,Model (2),0.0033,,300
Mg Ubar,Model (1a),0.0047,,300
Mg Ubar,Model (2a),0.0032,,300
Mg Ubar,Model (3a),0.0044,,300
Mg Ubar,Model (4a),0.0044,,300
Mg Ubar,Niederauer & Gottlicher (1970) (X-ray),0.0073,,300
Mg Ubar,Baur & Khan (1971) (X-ray),0.0082,,300
Mg Ubar,Galtier (1978),0.0059,,300
Mg Uz - Ubar,Model (1),-0.0011,6,300
Mg Uz - Ubar,Model (3),-0.0011,,300
Mg Uz - Ubar,Model (2),-0.0010,,300
Mg Uz - Ubar,Model (1a),-0.0011,,300
Mg Uz - Ubar,Model (2a),-0.0012,,300
Mg Uz - Ubar,Model (3a),-0.0011,,300
Mg Uz - Ubar,Model (4a),-0.0011,,300
Mg Uz - Ubar,Baur & Khan (1971) (X-ray),-0.0005,,300
Mg Uz - Ubar,Galtier (1978),-0.0013,,300
Mg 1/2(U⊥ - U∥) = -U12,Model (1),0.0004,2,300
Mg 1/2(U⊥ - U∥) = -U12,Model (3),0.0005,,300
Mg 1/2(U⊥ - U∥) = -U12,Model (2),0.0006,,300
Mg 1/2(U⊥ - U∥) = -U12,Model (1a),0.0004,,300
Mg 1/2(U⊥ - U∥) = -U12,Model (2a),0.0005,,300
Mg 1/2(U⊥ - U∥) = -U12,Model (3a),0.0005,,300
Mg 1/2(U⊥ - U∥) = -U12,Model (4a),0.0005,,300
Mg 1/2(U⊥ - U∥) = -U12,Baur & Khan (1971) (X-ray),0.0006,,300
Mg 1/2(U⊥ - U∥) = -U12,Galtier (1978),0.0006,,300
F U∥,Model (1),0.0053,4,300
F U∥,Model (3),0.0051,,300
F U∥,Model (2),0.0041,,300
F U∥,Model (1a),0.0053,,300
F U∥,Model (2a),0.0041,,300
F U∥,Model (3a),0.0051,,300
F U∥,Model (4a),0.0051,,300
F U∥,Baur & Khan (1971) (X-ray),0.0102,,300
F U∥,Galtier (1978),0.0056,,300
F U⊥,Model (1),0.0121,4,300
F U⊥,Model (3),0.0117,,300
F U⊥,Model (2),0.0107,,300
F U⊥,Model (1a),0.0121,,300
F U⊥,Model (2a),0.0107,,300
F U⊥,Model (3a),0.0117,,300
F U⊥,Model (4a),0.0117,,300
F U⊥,Baur & Khan (1971) (X-ray),0.0158,,300
F U⊥,Galtier (1978),0.0124,,300
F Uz = U33,Model (1),0.0062,2,300
F Uz = U33,Model (3),0.0058,,300
F Uz = U33,Model (2),0.0048,,300
F Uz = U33,Model (1a),0.0062,,300
F Uz = U33,Model (2a),0.0045,,300
F Uz = U33,Model (3a),0.0060,,300
F Uz = U33,Model (4a),0.0059,,300
F Uz = U33,Baur & Khan (1971) (X-ray),0.0110,,300
F Uz = U33,Galtier (1978),0.0068,,300
F Ubar,Model (1),0.0079,2,300
F Ubar,Model (3),0.0075,,300
F Ubar,Model (2),0.0065,,300
F Ubar,Model (1a),0.0079,,300
F Ubar,Model (2a),0.0064,,300
F Ubar,Model (3a),0.0076,,300
F Ubar,Model (4a),0.0076,,300
F Ubar,Niederauer & Gottlicher (1970) (X-ray),0.0102,,300
F Ubar,Baur & Khan (1971) (X-ray),0.0123,,300
F Ubar,Galtier (1978),0.0083,,300
F Uz - Ubar,Model (1),-0.0017,4,300
F Uz - Ubar,Model (3),-0.0017,,300
F Uz - Ubar,Model (2),-0.0017,,300
F Uz - Ubar,Model (1a),-0.0017,,300
F Uz - Ubar,Model (2a),-0.0019,,300
F Uz - Ubar,Model (3a),-0.0016,,300
F Uz - Ubar,Model (4a),-0.0017,,300
F Uz - Ubar,Baur & Khan (1971) (X-ray),-0.0013,,300
F Uz - Ubar,Galtier (1978),-0.0015,,300
F 1/2(U⊥ - U∥) = -U12,Model (1),0.0034,2,300
F 1/2(U⊥ - U∥) = -U12,Model (3),0.0033,,300
F 1/2(U⊥ - U∥) = -U12,Model (2),0.0033,,300
F 1/2(U⊥ - U∥) = -U12,Model (1a),0.0034,,300
F 1/2(U⊥ - U∥) = -U12,Model (2a),0.0033,,300
F 1/2(U⊥ - U∥) = -U12,Model (3a),0.0033,,300
F 1/2(U⊥ - U∥) = -U12,Model (4a),0.0033,,300
F 1/2(U⊥ - U∥) = -U12,Baur & Khan (1971) (X-ray),0.0028,,300
F 1/2(U⊥ - U∥) = -U12,Galtier (1978),0.0034,,300
x,Model (1),0.3032,2,300
x,Model (3),0.3032,1,300
x,Model (2),0.3031,2,300
x,Model (1a),0.3032,1,300
x,Model (2a),0.3031,1,300
x,Model (3a),0.3032,1,300
x,Model (4a),0.3032,1,300
Mg U∥,Model (1),0.0026,5,52
Mg U∥,Model (3),0.0023,,52
Mg U∥,Model (2),0.0007,,52
Mg U∥,Model (1a),0.0026,,52
Mg U∥,Model (2a),0.0008,,52
Mg U∥,Model (3a),0.0023,,52
Mg U∥,Model (4a),0.0023,,52
Mg U∥,Galtier (1978),0.0027,,52
Mg U⊥,Model (1),0.0020,5,52
Mg U⊥,Model (3),0.0017,,52
Mg U⊥,Model (2),0.0005,,52
Mg U⊥,Model (1a),0.0020,,52
Mg U⊥,Model (2a),0.0004,,52
Mg U⊥,Model (3a),0.0017,,52
Mg U⊥,Model (4a),0.0017,,52
Mg U⊥,Galtier (1978),0.0024,,52
Mg Uz = U33,Model (1),0.0020,3,52
Mg Uz = U33,Model (3),0.0016,,52
Mg Uz = U33,Model (2),0.0004,,52
Mg Uz = U33,Model (1a),0.0019,,52
Mg Uz = U33,Model (2a),0.0002,,52
Mg Uz = U33,Model (3a),0.0016,,52
Mg Uz = U33,Model (4a),0.0016,,52
Mg Uz = U33,Galtier (1978),0.0023,,52
Mg Ubar,Model (1),0.0022,3,52
Mg Ubar,Model (3),0.0019,,52
Mg Ubar,Model (2),0.0005,,52
Mg Ubar,Model (1a),0.0022,,52
Mg Ubar,Model (2a),0.0005,,52
Mg Ubar,Model (3a),0.0019,,52
Mg Ubar,Model (4a),0.0019,,52
Mg Ubar,Galtier (1978),0.0027,,52
Mg Uz - Ubar,Model (1),-0.0002,6,52
Mg Uz - Ubar,Model (3),-0.0003,,52
Mg Uz - Ubar,Model (2),-0.0001,,52
Mg Uz - Ubar,Model (1a),-0.0003,,52
Mg Uz - Ubar,Model (2a),-0.0003,,52
Mg Uz - Ubar,Model (3a),-0.0003,,52
Mg Uz - Ubar,Model (4a),-0.0003,,52
Mg Uz - Ubar,Galtier (1978),-0.0004,,52
Mg 1/2(U⊥ - U∥) = -U12,Model (1),-0.0003,2,52
Mg 1/2(U⊥ - U∥) = -U12,Model (3),-0.0003,,52
Mg 1/2(U⊥ - U∥) = -U12,Model (2),-0.0001,,52
Mg 1/2(U⊥ - U∥) = -U12,Model (1a),-0.0003,,52
Mg 1/2(U⊥ - U∥) = -U12,Model (2a),-0.0002,,52
Mg 1/2(U⊥ - U∥) = -U12,Model (3a),-0.0003,,52
Mg 1/2(U⊥ - U∥) = -U12,Model (4a),-0.0003,,52
Mg 1/2(U⊥ - U∥) = -U12,Galtier (1978),0.0002,,52
F U∥,Model (1),0.0036,4,52
F U∥,Model (3),0.0033,,52
F U∥,Model (2),0.0022,,52
F U∥,Model (1a),0.0036,,52
F U∥,Model (2a),0.0022,,52
F U∥,Model (3a),0.0033,,52
F U∥,Model (4a),0.0033,,52
F U∥,Galtier (1978),0.0028,,52
F U⊥,Model (1),0.0046,4,52
F U⊥,Model (3),0.0043,,52
F U⊥,Model (2),0.0030,,52
F U⊥,Model (1a),0.0046,,52
F U⊥,Model (2a),0.0030,,52
F U⊥,Model (3a),0.0043,,52
F U⊥,Model (4a),0.0043,,52
F U⊥,Galtier (1978),0.0048,,52
F Uz = U33,Model (1),0.0030,2,52
F Uz = U33,Model (3),0.0026,,52
F Uz = U33,Model (2),0.0014,,52
F Uz = U33,Model (1a),0.0029,,52
F Uz = U33,Model (2a),0.0012,,52
F Uz = U33,Model (3a),0.0026,,52
F Uz = U33,Model (4a),0.0026,,52
F Uz = U33,Galtier (1978),0.0033,,52
F Ubar,Model (1),0.0037,2,52
F Ubar,Model (3),0.0034,,52
F Ubar,Model (2),0.0022,,52
F Ubar,Model (1a),0.0037,,52
F Ubar,Model (2a),0.0021,,52
F Ubar,Model (3a),0.0034,,52
F Ubar,Model (4a),0.0034,,52
F Ubar,Galtier (1978),0.0037,,52
F Uz - Ubar,Model (1),-0.0007,4,52
F Uz - Ubar,Model (3),-0.0008,,52
F Uz - Ubar,Model (2),-0.0008,,52
F Uz - Ubar,Model (1a),-0.0008,,52
F Uz - Ubar,Model (2a),-0.0009,,52
F Uz - Ubar,Model (3a),-0.0008,,52
F Uz - Ubar,Model (4a),-0.0008,,52
F Uz - Ubar,Galtier (1978),-0.0004,,52
F 1/2(U⊥ - U∥) = -U12,Model (1),0.0005,2,52
F 1/2(U⊥ - U∥) = -U12,Model (3),0.0005,,52
F 1/2(U⊥ - U∥) = -U12,Model (2),0.0004,,52
F 1/2(U⊥ - U∥) = -U12,Model (1a),0.0005,,52
F 1/2(U⊥ - U∥) = -U12,Model (2a),0.0004,,52
F 1/2(U⊥ - U∥) = -U12,Model (3a),0.0005,,52
F 1/2(U⊥ - U∥) = -U12,Model (4a),0.0005,,52
F 1/2(U⊥ - U∥) = -U12,Galtier (1978),0.0010,,52
x,Model (1),0.3031,2,52
x,Model (3),0.3030,2,52
x,Model (2),0.3030,2,52
x,Model (1a),0.3031,2,52
x,Model (2a),0.3030,2,52
x,Model (3a),0.3030,2,52
x,Model (4a),0.3030,2,52
"""

almairac4 = """\
# R. Almairac and C. Benoit, J. Phys. C 7 (1974) 2614, Table 4 (p. 2624):
# frequencies (THz) at the zone centre of MgF2 at room temperature: Raman
# (Porto et al. 1967), infrared (Barker 1964), neutron (this work) and
# calculated (model 1-a of Katiyar 1970, models 2 to 5 of this work).
Assignment,Raman (Porto et al 1967),Infrared (Barker 1964),Neutrons,\
Calculated model 1-a,Calculated model 2,Calculated model 3,Calculated model 4,\
Calculated model 5
B1g,2.76,,2.68,2.55,2.74,2.72,2.40,2.37
B1u,,,6.30,5.97,6.26,6.25,6.24,6.25
Eu(TO),,7.41,,7.44,7.33,7.38,7.38,7.41
Eg,8.85,,8.77,8.55,8.76,8.81,8.78,8.81
Eu(LO),,9.09,,9.54,9.41,9.17,9.57,9.37
A2g,,,,10.32,9.48,9.44,9.79,9.78
Eu(TO),,12.30,,11.88,12.24,12.21,12.22,12.20
A2u(TO),,11.97,,12.15,12.18,11.90,12.12,11.94
A1g,12.30,,,12.15,12.30,12.29,12.32,12.29
Eu(LO),,12.45,,12.18,12.61,12.68,12.60,12.57
B1u,,,,13.08,13.11,12.69,13.24,12.91
Eu(TO),,13.50,,13.20,13.47,13.30,13.47,13.31
B2g,15.45,,,15.72,15.41,15.44,15.40,15.44
Eu(LO),,18.51,,18.99,18.48,18.62,18.48,18.51
A2u(LO),,18.75,,19.41,18.74,18.83,18.80,18.79
"""

almairac5 = """\
# R. Almairac and C. Benoit, J. Phys. C 7 (1974) 2614, Table 5 (p. 2624):
# sound velocities at room temperature (10^5 cm/s, that is km/s) of MgF2:
# ultrasonic (Aleksandrov et al. 1969), neutron (this work: omega/Q at Q =
# 0.1 of the zone, not the true sound velocity) and calculated (model 1-a
# of Katiyar 1970, models 2 to 5 of this work). [1-10] is printed [1 1bar
# 0]. "+- ?" as printed.
Wave propagation,Polarization,Ultrasonic measurements (Aleksandrov 1969),\
Neutron measurements,Calculated model 1-a,Calculated model 2,\
Calculated model 3,Calculated model 4,Calculated model 5
[001],[001],8.022 +- 0.004,8.29 +- 0.25,7.71,7.98,7.99,8.15,8.08
[001],[100],4.212 +- 0.002,4.12 +- 0.08,3.91,4.19,4.21,4.26,4.25
[100],[100],6.632 +- 0.002,,6.41,6.76,6.79,6.81,6.82
[100],[001],4.218 +- 0.001,4.39 +- ?,3.91,4.27,4.26,4.28,4.27
[100],[010],5.477 +- 0.002,5.32 +- 0.20,5.47,5.67,5.71,5.66,5.65
[110],[110],8.134 +- 0.004,8.43 +- 0.30,8.06,8.31,8.35,8.41,8.41
[110],[1-10],2.810 +- 0.001,3.04 +- 0.16,2.33,2.90,2.88,2.72,2.71
[110],[001],4.213 +- 0.002,4.13 +- 0.08,3.91,4.27,4.25,4.27,4.26
"""

def tables( p ):
    for fn, text, origin, doi in (
            ( 'todd1949_table1.csv', todd, 'S. S. Todd, J. Am. Chem. Soc. 71 '
              '(1949) 4115', '10.1021/ja01180a068' ),
            ( 'vidalvalat1979_tables3-4.csv', vidalvalat, 'G. Vidal-Valat, '
              'J.-P. Vidal, C. M. E. Zeyen and K. Kurki-Suonio, Acta Cryst. '
              'B35 (1979) 1584', '10.1107/S0567740879007184' ),
            ( 'vidalvalat1979_table9.csv', vidalvalat9, 'G. Vidal-Valat, '
              'J.-P. Vidal, C. M. E. Zeyen and K. Kurki-Suonio, Acta Cryst. '
              'B35 (1979) 1584', '10.1107/S0567740879007184' ),
            ( 'almairac1974_table4.csv', almairac4, 'R. Almairac and C. '
              'Benoit, J. Phys. C 7 (1974) 2614',
              '10.1088/0022-3719/7/15/011' ),
            ( 'almairac1974_table5.csv', almairac5, 'R. Almairac and C. '
              'Benoit, J. Phys. C 7 (1974) 2614',
              '10.1088/0022-3719/7/15/011' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def digitised( p ):
    # Points digitised once from figures (see the headers of the files).
    for fn, fig in ( ( 'barker2008_fig2.csv', 'Fig. 2' ),
                     ( 'barker2008_fig3.csv', 'Fig. 3 (closed symbols)' ) ):
        f = p.add( fn, origin = ( 'J. G. Barker, D. F. R. Mildner, J. A. '
                                  'Rodriguez and P. Thiyagarajan, J. Appl. '
                                  'Cryst. 41 (2008) 1003' ),
                   url = 'https://doi.org/10.1107/S0021889808032858',
                   doi = '10.1107/S0021889808032858',
                   terms = 'publication-values', retrieved = '2026-12-23',
                   note = ( f'points digitised from {fig}, traced from the '
                            'raster image of the PDF by a script, not by eye, '
                            'see the header of the file' ) )
        assert f.exists(), f
    f = p.add( 'almairac1974_fig4.csv', origin = ( 'R. Almairac and C. Benoit, '
                                                'J. Phys. C 7 (1974) 2614' ),
               url = 'https://doi.org/10.1088/0022-3719/7/15/011',
               doi = '10.1088/0022-3719/7/15/011',
               terms = 'publication-values', retrieved = '2026-12-24',
               note = ( 'points digitised from Fig. 4, traced from the raster '
                        'image of the PDF by a script, not by eye, see the '
                        'header of the file' ) )
    assert f.exists(), f

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgF2_sg136_MagnesiumFlouride.ncmat' )
    fetch.cod_cif( p, 9007534, note = ( 'Baur and Khan 1971 (via AMCSD), '
                                        'used, c=3.0159 a typo of 3.0519' ) )
    fetch.cod_cif( p, 9007434, note = 'Baur 1956' )
    fetch.cod_cif( p, 9009075, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 1526229, note = 'Haines et al. 2001, at 1.7 GPa, '
                   'compared' )
    fetch.mp_cif( p, 1249, note = 'DFT' )
    fetch.phonondb( p, 1249, '1c3552f6-be5d-42a4-a73d-ee485ca5ddc5' )
    fetch.mp_force_constants( p, 1249, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell, compared' ) )
    fetch.mp_born( p, 1249 )
    fetch.janaf( p, 'F-072', note = ( 'Cp of crystalline MgF2, per mol of '
                                      'MgF2' ) )
    fetch.exfor( p, [ '21660023', '21660011' ], note = ( 'Koester et al. '
                                                       '1979, MgF2 powder' ) )
    tables( p )
    digitised( p )
    p.write()

if __name__ == '__main__':
    main()
