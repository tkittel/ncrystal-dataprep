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
# printed, in CSV files). Also the provenance of the points digitised once
# from a figure (kept in input/). No phonons from DFT are used (see
# README.md).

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
MAUGER = ( '10.1103/PhysRevB.90.064303', (
    'L. Mauger, M. S. Lucas, J. A. Munoz, S. J. Tracy, M. Kresch, Y. Xiao,'
    ' P. Chow and B. Fultz, Phys. Rev. B 90 (2014) 064303, Supplemental'
    ' Material' ) )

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
    'mauger2014_table1.csv' : ( *MAUGER, '''\
# Mauger et al., Phys. Rev. B 90 (2014) 064303, Supplemental Material,
# Table I (p. 1): vibrational entropy (k_B per atom) of the phonon spectra
# of bcc 57Fe (95% enriched foil) measured by nuclear resonant inelastic
# X-ray scattering at each temperature (T within +-20K, p. 2 of the paper).
# No errors printed. Two rows at 300K as printed.
T_K,S_vib_kB
30,0.020
50,0.114
130,1.122
298,3.115
299,3.145
300,3.160
300,3.135
510,4.747
523,4.781
595,5.206
647,5.489
687,5.702
740,5.916
773,6.080
805,6.240
842,6.400
870,6.492
900,6.627
923,6.713
934,6.777
962,6.888
963,6.877
981,6.962
1000,7.007
1003,7.034
1010,7.066
1023,7.104
1024,7.108
1033,7.146
1034,7.232
1039,7.208
1081,7.383
1090,7.432
1123,7.585
1135,7.557
1150,7.612
1158,7.666
1180,7.751
''' ),
    'mauger2014_table2.csv' : ( *MAUGER, '''\
# Mauger et al., Phys. Rev. B 90 (2014) 064303, Supplemental Material,
# Table II (p. 2): force constants (N/m) of the first and second neighbours
# fitted to the phonon spectrum at each temperature (nXY: component XY of
# the matrix of neighbour n), the others fixed to the room temperature
# values of Minkiewicz et al. 1967 printed in the caption: 3XX=0.92,
# 3XY=0.69, 3ZZ=-0.57, 4XX=-0.12, 4XZ=0.0007, 4YY=0.03, 4YZ=0.520,
# 5XX=-0.29, 5XY=0.32. No errors printed.
T_K,1XX,1XY,2XX,2YY
30,17.79,15.57,16.87,0.42
50,17.53,15.66,16.79,0.30
130,17.36,15.54,17.07,0.44
298,16.34,15.60,17.49,1.50
299,16.37,15.37,16.58,1.15
300,15.78,15.63,17.20,2.31
300,16.62,14.89,15.67,0.63
510,15.34,14.77,14.91,1.29
523,15.92,15.17,15.25,1.30
595,14.86,15.09,15.74,1.76
647,14.84,14.68,13.51,1.63
687,14.05,15.05,14.97,2.05
740,14.82,14.73,14.34,1.09
773,13.52,15.17,15.06,2.39
805,13.45,14.81,14.04,1.73
842,13.27,14.78,14.25,2.06
870,13.19,14.91,14.12,2.02
900,12.67,14.63,12.99,2.55
923,12.88,14.94,13.93,2.08
934,12.53,14.82,13.83,2.25
962,12.35,14.80,13.52,1.85
963,12.33,14.82,13.56,2.50
981,12.27,14.69,13.22,2.19
1000,12.34,14.69,13.32,2.31
1003,12.21,14.53,11.20,2.25
1010,12.27,14.75,12.55,1.98
1023,12.10,14.90,12.37,2.43
1024,12.15,14.71,12.70,2.24
1033,11.82,14.99,12.62,2.35
1034,11.52,14.60,11.84,2.07
1039,11.91,14.37,11.28,2.10
1081,12.07,14.44,10.88,1.10
1090,11.52,14.45,11.03,2.00
1123,10.83,13.89,11.06,2.18
1135,11.47,14.47,11.07,1.93
1150,11.23,14.53,11.42,1.75
1158,10.96,14.27,10.59,2.03
1180,10.83,14.51,11.56,1.98
''' ),
    'mauger2014_table3.csv' : ( *MAUGER, '''\
# Mauger et al., Phys. Rev. B 90 (2014) 064303, Supplemental Material,
# Table III (p. 3): as Table II, with the first four neighbours fitted, the
# fifth fixed to 5XX=-0.29, 5XY=0.32 (caption). No errors printed.
T_K,1XX,1XY,2XX,2YY,3XX,3XY,3ZZ,4XX,4XZ,4YY,4YZ
30,17.71,15.36,16.92,-1.14,2.070,1.090,-0.50,-0.270,-0.137,-0.045,0.650
50,17.69,15.47,16.08,-0.12,1.130,0.369,-0.37,-0.451,-0.054,0.146,0.505
130,17.49,15.40,16.84,0.32,1.100,0.723,-0.55,-0.653,-0.029,0.151,0.320
298,17.50,15.04,16.18,0.26,1.160,0.355,-0.44,-0.799,-0.187,0.087,0.534
299,17.00,15.15,14.69,1.01,0.707,0.348,0.20,-0.645,-0.029,0.164,0.418
300,16.67,14.96,14.46,1.33,0.505,0.496,-0.03,-0.474,0.074,0.216,0.367
300,16.89,15.37,14.79,1.02,1.100,0.547,0.71,-0.565,-0.101,-0.030,0.569
510,16.43,14.45,12.12,1.78,-0.003,0.271,1.02,-0.752,-0.342,0.130,0.170
523,16.55,14.92,14.38,1.00,0.965,0.720,0.22,-0.393,-0.202,-0.155,0.287
595,16.15,14.72,13.23,0.89,0.752,0.029,0.46,-0.373,-0.022,-0.078,0.653
647,14.13,15.37,10.24,2.31,0.390,2.050,1.98,0.572,0.113,0.025,0.392
687,14.34,15.40,11.97,2.85,-0.207,1.150,1.73,0.459,0.003,-0.139,0.377
740,15.73,14.47,13.06,0.76,0.777,0.110,0.29,-0.144,-0.107,-0.261,0.560
773,14.72,14.97,13.12,2.22,0.041,1.690,0.97,0.081,-0.564,-0.201,-0.229
805,14.04,14.36,15.15,-0.15,1.560,2.830,0.05,0.574,-0.683,-0.607,-0.206
842,14.41,14.43,13.58,1.15,1.010,0.007,-0.05,-0.086,-0.133,-0.362,0.556
870,14.56,14.61,12.36,0.80,0.983,1.250,1.18,-0.279,-0.521,-0.347,0.130
900,14.40,14.34,8.15,4.38,-1.270,-0.239,3.13,-0.761,-0.609,-0.054,0.013
923,13.90,14.80,11.97,1.60,0.804,0.260,0.79,-0.370,-0.026,-0.223,0.537
934,13.77,14.62,12.05,2.07,0.399,0.207,1.02,-0.206,-0.263,-0.327,0.427
962,14.77,14.08,9.50,-0.25,1.050,0.069,1.57,-1.090,-0.380,-0.142,0.683
963,14.27,14.29,11.19,2.34,0.088,-0.744,1.10,-0.660,-0.445,-0.216,0.537
981,11.88,15.23,9.96,3.55,-0.519,1.370,2.27,1.350,0.180,-0.311,0.624
1000,12.33,15.00,10.41,3.93,-0.857,1.060,1.56,0.757,0.024,0.019,0.484
1003,12.94,15.17,7.88,3.52,-0.649,0.186,3.23,0.469,-0.363,-0.337,1.130
1010,13.57,14.86,8.38,3.60,-0.976,-0.529,3.02,0.116,-0.271,-0.355,0.913
1023,12.35,15.62,7.62,4.16,-1.020,0.773,3.85,0.741,-0.219,-0.208,0.778
1024,11.64,15.36,7.80,4.44,-1.060,1.320,3.36,1.060,0.123,-0.042,0.758
1033,12.18,15.42,9.59,3.46,-0.845,-0.675,2.43,0.863,0.250,-0.094,2.000
1034,13.82,14.17,6.52,4.05,-1.660,-1.910,3.39,-0.875,-0.495,-0.039,1.080
1039,13.13,14.31,6.17,4.10,-1.490,-1.250,3.39,-0.268,-0.057,0.035,1.180
1081,13.55,14.32,8.58,1.10,0.271,0.136,1.74,-0.149,-0.423,-0.446,0.495
1090,13.32,13.99,9.75,1.76,0.246,1.380,1.52,-0.401,-0.779,-0.536,-0.179
1123,10.34,14.41,8.54,3.47,-0.479,1.270,2.30,1.320,0.006,-0.397,0.754
1135,13.15,14.33,8.55,1.74,0.370,-0.554,2.12,-0.326,-0.349,-0.541,0.772
1150,14.18,13.87,6.43,2.59,-0.921,-1.850,2.78,-1.230,-0.695,-0.148,0.757
1158,11.26,14.63,7.53,3.15,-0.464,-0.543,2.49,0.352,0.114,-0.139,1.350
1180,10.02,14.93,8.50,3.90,-1.110,1.300,1.70,1.440,0.130,0.128,0.733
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

def digitised( p ):
    # Points digitised once from figures (see the headers of the files).
    doi = MAUGER[0]
    f = p.add( 'mauger2014_fig1.csv', origin = (
        'L. Mauger, M. S. Lucas, J. A. Munoz, S. J. Tracy, M. Kresch, Y. Xiao,'
        ' P. Chow and B. Fultz, Phys. Rev. B 90 (2014) 064303' ),
               url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', retrieved = '2027-01-01',
               note = 'points digitised from Fig. 1 (vertices of the curves'
               ' extracted from the vector graphics of the PDF by a script),'
               ' see the header of the file' )
    assert f.exists(), f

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
    digitised( p )
    p.write()

if __name__ == '__main__':
    main()
