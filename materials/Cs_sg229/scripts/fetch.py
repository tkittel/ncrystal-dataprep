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



# Fetches the input files: CIF files of the structures compared, the SG15
# pseudopotential and the all-electron PBE equation of state of bcc Cs (for
# the own calculation), the heat capacity of the NIST-JANAF tables and the
# total cross sections of EXFOR, the structure and phonons (force
# constants) of the Materials Project entry mp-1 (needs
# MATERIALSPROJECT_USER_API_KEY), and tables of publications (transcribed
# as printed, in CSV files). phonondb has no entry for Cs (see README.md).

import hashlib
import io
import json
import zipfile

from ncdataprep import fetch

def acwf( p ):
    # All-electron PBE equation of state of bcc Cs (average of WIEN2k and
    # FLEUR, Bosoni et al., Nat. Rev. Phys. 6 (2024) 45), to check the
    # pseudopotential. Only the Cs entries are kept from the 20 MB archive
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
    out = { k : { s : v for s, v in d[k].items() if s.startswith( 'Cs-' ) }
            for k in ( 'BM_fit_data', 'num_atoms_in_sim_cell' ) }
    p.add( 'acwf_ae_pbe_cs.json', origin = (
        'ACWF verification data (Bosoni et al., Nat. Rev. Phys. 6 (2024) 45,'
        ' https://doi.org/10.1038/s42254-023-00655-3), file ' + name +
        ' of the archive (sha256 ' + sha + '), Cs entries only (volume per'
        ' atom in Aa^3, bulk modulus in eV/Aa^3)' ),
           url = url, doi = '10.24435/materialscloud:s4-3h',
           terms = 'CC-BY-4.0' ).write_text(
               json.dumps( out, indent = 1, sort_keys = True ) + '\n' )

MIZUKI = ( '10.1103/PhysRevB.34.5890',
           'J. Mizuki and C. Stassis, Phys. Rev. B 34 (1986) 5890' )
NUCKER = ( '10.1103/PhysRevB.31.5479',
           'N. Nuecker and U. Buchenau, Phys. Rev. B 31 (1985) 5479' )

TABLES = {
    'mizuki1986_table1.csv' : ( *MIZUKI, '''\
# Mizuki and Stassis, Phys. Rev. B 34 (1986) 5890, Table I (p. 5891):
# phonon frequencies of bcc Cs measured on single crystals at 280K (triple
# axis spectrometers). xi along [xi00], [xixi0] and [xixixi] (beyond 0.5
# towards H along [xixixi]), in units of 2pi/a (not stated). Columns:
# branch, xi, frequency and error (THz).
branch,xi,nu_THz,err_THz
L[x00],0.2,0.29,0.03
L[x00],0.3,0.49,0.04
L[x00],0.4,0.65,0.04
L[x00],0.5,0.73,0.04
L[x00],0.6,0.88,0.04
L[x00],0.8,0.93,0.04
T[x00],0.1,0.16,0.01
T[x00],0.15,0.18,0.01
T[x00],0.2,0.26,0.03
T[x00],0.3,0.34,0.02
T[x00],0.4,0.46,0.02
T[x00],0.5,0.58,0.03
T[x00],0.55,0.62,0.03
T[x00],0.6,0.65,0.05
T[x00],0.7,0.75,0.03
T[x00],0.8,0.82,0.05
T[x00],0.85,0.85,0.05
T[x00],1.0,0.895,0.05
T1[xx0],0.1,0.097,0.01
T1[xx0],0.15,0.121,0.01
T1[xx0],0.2,0.155,0.01
T1[xx0],0.25,0.174,0.01
T1[xx0],0.3,0.208,0.01
T1[xx0],0.35,0.206,0.02
T1[xx0],0.4,0.225,0.02
T1[xx0],0.45,0.230,0.02
T1[xx0],0.5,0.220,0.03
L[xx0],0.1,0.31,0.01
L[xx0],0.15,0.40,0.01
L[xx0],0.2,0.53,0.06
L[xx0],0.25,0.70,0.04
L[xx0],0.3,0.82,0.02
L[xx0],0.35,0.91,0.03
L[xx0],0.4,1.00,0.03
L[xx0],0.5,1.07,0.04
T2[xx0],0.1,0.21,0.01
T2[xx0],0.15,0.28,0.01
T2[xx0],0.2,0.34,0.02
T2[xx0],0.25,0.39,0.02
T2[xx0],0.3,0.46,0.02
T2[xx0],0.4,0.56,0.02
T2[xx0],0.5,0.58,0.03
T[xxx],0.1,0.16,0.01
T[xxx],0.15,0.22,0.01
T[xxx],0.2,0.28,0.02
T[xxx],0.3,0.41,0.03
T[xxx],0.4,0.54,0.06
T[xxx],0.5,0.70,0.06
T[xxx],0.55,0.76,0.07
T[xxx],0.60,0.80,0.08
T[xxx],0.7,0.90,0.06
T[xxx],0.8,0.89,0.06
T[xxx],0.9,0.91,0.04
L[xxx],0.1,0.32,0.02
L[xxx],0.15,0.53,0.03
L[xxx],0.2,0.65,0.03
L[xxx],0.3,0.90,0.04
L[xxx],0.35,0.91,0.05
L[xxx],0.4,0.83,0.04
L[xxx],0.45,0.79,0.02
L[xxx],0.5,0.70,0.06
L[xxx],0.55,0.54,0.04
L[xxx],0.6,0.33,0.04
L[xxx],0.667,0.30,0.03
L[xxx],0.75,0.39,0.02
L[xxx],0.8,0.54,0.02
L[xxx],0.9,0.79,0.02
''' ),
    'mizuki1986_table2.csv' : ( *MIZUKI, '''\
# Mizuki and Stassis, Phys. Rev. B 34 (1986) 5890, Table II (p. 5892):
# atomic force constants (dyn/cm, with errors) of the seventh-neighbour
# Born-von Karman fit to Table I, and the elastic constants C11, C44 and C12
# (1e10 dyn/cm^2 = GPa, with errors). Neighbour vectors and sign convention
# are not stated. The 0K Debye temperature of the fit is 42.2K (text, p.
# 5892).
constant,value,err
1XX,462.9,17.2
1XY,601.3,17.8
2XX,486.8,42.4
2YY,-109.3,25.0
3XX,20.6,13.8
3ZZ,11.4,22.2
3XY,-75.0,24.6
4XX,-41.5,24.8
4YY,-3.7,14.5
4YZ,-17.0,10.3
4XZ,-3.0,8.8
5XX,-43.1,11.2
5XY,-16.2,16.8
6XX,-25.7,47.1
6YY,25.8,23.7
7XX,5.7,7.0
7ZZ,12.7,8.1
7YZ,-3.0,7.0
7XY,4.3,7.1
C11,1.60,0.05
C44,1.44,0.05
C12,0.99,0.05
''' ),
    'nucker1985_table1.csv' : ( *NUCKER, '''\
# Nuecker and Buchenau, Phys. Rev. B 31 (1985) 5479, Table I (p. 5480):
# elastic constants of Cs (GPa), from the intensities of time-of-flight
# spectra of polycrystals near Bragg reflections ("This study"), and the
# ultrasonic values of Kollarits and Trivisonno (J. Phys. Chem. Solids 29
# (1968) 2133). cprime = (c11-c12)/2, cn = (c11+c12+2c44)/2. Only the
# values printed (the table has blanks).
constant,source,T_K,value,err
c44,This study,50,1.0,0.3
c44,This study,100,1.0,0.3
c44,This study,290,1.2,0.3
c44,Kollarits et al.,4,1.60,0.06
c44,Kollarits et al.,78,1.48,0.06
cprime,This study,50,0.19,0.05
cprime,This study,100,0.17,0.03
cprime,This study,290,0.10,0.03
cprime,Kollarits et al.,78,0.20,0.03
cn,Kollarits et al.,4,3.98,0.16
cn,Kollarits et al.,78,3.74,0.15
''' ),
    'nucker1985_table2.csv' : ( *NUCKER, '''\
# Nuecker and Buchenau, Phys. Rev. B 31 (1985) 5479, Table II (p. 5480):
# Born-von Karman constants of Cs (dyn/cm, no errors) fitted to
# time-of-flight spectra of polycrystals at 50, 100 and 290K, with the
# elastic constants of Table I. Neighbour vectors and sign convention are
# not stated. As printed: the row 2XY can only be 2YY (XY vanishes for a
# (200) neighbour), and 3XY at 50K is printed positive (see README.md).
constant,T50K,T100K,T290K
1XX,506.4,533.2,556.1
1XY,599.6,610.6,557.8
2XX,347.5,350.7,334.4
2XY,-15.3,-23.2,-84.8
3XX,-27.1,-34.6,-57.5
3ZZ,5.4,3.4,-11.8
3XY,32.5,-38.0,-45.8
''' ),
    'nucker1985_table3.csv' : ( *NUCKER, '''\
# Nuecker and Buchenau, Phys. Rev. B 31 (1985) 5479, Table III (p. 5481):
# phonon frequencies (THz) at H (H15), N (N4', N3', N1'), on Lambda at
# eta=0.35 (Lambda1), at P (P4) and on F (F1, printed "at. 7"), of their
# Born-von Karman models at 50, 100 and 290K ("This result", with the
# error row, about 5% per footnote a) and of the calculations they cite
# (reference numbers of the publication, temperature where given). Blank:
# not given.
model,ref,T_K,H15,N4p,N3p,N1p,Lambda1,P4,F1
This result,,50,0.96,0.22,0.63,1.07,0.97,0.78,0.49
This result,,100,0.99,0.23,0.64,1.08,0.96,0.79,0.44
This result,,290,1.01,0.22,0.57,1.04,0.91,0.77,0.42
Error,,,0.05,0.01,0.03,0.05,0.05,0.04,0.02
H,5,0,1.02,0.24,0.66,1.19,1.05,0.90,0.44
QH,6,290,0.95,0.21,0.62,1.07,0.97,0.82,0.41
SCH+C,6,290,0.91,0.25,0.57,1.07,0.95,0.81,0.40
OMP,7,,1.05,0.22,0.74,1.09,0.99,,0.49
MOMP,7,,1.05,0.22,0.74,1.05,0.96,,0.48
HPAM,8,,0.94,0.27,0.66,1.05,0.95,0.79,0.46
AFM,9,,0.94,0.22,0.66,1.05,0.94,0.77,
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.cod_cif( p, 9011011, note = 'Barrett 1956, 78K, used' )
    fetch.cod_cif( p, 9011010, note = 'Barrett 1956, 5K' )
    fetch.cod_cif( p, 9008533, note = 'Wyckoff 1963, 78K (from Barrett)' )
    fetch.cod_cif( p, 9008532, note = 'Wyckoff 1963, 5K (from Barrett)' )
    fetch.mp_cif( p, 1, note = 'bcc Cs, PBE' )
    fetch.mp_force_constants( p, 1, note = 'pheasy, 3x3x3 supercell of 27'
                              ' atoms, a=6.011Aa' )
    fetch.sg15( p, 'Cs' )
    acwf( p )
    fetch.janaf( p, 'Cs-002', note = 'Cp of crystalline Cs' )
    fetch.exfor( p, [ '12004002', '12087002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
