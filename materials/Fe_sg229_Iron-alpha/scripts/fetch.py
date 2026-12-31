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
ABOU = ( None, (
    'H. E. Abou-Helal, Neutron scattering studies of lattice vibrations in'
    ' b.c.c. metals, M.Sc. thesis, McMaster University (1967)' ) )
DORNES = ( '10.1038/s41586-018-0822-7', (
    'C. Dornes et al., The ultrafast Einstein-de Haas effect, Nature 565'
    ' (2019) 209' ) )

# Free reprints of the publications, where the table was read.
_abou = 'https://macsphere.mcmaster.ca/bitstream/11375/13146/1/fulltext.pdf'
REPRINTS = {
    'desai1986_table1.csv' : 'https://srd.nist.gov/jpcrdreprint/1.555761.pdf',
    'abouhelal1967_table3.csv' : _abou,
    'abouhelal1967_table4.csv' : _abou,
    'abouhelal1967_table5.csv' : _abou,
    'dornes2019_edt1.csv' : 'https://arxiv.org/pdf/1804.07159v2',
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
    'abouhelal1967_table3.csv' : ( *ABOU, '''\
# Abou-Helal, M.Sc. thesis, McMaster University (1967), Table 3 (p. 51):
# frequencies (1e12 c/s, THz) of phonons of bcc iron at room temperature,
# measured at Chalk River, all rows, with the errors printed. Direction as
# [x00] etc. (x the reduced wave vector in units 2pi/a), the column of the
# table where a direction has two columns without labels, and the branch:
# as printed for [1/2 1/2 x] and [xx1], else the polarisation of the
# column (not printed: the transverse branches are the lower ones at small
# x, T2 polarised along [001]). Text of p. 53: the value at x=0.875 of
# [xxx] T, 8.40+-0.25, is the one after separating the longitudinal
# phonon (8.17+-0.17 before).
direction,column,branch,x,nu_THz,err_THz
[x00],left,T,0.25,3.23,0.04
[x00],left,T,0.50,5.94,0.03
[x00],left,T,0.75,7.74,0.06
[x00],left,T,1.00,8.52,0.10
[x00],right,L,0.25,4.49,0.06
[x00],right,L,0.50,7.44,0.08
[x00],right,L,0.75,8.64,0.13
[x00],right,L,1.00,8.52,0.10
[xxx],left,T,0.125,2.22,0.06
[xxx],left,T,0.250,4.56,0.06
[xxx],left,T,0.375,6.26,0.06
[xxx],left,T,0.500,7.15,0.08
[xxx],left,T,0.625,7.90,0.10
[xxx],left,T,0.750,8.24,0.10
[xxx],left,T,0.875,8.40,0.25
[xxx],left,T,1.000,8.52,0.10
[xxx],right,L,0.125,4.52,0.05
[xxx],right,L,0.250,7.72,0.04
[xxx],right,L,0.375,8.38,0.11
[xxx],right,L,0.500,7.15,0.08
[xxx],right,L,0.625,5.78,0.08
[xxx],right,L,0.750,6.22,0.08
[xxx],right,L,0.875,7.72,0.10
[xxx],right,L,1.000,8.52,0.10
[xx0],left,T2,0.125,2.31,0.05
[xx0],left,T2,0.250,4.45,0.03
[xx0],left,T2,0.375,5.92,0.03
[xx0],left,T2,0.500,6.49,0.08
[xx0],right,L,0.125,3.58,0.08
[xx0],right,L,0.250,6.63,0.14
[xx0],right,L,0.375,8.82,0.12
[xx0],right,L,0.500,9.19,0.16
[1/2 1/2 x],,Lambda,0.00,6.49,0.08
[1/2 1/2 x],,Lambda,0.25,6.75,0.18
[1/2 1/2 x],,Lambda,0.50,7.15,0.08
[1/2 1/2 x],,Lambda,0.75,6.75,0.18
[1/2 1/2 x],,Lambda,1.00,6.49,0.08
[1/2 1/2 x],,Pi,0.00,4.56,0.08
[1/2 1/2 x],,Pi,0.25,5.58,0.05
[1/2 1/2 x],,Pi,0.50,7.15,0.08
[1/2 1/2 x],,Pi,0.75,8.63,0.09
[xx1],,Lambda,0.00,8.52,0.10
[xx1],,Lambda,0.25,6.87,0.10
[xx1],,Lambda,0.50,4.56,0.08
[xx1],,Pi2,0.00,8.52,0.10
[xx1],,Pi2,0.25,7.36,0.10
[xx1],,Pi2,0.50,6.49,0.08
''' ),
    'abouhelal1967_table4.csv' : ( *ABOU, '''\
# Abou-Helal, M.Sc. thesis, McMaster University (1967), Table 4 (p. 52):
# frequencies (1e12 c/s, THz) of phonons of bcc iron at room temperature,
# measured with the triple axis spectrometer of McMaster University, all
# rows (branch labels as printed, column headings blank there).
direction,column,branch,x,nu_THz,err_THz
[xx0],,T1,0.0625,0.80,0.03
[xx0],,T1,0.1250,1.63,0.04
[xx0],,T1,0.1875,2.40,0.04
[xx0],,T1,0.250,3.13,0.04
[xx0],,T1,0.375,4.20,0.05
[xx0],,T1,0.500,4.53,0.05
[x00],,T,0.125,1.66,0.06
[x00],,T,0.1875,2.48,0.04
[x00],,T,0.250,3.39,0.05
''' ),
    'abouhelal1967_table5.csv' : ( *ABOU, '''\
# Abou-Helal, M.Sc. thesis, McMaster University (1967), Table 5 (p. 64):
# Born-von Karman fifth neighbour general force constants of bcc iron at
# room temperature (1e4 dyn/cm = 10 N/m), fitted to the phonons of Tables 3
# and 4, with the symbols and components printed for the neighbour at
# (a/2)(111) etc. Footnote: the error is about 0.025e4 dyn/cm unless given
# (err empty).
neighbour,symbol,component,value,err
111,alpha1,xx,1.628,
111,beta1,xy,1.507,0.05
200,alpha2,xx,1.552,0.10
200,beta2,yy,0.054,0.007
220,alpha3,xx,0.118,
220,beta3,zz,-0.088,
220,gamma3,xy,0.127,
311,alpha4,xx,-0.023,
311,beta4,yy,0.024,
311,gamma4,yz,0.039,0.03
311,delta4,xz,0.007,0.02
222,alpha5,xx,-0.046,
222,beta5,xy,-0.03,0.05
''' ),
    'dornes2019_edt1.csv' : ( *DORNES, '''\
# Dornes et al., Nature 565 (2019) 209, Extended Data Table 1 (p. 38 of
# arXiv:1804.07159v2): force constants (N/m) of a fifth neighbour
# Born-von Karman model of bcc iron at 300K, quoted there from Minkiewicz,
# Shirane and Nathans, Phys. Rev. 162 (1967) 528, as matrices for the
# neighbour at (a/2)(111) etc. Component: a position of the symbol in its
# matrix (the others follow by symmetry). No errors printed.
neighbour,symbol,component,value
111,alpha1,xx,16.88
111,beta1,xy,15.01
200,alpha2,xx,14.63
200,beta2,yy,0.55
220,alpha3,xx,0.92
220,beta3,zz,-0.57
220,gamma3,xy,0.69
311,alpha4,xx,-0.12
311,beta4,yy,0.03
311,gamma4,yz,0.52
311,delta4,xy,0.007
222,alpha5,xx,-0.29
222,beta5,xy,0.32
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin,
               url = REPRINTS.get( fn, f'https://doi.org/{doi}' ),
               **( { 'doi' : doi } if doi else {} ),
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
