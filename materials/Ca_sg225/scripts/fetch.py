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
# structures compared, the phonon DOS of the Materials Project, the heat
# capacity from the NIST-JANAF tables, total cross sections from EXFOR, and
# tables of publications (transcribed as printed, in CSV files). phonondb
# has no entry for Ca (see README.md).

from ncdataprep import fetch

STASSIS = ( '10.1103/PhysRevB.27.3303',
            'C. Stassis, J. Zaretsky, D. K. Misemer, H. L. Skriver, B. N. '
            'Harmon and R. M. Nicklow, Phys. Rev. B 27 (1983) 3303' )

ALCOCK = ( '10.1063/1.555935',
           'C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. Ref. '
           'Data 22 (1993) 1' )
HEIROTH = ( '10.1103/PhysRevB.34.6681',
            'M. Heiroth, U. Buchenau, H. R. Schober and J. Evers, Phys. Rev. '
            'B 34 (1986) 6681' )
PENG = ( '10.1107/S010876739600089X',
         'L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. '
         'A52 (1996) 456' )

TABLES = {
    'stassis1983_table1.csv' : ( *STASSIS, '''\
# Stassis, Zaretsky, Misemer, Skriver, Harmon and Nicklow, Phys. Rev. B 27
# (1983) 3303, Table I (p. 3305): phonon frequencies (THz) of fcc Ca
# measured by inelastic neutron scattering on a single crystal at room
# temperature (295K in Figs. 1 and 3), with the errors printed. xi in units
# of 2pi/a. The branches along [0xi1] are labelled Lambda and Pi as
# printed. Columns: direction, xi, branch, frequency, error, unsure (0:
# read without doubt).
direction,xi,branch,nu_THz,err_THz,unsure
[00xi],0.2,L,1.50,0.04,0
[00xi],0.3,L,2.28,0.06,0
[00xi],0.4,L,3.17,0.08,0
[00xi],0.5,L,3.66,0.10,0
[00xi],0.6,L,4.13,0.08,0
[00xi],0.7,L,4.35,0.08,0
[00xi],0.8,L,4.40,0.06,0
[00xi],0.9,L,4.59,0.08,0
[00xi],1.0,L,4.52,0.08,0
[00xi],0.15,T,0.83,0.04,0
[00xi],0.2,T,1.07,0.10,0
[00xi],0.3,T,1.69,0.10,0
[00xi],0.4,T,2.28,0.04,0
[00xi],0.5,T,2.54,0.05,0
[00xi],0.6,T,2.92,0.06,0
[00xi],0.7,T,3.29,0.04,0
[00xi],0.8,T,3.42,0.04,0
[00xi],0.9,T,3.61,0.03,0
[00xi],1.0,T,3.63,0.06,0
[xixixi],0.1,L,1.60,0.08,0
[xixixi],0.15,L,2.32,0.06,0
[xixixi],0.2,L,2.90,0.10,0
[xixixi],0.25,L,3.34,0.06,0
[xixixi],0.3,L,3.90,0.14,0
[xixixi],0.4,L,4.51,0.12,0
[xixixi],0.5,L,4.61,0.08,0
[xixixi],0.2,T,1.26,0.04,0
[xixixi],0.3,T,1.81,0.05,0
[xixixi],0.4,T,2.16,0.04,0
[xixixi],0.5,T,2.36,0.06,0
[xixi0],0.1,L,1.29,0.04,0
[xixi0],0.15,L,1.78,0.04,0
[xixi0],0.2,L,2.44,0.03,0
[xixi0],0.3,L,3.22,0.04,0
[xixi0],0.4,L,3.94,0.04,0
[xixi0],0.5,L,4.14,0.10,0
[xixi0],0.6,L,4.19,0.05,0
[xixi0],0.7,L,4.04,0.04,0
[xixi0],0.8,L,3.84,0.06,0
[xixi0],0.9,L,3.68,0.06,0
[xixi0],0.3,T2,2.42,0.09,0
[xixi0],0.4,T2,2.91,0.03,0
[xixi0],0.5,T2,3.50,0.07,0
[xixi0],0.6,T2,4.14,0.04,0
[xixi0],0.7,T2,4.39,0.04,0
[xixi0],0.8,T2,4.61,0.03,0
[xixi0],0.9,T2,4.70,0.03,0
[xixi0],1.0,T2,4.62,0.04,0
[xixi0],0.2,T1,0.80,0.04,0
[xixi0],0.3,T1,1.15,0.04,0
[xixi0],0.4,T1,1.64,0.04,0
[xixi0],0.5,T1,2.01,0.08,0
[xixi0],0.6,T1,2.63,0.03,0
[xixi0],0.7,T1,3.02,0.03,0
[xixi0],0.8,T1,3.14,0.10,0
[xixi0],0.9,T1,3.30,0.08,0
[xixi0],1.0,T1,3.63,0.06,0
[0xi1],0.1,Lambda,3.64,0.06,0
[0xi1],0.2,Lambda,3.50,0.06,0
[0xi1],0.3,Lambda,3.29,0.06,0
[0xi1],0.4,Lambda,3.09,0.06,0
[0xi1],0.5,Lambda,2.89,0.09,0
[0xi1],0.2,Pi,4.62,0.04,0
[0xi1],0.4,Pi,4.42,0.06,0
[0xi1],0.6,Pi,4.16,0.08,0
[0xi1],0.8,Pi,3.79,0.03,0
''' ),
    'stassis1983_table2.csv' : ( *STASSIS, '''\
# Stassis et al., Phys. Rev. B 27 (1983) 3303, Table II (p. 3306): atomic
# force constants (dyn/cm) of an eight-neighbour Born-von Karman fit to the
# phonons of Table I, with four axially symmetric constraints, and the
# elastic constants of the fit (10^12 dyn/cm^2, no errors printed). The
# first constraint is printed 8(5ZZ)=9(5YY)-5YX: it is 8(5ZZ)=9(5YY)-5XX,
# which the printed values obey (-862.4 against -862.6). Neighbours 1 to 8
# are at (110), (200), (211), (220), (310), (222), (321) and (400), in
# units of a/2. Columns: constant, value, error, units, unsure.
constant,value,err,units,unsure
1XX,3865.4,67,dyn/cm,0
1ZZ,-19.9,120.3,dyn/cm,0
1XY,3918.6,117.6,dyn/cm,0
2XX,-1043.2,109.7,dyn/cm,0
2YY,71.6,66,dyn/cm,0
3XX,327.0,77.3,dyn/cm,0
3YY,-68.6,42.8,dyn/cm,0
3YZ,169.3,57.1,dyn/cm,0
3XZ,124.0,24.3,dyn/cm,0
4XX,76.3,35.0,dyn/cm,0
4ZZ,105.7,56.5,dyn/cm,0
4XY,-210.6,122.5,dyn/cm,0
5XX,-30.2,66.6,dyn/cm,0
5YY,-99.2,34.1,dyn/cm,0
5ZZ,-107.8,43.2,dyn/cm,0
5XY,25.9,33.3,dyn/cm,0
6XX,34.2,29.1,dyn/cm,0
6YZ,89.1,64.9,dyn/cm,0
7XX,-52.7,32.1,dyn/cm,0
7YY,104.4,37.4,dyn/cm,0
7ZZ,14.3,20.1,dyn/cm,0
7YZ,-4.7,8.3,dyn/cm,0
7XZ,-7.0,12.5,dyn/cm,0
7XY,-14.0,18.6,dyn/cm,0
8XX,-25.0,104.3,dyn/cm,0
8YY,-42.6,63.8,dyn/cm,0
c11,0.27801,,1e12 dyn/cm^2,0
c44,0.16304,,1e12 dyn/cm^2,0
c12,0.18225,,1e12 dyn/cm^2,0
''' ),
    'alcock1993_tables4-9_4-10.csv' : ( *ALCOCK, '''\
# C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. Ref. Data 22
# (1993) 1, p. 47: adopted Cp and entropy S (J/(K mol)) of alpha-Ca (fcc),
# Table 4-9 from 5 to 298.15 K and Table 4-10 from 300 K to the transition
# at 716 K (the row 716.00 (alpha)), digits as printed. Table 4-9 also
# prints in parentheses 8.202 at 40 K, 18.034 at 80 K and 25.781 at
# 298.15 K (Table 4-10: 25.78 and 42.54 at 298.15 K): the first values are
# kept. Columns: T, Cp, S.
T_K,cp_J_per_K_mol,s_J_per_K_mol
5,0.0256,0.0151
10,0.1948,0.0989
15,0.6483,0.2467
20,1.5920,0.5515
25,2.9408,1.0451
30,4.5790,1.7226
35,6.3840,2.5627
40,8.2314,3.5360
45,9.946,4.6099
50,11.227,5.7262
60,13.560,7.9786
70,15.982,10.251
80,18.017,12.527
90,19.327,14.729
100,20.319,16.819
120,21.746,20.659
140,22.730,24.089
160,23.448,27.174
180,23.994,29.968
200,24.420,32.519
220,24.761,34.863
240,25.045,37.030
260,25.291,39.045
280,25.518,40.928
298.15,25.719,42.536
300,25.80,42.70
400,27.11,50.29
500,28.73,56.51
600,30.51,61.90
700,32.40,66.75
716,32.71,67.48
''' ),
    'heiroth1986_table2.csv' : ( *HEIROTH, '''\
# M. Heiroth, U. Buchenau, H. R. Schober and J. Evers, Phys. Rev. B 34
# (1986) 6681, Table II (p. 6683): axially symmetric force constants (N/m)
# of three-neighbour Born-von Karman fits to the phonons of
# polycrystalline fcc Ca measured at 100, 293, 680 and 705 K, digits as
# printed. Columns: T and the constants 1xx 1zz 1xy 2xx 2yy 3xx 3yy 3yz
# 3xz.
T_K,1xx,1zz,1xy,2xx,2yy,3xx,3yy,3yz,3xz
100,4.472,0.293,4.180,-1.000,-0.112,0.020,-0.042,0.021,0.041
293,4.223,0.236,3.988,-0.902,-0.190,0.056,-0.028,0.028,0.056
680,4.321,0.153,4.168,-0.472,-0.430,-0.040,-0.069,0.010,0.020
705,4.267,0.064,4.202,-0.506,-0.464,-0.027,-0.051,0.008,0.016
''' ),
    'peng1996_table1.csv' : ( *PENG, '''\
# L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52
# (1996) 456, Table 1 (p. 458), column Ca (F.c.c.): Debye-Waller factors B
# (Aa^2) calculated from the phonon densities of states compiled by Sears
# and Shelley 1991, digits as printed. Columns: T, B.
T_K,B_Aa2
85,0.5805
90,0.6146
110,0.7511
120,0.8194
130,0.8876
140,0.9558
160,1.0922
170,1.1603
180,1.2285
190,1.2966
210,1.4328
220,1.5008
230,1.5688
240,1.6368
260,1.7728
270,1.8407
280,1.9086
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Ca_sg225.ncmat' )
    fetch.cod_cif( p, 9011033, note = 'Bernstein and Smith 1959, 26C, used' )
    fetch.cod_cif( p, 9008464, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, no temperature' ) )
    fetch.cod_cif( p, 9012731, note = 'Schottmiller et al. 1958, 25C' )
    fetch.mp_cif( p, 45, note = 'DFT' )
    fetch.mp_phonon_dos( p, 45, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                         'cell' ) )
    fetch.janaf( p, 'Ca-002', note = 'Cp of crystalline alpha-Ca (fcc)' )
    fetch.exfor( p, [ '30467002', '23531002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
