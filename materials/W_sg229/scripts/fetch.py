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
# structures compared, the force constants of the Materials Project phonons
# of mp-91, the heat capacity and entropy of the NIST-JANAF tables, total
# cross sections from EXFOR, and tables of publications (transcribed as
# printed, in CSV files). phonondb has no entry for W (see README.md).

import json

from ncdataprep import fetch

LAROSE = ( '10.1139/p76-215', (
    'A. Larose and B. N. Brockhouse, Can. J. Phys. 54 (1976) 1819' ) )
WHITE = ( '10.1063/1.555728', (
    'G. K. White and S. J. Collocott, J. Phys. Chem. Ref. Data 13 (1984)'
    ' 1251' ) )
BUTT = ( '10.1107/S0108767387011929', (
    'N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44'
    ' (1988) 396' ) )
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )
BULLARD = ( '10.1103/PhysRevB.43.7405', (
    'B. R. Bullard, J. G. Mullen and G. Schupp, Phys. Rev. B 43 (1991)'
    ' 7405' ) )
FN = ( '10.1103/PhysRev.130.1324', (
    'F. H. Featherston and J. R. Neighbours, Phys. Rev. 130 (1963) 1324' ) )

# Free copy of the publisher (NIST reprint of J. Phys. Chem. Ref. Data).
URL = { WHITE[0] : 'https://srd.nist.gov/jpcrdreprint/1.555728.pdf' }

TABLES = {
    'larose1976_table2.csv' : ( *LAROSE, '''\
# Larose and Brockhouse, Can. J. Phys. 54 (1976) 1819, Table 2 (p. 1823):
# atomic force constants of W at 22C (10^4 dyn/cm, with errors) of
# third-neighbour Born-von Karman fits. A: Chen and Brockhouse 1964. B:
# fits to the phonon frequencies of Larose and Brockhouse (without the
# [0 xi xi]T1 and [xi xi 1]Pi1 branches). C: fits to those and the
# frequencies of Chen 1964. a: without, b: with the elastic constants of
# Featherston and Neighbours 1963. The frequencies (their Table 1) were
# deposited, not printed.
AFC,A,A_unc,Ba,Ba_unc,Bb,Bb_unc,Ca,Ca_unc,Cb,Cb_unc
1xx,2.30,0.02,2.16,0.02,2.20,0.02,2.19,0.02,2.21,0.02
1xy,1.92,0.03,1.83,0.06,1.61,0.06,1.96,0.03,1.89,0.03
2xx,4.73,0.05,4.61,0.05,4.43,0.05,4.60,0.04,4.57,0.04
2yy,-0.08,0.03,0.01,0.04,0.15,0.03,0.04,0.02,0.07,0.02
3xx,0.32,0.01,0.46,0.02,0.41,0.02,0.38,0.01,0.37,0.01
3zz,0.14,0.02,-0.08,0.02,-0.22,0.02,-0.05,0.02,-0.13,0.02
3xy,0.49,0.02,0.35,0.05,0.65,0.04,0.45,0.03,0.52,0.02
''' ),
    'larose1976_fig3.csv' : ( *LAROSE, '''\
# Larose and Brockhouse, Can. J. Phys. 54 (1976) 1819, Fig. 3 (p. 1821):
# frequencies and errors (THz) of the [0 0 xi]L branch near H at 22C,
# printed in panels a to h of the figure (constant-Q scans at
# aQ/2pi=(0,0,2+xi)). Columns: panel, xi, nu_THz, nu_unc_THz.
panel,zeta,nu_THz,nu_unc_THz
a,0.84,5.67,0.07
b,0.86,5.58,0.09
c,0.88,5.51,0.08
d,0.90,5.48,0.07
e,0.92,5.43,0.09
f,0.94,5.39,0.07
g,0.96,5.44,0.06
h,0.98,5.35,0.06
''' ),
    'larose1976_fig2.csv' : ( *LAROSE, '''\
# Larose and Brockhouse, Can. J. Phys. 54 (1976) 1819, Fig. 2 (p. 1821):
# position xi (with error and width 2Gamma, reciprocal units) of the
# [0 0 xi]L phonon of 3.00 THz, from constant-energy scans at the
# positions aQ/2pi of the panels, printed in the figure (none for panels e
# and f). b and c are focused, g is below their acceptance.
panel,aQ_over_2pi,zeta,zeta_unc,two_Gamma_zeta,peak_position_printed
a,"(0,0,2+zeta)",0.189,0.006,0.057,2.189
b,"(1,1,2+zeta)",0.181,0.004,0.032,2.181
c,"(2,2,2+zeta)",0.174,0.005,0.042,2.174
d,"(-1,-1,4-zeta)",0.1945,0.006,0.056,3.8055
g,"(0,0,2-zeta)",0.1935,0.007,0.065,1.8065
''' ),
    'white1984_table4.csv' : ( *WHITE, '''\
# White and Collocott, J. Phys. Chem. Ref. Data 13 (1984) 1251, Table 4 (p.
# 1255): recommended heat capacity of W (J/(K mol)), Cp from 1 to 3400K and
# Cv from 60K. Below 25K the fit of Triplett et al. 1973 (p. 1254, Cp =
# 1.008T + 0.0346T^3 + 2.84e-8 T^7 mJ/(K mol)), from 25 to 300K the
# analysis of Reilly and Furukawa (unpublished) of the measurements of
# Clusius and Franzosini 1959 and DeSorbo 1958, above from ten sets of
# measurements (Table 5). bracketed=1: printed in parentheses (indicative
# only). Digit groups (0.001 04) joined.
T_K,Cp,Cv,bracketed
1,0.00104,,0
2,0.00229,,0
3,0.00396,,0
4,0.00625,,0
5,0.00937,,0
6,0.0135,,0
7,0.0189,,0
8,0.0258,,0
9,0.0344,,0
10,0.0450,,0
12,0.0729,,0
14,0.112,,0
16,0.165,,0
18,0.237,,0
20,0.333,,0
25,0.73,,0
30,1.35,,0
35,2.22,,0
40,3.30,,0
45,4.53,,0
50,5.82,,0
60,8.39,8.39,0
70,10.74,10.73,0
80,12.81,12.80,0
90,14.57,14.56,0
100,16.04,16.02,0
120,18.28,18.24,0
140,19.87,19.82,0
160,21.01,20.95,0
180,21.86,21.78,0
200,22.51,22.41,0
220,23.04,22.93,0
240,23.47,23.35,0
260,23.81,23.68,0
280,24.10,23.96,0
300,24.35,24.20,0
350,24.69,24.52,0
400,24.96,24.74,0
500,25.44,25.16,0
600,25.87,25.51,0
700,26.27,25.86,0
800,26.64,26.14,0
900,27.01,26.45,0
1000,27.36,26.70,0
1100,27.72,26.99,0
1200,28.08,27.25,0
1300,28.45,27.54,0
1400,28.84,27.82,0
1500,29.24,28.12,0
1600,29.67,28.42,0
1700,30.13,28.72,0
1800,30.63,29.06,0
2000,31.74,29.80,0
2200,33.04,30.71,0
2400,34.57,31.79,0
2600,36.36,33.02,0
2800,38.44,34.41,0
3000,40.86,35.91,0
3200,44.3,37.8,1
3400,48.3,40.0,1
''' ),
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row W: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K), from three diffraction
# studies (Table 2). The other rows left out.
element,B_AA2,u_rms_AA,theta_K
W,0.18(1),0.083(2),320(1)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row W of Table 1 (p. 444):
# coefficients of their model of the Debye-Waller factor (nu_m in THz, T_m
# in K, the others dimensionless), from the phonon density of states of
# reference (ll), Higuera, Brotzen, Smith and Wakabayashi 1985; and of
# Table 2 (p. 445): B (Aa^2) at 293K of the model and measured (Butt et
# al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
W,183.85,6.74,323,1.872,2.652,1.483,0.551,0.161(5),0.18(1)
''' ),
    'bullard1991_table2.csv' : ( *BULLARD, '''\
# Bullard, Mullen and Schupp, Phys. Rev. B 43 (1991) 7405, Table II (p.
# 7412): recoilless fraction of the 46.48 keV transition of 183W in
# tungsten metal (absorber temperature in K), without corrections for
# thermal expansion: effective thickness, 100f/(1+alpha) and f with their
# internal conversion coefficient alpha = 8.76(10) (p. 7413, from a Debye
# model fit with corrections for thermal expansion, the point at 1067K
# left out). Errors in parentheses as printed.
T_K,thickness_no,f_over_1_plus_alpha_x100,f_alpha_8.76
80,14.33(5),6.50(2),0.634(2)
297,11.81(4),3.06(1),0.299(1)
373,9.058(40),2.35(1),0.229(1)
469,6.148(21),1.59(1),0.155(1)
572,4.100(17),1.06(1),0.104(1)
621,3.350(13),0.868(3),0.0847(3)
669,2.751(14),0.713(4),0.0696(4)
770,1.818(8),0.471(2),0.0460(2)
869,1.178(6),0.305(2),0.0298(2)
968,0.7993(32),0.207(1),0.0202(1)
1067,0.4824(24),0.125(1),0.0122(1)
''' ),
    'featherston1963_table3.csv' : ( *FN, '''\
# Featherston and Neighbours, Phys. Rev. 130 (1963) 1324, Table III (p.
# 1327): elastic constants of W (1e12 dyn/cm^2) from 0 to 300 K by
# ultrasonic pulse echo along [110]: rho V^2 of the three waves along
# [110], (C11 + C12)/2 + C44, C44 and (C11 - C12)/2, read from smooth curves
# through the measured points, and C11, C12, the bulk modulus B and C12 -
# C44 derived from them.
T_K,rhoV1sq,rhoV2sq_C44,rhoV3sq,C11,C12,B,C12_minus_C44
0,5.3188,1.6313,1.6380,5.3255,2.0495,3.1415,0.4182
20,5.3188,1.6313,1.6380,5.3255,2.0495,3.1415,0.4182
40,5.3187,1.6313,1.6380,5.3254,2.0494,3.1414,0.4181
60,5.3187,1.6312,1.6379,5.3254,2.0496,3.1415,0.4184
80,5.3186,1.6312,1.6378,5.3252,2.0496,3.1415,0.4184
100,5.3181,1.6310,1.6368,5.3239,2.0503,3.1415,0.4193
120,5.3166,1.6298,1.6352,5.3220,2.0516,3.1417,0.4218
140,5.3138,1.6273,1.6315,5.3180,2.0550,3.1427,0.4277
160,5.3100,1.6238,1.6270,5.3132,2.0592,3.1439,0.4354
180,5.3036,1.6207,1.6220,5.3049,2.0609,3.1422,0.4402
200,5.2942,1.6178,1.6172,5.2936,2.0592,3.1373,0.4414
220,5.2846,1.6153,1.6124,5.2817,2.0569,3.1318,0.4413
240,5.2750,1.6130,1.6077,5.2697,2.0543,3.1261,0.4406
260,5.2653,1.6108,1.6031,5.2576,2.0514,3.1201,0.4406
280,5.2557,1.6089,1.5984,5.2452,2.0484,3.1140,0.4395
300,5.2462,1.6072,1.5937,5.2327,2.0453,3.1078,0.4381
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        url = URL.get( doi, f'https://doi.org/{doi}' )
        p.add( fn, origin = origin, url = url, doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

# Total cross sections of W in EXFOR (see README.md for the search).
EXFOR = [ '12184002', '11634007', '22045007', '31581002',
          '41491002', '41584004' ]

def main():
    p = fetch.Provenance()
    # Keep the note of the search across materials (ncdataprep mpsearch).
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.upstream_ncmat( p, 'W_sg229.ncmat' )
    fetch.cod_cif( p, 9008558, note = ( 'Wyckoff 1963, cited by the old'
                                        ' file, used' ) )
    fetch.cod_cif( p, 9006486, note = 'Dubrovinsky and Saxena 1997, 298K' )
    fetch.mp_cif( p, 91, note = 'DFT' )
    fetch.mp_force_constants( p, 91, note = ( 'DFT (VASP, pheasy), at its'
                                              ' relaxed cell' ) )
    fetch.janaf( p, 'W-002', note = 'Cp and S of crystalline W' )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
