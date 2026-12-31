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
# structures compared (Meagher and Lager 1979 used), the phonons of phonondb
# and the force constants of the Materials Project (VDOS curves and uij),
# the NIST-JANAF table of rutile, and tables of publications (transcribed as
# printed, in CSV files), among them the heat capacity and entropy measured
# by Shomate 1947. EXFOR has no thermal cross sections of TiO2 (see
# README.md).

from ncdataprep import fetch

# H. Seki, N. Ishizawa, N. Mizutani and M. Kato, J. Ceram. Assoc. Japan 92
# (1984) 219, Table 3.
seki = """\
# Seki, Ishizawa, Mizutani and Kato, J. Ceram. Assoc. Japan 92 (1984) 219,
# Table 3 (p. 221), "Crystallographic data for TiO2": single crystal X-ray
# diffraction (Mo Ka, sphere of 0.25 mm, absorption and isotropic extinction
# corrected) of a Verneuil crystal. Cell (Aa), O at x,x,0, U (no unit
# printed, Aa^2 as the text shows), Ti at 0,0,0. U22=U11, U13=U23=0. Esd in
# the last digits in brackets. Distances and angles left out. The captions of
# Tables 1 and 2 of the publication are swapped (that of TiO2 lists the
# temperatures of SnO2), Table 3 has the temperatures of the text.
T_K,a,c,Ti_U11,Ti_U33,Ti_U12,O_x,O_U11,O_U33,O_U12
300,4.5934(3),2.9575(3),0.00747(7),0.00492(8),-0.00015(4),0.30492(8),0.0060(1),0.0043(1),-0.0020(1)
520,4.6017(3),2.9647(2),0.01143(7),0.00758(8),-0.00017(5),0.30510(9),0.0092(1),0.0068(1),-0.0035(1)
630,4.6043(3),2.9677(3),0.01341(8),0.00891(9),-0.00028(6),0.3052(1),0.0111(1),0.0079(2),-0.0044(2)
790,4.6107(2),2.9732(2),0.0163(1),0.0110(1),-0.00030(8),0.3053(1),0.0139(2),0.0097(2),-0.0055(2)
940,4.6178(3),2.9788(3),0.0195(1),0.0133(1),-0.0004(1),0.3054(1),0.0167(2),0.0122(2),-0.0063(3)
1145,4.6255(2),2.9859(2),0.0234(1),0.0159(1),-0.0005(1),0.3055(2),0.0207(2),0.0153(3),-0.0073(3)
1280,4.6325(3),2.9912(2),0.0266(2),0.0184(2),-0.0006(2),0.3056(2),0.0237(3),0.0182(3),-0.0086(4)
"""

# T. Mitsuhashi and Y. Takahashi, J. Ceram. Assoc. Japan 88 (1980) 305,
# Table 1.
mitsuhashi = """\
# Mitsuhashi and Takahashi, J. Ceram. Assoc. Japan 88 (1980) 305, Table 1
# (p. 307), "Smoothed heat capacity of rutile": laser-flash calorimetry of a
# Verneuil single crystal (99.99%), 80 to 1100 K. Reproducibility 0.5% below
# 800 K, 1% above. Below 130 K 1 to 2% above earlier measurements (p. 307).
# The slope changes at 340 to 360 K as printed.
# Columns: T (K), Cp (J/(K mol TiO2)).
T,Cp
80,13.42
100,18.86
120,24.29
140,29.44
160,34.24
180,38.50
200,42.29
220,45.64
240,48.64
260,51.07
280,53.23
298.15,55.08
300,55.24
320,57.29
340,59.13
360,60.31
380,61.33
400,62.37
450,64.82
500,66.84
550,68.51
600,69.70
650,70.55
700,71.33
750,72.02
800,72.67
850,73.29
900,73.83
950,74.22
1000,74.55
1050,74.83
1100,75.01
"""

# R. K. Kirby, J. Res. Natl. Bur. Stand. 71A (1967) 363, Table 4.
kirby = """\
# Kirby, J. Res. Natl. Bur. Stand. 71A (1967) 363, Table 4 (p. 367):
# expansion coefficients (1e-6/K) along a and c and of the volume (beta),
# molar volume (cm^3/mol), Cp (cal/(K mol), averaged from other studies),
# adiabatic compressibility Ks (1e-13 cm^2/dyn) and Grueneisen parameter.
T,alpha_a,alpha_c,beta,V,Cp,Ks,gamma
110,4.30,4.89,13.49,18.74,5.10,4.750,2.49
140,5.07,6.04,16.18,18.75,7.00,4.753,2.18
160,5.51,6.66,17.68,18.76,8.09,4.756,2.06
190,6.02,7.43,19.47,18.77,9.64,4.761,1.90
220,6.43,8.04,20.90,18.78,10.97,4.768,1.79
250,6.76,8.55,22.07,18.79,12.10,4.776,1.72
300,7.18,9.21,23.57,18.81,13.51,4.795,1.64
400,7.67,10.00,25.34,18.86,15.29,4.851,1.54
550,8.11,10.56,26.78,18.93,16.56,4.961,1.47
"""

# J. G. Traylor, H. G. Smith, R. M. Nicklow and M. K. Wilkinson, Phys. Rev.
# B 3 (1971) 3457, Tables I and V.
traylor = """\
# Traylor, Smith, Nicklow and Wilkinson, Phys. Rev. B 3 (1971) 3457, Table V
# (p. 3465): phonon frequencies (THz) at 300 K by inelastic neutron
# scattering, at Gamma (with the optical values, R: Raman, I: infrared) and
# the corresponding modes at X, M and Z, one row per printed row, labels as
# printed (G for Gamma, B1u2 for B1u with superscript 2), the frequency
# after a colon. Esd after +-. NF: not found, NA: not active, DNA: does not
# apply. The printed footnote marks are left out. Rows 16 to 18: acoustic
# modes, with LA or TA as printed.
row,gamma_label,mulliken,optical,neutron,X,M,Z
1,G4+,B2g,R:24.78,24.72+-0.25,X1:25.38+-0.25,M12:23.26+-0.23,NF
2,G5+,Eu(LO),I:24.18,25.24+-0.34,X1:24.38+-0.25,M12:23.26+-0.23,DNA
3,G1-,A2u(LO),I:24.33,NF,DNA,DNA,NF
4,G2+,A2g,NA,NF,NF,NF,NF
5,G1+,A1g,R:18.36,18.30+-0.46,NF,NF,NF
6,G5+,Eu(TO),I:15.00,14.81+-0.15,NF,NF,NF
7,G5-,Eg,R:13.41,13.339+-0.181,X2:13.528+-0.135,M9+:13.522+-0.135,Z2:12.312+-0.123
8,G5+,Eu(LO),I:13.74,12.853+-0.129,X1:11.756+-0.118,M9+:9.442+-0.094,DNA
9,G4-,B1u2,NA,12.182+-0.122,X2:9.033+-0.09,M56:9.398+-0.094,NF
10,G5+,Eu(TO),I:11.64,NF,NF,NF,NF
11,G5+,Eu(LO),I:11.19,11.232+-0.112,X1:9.130+-0.125,M9+:7.811+-0.078,DNA
12,G5+,Eu(TO),I:5.49,5.661+-0.075,X1:8.071+-0.081,M9+:9.442+-0.133,Z4:9.720+-0.097
13,G1-,A2u(TO),I:5.01,5.177+-0.052,X2:9.033+-0.090,M56:9.398+-0.094,DNA
14,G3+,B1g,R:4.29,4.246+-0.094,X1:8.071+-0.081,M9+:7.811+-0.078,Z3:9.040+-0.090
15,G4-,B1u,NA,3.389+-0.057,X2:3.084+-0.031,M56:3.058+-0.056,Z1:12.397+-0.124
16,G5+,Eu,NA,0,X1:5.821+-0.058(LA),M9+:2.936+-0.070(LA),DNA
17,G5+,Eu,NA,0,X1:5.821+-0.058(TA),M9+:2.936+-0.070(TA),Z2:3.697+-0.069(TA)
18,G1-,A2u,NA,0,X2:3.084+-0.031(TA),M56:3.058+-0.056(TA),Z1:12.397+-0.124(LA)
# Table I (p. 3459), physical properties at room temperature: cell (Aa) and
# elastic constants (1e12 dyn/cm^2, from other studies).
# a=4.59373, c=2.95812, u=0.3056
# C11=2.660+-0.066, C12=1.733+-0.071, C13=1.362+-0.081, C33=4.699+-0.081,
# C44=1.239+-0.007, C66=1.886+-0.050
"""

# J. K. Burdett, T. Hughbanks, G. J. Miller, J. W. Richardson and J. V.
# Smith, J. Am. Chem. Soc. 109 (1987) 3639, Tables I and II.
burdett = """\
# Burdett, Hughbanks, Miller, Richardson and Smith, J. Am. Chem. Soc. 109
# (1987) 3639, Table II (p. 3641): rutile, neutron time-of-flight powder
# diffraction at 295 and 15 K, U in 1e-3 Aa^2, O at x,x,0. U22=U11,
# U13=U23=0. Esd in the last digits in brackets. Cells of Table I (p. 3640,
# neutron values scaled by 0.99748): 4.59308, 2.95889 Aa (295 K) and
# 4.58666, 2.95407 Aa (15 K).
T_K,site,U11,U33,U12,x
295,Ti,5.5(2),4.5(3),-0.3(3),
295,O,5.7(1),4.4(1),-1.9(1),0.30476(6)
15,Ti,1.2(2),1.1(2),-0.2(2),
15,O,3.1(1),2.6(1),-0.9(1),0.30469(6)
"""

# C. J. Howard, T. M. Sabine and F. Dickson, Acta Cryst. B47 (1991) 462,
# Table 3.
howard = """\
# Howard, Sabine and Dickson, Acta Cryst. B47 (1991) 462, Table 3 (p. 466):
# rutile at room temperature (295 K), neutron powder diffraction (this work),
# U in 1e-3 Aa^2, O at x,x,0. U22=U11, U13=U23=0. Esd in the last digits in
# brackets. Only the row of their own refinement (the others are quoted from
# other studies).
site,U11,U12,U33,x
Ti,6.8(3),-0.4(3),4.6(5),
O,5.2(1),-2.0(2),3.5(2),0.30478(6)
"""

# R. J. Swope, J. R. Smyth and A. C. Larson, Am. Mineral. 80 (1995) 448,
# Table 2.
swope = """\
# Swope, Smyth and Larson, Am. Mineral. 80 (1995) 448, Table 2 (p. 450):
# displacements (Aa^2) of rutile. Only the refinement of single crystal X-ray
# data of synthetic rutile at 300 K (the natural crystal has Al, Nb, Cr on
# the Ti site, its neutron data at 24 K give Ti U smaller than their esd).
# U22=U11, U13=U23=0. Esd in the last digits in brackets.
site,occupancy,Uiso,U11,U33,U12
Ti,0.992,0.00622(4),0.00682(8),0.00500(7),-0.00012(4)
O,1.0,0.00518(8),0.0054(1),0.0047(1),-0.00163(15)
"""

# C. H. Shomate, J. Am. Chem. Soc. 69 (1947) 218, Tables I and II.
shomate_sample = """\
# Sample (p. 218): rutile precipitated from a solution of titanium metal,
# heated to 1000C, -60 mesh powder, 99.7% TiO2, 258.75 g. No impurity
# corrections, weights corrected to vacuum. Mol. wt. 79.90. Defined calorie:
# 1 cal = 4.1833 international joules (p. 218, after Mueller and Rossini
# 1944), the unit that King, J. Phys. Chem. 59 (1955) 218 gives as 4.1840
# absolute joules. Maximum precision uncertainty 0.3% (p. 219).
"""
shomate_cp = """\
# Shomate, J. Am. Chem. Soc. 69 (1947) 218, Table I (p. 218), rutile
# columns: heat capacity Cp (cal per mol of TiO2 and K, "cal./deg.") at T
# (K, scale not stated), adiabatic calorimetry, 52 to 298 K. The last row,
# printed in parentheses, is read from a smooth curve through the points
# (not measured), marked smooth=1.
""" + shomate_sample + """\
T_K,Cp_cal_per_K_mol,smooth
52.5,1.572,0
57.0,1.806,0
61.9,2.073,0
66.0,2.307,0
70.8,2.594,0
75.4,2.873,0
79.5,3.127,0
90.5,3.815,0
100.1,4.438,0
109.7,5.066,0
120.2,5.740,0
130.5,6.396,0
140.4,7.004,0
150.7,7.603,0
160.7,8.165,0
170.6,8.681,0
180.7,9.190,0
190.9,9.648,0
201.1,10.09,0
211.2,10.52,0
221.2,10.91,0
231.1,11.23,0
240.9,11.56,0
251.1,11.91,0
261.3,12.22,0
271.1,12.50,0
281.0,12.76,0
290.7,13.00,0
297.7,13.14,0
298.16,13.16,1
"""
shomate_s = """\
# Shomate, J. Am. Chem. Soc. 69 (1947) 218, Table II (p. 219), rutile
# column: entropy (cal per mol of TiO2 and K, "E.U./mole") from 0 to 52.00 K
# (extrapolated with the function D(318/T) + 2E(685/T) of p. 219, D and E
# Debye and Einstein functions, which fits all measured points within 2.0%),
# from 52.00 to 298.16 K (from the measured points), and the sum S(298.16 K)
# with its uncertainty.
""" + shomate_sample + """\
part,S_cal_per_K_mol,err_cal_per_K_mol
0-52.00K extrapolated,0.60,
52.00-298.16K measured,11.41,
S298.16,12.01,0.05
"""

def tables( p ):
    # The tables above, with their provenance.
    for fn, text, doi, origin in (
            ( 'seki1984_table3.csv', seki, '10.2109/jcersj1950.92.1064_219',
              'H. Seki, N. Ishizawa, N. Mizutani and M. Kato, J. Ceram. '
              'Assoc. Japan 92 (1984) 219' ),
            ( 'mitsuhashi1980_table1.csv', mitsuhashi,
              '10.2109/jcersj1950.88.1018_305',
              'T. Mitsuhashi and Y. Takahashi, J. Ceram. Assoc. Japan 88 '
              '(1980) 305' ),
            ( 'kirby1967_table4.csv', kirby, '10.6028/jres.071a.041',
              'R. K. Kirby, J. Res. Natl. Bur. Stand. 71A (1967) 363' ),
            ( 'traylor1971_tables1-5.csv', traylor, '10.1103/PhysRevB.3.3457',
              'J. G. Traylor, H. G. Smith, R. M. Nicklow and M. K. '
              'Wilkinson, Phys. Rev. B 3 (1971) 3457' ),
            ( 'burdett1987_table2.csv', burdett, '10.1021/ja00246a021',
              'J. K. Burdett, T. Hughbanks, G. J. Miller, J. W. Richardson '
              'and J. V. Smith, J. Am. Chem. Soc. 109 (1987) 3639' ),
            ( 'howard1991_table3.csv', howard, '10.1107/S010876819100335X',
              'C. J. Howard, T. M. Sabine and F. Dickson, Acta Cryst. B47 '
              '(1991) 462' ),
            ( 'swope1995_table2.csv', swope, '10.2138/am-1995-5-604',
              'R. J. Swope, J. R. Smyth and A. C. Larson, Am. Mineral. 80 '
              '(1995) 448' ),
            ( 'shomate1947_table1_rutile.csv', shomate_cp,
              '10.1021/ja01194a008', 'C. H. Shomate, J. Am. Chem. Soc. 69 '
              '(1947) 218' ),
            ( 'shomate1947_table2_rutile.csv', shomate_s,
              '10.1021/ja01194a008', 'C. H. Shomate, J. Am. Chem. Soc. 69 '
              '(1947) 218' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the tables' ).write_text( text )

def digitised( p ):
    # Points digitised once from figures (see the header of each file).
    for fn, fig in ( ( 'wehinger2016_fig1.csv', 'Fig. 1' ),
                     ( 'wehinger2016_fig5.csv', 'Fig. 5' ) ):
        f = p.add( fn, origin = ( 'B. Wehinger, A. Bosak and P. T. Jochym, '
                                  'Phys. Rev. B 93 (2016) 014303' ),
                   url = 'https://doi.org/10.1103/PhysRevB.93.014303',
                   doi = '10.1103/PhysRevB.93.014303',
                   terms = 'publication-values', retrieved = '2026-12-23',
                   note = ( f'points digitised from {fig}, by a script, not '
                            'by eye, see the header of the file' ) )
        assert f.exists(), f

def lan( p ):
    # Neutron-weighted phonon DOS at 300K of Lan et al. 2015, digitised from
    # Figs. 2 and 3 of the arXiv version (calibration: axis frames and ticks,
    # with 0-65meV over columns 76.5-717.5 in Fig. 2, 16.6 columns per meV
    # from 176.5 in Fig. 3).
    common = { 'url' : 'https://arxiv.org/pdf/1502.04667v2',
               'origin' : ( 'Lan et al., Phys. Rev. B 92 (2015) 054304 '
                            '(arXiv:1502.04667)' ),
               'doi' : '10.1103/PhysRevB.92.054304', 'unit' : 'meV' }
    f2 = { 'image' : 1, 'xpix0' : 76.5, 'xpix_per_unit' : 640 / 65,
           'x0' : 80, 'x1' : 716 }
    fetch.digitised( p, 'lan2015_fig2a_300K.txt', **common, **f2,
                     figure = 'Fig. 2(a), measured, 300K, Ei=75meV',
                     note = 'measured DOS, compared', ystart = 650, ylo = 22,
                     yhi = 657 )
    fetch.digitised( p, 'lan2015_fig2b_300K_aimd.txt', **common, **f2,
                     figure = 'Fig. 2(b), AIMD (LDA), 300K',
                     note = 'calculated DOS, compared', ystart = 1155,
                     ylo = 786, yhi = 1162 )
    fetch.digitised( p, 'lan2015_fig3a_300K.txt', **common, image = 2,
                     figure = 'Fig. 3(a), measured, 300K, Ei=30meV',
                     note = 'measured DOS, compared', xpix0 = 176.5,
                     xpix_per_unit = 16.6, x0 = 180, x1 = 612,
                     ystart = 912, ylo = 336, yhi = 922 )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'TiO2_sg136_Rutile.ncmat' )
    fetch.cod_cif( p, 9004141, note = ( 'Meagher and Lager 1979, 25C, '
                                        'structure used' ) )
    fetch.cod_cif( p, 9015662, note = ( 'Howard et al. 1991, neutron, '
                                        'displacements compared (the uij '
                                        'columns are mixed up)' ) )
    fetch.cod_cif( p, 9001681, note = ( 'Swope et al. 1995, synthetic, '
                                        '300K, displacements compared' ) )
    fetch.cod_cif( p, 9007531, note = 'Baur and Khan 1971, compared' )
    fetch.cod_cif( p, 1534781, note = ( 'Seki et al. 1984, the refinement '
                                        'at 790K, listed by the old file, '
                                        'compared' ) )
    fetch.mp_cif( p, 2657, note = 'DFT' )
    fetch.phonondb( p, 2657, '52c93f4e-c19d-4dec-8d63-616f19207388',
                    note = 'compared' )
    fetch.mp_force_constants( p, 2657, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell' ) )
    fetch.mp_born( p, 2657 )
    fetch.janaf( p, 'O-043', note = 'rutile' )
    lan( p )
    tables( p )
    digitised( p )
    p.write()

if __name__ == '__main__':
    main()
