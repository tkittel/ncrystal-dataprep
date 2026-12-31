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



# Fetches the input files: the data file as it was, CIF files of the structures
# compared, the phonons of the Materials Project (for comparison only), the
# heat capacity from the NIST-JANAF tables, the heat capacities measured by
# adiabatic calorimetry (Stevens and Boerio-Goates 2004, Bissengaliyeva et al.
# 2011) and relaxation calorimetry (Dai et al. 2016) from the ThermoML archive
# of NIST TRC, and the total cross sections from EXFOR shown on the validation
# page, and writes the values transcribed from tables of publications (the
# phonons and force constants of Nicklow et al. 1967, the phonons, mean
# frequency ratios and lattice heat capacities of Miiller and Brockhouse
# 1971). phonondb has no elemental metals. The note materialsproject.md was
# written by a search across materials and is kept with its entry.

from ncdataprep import fetch

NICKLOW = ( '10.1103/PhysRev.164.922', (
    'R. M. Nicklow, G. Gilat, H. G. Smith, L. J. Raubenheimer and M. K.'
    ' Wilkinson, Phys. Rev. 164 (1967) 922' ) )
MIILLER = ( '10.1139/p71-087', (
    'A. P. Miiller and B. N. Brockhouse, Can. J. Phys. 49 (1971) 704' ) )

# Tables of publications, transcribed (all rows, digits as printed).
TABLES = {
    'miiller1971_table1.csv' : ( *MIILLER, '''\
# Miiller and Brockhouse, Can. J. Phys. 49 (1971) 704,
# Table 1 (p. 706): properties of Pd and Cu from the literature (footnotes
# a to c), the lattice constant of the Pd specimen at 296K measured
# (footnote d). gamma printed in cal mole^-1 (deg K)^2, meant (deg K)^-2.
element,quantity,value,uncertainty,unit,T_K,footnote
Pd,atomic mass,106.4,,a.m.u.,,
Cu,atomic mass,63.54,,a.m.u.,,
Pd,lattice constant,3.8830,,A,120,
Pd,lattice constant,3.8902,,A,296,
Pd,lattice constant,3.8904,,A,296,d
Pd,lattice constant,3.9088,,A,673,
Pd,lattice constant,3.9184,,A,853,
Cu,lattice constant,3.6147,,A,296,
Cu,lattice constant,3.6258,,A,473,
Cu,lattice constant,3.6392,,A,673,
Pd,C11,2.308,,10^12 dyn/cm^2,120,
Pd,C11,2.270,,10^12 dyn/cm^2,296,
Cu,C11,1.685,,10^12 dyn/cm^2,296,
Pd,C12,1.762,,10^12 dyn/cm^2,120,
Pd,C12,1.759,,10^12 dyn/cm^2,296,
Cu,C12,1.215,,10^12 dyn/cm^2,296,
Pd,C44,0.700,,10^12 dyn/cm^2,120,
Pd,C44,0.717,,10^12 dyn/cm^2,296,
Cu,C44,0.755,,10^12 dyn/cm^2,296,
Pd,gamma,22.51e-4,0.05e-4,cal mole^-1 (deg K)^2,,
Cu,gamma,1.64e-4,0.01e-4,cal mole^-1 (deg K)^2,,
''' ),
    'miiller1971_table4.csv' : ( *MIILLER, '''\
# Miiller and Brockhouse, Can. J. Phys. 49 (1971) 704,
# Table 4 (p. 710): phonon frequencies of Cu (10^12 c.p.s.) and their errors
# along the symmetry directions at 296, 473 and 673K, z the reduced wave
# vector. Errors about twice standard deviations (p. 707). flag=1: probable
# misprint, as printed (checked on the page): [00z]T z=0.4 at 673K, 1.48
# (the value at z=0.2; 3.02 at 296K, 2.98 at 473K).
branch,zeta,nu_296K,err_296K,nu_473K,err_473K,nu_673K,err_673K,flag
[00z]T,0.2,1.58,0.03,1.54,0.03,1.48,0.03,0
[00z]T,0.4,3.02,0.02,2.98,0.03,1.48,0.03,1
[00z]T,0.6,4.13,0.02,4.07,0.03,4.00,0.03,0
[00z]T,0.8,4.86,0.04,4.76,0.04,4.67,0.04,0
[00z]T,1.0,5.08,0.05,5.04,0.05,4.94,0.07,0
[00z]L,0.2,2.44,0.05,2.38,0.04,2.38,0.06,0
[00z]L,0.4,4.47,0.04,4.43,0.04,4.34,0.04,0
[00z]L,0.6,6.04,0.09,5.96,0.07,5.83,0.10,0
[00z]L,0.8,6.91,0.09,6.87,0.09,6.74,0.14,0
[00z]L,1.0,7.21,0.09,7.07,0.12,6.99,0.16,0
[zzz]T,0.2,1.90,0.05,1.87,0.04,1.81,0.04,0
[zzz]T,0.3,2.68,0.05,2.62,0.04,2.55,0.05,0
[zzz]T,0.4,3.19,0.05,3.11,0.05,3.01,0.06,0
[zzz]T,0.5,3.33,0.07,3.28,0.06,3.21,0.06,0
[zzz]L,0.1,2.44,0.08,2.38,0.08,2.35,0.08,0
[zzz]L,0.2,4.54,0.06,4.52,0.06,4.40,0.06,0
[zzz]L,0.3,6.10,0.08,5.99,0.08,5.94,0.08,0
[zzz]L,0.4,7.04,0.08,6.98,0.09,6.87,0.09,0
[zzz]L,0.5,7.40,0.09,7.32,0.10,7.28,0.10,0
[0zz]T2,0.2,2.26,0.03,2.23,0.04,2.17,0.03,0
[0zz]T2,0.4,4.27,0.03,4.18,0.05,4.10,0.04,0
[0zz]T2,0.6,5.73,0.05,5.66,0.07,5.55,0.07,0
[0zz]T2,0.8,6.76,0.07,6.71,0.08,6.52,0.08,0
[0zz]T1,0.2,1.37,0.03,1.32,0.03,1.26,0.03,0
[0zz]T1,0.4,2.70,0.03,2.63,0.03,2.55,0.04,0
[0zz]T1,0.6,3.85,0.03,3.75,0.03,3.70,0.03,0
[0zz]T1,0.75,4.54,0.04,4.47,0.03,4.37,0.04,0
[0zz]T1,0.8,4.71,0.04,4.65,0.04,4.54,0.05,0
[0zz]L,0.1,1.94,0.06,1.87,0.06,1.88,0.06,0
[0zz]L,0.2,3.62,0.04,3.60,0.06,3.54,0.05,0
[0zz]L,0.4,5.90,0.08,5.82,0.07,5.76,0.10,0
[0zz]L,0.6,6.27,0.08,6.12,0.09,5.97,0.09,0
[0zz]L,0.8,5.49,0.09,5.33,0.09,5.19,0.10,0
[0z1]Lambda,0.5,4.80,0.06,4.70,0.06,4.51,0.07,0
[0z1]Lambda,0.6,4.83,0.05,4.74,0.06,4.59,0.06,0
[0z1]Lambda,0.8,4.94,0.05,4.83,0.06,4.72,0.06,0
[0z1]Pi,0.2,,,,,6.76,0.12,0
[0z1]Pi,0.4,,,,,6.08,0.08,0
[0z1]Pi,0.5,,,,,5.85,0.06,0
[0z1]Pi,0.6,,,,,5.51,0.06,0
[0z1]Pi,0.8,5.27,0.04,5.16,0.04,5.01,0.05,0
''' ),
    'miiller1971_table8.csv' : ( *MIILLER, '''\
# Miiller and Brockhouse, Can. J. Phys. 49 (1971) 704,
# Table 8 (p. 716): mean frequency ratio G(T) = <nu_T/nu_296> of Pd and Cu,
# N_r ratios, sigma_s and sigma_m standard deviations of a ratio and of the
# mean, Delta_s and Delta_m those predicted from the errors.
Substance,T_K,G,N_r,sigma_s,sigma_m,Delta_s,Delta_m
Pd,120,1.0161,92,0.0132,0.0014,0.0332,0.0035
Pd,673,0.9683,90,0.0195,0.0022,0.0356,0.0040
Pd,853,0.9492,64,0.0267,0.0033,0.0382,0.0048
Cu,49,1.0133,65,0.0151,0.0019,0.0416,0.0052
Cu,473,0.9822,37,0.0079,0.0013,0.0301,0.0050
Cu,673,0.9616,53,0.0126,0.0017,0.0317,0.0044
''' ),
    'miiller1971_table10.csv' : ( *MIILLER, '''\
# Miiller and Brockhouse, Can. J. Phys. 49 (1971) 704,
# Table 10 (p. 718): harmonic lattice heat capacity C_h and total lattice
# heat capacity at constant pressure C_l of Pd and Cu (cal/(K mol)), from the
# frequency distributions (296K), without the electronic part.
T_K,Pd_Ch,Pd_Cl,Cu_Ch,Cu_Cl
10,0.0234,0.0234,0.0120,0.0120
20,0.1873,0.1873,0.1089,0.1089
30,0.5988,0.5991,0.4029,0.4031
40,1.1958,1.1973,0.8911,0.8920
50,1.8423,1.8464,1.4722,1.4753
60,2.4489,2.4573,2.0555,2.0623
70,2.9787,2.9925,2.5903,2.6025
80,3.4249,3.4451,3.0573,3.0761
90,3.7946,3.8216,3.4549,3.4811
100,4.0991,4.1331,3.7894,3.8235
120,4.5574,4.6057,4.3042,4.3547
140,4.8743,4.9366,4.6679,4.7348
160,5.0991,5.1750,4.9297,5.0125
180,5.2629,5.3519,5.1223,5.2206
200,5.3853,5.4871,5.2672,5.3807
220,5.4788,5.5932,5.3785,5.5068
240,5.5516,5.6784,5.4656,5.6084
260,5.6094,5.7484,5.5349,5.6920
280,5.6559,5.8070,5.5909,5.7621
300,5.6939,5.8569,5.6366,5.8216
340,5.7515,5.9366,5.7062,5.9166
380,5.7925,5.9998,5.7558,5.9915
420,5.8226,6.0522,5.7923,6.0535
460,5.8453,6.0974,5.8200,6.1068
500,5.8630,6.1375,5.8414,6.1540
540,5.8769,6.1742,5.8583,6.1970
580,5.8880,6.2082,5.8719,6.2368
620,5.8971,6.2404,5.8830,6.2743
660,5.9047,6.2711,5.8921,6.3101
700,5.9109,6.3008,5.8998,6.3446
740,5.9162,6.3297,5.9062,6.3782
780,5.9207,6.3580,5.9117,6.4111
820,5.9246,6.3858,5.9165,6.4434
860,5.9280,6.4135,5.9205,6.4753
900,5.9309,6.4405,5.9241,6.5069
''' ),
    'nicklow1967_table1.csv' : ( *NICKLOW, '''\
# R. M. Nicklow, G. Gilat, H. G. Smith, L. J. Raubenheimer and M. K.
# Wilkinson, Phys. Rev. 164 (1967) 922, Table I (p. 925): phonon frequencies
# of Cu at 49K (10^12 cps) with their errors along the symmetry directions,
# and the changes dnu = nu(49K) - nu(298K) (empty: not given). interpolated=1:
# not measured at this z at 298K, the change interpolated (in parentheses
# there). Polarisation of T1 and T2 (zz0) along [-z z 0] and [0 0 z].
branch,zeta,nu_49K,err_49K,dnu,interpolated
L(00z),0.20,2.43,0.04,-0.01,0
L(00z),0.30,3.56,0.04,0.00,0
L(00z),0.40,4.56,0.05,0.06,0
L(00z),0.50,5.44,0.07,0.02,0
L(00z),0.60,6.15,0.10,0.01,0
L(00z),0.70,6.66,0.10,0.00,0
L(00z),0.80,6.90,0.15,0.00,0
L(00z),0.90,7.18,0.17,0.03,0
L(00z),1.00,7.25,0.20,0.05,0
T(00z),0.20,1.65,0.02,0.05,0
T(00z),0.30,2.40,0.02,0.05,0
T(00z),0.40,3.09,0.02,0.04,0
T(00z),0.50,3.69,0.03,0.02,0
T(00z),0.60,4.22,0.03,0.05,0
T(00z),0.70,4.64,0.05,0.05,0
T(00z),0.80,4.94,0.10,0.06,0
T(00z),0.90,5.08,0.10,0.01,0
T(00z),1.00,5.13,0.15,0.04,0
L(zz0),0.10,2.01,0.02,0.05,0
L(zz0),0.20,3.73,0.03,0.06,0
L(zz0),0.30,5.10,0.07,0.07,0
L(zz0),0.40,6.05,0.10,0.05,0
L(zz0),0.50,6.42,0.15,0.07,0
L(zz0),0.60,6.39,0.15,0.04,0
L(zz0),0.70,6.18,0.10,0.04,0
L(zz0),0.80,5.80,0.15,0.09,0
L(zz0),1.00,5.13,0.15,0.04,0
T1(zz0),0.25,1.79,0.03,0.06,0
T1(zz0),0.30,2.12,0.04,0.05,1
T1(zz0),0.40,2.79,0.03,0.06,1
T1(zz0),0.50,3.43,0.04,0.04,1
T1(zz0),0.60,3.93,0.07,0.08,0
T1(zz0),0.70,4.40,0.05,0.07,0
T1(zz0),0.80,4.80,0.06,0.10,0
T1(zz0),0.90,5.07,0.10,0.14,0
T1(zz0),1.00,5.13,0.15,0.04,0
T2(zz0),0.10,1.21,0.015,0.09,0
T2(zz0),0.20,2.385,0.020,0.04,0
T2(zz0),0.30,3.46,0.03,0.05,0
T2(zz0),0.40,4.39,0.03,0.06,0
T2(zz0),0.50,5.16,0.06,0.04,0
T2(zz0),0.60,5.85,0.07,0.09,0
T2(zz0),0.70,6.40,0.12,0.01,0
T2(zz0),0.80,6.84,0.15,0.05,0
T2(zz0),0.90,7.05,0.20,-0.03,0
T2(zz0),1.00,7.25,0.20,0.05,0
L(zzz),0.05,1.22,0.03,,0
L(zzz),0.10,2.49,0.05,,0
L(zzz),0.15,3.59,0.05,,0
L(zzz),0.20,4.61,0.05,0.04,0
L(zzz),0.25,5.51,0.10,0.05,0
L(zzz),0.30,6.21,0.10,0.03,0
L(zzz),0.35,6.80,0.15,0.09,0
L(zzz),0.40,7.12,0.15,0.11,0
L(zzz),0.45,7.27,0.20,0.11,0
L(zzz),0.50,7.30,0.20,0.01,0
T(zzz),0.10,1.05,0.06,0.07,0
T(zzz),0.15,1.53,0.06,0.09,1
T(zzz),0.20,1.90,0.06,0.01,1
T(zzz),0.25,2.35,0.04,0.05,1
T(zzz),0.30,2.72,0.05,0.03,1
T(zzz),0.35,3.03,0.06,0.05,1
T(zzz),0.40,3.24,0.07,0.03,1
T(zzz),0.45,3.39,0.08,0.02,1
T(zzz),0.50,3.42,0.10,0.01,0
Lambda(10z),0.50,4.95,0.09,0.06,0
Lambda(10z),0.60,4.96,0.09,-0.01,0
Lambda(10z),0.70,4.98,0.10,-0.02,0
Lambda(10z),0.80,5.08,0.10,0.06,0
Lambda(10z),0.90,5.11,0.10,0.06,0
Lambda(10z),1.00,5.13,0.15,0.04,0
''' ),
    'nicklow1967_table2.csv' : ( *NICKLOW, '''\
# R. M. Nicklow, G. Gilat, H. G. Smith, L. J. Raubenheimer and M. K.
# Wilkinson, Phys. Rev. 164 (1967) 922, Table II (p. 926): force constants
# (dyn/cm) of the sixth neighbour axially symmetric models fitted at 49 and
# 298K, the matrix of neighbour n ((alpha1, beta3, beta2), (beta3, alpha2,
# beta1), (beta2, beta1, alpha3)), location in units of a/2, with the
# restrictions of the model as printed.
neighbor,location,constant,fc_49K,fc_298K,restriction
1,(110),alpha1^1,13278,13124,
1,(110),alpha3^1,-1351,-1503,
1,(110),beta3^1,14629,14626,beta3=alpha1-alpha3
2,(200),alpha1^2,-41,525,
2,(200),alpha2^2,-198,-265,
3,(211),alpha1^3,742,867,
3,(211),alpha2^3,284,379,
3,(211),beta1^3,153,163,beta1=(1/3)(alpha1-alpha2)
3,(211),beta2^3,306,325,beta2=(2/3)(alpha1-alpha2)
4,(220),alpha1^4,350,237,
4,(220),alpha3^4,-327,-372,
4,(220),beta3^4,677,609,beta3=alpha1-alpha3
5,(310),alpha1^5,-195,-352,
5,(310),alpha2^5,-6,-51,
5,(310),alpha3^5,17,-14,alpha3=(1/8)(9 alpha2-alpha1)
5,(310),beta3^5,-71,-113,beta3=(3/8)(alpha1-alpha2)
6,(222),alpha1^6,-137,-159,
6,(222),beta1^6,-135,-213,
''' ),
}

exfor = [ '30362002', '11795002', '31579004', '20965004', '22505002',
          '22505003', '41323004', '30776010', '13733008', '13733006',
          '13733007', '11791002' ]

def thermoml( p ):
    fetch.thermoml( p, '10.1016/j.jct.2004.06.008', 'stevens2004_thermoml.json',
                    'Stevens and Boerio-Goates, J. Chem. Thermodyn. 36 (2004)'
                    ' 857, copper (99.999%), adiabatic calorimetry on ITS-90:'
                    ' the measured Cp (113 points, 6.56 to 397.62 K), with'
                    ' expanded uncertainties (95%) evaluated by NIST TRC.' )
    fetch.thermoml( p, '10.1021/je100658y', 'bissengaliyeva2011_thermoml.json',
                    'Bissengaliyeva et al., J. Chem. Eng. Data 56 (2011) 195,'
                    ' copper (99.995%) as a calibration substance, vacuum'
                    ' adiabatic calorimetry: data set 1 the measured Cp (293'
                    ' points, 4.34 to 323.56 K), 2 to 4 the smoothed Cp,'
                    ' enthalpy and entropy (5 to 320 K), with expanded'
                    ' uncertainties (95%) evaluated by NIST TRC. Data sets 5'
                    ' on are of benzoic acid and heptane.' )
    fetch.thermoml( p, '10.1016/j.jct.2015.08.031', 'dai2016_thermoml.json',
                    'Dai et al., J. Chem. Thermodyn. 92 (2016) 60, copper'
                    ' (99.9999%), relaxation calorimetry (method RELAXCAL in'
                    ' the file): data set 6 the measured Cp (80 points, 1.93 to'
                    ' 398.65 K), with expanded uncertainties (95%) evaluated'
                    ' by NIST TRC. The other data sets are of other'
                    ' substances.' )

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Cu_sg225.ncmat' )
    fetch.cod_cif( p, 9008468, note = 'Wyckoff 1963 (AMCSD 0011145), used' )
    fetch.cod_cif( p, 5000216, note = ( 'Swanson and Tatge 1953, NBS Circular '
                                        '539 (printed as volume 359)' ) )
    fetch.cod_cif( p, 9013014, note = 'Suh et al. 1988, 293K' )
    fetch.mp_cif( p, 30, note = 'DFT' )
    fetch.mp_phonon_dos( p, 30, note = ( 'DFT (VASP, pheasy), at its '
                                         'relaxed cell' ) )
    fetch.janaf( p, 'Cu-001', note = 'Cp of crystalline Cu' )
    fetch.exfor( p, exfor )
    thermoml( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
