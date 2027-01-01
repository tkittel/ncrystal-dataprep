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
# structures compared (and of the measured displacements), the phonons of
# phonondb and of the Materials Project (VDOS candidates), and the
# NIST-JANAF table. EXFOR has no cross sections of Li2O (see README.md).
# The Materials Project files need an API key: without one, earlier copies
# and their provenance are kept.

import os

from ncdataprep import fetch

# Tables of publications, transcribed (all rows, digits as printed), and
# values given in the text of publications.

johnston1 = """\
# H. L. Johnston and T. W. Bauer, J. Am. Chem. Soc. 73 (1951) 1119, Table I
# (p. 1120): heat capacity of 1.4420 moles of Li2O, mean temperature T_av
# (K), temperature rise of the measurement Delta T (K) and Cp (defined
# thermochemical calories per degree and mole of Li2O), in printed order
# (two column groups, one after the other).
T_av_K,Delta_T_K,Cp_cal_per_deg_mol
{rows}"""

johnston2 = """\
# H. L. Johnston and T. W. Bauer, J. Am. Chem. Soc. 73 (1951) 1119, Table II
# (p. 1120): molal heat capacity and derived thermodynamic functions of
# Li2O (smoothed), T (K), Cp (cal/deg), H-H0 (cal), (H-H0)/T (cal/deg),
# S (e.u. = cal/deg) and -(F-H0)/T (cal/deg), per mole of Li2O. As
# printed: (H-H0)/T at 125 K is 1.173 (147.25/125 = 1.178), Cp at 25 K
# (.024) is far below the measured points of Table I, and S from 100 K
# upwards does not follow from the Cp of Table I (0.07 e.u. high from 175 K).
T_K,Cp,H_minus_H0,H_minus_H0_over_T,S,minus_F_minus_H0_over_T
{rows}"""

farley4 = """\
# T. W. D. Farley, W. Hayes, S. Hull, M. T. Hutchings and M. Vrtis, J. Phys.:
# Condens. Matter 3 (1991) 4761, Table 4 (p. 4770): parameters of the models
# fitting best the Bragg intensities of a single crystal of 7Li2O (neutron
# diffraction, D15, ILL) at each temperature (K), model, isotropic
# temperature factors B of Li and O (Aa^2) with their errors in the last
# digit, and the fraction n_d of Li off their regular sites (* fixed). The
# two columns at 873 K are separate runs (23 and 31 reflections).
T_K,model,B_Li,B_Li_err,B_O,B_O_err,n_d
{rows}"""

hull3 = """\
# S. Hull, T. W. D. Farley, W. Hayes and M. T. Hutchings, J. Nucl. Mater.
# 160 (1988) 125, Table 3 (p. 129): elastic stiffness constants of a single
# crystal of 7Li2O from the slopes of its acoustic phonon branches
# (inelastic neutron scattering), T (K), lattice parameter a0 (nm), density
# rho (g/cm3, of 7Li2O), C11, C12, C44 (GPa), anisotropy A, number of data
# points Nd and chi2, errors in the last digits in brackets as printed.
# A = 2 C44/(C11-C12) (as in the caption of the table). The density at
# 293 K, 2.046, does not follow from a0 = 0.4606 nm (2.041 for 7Li2O), while
# the other rows agree with their a0 within 0.001: produce.py takes the
# densities from a0.
T_K,a0_nm,rho_g_cm3,C11_GPa,C12_GPa,C44_GPa,A,Nd,chi2
{rows}"""

farley88 = """\
# T. W. D. Farley, W. Hayes, S. Hull, R. Ward, M. T. Hutchings and M. Alba,
# Solid State Ionics 28-30 (1988) 189, Table 1 (p. 192): the 12 parameters
# of the shell model (as defined by Elcombe and Pryor) fitted to the 55
# measured points of the phonon dispersion of 7Li2O at 293 K. e is the
# electronic charge and v = a0^3/4 the volume of the primitive cell. Units
# of the polarisabilities alpha as printed (10^-30 m, for 10^-30 m^3).
parameter,unit,value
{rows}"""

text = """\
# Values given in the text of publications (not tables):
# osaka1984: T. Osaka and I. Shindo, Solid State Commun. 51 (1984) 421,
#   abstract (infrared reflectivity and Raman scattering of single crystals
#   at room temperature).
# johnston1951: H. L. Johnston and T. W. Bauer, J. Am. Chem. Soc. 73 (1951)
#   1119, p. 1119 (molal entropy of Li2O at 298.16 K and its error).
# hull1988: S. Hull et al., J. Nucl. Mater. 160 (1988) 125, p. 130, eq. (5)
#   (linear thermal expansion coefficient alpha293 + alpha_quadratic
#   (T-293)^2 from their fit of the lattice parameters from 293 to 1603 K).
# farley1988: T. W. D. Farley et al., Solid State Ionics 28-30 (1988) 189,
#   p. 191 (elastic constants given by the shell model fit).
quantity,value,unit,source
TO,425,cm-1,osaka1984
LO,737,cm-1,osaka1984
Raman,523,cm-1,osaka1984
S298.16,9.06,cal/(K mol),johnston1951
S298.16_err,0.03,cal/(K mol),johnston1951
alpha293,2.782e-5,1/K,hull1988
alpha_quadratic,1.775e-11,1/K^3,hull1988
c11,20.5,1e10 N/m2,farley1988
c12,2.7,1e10 N/m2,farley1988
c44,5.8,1e10 N/m2,farley1988
"""

JOHNSTON1 = """\
17.06,2.699,0.0198
20.68,1.685,.0288
23.03,1.673,.0316
25.01,1.560,.0358
27.23,2.303,.0448
29.87,2.739,.0531
32.81,3.115,.0670
36.59,4.476,.102
41.04,4.393,.154
46.44,6.363,.240
52.12,4.976,.365
58.05,6.849,.522
64.51,6.064,.715
68.01,6.723,.838
74.26,5.903,1.086
81.75,6.119,1.448
88.90,8.188,1.830
97.03,9.236,2.316
107.30,11.177,2.962
117.64,9.520,3.669
127.38,9.896,4.326
137.49,10.381,5.006
146.97,9.109,5.649
155.73,8.410,6.222
164.96,10.015,6.805
174.90,9.022,7.415
184.52,9.574,8.029
194.17,9.526,8.596
204.23,10.499,9.110
208.11,8.833,9.303
214.43,9.677,9.584
227.44,11.294,10.254
238.53,10.467,10.729
248.71,9.792,11.149
258.38,9.472,11.542
268.63,10.454,11.954
279.01,9.846,12.313
288.74,9.325,12.655
298.89,10.389,12.938
"""

JOHNSTON2 = """\
16,0.009,0.044,0.003,0.003,0.000
25,.024,0.206,.008,.008,.000
50,.316,3.566,.071,.090,.019
75,1.119,20.303,.271,.372,.101
100,2.497,64.289,.643,.868,.225
125,4.157,147.25,1.173,1.660,.482
150,5.844,272.25,1.815,2.644,.829
175,7.439,438.51,2.506,3.589,1.083
200,8.892,643.24,3.216,4.680,1.464
225,10.120,881.45,3.918,5.801,1.883
250,11.216,1148.5,4.594,6.925,2.331
275,12.173,1441.1,5.241,8.040,2.799
298.16,12.927,1732.2,5.810,9.056,3.246
300,12.980,1756.0,5.853,9.135,3.282
"""

FARLEY4 = """\
293,Ia,0.74,2,0.40,1,0.0*
873,Ia,2.43,3,1.43,1,0.0*
873,Ia,2.34,3,1.36,1,0.0*
1123,II,3.29,5,1.91,1,0.04(2)
1123,IV,3.33,4,1.91,1,0.02(1)
1273,VI,4.0,1,2.45,1,0.11(4)
1273,IV,4.24,7,2.45,2,0.03(1)
1373,IV,5.0,1,2.74,2,0.05(1)
1373,IVa,5.1,1,2.74,2,0.04(2)
1473,IV,5.7,1,3.19,2,0.09(2)
1473,IVa,5.8,2,3.19,2,0.07(2)
1603,IV,6.3,2,3.84,3,0.17(3)
1603,VII,5.8,3,3.85,3,0.46(9)
"""

HULL3 = """\
293(5),0.4606(3),2.046(1),202.0(55),21.5(66),58.7(8),0.65(5),36,0.28
523(5),0.4641(2),1.996(1),188.0(32),14.0(80),57.5(6),0.66(5),18,0.35
773(5),0.4685(6),1.940(3),171.7(30),20.5(40),51.3(10),0.68(5),27,0.19
973(5),0.4705(3),1.915(2),165.1(28),8.4(44),44.1(6),0.56(3),31,0.20
1123(5),0.4733(3),1.881(2),158.1(39),8.7(55),42.0(10),0.56(5),27,0.24
1273(5),0.4766(4),1.843(2),147.0(25),2.5(45),38.8(9),0.54(4),25,0.17
1373(5),0.4779(4),1.828(2),140.8(24),14.7(33),34.4(6),0.55(4),25,0.12
1473(5),0.4814(3),1.788(2),123.5(32),11.2(82),31.5(11),0.56(8),24,0.25
1603(8),0.4848(3),1.751(2),104.9(40),4.1(67),30.2(7),0.60(8),15,0.25
"""

FARLEY1 = """\
293,Hull_1988_/_Farley_1990,4.60,1
293,this_work,4.610,5
293,this_work,4.612,5
523,Hull_1988_/_Farley_1990,4.64,1
773,Hull_1988_/_Farley_1990,4.69,1
873,this_work,4.689,5
873,this_work,4.693,5
973,Hull_1988_/_Farley_1990,4.71,1
1123,this_work,4.728,5
1123,Hull_1988_/_Farley_1990,4.73,1
1273,this_work,4.764,5
1273,Hull_1988_/_Farley_1990,4.77,1
1373,Hull_1988_/_Farley_1990,4.78,1
1373,this_work,4.782,5
1473,this_work,4.807,5
1473,Hull_1988_/_Farley_1990,4.81,1
1603,this_work,4.837,5
1603,Hull_1988_/_Farley_1990,4.85,1
"""

farley1 = """\
# T. W. D. Farley, W. Hayes, S. Hull, M. T. Hutchings and M. Vrtis, J. Phys.:
# Condens. Matter 3 (1991) 4761, Table 1 (p. 4763): lattice constant a0 (Aa)
# of 7Li2O against temperature (K), from the single crystal diffraction
# of the work (this_work, D15, ILL, 0.854 Aa) and from Hull et al. 1988 and
# Farley et al. 1990 (as printed), with errors in the last digit.
T_K,source,a0_AA,a0_err
{rows}"""

FARLEY88 = """\
A1,e^2/v,11.97
B1,e^2/v,-1.46
A2,e^2/v,-0.25
B2,e^2/v,-0.09
A3,e^2/v,-0.89
B3,e^2/v,-0.05
A4,e^2/v,0.15
B4,e^2/v,-0.08
z(Li),e,1.0
alpha(O),10^-30 m,2.46
d(O),e,-0.76
alpha(Li),10^-30 m,-0.05
d(Li),e,0.02
"""

def tables( p ):
    jb = ( 'H. L. Johnston and T. W. Bauer, J. Am. Chem. Soc. 73 (1951) 1119',
           '10.1021/ja01147a070' )
    fa = ( 'T. W. D. Farley, W. Hayes, S. Hull, M. T. Hutchings and M. Vrtis,'
           ' J. Phys.: Condens. Matter 3 (1991) 4761',
           '10.1088/0953-8984/3/26/001' )
    hu = ( 'S. Hull, T. W. D. Farley, W. Hayes and M. T. Hutchings, J. Nucl.'
           ' Mater. 160 (1988) 125', '10.1016/0022-3115(88)90039-6' )
    f88 = ( 'T. W. D. Farley, W. Hayes, S. Hull, R. Ward, M. T. Hutchings and'
            ' M. Alba, Solid State Ionics 28-30 (1988) 189',
            '10.1016/S0167-2738(88)80031-6' )
    tab = 'values transcribed from the table'
    for fn, txt, ( origin, doi ), note in (
            ( 'johnston1951_table1.csv', johnston1.format( rows = JOHNSTON1 ),
              jb, tab ),
            ( 'johnston1951_table2.csv', johnston2.format( rows = JOHNSTON2 ),
              jb, tab ),
            ( 'farley1991_table1.csv', farley1.format( rows = FARLEY1 ), fa,
              tab ),
            ( 'farley1991_table4.csv', farley4.format( rows = FARLEY4 ), fa,
              tab ),
            ( 'hull1988_table3.csv', hull3.format( rows = HULL3 ), hu, tab ),
            ( 'farley1988_table1.csv', farley88.format( rows = FARLEY88 ),
              f88, tab ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( txt )
    p.add( 'text_values.csv', origin = ( 'values given in the text of the '
                                         'publications named in the file' ),
           url = 'https://doi.org/10.1016/0038-1098(84)90126-1',
           doi = '10.1016/0038-1098(84)90126-1', terms = 'publication-values',
           note = 'values transcribed from the text' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Li2O_sg225_LithiumOxide.ncmat' )
    fetch.cod_cif( p, 9009059, note = 'Wyckoff 1963, used' )
    fetch.cod_cif( p, 1011372, note = 'Zintl et al. 1934' )
    fetch.cod_cif( p, 1514086, note = ( 'Farley et al. 1991, neutron single '
                                        'crystal of 7Li2O, B at 293K' ) )
    fetch.cod_cif( p, 1514098, note = ( 'Farley et al. 1991, 873K, B of Li '
                                        'and O swapped (see README.md)' ) )
    fetch.cod_cif( p, 4121515, note = ( 'David et al. 2007, Li2O as a minor '
                                        'phase' ) )
    fetch.cod_cif( p, 4311895, note = ( 'Cabana et al. 2004, neutron '
                                        'powder' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 1960, note = 'DFT' )
        fetch.mp_force_constants( p, 1960, note = 'VDOS candidate' )
        fetch.mp_born( p, 1960 )
    else:
        for f in ( 'mp-1960.cif', 'mp-1960_force_constants.json.xz',
                   'mp-1960_born.json' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.phonondb( p, 1960, '48e44fc4-465b-471f-af63-83589cfc2e7a',
                    note = 'VDOS candidate' )
    fetch.janaf( p, 'Li-014', note = ( 'Cp and S of crystalline Li2O, per mol '
                                       'of Li2O' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
