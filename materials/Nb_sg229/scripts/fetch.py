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
# structures compared, the heat capacity and entropy of NIST-JANAF, total
# cross sections from EXFOR, and tables of publications (transcribed as
# printed, in CSV files): among them the phonon frequencies and force
# constants of Powell et al. 1977 (two independent transcriptions from the
# page images, compared and checked against them). No phonons from DFT are
# used (see README.md).

import json

from ncdataprep import fetch

BUTT = ( '10.1107/S0108767387011929', (
    'N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44'
    ' (1988) 396' ) )
ARBLASTER = ( '10.1007/s11669-017-0557-4', (
    'J. W. Arblaster, J. Phase Equilib. Diffus. 38 (2017) 707' ) )
POWELL = ( '10.1139/p77-204', (
    'B. M. Powell, P. Martel and A. D. B. Woods, Can. J. Phys. 55 (1977)'
    ' 1601' ) )
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row Nb: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), averages of the
# measurements of Table 2. The other rows left out.
element,B_AA2,u_rms_AA,theta_K
Nb,0.49(2),0.136(2),285(3)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row Nb (bcc) of Table 1
# (p. 444): coefficients of their model of the Debye-Waller factor (nu_m in
# THz, T_m in K, the others dimensionless), fitted to the phonon density of
# states of their reference (z), and of Table 2 (p. 445): B (Aa^2) at 293K
# of the model and measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
Nb,92.906,6.50,312,3.668,3.544,1.637,0.511,0.45(1),0.49(2)
''' ),
    'arblaster2017_table15.csv' : ( *ARBLASTER, '''\
# Arblaster, "Thermodynamic properties of niobium",
# J. Phase Equilib. Diffus. 38 (2017) 707,
# Table 15: heat capacity Cp and entropy S of niobium (J/(K mol)),
# the selected values including the electronic part. Columns T, Cp
# and S of the table (the others left out), copied from the text of
# the PDF of the publisher.
T_K,Cp,S
10,0.223,0.124
15,0.517,0.264
20,0.974,0.468
25,1.718,0.761
30,2.694,1.157
40,5.118,2.252
50,7.798,3.682
60,10.373,5.335
70,12.643,7.109
80,14.544,8.926
90,16.089,10.731
100,17.377,12.495
110,18.447,14.203
120,19.339,15.847
130,20.094,17.426
140,20.698,18.938
150,21.222,20.384
160,21.678,21.768
170,22.073,23.095
180,22.420,24.366
190,22.727,25.587
200,23.004,26.760
210,23.254,27.888
220,23.473,28.975
230,23.665,30.023
240,23.834,31.034
250,23.980,32.010
260,24.109,32.953
270,24.222,33.865
280,24.322,34.748
290,24.412,35.603
298.15,24.481,36.280
''' ),
    'powell1977_table1.csv' : ( *POWELL, '''\
# B. M. Powell, P. Martel, A. D. B. Woods, 'Phonon properties of niobium,
# molybdenum, and their alloys', Can. J. Phys. 55, 1601 (1977)
# Table 1: Phonon frequencies for Nb (footnote a). Printed pp. 1602-1603, PDF
# pp. 2-3. Sample: Nb (neutron data of Nakagawa and Woods 1963 / Powell et
# al. 1968 per text).
# Coherent inelastic neutron scattering, 296 K. Footnote a (Table 1):
# quantities without quoted errors were the independent variables in the
# experiment (so either zeta or nu carries the error). zeta = reduced wave
# vector.
# Long format, branch by branch, each in printed row order; block order as
# printed. Empty error = none printed.
direction,branch,zeta,zeta_error,nu (THz),nu_error (THz),unsure
[z00],Delta1,0.031,0.004,0.50,,0
[z00],Delta1,0.044,0.004,0.75,,0
[z00],Delta1,0.059,0.005,1.00,,0
[z00],Delta1,0.074,0.004,1.25,,0
[z00],Delta1,0.091,0.004,1.50,,0
[z00],Delta1,0.10,,1.63,0.06,0
[z00],Delta1,0.15,,2.39,0.08,0
[z00],Delta1,0.20,,3.10,0.08,0
[z00],Delta1,0.25,,3.73,0.08,0
[z00],Delta1,0.30,,4.35,0.08,0
[z00],Delta1,0.35,,4.82,0.06,0
[z00],Delta1,0.375,,5.05,0.08,0
[z00],Delta1,0.40,,5.29,0.08,0
[z00],Delta1,0.425,,5.46,0.08,0
[z00],Delta1,0.45,,5.60,0.07,0
[z00],Delta1,0.46,,5.63,0.10,0
[z00],Delta1,0.48,,5.72,0.10,0
[z00],Delta1,0.50,,5.71,0.07,0
[z00],Delta1,0.52,,5.81,0.08,0
[z00],Delta1,0.54,,5.79,0.07,0
[z00],Delta1,0.55,,5.82,0.10,0
[z00],Delta1,0.58,,5.75,0.08,0
[z00],Delta1,0.60,,5.71,0.08,0
[z00],Delta1,0.65,,5.55,0.10,0
[z00],Delta1,0.70,,5.50,0.10,0
[z00],Delta1,0.725,,5.50,0.12,0
[z00],Delta1,0.75,,5.59,0.08,0
[z00],Delta1,0.775,,5.68,0.10,0
[z00],Delta1,0.80,,5.70,0.10,0
[z00],Delta1,0.84,,5.92,0.12,0
[z00],Delta1,0.85,,6.03,0.10,0
[z00],Delta1,0.86,,6.10,0.12,0
[z00],Delta1,0.88,,6.15,0.10,0
[z00],Delta1,0.90,,6.29,0.10,0
[z00],Delta1,0.92,,6.32,0.10,0
[z00],Delta1,0.94,,6.37,0.10,0
[z00],Delta1,0.95,,6.40,0.12,0
[z00],Delta1,0.97,,6.43,0.08,0
[z00],Delta1,1.00,,6.49,0.08,0
[z00],Delta5,0.088,0.006,0.50,,0
[z00],Delta5,0.143,,0.73,0.04,0
[z00],Delta5,0.145,0.006,0.75,,0
[z00],Delta5,0.193,,0.93,0.06,0
[z00],Delta5,0.205,0.008,1.00,,0
[z00],Delta5,0.213,,1.05,0.04,0
[z00],Delta5,0.233,,1.14,0.04,0
[z00],Delta5,0.243,,1.19,0.06,0
[z00],Delta5,0.25,0.007,1.25,,0
[z00],Delta5,0.253,,1.25,0.06,0
[z00],Delta5,0.273,,1.37,0.06,0
[z00],Delta5,0.291,0.007,1.50,,0
[z00],Delta5,0.293,,1.51,0.06,0
[z00],Delta5,0.30,,1.54,0.06,0
[z00],Delta5,0.313,,1.63,0.04,0
[z00],Delta5,0.333,,1.78,0.04,0
[z00],Delta5,0.343,,1.87,0.06,0
[z00],Delta5,0.353,,1.97,0.06,0
[z00],Delta5,0.393,,2.28,0.06,0
[z00],Delta5,0.40,,2.27,0.08,0
[z00],Delta5,0.443,,2.82,0.08,0
[z00],Delta5,0.455,0.012,3.00,,0
[z00],Delta5,0.493,,3.38,0.08,0
[z00],Delta5,0.50,,3.55,0.08,0
[z00],Delta5,0.505,0.015,3.50,,0
[z00],Delta5,0.545,0.012,4.00,,0
[z00],Delta5,0.60,,4.57,0.10,0
[z00],Delta5,0.65,,5.04,0.10,0
[z00],Delta5,0.75,,5.90,0.10,0
[z00],Delta5,0.80,,6.23,0.12,0
[z00],Delta5,0.90,,6.42,0.10,0
[z00],Delta5,0.95,,6.47,0.10,0
[z00],Delta5,1.00,,6.49,0.08,0
[zzz],Lambda1(F1),0.031,0.006,0.83,,0
[zzz],Lambda1(F1),0.048,0.006,1.33,,0
[zzz],Lambda1(F1),0.070,0.006,1.83,,0
[zzz],Lambda1(F1),0.10,,2.46,0.08,0
[zzz],Lambda1(F1),0.15,,3.51,0.08,0
[zzz],Lambda1(F1),0.20,,4.34,0.08,0
[zzz],Lambda1(F1),0.25,,5.04,0.08,0
[zzz],Lambda1(F1),0.275,,5.42,0.08,0
[zzz],Lambda1(F1),0.30,,5.69,0.06,0
[zzz],Lambda1(F1),0.32,,5.90,0.08,0
[zzz],Lambda1(F1),0.34,,6.00,0.10,0
[zzz],Lambda1(F1),0.35,,5.91,0.06,0
[zzz],Lambda1(F1),0.36,,5.97,0.12,0
[zzz],Lambda1(F1),0.375,,5.76,0.08,0
[zzz],Lambda1(F1),0.40,,5.54,0.08,0
[zzz],Lambda1(F1),0.425,,5.32,0.08,0
[zzz],Lambda1(F1),0.44,,5.11,0.10,0
[zzz],Lambda1(F1),0.45,,5.17,0.08,0
[zzz],Lambda1(F1),0.46,,5.11,0.08,0
[zzz],Lambda1(F1),0.475,,5.12,0.08,0
[zzz],Lambda1(F1),0.48,,5.10,0.06,0
[zzz],Lambda1(F1),0.50,,5.03,0.06,0
[zzz],Lambda1(F1),0.52,,4.86,0.08,0
[zzz],Lambda1(F1),0.525,,4.93,0.08,0
[zzz],Lambda1(F1),0.54,,4.69,0.08,0
[zzz],Lambda1(F1),0.55,,4.69,0.08,0
[zzz],Lambda1(F1),0.56,,4.58,0.08,0
[zzz],Lambda1(F1),0.575,,4.46,0.08,0
[zzz],Lambda1(F1),0.58,,4.35,0.08,0
[zzz],Lambda1(F1),0.60,,4.20,0.08,0
[zzz],Lambda1(F1),0.62,,3.94,0.06,0
[zzz],Lambda1(F1),0.64,,3.76,0.06,0
[zzz],Lambda1(F1),0.65,,3.68,0.06,0
[zzz],Lambda1(F1),0.66,,3.62,0.06,0
[zzz],Lambda1(F1),0.675,,3.51,0.06,0
[zzz],Lambda1(F1),0.68,,3.50,0.05,0
[zzz],Lambda1(F1),0.70,,3.50,0.05,0
[zzz],Lambda1(F1),0.72,,3.60,0.06,0
[zzz],Lambda1(F1),0.725,,3.66,0.08,0
[zzz],Lambda1(F1),0.74,,3.72,0.06,0
[zzz],Lambda1(F1),0.75,,3.80,0.08,0
[zzz],Lambda1(F1),0.76,,3.79,0.06,0
[zzz],Lambda1(F1),0.775,,3.95,0.08,0
[zzz],Lambda1(F1),0.78,,3.94,0.08,0
[zzz],Lambda1(F1),0.80,,4.14,0.08,0
[zzz],Lambda1(F1),0.82,,4.27,0.08,0
[zzz],Lambda1(F1),0.84,,4.77,0.08,0
[zzz],Lambda1(F1),0.85,,4.99,0.12,0
[zzz],Lambda1(F1),0.86,,5.05,0.08,0
[zzz],Lambda1(F1),0.88,,5.42,0.08,0
[zzz],Lambda1(F1),0.90,,5.80,0.10,0
[zzz],Lambda1(F1),0.95,,6.29,0.10,0
[zzz],Lambda1(F1),1.00,,6.49,0.08,0
[zzz],Lambda3(F3),0.067,0.006,0.83,,0
[zzz],Lambda3(F3),0.117,0.005,1.33,,0
[zzz],Lambda3(F3),0.15,,1.71,0.06,0
[zzz],Lambda3(F3),0.166,0.005,1.83,,0
[zzz],Lambda3(F3),0.20,,2.11,0.06,0
[zzz],Lambda3(F3),0.25,,2.62,0.06,0
[zzz],Lambda3(F3),0.30,,3.23,0.08,0
[zzz],Lambda3(F3),0.35,,3.88,0.06,0
[zzz],Lambda3(F3),0.40,,4.39,0.06,0
[zzz],Lambda3(F3),0.45,,4.82,0.08,0
[zzz],Lambda3(F3),0.50,,5.03,0.06,0
[zzz],Lambda3(F3),0.55,,5.07,0.08,0
[zzz],Lambda3(F3),0.60,,5.10,0.10,0
[zzz],Lambda3(F3),0.625,,5.05,0.20,0
[zzz],Lambda3(F3),0.65,,5.11,0.10,0
[zzz],Lambda3(F3),0.70,,5.20,0.10,0
[zzz],Lambda3(F3),0.75,,5.45,0.12,0
[zzz],Lambda3(F3),0.775,,5.60,0.16,0
[zzz],Lambda3(F3),0.80,,5.80,0.16,0
[zzz],Lambda3(F3),0.85,,6.12,0.10,0
[zzz],Lambda3(F3),0.90,,6.30,0.12,0
[zzz],Lambda3(F3),0.95,,6.41,0.10,0
[zzz],Lambda3(F3),1.00,,6.49,0.08,0
[zz0],Sigma1,0.05,,1.13,0.06,0
[zz0],Sigma1,0.075,,1.62,0.06,0
[zz0],Sigma1,0.10,,2.12,0.06,0
[zz0],Sigma1,0.125,,2.55,0.08,0
[zz0],Sigma1,0.15,,3.00,0.08,0
[zz0],Sigma1,0.20,,3.83,0.08,0
[zz0],Sigma1,0.25,,4.32,0.08,0
[zz0],Sigma1,0.30,,4.86,0.08,0
[zz0],Sigma1,0.338,,5.05,0.08,0
[zz0],Sigma1,0.35,,5.12,0.08,0
[zz0],Sigma1,0.40,,5.26,0.12,0
[zz0],Sigma1,0.45,,5.47,0.16,0
[zz0],Sigma1,0.50,,5.66,0.12,0
[zz0],Sigma3,0.10,,0.73,0.08,0
[zz0],Sigma3,0.125,,0.93,0.08,0
[zz0],Sigma3,0.15,,1.19,0.10,0
[zz0],Sigma3,0.20,,1.76,0.10,0
[zz0],Sigma3,0.25,,2.39,0.08,0
[zz0],Sigma3,0.30,,3.17,0.10,0
[zz0],Sigma3,0.35,,3.82,0.10,0
[zz0],Sigma3,0.40,,4.53,0.10,0
[zz0],Sigma3,0.45,,4.92,0.10,0
[zz0],Sigma3,0.50,,5.07,0.10,0
[zz0],Sigma4,0.075,,0.78,0.06,0
[zz0],Sigma4,0.10,,1.04,0.06,0
[zz0],Sigma4,0.125,,1.31,0.06,0
[zz0],Sigma4,0.15,,1.57,0.04,0
[zz0],Sigma4,0.20,,2.15,0.04,0
[zz0],Sigma4,0.25,,2.71,0.06,0
[zz0],Sigma4,0.30,,3.24,0.06,0
[zz0],Sigma4,0.35,,3.57,0.06,0
[zz0],Sigma4,0.40,,3.80,0.06,0
[zz0],Sigma4,0.45,,3.88,0.10,0
[zz0],Sigma4,0.50,,3.93,0.06,0
[1/2 1/2 z],D1,0.00,,5.07,0.10,0
[1/2 1/2 z],D1,0.125,,4.73,0.08,0
[1/2 1/2 z],D1,0.20,,4.52,0.10,0
[1/2 1/2 z],D1,0.25,,4.39,0.08,0
[1/2 1/2 z],D1,0.30,,4.44,0.08,0
[1/2 1/2 z],D1,0.40,,4.84,0.08,0
[1/2 1/2 z],D1,0.50,,5.04,0.08,0
[1/2 1/2 z],D3,0.00,,5.66,0.12,0
[1/2 1/2 z],D3,0.125,,5.70,0.10,0
[1/2 1/2 z],D3,0.25,,5.56,0.10,0
[1/2 1/2 z],D3,0.375,,5.27,0.14,0
[1/2 1/2 z],D3,0.50,,5.04,0.08,0
[1/2 1/2 z],D3,0.625,,4.57,0.08,0
[1/2 1/2 z],D3,0.75,,4.26,0.08,0
[1/2 1/2 z],D3,0.875,,3.93,0.06,0
[1/2 1/2 z],D3,1.00,,3.93,0.06,0
[zz1],G4,0.00,,6.49,0.08,0
[zz1],G4,0.10,,6.50,0.20,0
[zz1],G4,0.20,,6.10,0.14,0
[zz1],G4,0.30,,5.80,0.12,0
[zz1],G4,0.40,,5.68,0.12,0
[zz1],G4,0.50,,5.66,0.12,0
[zz1],G1,0.00,,6.49,0.08,0
[zz1],G1,0.10,,6.07,0.10,0
[zz1],G1,0.125,,5.82,0.14,0
[zz1],G1,0.15,,5.54,0.10,0
[zz1],G1,0.20,,4.76,0.10,0
[zz1],G1,0.25,,4.20,0.10,0
[zz1],G1,0.30,,4.07,0.08,0
[zz1],G1,0.35,,4.04,0.08,0
[zz1],G1,0.375,,3.97,0.10,0
[zz1],G1,0.40,,3.96,0.08,0
[zz1],G1,0.50,,3.93,0.06,0
[zz1],G3,0.00,,6.49,0.08,0
[zz1],G3,0.10,,6.20,0.12,0
[zz1],G3,0.25,,5.64,0.10,0
[zz1],G3,0.375,,5.16,0.10,0
[zz1],G3,0.50,,5.07,0.10,0
''' ),
    'powell1977_table9.csv' : ( *POWELL, '''\
# B. M. Powell, P. Martel, A. D. B. Woods, 'Phonon properties of niobium,
# molybdenum, and their alloys', Can. J. Phys. 55, 1601 (1977)
# Table 9: interatomic force constants (in N m^-1) of the seventh-neighbour
# tensor Born-von Karman models at 296 K; notation of Woods et al. (1962).
# Printed p. 1609, PDF p. 9 (landscape). All compositions.
# Column pairs: value and its error per composition, in printed column order.
# Only the columns of Nb are kept here (the others are of the alloys and Mo).
neighbour,force constant,Nb (N/m),Nb_error,unsure
(111)a/2,alpha1(xx),13.79,0.20,0
(111)a/2,beta1(xy),9.06,0.21,0
(200)a/2,alpha2(xx),12.22,0.56,0
(200)a/2,beta2(yy),-1.68,0.31,0
(220)a/2,alpha3(xx),2.23,0.16,0
(220)a/2,beta3(zz),-6.89,0.27,0
(220)a/2,gamma3(xy),0.52,0.20,0
(311)a/2,alpha4(xx),3.98,0.21,0
(311)a/2,beta4(yy),-1.08,0.13,0
(311)a/2,gamma4(yz),-1.48,0.11,0
(311)a/2,delta4(xy),1.57,0.11,0
(222)a/2,alpha5(xx),-0.96,0.13,0
(222)a/2,beta5(xy),-0.77,0.15,0
(400)a/2,alpha6(xx),-5.53,0.31,0
(400)a/2,beta6(yy),1.80,0.15,0
(133)a/2,alpha7(xx),0.75,0.13,0
(133)a/2,beta7(yy),-0.15,0.08,0
(133)a/2,gamma7(yz),-0.05,0.10,0
(133)a/2,delta7(xy),-0.20,0.09,0
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

# Total cross sections of Nb in EXFOR (see README.md for the search).
EXFOR = [ '30591002', '30591003', '30591004', '11751005', '11751021',
          '10404006', '31668002', '23605002', '23605003' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Nb_sg229.ncmat' )
    fetch.cod_cif( p, 9008546, note = 'Wyckoff 1963, cited by the file, used' )
    fetch.cod_cif( p, 1539041, note = 'Roberge 1975' )
    fetch.mp_cif( p, 75, note = 'DFT' )
    fetch.janaf( p, 'Nb-002', note = 'Cp and S of crystalline Nb' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
