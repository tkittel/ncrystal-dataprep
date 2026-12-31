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
# structures compared (the cited one and those listed as compatible), the
# phonons of phonondb (its NIMS entry, and its files of 2018-04-17, from
# which the VDOS curves of NCrystal 4.4.6 were made, as kept by the WMD
# group), the structure, force constants and phonon DOS of the Materials
# Project (mp-21276), the heat capacity and entropy of NIST-JANAF, total
# cross sections of the elements in EXFOR (no PbS data there, see
# README.md), and the values transcribed from tables of publications.

from ncdataprep import fetch

TABLES = {
    'elcombe1967_table1.csv' : ( '10.1098/rspa.1967.0166', (
        'M. M. Elcombe, Proc. R. Soc. Lond. A 300 (1967) 210' ), '''\
# Elcombe, Proc. R. Soc. Lond. A 300 (1967) 210, Table 1 (p. 212): phonon
# frequencies (1e12 c/s = THz) of a natural single crystal of PbS (galena)
# at 296 K, measured by inelastic neutron scattering (triple-axis, C-5, NRU
# reactor, Chalk River), with the uncertainties as printed. Wave vector
# (zeta_x, zeta_y, zeta_z) in units of 2 pi/a. Rows: one per printed value,
# direction 00z, zz0 or zzz (Gamma: 000), zeta the largest coordinate.
# mark: * corrected for instrumental resolution, + (printed as a dagger)
# estimated frequency in the absence of free carriers (the second LO value
# printed at Gamma and at (0.1,0.1,0.1), the first being the observed one).
# The crystal was mounted with a (110) plane as scattering plane (text,
# p. 211), so the transverse modes along [zz0] are those polarised along
# [001], in that plane.
direction,zeta,branch,frequency_THz,err_THz,mark
000,0,TO,1.95,0.15,*
000,0,LO,6.15,0.15,
000,0,LO,6.70,0.25,+
00z,0.2,TA,0.50,0.02,
00z,0.2,LA,1.18,0.04,
00z,0.2,TO,2.51,0.08,
00z,0.2,LO,6.73,0.13,
00z,0.4,TA,0.83,0.02,
00z,0.4,LA,2.03,0.04,
00z,0.4,TO,2.76,0.05,
00z,0.4,LO,6.80,0.14,
00z,0.6,TA,1.08,0.03,
00z,0.6,LA,2.23,0.05,
00z,0.6,TO,2.72,0.10,
00z,0.6,LO,6.39,0.20,
00z,0.8,TA,1.17,0.03,
00z,0.8,LA,1.94,0.04,
00z,0.8,TO,2.70,0.10,
00z,0.8,LO,4.32,0.10,
00z,1,TA,1.20,0.03,
00z,1,LA,1.64,0.04,
00z,1,TO,2.65,0.10,
00z,1,LO,2.77,0.05,
zz0,0.2,TA,0.66,0.02,
zz0,0.2,LA,1.54,0.03,
zz0,0.2,TO,2.63,0.06,
zz0,0.2,LO,7.04,0.20,
zz0,0.4,TA,1.17,0.03,
zz0,0.4,LA,2.56,0.10,
zz0,0.4,TO,2.99,0.10,
zz0,0.4,LO,6.89,0.16,
zz0,0.6,TA,1.52,0.03,
zz0,0.6,LA,2.58,0.05,
zz0,0.6,TO,2.78,0.08,
zz0,0.6,LO,6.56,0.20,
zz0,0.8,TA,1.65,0.04,
zz0,0.8,LA,1.80,0.04,
zz0,0.8,TO,2.81,0.09,
zz0,0.8,LO,5.42,0.12,
zzz,0.1,TA,0.46,0.03,
zzz,0.1,LA,0.94,0.03,
zzz,0.1,TO,2.71,0.15,
zzz,0.1,LO,6.63,0.25,
zzz,0.1,LO,6.68,0.25,+
zzz,0.2,TA,0.91,0.02,
zzz,0.2,LA,1.80,0.03,
zzz,0.2,TO,4.07,0.15,
zzz,0.2,LO,6.90,0.17,
zzz,0.3,TA,1.21,0.02,
zzz,0.3,LA,2.48,0.10,
zzz,0.3,TO,5.20,0.15,
zzz,0.3,LO,7.29,0.20,
zzz,0.4,TA,1.41,0.03,
zzz,0.4,LA,2.89,0.05,
zzz,0.4,TO,5.55,0.20,
zzz,0.4,LO,7.28,0.15,
zzz,0.5,TA,1.48,0.03,
zzz,0.5,LA,3.05,0.10,
zzz,0.5,TO,5.82,0.17,
zzz,0.5,LO,7.13,0.15,
''' ),
    'elcombe1967_table2.csv' : ( '10.1098/rspa.1967.0166', (
        'M. M. Elcombe, Proc. R. Soc. Lond. A 300 (1967) 210' ), '''\
# Elcombe, Proc. R. Soc. Lond. A 300 (1967) 210, Table 2 (p. 213): the
# parameters of her models fitted to the frequencies of Table 1, to the
# elastic constants and to eps_inf, with the errors as printed (empty:
# fixed). I rigid ion, II to IV shell models. Force constants in e^2/2v (v
# the volume of the primitive cell), (12) nearest neighbours, (11) Pb-Pb,
# (22) S-S. Z in e, alpha in units of v, d in e. alpha_s, beta_T(12) and
# beta_T(21) are the extra parameters of model IV (the form of Cochran et
# al. for PbTe), 1 in the others, beta_T(21) tied to beta_T(12) in model IV
# (printed "="). chi: fitting error.
parameter,I,I_err,II,II_err,III,III_err,IV,IV_err
A12,16.4,2.1,27.9,1.0,42,5,29.3,1.9
B12,-3.2,0.7,-4.4,0.2,-7.2,1.1,-2.6,0.4
A11,6.3,1.1,0,,-5.4,1.9,-2.6,0.7
B11,-0.7,0.3,0,,0.6,0.3,-0.07,0.10
A22,-4.9,0.7,0,,0.3,0.7,2.6,0.4
B22,0.9,0.3,0,,0.12,0.08,-0.22,0.09
Z,1.29,0.10,1.65,0.03,2.14,0.15,1.63,0.08
alpha1,0,,0.089,0.009,0.098,0.011,0.080,0.008
d1,0,,-0.29,0.09,-0.38,0.13,0.06,0.03
alpha2,0,,0.107,0.008,0.121,0.006,0.188,0.004
d2,0,,0.56,0.08,1.09,0.18,1.01,0.08
alpha_s,1,,1,,1,,-21,16
beta_T12,1,,1,,1,,3.8,0.5
beta_T21,1,,1,,1,,3.8,
chi,7.87,,3.48,,2.59,,1.31,
''' ),
    'elcombe1967_table3.csv' : ( '10.1098/rspa.1967.0166', (
        'M. M. Elcombe, Proc. R. Soc. Lond. A 300 (1967) 210' ), '''\
# Elcombe, Proc. R. Soc. Lond. A 300 (1967) 210, Table 3 (p. 214): elastic
# constants (1e11 dyn/cm^2) and eps_inf of PbS, measured (elastic constants:
# averages of Huntington 1958 and Chudinov 1963 with their errors, eps_inf:
# 17.2(0.34) of Schoolar and Zemel 1964, while the fits used 17.3(6), text
# of p. 213) and those of her models I to IV.
constant,experiment,experiment_err,model_I,model_II,model_III,model_IV
C11,12.4,0.6,6.97,10.27,10.85,11.39
C12,3.3,0.3,2.72,3.70,2.84,2.89
C44,2.3,0.2,1.51,1.89,2.25,2.72
eps_inf,17.2,0.34,1.00,10.22,13.79,17.03
''' ),
    'noda1987_table1_pbs.csv' : ( '10.1107/S0108270187091509', (
        'Y. Noda, K. Masumoto, S. Ohba, Y. Saito, K. Toriumi, Y. Iwata and'
        ' I. Shibuya, Acta Cryst. C 43 (1987) 1443' ), '''\
# Noda et al., Acta Cryst. C 43 (1987) 1443, Table 1 (p. 1444), PbS columns:
# isotropic thermal parameters B (Aa^2) of Pb and S from single crystal X-ray
# diffraction (Mo Kalpha, corrected for absorption and thermal diffuse
# scattering, isotropic extinction refined), with the uncertainties as
# printed. The row at 293 K is marked in the table as the result of Noda,
# Ohba, Sato and Saito 1983 (Ag Kalpha), not of this work (source 1983).
# Not in the table: B_Pb = 1.1(1), B_S = 1.0(3) Aa^2 from neutron powder
# diffraction at room temperature (Rietveld, 18 reflections, R = 0.094,
# text of p. 1444).
T_K,B_Pb,err_Pb,B_S,err_S,source
120,0.54,0.02,0.58,0.04,1987
150,0.69,0.02,0.71,0.04,1987
200,0.88,0.02,0.89,0.05,1987
250,1.08,0.02,1.04,0.05,1987
298,1.29,0.02,1.23,0.04,1987
293,1.283,0.003,1.247,0.011,1983
''' ),
    'eastman1918_table6.csv' : ( '10.1021/ja02236a005', (
        'E. D. Eastman and W. H. Rodebush, J. Am. Chem. Soc. 40 (1918)'
        ' 489' ), '''\
# Eastman and Rodebush, J. Am. Chem. Soc. 40 (1918) 489, Table VI (p. 497):
# heat capacity Cp of lead sulfide (galena, small natural cubes, 1.316 mol)
# in cal/(K mol of PbS) (the values near 280 K, 12 cal, are per mol of PbS,
# though the tables are headed "atomic heat capacities"), with the 15 degree
# calorie (1 J = 0.2391 cal, p. 495), in the printed order. Error thought
# not to exceed 1% (p. 496).
T_K,Cp_cal_per_K_mol
63.8,7.71
66.6,7.96
70.0,8.09
73.1,8.34
75.9,8.40
78.8,8.63
81.7,8.80
84.6,8.88
87.4,9.07
90.1,9.12
96.9,9.45
100.0,9.59
105.3,9.68
109.2,9.70
111.8,9.84
114.3,9.88
121.9,9.98
124.2,10.10
131.3,10.33
133.6,10.34
142.3,10.64
149.1,10.61
155.0,10.90
161.7,10.84
168.4,10.95
175.3,11.24
180.0,11.13
182.3,11.17
196.6,11.40
196.7,11.50
197.6,11.45
198.7,11.48
235.0,11.80
237.0,11.86
280.7,12.01
282.7,12.16
''' ),
    'butt1993_table1_pbs.csv' : ( '10.1107/S0108767392006974', (
        'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993)'
        ' 171' ), '''\
# Butt, Bashir and Khan, Acta Cryst. A49 (1993) 171, Table 1 (p. 172), row
# PbS: recommended temperature factors at room temperature (293 K), Aa^2, of
# the cation, the anion, the mass weighted mean, and the Debye temperature
# (K), from their references [89] (Nagaiah and Sirdeshmukh 1984) and [112]
# (Sirdeshmukh and Subhadra 1972), both in Curr. Sci.
compound,B_plus,err_plus,B_minus,err_minus,B_mean,err_mean,theta_K,err_theta_K
PbS,1.36,0.10,0.78,0.03,1.28,0.10,149,6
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
    fetch.upstream_ncmat( p, 'PbS_sg225_LeadSulfide.ncmat' )
    fetch.cod_cif( p, 9008694, note = ( 'Wyckoff 1963, cited by the data '
                                        'file, a=5.9362 (the NBS cell)' ) )
    fetch.cod_cif( p, 9000001, note = ( 'Ramsdell 1925, a=5.93, listed as '
                                        'compatible' ) )
    for codid, t in ( ( 9013400, 120 ), ( 9013401, 150 ), ( 5000087, 200 ),
                      ( 9013402, 250 ), ( 9013403, 298 ) ):
        fetch.cod_cif( p, codid, note = (
            f'Noda et al. 1987, single crystal X-ray diffraction at {t} K, '
            'listed as compatible' ) )
    fetch.mp_cif( p, 21276, note = 'DFT structure, listed as compatible' )
    fetch.mp_force_constants( p, 21276, note = 'VDOS candidate' )
    fetch.mp_phonon_dos( p, 21276, note = 'phonon DOS, compared' )
    fetch.phonondb( p, 21276, '6c97c259-6390-4865-a396-bdeca24bee2e',
                    note = 'VDOS candidate' )
    phonondb_2018( p, '21276-pbs-fm-3m-225', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.janaf( p, 'Pb-008', note = ( 'Cp and S of crystalline PbS, per mol '
                                       'of PbS' ) )
    fetch.exfor( p, [ '22104002', '20603006', '11947005' ], note = (
        'total cross section of lead at eV energies, to check the Pb data '
        'of NCrystal' ) )
    fetch.exfor( p, [ '30747002', '40615005', '20603004' ], note = (
        'total cross section of sulfur at eV energies, to check the S data '
        'of NCrystal' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
