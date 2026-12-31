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
# structures compared (the cited Wyckoff entry, precision cells near room
# temperature, the neutron refinement of Houben et al. 2023), the structure
# and phonons of the Materials Project, and total cross sections of carbon
# above 1 eV from EXFOR (see README.md), and writes the values of the heat
# capacity table of NBS Monograph 21 and of the measured dispersion of
# Warren et al. 1967. input/materialsproject.md is kept.

from ncdataprep import fetch

EXFOR = [ '11026005', '11361002', '11020003', '21144002' ]

MONO21 = ( '10.6028/NBS.MONO.21', (
    'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)' ) )

WARREN = ( '10.1103/PhysRev.158.805', (
    'J. L. Warren, J. L. Yarnell, G. Dolling and R. A. Cowley, Phys. Rev.'
    ' 158 (1967) 805' ) )
WARREN_SAMPLE = '''\
# Sample (p. 805): the Oppenheimer diamond, 253.7 carat, pale yellow,
# uncut gem-quality type I single crystal, mosaic about 0.22 deg, a =
# 3.5672 Aa. Inelastic neutron scattering at 296 K. Errors (err_ columns)
# as printed. The labels Sigma1(O) and Sigma3(O) rest on model
# eigenvectors (p. 806). unsure: 0 read without doubt.
'''

TABLES = {
    'corruccini1960_diamond.csv' : ( *MONO21, '''\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 16), columns Diamond: smoothed specific heat Cp (J/(g K)) and
# enthalpy H-H0 (printed as J/g) from 10 to 300K, from Burk and Friedberg
# 1958, Desnoyers and Morrison 1958 and DeSorbo 1953. Stated accuracy at
# best about 1% up to 20K and 0.2% above 40K. Table 3 (p. 6) gives the
# Debye temperature at 0K as 2200K (T^3 law up to 50K). The printed H-H0 is
# 2.87 times the integral of the printed Cp (12.011/4.184: values in
# cal/mol), so only Cp is used.
T (K),Cp (J/(g K)),H-H0 (J/g)
10,.000018,.00017
15,.000053,.00066
20,.000122,.00187
25,.000235,.00438
30,.000404,.00887
40,.000979,.0278
50,.00195,.0688
60,.00341,.144
70,.00592,.276
80,.00934,.489
90,.0140,.821
100,.0204,1.31
120,.0390,2.97
140,.0658,5.94
160,.102,10.7
180,.145,17.8
200,.195,27.5
220,.252,40.3
240,.314,56.6
260,.380,76.5
280,.447,100
300,.518,128
''' ),
    'warren1967_table1.csv' : ( *WARREN, '''\
# J. L. Warren et al., Phys. Rev. 158 (1967) 805, Table I (p. 807):
# angular frequency omega (1e14 rad/s) against the reduced wave vector
# q/qmax for phonons along Sigma, [110], branches Sigma4, Sigma3 (acoustic
# A and optic O), Sigma1 (A and O) and Sigma2. q/qmax = 1 is the zone
# boundary point X. Blank: no entry. At q/qmax = 1 the value 2.23 is
# printed between the Sigma3(O) and Sigma2 columns.
''' + WARREN_SAMPLE + '''\
q_over_qmax,Sigma4,err_Sigma4,Sigma3_A,err_Sigma3_A,Sigma1_A,err_Sigma1_A,\
Sigma3_O,err_Sigma3_O,Sigma2,err_Sigma2,Sigma1_O,err_Sigma1_O,unsure
0.2,,,,,,,2.45,0.03,,,2.46,0.08,0
0.3,0.82,0.03,0.85,0.05,1.18,0.08,2.41,0.03,2.37,0.02,2.42,0.04,0
0.4,1.01,0.02,1.09,0.09,1.44,0.04,2.40,0.07,,,2.37,0.03,0
0.5,1.17,0.02,1.39,0.05,1.61,0.03,2.32,0.02,2.22,0.02,2.32,0.06,0
0.6,1.31,0.02,1.62,0.04,1.74,0.02,2.15,0.02,,,2.34,0.10,0
0.65,,,1.74,0.04,,,,,,,,,0
0.7,1.41,0.03,1.87,0.03,1.85,0.02,1.97,0.02,2.11,0.04,2.32,0.06,0
0.75,,,1.83,0.03,,,1.97,0.04,,,,,0
0.8,1.46,0.05,1.72,0.01,1.98,0.02,2.07,0.03,,,2.32,0.04,0
0.85,,,1.67,0.07,,,2.15,0.03,,,,,0
0.9,1.50,0.07,1.58,0.09,2.00,0.04,,,2.02,0.04,2.28,0.04,0
1.0,1.52,0.06,1.52,0.06,2.02,0.05,2.23,0.04,,,2.23,0.04,0
''' ),
    'warren1967_table2.csv' : ( *WARREN, '''\
# J. L. Warren et al., Phys. Rev. 158 (1967) 805, Table II (p. 807):
# angular frequency omega (1e14 rad/s) against zeta for phonons along the
# symmetry line Z, q = 2 pi (1,zeta,0)/a, lower (L), middle (M) and upper
# (U) branches. Blank: no entry.
''' + WARREN_SAMPLE + '''\
zeta,Z_L,err_Z_L,Z_M,err_Z_M,Z_U,err_Z_U,unsure
0.16,,,1.98,0.10,,,0
0.33,1.62,0.02,,,2.2,0.1,0
0.50,1.73,0.02,1.87,0.1,,,0
0.67,,,1.97,0.06,,,0
0.84,,,2.01,0.06,,,0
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
    # Written by a search across materials, kept as it is.
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'C_sg227_Diamond.ncmat' )
    fetch.cod_cif( p, 9008564, note = 'Wyckoff 1963 (AMCSD 0011242), cited' )
    fetch.cod_cif( p, 9012290, note = 'Straumanis and Aka 1951, 293.15K' )
    fetch.cod_cif( p, 9011997, note = 'Hom et al. 1975, 298.15K' )
    fetch.cod_cif( p, 2300702, note = ( 'Houben et al. 2023, neutron powder, '
                                        '293K, Uiso' ) )
    fetch.mp_cif( p, 66, note = 'DFT' )
    fetch.mp_phonon_dos( p, 66, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                         'cell' ) )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
