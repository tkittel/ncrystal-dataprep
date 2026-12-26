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
# structures compared, the SG15 pseudopotential and the all-electron
# equation of state of bcc Ba for the own DFPT, the heat capacity from the
# NIST-JANAF tables, the total cross sections of Havens 1952 from EXFOR, and
# tables of publications (transcribed as printed, in CSV files). phonondb
# and the Materials Project have no phonons of bcc Ba (see README.md).

import hashlib
import io
import json
import zipfile

from ncdataprep import fetch

def acwf( p ):
    # All-electron PBE equation of state of bcc Ba (average of WIEN2k and
    # FLEUR, Bosoni et al., Nat. Rev. Phys. 6 (2024) 45), to check the
    # pseudopotential. Only the Ba entries are kept from the 20 MB archive
    # (sha256 checked).
    url = ( 'https://archive.materialscloud.org/records/yf0rj-w3r97/files/'
            'ACWF-verification-data-and-scripts.zip?download=1' )
    raw = fetch.download( url )
    sha = 'b92255790ce222c6d6f429e907819cb6e8903b4bcd2592609d9d34ec4feb9242'
    assert hashlib.sha256( raw ).hexdigest() == sha
    name = ( 'ACWF-verification-data-and-scripts/reference-dataset/'
             'results-unaries-verification-PBE-v1-AE-average.json' )
    with zipfile.ZipFile( io.BytesIO( raw ) ) as z:
        d = json.loads( z.read( name ) )
    out = { k : { s : v for s, v in d[k].items() if s.startswith( 'Ba-' ) }
            for k in ( 'BM_fit_data', 'num_atoms_in_sim_cell' ) }
    p.add( 'acwf_ae_pbe_ba.json', origin = (
        'ACWF verification data (Bosoni et al., Nat. Rev. Phys. 6 (2024) 45,'
        ' https://doi.org/10.1038/s42254-023-00655-3), file ' + name +
        ' of the archive (sha256 ' + sha + '), Ba entries only (volume per'
        ' atom in Aa^3, bulk modulus in eV/Aa^3)' ),
           url = url, doi = '10.24435/materialscloud:s4-3h',
           terms = 'CC-BY-4.0' ).write_text(
               json.dumps( out, indent = 1, sort_keys = True ) + '\n' )

URL = { '10.6028/NBS.RPT.10326' : (
    'https://nvlpubs.nist.gov/nistpubs/Legacy/RPT/nbsreport10326.pdf' ) }

TABLES = {
    'mizuki1985_table1.csv' : ( '10.1103/PhysRevB.32.666', (
        'J. Mizuki, Y. Chen, K.-M. Ho and C. Stassis, Phys. Rev. B 32'
        ' (1985) 666' ), '''\
# Mizuki, Chen, Ho and Stassis, Phys. Rev. B 32 (1985) 666, Table I (pp.
# 668-669): phonon frequencies of bcc Ba measured on single crystals at
# 295K. xi in units of 2pi/a along [xi00], [xixi0] and [xixixi] (beyond 0.5
# towards H along [xixixi]). Columns: branch, xi, frequency and error (THz).
branch,xi,nu_THz,err_THz
L[x00],0.1,0.28,0.03
L[x00],0.15,0.39,0.05
L[x00],0.2,0.56,0.07
L[x00],0.3,0.82,0.07
L[x00],0.4,1.05,0.07
L[x00],0.45,1.16,0.05
L[x00],0.5,1.22,0.12
L[x00],0.55,1.38,0.03
L[x00],0.6,1.44,0.12
L[x00],0.7,1.74,0.05
L[x00],0.8,2.01,0.05
L[x00],0.85,2.09,0.05
L[x00],0.9,2.10,0.04
L[x00],0.95,2.13,0.05
T[x00],0.1,0.31,0.02
T[x00],0.15,0.50,0.03
T[x00],0.2,0.65,0.02
T[x00],0.3,0.98,0.04
T[x00],0.4,1.24,0.03
T[x00],0.45,1.40,0.03
T[x00],0.5,1.52,0.04
T[x00],0.55,1.64,0.05
T[x00],0.6,1.73,0.03
T[x00],0.65,1.85,0.04
T[x00],0.7,1.93,0.05
T[x00],0.75,1.98,0.05
T[x00],0.8,2.05,0.05
T[x00],0.9,2.15,0.05
T[x00],1.0,2.15,0.07
T1[xx0],0.1,0.27,0.02
T1[xx0],0.15,0.38,0.02
T1[xx0],0.2,0.5,0.03
T1[xx0],0.25,0.59,0.03
T1[xx0],0.3,0.65,0.03
T1[xx0],0.35,0.71,0.03
T1[xx0],0.4,0.76,0.04
T1[xx0],0.45,0.76,0.04
T1[xx0],0.5,0.75,0.04
T2[xx0],0.1,0.47,0.02
T2[xx0],0.15,0.69,0.02
T2[xx0],0.2,0.88,0.03
T2[xx0],0.3,1.23,0.03
T2[xx0],0.4,1.44,0.03
T2[xx0],0.5,1.53,0.04
L[xx0],0.1,0.6,0.04
L[xx0],0.2,1.25,0.03
L[xx0],0.3,1.81,0.04
L[xx0],0.4,2.10,0.05
L[xx0],0.5,2.30,0.07
T[xxx],0.15,0.615,0.02
T[xxx],0.2,0.80,0.04
T[xxx],0.3,1.16,0.03
T[xxx],0.4,1.47,0.03
T[xxx],0.45,1.54,0.03
T[xxx],0.5,1.72,0.05
T[xxx],0.6,1.9,0.04
T[xxx],0.7,1.99,0.03
T[xxx],0.8,2.05,0.10
T[xxx],0.9,2.08,0.08
L[xxx],0.1,0.78,0.04
L[xxx],0.2,1.56,0.05
L[xxx],0.3,2.12,0.08
L[xxx],0.35,2.10,0.09
L[xxx],0.4,1.97,0.06
L[xxx],0.5,1.72,0.03
L[xxx],0.52,1.6,0.04
L[xxx],0.575,1.4,0.04
L[xxx],0.667,1.11,0.04
L[xxx],0.79,1.4,0.05
L[xxx],0.8,1.36,0.05
L[xxx],0.9,1.9,0.06
''' ),
    'mizuki1985_table2.csv' : ( '10.1103/PhysRevB.32.666', (
        'J. Mizuki, Y. Chen, K.-M. Ho and C. Stassis, Phys. Rev. B 32'
        ' (1985) 666' ), '''\
# Mizuki, Chen, Ho and Stassis, Phys. Rev. B 32 (1985) 666, Table II (p.
# 669): atomic force constants (dyn/cm, with errors) of the
# seventh-neighbour Born-von Karman fit to Table I, and the elastic
# constants C11, C44 and (C11-C12)/2 (1e12 dyn/cm^2, no errors). The force
# constants give C11 0.0813, C44 0.1012 and (C11-C12)/2 0.0333: the printed
# (C11-C12)/2 does not follow from them (it would need C12<0).
constant,value,err
1XX,2387.3,41.0
1XY,2623.1,74.8
2XX,588.5,145.7
2YY,799.3,69.5
3XX,-332.5,37.6
3ZZ,384.6,76.4
3XY,0.1,70.6
4XX,176.0,63.4
4YY,22.3,37.1
4YZ,-47.0,43.2
4XZ,26.1,37.6
5XX,-186.2,35.8
5XY,-112.5,61.4
6XX,133.1,131.1
6YY,13.3,66.9
7XX,-57.4,24.5
7ZZ,13.2,35.5
7YZ,-55.2,31.3
7XY,-55.0,31.0
C11,0.08118,
C44,0.10108,
(C11-C12)/2,0.04247,
''' ),
    'buchenau1984_table3.csv' : ( '10.1103/PhysRevB.30.3502', (
        'U. Buchenau, M. Heiroth, H. R. Schober, J. Evers and G. '
        'Oehlinger, Phys. Rev. B 30 (1984) 3502' ), '''\
# Buchenau, Heiroth, Schober, Evers and Oehlinger, Phys. Rev. B 30 (1984)
# 3502, Table III (p. 3503): Born-von Karman constants of bcc Ba (N/m) at
# 100 and 293K, fitted to time-of-flight spectra of polycrystals. The row
# printed as 2xy can only be 2yy for a (100) bond (axially symmetric
# model).
constant,T100K,T293K
1xx,2.70,2.43
1xy,2.93,2.81
2xx,1.53,2.31
2xy,0.73,0.92
3xx,-0.24,-0.40
3zz,0.01,-0.09
3xy,-0.25,-0.31
''' ),
    'buchenau1984_table1.csv' : ( '10.1103/PhysRevB.30.3502', (
        'U. Buchenau, M. Heiroth, H. R. Schober, J. Evers and G. '
        'Oehlinger, Phys. Rev. B 30 (1984) 3502' ), '''\
# Buchenau, Heiroth, Schober, Evers and Oehlinger, Phys. Rev. B 30 (1984)
# 3502, Table I (p. 3502): elastic constants of Ba (GPa) from the slopes of
# the measured branches, and c11 calculated from c', c44 and the bulk
# modulus. The rows of Sr left out. Columns: substance, T (K), c' and
# error, c44 and error, c11 (neutrons) and error, c11 (calc).
substance,T,cprime,cprime_err,c44,c44_err,c11_neutrons,c11_neutrons_err,c11_calc
Ba,100,2.7,0.2,11.8,1,,,13.0
Ba,293,2.29,0.1,9.5,0.5,10,3,12.6
''' ),
    'koester1985_table4.csv' : ( '10.1007/BF01412022', (
        'L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 322 '
        '(1985) 105' ), '''\
# Koester, Knopf and Waschkowski, Z. Phys. A 322 (1985) 105, Table 4 (p.
# 110), rows 1 to 3 (BaF2 single crystals): cross sections per Ba atom
# (barn) at epithermal energies, with the cross section of F (7.28 barn)
# subtracted. Errors as printed (last digit). The rows of BaCO3 and of the
# enriched isotopes left out.
row,quantity,E_eV,value,err
1,total cross section per Ba atom (sigma_t/atom),1.26,3.48,0.06
1,total cross section per Ba atom (sigma_t/atom),5.19,3.47,0.06
1,total cross section per Ba atom (sigma_t/atom),18.8,3.49,0.06
1,total cross section per Ba atom (sigma_t/atom),132,3.46,0.05
2,free atom scattering cross section (sigma_s free),1.26,3.32,0.07
2,free atom scattering cross section (sigma_s free),5.19,3.39,0.07
2,free atom scattering cross section (sigma_s free),18.8,3.44,0.06
2,free atom scattering cross section (sigma_s free),132,3.44,0.05
3,bound atom scattering cross section (sigma_s),1.26,3.29,0.07
3,bound atom scattering cross section (sigma_s),5.19,3.35,0.07
3,bound atom scattering cross section (sigma_s),18.8,3.40,0.06
3,bound atom scattering cross section (sigma_s),132,3.40,0.05
''' ),
    'furukawa1970_table6.csv' : ( '10.6028/NBS.RPT.10326', (
        'G. T. Furukawa and S. Ishihara, NBS Report 10326 (National '
        'Bureau of Standards, 1970), chapter 2' ), '''\
# Furukawa and Ishihara, NBS Report 10326 (1970), ch. 2, Table 6 (p. 32):
# molar thermodynamic functions of Ba metal from 0 to 375K, smoothed from
# their measurements (18 to 370K) and those of Roberts 1957 below. The
# anomaly seen from 44 to 66K is added as a step at 57K (two rows). Sample
# of 95.6 mol% Ba, corrected for O as BaO. Columns: T (K),
# Cp (J/(K mol)), H-H0 (J/mol), S (J/(K mol)). The first digit of H-H0 at
# 165 and 350K is faint on the scan (taken from the increments).
T,Cp,H_minus_H0,S
0.00,0.000,0.000,0.000
5.00,0.249,0.309,0.084
10.00,1.930,4.974,0.666
15.00,5.293,22.479,2.040
20.00,9.261,58.955,4.111
25.00,12.512,113.77,6.544
30.00,15.028,182.87,9.057
35.00,16.983,263.12,11.527
40.00,18.488,351.95,13.897
45.00,19.674,447.47,16.146
50.00,20.607,548.27,18.269
55.00,21.333,653.20,20.268
57.00,21.578,696.11,21.035
57.00,21.578,700.15,21.106
60.00,21.906,765.38,22.221
65.00,22.377,876.12,23.993
70.00,22.777,989.03,25.667
75.00,23.124,1103.8,27.250
80.00,23.427,1220.2,28.753
85.00,23.690,1338.0,30.181
90.00,23.920,1457.0,31.542
95.00,24.121,1577.2,32.840
100.00,24.300,1698.2,34.082
105.00,24.459,1820.1,35.272
110.00,24.603,1942.8,36.413
115.00,24.735,2066.1,37.510
120.00,24.858,2190.1,38.565
125.00,24.975,2314.7,39.582
130.00,25.086,2439.8,40.564
135.00,25.193,2565.5,41.513
140.00,25.296,2691.8,42.431
145.00,25.397,2818.5,43.320
150.00,25.495,2945.7,44.183
155.00,25.591,3073.5,45.020
160.00,25.685,3201.6,45.834
165.00,25.776,3330.3,46.626
170.00,25.866,3459.4,47.397
175.00,25.954,3589.0,48.148
180.00,26.041,3718.9,48.880
185.00,26.126,3849.4,49.595
190.00,26.209,3980.2,50.293
195.00,26.289,4111.4,50.975
200.00,26.369,4243.1,51.641
205.00,26.449,4375.1,52.293
210.00,26.529,4507.6,52.932
215.00,26.609,4640.4,53.557
220.00,26.691,4773.7,54.169
225.00,26.774,4907.3,54.770
230.00,26.858,5041.4,55.360
235.00,26.942,5175.9,55.938
240.00,27.026,5310.8,56.506
245.00,27.111,5446.2,57.064
250.00,27.196,5582.0,57.613
255.00,27.282,5718.2,58.152
260.00,27.368,5854.8,58.683
265.00,27.455,5991.8,59.205
270.00,27.544,6129.3,59.719
273.15,27.600,6216.2,60.039
275.00,27.634,6267.3,60.225
280.00,27.726,6405.7,60.724
285.00,27.821,6544.5,61.216
290.00,27.919,6683.9,61.700
295.00,28.022,6823.7,62.179
298.15,28.089,6912.1,62.476
300.00,28.129,6964.1,62.650
305.00,28.242,7105.0,63.116
310.00,28.360,7246.5,63.576
315.00,28.486,7388.7,64.031
320.00,28.618,7531.4,64.481
325.00,28.757,7674.8,64.926
330.00,28.904,7819.0,65.366
335.00,29.058,7963.9,65.802
340.00,29.219,8109.6,66.233
345.00,29.385,8256.1,66.661
350.00,29.557,8403.4,67.085
355.00,29.732,8551.7,67.506
360.00,29.910,8700.8,67.923
365.00,30.086,8850.8,68.336
370.00,30.260,9001.6,68.747
373.15,30.366,9097.1,69.004
375.00,30.427,9153.4,69.154
''' ),
    'roberts1957_table1.csv' : ( '10.1088/0370-1301/70/8/302', (
        'L. M. Roberts, Proc. Phys. Soc. B 70 (1957) 738' ), '''\
# Roberts, Proc. Phys. Soc. B 70 (1957) 738, Table 1 (p. 741): smoothed
# atomic heats of Ba (J/(K mol)) from 1.5 to 20K. The columns of Ca and Sr
# left out.
T,Cp
1.5,0.0090
2,0.0169
2.5,0.0293
3,0.0471
3.5,0.0725
4,0.107
4.5,0.154
5,0.220
6,0.408
7,0.665
8,1.00
9,1.38
10,1.85
12,2.94
14,4.11
16,5.44
18,6.80
20,8.16
''' ),
    'alcock1993_table6-4.csv' : ( '10.1063/1.555935', (
        'C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. '
        'Ref. Data 22 (1993) 1' ), '''\
# Alcock, Chase and Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1, Table 6-4
# (p. 75): adopted thermodynamic functions of Ba below 298.15K, from fits
# to Roberts 1957 below 4K, to Roberts 1957 (5-10K) and the smooth curve of
# Furukawa and Ishihara 1970 (12-20K) from 4 to 20K, and to Furukawa and
# Ishihara 1970 above, without their anomaly at 57K (pp. 72-73). A second
# Cp value printed in parentheses at 20, 80 and 298.15K (where the fits
# join) is in its own column. Columns: T (K), Cp, Cp in parentheses
# (J/(K mol)), H-H0 (J/mol), S (J/(K mol)).
T,Cp,Cp_bracket,H_minus_H0,S
5,0.2460,,0.288,0.0798
10,1.8789,,4.733,0.6334
15,5.2932,,22.137,1.9980
20,9.2735,9.249,58.614,4.0692
25,12.540,,113.517,6.5058
30,15.017,,182.677,9.0208
35,16.950,,262.789,11.487
40,18.474,,351.502,13.854
45,19.674,,446.992,16.102
50,20.611,,547.802,18.225
60,21.907,,760.933,22.108
70,22.728,,984.359,25.550
80,23.410,23.435,1215.028,28.629
90,23.904,,1451.817,31.418
100,24.280,,1692.799,33.956
120,24.861,,2184.503,38.437
140,25.313,,2686.403,42.305
160,25.695,,3196.565,45.710
180,26.038,,3713.934,48.757
200,26.364,,4237.965,51.517
220,26.686,,4768.453,54.045
240,27.016,,5305.449,56.381
260,27.365,,5849.216,58.557
280,27.740,,6400.204,60.598
298.15,28.110,28.110,6906.992,62.352
''' ),
    'alcock1993_table6-14.csv' : ( '10.1063/1.555935', (
        'C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. '
        'Ref. Data 22 (1993) 1' ), '''\
# Alcock, Chase and Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1, Table
# 6-14 (p. 77): smoothed heat capacities of Ba of Rakhmenkulov et al.
# (1976), as quoted there (the original was not read). Above 100K they are
# higher than those of Furukawa and Ishihara, by over 2% at 300K.
# Columns: T (K), Cp (J/(K mol)).
T,Cp
12,3.356
15,5.510
20,9.071
25,12.221
30,14.719
35,16.631
40,18.179
45,19.443
50,20.468
55,21.284
60,21.912
65,22.393
70,22.761
75,23.087
80,23.389
85,23.66
90,23.92
100,24.35
110,24.67
130,25.23
150,25.74
170,26.18
190,26.60
210,26.98
230,27.31
250,27.65
270,28.08
290,28.53
298.15,28.72
300,28.77
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        url = URL.get( doi, f'https://doi.org/{doi}' )
        p.add( fn, origin = origin, url = url, doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Ba_sg229.ncmat' )
    fetch.cod_cif( p, 9008529, note = ( 'Wyckoff 1963, 300K, cited by the '
                                        'old file, used' ) )
    fetch.cod_cif( p, 9008528, note = 'Wyckoff 1963, 5K' )
    fetch.cod_cif( p, 9012729, note = 'Hirst et al. 1956, 25C' )
    fetch.mp_cif( p, 122, note = 'DFT' )
    fetch.sg15( p, 'Ba' )
    acwf( p )
    fetch.janaf( p, 'Ba-002', note = 'Cp of crystalline Ba' )
    fetch.exfor( p, [ '11361007' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
