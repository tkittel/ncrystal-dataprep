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



# Fetches the input files: the data file as it was, CIF files of the structures
# compared, the phonons of the Materials Project (for comparison only), the
# total cross sections from EXFOR shown on the validation page, and the
# phonons and force constants of Dutton et al. 1972 transcribed from its
# tables. NIST-JANAF has
# no table of Pt, and phonondb no elemental metals. The note
# materialsproject.md was written by a search across materials and is kept with
# its entry.

from ncdataprep import fetch

exfor = [ '31092003', '12184003', '11879002', '11897006' ]

# Tables of publications, transcribed as printed (see the headers).
DUTTON = ( 'D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys.'
           ' 50 (1972) 2915', '10.1139/p72-385' )
TABLES = {
    'dutton1972_table1.csv' : ( *DUTTON, '''\
# D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys. 50 (1972)
# 2915, Table 1 (p. 2917): phonon frequencies nu (THz) of platinum at 90 K
# with their errors, measured by inelastic neutron scattering (triple-axis,
# NRU Chalk River) on a single crystal (99.99%). Branches along [00z],
# [zzz], [0zz] from Gamma and [1z0] from X (z in units of 2pi/a), as
# printed. The T1 branch along [0zz] is in Table 2.
branch,zeta,nu_THz,nu_err_THz,unsure
[00z]T,0.10,0.50,0.03,0
[00z]T,0.15,0.75,0.02,0
[00z]T,0.20,1.00,0.02,0
[00z]T,0.25,1.23,0.02,0
[00z]T,0.30,1.48,0.03,0
[00z]T,0.35,1.71,0.02,0
[00z]T,0.40,1.98,0.02,0
[00z]T,0.45,2.22,0.02,0
[00z]T,0.50,2.45,0.05,0
[00z]T,0.55,2.70,0.03,0
[00z]T,0.60,2.93,0.03,0
[00z]T,0.65,3.09,0.03,0
[00z]T,0.70,3.30,0.03,0
[00z]T,0.80,3.57,0.04,0
[00z]T,0.90,3.76,0.04,0
[00z]T,1.00,3.84,0.05,0
[00z]L,0.20,1.99,0.05,0
[00z]L,0.30,2.79,0.04,0
[00z]L,0.40,3.52,0.05,0
[00z]L,0.50,4.19,0.05,0
[00z]L,0.60,4.77,0.03,0
[00z]L,0.70,5.18,0.03,0
[00z]L,0.80,5.56,0.04,0
[00z]L,0.90,5.73,0.05,0
[00z]L,1.00,5.80,0.08,0
[zzz]T,0.10,0.76,0.02,0
[zzz]T,0.15,1.06,0.03,0
[zzz]T,0.20,1.40,0.03,0
[zzz]T,0.25,1.72,0.03,0
[zzz]T,0.30,2.08,0.03,0
[zzz]T,0.35,2.38,0.04,0
[zzz]T,0.40,2.63,0.05,0
[zzz]T,0.50,2.90,0.03,0
[zzz]L,0.10,1.76,0.05,0
[zzz]L,0.15,2.64,0.05,0
[zzz]L,0.20,3.44,0.06,0
[zzz]L,0.30,4.77,0.04,0
[zzz]L,0.40,5.60,0.04,0
[zzz]L,0.50,5.85,0.05,0
[0zz]T2,0.10,0.70,0.02,0
[0zz]T2,0.15,1.05,0.02,0
[0zz]T2,0.20,1.38,0.02,0
[0zz]T2,0.25,1.73,0.03,0
[0zz]T2,0.30,2.06,0.03,0
[0zz]T2,0.35,2.36,0.04,0
[0zz]T2,0.40,2.71,0.03,0
[0zz]T2,0.45,3.10,0.03,0
[0zz]T2,0.50,3.47,0.03,0
[0zz]T2,0.55,3.85,0.03,0
[0zz]T2,0.60,4.20,0.03,0
[0zz]T2,0.70,4.87,0.03,0
[0zz]T2,0.80,5.36,0.05,0
[0zz]T2,0.90,5.66,0.07,0
[0zz]T2,1.00,5.80,0.08,0
[0zz]L,0.10,1.49,0.04,0
[0zz]L,0.15,2.14,0.03,0
[0zz]L,0.20,2.82,0.04,0
[0zz]L,0.25,3.40,0.05,0
[0zz]L,0.30,3.94,0.05,0
[0zz]L,0.325,4.20,0.08,0
[0zz]L,0.40,4.77,0.07,0
[0zz]L,0.50,4.98,0.07,0
[0zz]L,0.60,4.95,0.07,0
[0zz]L,0.75,4.30,0.07,0
[0zz]L,0.90,3.89,0.06,0
[0zz]L,1.00,3.84,0.05,0
[1z0]Lambda,0.10,3.72,0.10,0
[1z0]Lambda,0.30,3.50,0.10,0
[1z0]Lambda,0.40,3.36,0.05,0
[1z0]Lambda,0.50,3.25,0.08,0
[1z0]Pi,0.10,5.70,0.09,0
[1z0]Pi,0.20,5.58,0.07,0
[1z0]Pi,0.30,5.28,0.07,0
[1z0]Pi,0.40,4.95,0.07,0
[1z0]Pi,0.50,4.65,0.07,0
[1z0]Pi,0.60,4.44,0.08,0
[1z0]Pi,0.75,4.03,0.05,0
''' ),
    'dutton1972_table2.csv' : ( *DUTTON, '''\
# D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys. 50 (1972)
# 2915, Table 2 (p. 2918): the T1 branch along [0zz] (Kohn anomaly near z =
# 0.35) at 90, 296 and 473 K, frequencies nu (THz) with their errors, blanks
# as printed.
zeta,nu90_THz,nu90_err_THz,nu296_THz,nu296_err_THz,nu473_THz,nu473_err_THz,unsure
0.100,0.580,0.02,0.510,0.02,0.495,0.02,0
0.125,,,0.660,0.02,0.635,0.02,0
0.150,0.835,0.02,0.780,0.02,0.750,0.02,0
0.175,,,0.900,0.02,0.860,0.02,0
0.200,1.050,0.02,1.005,0.02,0.970,0.02,0
0.225,,,1.125,0.02,1.085,0.02,0
0.250,1.255,0.02,1.210,0.02,1.180,0.02,0
0.275,1.345,0.02,1.300,0.02,1.270,0.02,0
0.300,1.430,0.02,1.390,0.02,1.375,0.02,0
0.325,1.510,0.03,1.485,0.02,1.470,0.02,0
0.350,1.540,0.03,1.570,0.02,1.560,0.02,0
0.375,1.650,0.03,1.665,0.02,1.670,0.02,0
0.400,1.770,0.03,1.775,0.02,1.780,0.02,0
0.425,1.895,0.02,1.900,0.02,1.900,0.02,0
0.450,2.020,0.02,2.025,0.02,2.045,0.02,0
0.475,,,2.165,0.02,2.155,0.02,0
0.500,2.255,0.02,2.290,0.02,2.275,0.02,0
0.525,,,2.400,0.02,2.390,0.02,0
0.550,2.510,0.02,2.530,0.02,2.515,0.02,0
0.575,,,2.660,0.02,2.620,0.02,0
0.600,2.810,0.02,2.785,0.02,2.750,0.02,0
0.625,,,,,2.860,0.02,0
0.650,3.080,0.02,3.025,0.02,,,0
0.700,3.27,0.03,3.230,0.02,,,0
0.800,3.57,0.03,,,,,0
0.900,3.76,0.04,,,,,0
1.000,3.84,0.05,,,,,0
''' ),
    'dutton1972_table3.csv' : ( *DUTTON, '''\
# D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys. 50 (1972)
# 2915, Table 3 (p. 2919): phonon frequencies nu (THz) of platinum at 473 K
# with their errors (mean ratio to 90 K 0.980(3), text).
branch,zeta,nu_THz,nu_err_THz,unsure
(00z)T,0.30,1.49,0.04,0
(00z)T,0.60,2.87,0.04,0
(00z)T,1.00,3.73,0.08,0
(00z)L,0.30,2.74,0.05,0
(00z)L,0.60,4.63,0.06,0
(00z)L,1.00,5.65,0.07,0
(0zz)T1,0.30,1.42,0.05,0
(0zz)T1,0.60,2.77,0.05,0
(0zz)T1,1.00,3.71,0.06,0
(0zz)L,0.20,2.80,0.05,0
(0zz)L,0.50,4.88,0.06,0
(0zz)L,0.75,4.19,0.07,0
(0z1)Lambda,0.30,3.44,0.07,0
(0z1)Lambda,0.50,3.18,0.07,0
(0z1)Pi,0.20,5.44,0.04,0
(0z1)Pi,0.50,4.56,0.05,0
(0z1)Pi,0.75,3.95,0.06,0
''' ),
    'dutton1972_table4.csv' : ( *DUTTON, '''\
# D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys. 50 (1972)
# 2915, Table 4 (p. 2920): atomic force constants (dyn/cm) of four Born-von
# Karman models fitted to the phonons at 90 K, with 4, 6 and 8 neighbour
# shells, and with 8 shells fitted with the measured T1 branch replaced by a
# smooth curve (anomaly removed). err: errors as printed (in brackets).
# Constraints printed under the table: 9(5YY) - (5XX) - 8(5ZZ) = 0 and
# 3(5XX) - 3(5YY) - 8(5XY) = 0, and two for the seventh shell.
AFC,n4,err4,n6,err6,n8,err8,n8_anomaly_removed,err8ar,unsure
1XX,25681,168,25834,177,26358,365,26168,350,0
1ZZ,-7703,251,-6918,262,-7040,544,-6773,495,0
1XY,30830,303,29787,341,30317,532,29616,491,0
2XX,5604,329,3935,374,4926,494,5537,433,0
2YY,-1337,194,-916,204,-537,222,-686,191,0
3XX,2685,121,1732,158,1886,402,1628,382,0
3YY,85,93,237,110,24,236,246,230,0
3YZ,1498,118,819,193,1321,239,639,202,0
3XZ,1410,69,1335,74,953,132,1015,121,0
4XX,-1935,91,-2490,105,-2643,116,-2638,104,0
4ZZ,337,163,-467,200,-240,238,65,208,0
4XY,-3285,121,-2331,248,-2347,540,-2011,514,0
5XX,,,641,75,-107,341,142,325,0
5YY,,,21,25,-102,148,-137,140,0
5ZZ,,,-56,29,-101,199,-172,190,0
5XY,,,233,29,-2,171,105,165,0
6XX,,,468,94,222,129,2,114,0
6YZ,,,-263,129,-701,205,39,180,0
7XX,,,,,276,174,54,171,0
7YY,,,,,-56,200,110,196,0
7ZZ,,,,,93,65,75,53,0
7YZ,,,,,68,21,-6,22,0
7XZ,,,,,101,31,-10,32,0
7XY,,,,,203,56,-19,59,0
8XX,,,,,520,151,221,146,0
8YY,,,,,66,120,100,118,0
''' ),
}

def tables( p ):
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Pt_sg225.ncmat' )
    fetch.cod_cif( p, 9008480, note = 'Wyckoff 1963 (AMCSD 0011157), used' )
    fetch.cod_cif( p, 9012957, note = 'Owen and Yates 1933, 18C, in kX' )
    fetch.mp_cif( p, 126, note = 'DFT' )
    fetch.mp_phonon_dos( p, 126, note = ( 'DFT (VASP, pheasy), at its '
                                          'relaxed cell' ) )
    fetch.exfor( p, exfor )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
