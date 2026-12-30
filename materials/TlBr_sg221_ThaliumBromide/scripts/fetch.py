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
# structures compared, the phonons of phonondb (its NIMS entry, and its files
# of 2018-04-17, from which the VDOS curves of NCrystal 4.4.6 were made, as
# kept by the WMD group), total cross sections of the elements in EXFOR (no
# TlBr data there, see README.md), the structure, phonon DOS and force
# constants of Materials Project, and the values transcribed from tables of
# publications.

from ncdataprep import fetch

TABLES = {
    'takahashi1965_table2.csv' : ( '10.1021/je60026a012', (
        'Y. Takahashi and E. F. Westrum, J. Chem. Eng. Data 10 (1965)'
        ' 244' ), '''\
# Takahashi and Westrum, J. Chem. Eng. Data 10 (1965) 244, Table II (p. 245),
# the block of thallous bromide (g.f.m. 284.279): thermodynamic functions of
# TlBr in thermochemical calories (4.1840 J) per g.f.m. and K (H-H0 in cal per
# g.f.m.), in the printed order (273.15 and 298.15 K after 350 K). Probable
# error of the heat capacity about 3% at 5 K, 0.5% at 10 K, under 0.1% above
# 20 K (text, p. 244).
T_K,Cp_cal_per_K_mol,S_cal_per_K_mol,H_minus_H0_cal_per_mol,minus_G_minus_H0_over_T_cal_per_K_mol
5,0.176,0.060,0.22,0.015
10,1.316,0.478,3.58,0.120
15,2.897,1.304,14.03,0.369
20,4.440,2.352,32.43,0.731
25,5.790,3.492,58.10,1.168
30,6.905,4.650,89.94,1.652
35,7.798,5.784,126.78,2.162
40,8.504,6.873,167.6,2.683
45,9.061,7.908,211.6,3.207
50,9.505,8.887,258.0,3.726
60,10.159,10.682,356.6,4.739
70,10.610,12.284,460.5,5.704
80,10.931,13.722,568.3,6.618
90,11.162,15.024,678.9,7.481
100,11.335,16.209,791.4,8.296
110,11.473,17.296,905.4,9.065
120,11.593,18.300,1020.8,9.793
130,11.703,19.232,1137.3,10.484
140,11.801,20.103,1254.8,11.140
150,11.884,20.920,1373.2,11.765
160,11.950,21.690,1492.4,12.362
170,12.001,22.416,1612.2,12.932
180,12.042,23.103,1732.4,13.478
190,12.081,23.755,1853.0,14.002
200,12.124,24.376,1974.1,14.505
210,12.171,24.968,2095.5,14.990
220,12.221,25.54,2217.5,15.46
230,12.270,26.08,2339.9,15.91
240,12.316,26.60,2462.9,16.34
250,12.357,27.11,2586.2,16.76
260,12.397,27.59,2710.0,17.17
270,12.438,28.06,2834.2,17.56
280,12.481,28.51,2958.8,17.95
290,12.521,28.95,3083.8,18.32
300,12.554,29.38,3209.2,18.68
350,12.695,31.32,3840.5,20.35
273.15,12.45,28.21,2873,17.69
298.15,12.55,29.30,3186,18.61
''' ),
    'cowley1967_table1.csv' : ( '10.1098/rspa.1967.0156', (
        'E. R. Cowley and A. Okazaki, Proc. R. Soc. Lond. A 300 (1967)'
        ' 45' ), '''\
# Cowley and Okazaki, Proc. R. Soc. Lond. A 300 (1967) 45, Table 1 (pp. 48-49):
# phonon frequencies of TlBr at 100 K (10^12 c/s = THz) with their errors,
# wave vectors in units of 2pi/a0, one row per printed frequency in the printed
# order. shift = nu(100 K) - nu(295 K) from the second lines (blank where none).
# column: printed column 1-4 (tells apart the repeated labels S1, S4 and T5 of
# the zone-edge blocks (z,z,1/2) and (1/2,1/2,z)). The error of the LO mode at
# (0.15,0.15,0.15) is printed 0.01 (neighbours 0.06 to 0.10, kept as printed).
h,k,l,branch,frequency_THz,err_THz,shift_THz,shift_err_THz,column,block
0,0,0,TO,1.39,0.03,-0.02,0.01,3,main
0,0,0,LO,3.37,0.08,0.04,0.08,4,main
0,0,0.05,LO,3.40,0.07,,,4,main
0,0,0.1,LA,0.59,0.02,0.08,0.01,2,main
0,0,0.1,TO,1.42,0.03,,,3,main
0,0,0.1,LO,3.43,0.07,-0.02,0.03,4,main
0,0,0.15,TA,0.41,0.015,0.026,0.010,1,main
0,0,0.2,TA,0.50,0.015,0.032,0.007,1,main
0,0,0.2,LA,1.14,0.02,,,2,main
0,0,0.2,TO,1.50,0.03,,,3,main
0,0,0.2,LO,3.43,0.07,,,4,main
0,0,0.3,TA,0.60,0.02,0.007,0.005,1,main
0,0,0.3,LA,1.57,0.03,,,2,main
0,0,0.3,TO,1.62,0.04,,,3,main
0,0,0.3,LO,3.40,0.07,0.12,0.08,4,main
0,0,0.4,TA,0.67,0.025,0.013,0.005,1,main
0,0,0.4,LA,1.87,0.04,0.04,0.02,2,main
0,0,0.4,TO,1.72,0.05,,,3,main
0,0,0.4,LO,3.33,0.07,,,4,main
0,0,0.45,LO,3.34,0.07,,,4,main
0,0,0.5,TA,0.68,0.03,0,0.005,1,main
0,0,0.5,LA,1.92,0.05,-0.02,0.02,2,main
0,0,0.5,TO,1.79,0.04,0.17,0.03,3,main
0,0,0.5,LO,3.30,0.07,-0.05,0.05,4,main
0.05,0.05,0,LO,3.48,0.10,,,4,main
0.1,0.1,0,TA,0.38,0.015,0.03,0.01,1,main
0.1,0.1,0,TO,1.46,0.03,,,3,main
0.1,0.1,0,LO,3.40,0.10,-0.03,0.07,4,main
0.15,0.15,0,TA,0.49,0.02,0.025,0.015,1,main
0.15,0.15,0,LA,1.18,0.05,0.11,0.03,2,main
0.15,0.15,0,LO,3.30,0.08,,,4,main
0.2,0.2,0,TA,0.56,0.015,0.01,0.01,1,main
0.2,0.2,0,LA,1.40,0.04,0.03,0.02,2,main
0.2,0.2,0,TO,1.60,0.04,,,3,main
0.2,0.2,0,LO,3.15,0.08,,,4,main
0.25,0.25,0,TA,0.59,0.02,0.006,0.01,1,main
0.25,0.25,0,LA,1.60,0.04,0.13,0.03,2,main
0.25,0.25,0,TO,1.62,0.03,0.09,0.02,3,main
0.3,0.3,0,TA,0.58,0.02,0.01,0.015,1,main
0.3,0.3,0,LA,1.60,0.06,0.13,0.04,2,main
0.3,0.3,0,TO,1.65,0.04,,,3,main
0.3,0.3,0,LO,2.81,0.08,,,4,main
0.35,0.35,0,TA,0.57,0.02,,,1,main
0.35,0.35,0,LA,1.55,0.04,,,2,main
0.35,0.35,0,TO,1.64,0.04,,,3,main
0.4,0.4,0,TA,0.56,0.02,,,1,main
0.4,0.4,0,LA,1.40,0.04,,,2,main
0.4,0.4,0,TO,1.54,0.04,,,3,main
0.4,0.4,0,LO,2.45,0.05,,,4,main
0.45,0.45,0,TA,0.54,0.02,,,1,main
0.45,0.45,0,LA,1.28,0.05,,,2,main
0.45,0.45,0,LO,2.27,0.04,,,4,main
0.5,0.5,0,TA,0.54,0.02,0.01,0.015,1,main
0.5,0.5,0,LA,1.24,0.03,0.02,0.02,2,main
0.5,0.5,0,TO,1.50,0.04,0.06,0.03,3,main
0.5,0.5,0,LO,2.21,0.04,0.02,0.03,4,main
0.05,0.05,0.05,TO,1.40,0.03,,,3,main
0.05,0.05,0.05,LO,3.48,0.10,,,4,main
0.1,0.1,0.1,TA,0.53,0.015,0.03,0.01,1,main
0.1,0.1,0.1,LA,0.95,0.02,,,2,main
0.1,0.1,0.1,TO,1.52,0.03,,,3,main
0.1,0.1,0.1,LO,3.23,0.10,,,4,main
0.15,0.15,0.15,TA,0.71,0.015,0.02,0.01,1,main
0.15,0.15,0.15,LA,1.26,0.03,,,2,main
0.15,0.15,0.15,TO,1.68,0.03,,,3,main
0.15,0.15,0.15,LO,3.14,0.01,,,4,main
0.2,0.2,0.2,TA,0.88,0.015,0.04,0.01,1,main
0.2,0.2,0.2,LA,1.42,0.06,,,2,main
0.2,0.2,0.2,TO,1.88,0.04,,,3,main
0.2,0.2,0.2,LO,2.78,0.10,,,4,main
0.25,0.25,0.25,TA,1.01,0.03,0.03,0.02,1,main
0.25,0.25,0.25,LA,1.44,0.04,,,2,main
0.25,0.25,0.25,TO,2.14,0.04,,,3,main
0.25,0.25,0.25,LO,2.44,0.10,,,4,main
0.3,0.3,0.3,TA,1.13,0.04,,,1,main
0.3,0.3,0.3,LA,1.27,0.03,,,2,main
0.3,0.3,0.3,TO,2.30,0.05,,,3,main
0.3,0.3,0.3,LO,2.31,0.07,,,4,main
0.35,0.35,0.35,TA,1.20,0.03,,,1,main
0.35,0.35,0.35,LA,1.29,0.03,,,2,main
0.35,0.35,0.35,TO,2.49,0.05,,,3,main
0.35,0.35,0.35,LO,2.34,0.06,,,4,main
0.4,0.4,0.4,TA,1.28,0.04,,,1,main
0.4,0.4,0.4,LA,1.28,0.03,,,2,main
0.4,0.4,0.4,TO,2.60,0.06,,,3,main
0.4,0.4,0.4,LO,2.52,0.06,,,4,main
0.45,0.45,0.45,TA,1.31,0.03,,,1,main
0.45,0.45,0.45,LA,1.31,0.03,,,2,main
0.45,0.45,0.45,TO,2.74,0.10,,,3,main
0.45,0.45,0.45,LO,2.74,0.06,,,4,main
0.5,0.5,0.5,TA,1.32,0.03,0.04,0.01,1,main
0.5,0.5,0.5,LA,1.32,0.03,0.04,0.01,2,main
0.5,0.5,0.5,TO,2.80,0.07,0.17,0.07,3,main
0.5,0.5,0.5,LO,2.80,0.07,0.17,0.07,4,main
0.1,0.1,0.5,S1,0.77,0.03,,,1,S_edge
0.1,0.1,0.5,S4,1.60,0.04,,,2,S_edge
0.1,0.1,0.5,S4,1.88,0.06,,,3,S_edge
0.1,0.1,0.5,S1,3.10,0.08,,,4,S_edge
0.2,0.2,0.5,S1,0.98,0.04,,,1,S_edge
0.2,0.2,0.5,S4,1.46,0.10,,,2,S_edge
0.2,0.2,0.5,S4,1.82,0.10,,,3,S_edge
0.2,0.2,0.5,S1,2.62,0.10,,,4,S_edge
0.3,0.3,0.5,S1,1.17,0.03,,,1,S_edge
0.3,0.3,0.5,S4,1.32,0.03,,,2,S_edge
0.3,0.3,0.5,S4,2.16,0.05,,,3,S_edge
0.3,0.3,0.5,S1,2.45,0.10,,,4,S_edge
0.4,0.4,0.5,S1,1.27,0.03,,,1,S_edge
0.4,0.4,0.5,S4,1.31,0.03,,,2,S_edge
0.4,0.4,0.5,S4,2.64,0.06,,,3,S_edge
0.4,0.4,0.5,S1,2.71,0.08,,,4,S_edge
0.5,0.5,0.1,T1,0.68,0.03,,,1,T_edge
0.5,0.5,0.1,T5,1.19,0.03,,,2,T_edge
0.5,0.5,0.1,T2',1.68,0.04,,,3,T_edge
0.5,0.5,0.1,T5,2.28,0.05,,,4,T_edge
0.5,0.5,0.2,T1,0.91,0.03,,,1,T_edge
0.5,0.5,0.2,T5,1.27,0.03,,,2,T_edge
0.5,0.5,0.2,T2',2.08,0.05,,,3,T_edge
0.5,0.5,0.2,T5,2.44,0.05,,,4,T_edge
0.5,0.5,0.3,T1,1.13,0.05,,,1,T_edge
0.5,0.5,0.3,T5,1.29,0.03,,,2,T_edge
0.5,0.5,0.3,T2',2.53,0.06,,,3,T_edge
0.5,0.5,0.3,T5,2.63,0.05,,,4,T_edge
0.5,0.5,0.4,T1,1.27,0.03,,,1,T_edge
0.5,0.5,0.4,T5,1.33,0.03,,,2,T_edge
0.5,0.5,0.4,T2',2.69,0.08,,,3,T_edge
0.5,0.5,0.4,T5,2.80,0.06,,,4,T_edge
''' ),
    'cowley1967_table2.csv' : ( '10.1098/rspa.1967.0156', (
        'E. R. Cowley and A. Okazaki, Proc. R. Soc. Lond. A 300 (1967)'
        ' 45' ), '''\
# Cowley and Okazaki, Proc. R. Soc. Lond. A 300 (1967) 45, Table 2 (p. 50):
# parameters of the shell models 7, 11.1, 11.2, 12 and 14, with their errors
# (blank: fixed). Short range force constants in units of e^2/2v (v = a0^3),
# Z and d in units of |e|, alpha in 10^-24 cm^3, and chi^2. Model 14 is used,
# with a0 = 3.948 Aa at 100 K (p. 51).
parameter,model_7,model_7_err,model_11_1,model_11_1_err,model_11_2,model_11_2_err,model_12,model_12_err,model_14,model_14_err
A12,6.79,0.63,8.56,0.47,9.09,0.17,8.98,0.45,9.30,0.48
B12,-1.38,0.27,-0.58,0.14,-0.81,0.09,-0.78,0.13,-0.89,0.15
A11,3.40,0.44,-1.66,0.50,-1.98,0.25,-1.88,0.44,-2.15,0.46
B11,-0.10,0.08,0.06,0.12,0.03,0.07,0.01,0.11,0.13,0.12
A22,0.07,0.48,1.62,0.30,1.22,0.22,1.29,0.31,1.25,0.31
B22,0.70,0.12,-0.36,0.12,-0.27,0.09,-0.29,0.10,-0.25,0.11
Z,0.88,0.04,0.94,0.06,1.0,,0.99,0.05,1.02,0.05
alpha1,0,,2.94,0.34,2.83,0.28,2.83,0.27,3.01,0.32
d1,0,,0.16,0.03,0.12,0.02,0.12,0.03,0.11,0.03
alpha2,0,,4.47,0.26,3.88,0.26,3.85,0.32,3.76,0.50
d2,0,,0.23,0.05,0.23,0.03,0.22,0.04,0.24,0.04
S0/R0,0,,1.0,,3.56,1.20,3.53,1.21,3.49,1.45
gamma_T,0,,1.0,,1.0,,1.0,,0.93,0.15
gamma_S,0,,1.0,,1.0,,1.0,,1.34,0.26
chi2,20.67,,2.27,,1.80,,1.83,,1.77,
''' ),
    'subhadra1978_table1.csv' : ( '10.1007/BF02879547', (
        'K. G. Subhadra and D. B. Sirdeshmukh, Pramana 10 (1978)'
        ' 597' ), '''\
# Subhadra and Sirdeshmukh, Pramana 10 (1978) 597, Table 1 (p. 599): mean
# Debye-Waller factor B (Aa^2, one B for both atoms) from X-ray powder
# intensities at room temperature (Cu radiation, corrected for thermal diffuse
# scattering), rms amplitude (Aa, total 3D), Debye temperatures (K) and
# Schottky formation energies (eV) of six CsCl type halides. *_ref: the
# printed superscript of the source of the value.
crystal,B_AA2,B_err_AA2,u_rms,u_rms_err,theta_xray,theta_xray_err,theta_sh,theta_sh_ref,theta_el,theta_el_ref,Es_eq3,Es_MM1971,Es_expt,Es_expt_ref,Es_expt2,Es_expt2_ref
CsBr,2.316,0.23,0.297,0.02,118,6,134,a,136,c,1.56,1.74,2.0,d,,
CsI,2.592,0.12,0.314,0.01,101,2,101,a,115,c,1.58,1.41,1.9,d,,
TlCl,2.790,0.08,0.325,0.01,101,2,157,a,125,c,1.03,1.27,1.3,d,,
TlBr,2.718,0.09,0.321,0.01,95,2,118,a,114,c,1.16,1.20,,,,
NH4Cl,1.823,0.16,0.263,0.01,268,11,285,b,270,c,1.65,1.20,1.23,e,0.8,d
NH4Br,2.605,0.21,0.314,0.01,164,7,,,177,c,1.24,1.17,1.37,e,,
''' ),
    'lowndes1969_tlbr.csv' : ( '10.1098/rspa.1969.0021', (
        'R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969)'
        ' 473' ), '''\
# Lowndes and Martin, Proc. R. Soc. Lond. A 308 (1969) 473, TlBr: static
# dielectric constant eps0 (Table 2, p. 481, accurate to better than 0.5%),
# transverse optic frequency omega0 (cm^-1) from the transmission minimum of
# thin films (Table 3, p. 482, uncertainty about 0.5%) and eps_inf (Table 6,
# p. 483, at 290 K from refractive indices in the literature, at 2 K derived
# from it with the thermal contraction, marked with an asterisk there).
T_K,eps0,omega_TO_invcm,eps_inf
2,35.1,47.2,5.64
290,30.4,47.9,5.34
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, doi = doi, url = f'https://doi.org/{doi}',
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def phonondb_2018( p, name, note ):
    # The files of an entry of phonondb of 2018-04-17 (VASP inputs,
    # FORCE_SETS, BORN), as archived in https://github.com/WMD-group/phonondb.
    fn = f'materials-id-{name}.tar.lzma'
    url = ( 'https://raw.githubusercontent.com/WMD-group/phonondb/HEAD/'
            f'phonon_db_tarred/{fn}' )
    p.add( f'phonondb_2018_{fn}', origin = (
        'phonondb (A. Togo), version 2018-04-17, as archived by the WMD group'
        ' (Imperial College London)' ), url = url, terms = 'CC-BY-4.0',
           licence_stated_at = 'https://github.com/WMD-group/phonondb',
           note = note ).write_bytes( fetch.download( url ) )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'TlBr_sg221_ThaliumBromide.ncmat' )
    fetch.cod_cif( p, 9008825, note = ( 'Wyckoff 1963, cited by the data '
                                        'file, a=3.98' ) )
    fetch.cod_cif( p, 9008793, note = 'Wyckoff 1963, a=3.97' )
    fetch.phonondb( p, 22875, '29e3dea4-3723-4f61-9766-e35b685378bd',
                    note = 'VDOS of a candidate' )
    phonondb_2018( p, '22875-tlbr-pm-3m-221', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.exfor( p, [ '22782026', '22622002', '11751008', '11751034' ],
                 note = ( 'total cross section of natural thallium, to check'
                          ' the Tl data of NCrystal' ) )
    fetch.exfor( p, [ '21376002', '21842019' ], note = (
        'total cross section of bromine, to check the Br data of NCrystal' ) )
    fetch.mp_cif( p, 22875, note = 'DFT structure, listed as compatible' )
    fetch.mp_phonon_dos( p, 22875, note = 'phonon DOS, compared' )
    fetch.mp_force_constants( p, 22875, note = ( 'force constants (pheasy),'
                                                 ' a candidate' ) )
    fetch.mp_born( p, 22875 )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
