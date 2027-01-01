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
# phonondb and of the Materials Project (VDOS candidates), the NIST-JANAF
# table, and the tables of publications used (transcribed, those not open
# in TABLES). EXFOR has no
# total cross sections of CaF2 (see README.md). The Materials Project files
# need an API key: without one, earlier copies and their provenance are
# kept.

import os

from ncdataprep import fetch

# Tables of publications, transcribed (all rows, digits as printed).

todd = """\
# S. S. Todd, J. Am. Chem. Soc. 71 (1949) 4115, Table I (p. 4115), CaF2
# block (mol. wt. 78.08): T (deg K) and Cp (cal/deg per mol). The row at
# 298.16K is printed in parentheses (extrapolated).
T_K,Cp_cal_per_deg_mol,note
{todd_rows}"""

todd2 = """\
# S. S. Todd, J. Am. Chem. Soc. 71 (1949) 4115, Table II (p. 4116): molal
# entropies (cal/deg), CaF2 column.
row_label,value,esd
0-51.00K (extrap.),0.64,
51.00-298.16K (meas.),15.82,
S298.16,16.46,0.08
"""

huffman1 = """\
# D. R. Huffman and M. H. Norwood, Phys. Rev. 117 (1960) 709, Table I
# (p. 710): measured specific heat of CaF2, headed C_p, and theta_0 (K).
# Caption: between 3-8K in units of 1e-3 cal/(mole K), between 14-30K in
# cal/(mole K). Rows in printed order (three column groups, one after the
# other). C_p is not monotonic in a few places, as printed (theta_0 follows).
T_K,Cp,unit,theta0_K
{huffman_rows}"""

huffman2 = """\
# D. R. Huffman and M. H. Norwood, Phys. Rev. 117 (1960) 709, Table II
# (p. 711): density (g/cm^3) and elastic constants (1e11 dyne/cm^2) of CaF2.
T_K,density_g_cm3,c11,c44,c12
300,3.1795,16.4,3.370,5.3
280,3.1830,16.4,3.390,5.4
260,3.1864,16.4,3.409,5.7
240,3.1898,16.5,3.429,5.6
220,3.1931,16.5,3.449,5.6
200,3.1962,16.6,3.465,5.7
180,3.1991,16.7,3.487,5.5
160,3.2017,16.8,3.506,5.4
140,3.2042,16.9,3.518,5.5
120,3.2063,17.0,3.533,5.3
100,3.2081,17.1,3.548,5.4
80,3.2094,17.2,3.562,5.3
60,3.2102,17.3,3.576,5.3
40,3.2106,17.3,3.586,5.5
20,3.2107,17.4,3.593,5.4
4.2,3.2107,17.4,3.593,5.6
"""

cheetham = """\
# A. K. Cheetham, B. E. F. Fender and M. J. Cooper, J. Phys. C 4 (1971)
# 3107, Table 4 (p. 3114), column CaF2 (RT): occupation of normal F sites
# (M_Fn), temperature factors B (Aa^2) of the metal (M) and of F, and the
# refined scattering length of Ca (1e-12 cm, with b(F) fixed; its esd
# includes a contribution for the uncertainty in b_F). The other columns
# are doped crystals.
row_label,value,esd
M_Fn,2.00,
B(M),0.57,0.04
B(F or O),0.81,0.02
b(Ca/Y),0.477,0.004
"""

butt = """\
# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
# Table 1 (p. 172): recommended temperature factors of cubic compounds at
# room temperature (293 K), row CaF2: B of the cation (B+), of the anion
# (B-), their mass weighted mean and the Debye temperature, weighted means
# of seven studies (references [31], [35], [44], [118], [123], [134] and
# [138] of the publication, [31] Cheetham et al. 1971), with esd in the
# last digits.
quantity,value,esd
B+ (Ca),0.55,0.05
B- (F),0.76,0.07
B mean,0.65,0.09
Theta_K,452,31
"""

schmalzl = """\
# K. Schmalzl, D. Strauch and H. Schober, Phys. Rev. B 68 (2003) 144301,
# Table III (p. 144301-7): energies (meV) at Gamma, measured at 300K and
# calculated (DFT). Empty where not printed.
mode,expt_300K,WIEN97_LDA,WIEN97_GGA_PBE,WIEN97_GGA_PW,ABINIT_LDA
Gamma15 (TO),32.28,34.58,29.61,29.99,34.67
Gamma25' (Raman),39.6,41.89,38.09,38.42,41.66
Gamma15 (LO),58.65,,,,60.33
"""

schmalzl_fig = """\
# K. Schmalzl, D. Strauch and H. Schober, Phys. Rev. B 68 (2003) 144301:
# centres and widths (meV) of fits to neutron spectra at the X point,
# printed as numbers beside Fig. 3 (lowest-frequency X'2 mode, Q =
# (6,1,1)) and Fig. 4 (high-frequency X1 mode, Q = (7,0,0)), in units of
# 2 pi/a. The width .00063 at 300K (Fig. 4) is as printed.
mode,T_K,center_meV,width_meV
X'2,300,17.9,1.75
X'2,673,16.1,6.49
X'2,873,15.24,11.1
X'2,1073,14.09,12.3
X'2,1273,13.6,17.0
X1,300,48.62,.00063
X1,673,47.71,4.48
X1,1073,47.11,22.1
"""
TODD = """\
53.51,1.908,
57.55,2.309,
62.04,2.758,
66.74,3.253,
71.40,3.763,
76.25,4.300,
80.43,4.758,
85.32,5.295,
95.04,6.336,
104.51,7.313,
114.43,8.266,
124.37,9.146,
135.5,10.06,
146.0,10.80,
155.6,11.42,
165.9,12.03,
175.7,12.56,
186.0,13.04,
195.9,13.42,
206.2,13.82,
216.4,14.19,
226.2,14.49,
236.4,14.80,
245.8,15.04,
256.3,15.29,
266.0,15.50,
276.0,15.68,
286.4,15.84,
296.5,16.00,
298.16,16.02,extrapolated
"""

HUFFMAN = """\
3.617,0.513,1e-3 cal/(mole K),505
3.666,0.545,1e-3 cal/(mole K),501
3.707,0.560,1e-3 cal/(mole K),502
3.735,0.561,1e-3 cal/(mole K),505
3.762,0.566,1e-3 cal/(mole K),508
3.764,0.585,1e-3 cal/(mole K),509
3.785,0.603,1e-3 cal/(mole K),500
3.789,0.576,1e-3 cal/(mole K),512
3.814,0.581,1e-3 cal/(mole K),511
3.920,0.651,1e-3 cal/(mole K),505
4.050,0.717,1e-3 cal/(mole K),505
4.167,0.765,1e-3 cal/(mole K),509
4.278,0.835,1e-3 cal/(mole K),507
4.376,0.907,1e-3 cal/(mole K),505
4.581,1.026,1e-3 cal/(mole K),507
4.771,1.144,1e-3 cal/(mole K),510
4.874,1.239,1e-3 cal/(mole K),507
5.005,1.325,1e-3 cal/(mole K),509
5.035,1.359,1e-3 cal/(mole K),508
5.127,1.486,1e-3 cal/(mole K),502
5.180,1.501,1e-3 cal/(mole K),505
5.386,1.668,1e-3 cal/(mole K),508
5.485,1.696,1e-3 cal/(mole K),514
5.575,1.807,1e-3 cal/(mole K),511
5.855,2.104,1e-3 cal/(mole K),510
6.351,2.730,1e-3 cal/(mole K),508
6.465,2.804,1e-3 cal/(mole K),512
7.590,4.693,1e-3 cal/(mole K),507
8.171,5.766,1e-3 cal/(mole K),509
14.59,0.0333,cal/(mole K),507
14.81,0.0343,cal/(mole K),509
15.01,0.0371,cal/(mole K),503
15.28,0.0390,cal/(mole K),503
15.61,0.0411,cal/(mole K),505
15.91,0.0438,cal/(mole K),504
16.07,0.0439,cal/(mole K),509
16.93,0.0513,cal/(mole K),509
17.20,0.0542,cal/(mole K),508
17.40,0.0555,cal/(mole K),510
17.56,0.0576,cal/(mole K),508
17.81,0.0603,cal/(mole K),507
17.86,0.0603,cal/(mole K),509
18.17,0.0643,cal/(mole K),507
18.19,0.0635,cal/(mole K),509
18.53,0.0681,cal/(mole K),507
18.63,0.0694,cal/(mole K),506
18.92,0.0732,cal/(mole K),505
19.39,0.0776,cal/(mole K),508
19.69,0.0825,cal/(mole K),505
19.96,0.0878,cal/(mole K),501
20.19,0.0911,cal/(mole K),501
20.40,0.0952,cal/(mole K),499
20.58,0.0961,cal/(mole K),502
21.09,0.1026,cal/(mole K),503
21.30,0.1051,cal/(mole K),504
21.35,0.1075,cal/(mole K),501
21.56,0.1114,cal/(mole K),500
21.61,0.1119,cal/(mole K),501
21.81,0.1144,cal/(mole K),502
22.90,0.1357,cal/(mole K),498
23.10,0.1408,cal/(mole K),496
24.49,0.1683,cal/(mole K),495
24.95,0.1746,cal/(mole K),499
25.33,0.1879,cal/(mole K),494
25.47,0.1925,cal/(mole K),493
25.99,0.2020,cal/(mole K),495
26.13,0.2039,cal/(mole K),496
26.25,0.2079,cal/(mole K),495
26.38,0.2168,cal/(mole K),490
26.52,0.2108,cal/(mole K),497
26.66,0.2156,cal/(mole K),496
27.02,0.2287,cal/(mole K),493
27.26,0.2319,cal/(mole K),496
28.01,0.2502,cal/(mole K),496
28.11,0.2652,cal/(mole K),489
28.22,0.2585,cal/(mole K),495
28.78,0.2724,cal/(mole K),496
28.95,0.2783,cal/(mole K),495
29.37,0.2957,cal/(mole K),492
29.59,0.2978,cal/(mole K),495
29.83,0.3179,cal/(mole K),488
30.08,0.3135,cal/(mole K),495
"""

# Values transcribed from tables of publications that are not open:
# file name: (doi, origin, text).
TABLES = {
    'cooper1971_table12.csv' : ( '10.1107/S0567739471001360', (
        'M. J. Cooper and K. D. Rouse, Acta Cryst. A27 (1971) 622' ), """\
# M. J. Cooper and K. D. Rouse, Acta Cryst. A27 (1971) 622, Table 12 (p.
# 628): neutron scattering amplitude b_M of the metal (1e-12 cm), harmonic
# (alpha, 1e-12 erg/Aa^2) and anharmonic (beta_F, 1e-12 erg/Aa^3)
# parameters of the one particle potentials, temperature factors B (Aa^2)
# and B/a^2 (1e-2) of CaF2, SrF2 and BaF2 at room temperature from single
# crystal neutron diffraction, _sd the standard deviations as printed. The
# CaF2 values without one were not refined (correlation with extinction)
# but held fixed at values calculated from the temperature factors of
# Elcombe and Pryor 1970 from phonon frequency measurements (p. 627). Only
# beta_F was refined for CaF2. BaF2: Cooper, Rouse and Willis 1968.
quantity,CaF2,CaF2_sd,SrF2,SrF2_sd,BaF2,BaF2_sd
b_M,0.488,,0.688,0.013,0.522,0.13
alpha_M,6.30,,5.63,0.011,4.71,0.04
alpha_F,4.58,,3.77,0.06,3.04,0.01
-beta_F,5.66,1.16,3.95,0.46,3.06,0.26
-beta_F/alpha_F,1.24,0.25,1.05,0.12,1.01,0.09
alpha_M/alpha_F,1.38,,1.49,0.03,1.55,0.01
B_M,0.507,,0.567,0.011,0.678,0.005
B_F,0.697,,0.846,0.013,1.048,0.004
B_M/a^2,1.70,,1.69,0.03,1.76,0.01
B_F/a^2,2.34,,2.51,0.04,2.73,0.01
""" ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )
    for fn, text, origin, doi, note in (
            ( 'todd1949_table1.csv', todd.format( todd_rows = TODD ),
              'S. S. Todd, J. Am. Chem. Soc. 71 (1949) 4115',
              '10.1021/ja01180a068', 'values transcribed from the table' ),
            ( 'todd1949_table2.csv', todd2, 'S. S. Todd, J. Am. Chem. Soc. '
              '71 (1949) 4115', '10.1021/ja01180a068',
              'values transcribed from the table' ),
            ( 'huffman1960_table1.csv', huffman1.format(
                huffman_rows = HUFFMAN ), 'D. R. Huffman and M. H. Norwood, '
              'Phys. Rev. 117 (1960) 709', '10.1103/PhysRev.117.709',
              'values transcribed from the table' ),
            ( 'huffman1960_table2.csv', huffman2, 'D. R. Huffman and M. H. '
              'Norwood, Phys. Rev. 117 (1960) 709', '10.1103/PhysRev.117.709',
              'values transcribed from the table' ),
            ( 'cheetham1971_table4.csv', cheetham, 'A. K. Cheetham, B. E. F. '
              'Fender and M. J. Cooper, J. Phys. C 4 (1971) 3107',
              '10.1088/0022-3719/4/18/016',
              'values transcribed from the table' ),
            ( 'butt1993_table1.csv', butt, 'N. M. Butt, J. Bashir and M. '
              'Nasir Khan, Acta Cryst. A49 (1993) 171',
              '10.1107/S0108767392006974',
              'values transcribed from the table' ),
            ( 'schmalzl2003_table3.csv', schmalzl, 'K. Schmalzl, D. Strauch '
              'and H. Schober, Phys. Rev. B 68 (2003) 144301',
              '10.1103/PhysRevB.68.144301',
              'values transcribed from the table' ),
            ( 'schmalzl2003_fig3-4.csv', schmalzl_fig, 'K. Schmalzl, D. '
              'Strauch and H. Schober, Phys. Rev. B 68 (2003) 144301',
              '10.1103/PhysRevB.68.144301', 'values transcribed from the '
              'numbers printed beside the figures (not read off curves)' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaF2_sg225_CalciumFlouride.ncmat' )
    fetch.cod_cif( p, 9007060, note = 'Speziale and Duffy 2002, used' )
    fetch.cod_cif( p, 9009005, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 5000222, note = 'Batchelder and Simmons 1964' )
    fetch.cod_cif( p, 2300449, note = ( 'Schreyer et al. 2014, X-ray powder, '
                                        'Uiso at 298K' ) )
    fetch.cod_cif( p, 1559793, note = ( 'Kleemiss et al. 2021, X-ray single '
                                        'crystal, Uani at 100K' ) )
    fetch.cod_cif( p, 1000043, note = 'Cheetham et al. 1971' )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 2741, note = 'DFT' )
        fetch.mp_force_constants( p, 2741, note = 'VDOS candidate' )
        fetch.mp_born( p, 2741 )
    else:
        for f in ( 'mp-2741.cif', 'mp-2741_force_constants.json.xz',
                   'mp-2741_born.json' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.phonondb( p, 2741, 'e656e00b-aeae-46a8-b882-7e828ae0bbb7',
                    note = 'VDOS candidate' )
    fetch.janaf( p, 'Ca-014', note = ( 'Cp of crystalline CaF2, per mol of '
                                       'CaF2' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
