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
# printed, in CSV files). No phonons from DFT are used (see README.md).

import json

from ncdataprep import fetch

BUTT = ( '10.1107/S0108767387011929', (
    'N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44'
    ' (1988) 396' ) )
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )
DESAI = ( '10.1063/1.555794', (
    'P. D. Desai, J. Phys. Chem. Ref. Data 16 (1987) 91' ) )

# Free reprints of the publications, where the table was read.
REPRINTS = {
    'desai1987_table9.csv' : 'https://srd.nist.gov/jpcrdreprint/1.555794.pdf',
}

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row Mo: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), averages of the
# measurements of Table 2. The other rows left out.
element,B_AA2,u_rms_AA,theta_K
Mo,0.25(2),0.098(4),388(15)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row Mo (bcc) of Table 1
# (p. 444): coefficients of their model of the Debye-Waller factor (nu_m in
# THz, T_m in K, the others dimensionless), fitted to the phonon density of
# states of their reference (aa), and of Table 2 (p. 445): B (Aa^2) at 293K
# of the model and measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
Mo,95.94,7.96,382,1.841,2.607,1.461,0.578,0.220(7),0.25(2)
''' ),
    'desai1987_table9.csv' : ( *DESAI, '''\
# Desai, Thermodynamic properties of manganese and molybdenum, J. Phys.
# Chem. Ref. Data 16 (1987) 91, Table 9 (p. 98): recommended low-temperature
# heat capacity Cp (J/(K mol)) of molybdenum in the normal state (below
# 0.912 K the column "nonsuperconductor in magnetic field", the
# superconducting values left out), all other rows. Below the table:
# electronic heat capacity gamma T with gamma = 1.85 +- 0.02 mJ/(K^2 mol),
# H(298.15 K) - H(0 K) = 4585 +- 10 J/mol and S(298.15 K) = 28.592 +- 0.08
# J/(K mol). Text of p. 98: Debye temperature at 0 K 430 +- 20 K (Table 8),
# the values below 4 K from Cp = gamma T + (1943.75/theta_D^3) T^3. Text of
# p. 101: uncertainty of Cp 3% below 10 K and 1.5% from 10 to 298.15 K.
T_K,Cp
0.4,0.000741
0.5,0.000928
0.6,0.00112
0.8,0.00149
0.912,0.00171
1,0.00187
2,0.00390
3,0.00621
4,0.00896
5,0.0121
6,0.0156
7,0.0194
8,0.0237
9,0.0284
10,0.0341
15,0.0834
20,0.213
25,0.428
30,0.770
35,1.265
40,1.909
50,3.698
60,5.912
70,8.079
75,9.112
80,10.094
90,11.910
100,13.498
110,14.875
120,16.101
125,16.658
130,17.178
140,18.099
150,18.889
160,19.571
170,20.154
175,20.420
180,20.662
190,21.113
200,21.521
210,21.890
220,22.228
225,22.388
230,22.540
240,22.821
250,23.064
260,23.275
270,23.461
273.15,23.515
280,23.626
290,23.777
298.15,23.900
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin,
               url = REPRINTS.get( fn, f'https://doi.org/{doi}' ), doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

# Total cross sections of Mo in EXFOR (see README.md for the search).
EXFOR = [ '30413002', '21278015', '21376005', '31594002', '11915002',
          '30795002', '31603002' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Mo_sg229.ncmat' )
    fetch.cod_cif( p, 9008543, note = 'Wyckoff 1963, cited by the file, used' )
    fetch.cod_cif( p, 9012432, note = 'Jette and Foote 1935, 298K' )
    fetch.mp_cif( p, 129, note = 'DFT' )
    fetch.janaf( p, 'Mo-002', note = 'Cp and S of crystalline Mo' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
