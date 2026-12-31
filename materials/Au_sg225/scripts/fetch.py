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
# compared, the phonons of the Materials Project (for comparison only) and the
# total cross sections from EXFOR shown on the validation page, and writes
# the values transcribed from the tables of Lynn et al. 1973 (phonons and
# force constants). NIST-JANAF has no table of Au, and phonondb no elemental
# metals. The note materialsproject.md was written by a search across
# materials and is kept with its entry.

from ncdataprep import fetch

LYNN = ( '10.1103/PhysRevB.8.3493', (
    'J. W. Lynn, H. G. Smith and R. M. Nicklow, Phys. Rev. B 8 (1973) 3493' ) )

# Tables of publications, transcribed (all rows, digits as printed).
TABLES = {
    'lynn1973_table1.csv' : ( *LYNN, '''\
# J. W. Lynn, H. G. Smith and R. M. Nicklow, Phys. Rev. B 8 (1973) 3493,
# Table I (p. 3494): phonon frequencies of Au (THz) with their errors at room
# temperature (296K) along the symmetry directions, z = aq/2pi. Polarisation
# of T1 and T2 [zz0] along [z -z 0] and [0 0 z]. [10z] runs from X (z=0) to
# X (z=1) through W (z=0.5). Errors from the reproducibility of the
# measurements (no more than one standard deviation, p. 3494), no
# resolution corrections.
branch,zeta,nu,err
L[00z],0.052,0.50,0.07
L[00z],0.092,0.75,0.06
L[00z],0.116,1.00,0.05
L[00z],0.179,1.50,0.05
L[00z],0.206,1.65,0.04
L[00z],0.293,2.25,0.04
L[00z],0.30,2.32,0.04
L[00z],0.40,2.85,0.06
L[00z],0.47,3.30,0.08
L[00z],0.552,3.70,0.08
L[00z],0.60,3.88,0.06
L[00z],0.70,4.17,0.06
L[00z],0.80,4.40,0.06
L[00z],0.90,4.58,0.06
L[00z],1.00,4.61,0.05
T[00z],0.10,0.41,0.04
T[00z],0.15,0.58,0.03
T[00z],0.20,0.75,0.03
T[00z],0.25,0.91,0.03
T[00z],0.30,1.09,0.03
T[00z],0.40,1.46,0.03
T[00z],0.50,1.84,0.03
T[00z],0.60,2.16,0.03
T[00z],0.70,2.41,0.04
T[00z],0.80,2.61,0.05
T[00z],0.90,2.73,0.05
T[00z],1.00,2.75,0.04
L[zz0],0.058,0.75,0.08
L[zz0],0.074,1.00,0.07
L[zz0],0.109,1.25,0.08
L[zz0],0.12,1.50,0.10
L[zz0],0.17,2.00,0.08
L[zz0],0.201,2.40,0.06
L[zz0],0.28,3.00,0.05
L[zz0],0.35,3.50,0.05
L[zz0],0.45,3.85,0.10
L[zz0],0.50,3.96,0.06
L[zz0],0.60,3.84,0.05
L[zz0],0.66,3.70,0.05
L[zz0],0.70,3.55,0.06
L[zz0],0.75,3.34,0.05
L[zz0],0.80,3.15,0.05
L[zz0],0.90,2.83,0.05
L[zz0],1.00,2.75,0.04
T1[zz0],0.10,0.31,0.02
T1[zz0],0.15,0.48,0.02
T1[zz0],0.20,0.63,0.04
T1[zz0],0.25,0.83,0.03
T1[zz0],0.30,1.02,0.03
T1[zz0],0.35,1.23,0.03
T1[zz0],0.40,1.44,0.03
T1[zz0],0.45,1.64,0.05
T1[zz0],0.50,1.79,0.04
T1[zz0],0.55,1.96,0.05
T1[zz0],0.60,2.08,0.05
T1[zz0],0.65,2.18,0.05
T1[zz0],0.70,2.34,0.05
T1[zz0],0.75,2.43,0.05
T1[zz0],0.80,2.55,0.08
T1[zz0],0.90,2.70,0.06
T1[zz0],0.95,2.74,0.06
T1[zz0],1.00,2.75,0.04
T2[zz0],0.10,0.56,0.03
T2[zz0],0.20,1.10,0.03
T2[zz0],0.30,1.63,0.04
T2[zz0],0.40,2.15,0.05
T2[zz0],0.50,2.71,0.05
T2[zz0],0.60,3.25,0.05
T2[zz0],0.70,3.77,0.07
T2[zz0],0.80,4.26,0.07
T2[zz0],0.90,4.53,0.07
T2[zz0],1.00,4.61,0.05
L[zzz],0.035,0.60,0.08
L[zzz],0.06,1.00,0.08
L[zzz],0.12,1.80,0.09
L[zzz],0.176,2.40,0.10
L[zzz],0.23,3.00,0.15
L[zzz],0.26,3.40,0.15
L[zzz],0.30,3.75,0.06
L[zzz],0.35,4.14,0.06
L[zzz],0.40,4.45,0.05
L[zzz],0.45,4.64,0.05
L[zzz],0.50,4.70,0.04
T[zzz],0.10,0.51,0.03
T[zzz],0.15,0.76,0.03
T[zzz],0.20,1.00,0.02
T[zzz],0.25,1.23,0.02
T[zzz],0.30,1.44,0.02
T[zzz],0.35,1.63,0.03
T[zzz],0.40,1.74,0.03
T[zzz],0.45,1.85,0.04
T[zzz],0.50,1.86,0.04
pi[10z],0.00,4.61,0.05
pi[10z],0.10,4.57,0.05
pi[10z],0.20,4.46,0.05
pi[10z],0.30,4.23,0.05
pi[10z],0.40,3.92,0.05
pi[10z],0.50,3.63,0.05
pi[10z],0.60,3.30,0.05
pi[10z],0.70,3.06,0.06
pi[10z],0.80,2.90,0.07
pi[10z],0.90,2.80,0.07
pi[10z],1.00,2.75,0.04
Lambda[10z],0.00,2.75,0.04
Lambda[10z],0.10,2.74,0.05
Lambda[10z],0.20,2.73,0.05
Lambda[10z],0.30,2.70,0.04
Lambda[10z],0.40,2.63,0.03
Lambda[10z],0.50,2.63,0.03
Lambda[10z],0.60,2.64,0.03
Lambda[10z],0.70,2.69,0.04
Lambda[10z],0.80,2.73,0.05
Lambda[10z],0.90,2.74,0.05
Lambda[10z],1.00,2.75,0.04
''' ),
    'lynn1973_table2.csv' : ( *LYNN, '''\
# J. W. Lynn, H. G. Smith and R. M. Nicklow, Phys. Rev. B 8 (1973) 3493,
# Table II (p. 3496): zone boundary frequencies of Au (THz) measured, and
# those scaled from Cu and Ag.
point,nu_scaled,nu_Au
X,3.65,4.61
X,2.58,2.75
L,3.68,4.70
L,1.72,1.86
''' ),
    'lynn1973_table3.csv' : ( *LYNN, '''\
# J. W. Lynn, H. G. Smith and R. M. Nicklow, Phys. Rev. B 8 (1973) 3493,
# Table III (p. 3496): force constants (10^3 dyn/cm) of the fourth neighbour
# general model M1 and the fifth neighbour mixed axially symmetric model M2,
# with their least-squares errors, the matrix of neighbour n ((alpha1,
# beta3, beta2), (beta3, alpha2, beta1), (beta2, beta1, alpha3)), location
# in units of a/2. For neighbour 1 (1,1,0) the constants are printed as
# alpha1, alpha2 and beta3: alpha2 there is the zz element (alpha3 of the
# matrix, as xx = yy by symmetry). Restrictions of M2 as printed.
neighbour,location,constant,M1,M1_err,M2,M2_err,restriction
1,(1 1 0),alpha1,16.43,0.09,16.61,0.10,
1,(1 1 0),alpha2,-6.54,0.10,-6.65,0.15,
1,(1 1 0),beta3,19.93,0.14,19.93,0.16,
2,(2 0 0),alpha1,4.04,0.17,3.95,0.22,
2,(2 0 0),alpha2,-1.27,0.11,-1.13,0.12,
3,(2 1 1),alpha1,0.80,0.05,1.00,0.05,
3,(2 1 1),alpha2,0.39,0.05,0.28,0.04,
3,(2 1 1),beta1,0.16,0.06,0.24,,beta1=(alpha1-alpha2)/3
3,(2 1 1),beta2,0.54,0.04,0.48,,beta2=2 beta1
4,(2 2 0),alpha1,-0.75,0.05,-0.57,0.05,
4,(2 2 0),alpha3,-0.14,0.09,-0.21,0.07,
4,(2 2 0),beta3,-0.36,0.11,-0.36,,beta3=alpha1-alpha3
5,(3 1 0),alpha1,,,-0.17,0.06,
5,(3 1 0),alpha2,,,-0.02,0.03,
5,(3 1 0),alpha3,,,0.00,,alpha3=(9 alpha2-alpha1)/8
5,(3 1 0),beta3,,,-0.06,,beta3=3(alpha1-alpha2)/8
''' ),
}

exfor = [ '20823002', '11211004', '30166002', '21017014', '21178004',
          '30165002', '40109005', '11762005', '11198003', '20105007',
          '21323002', '30164002', '30232002', '12029005', '12241002' ]

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Au_sg225.ncmat' )
    fetch.cod_cif( p, 9008463, note = 'Wyckoff 1963 (AMCSD 0011140), used' )
    fetch.cod_cif( p, 9012430, note = 'Jette and Foote 1935, 25C, in kX' )
    fetch.cod_cif( p, 9013035, note = 'Suh et al. 1988, 293K' )
    fetch.mp_cif( p, 81, note = 'DFT' )
    fetch.mp_phonon_dos( p, 81, note = ( 'DFT (VASP, pheasy), at its '
                                         'relaxed cell' ) )
    fetch.exfor( p, exfor )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
