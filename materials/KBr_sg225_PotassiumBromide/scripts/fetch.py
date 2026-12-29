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
# kept by the WMD group), the heat capacity and entropy of NIST-JANAF, and
# total cross sections of the elements in EXFOR (no KBr data there, see
# README.md), the structure and phonon DOS of Materials Project, and the
# values transcribed from tables of publications.

from ncdataprep import fetch

TABLES = {
    'berg1957_table2.csv' : ( '10.1098/rspa.1957.0189', (
        'W. T. Berg and J. A. Morrison, Proc. R. Soc. Lond. A 242 (1957)'
        ' 467' ), '''\
# Berg and Morrison, Proc. R. Soc. Lond. A 242 (1957) 467, Table 2 (p. 471):
# smoothed heat capacity Cp of KBr from adiabatic calorimetry, and Cp-Cv from
# the thermal expansion, compressibility and density (their Appendix B), in
# cal/(mol K) (thermochemical calorie, 4.184 J), per mol of KBr. The value at
# 2.5 K is in parentheses in the table (extrapolated). Empty: not given (Cp-Cv
# negligible). Accuracy of Cp (p. 474): 2% at 3 K, 0.5% from 10 to 20 K, 0.2%
# above 20 K. Cp-Cv uncertain by about 10% below 100 K (p. 472).
T_K,Cp_cal_per_K_mol,CpmCv_cal_per_K_mol,extrapolated
2.5,0.00278,,1
3,0.00484,,0
5,0.0237,,0
10,0.2319,,0
15,0.780,,0
20,1.604,,0
25,2.544,0.002,0
30,3.510,0.005,0
40,5.316,0.016,0
50,6.788,0.028,0
60,7.914,0.046,0
80,9.421,0.096,0
100,10.305,0.154,0
125,10.975,0.214,0
150,11.410,0.266,0
175,11.710,0.318,0
200,11.915,0.374,0
225,12.085,0.432,0
250,12.245,0.490,0
270,12.370,0.540,0
''' ),
    'woods1963_table3.csv' : ( '10.1103/PhysRev.131.1025', (
        'A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran, Phys.'
        ' Rev. 131 (1963) 1025' ), '''\
# Woods, Brockhouse, Cowley and Cochran, Phys. Rev. 131 (1963) 1025, Table III
# (p. 1027): phonon frequencies (1e12 cps = THz) of a single crystal of KBr at
# 90 K, measured by inelastic neutron scattering, along [00z], [zz0] and
# [zzz], with branch labels as published. s is the length of the wave vector
# aq/2pi as printed: z for [00z], sqrt(2) z for [zz0], sqrt(3) z for [zzz].
# star: marked with an asterisk ("included on more than one branch").
direction,branch,s,frequency_THz,err_THz,star
00z,LA,0.2,1.19,0.05,0
00z,LA,0.3,1.64,0.04,0
00z,LA,0.4,2.12,0.04,0
00z,LA,0.5,2.48,0.05,0
00z,LA,0.6,2.68,0.07,0
00z,LA,0.7,2.58,0.05,0
00z,LA,0.8,2.47,0.04,0
00z,LA,0.9,2.27,0.04,0
00z,LA,1.0,2.15,0.03,1
00z,TA,0.3,0.61,0.03,0
00z,TA,0.4,0.77,0.02,0
00z,TA,0.5,0.90,0.03,0
00z,TA,0.6,1.04,0.02,0
00z,TA,0.7,1.15,0.02,0
00z,TA,0.8,1.21,0.02,0
00z,TA,0.9,1.26,0.02,0
00z,TA,1.0,1.25,0.02,1
00z,LO,0.0,5.00,0.05,1
00z,LO,0.2,4.77,0.1,0
00z,LO,0.4,4.37,0.1,0
00z,LO,0.6,3.80,0.08,0
00z,LO,0.8,3.80,0.06,0
00z,LO,1.0,4.02,0.07,1
00z,TO,0.0,3.60,0.03,1
00z,TO,0.2,3.59,0.05,0
00z,TO,0.4,3.66,0.07,0
00z,TO,0.6,3.66,0.06,0
00z,TO,0.8,3.71,0.05,0
00z,TO,1.0,3.72,0.04,1
zz0,LA,0.23,1.13,0.04,0
zz0,LA,0.43,1.93,0.05,0
zz0,LA,0.63,2.42,0.06,0
zz0,LA,0.83,2.63,0.06,0
zz0,LA,0.99,2.36,0.05,0
zz0,LA,1.19,1.75,0.04,0
zz0,LA,1.41,1.25,0.02,1
zz0,TA,0.4,0.82,0.04,0
zz0,TA,0.6,1.26,0.05,0
zz0,TA,0.8,1.64,0.06,0
zz0,TA,1.0,1.95,0.06,0
zz0,TA,1.2,2.09,0.05,0
zz0,TA,1.41,2.15,0.03,1
zz0,LO,0.0,5.00,0.05,1
zz0,LO,0.04,5.01,0.1,0
zz0,LO,0.24,4.80,0.1,0
zz0,LO,0.64,4.16,0.2,0
zz0,LO,0.97,3.80,0.05,0
zz0,LO,1.41,3.72,0.04,1
zz0,TO,0.0,3.60,0.03,1
zz0,TO,0.41,3.67,0.05,0
zz0,TO,1.00,3.86,0.05,0
zz0,TO,1.41,4.02,0.07,1
zzz,LA,0.31,1.40,0.03,0
zzz,LA,0.43,1.84,0.03,0
zzz,LA,0.52,2.16,0.04,0
zzz,LA,0.62,2.48,0.05,0
zzz,LA,0.78,2.78,0.04,0
zzz,LA,0.87,2.82,0.04,0
zzz,TA,0.31,0.98,0.04,0
zzz,TA,0.38,1.29,0.04,0
zzz,TA,0.42,1.33,0.04,0
zzz,TA,0.47,1.48,0.03,0
zzz,TA,0.52,1.60,0.04,0
zzz,TA,0.62,1.82,0.04,0
zzz,TA,0.74,2.09,0.04,0
zzz,TA,0.87,2.20,0.03,0
zzz,LO,0.0,5.00,0.05,1
zzz,LO,0.10,4.93,0.08,0
zzz,LO,0.17,4.89,0.05,0
zzz,LO,0.21,4.85,0.06,0
zzz,LO,0.43,4.71,0.08,0
zzz,LO,0.64,4.46,0.06,0
zzz,LO,0.87,4.34,0.05,0
zzz,TO,0.0,3.60,0.03,1
zzz,TO,0.22,3.55,0.05,0
zzz,TO,0.43,3.40,0.04,0
zzz,TO,0.65,3.23,0.07,0
zzz,TO,0.87,3.06,0.05,0
''' ),
    'woods1963_tables2-4.csv' : ( '10.1103/PhysRev.131.1025', (
        'A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran, Phys.'
        ' Rev. 131 (1963) 1025' ), '''\
# Woods, Brockhouse, Cowley and Cochran, Phys. Rev. 131 (1963) 1025.
# Table II (p. 1027), KBr column: optical frequencies at q=0 (THz, at 90 K
# from the neutron data) and the dielectric constants they compare with
# (estimated from Born and Huang, Table XVII, and Roberts 1949).
# Table IV (p. 1028): frequencies (THz) of nonsymmetric modes of KBr at 90 K
# at (z,z,1-z) and (z,z,z+0.4) in units of 2pi/a, nu1 to nu4 (empty: not
# given). Rows: table,quantity or line,z,values...
table,quantity,z,nu1,err1,nu2,err2,nu3,err3,nu4,err4
II,nu_LO,,5.00,0.05,,,,,,
II,nu_TO,,3.60,0.03,,,,,,
II,nu_LO/nu_TO,,1.39,0.02,,,,,,
II,eps0,,4.46,0.15,,,,,,
II,eps_inf,,2.36,0.03,,,,,,
II,sqrt(eps0/eps_inf),,1.38,0.03,,,,,,
IV,"(z,z,1-z)",0.1,1.41,0.04,2.20,0.04,,,,
IV,"(z,z,1-z)",0.2,1.85,0.07,,,3.68,0.07,,
IV,"(z,z,1-z)",0.3,2.22,0.04,2.42,0.03,3.47,0.05,4.09,0.08
IV,"(z,z,1-z)",0.4,2.14,0.06,2.64,0.04,3.26,0.06,4.28,0.08
IV,"(z,z,z+0.4)",0.1,1.14,0.03,2.48,0.04,3.55,0.05,4.14,0.1
IV,"(z,z,z+0.4)",0.2,1.70,0.05,2.52,0.07,3.43,0.06,4.16,0.08
IV,"(z,z,z+0.4)",0.3,2.22,0.04,2.42,0.03,3.47,0.05,4.09,0.08
IV,"(z,z,z+0.4)",0.4,1.86,0.06,2.64,0.04,3.57,0.05,4.16,0.08
IV,"(z,z,z+0.4)",0.5,1.49,0.06,2.64,0.04,3.73,0.07,4.14,0.06
''' ),
    'butt1976_table1.csv' : ( '10.1107/S0567739476001435', (
        'N. M. Butt, N. Ahmed, M. M. Beg, M. A. Atta, J. Aslam and Q. H.'
        ' Khan, Acta Cryst. A32 (1976) 674' ), '''\
# Butt, Ahmed, Beg, Atta, Aslam and Khan, Acta Cryst. A32 (1976) 674, Table 1
# (p. 675): room temperature B values (Aa^2) of KBr. P: powder, S: single
# crystal. tds: 1 if marked as corrected for thermal diffuse scattering.
# Empty: no uncertainty given. The table gives Reid and Smith as 1973, the
# text and the reference list 1970. The text quotes 2.37(5) Aa^2 for Bacon et
# al. 1973. The present work gives one value for both elements.
reference,B_K,err_K,B_Br,err_Br,method,tds
Pryor 1966,2.17,0.3,2.67,0.3,neutron (P),1
Pryor 1966,2.21,,2.49,,calculated from 400 K dispersion relations,0
Meisalo and Inkinen 1967,2.45,0.15,2.23,0.15,X-ray (P),1
Atoji 1972,2.6,0.2,2.5,0.2,neutron (P),0
Bacon et al. 1973,2.39,0.05,2.36,0.05,neutron (S),1
Reid and Smith 1970,2.26,,2.46,,calculated on shell model,0
present work,2.33,0.09,2.33,0.09,neutron (P),0
''' ),
    'butt1993_table1_kbr.csv' : ( '10.1107/S0108767392006974', (
        'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993)'
        ' 171' ), '''\
# Butt, Bashir and Khan, Acta Cryst. A49 (1993) 171, Table 1 (p. 172), row
# KBr: recommended temperature factors at room temperature (293 K), Aa^2,
# weighted means (weights 1/sigma^2) of nine literature values, with and
# without corrections for thermal diffuse scattering: B of the cation, of
# the anion, mass weighted mean, and the Debye temperature (K) from it.
compound,B_plus,err_plus,B_minus,err_minus,B_mean,err_mean,theta_K,err_theta_K
KBr,2.36,0.04,2.38,0.04,2.37,0.06,155,2
''' ),
    'lowndes1969_kbr.csv' : ( '10.1098/rspa.1969.0021', (
        'R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969)'
        ' 473' ), '''\
# Lowndes and Martin, Proc. R. Soc. Lond. A 308 (1969) 473, KBr: static
# dielectric constant eps0 (Table 2, p. 481, accurate to better than 0.5%),
# transverse optic frequency omega0 (cm^-1) from the transmission minimum of
# thin films (Table 3, p. 482, uncertainty about 0.5%) and eps_inf (Table 6,
# p. 483), at 2 K and 290 K.
T_K,eps0,omega_TO_invcm,eps_inf
2,4.52,123,2.39
290,4.90,114,2.36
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
    fetch.upstream_ncmat( p, 'KBr_sg225_PotassiumBromide.ncmat' )
    fetch.cod_cif( p, 9008650, note = ( 'Wyckoff 1963, cited by the data '
                                        'file, a=6.600' ) )
    fetch.cod_cif( p, 1010046, note = 'Ott 1926, a=6.585 (in kX units)' )
    fetch.cod_cif( p, 9009734, note = 'Ahtee 1969, a=6.5847' )
    fetch.phonondb( p, 23251, 'a9c62dd8-dc6f-411b-9f86-352f32b5d1b6',
                    note = 'VDOS of the candidate' )
    phonondb_2018( p, '23251-kbr-fm-3m-225', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.janaf( p, 'Br-015', note = ( 'Cp and S of crystalline KBr, per mol '
                                       'of KBr' ) )
    fetch.exfor( p, [ '21376002', '21842019' ], note = (
        'total cross section of bromine, to check the Br data of NCrystal' ) )
    fetch.exfor( p, [ '11443003' ], note = (
        'total cross section of potassium metal, to check the K data of '
        'NCrystal' ) )
    fetch.mp_cif( p, 23251, note = 'DFT structure, listed as compatible' )
    fetch.mp_phonon_dos( p, 23251, note = 'phonon DOS, compared' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
