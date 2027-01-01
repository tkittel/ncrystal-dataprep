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

# Fetches the input files: the data file as it was, the CIF files of the
# structures compared, the phonons of phonondb, the structure and force
# constants of the Materials Project, the NIST-JANAF tables of BaO, and the
# tables transcribed from publications.
# EXFOR has no measurement of BaO (see README.md).

from ncdataprep import fetch

# Transcribed tables (checked against the pages).

# Chang et al. 1975, Table 1: phonon frequencies of BaO at room
# temperature. xi in units of 2 pi/a along the direction. dnu is twice the
# standard deviation of the fitted Gaussian peak (text, p. 770). scan: Q
# constant wave vector, E constant energy (no dnu printed). Branch labels as
# printed (along [110], TA and TO are polarised along [001] and TA1 and TO1
# along [1-10], as their frequencies at xi=1 show: TA ends at LA(X)).
chang1 = """\
# Chang, Tompson, Gurmen and Muhlestein, J. Phys. Chem. Solids 36 (1975)
# 769, Table 1 (p. 771), as printed. dnu = twice the standard deviation.
direction,branch,xi,nu_THz,dnu_THz,scan
[100],TA,0.2,0.97,0.01,Q
[100],TA,0.3,1.31,0.01,Q
[100],TA,0.4,1.63,0.01,Q
[100],TA,0.5,1.93,0.03,Q
[100],TA,0.6,2.19,0.03,Q
[100],TA,0.7,2.35,0.06,Q
[100],TA,0.8,2.52,0.09,Q
[100],TA,0.9,2.59,0.07,Q
[100],TA,0.95,2.53,0.07,Q
[100],TA,1.0,2.41,0.01,Q
[100],LA,0.2,1.63,0.04,Q
[100],LA,0.3,2.21,0.04,Q
[100],LA,0.4,2.81,0.11,Q
[100],LA,0.5,3.27,0.09,Q
[100],LA,0.6,3.48,0.09,Q
[100],LA,0.8,3.90,0.09,Q
[100],TO,0.0,4.32,0.06,Q
[100],TO,0.1,4.53,0.04,Q
[100],TO,0.2,4.67,0.04,Q
[100],TO,0.4,4.92,0.05,Q
[100],TO,0.6,5.01,0.05,Q
[100],TO,0.8,4.98,0.05,Q
[100],LO,0.0,13.02,0.03,Q
[100],LO,0.1,12.81,0.06,Q
[100],LO,0.2,12.79,0.10,Q
[100],LO,0.3,12.12,0.20,Q
[100],LO,0.4,11.56,0.14,Q
[100],LO,0.5,10.73,0.09,Q
[100],LO,0.65,9.33,0.09,Q
[100],LO,0.8,7.92,0.08,Q
[100],LO,0.9,6.93,0.07,Q
[111],TA,0.1,0.87,0.01,Q
[111],TA,0.15,1.18,0.01,Q
[111],TA,0.2,1.39,0.01,Q
[111],TA,0.25,1.59,0.04,Q
[111],TA,0.3,1.77,0.03,Q
[111],TA,0.35,1.87,0.03,Q
[111],TA,0.4,1.87,0.05,Q
[111],TA,0.45,1.88,0.07,Q
[111],TA,0.5,1.99,0.07,Q
[111],LA,0.1,1.33,0.03,Q
[111],LA,0.15,1.96,0.04,Q
[111],LA,0.2,2.57,0.07,Q
[111],LA,0.3,3.65,0.08,Q
[111],LA,0.4,4.56,0.18,Q
[111],LA,0.5,4.88,0.27,Q
[111],TO,0.1,4.52,0.04,Q
[111],TO,0.2,5.28,0.05,Q
[111],TO,0.3,5.89,0.04,Q
[111],TO,0.4,6.50,0.07,Q
[111],TO,0.5,6.58,0.09,Q
[111],LO,0.1,12.80,0.2,Q
[111],LO,0.2,12.75,0.1,Q
[111],LO,0.3,12.52,0.15,Q
[111],LO,0.4,11.75,0.12,Q
[111],LO,0.5,11.64,0.14,Q
[110],TA,0.2,1.32,0.05,Q
[110],TA,0.25,1.57,0.03,Q
[110],TA,0.3,1.84,0.02,Q
[110],TA,0.4,2.38,0.1,Q
[110],TA,0.5,3.04,0.06,Q
[110],TA,0.6,3.45,0.14,Q
[110],TA,0.7,3.57,0.08,Q
[110],TA,0.8,3.77,0.08,Q
[110],TA,0.9,3.86,0.11,Q
[110],TA,1.0,4.11,0.09,Q
[110],TA1,0.4,1.65,0.02,Q
[110],TA1,0.6,2.11,0.03,Q
[110],TA1,0.8,2.37,0.08,Q
[110],TA1,0.9,2.45,0.10,Q
[110],LA,0.085,1.20,,E
[110],LA,0.213,2.40,,E
[110],LA,0.3,2.99,0.08,Q
[110],LA,0.345,3.40,,E
[110],LA,0.4,3.73,0.06,Q
[110],LA,0.5,3.89,0.09,Q
[110],LA,0.6,4.13,0.15,Q
[110],LA,0.7,3.81,0.21,Q
[110],LA,0.8,3.15,0.14,Q
[110],LA,0.9,2.97,0.10,Q
[110],TO,0.1,4.53,0.04,Q
[110],TO,0.2,4.68,0.05,Q
[110],TO,0.4,5.31,0.04,Q
[110],TO,0.5,5.72,0.07,Q
[110],TO,0.6,5.90,0.06,Q
[110],TO,0.7,6.17,0.06,Q
[110],TO,0.8,6.31,0.06,Q
[110],TO,1.0,6.49,0.07,Q
[110],TO1,0.1,4.53,0.06,Q
[110],TO1,0.2,4.98,0.08,Q
[110],TO1,0.7,5.79,0.09,Q
[110],TO1,0.8,5.39,0.04,Q
[110],TO1,0.9,5.07,0.04,Q
[110],LO,0.3,11.81,0.25,Q
[110],LO,0.4,11.32,0.22,Q
[110],LO,0.6,9.98,0.11,Q
[110],LO,0.8,7.87,0.13,Q
[110],LO,0.9,5.33,0.07,Q
[110],LO,1.0,4.94,0.07,Q
"""

# Chang et al. 1975, Table 4: elastic constants (1e11 dyn/cm2). I:
# ultrasonic data of Vetter and Bartels, II: their 15 parameter shell
# model, III: their three body model. The last row is printed "C4".
chang4 = """\
# Chang et al., J. Phys. Chem. Solids 36 (1975) 769, Table 4 (p. 772),
# 1e11 dyn/cm2. I: Vetter and Bartels (ultrasonic), II: 15 parameter
# shell model, III: three body shell model. C44 is printed "C4".
quantity,I,I_err,II,III
C11,11.2,,11.35,11.28
C12,3.6,,3.66,3.73
C44,3.4,0.4,3.63,3.29
"""

# Vetter and Bartels 1973, Table 1: adiabatic elastic constants at room
# temperature (Mbar) and their temperature derivatives (1e-4 Mbar/K).
# C'11 = (C11+C12+2C44)/2, C' = (C11-C12)/2, Bs = (C11+2C12)/3. C'11, C44
# and C' were measured, errors are rms deviations of five measurements.
vetter1 = """\
# Vetter and Bartels, J. Phys. Chem. Solids 34 (1973) 1448, Table 1
# (p. 1449). C in Mbar, dC/dT in 1e-4 Mbar/K, room temperature.
quantity,value_Mbar,err_Mbar,dCdT,dCdT_err
C'11,1.08,0.06,-2.9,0.2
C44,0.34,0.04,-1.6,0.4
C',0.38,0.05,-1.9,0.3
Bs,0.61,0.07,-0.7,0.4
"""

# Gmelin 1969, heat capacity table (called Table 4 in the text, printed
# with the caption of Table 5): Cp of BaO in mJ/(K mol BaO), smoothed and
# interpolated, BaO column as printed. Printed oddities: 4K "1 936"
# (without decimal point, above the values at 5 to 10K), 130K 35 980 (below
# the trend between 120 and 140K) and 300K 47 500 (810 above 290K, NIST-JANAF
# 47 329 at 300K). Gmelin's Debye temperature at 0K, 232(0.5)K, is in the
# text (p. 1797).
gmelin = """\
# Gmelin, Z. Naturforsch. A 24 (1969) 1794, heat capacity table (p. 1799,
# Table 4 of the text, printed with the caption of Table 5), BaO column,
# Cp in mJ/(K mol), as printed (4K printed "1 936").
# Also probably misprinted on the page, kept as printed: 130K 35 980 (below
# the trend of 120 and 140K) and 300K 47 500 (810 above 290K). The 6K row
# is printed twice (70.00 both), given once.
T_K,Cp_mJ_per_K_mol
4,1936
5,41.60
6,70.00
7,122.3
8,193.4
9,287.6
10,417.1
15,1904
20,4500
25,6890
30,9098
40,12830
50,16690
60,20310
70,23850
80,27030
90,29650
100,31880
110,33990
120,35680
130,35980
140,38610
150,39750
160,40700
170,41490
180,42220
190,42850
200,43550
210,44100
220,44600
230,44920
240,45180
250,45460
260,45710
270,46010
280,46330
290,46690
300,47500
"""

# Vidal-Valat et al. 1978, Tables 1 and 2: cell parameter and Debye-Waller
# factors of BaO at 293K (X-ray, single crystal, Mo Ka), B+ for Ba and B-
# for O.
vidal = """\
# Vidal-Valat, Vidal and Kurki-Suonio, Acta Cryst. A 34 (1978) 594, Table 1
# (cell parameter, p. 595) and Table 2 (Debye-Waller factors, p. 596), BaO.
quantity,value,err
a_AA,5.539,0.003
B_Ba_AA2,0.79,0.02
B_O_AA2,1.19,0.03
"""

def tables( p ):
    for fn, text, origin, doi in (
            ( 'chang1975_table1.csv', chang1, CHANG,
              '10.1016/0022-3697(75)90100-6' ),
            ( 'chang1975_table4.csv', chang4, CHANG,
              '10.1016/0022-3697(75)90100-6' ),
            ( 'vetter1973_table1.csv', vetter1, 'V. H. Vetter and R. A. '
              'Bartels, J. Phys. Chem. Solids 34 (1973) 1448',
              '10.1016/S0022-3697(73)80046-0' ),
            ( 'gmelin1969_cp.csv', gmelin, 'E. Gmelin, Z. Naturforsch. A 24 '
              '(1969) 1794', '10.1515/zna-1969-1120' ),
            ( 'vidalvalat1978.csv', vidal, 'G. Vidal-Valat, J. P. Vidal and '
              'K. Kurki-Suonio, Acta Cryst. A 34 (1978) 594',
              '10.1107/S0567739478001254' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the tables and text'
               ).write_text( text )

CHANG = ( 'S. S. Chang, C. W. Tompson, E. Gurmen and L. D. Muhlestein, '
          'J. Phys. Chem. Solids 36 (1975) 769' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'BaO_sg225_BariumOxide.ncmat' )
    fetch.cod_cif( p, 9008599, note = ( 'Wyckoff 1963, cited by the data '
                                        'file (AMCSD 0011277)' ) )
    fetch.cod_cif( p, 1011362, note = 'Gerlach 1922' )
    fetch.cod_cif( p, 5910030, note = 'Wyckoff 1931' )
    fetch.phonondb( p, 1342, '0ffa73a5-793e-4941-be48-cb69d52f141e' )
    fetch.mp_cif( p, 1342, note = 'DFT' )
    fetch.mp_force_constants( p, 1342 )
    fetch.mp_born( p, 1342 )
    fetch.janaf( p, 'Ba-034', note = ( 'Cp and S of crystalline BaO, per mol '
                                       'of BaO' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
