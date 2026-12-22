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
# EXFOR total cross sections, and tables of publications (transcribed as
# printed, in CSV files).

import json

from ncdataprep import fetch

# A. Kirfel and K. Eichhorn, Acta Cryst. A46 (1990) 271, Table 6.
kirfel = """\
# Kirfel and Eichhorn, Acta Cryst. A46 (1990) 271, Table 6 (p. 279): Al2O3 at
# ambient temperature (295K, Table 2). IAMSY, MUSY: own synchrotron data
# (MUSY best, R 0.0078, GOF 1.00). IAMLSF, MULSF: refits of the data of Lewis
# et al. (1982). Al at 0,0,z, O at x,0,1/4. U12 = U11/2 (Al), U12 = U22/2 and
# U13 = U23/2 (O) are not printed. Esd in the last digits in brackets.
# Columns: refinement, Al z, O x (x1e5), U (Aa^2 x1e5): Al U11, Al U33,
# O U11, O U22, O U33, O U23.
refinement,Al_z,O_x,Al_U11,Al_U33,O_U11,O_U22,O_U33,O_U23
IAMSY,35220(1),30631(3),236(5),252(6),265(5),285(2),313(7),66(3)
MUSY,35220(1),30627(2),242(2),246(3),265(3),288(3),310(4),66(2)
IAMLSF,35218(2),30617(9),257(8),261(10),305(13),329(16),333(15),68(12)
MULSF,35218(1),30625(5),259(3),276(5),292(7),325(9),334(8),79(7)
"""

# J. Lewis, D. Schwarzenbach and H. D. Flack, Acta Cryst. A38 (1982) 733,
# Table 3.
lewis = """\
# Lewis, Schwarzenbach and Flack, Acta Cryst. A38 (1982) 733, Table 3,
# refinement f2 (anisotropic extinction): Al2O3 at room temperature (not
# given in K). Cell a = 4.7602(4), c = 12.9933(17) Aa. Al at 0,0,z, O at
# x,0,1/4, with U12 = U11/2 (Al), U12 = U22/2 and U23 = 2 U13 (O) not printed.
# Columns: site, coordinate, U11, U22, U33, U13 (Aa^2), esd in brackets.
site,coordinate,U11,U22,U33,U13
Al,0.35216(1),0.00279(3),,0.00296(3),
O,0.30624(4),0.00327(3),0.00341(3),0.00365(3),0.00047(2)
"""

# D. A. Ditmars et al., J. Res. Natl. Bur. Stand. 87 (1982) 159, Table 2.
ditmars = """\
# Ditmars, Ishihara, Chang, Bernstein and West, J. Res. Natl. Bur. Stand. 87
# (1982) 159, Table 2 (pp. 160-161): heat capacity of SRM 720 synthetic
# sapphire, 10 to 1020K (IPTS-68), per mol Al2O3 (101.9613 g). Accuracy
# (p. 159): better than 0.1% at 100 to 350K, about 1% near 50K, 10% near
# 10K. The last digit is printed as a subscript, those of 90, 240, 250 and
# 640K were settled with the smoothing functions of the paper.
# Columns: T (K), Cp (J/(K mol)).
T,Cp
10,0.0091
15,0.0307
20,0.0732
25,0.146
30,0.265
35,0.443
40,0.697
45,1.046
50,1.506
60,2.793
70,4.592
80,6.901
90,9.678
100,12.855
110,16.347
120,20.07
130,23.95
140,27.93
150,31.95
160,35.95
170,39.90
180,43.75
190,47.50
200,51.12
210,54.61
220,57.95
230,61.14
240,64.18
250,67.08
260,69.82
270,72.42
273.15,73.21
280,74.87
290,77.20
298.15,79.01
300,79.41
310,81.51
320,83.49
330,85.37
340,87.16
350,88.84
360,90.45
370,91.97
380,93.41
390,94.78
400,96.08
410,97.32
420,98.50
430,99.62
440,100.69
450,101.71
460,102.68
470,103.60
480,104.48
490,105.33
500,106.13
510,106.90
520,107.64
530,108.35
540,109.02
550,109.67
560,110.29
570,110.89
580,111.46
590,112.02
600,112.55
610,113.06
620,113.55
630,114.02
640,114.48
650,114.92
660,115.35
670,115.76
680,116.16
690,116.55
700,116.92
720,117.64
740,118.32
760,118.96
780,119.56
800,120.14
820,120.69
840,121.21
860,121.71
880,122.20
900,122.66
920,123.11
940,123.55
960,123.97
980,124.37
1000,124.77
1020,125.16
"""

# H. Schober, D. Strauch and B. Dorner, Z. Phys. B 92 (1993) 273, Tables
# 5 to 10.
schober = """\
# Schober, Strauch and Dorner, Z. Phys. B 92 (1993) 273, Tables 5 to 11
# (pp. 282-283): phonon frequencies (THz) of sapphire measured at 20K by
# inelastic neutron scattering. q in rhombohedral reciprocal indices (Bravais
# vectors of their Table 1, a1 = (2.3811,-1.3747,4.3286) Aa and the others by
# the 3-fold axis): Gamma-Z [x,x,x] (Tables 5-7: Lambda1, Lambda2, Lambda3),
# Gamma-A [0,x,0] (Tables 8, 9: Sigma1, Sigma2), Gamma-D [x,0,x] (Tables 10,
# 11: Sigma'1, Sigma'2), the representations of their Table 2.
# Error 0.3 THz unless given in brackets (err, THz). All values of the
# tables are here.
# Columns: table, representation, xi, branch, frequency (THz), error (THz).
table,rep,xi,branch,nu,err
5,Lambda1,0.05,1,1.37,0.1
5,Lambda1,0.10,1,2.78,0.2
5,Lambda1,0.10,2,12.27,0.3
5,Lambda1,0.10,3,15.09,0.3
5,Lambda1,0.10,4,19.60,0.4
5,Lambda1,0.10,5,26.21,0.4
5,Lambda1,0.15,1,4.05,0.2
5,Lambda1,0.15,2,12.04,0.3
5,Lambda1,0.15,3,15.13,0.3
5,Lambda1,0.20,1,5.38,0.2
5,Lambda1,0.20,2,11.97,0.3
5,Lambda1,0.20,3,15.25,0.3
5,Lambda1,0.20,4,19.74,0.4
5,Lambda1,0.20,5,26.21,0.3
5,Lambda1,0.25,1,6.36,0.2
5,Lambda1,0.25,2,11.70,0.3
5,Lambda1,0.25,3,15.42,0.3
5,Lambda1,0.30,1,7.58,0.3
5,Lambda1,0.30,2,11.56,0.3
5,Lambda1,0.30,3,15.48,0.3
5,Lambda1,0.30,4,20.23,0.5
5,Lambda1,0.30,5,25.78,0.3
5,Lambda1,0.35,1,8.48,0.3
5,Lambda1,0.35,2,11.25,0.3
5,Lambda1,0.35,3,15.79,0.3
5,Lambda1,0.40,1,9.35,0.3
5,Lambda1,0.40,2,11.45,0.3
5,Lambda1,0.40,3,15.80,0.3
5,Lambda1,0.40,4,20.58,0.4
5,Lambda1,0.40,5,25.45,0.3
5,Lambda1,0.45,2,11.60,0.3
5,Lambda1,0.45,3,16.02,0.3
5,Lambda1,0.50,1,9.93,0.3
5,Lambda1,0.50,2,12.00,0.3
5,Lambda1,0.50,3,15.98,0.3
5,Lambda1,0.50,4,20.40,0.4
5,Lambda1,0.50,5,25.05,0.3
6,Lambda2,0.05,2,15.84,0.3
6,Lambda2,0.10,1,9.29,0.3
6,Lambda2,0.10,2,15.74,0.3
6,Lambda2,0.10,3,17.51,0.4
6,Lambda2,0.10,4,20.59,0.4
6,Lambda2,0.10,5,22.71,0.3
6,Lambda2,0.15,2,15.52,0.3
6,Lambda2,0.15,3,17.44,0.4
6,Lambda2,0.20,1,9.33,0.3
6,Lambda2,0.20,2,15.17,0.3
6,Lambda2,0.20,3,17.57,0.4
6,Lambda2,0.20,4,20.30,0.4
6,Lambda2,0.20,5,23.25,0.3
6,Lambda2,0.25,2,14.81,0.3
6,Lambda2,0.25,3,17.26,0.4
6,Lambda2,0.30,1,9.43,0.3
6,Lambda2,0.30,2,14.22,0.3
6,Lambda2,0.30,3,17.10,0.4
6,Lambda2,0.30,4,20.20,0.4
6,Lambda2,0.30,5,24.00,0.3
6,Lambda2,0.35,2,13.74,0.3
6,Lambda2,0.35,3,17.08,0.4
6,Lambda2,0.40,1,9.67,0.3
6,Lambda2,0.40,2,13.24,0.3
6,Lambda2,0.40,3,16.61,0.4
6,Lambda2,0.40,4,20.16,0.4
6,Lambda2,0.40,5,24.57,0.3
6,Lambda2,0.45,2,12.49,0.3
6,Lambda2,0.45,3,16.43,0.4
7,Lambda3,0.05,1,0.93,0.1
7,Lambda3,0.05,2,11.02,0.3
7,Lambda3,0.05,3,11.45,0.3
7,Lambda3,0.05,4,12.97,0.3
7,Lambda3,0.05,5,13.14,0.3
7,Lambda3,0.05,6,13.59,0.3
7,Lambda3,0.05,9,19.01,0.3
7,Lambda3,0.05,10,22.49,0.3
7,Lambda3,0.10,1,1.68,0.2
7,Lambda3,0.10,2,10.72,0.3
7,Lambda3,0.10,3,11.54,0.3
7,Lambda3,0.10,4,12.45,0.3
7,Lambda3,0.10,5,13.40,0.3
7,Lambda3,0.10,6,14.10,0.3
7,Lambda3,0.10,7,17.06,0.3
7,Lambda3,0.10,8,17.09,0.3
7,Lambda3,0.10,9,19.01,0.3
7,Lambda3,0.10,10,22.35,0.3
7,Lambda3,0.15,1,2.31,0.2
7,Lambda3,0.15,2,10.38,0.3
7,Lambda3,0.15,3,11.92,0.3
7,Lambda3,0.15,4,12.62,0.3
7,Lambda3,0.15,6,13.96,0.4
7,Lambda3,0.15,9,19.45,0.3
7,Lambda3,0.15,10,22.27,0.3
7,Lambda3,0.20,1,3.06,0.3
7,Lambda3,0.20,2,9.95,0.3
7,Lambda3,0.20,3,11.84,0.3
7,Lambda3,0.20,4,12.59,0.3
7,Lambda3,0.20,5,13.96,0.3
7,Lambda3,0.20,6,14.54,0.4
7,Lambda3,0.20,7,16.89,0.5
7,Lambda3,0.20,8,17.05,0.3
7,Lambda3,0.20,9,19.26,0.3
7,Lambda3,0.20,10,22.18,0.3
7,Lambda3,0.25,1,3.65,0.3
7,Lambda3,0.25,2,9.49,0.3
7,Lambda3,0.25,3,12.05,0.3
7,Lambda3,0.25,4,12.42,0.3
7,Lambda3,0.25,5,14.26,0.3
7,Lambda3,0.25,6,14.31,0.4
7,Lambda3,0.25,7,16.44,0.5
7,Lambda3,0.25,9,19.52,0.3
7,Lambda3,0.25,10,21.96,0.3
7,Lambda3,0.30,1,4.39,0.3
7,Lambda3,0.30,2,9.04,0.3
7,Lambda3,0.30,3,12.05,0.3
7,Lambda3,0.30,4,12.60,0.3
7,Lambda3,0.30,5,14.31,0.3
7,Lambda3,0.30,6,14.75,0.4
7,Lambda3,0.30,7,16.63,0.4
7,Lambda3,0.30,9,19.76,0.3
7,Lambda3,0.30,10,21.81,0.3
7,Lambda3,0.35,1,4.98,0.3
7,Lambda3,0.35,3,12.20,0.3
7,Lambda3,0.35,4,12.51,0.3
7,Lambda3,0.35,5,14.68,0.3
7,Lambda3,0.35,9,19.99,0.3
7,Lambda3,0.35,10,21.58,0.3
7,Lambda3,0.40,1,5.66,0.3
7,Lambda3,0.40,2,8.05,0.3
7,Lambda3,0.40,3,12.21,0.3
7,Lambda3,0.40,4,12.49,0.3
7,Lambda3,0.40,5,14.71,0.4
7,Lambda3,0.40,7,16.50,0.4
7,Lambda3,0.40,8,16.56,0.3
7,Lambda3,0.40,9,20.23,0.3
7,Lambda3,0.40,10,21.40,0.3
7,Lambda3,0.45,1,6.28,0.3
7,Lambda3,0.45,2,7.44,0.3
7,Lambda3,0.45,3,12.05,0.3
7,Lambda3,0.45,4,12.60,0.3
7,Lambda3,0.45,5,14.75,0.4
7,Lambda3,0.45,9,20.58,0.3
7,Lambda3,0.45,10,21.09,0.3
7,Lambda3,0.50,1,6.89,0.3
7,Lambda3,0.50,3,12.21,0.3
7,Lambda3,0.50,5,14.84,0.4
7,Lambda3,0.50,7,16.37,0.4
7,Lambda3,0.50,9,20.82,0.3
8,Sigma1,0.05,1,0.83,0.1
8,Sigma1,0.05,2,1.24,0.1
8,Sigma1,0.05,4,11.18,0.3
8,Sigma1,0.05,7,13.34,0.3
8,Sigma1,0.10,1,1.58,0.2
8,Sigma1,0.10,2,3.11,0.3
8,Sigma1,0.10,3,11.03,0.3
8,Sigma1,0.10,4,11.39,0.3
8,Sigma1,0.10,5,11.99,0.5
8,Sigma1,0.10,7,13.00,0.3
8,Sigma1,0.10,8,14.10,0.3
8,Sigma1,0.10,9,14.63,0.3
8,Sigma1,0.10,10,17.21,0.3
8,Sigma1,0.10,11,17.25,0.3
8,Sigma1,0.10,12,18.49,0.3
8,Sigma1,0.10,13,19.40,0.3
8,Sigma1,0.10,14,22.47,0.3
8,Sigma1,0.10,15,26.33,0.3
8,Sigma1,0.15,1,2.38,0.2
8,Sigma1,0.15,2,4.42,0.3
8,Sigma1,0.20,1,3.10,0.3
8,Sigma1,0.20,2,5.72,0.3
8,Sigma1,0.20,3,10.18,0.3
8,Sigma1,0.20,4,11.22,0.3
8,Sigma1,0.20,5,11.67,0.3
8,Sigma1,0.20,6,12.60,0.4
8,Sigma1,0.20,7,13.17,0.3
8,Sigma1,0.20,8,14.04,0.3
8,Sigma1,0.20,9,15.05,0.3
8,Sigma1,0.20,10,17.11,0.4
8,Sigma1,0.20,11,17.58,0.3
8,Sigma1,0.20,12,18.17,0.3
8,Sigma1,0.20,13,19.68,0.3
8,Sigma1,0.20,14,22.59,0.3
8,Sigma1,0.20,15,26.04,0.3
8,Sigma1,0.25,1,3.81,0.3
8,Sigma1,0.25,2,7.00,0.3
8,Sigma1,0.25,3,9.85,0.3
8,Sigma1,0.30,1,4.49,0.3
8,Sigma1,0.30,2,8.20,0.3
8,Sigma1,0.30,3,9.60,0.3
8,Sigma1,0.30,4,10.82,0.3
8,Sigma1,0.30,5,11.43,0.3
8,Sigma1,0.30,6,12.58,0.4
8,Sigma1,0.30,7,13.01,0.3
8,Sigma1,0.30,8,14.21,0.3
8,Sigma1,0.30,9,15.71,0.3
8,Sigma1,0.30,10,16.78,0.5
8,Sigma1,0.30,11,17.34,0.3
8,Sigma1,0.30,12,18.52,0.3
8,Sigma1,0.30,13,20.06,0.3
8,Sigma1,0.30,14,22.63,0.3
8,Sigma1,0.30,15,25.58,0.3
8,Sigma1,0.35,1,5.16,0.3
8,Sigma1,0.35,2,8.86,0.3
8,Sigma1,0.35,3,9.51,0.3
8,Sigma1,0.40,1,5.80,0.3
8,Sigma1,0.40,2,8.36,0.3
8,Sigma1,0.40,3,9.80,0.3
8,Sigma1,0.40,4,10.79,0.3
8,Sigma1,0.40,5,11.30,0.5
8,Sigma1,0.40,6,12.92,0.3
8,Sigma1,0.40,7,12.95,0.3
8,Sigma1,0.40,8,14.38,0.3
8,Sigma1,0.40,9,15.93,0.3
8,Sigma1,0.40,11,17.17,0.3
8,Sigma1,0.40,12,18.75,0.3
8,Sigma1,0.40,13,20.00,0.3
8,Sigma1,0.40,14,22.67,0.3
8,Sigma1,0.40,15,25.01,0.3
8,Sigma1,0.45,1,6.38,0.3
8,Sigma1,0.45,2,7.82,0.3
8,Sigma1,0.45,3,9.88,0.3
8,Sigma1,0.45,4,11.03,0.3
8,Sigma1,0.45,5,11.79,0.3
8,Sigma1,0.50,1,6.94,0.3
8,Sigma1,0.50,2,7.39,0.3
8,Sigma1,0.50,3,9.19,0.3
8,Sigma1,0.50,4,11.18,0.3
8,Sigma1,0.50,5,12.17,0.3
8,Sigma1,0.50,6,13.45,0.4
8,Sigma1,0.50,7,13.76,0.3
8,Sigma1,0.50,8,14.60,0.3
8,Sigma1,0.50,9,15.97,0.3
8,Sigma1,0.50,11,17.48,0.3
8,Sigma1,0.50,12,18.97,0.3
8,Sigma1,0.50,13,20.03,0.3
8,Sigma1,0.50,14,22.67,0.3
8,Sigma1,0.50,15,24.28,0.3
9,Sigma2,0.05,2,9.17,0.3
9,Sigma2,0.05,4,11.37,0.3
9,Sigma2,0.05,6,13.26,0.3
9,Sigma2,0.05,7,14.30,0.3
9,Sigma2,0.10,1,1.54,0.2
9,Sigma2,0.10,2,9.08,0.3
9,Sigma2,0.10,3,10.64,0.4
9,Sigma2,0.10,4,11.28,0.3
9,Sigma2,0.10,5,12.83,0.3
9,Sigma2,0.10,6,13.67,0.3
9,Sigma2,0.10,7,14.71,0.3
9,Sigma2,0.10,8,15.77,0.3
9,Sigma2,0.10,9,17.07,0.3
9,Sigma2,0.10,10,17.30,0.3
9,Sigma2,0.10,11,17.37,0.3
9,Sigma2,0.10,12,19.15,0.3
9,Sigma2,0.10,13,20.66,0.4
9,Sigma2,0.10,14,22.27,0.3
9,Sigma2,0.10,15,22.39,0.3
9,Sigma2,0.15,1,2.31,0.3
9,Sigma2,0.15,2,8.94,0.3
9,Sigma2,0.20,1,3.11,0.3
9,Sigma2,0.20,2,8.75,0.3
9,Sigma2,0.20,3,9.75,0.3
9,Sigma2,0.20,4,11.25,0.3
9,Sigma2,0.20,5,12.62,0.3
9,Sigma2,0.20,6,14.11,0.3
9,Sigma2,0.20,7,14.56,0.3
9,Sigma2,0.20,8,15.80,0.3
9,Sigma2,0.20,9,16.44,0.3
9,Sigma2,0.20,10,16.95,0.3
9,Sigma2,0.20,11,17.57,0.3
9,Sigma2,0.20,12,19.25,0.3
9,Sigma2,0.20,13,20.46,0.4
9,Sigma2,0.20,14,22.30,0.3
9,Sigma2,0.20,15,22.67,0.3
9,Sigma2,0.25,1,3.80,0.3
9,Sigma2,0.25,2,8.54,0.3
9,Sigma2,0.25,3,9.54,0.3
9,Sigma2,0.30,1,4.54,0.3
9,Sigma2,0.30,2,8.37,0.3
9,Sigma2,0.30,3,9.24,0.3
9,Sigma2,0.30,4,11.18,0.3
9,Sigma2,0.30,5,12.36,0.3
9,Sigma2,0.30,6,14.32,0.3
9,Sigma2,0.30,7,14.49,0.3
9,Sigma2,0.30,8,15.81,0.3
9,Sigma2,0.30,9,15.91,0.3
9,Sigma2,0.30,10,16.73,0.5
9,Sigma2,0.30,11,17.33,0.3
9,Sigma2,0.30,12,19.27,0.3
9,Sigma2,0.30,13,20.10,0.4
9,Sigma2,0.30,14,22.30,0.3
9,Sigma2,0.30,15,23.01,0.3
9,Sigma2,0.35,1,5.21,0.3
9,Sigma2,0.35,2,8.22,0.3
9,Sigma2,0.40,1,5.84,0.3
9,Sigma2,0.40,2,7.88,0.3
9,Sigma2,0.40,3,8.69,0.4
9,Sigma2,0.40,4,11.08,0.3
9,Sigma2,0.40,5,12.49,0.3
9,Sigma2,0.40,6,13.89,0.3
9,Sigma2,0.40,7,14.24,0.3
9,Sigma2,0.40,8,14.87,0.3
9,Sigma2,0.40,9,15.95,0.3
9,Sigma2,0.40,10,16.21,0.3
9,Sigma2,0.40,11,17.43,0.3
9,Sigma2,0.40,12,19.17,0.3
9,Sigma2,0.40,13,19.97,0.3
9,Sigma2,0.40,14,22.56,0.3
9,Sigma2,0.40,15,23.77,0.3
9,Sigma2,0.45,1,6.45,0.3
9,Sigma2,0.45,2,7.49,0.3
10,Sigma'1,0.05,1,1.17,0.1
10,Sigma'1,0.05,2,1.74,0.2
10,Sigma'1,0.05,3,11.01,0.3
10,Sigma'1,0.05,4,11.51,0.3
10,Sigma'1,0.05,11,17.32,0.3
10,Sigma'1,0.05,12,18.38,0.3
10,Sigma'1,0.05,13,19.46,0.3
10,Sigma'1,0.05,14,22.65,0.3
10,Sigma'1,0.10,1,2.18,0.2
10,Sigma'1,0.10,2,3.23,0.3
10,Sigma'1,0.10,4,11.53,0.3
10,Sigma'1,0.10,11,17.37,0.3
10,Sigma'1,0.10,12,18.26,0.5
10,Sigma'1,0.10,13,19.60,0.3
10,Sigma'1,0.10,14,22.59,0.3
10,Sigma'1,0.10,15,26.71,0.3
10,Sigma'1,0.15,1,3.00,0.3
10,Sigma'1,0.15,2,4.68,0.3
10,Sigma'1,0.15,4,11.53,0.3
10,Sigma'1,0.15,11,17.11,0.3
10,Sigma'1,0.15,12,18.07,0.5
10,Sigma'1,0.15,13,19.68,0.3
10,Sigma'1,0.20,1,3.93,0.3
10,Sigma'1,0.20,2,6.01,0.3
10,Sigma'1,0.20,4,11.50,0.3
10,Sigma'1,0.20,11,17.60,0.3
10,Sigma'1,0.20,12,18.09,0.3
10,Sigma'1,0.20,13,20.14,0.3
10,Sigma'1,0.20,14,22.58,0.3
10,Sigma'1,0.20,15,26.41,0.3
10,Sigma'1,0.25,1,4.73,0.3
10,Sigma'1,0.25,2,7.28,0.3
10,Sigma'1,0.25,3,9.74,0.3
10,Sigma'1,0.25,4,11.46,0.3
10,Sigma'1,0.25,12,18.46,0.3
10,Sigma'1,0.25,13,20.32,0.3
10,Sigma'1,0.25,14,22.36,0.3
10,Sigma'1,0.30,1,5.47,0.3
10,Sigma'1,0.30,2,8.35,0.3
10,Sigma'1,0.30,3,9.24,0.3
10,Sigma'1,0.30,4,11.39,0.3
10,Sigma'1,0.30,11,18.05,0.3
10,Sigma'1,0.30,12,18.83,0.3
10,Sigma'1,0.30,13,20.48,0.3
10,Sigma'1,0.30,14,22.38,0.3
10,Sigma'1,0.30,15,25.69,0.3
10,Sigma'1,0.35,1,6.05,0.3
10,Sigma'1,0.35,2,8.47,0.3
10,Sigma'1,0.35,3,9.73,0.3
10,Sigma'1,0.35,4,11.17,0.3
10,Sigma'1,0.35,5,11.31,0.3
10,Sigma'1,0.35,13,20.73,0.3
10,Sigma'1,0.35,14,22.36,0.3
10,Sigma'1,0.40,1,6.45,0.3
10,Sigma'1,0.40,3,10.37,0.3
10,Sigma'1,0.40,4,10.82,0.3
10,Sigma'1,0.40,5,11.22,0.3
10,Sigma'1,0.40,10,16.39,0.3
10,Sigma'1,0.40,11,17.96,0.3
10,Sigma'1,0.40,12,19.13,0.3
10,Sigma'1,0.40,13,21.03,0.3
10,Sigma'1,0.40,14,22.74,0.3
10,Sigma'1,0.40,15,25.08,0.3
10,Sigma'1,0.45,1,6.66,0.3
10,Sigma'1,0.45,3,10.58,0.3
10,Sigma'1,0.45,4,10.91,0.3
10,Sigma'1,0.45,5,11.43,0.3
10,Sigma'1,0.50,1,6.74,0.3
10,Sigma'1,0.50,10,16.30,0.3
10,Sigma'1,0.50,12,19.25,0.3
10,Sigma'1,0.50,14,23.05,0.3
10,Sigma'1,0.50,15,24.30,0.3
11,Sigma'2,0.05,2,9.13,0.3
11,Sigma'2,0.05,3,11.24,0.3
11,Sigma'2,0.05,13,20.66,0.3
11,Sigma'2,0.10,2,9.06,0.3
11,Sigma'2,0.10,3,10.99,0.3
11,Sigma'2,0.10,7,13.88,0.3
11,Sigma'2,0.10,8,15.66,0.3
11,Sigma'2,0.10,11,17.36,0.3
11,Sigma'2,0.10,12,19.34,0.4
11,Sigma'2,0.10,13,20.44,0.3
11,Sigma'2,0.10,14,22.59,0.3
11,Sigma'2,0.10,15,22.93,0.3
11,Sigma'2,0.15,2,8.93,0.3
11,Sigma'2,0.15,3,10.80,0.3
11,Sigma'2,0.20,2,8.83,0.3
11,Sigma'2,0.20,3,10.70,0.3
11,Sigma'2,0.20,7,14.14,0.3
11,Sigma'2,0.20,8,15.41,0.3
11,Sigma'2,0.20,9,16.08,0.3
11,Sigma'2,0.20,11,17.93,0.4
11,Sigma'2,0.20,12,19.11,0.4
11,Sigma'2,0.20,13,20.36,0.3
11,Sigma'2,0.20,14,22.64,0.3
11,Sigma'2,0.20,15,23.05,0.3
11,Sigma'2,0.25,2,8.76,0.3
11,Sigma'2,0.25,3,10.67,0.3
11,Sigma'2,0.25,14,22.41,0.5
11,Sigma'2,0.30,2,8.75,0.3
11,Sigma'2,0.30,3,10.31,0.3
11,Sigma'2,0.30,9,15.89,0.3
11,Sigma'2,0.30,12,19.19,0.3
11,Sigma'2,0.30,13,20.07,0.3
11,Sigma'2,0.30,14,22.66,0.3
11,Sigma'2,0.30,15,22.84,0.4
11,Sigma'2,0.35,2,8.81,0.3
11,Sigma'2,0.35,3,10.21,0.3
11,Sigma'2,0.40,2,8.89,0.3
11,Sigma'2,0.40,3,10.28,0.3
11,Sigma'2,0.40,9,16.43,0.3
11,Sigma'2,0.40,11,18.88,0.4
11,Sigma'2,0.40,12,19.66,0.3
11,Sigma'2,0.40,13,20.10,0.3
11,Sigma'2,0.40,14,22.65,0.3
11,Sigma'2,0.45,2,9.10,0.3
11,Sigma'2,0.45,3,10.40,0.3
11,Sigma'2,0.50,3,10.60,0.3
11,Sigma'2,0.50,9,16.53,0.3
11,Sigma'2,0.50,11,18.80,0.3
11,Sigma'2,0.50,12,19.80,0.3
11,Sigma'2,0.50,13,20.00,0.3
11,Sigma'2,0.50,14,22.76,0.3
"""

def tables( p ):
    # The tables above, with their provenance.
    for fn, text, doi, origin in (
            ( 'kirfel1990_table6.csv', kirfel, '10.1107/S0108767389012596',
              'A. Kirfel and K. Eichhorn, Acta Cryst. A46 (1990) 271' ),
            ( 'lewis1982_table3.csv', lewis, '10.1107/S0567739482001478',
              'J. Lewis, D. Schwarzenbach and H. D. Flack, Acta Cryst. A38 '
              '(1982) 733' ),
            ( 'ditmars1982_table2.csv', ditmars, '10.6028/jres.087.012',
              'D. A. Ditmars, S. Ishihara, S. S. Chang, G. Bernstein and '
              'E. D. West, J. Res. Natl. Bur. Stand. 87 (1982) 159' ),
            ( 'schober1993_tables5-11.csv', schober, '10.1007/BF01308745',
              'H. Schober, D. Strauch and B. Dorner, Z. Phys. B 92 (1993) '
              '273' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    # keep the entry of the note written by ncdataprep mpsearch:
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Al2O3_sg167_Corundum.ncmat' )
    for c, note in (
            ( 9007498, 'Kirfel and Eichhorn 1990, their refit of the data of '
              'Lewis et al. (MULSF), structure of the file' ),
            ( 9007496, 'Lewis et al. 1982, compared' ),
            ( 9007634, 'Ishizawa et al. 1980, 300K, compared' ),
            ( 9007635, 'Ishizawa et al. 1980, 2170K, compared' ),
            ( 1000032, 'Lutterotti and Scardi 1990, powder, compared' ),
            ( 2300375, 'compared' ), ( 2300448, 'compared' ),
            ( 2101056, 'compared' ), ( 9008081, 'compared' ) ):
        fetch.cod_cif( p, c, note = note )
    fetch.mp_cif( p, 1143, note = 'DFT' )
    fetch.phonondb( p, 1143, '085cd23e-52cd-43fa-8d44-27371dcc82d5',
                    note = 'VDOS and uij candidate' )
    fetch.mp_force_constants( p, 1143, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell, compared' ) )
    fetch.janaf( p, 'Al-096', note = 'alpha-Al2O3' )
    fetch.exfor( p, [ '13761006', '14302002', '31743002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
