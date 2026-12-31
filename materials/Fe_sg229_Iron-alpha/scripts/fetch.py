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
DESAI = ( '10.1063/1.555761', (
    'P. D. Desai, J. Phys. Chem. Ref. Data 15 (1986) 967' ) )

# Free reprints of the publications, where the table was read.
REPRINTS = {
    'desai1986_table1.csv' : 'https://srd.nist.gov/jpcrdreprint/1.555761.pdf',
}

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row Fe: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), averages of the
# measurements of Table 2. The other rows left out.
element,B_AA2,u_rms_AA,theta_K
Fe,0.35(1),0.115(2),431(6)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row Fe (bcc) of Table 1
# (p. 444): coefficients of their model of the Debye-Waller factor (nu_m in
# THz, T_m in K, the others dimensionless), fitted to the phonon density of
# states of their reference (q), and of Table 2 (p. 445): B (Aa^2) at 293K
# of the model and measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
Fe,55.847,9.54,458,3.079,3.310,1.602,0.522,0.34(1),0.35(1)
''' ),
    'desai1986_table1.csv' : ( *DESAI, '''\
# Desai, Thermodynamic properties of iron and silicon, J. Phys. Chem. Ref.
# Data 15 (1986) 967, Table 1 (p. 968): recommended low-temperature heat
# capacity Cp (J/(K mol)) of iron, all rows. Below the table: electronic
# heat capacity gamma T with gamma = 4.942 +- 0.11 mJ/(K^2 mol), H(298.15
# K) - H(0 K) = 4481 +- 10 J/mol and S(298.15 K) = 27.085 +- 0.08 J/(K mol).
# Text of p. 968: Debye temperature at 0 K 465 +- 3 K, the values below 5 K
# from Cp = gamma T + (1943.75/theta_D^3) T^3. Text of p. 972: uncertainty
# of Cp 3% below 10 K and 1.5% from 10 to 298.15 K.
T_K,Cp
1,0.004961
2,0.01004
3,0.01535
4,0.02101
5,0.02713
6,0.0335
7,0.0406
8,0.0487
9,0.0583
10,0.0698
15,0.138
20,0.256
25,0.456
30,0.743
40,1.552
50,2.804
60,4.496
70,6.534
75,7.538
80,8.518
90,10.338
100,12.067
110,13.555
120,14.879
125,15.482
130,16.067
140,17.120
150,18.080
160,18.895
170,19.652
175,20.011
180,20.336
190,20.952
200,21.503
210,21.981
220,22.423
225,22.640
230,22.847
240,23.245
250,23.612
260,23.962
270,24.282
273.15,24.380
280,24.580
290,24.864
298.15,25.084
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

# Total cross sections of Fe in EXFOR (see README.md for the search).
EXFOR = [ '13733005', '11714002', '11714003', '11714004', '11732002',
          '11732014', '11732016', '30177002' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Fe_sg229_Iron-alpha.ncmat' )
    fetch.cod_cif( p, 9008536, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 9006588, note = 'Zhang and Guyot 1999, 300K' )
    fetch.cod_cif( p, 9013414, note = 'Davey 1925' )
    fetch.cod_cif( p, 9013463, note = 'Jette and Foote 1935' )
    fetch.mp_cif( p, 13, note = 'DFT' )
    fetch.janaf( p, 'Fe-004', note = 'Cp and S of crystalline Fe' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
