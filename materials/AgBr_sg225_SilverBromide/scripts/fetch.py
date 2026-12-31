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
# structures compared (and of the measured displacements), the phonons of
# phonondb (its NIMS entry, and its files of 2018-04-17, from which the VDOS
# curves of NCrystal 4.4.6 were made, as kept by the WMD group) and of the
# Materials Project (VDOS candidates), total cross sections of the elements
# in EXFOR (no AgBr data there, see README.md), and the values transcribed
# from tables of publications. The Materials Project files need an API key:
# without one, earlier copies and their provenance are kept.

import os

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

TABLES = {
    'buhrer1975_table2_agbr.csv' : ( '10.1002/pssb.2220680235', (
        'W. Buhrer, phys. stat. sol. (b) 68 (1975) 739' ), '''\
# Buhrer, phys. stat. sol. (b) 68 (1975) 739, Table 2a (p. 742, 80 K) and
# Table 2b (p. 743, 295 K): phonon energies of AgBr (meV) measured by
# coherent inelastic neutron scattering (triple axis) on a single crystal,
# with the statistical error of the fitted peak printed after +-, along
# Delta (xi00), Lambda (xixixi), Sigma (xixi0) and Z (1xi0), xi in units of
# 2pi/a0, and at Gamma. Branch names as printed (columns LO, LA, TO1, TA1,
# TO2, TA2): the modes are labelled by the irreducible representation of the
# wave vector, the upper of each pair optic and the lower acoustic whatever
# the polarisation (p. 741). One line per printed value, in the printed
# order. At 80 K, Z xi=0.7, LO is printed "12 4" (decimal point missing),
# read as 12.4. The peaks near L (Lambda, xi 0.45 to 0.5) were corrected for
# the resolution (p. 747).
T_K,direction,xi,branch,energy_meV,err_meV
80,Gamma,0.0,TO1,10.7,0.2
80,Delta,0.1,LO,17.4,0.3
80,Delta,0.1,TO1,10.7,0.2
80,Delta,0.2,LO,16.4,0.2
80,Delta,0.2,LA,4.5,0.2
80,Delta,0.2,TO1,10.5,0.2
80,Delta,0.3,LA,6.9,0.2
80,Delta,0.4,LO,16.2,0.3
80,Delta,0.4,LA,9.0,0.2
80,Delta,0.4,TO1,11.1,0.2
80,Delta,0.5,LA,10.7,0.4
80,Delta,0.6,LO,14.8,0.4
80,Delta,0.6,LA,10.8,0.4
80,Delta,0.6,TO1,12.7,0.2
80,Delta,0.6,TA1,3.3,0.2
80,Delta,0.7,LO,15.1,0.2
80,Delta,0.7,LA,8.1,0.2
80,Delta,0.8,LO,16.0,0.2
80,Delta,0.8,LA,7.1,0.2
80,Delta,0.8,TO1,13.0,0.3
80,Delta,0.8,TA1,3.9,0.2
80,Delta,0.9,LO,16.7,0.2
80,Delta,0.9,LA,6.3,0.2
80,Delta,1.0,LO,16.8,0.3
80,Delta,1.0,LA,6.0,0.2
80,Delta,1.0,TO1,13.5,0.3
80,Delta,1.0,TA1,4.1,0.2
80,Lambda,0.1,LO,16.6,0.2
80,Lambda,0.1,LA,4.6,0.2
80,Lambda,0.1,TO1,10.5,0.2
80,Lambda,0.15,LA,6.4,0.2
80,Lambda,0.2,LO,16.1,0.4
80,Lambda,0.2,TO1,9.8,0.2
80,Lambda,0.2,TA1,2.9,0.2
80,Lambda,0.25,TA1,4.1,0.2
80,Lambda,0.3,LO,16.4,0.2
80,Lambda,0.3,LA,10.0,0.2
80,Lambda,0.3,TO1,9.5,0.2
80,Lambda,0.3,TA1,4.9,0.2
80,Lambda,0.35,TO1,8.7,0.2
80,Lambda,0.35,TA1,5.4,0.2
80,Lambda,0.4,LO,16.6,0.4
80,Lambda,0.4,LA,11.5,0.2
80,Lambda,0.4,TO1,8.5,0.3
80,Lambda,0.4,TA1,5.9,0.2
80,Lambda,0.45,TO1,7.7,0.2
80,Lambda,0.45,TA1,6.2,0.2
80,Lambda,0.475,TO1,7.6,0.3
80,Lambda,0.475,TA1,6.3,0.2
80,Lambda,0.5,LO,17.0,0.2
80,Lambda,0.5,LA,12.1,0.2
80,Lambda,0.5,TA1,6.3,0.3
80,Sigma,0.2,LA,6.0,0.2
80,Sigma,0.2,TO1,11.3,0.2
80,Sigma,0.3,LA,8.4,0.2
80,Sigma,0.3,TA2,4.2,0.2
80,Sigma,0.4,LO,15.7,0.2
80,Sigma,0.4,LA,10.2,0.2
80,Sigma,0.4,TO1,12.6,0.2
80,Sigma,0.4,TA1,3.8,0.2
80,Sigma,0.4,TA2,5.4,0.2
80,Sigma,0.5,LA,11.2,0.4
80,Sigma,0.5,TO2,8.0,0.2
80,Sigma,0.6,LO,15.4,0.3
80,Sigma,0.6,LA,10.0,0.3
80,Sigma,0.6,TO1,15.3,0.3
80,Sigma,0.6,TA1,4.9,0.2
80,Sigma,0.6,TO2,9.2,0.2
80,Sigma,0.7,LO,15.1,0.3
80,Sigma,0.7,LA,10.0,0.3
80,Sigma,0.8,LO,14.4,0.3
80,Sigma,0.8,LA,7.0,0.2
80,Sigma,0.8,TO1,15.8,0.3
80,Sigma,0.8,TA1,5.4,0.2
80,Sigma,0.8,TO2,12.7,0.2
80,Sigma,0.9,LO,13.9,0.2
80,Sigma,0.9,LA,4.8,0.2
80,Z,0.1,LA,4.3,0.2
80,Z,0.2,LA,5.7,0.2
80,Z,0.2,TO1,16.1,0.2
80,Z,0.3,LA,7.2,0.2
80,Z,0.4,LA,9.1,0.2
80,Z,0.4,TO1,15.5,0.2
80,Z,0.5,LO,12.2,0.4
80,Z,0.5,LA,9.6,0.4
80,Z,0.5,TO1,15.1,0.2
80,Z,0.5,TA1,4.8,0.2
80,Z,0.6,TO1,14.4,0.3
80,Z,0.7,LO,12.4,0.5
80,Z,0.8,LO,13.1,0.3
80,Z,0.8,TO1,13.7,0.3
80,Z,0.9,LO,14.0,0.2
295,Gamma,0.0,TO1,9.4,0.3
295,Delta,0.2,LA,4.8,0.3
295,Delta,0.2,TO1,9.8,0.2
295,Delta,0.4,LA,7.3,0.2
295,Delta,0.4,TO1,10.2,0.2
295,Delta,0.4,TA1,2.5,0.2
295,Delta,0.6,TO1,10.8,0.3
295,Delta,0.6,TA1,3.1,0.2
295,Delta,0.7,LA,8.0,0.2
295,Delta,0.8,LA,6.5,0.2
295,Delta,0.8,TA1,3.4,0.2
295,Delta,0.9,LA,5.4,0.2
295,Delta,1.0,LA,5.1,0.2
295,Delta,1.0,TO1,11.9,0.4
295,Delta,1.0,TA1,3.5,0.2
295,Sigma,0.2,TO1,9.6,0.4
295,Sigma,0.4,TO1,10.9,0.3
295,Sigma,0.4,TA1,3.4,0.1
295,Sigma,0.6,TA1,4.3,0.1
295,Sigma,0.8,TA1,5.1,0.1
295,Sigma,0.9,LA,3.9,0.2
295,Lambda,0.1,LA,2.9,0.2
295,Lambda,0.1,TO1,9.3,0.5
295,Lambda,0.2,LA,6.1,0.2
295,Lambda,0.2,TO1,8.2,0.3
295,Lambda,0.2,TA1,2.6,0.2
295,Lambda,0.3,LO,15.9,0.5
295,Lambda,0.3,LA,9.0,0.2
295,Lambda,0.3,TO1,6.9,0.3
295,Lambda,0.3,TA1,3.8,0.2
295,Lambda,0.4,LO,16.4,0.4
295,Lambda,0.4,LA,11.1,0.2
295,Lambda,0.4,TO1,6.4,0.3
295,Lambda,0.4,TA1,4.9,0.2
295,Lambda,0.45,LO,15.8,0.4
295,Lambda,0.45,TO1,6.4,0.3
295,Lambda,0.45,TA1,5.1,0.2
295,Lambda,0.5,LO,16.3,0.5
295,Lambda,0.5,TA1,5.2,0.3
''' ),
    'buhrer1975_table1_agbr.csv' : ( '10.1002/pssb.2220680235', (
        'W. Buhrer, phys. stat. sol. (b) 68 (1975) 739' ), '''\
# Buhrer, phys. stat. sol. (b) 68 (1975) 739, Table 1 (p. 741): lattice
# constant a0 of AgBr (Aa) at the two temperatures of Table 2, quoted from
# Wyckoff, Crystal Structures I (1963). The other rows of the table (quoted
# infrared, elastic, polarisability and scattering length values) are left
# out.
T_K,a0_A
295,5.775
80,5.735
''' ),
    'buhrer1975_table3_agbr.csv' : ( '10.1002/pssb.2220680235', (
        'W. Buhrer, phys. stat. sol. (b) 68 (1975) 739' ), '''\
# Buhrer, phys. stat. sol. (b) 68 (1975) 739, Table 3 (p. 746): parameters
# of the eleven parameter shell model of AgBr (both ions polarisable,
# Ag-Br and Br-Br short range forces, quadrupolar and rotational
# deformability of Ag) fitted at 80 and 295 K, with their errors. Short range
# forces A and B in units of e^2/2v (v the volume of the primitive cell, 1
# Ag, 2 Br), Z in e, electrical polarisabilities alpha in Aa^3, mechanical
# polarisabilities d in e, the quadrupolar (S_G12) and rotational (S_G15)
# terms in e^2/2v. Z to S_G15 are printed once for both temperatures (only
# the short range forces were refitted at 295 K, p. 745) and repeated here.
# A11 and B11 are printed as 0 without error (left empty). E_stand (no unit
# printed, meV by its definition on p. 745) and chi^2 of the fits.
parameter,unit,value_80K,err_80K,value_295K,err_295K
A12,e^2/2v,11.77,0.36,10.69,0.21
B12,e^2/2v,-1.75,0.09,-1.79,0.11
A11,e^2/2v,0,,0,
B11,e^2/2v,0,,0,
A22,e^2/2v,2.51,0.32,1.84,0.52
B22,e^2/2v,-0.21,0.16,-0.07,0.09
Z,e,0.89,0.02,0.89,0.02
alpha1,Aa^3,1.36,0.86,1.36,0.86
d1,e,0.01,0.02,0.01,0.02
alpha2,Aa^3,3.54,0.21,3.54,0.21
d2,e,0.17,0.05,0.17,0.05
S_G12,e^2/2v,0.75,0.67,0.75,0.67
S_G15,e^2/2v,0.56,0.52,0.56,0.52
E_stand,,0.47,,0.61,
chi2,,2.36,,3.70,
''' ),
    'lowndes1969_agbr.csv' : ( '10.1098/rspa.1969.0021', (
        'R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969)'
        ' 473' ), '''\
# Lowndes and Martin, Proc. R. Soc. Lond. A 308 (1969) 473, AgBr: static
# dielectric constant eps0 (Table 2, p. 481, accurate to better than 0.5%),
# transverse optic frequency omega0 (cm^-1) from the transmission minimum of
# thin films (Table 3, p. 482, uncertainty about 0.5%) and eps_inf (Table 6,
# p. 483: at 290 K from refractive indices in the literature, at 2 K marked
# with an asterisk, estimated from the 290 K value and the thermal
# contraction), at 2 K and 290 K.
T_K,eps0,omega_TO_invcm,eps_inf
2,10.60,91.5,4.68
290,12.44,79.5,4.62
''' ),
    'butt1993_table1_agbr.csv' : ( '10.1107/S0108767392006974', (
        'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993)'
        ' 171' ), '''\
# Butt, Bashir and Khan, Acta Cryst. A49 (1993) 171, Table 1 (p. 172), row
# AgBr: recommended temperature factors at room temperature (293 K), Aa^2,
# of the cation, the anion, their mass weighted mean, and the Debye
# temperature (K) from it, no uncertainties printed. Sources [42] (Dorner,
# von der Osten and Buhrer 1976, a lattice dynamical model fitted to phonons
# measured at 85 K) and [115] (Srinivas and Sirdeshmukh 1984, X-ray powder
# diffraction, the mean only).
compound,B_plus,B_minus,B_mean,theta_K
AgBr,2.42,1.89,2.20,128
''' ),
    'dorner1976_table2.csv' : ( '10.1088/0022-3719/9/5/013', (
        'B. Dorner, W. von der Osten and W. Buhrer, J. Phys. C 9 (1976) 723' ),
                                '''\
# Dorner, von der Osten and Buhrer, J. Phys. C 9 (1976) 723, Table 2 (p.
# 727), AgBr columns: least-squares parameters of their shell models I
# (both ions polarisable) and II (Br polarisable), fitted to the frequencies
# at 85 K of their Table 1, and the AgBr model of Fischer 1972 they compare
# with. 1 = Ag, 2 = Br, force constants in e^2/2v (v the volume of the
# primitive cell), alpha in Aa^3, charges in e. S_Gamma12+ and S_Gamma15+:
# the quadrupolar deformation (Gamma12+) and rigid rotation (Gamma15+)
# terms of Ag+. Y: shell charges, K: core-shell force constants. SE:
# standard error of the frequencies, chi^2 per point. Empty: not in the
# model.
parameter,units,model_I,model_II,Fischer1972_AgBr
A12,e^2/2v,11.697,11.615,11.25
B12,e^2/2v,-1.737,-1.906,-1.79
A22,e^2/2v,2.364,2.330,4.07
B22,e^2/2v,-0.195,-0.272,-0.889
Z,e,0.880,0.928,0.96
alpha1,Aa^3,1.996,,
d1,e,-0.04,,
alpha2,Aa^3,5.027,3.497,4.07
d2,e,0.106,0.149,0.211
S_Gamma12+,e^2/2v,1.054,0.581,0.369
S_Gamma15+,e^2/2v,0.229,0.288,0.369
Y1,e,7.94,,
Y2,e,-5.36,-3.88,-3.07
K1,e^2/2v,1543.0,,
K2,e^2/2v,406.0,196.0,103.7
SE,THz,0.06,0.09,
chi^2,,0.14,0.32,
''' ),
    'dorner1976_table1.csv' : ( '10.1088/0022-3719/9/5/013', (
        'B. Dorner, W. von der Osten and W. Buhrer, J. Phys. C 9 (1976) 723' ),
                                '''\
# Dorner, von der Osten and Buhrer, J. Phys. C 9 (1976) 723, Table 1 (pp.
# 725-726): phonon frequencies (THz) of AgBr at 85 K measured by coherent
# inelastic neutron scattering, with the +- value printed (not defined in
# the table), along [xi00], [xixixi], [xixi0] and [1xi0] (xi in units of
# 2pi/a), branch names as printed (along [xixi0] and [1xi0] T1 is polarised
# along [001]), the point label printed in the margin (K printed at xi=0.80).
# One line per printed value (cells printed as a dash left out). The value
# at [1xi0] xi=0.1 T1A has a broken second digit, read as 0.89.
direction,xi,branch,frequency_THz,err_THz,label
xi00,0.00,TO,2.51,0.05,Gamma
xi00,0.00,LO,4.10,0.10,Gamma
xi00,0.10,TO,2.50,0.05,
xi00,0.10,LO,4.10,0.10,
xi00,0.15,LA,0.84,0.05,
xi00,0.20,LA,1.14,0.04,
xi00,0.20,TO,2.57,0.05,
xi00,0.20,LO,3.90,0.08,
xi00,0.30,TA,0.52,0.02,
xi00,0.30,LA,1.67,0.05,
xi00,0.30,LO,3.75,0.08,
xi00,0.35,LA,1.95,0.06,
xi00,0.40,TA,0.64,0.02,
xi00,0.40,LA,2.15,0.05,
xi00,0.40,TO,2.77,0.07,
xi00,0.40,LO,3.53,0.08,
xi00,0.45,LA,2.18,0.06,
xi00,0.45,LO,3.44,0.10,
xi00,0.50,TA,0.73,0.02,Delta
xi00,0.50,LA,2.31,0.06,Delta
xi00,0.50,LO,3.40,0.10,Delta
xi00,0.55,LA,2.36,0.08,
xi00,0.55,LO,3.38,0.07,
xi00,0.60,TA,0.81,0.03,
xi00,0.60,LA,2.29,0.05,
xi00,0.60,TO,2.97,0.07,
xi00,0.60,LO,3.38,0.07,
xi00,0.65,LA,2.15,0.07,
xi00,0.65,LO,3.53,0.07,
xi00,0.70,LA,1.99,0.05,
xi00,0.70,LO,3.73,0.05,
xi00,0.75,LO,3.73,0.10,
xi00,0.80,TA,0.89,0.03,
xi00,0.80,LA,1.62,0.05,
xi00,0.80,TO,3.20,0.07,
xi00,0.80,LO,3.83,0.10,
xi00,0.90,TA,0.90,0.05,
xi00,0.90,LO,4.01,0.08,
xi00,1.00,TA,0.90,0.03,X
xi00,1.00,LA,1.33,0.05,X
xi00,1.00,TO,3.36,0.06,X
xi00,1.00,LO,4.05,0.06,X
xixixi,0.00,TO,2.51,0.05,Gamma
xixixi,0.00,LO,4.10,0.1,Gamma
xixixi,0.10,TA,0.42,0.02,
xixixi,0.10,LA,0.88,0.04,
xixixi,0.10,TO,2.52,0.05,
xixixi,0.10,LO,4.13,0.07,
xixixi,0.15,TA,0.63,0.02,
xixixi,0.15,LA,1.32,0.04,
xixixi,0.20,TA,0.83,0.02,
xixixi,0.20,TO,2.43,0.05,
xixixi,0.20,LO,4.13,0.07,
xixixi,0.25,TA,1.00,0.02,Lambda
xixixi,0.30,TA,1.17,0.03,
xixixi,0.30,LA,2.26,0.06,
xixixi,0.30,TO,2.25,0.05,
xixixi,0.30,LO,4.18,0.07,
xixixi,0.35,TA,1.32,0.03,
xixixi,0.40,TA,1.43,0.03,
xixixi,0.40,LA,2.71,0.10,
xixixi,0.40,TO,1.98,0.07,
xixixi,0.40,LO,4.12,0.07,
xixixi,0.45,TA,1.50,0.03,
xixixi,0.45,LA,2.83,0.10,
xixixi,0.50,TA,1.54,0.02,L
xixixi,0.50,LA,2.86,0.10,L
xixixi,0.50,TO,1.93,0.04,L
xixixi,0.50,LO,4.12,0.07,L
xixi0,0.0,T1O,2.51,0.05,Gamma
xixi0,0.0,T2O,2.51,0.05,Gamma
xixi0,0.0,LO,4.10,0.10,Gamma
xixi0,0.10,LO,4.13,0.10,
xixi0,0.15,LA,1.11,0.04,
xixi0,0.20,T1A,0.52,0.02,
xixi0,0.20,LA,1.47,0.03,
xixi0,0.20,T1O,2.64,0.10,
xixi0,0.20,T2O,2.41,0.03,
xixi0,0.20,LO,3.99,0.15,
xixi0,0.25,T2A,0.88,0.07,
xixi0,0.30,T1A,0.73,0.03,
xixi0,0.30,T2A,1.08,0.06,
xixi0,0.30,LA,2.15,0.08,
xixi0,0.30,T2O,2.09,0.03,
xixi0,0.30,LO,3.96,0.08,
xixi0,0.35,T2A,1.28,0.10,
xixi0,0.35,T2O,1.98,0.04,
xixi0,0.40,T2A,1.38,0.08,
xixi0,0.40,LA,2.51,0.10,
xixi0,0.40,T1O,3.08,0.15,
xixi0,0.40,T2O,1.83,0.10,
xixi0,0.40,LO,3.88,0.05,
xixi0,0.45,T2A,1.51,0.07,
xixi0,0.45,T2O,1.80,0.15,
xixi0,0.50,T1A,1.06,0.03,Sigma
xixi0,0.50,T2A,1.57,0.05,Sigma
xixi0,0.50,T2O,1.78,0.10,Sigma
xixi0,0.50,LO,3.71,0.08,Sigma
xixi0,0.55,T2A,1.52,0.05,
xixi0,0.55,T2O,2.09,0.06,
xixi0,0.60,T1A,1.17,0.05,
xixi0,0.60,T2A,1.44,0.05,
xixi0,0.60,LA,2.50,0.10,
xixi0,0.60,T1O,3.55,0.10,
xixi0,0.60,T2O,2.27,0.06,
xixi0,0.60,LO,3.70,0.08,
xixi0,0.70,T1A,1.24,0.03,
xixi0,0.70,LA,2.12,0.05,
xixi0,0.70,T2O,2.62,0.06,
xixi0,0.70,LO,3.62,0.10,
xixi0,0.80,T2A,1.10,0.05,K
xixi0,0.80,LA,1.64,0.05,K
xixi0,0.80,T1O,3.98,0.08,K
xixi0,0.80,T2O,3.07,0.08,K
xixi0,0.80,LO,3.48,0.08,K
xixi0,0.85,T1A,1.32,0.04,
xixi0,0.90,LA,1.16,0.05,
xixi0,0.90,LO,3.35,0.08,
xixi0,1.00,T1A,1.33,0.05,X
xixi0,1.00,T2A,0.90,0.03,X
xixi0,1.00,LA,0.90,0.03,X
xixi0,1.00,T1O,4.05,0.06,X
xixi0,1.00,T2O,3.36,0.06,X
xixi0,1.00,LO,3.36,0.06,X
1xi0,0.0,T1A,0.90,0.03,X
1xi0,0.0,T2O,4.05,0.06,X
1xi0,0.1,T1A,0.89,0.06,
1xi0,0.1,LA,1.04,0.07,
1xi0,0.2,T1A,0.92,0.06,
1xi0,0.2,LA,1.38,0.07,
1xi0,0.2,T2O,3.90,0.10,
1xi0,0.3,T1A,1.06,0.06,Z
1xi0,0.3,LA,1.67,0.10,Z
1xi0,0.4,T1A,1.16,0.06,
1xi0,0.4,LA,1.96,0.08,
1xi0,0.4,T2O,3.75,0.07,
1xi0,0.5,T1A,1.24,0.06,W
1xi0,0.5,LA,2.19,0.05,W
1xi0,0.5,T2O,3.65,0.07,W
1xi0,0.5,LO,2.80,0.05,W
1xi0,0.6,T1A,1.26,0.06,
1xi0,0.6,T2O,3.48,0.10,
1xi0,0.6,LO,2.80,0.10,
1xi0,0.7,T1A,1.25,0.06,
1xi0,0.7,LO,2.91,0.10,
1xi0,0.8,T1A,1.33,0.06,Z
1xi0,0.8,T2O,3.32,0.10,Z
1xi0,0.8,LO,3.11,0.10,Z
1xi0,0.9,T1A,1.28,0.06,
1xi0,0.9,LO,3.39,0.07,
1xi0,1.0,T1A,1.33,0.05,X
1xi0,1.0,T2O,3.36,0.06,X
1xi0,1.0,LO,3.36,0.06,X
''' ),
    'eastman1933_table3_agbr.csv' : ( '10.1063/1.1749317', (
        'E. D. Eastman and R. T. Milner, J. Chem. Phys. 1 (1933) 444' ), '''\
# Eastman and Milner, J. Chem. Phys. 1 (1933) 444, Table III (p. 450), AgBr
# columns: heat capacity Cp of AgBr (cal per mol and K, the header prints
# "cal./mole"), means over intervals of 2 to 5 K at the mean temperature T
# (K), measured in 1928 with 0.6511 mol (p. 449).
T_K,Cp_cal_per_K_mol
24.04,3.520
28.31,4.516
32.81,5.417
37.43,6.226
41.69,7.086
45.87,7.562
50.54,8.006
55.28,8.508
60.19,8.924
69.34,9.689
74.42,9.972
83.65,10.305
93.09,10.658
101.56,10.982
108.35,11.164
115.49,11.293
124.17,11.439
134.97,11.497
142.72,11.621
150.67,11.749
158.16,11.810
166.78,11.945
175.62,11.964
183.93,12.088
192.05,12.240
200.34,12.155
212.26,12.332
222.71,12.297
235.33,12.222
246.17,12.326
258.95,12.300
269.70,12.406
279.24,12.452
289.29,12.375
''' ),
    'eastman1933_entropy_agbr.csv' : ( '10.1063/1.1749317', (
        'E. D. Eastman and R. T. Milner, J. Chem. Phys. 1 (1933) 444' ), '''\
# Eastman and Milner, J. Chem. Phys. 1 (1933) 444, text of p. 449: entropy
# S(298) - S(0) of AgBr (cal per mol and K), from Table III integrated
# graphically, with the uncertainty they estimate (less than 0.1), and the
# part below the lowest measured temperature, from fitted Debye and Einstein
# functions.
T_K,S_cal_per_K_mol,err_cal_per_K_mol,extrapolated_part_cal_per_K_mol
298,25.62,0.1,0.90
''' ),
    'barber1985_table1_agbr.csv' : ( '10.1016/0022-3697(85)90038-1', (
        'R. Barber, J. R. Buchanan and L. S. Cain, J. Phys. Chem. Solids 46'
        ' (1985) 249' ), '''\
# Barber, Buchanan and Cain, J. Phys. Chem. Solids 46 (1985) 249, Table 1
# (p. 251): adiabatic elastic constants of single crystal AgBr (10^12
# dyn/cm^2) from ultrasonic pulse echo, 77 to 300 K. note: rows from their
# Ref. [9] (dagger) and Ref. [10] (double dagger), empty for this work.
# Cp11 = C'11 = (C11+C12+2C44)/2, Cprime = C' = (C11-C12)/2, Bs =
# (C11+2C12)/3 (the text prints (C11+C12)/3, the table follows the former).
# Density 6.476 g/cm^3 (text).
T_K,note,Cp11,Cprime,C44,C11,C12,Bs
77,,0.6050,0.1755,0.0805,0.7000,0.3490,0.4660
80,,0.6040,0.1750,0.0804,0.6986,0.3486,0.4653
100,,0.5965,0.1700,0.0796,0.6869,0.3469,0.4602
120,,0.5895,0.1630,0.0790,0.6735,0.3475,0.4562
140,,0.5820,0.1600,0.0784,0.6636,0.3436,0.4503
160,,0.5745,0.1545,0.0777,0.6513,0.3423,0.4453
180,,0.5670,0.1490,0.0771,0.6389,0.3409,0.4402
195,dagger,0.5629,0.1450,0.0765,0.6313,0.3414,0.4381
200,,0.5590,0.1435,0.0764,0.6261,0.3391,0.4348
220,,0.5510,0.1385,0.0757,0.6138,0.3368,0.4291
240,,0.5430,0.1330,0.0750,0.6010,0.3350,0.4237
260,,0.5350,0.1275,0.0743,0.5882,0.3332,0.4182
280,,0.5265,0.1225,0.0735,0.5755,0.3305,0.4122
293,doubledagger,0.519,0.119,0.073,0.565,0.327,0.406
300,,0.5170,0.1170,0.0727,0.5613,0.3273,0.4053
300,dagger,0.5164,0.1170,0.0724,0.5610,0.3270,0.4050
''' ),
    'srinivas1984_agbr.csv' : ( '10.1007/BF02846681', (
        'K. Srinivas and D. B. Sirdeshmukh, Pramana 23 (1984) 595' ), '''\
# Srinivas and Sirdeshmukh, Pramana 23 (1984) 595, Table 1 (p. 596) and
# Table 2 (p. 597), AgBr, present study: mean Debye-Waller factor B (Aa^2)
# of AgBr at room temperature from X-ray powder diffraction (the odd
# reflections too weak to separate Ag and Br), and the Debye temperature (K)
# from it. Also from Table 2: Debye temperatures of Mitra and Joshi 1960 from
# elastic constants (135) and from specific heats (144).
B_mean,B_mean_err,theta_K,theta_err_K
2.14,0.06,131,2
''' ),
    'hull1999_table2_agbr.csv' : ( '10.1103/PhysRevB.59.750', (
        'S. Hull and D. A. Keen, Phys. Rev. B 59 (1999) 750' ), '''\
# Hull and Keen, Phys. Rev. B 59 (1999) 750, Table II (p. 754), AgBr phase I
# (rock salt) at ambient temperature: pressure (GPa, no uncertainty
# printed), a (Aa) and the isotropic temperature factors B of Ag and Br
# (Aa^2), from Rietveld refinement of X-ray powder diffraction in a diamond
# anvil cell. The uncertainties printed in parentheses are written out.
p_GPa,a_A,a_err_A,B_Ag,B_Ag_err,B_Br,B_Br_err
0.0,5.7721,0.0002,6.3,0.4,3.3,0.3
1.5,5.7103,0.0002,6.5,0.4,3.3,0.2
3.9,5.6344,0.0002,6.5,0.4,3.2,0.3
6.2,5.5673,0.0003,6.0,0.4,2.8,0.3
7.9,5.5203,0.0004,7.9,0.7,3.7,0.4
''' ),
    'wagman1982_agbr.csv' : ( 'https://srd.nist.gov/JPCRD/jpcrdS2Vol11.pdf', (
        'D. D. Wagman et al., J. Phys. Chem. Ref. Data 11 (1982) Suppl. 2' ),
                             '''\
# Wagman et al., The NBS tables of chemical thermodynamic properties, J.
# Phys. Chem. Ref. Data 11 (1982) Suppl. 2, p. 2-160, AgBr crystal: molar
# mass (g/mol), enthalpy and Gibbs energy of formation (kJ/mol), entropy and
# heat capacity Cp (J/(K mol)) at 298.15 K and 0.1 MPa.
formula,state,molar_mass,dfH,dfG,S,Cp
AgBr,cr,187.7790,-100.37,-96.90,107.1,52.38
''' ) }

def tables( p ):
    # Each with the DOI of the publication, or its address where it has none.
    for fn, ( doi, origin, text ) in TABLES.items():
        url = doi if doi.startswith( 'https:' ) else f'https://doi.org/{doi}'
        p.add( fn, origin = origin, url = url, terms = 'publication-values',
               **( {} if doi == url else { 'doi' : doi } ),
               note = 'values transcribed from the table' ).write_text( text )

def phonondb_2018( p, name, note ):
    # The files of an entry of phonondb of 2018-04-17 (VASP inputs,
    # FORCE_SETS, BORN), as archived in https://github.com/WMD-group/phonondb.
    fn = f'materials-id-{name}.tar.lzma'
    url = ( 'https://raw.githubusercontent.com/WMD-group/phonondb/HEAD/'
            f'phonon_db_tarred/{fn}' )
    p.add( f'phonondb_2018_{fn}', origin = (
        'phonondb (A. Togo), version 2018-04-17, as archived by the WMD group'
        ' (Imperial College London)' ), url = url, terms = 'CC-BY-4.0',
           licence_stated_at = 'https://github.com/WMD-group/phonondb',
           note = note ).write_bytes( fetch.download( url ) )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'AgBr_sg225_SilverBromide.ncmat' )
    fetch.cod_cif( p, 9008596, note = ( 'Wyckoff 1963, cited by the data '
                                        'file, a=5.7745' ) )
    fetch.cod_cif( p, 9011682, note = (
        'Hull and Keen 1999, X-ray powder diffraction in a diamond anvil cell'
        ' at 0 GPa, a=5.7721, Uiso of Ag and Br' ) )
    fetch.cod_cif( p, 1509151, note = ( 'Takahashi et al. 1987, a=5.7403, '
                                        'temperature not stated' ) )
    fetch.phonondb( p, 23231, 'cd5771d6-f15d-4e6c-b843-eb405fd98477',
                    note = 'VDOS candidate' )
    phonondb_2018( p, '23231-agbr-fm-3m-225', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 23231, note = 'DFT structure, listed as compatible' )
        fetch.mp_force_constants( p, 23231, note = 'VDOS candidate' )
        fetch.mp_born( p, 23231 )
    else:
        for f in ( 'mp-23231.cif', 'mp-23231_force_constants.json.xz',
                   'mp-23231_born.json' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.exfor( p, [ '21376002', '21842019' ], note = (
        'total cross section of bromine, to check the Br data of NCrystal' ) )
    fetch.exfor( p, [ '11762003', '10501006', '11947002' ], note = (
        'total cross section of silver metal, to check the Ag data of '
        'NCrystal' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
