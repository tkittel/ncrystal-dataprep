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
# compared, the heat capacity from the NIST-JANAF tables and the total cross
# sections from EXFOR shown on the validation page. phonondb has no elemental
# metals and the Materials Project no phonons of Ni. Also writes the values of
# tables of publications (the heat capacity from 1 to 300K of Corruccini and
# Gniewek 1960, the phonon frequencies at 296K and the Born-von Karman force
# constants of Birgeneau et al. 1964, the cells and the Born-von Karman force
# constants of Kresch et al. 2007). The note materialsproject.md was
# written by a search across materials and is kept with its entry.

from ncdataprep import fetch

KRESCH = ( 'M. Kresch, O. Delaire, R. Stevens, J. Y. Y. Lin and B. Fultz, '
           'Phys. Rev. B 75 (2007) 104301' )

BIRGENEAU = ( 'R. J. Birgeneau, J. Cordes, G. Dolling and A. D. B. Woods, '
              'Phys. Rev. 136 (1964) A1359' )

TABLES = {
    'corruccini1960_nickel.csv' : (
        'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)',
        '10.6028/NBS.MONO.21', '''\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 11), columns Nickel: smoothed specific heat Cp (J/(g K)) and
# enthalpy H-H0 (J/g) from 1 to 300K, from Busey and Giauque 1952, Keesom
# and Clark 1935 and Rayne and Kemp 1956. Stated accuracy at best about 1%
# up to 20K and 0.2% above 40K. Table 3 (printed p. 6) gives Cp = gamma T +
# alpha T^3 below 4K, with gamma = 7.0 mJ/(K^2 g-atom) and the Debye
# temperature at 0K 440K.
T (K),Cp (J/(g K)),H-H0 (J/g)
1,.000120,.000060
2,.000242,.000241
3,.000369,.000546
4,.000503,.00098
6,.00082,.00228
8,.00119,.00428
10,.00162,.0071
15,.0031,.0185
20,.0058,.041
25,.0101,.079
30,.0167,.145
40,.0381,.413
50,.0682,.937
60,.103,1.79
70,.139,3.00
80,.173,4.56
90,.204,6.45
100,.232,8.63
120,.278,13.76
140,.314,19.70
160,.342,26.28
180,.365,33.35
200,.383,40.82
220,.397,48.6
240,.410,56.7
260,.422,65.0
280,.433,73.6
300,.445,82.4
''' ),
    'kresch2007_table1.csv' : (
        KRESCH, '10.1103/PhysRevB.75.104301', '''\
# M. Kresch, O. Delaire, R. Stevens, J. Y. Y. Lin and B. Fultz, "Neutron
# scattering measurements of phonons in nickel at elevated temperatures",
# Phys. Rev. B 75 (2007) 104301, Table I (p. 104301-3): lattice parameter a
# (Aa, +-0.005 for all rows, from the elastic scattering), energy scale
# factor Delta of the 10K DOS (Eq. 6) and ratio of mean phonon energies
# <E_T>/<E_10> (Eq. 8). Polycrystal, 99.98% Ni, temperatures within 5K.
T (K),a (Aa),Delta,<E_T>/<E_10>
10,3.513,1.000,1.000
300,3.521,0.988,0.985
575,3.540,0.970,0.963
875,3.559,0.947,0.945
1275,3.585,0.920,0.913
''' ),
    'kresch2007_table2.csv' : (
        KRESCH, '10.1103/PhysRevB.75.104301', '''\
# M. Kresch, O. Delaire, R. Stevens, J. Y. Y. Lin and B. Fultz, Phys. Rev. B
# 75 (2007) 104301, Table II (p. 104301-4): tensor force constants (N/m) of
# the Born-von Karman model to the fifth neighbour fitted to the phonon DOS
# measured at each temperature (the fits convolved with the damped
# oscillator function and the instrument resolution, p. 104301-4), in a
# Cartesian basis with the bond vector <xyz> (units a/2, printed once per
# neighbour, repeated here). No uncertainties printed. Components equal by
# symmetry are not printed (e.g. 3xz = 3xy, 3zz = 3yy).
constant,bond,10 K,300 K,575 K,875 K,1275 K
1xx,110,17.584,17.545,16.584,15.910,13.975
1xy,110,18.976,18.253,18.822,17.670,16.915
1zz,110,-0.391,-0.274,-0.384,-0.316,-0.345
2xx,200,0.975,0.885,1.235,0.920,1.009
2yy,200,-0.610,-0.993,-0.551,-0.559,-0.644
3xx,211,0.593,0.442,0.518,0.440,0.850
3xy,211,0.378,0.340,0.368,0.441,0.357
3yy,211,0.302,0.133,0.220,0.157,0.325
3yz,211,-0.120,-0.128,-0.105,-0.092,-0.106
4xx,220,0.386,0.331,0.314,0.262,0.400
4xy,220,0.517,0.412,0.502,0.444,0.466
4zz,220,-0.218,-0.167,-0.127,-0.153,-0.217
5xx,310,-0.085,-0.065,-0.093,-0.078,-0.092
5xy,310,-0.039,-0.047,-0.031,-0.035,-0.028
5yy,310,0.006,0.003,0.007,0.004,0.006
5zz,310,0.014,0.014,0.014,0.016,0.021
''' ),
    'birgeneau1964_table1.csv' : (
        BIRGENEAU, '10.1103/PhysRev.136.A1359', '''\
# R. J. Birgeneau, J. Cordes, G. Dolling and A. D. B. Woods, "Normal modes
# of vibration in nickel", Phys. Rev. 136 (1964) A1359, Table I (p. A1361):
# phonon frequencies nu (THz) with their errors measured by inelastic
# neutron scattering at 296K on a single crystal (99.97%), stated precision
# about 2%. Branches along [00z], [zzz], [0zz] (from Gamma, z in units of
# 2pi/a) and [0z1] (from X), as printed (the polarisation of T1 and T2 along
# [0zz] is along [0-zz] and [z00]).
branch,zeta,nu_THz,nu_err_THz
[00z]L,0.1,1.71,0.10
[00z]L,0.2,3.12,0.09
[00z]L,0.3,4.42,0.11
[00z]L,0.4,5.58,0.12
[00z]L,0.5,6.54,0.13
[00z]L,0.6,7.34,0.12
[00z]L,0.7,7.94,0.14
[00z]L,0.8,8.34,0.13
[00z]L,0.85,8.50,0.24
[00z]L,0.9,8.56,0.18
[00z]L,0.95,8.65,0.20
[00z]L,1.0,8.55,0.13
[00z]T,0.2,2.03,0.04
[00z]T,0.3,2.99,0.06
[00z]T,0.4,3.83,0.06
[00z]T,0.5,4.49,0.08
[00z]T,0.6,5.12,0.09
[00z]T,0.7,5.67,0.11
[00z]T,0.75,5.83,0.12
[00z]T,0.8,6.01,0.12
[00z]T,0.85,6.07,0.12
[00z]T,0.9,6.23,0.13
[00z]T,0.95,6.24,0.14
[00z]T,1.0,6.27,0.10
[zzz]L,0.1,3.05,0.05
[zzz]L,0.15,4.39,0.07
[zzz]L,0.2,5.60,0.09
[zzz]L,0.25,6.61,0.10
[zzz]L,0.3,7.44,0.14
[zzz]L,0.35,8.14,0.16
[zzz]L,0.4,8.53,0.17
[zzz]L,0.425,8.61,0.24
[zzz]L,0.45,8.79,0.18
[zzz]L,0.475,8.58,0.25
[zzz]L,0.5,8.88,0.17
[zzz]T,0.1,1.33,0.04
[zzz]T,0.15,1.89,0.05
[zzz]T,0.2,2.47,0.05
[zzz]T,0.25,2.99,0.05
[zzz]T,0.3,3.37,0.05
[zzz]T,0.35,3.76,0.05
[zzz]T,0.375,3.90,0.07
[zzz]T,0.4,4.02,0.06
[zzz]T,0.425,4.10,0.08
[zzz]T,0.45,4.26,0.06
[zzz]T,0.475,4.24,0.08
[zzz]T,0.5,4.24,0.06
[0zz]L,0.1,2.34,0.09
[0zz]L,0.2,4.44,0.11
[0zz]L,0.3,6.08,0.10
[0zz]L,0.4,7.25,0.17
[0zz]L,0.5,7.63,0.20
[0zz]L,0.55,7.69,0.27
[0zz]L,0.6,7.68,0.18
[0zz]L,0.65,7.47,0.19
[0zz]L,0.7,7.39,0.17
[0zz]L,0.75,7.30,0.24
[0zz]L,0.8,6.85,0.17
[0zz]L,0.85,6.74,0.25
[0zz]L,0.9,6.54,0.17
[0zz]L,0.95,6.36,0.15
[0zz]T2,0.1,1.28,0.05
[0zz]T2,0.2,2.76,0.10
[0zz]T2,0.3,4.14,0.14
[0zz]T2,0.4,5.50,0.18
[0zz]T2,0.5,6.15,0.12
[0zz]T2,0.6,6.85,0.20
[0zz]T2,0.65,7.22,0.18
[0zz]T2,0.7,7.67,0.15
[0zz]T2,0.75,7.93,0.23
[0zz]T2,0.8,8.13,0.14
[0zz]T2,0.9,8.52,0.17
[0zz]T1,0.2,1.96,0.05
[0zz]T1,0.3,2.81,0.08
[0zz]T1,0.4,3.62,0.09
[0zz]T1,0.5,4.36,0.08
[0zz]T1,0.6,4.98,0.10
[0zz]T1,0.7,5.59,0.12
[0zz]T1,0.8,5.97,0.13
[0zz]T1,0.9,6.26,0.15
[0z1]Lambda,0.5,6.21,0.15
[0z1]Lambda,0.6,6.20,0.12
[0z1]Lambda,0.7,6.40,0.14
[0z1]Lambda,0.8,6.36,0.15
[0z1]Lambda,0.9,6.32,0.16
[0z1]Pi,0.1,8.52,0.20
[0z1]Pi,0.2,8.39,0.15
[0z1]Pi,0.3,8.16,0.16
[0z1]Pi,0.4,7.83,0.14
[0z1]Pi,0.5,7.49,0.14
[0z1]Pi,0.6,7.11,0.13
[0z1]Pi,0.7,6.80,0.12
[0z1]Pi,0.8,6.47,0.12
[0z1]Pi,0.9,6.40,0.11
''' ),
    'birgeneau1964_table2.csv' : (
        BIRGENEAU, '10.1103/PhysRev.136.A1359', '''\
# R. J. Birgeneau, J. Cordes, G. Dolling and A. D. B. Woods, Phys. Rev. 136
# (1964) A1359, Table II (p. A1362): force constants (dyn/cm) of the Born-
# von Karman models fitted to Table I, (a) general forces to the fourth
# neighbour, (b) axially symmetric forces to the fifth. Matrices as
# printed, for the neighbours at a/2 (1,1,0): [[alpha1, gamma1, 0], [gamma1,
# alpha1, 0], [0, 0, beta1]]; (2,0,0): diag(alpha2, beta2, beta2); (2,1,1):
# [[alpha3, gamma3, gamma3], [gamma3, beta3, delta3], [gamma3, delta3,
# beta3]]; (2,2,0) as (1,1,0) with alpha4, beta4, gamma4; (3,1,0): [[alpha5,
# delta5, 0], [delta5, beta5, 0], [0, 0, gamma5]]. In (b) the constants left
# blank follow from axial symmetry: gamma1 = alpha1 - beta1, gamma3 =
# 2(alpha3 - beta3)/3, delta3 = (alpha3 - beta3)/3, gamma4 = alpha4 - beta4,
# gamma5 = (9 beta5 - alpha5)/8, delta5 = 3(alpha5 - beta5)/8. Table III:
# mass 58.71 amu, a = 3.5239 Aa.
neighbour,constant,general_dyn_per_cm,axial_dyn_per_cm
first,alpha1,17178,17720
first,beta1,-26,-1015
first,gamma1,19316,
second,alpha2,880,1148
second,beta2,-519,-998
third,alpha3,626,940
third,beta3,320,182
third,gamma3,453,
third,delta3,-173,
fourth,alpha4,275,459
fourth,beta4,-160,-153
fourth,gamma4,424,
fifth,alpha5,,-363
fifth,beta5,,100
fifth,gamma5,,
fifth,delta5,,
''' ) }

def tables( p ):
    # Numbers of publications, transcribed as printed (see the headers).
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

exfor = [ '11762002', '11355002', '21070002', '11468003', '11732004',
          '21282003', '10501015', '41323003', '30776005' ]

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Ni_sg225.ncmat' )
    fetch.cod_cif( p, 9008476, note = 'Wyckoff 1963 (AMCSD 0011153), used' )
    fetch.cod_cif( p, 9012427, note = 'Jette and Foote 1935, 25C, in kX' )
    fetch.cod_cif( p, 9013024, note = 'Suh et al. 1988, 293K' )
    fetch.mp_cif( p, 23, note = 'DFT' )
    fetch.janaf( p, 'Ni-001', note = 'Cp of crystalline Ni' )
    fetch.exfor( p, exfor )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
