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


# Fetches the input files: the data file as it is in NCrystal, CIF files of
# the structures compared, the phonons of phonondb and the heat capacity
# and entropy from the NIST-JANAF tables. Also writes the values of KF
# transcribed from tables of publications: the dielectric constants and
# transverse optical frequency at Gamma (Lowndes and Martin 1969) and the
# temperature factor (Butt et al. 1993), and in TABLES the phonon
# frequencies and models of Buhrer 1970 and the heat capacity and entropy
# of Westrum and Pitzer 1949. EXFOR has no total cross sections of KF in
# the thermal range (see README.md).

from ncdataprep import fetch

# R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473,
# Tables 2, 3 and 6 (pp. 481-483), row F, column K.
lowndes = """\
# R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473:
# static dielectric constant e0 (Table 2, p. 481), frequency w0 of the
# transverse optical mode at Gamma (cm-1, Table 3, p. 482, uncertainty
# about 0.5%) and high-frequency dielectric constant einf (Table 6, p. 483,
# the value at 2K derived from that at 290K, marked * there) of KF.
T_K,e0,w0_invcm,einf
2,5.11,201.5,1.86
290,5.50,194,1.85
"""

# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
# Table 1 (p. 172), row KF.
butt = """\
# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
# Table 1 (p. 172): recommended temperature factors of KF at room
# temperature (293K). Only the mass-weighted average of those of K and F,
# Bbar (Aa^2, with its uncertainty), and the Debye temperature (K) are
# given, from their references [16] (Beg et al., Phys. Status Solidi B 106
# (1981) K43) and [23] (Buhrer, Phys. Status Solidi 41 (1970) 789).
compound,T_K,Bbar_AA2,Bbar_err_AA2,Theta_K,Theta_err_K
KF,293,1.21,0.02,316,3
"""

BUHRER = ( '10.1002/pssb.19700410235',
           'W. Buhrer, Phys. Status Solidi 41 (1970) 789' )
WESTRUM = ( '10.1021/ja01174a012',
            'E. F. Westrum and K. S. Pitzer, J. Am. Chem. Soc. 71 (1949) 1940' )

# Tables of publications, transcribed as printed (see their headers).
TABLES = {
    'buhrer1970_table1.csv' : ( *BUHRER, '''\
# W. Buhrer, Phys. Status Solidi 41 (1970) 789, Table 1 (p. 790): physical
# constants of KF used by the author (literature values, reference numbers
# of the paper in brackets: [13] Wyckoff, [14] Marshall and Miller 1968,
# [15] Hojendahl 1938, [16] Haussuhl 1957, [9] Randall et al. 1964).
quantity,value,unit,unsure
lattice constant a0 [13],5.347,angstrom,0
c11 [14],6.480,10^11 dyn/cm^2,0
c12 [14],1.606,10^11 dyn/cm^2,0
c44 [14],1.252,10^11 dyn/cm^2,0
eps_inf [15],1.85,-,0
eps_0 [16],5.46,-,0
infrared omega0 [9],36.164,10^12 rad/s,0
''' ),
    'buhrer1970_table2.csv' : ( *BUHRER, '''\
# W. Buhrer, Phys. Status Solidi 41 (1970) 789, Table 2 (p. 792): phonon
# frequencies of KF at room temperature measured by inelastic neutron
# scattering (triple axis, constant Q, phonon creation, single crystal with
# [110] along the cylinder axis), in 10^12 rad/s (angular frequency), with
# the errors printed (about 2%, p. 790). zeta = a0 q/2pi, the reduced
# coordinate along [00z], [zz0] and [zzz]. Branches named by their
# polarisation to the wave vector, as printed. Empty: not measured.
direction,zeta,LO,LO_err,TO,TO_err,LA,LA_err,TA,TA_err,unsure
[00z],0.0,,,38.1,0.8,,,,,0
[00z],0.1,,,35.3,0.5,,,,,0
[00z],0.2,,,,,13.5,0.3,6.1,0.2,0
[00z],0.3,55.1,2.6,35.8,0.4,,,,,0
[00z],0.4,,,,,24.3,0.4,11.2,0.2,0
[00z],0.5,48.1,0.5,35.1,0.4,,,,,0
[00z],0.6,,,,,31.1,0.5,14.7,0.2,0
[00z],0.7,42.1,0.3,38.2,0.6,,,,,0
[00z],0.8,40.1,1.4,,,34.3,1.1,16.9,0.4,0
[00z],0.9,42.0,1.0,36.1,0.6,34.7,0.9,,,0
[00z],1.0,41.0,0.3,,,34.8,0.8,17.2,0.4,0
[zz0],0.1,,,36.9,1.0,7.6,0.2,,,0
[zz0],0.2,,,,,15.5,0.4,7.8,0.2,0
[zz0],0.3,55.1,0.6,36.6,0.5,21.8,0.5,,,0
[zz0],0.4,,,,,26.2,0.4,15.7,0.2,0
[zz0],0.5,44.8,1.1,37.1,0.7,29.4,0.8,,,0
[zz0],0.6,,,,,,,23.9,0.2,0
[zz0],0.7,39.5,0.5,38.5,0.6,28.5,0.5,27.1,0.2,0
[zz0],0.8,38.8,0.4,,,25.6,0.3,30.7,0.2,0
[zz0],0.9,,,38.7,0.7,21.3,0.4,32.1,0.3,0
[zz0],1.0,37.4,0.5,,,,,33.8,1.5,0
[zzz],0.05,,,36.3,0.4,,,,,0
[zzz],0.10,,,,,9.3,0.2,5.4,0.2,0
[zzz],0.15,62.3,1.0,36.2,0.7,,,,,0
[zzz],0.20,,,,,18.3,0.3,11.5,0.3,0
[zzz],0.25,,,35.1,0.4,,,,,0
[zzz],0.30,,,,,27.0,0.3,16.0,0.2,0
[zzz],0.35,56.2,1.5,34.3,0.7,,,,,0
[zzz],0.40,,,,,33.0,0.4,20.2,0.2,0
[zzz],0.45,54.1,0.6,32.5,0.8,,,,,0
[zzz],0.50,,,34.7,1.4,35.1,0.4,23.5,0.3,0
''' ),
    'buhrer1970_table3.csv' : ( *BUHRER, '''\
# W. Buhrer, Phys. Status Solidi 41 (1970) 789, Table 3 (p. 793): parameters
# of models I to IV (1 = K, 2 = F, v the volume of the primitive cell).
# I: rigid ion (Kellermann), II: polarisable F, both not fitted. III:
# rigid ion with second neighbours and IV: shell model with both ions
# polarisable, both fitted to the frequencies of Table 2. S.E. is the
# standard error and chi^2 the fitting error of the frequencies.
parameter,units,I,II,III,IV,unsure
A12,e^2/2v,10.840,10.840,10.656,10.760,0
B12,e^2/2v,-1.165,-1.165,-1.397,-1.130,0
A11,e^2/2v,,,0.587,0.317,0
B11,e^2/2v,,,0.008,-0.054,0
A22,e^2/2v,,,-0.916,-0.247,0
B22,e^2/2v,,,0.441,0.085,0
alpha1,A^3,,,,1.233,0
d1,e,,,,-0.060,0
alpha2,A^3,,2.008,,0.455,0
d2,e,,0.144,,0.040,0
Z,e,1.0,1.0,0.882,0.961,0
S.E.,10^12_rad/s,4.15,3.48,2.00,1.35,0
chi^2,-,71.4,48.4,16.8,6.8,0
''' ),
    'westrum1949_table1.csv' : ( *WESTRUM, '''\
# E. F. Westrum and K. S. Pitzer, J. Am. Chem. Soc. 71 (1949) 1940, Table I
# (p. 1942): measured heat capacity of KF (adiabatic calorimetry, 62.553 g
# of KF made by decomposing KHF2 in vacuum), in the order printed (58.99
# before 58.50 K). Cp in defined calories (4.1833 international joules,
# p. 1942) per K and mol of KF (M = 58.096 g), T in K. Accuracy 0.2%,
# several per cent at the lowest temperatures and about 1% above room
# temperature (p. 1941).
T(K),Cp(cal/deg/mol),unsure
16.05,0.1157,0
17.46,0.1647,0
18.55,0.2066,0
19.43,0.2321,0
19.95,0.2609,0
20.70,0.3018,0
21.57,0.3431,0
22.63,0.3995,0
24.91,0.5462,0
27.42,0.7288,0
30.33,0.9457,0
33.97,1.297,0
38.37,1.725,0
43.08,2.219,0
48.28,2.815,0
53.43,3.422,0
58.99,4.066,0
58.50,4.027,0
64.22,4.605,0
67.04,4.893,0
70.51,5.232,0
73.31,5.482,0
80.57,6.143,0
87.81,6.713,0
95.06,7.230,0
102.76,7.704,0
111.41,8.206,0
120.39,8.633,0
129.84,9.046,0
140.10,9.439,0
148.20,9.707,0
157.41,9.933,0
167.19,10.17,0
176.98,10.40,0
186.40,10.57,0
196.10,10.74,0
206.05,10.89,0
215.18,11.03,0
223.28,11.10,0
233.33,11.25,0
244.33,11.33,0
255.45,11.43,0
266.69,11.52,0
277.66,11.61,0
288.86,11.66,0
300.35,11.70,0
311.35,11.79,0
322.63,11.82,0
''' ),
    'westrum1949_table9.csv' : ( *WESTRUM, '''\
# E. F. Westrum and K. S. Pitzer, J. Am. Chem. Soc. 71 (1949) 1940, Table IX
# (p. 1946): the entropy of KF, in defined calories per K and mol of KF.
range(K),method,contribution,total,uncertainty,unsure
0-16.00,Debye extrapolation,0.04,,,0
16.00-298.16,graphical integration,15.87,15.91,0.1,0
298.16-500,analytical integration,6.35,22.26,0.1,0
''' ),
}

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'KF_sg225_PotassiumFlouride.ncmat' )
    fetch.cod_cif( p, 9008652, note = ( 'Wyckoff 1963 (AMCSD), cited by the'
                                        ' data file, a=5.347' ) )
    fetch.cod_cif( p, 1010978, note = ( 'Broch, Oftedal and Pabst 1929,'
                                        ' a=5.3437, compared' ) )
    fetch.mp_cif( p, 463, note = 'DFT, compared' )
    fetch.phonondb( p, 463, '9f410c8e-1a31-4e42-b083-bd3c4b0834e8' )
    fetch.janaf( p, 'F-017', note = ( 'Cp and S of crystalline KF, per mol'
                                      ' of KF' ) )
    for fn, text, origin, doi in (
            ( 'lowndes1969_tables.csv', lowndes, 'R. P. Lowndes and D. H.'
              ' Martin, Proc. R. Soc. Lond. A 308 (1969) 473',
              '10.1098/rspa.1969.0021' ),
            ( 'butt1993_table1.csv', butt, 'N. M. Butt, J. Bashir and M.'
              ' Nasir Khan, Acta Cryst. A49 (1993) 171',
              '10.1107/S0108767392006974' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the tables' ).write_text( text )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
