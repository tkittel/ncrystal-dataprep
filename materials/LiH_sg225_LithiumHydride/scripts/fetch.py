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
# structures compared, the phonons of phonondb and of the Materials Project,
# the heat capacity from the NIST-JANAF tables, and tables of publications
# (transcribed as printed, in CSV files). The tables of Vidal and
# Vidal-Valat 1986 in input/ were transcribed earlier, outside this script
# (their provenance entry is kept).

from ncdataprep import fetch

ANDERSON = ( '10.1016/0022-3697(70)90195-2',
             'J. L. Anderson, J. Nasise, K. Philipson and F. E. Pretzel, J.'
             ' Phys. Chem. Solids 31 (1970) 613' )
CALDER = ( '10.1016/0022-3697(62)90522-X',
           'R. S. Calder, W. Cochran, D. Griffiths and R. D. Lowde, J. Phys.'
           ' Chem. Solids 23 (1962) 621' )

TABLES = {
    'anderson1970_table1.csv' : ( *ANDERSON, '''\
# Anderson et al., J. Phys. Chem. Solids 31 (1970) 613, Table 1 (p. 615):
# reduced mass mu, mu^-1/2 and lattice parameter a0 (Aa, unit from Fig. 1,
# the table prints none) of isotopic LiH at -190, 25, 140 and 240 C. X-ray
# powder diffraction (Cr Ka, back reflections) at -190 and 25 C (+-1 C),
# higher temperatures from flotation densities of single crystals. No
# uncertainties of the cells, no row for natural Li. "-": not measured.
# Columns: composition, mu, mu^-1/2, a0 at the four temperatures, unsure
# (0: read without doubt).
composition,mu,mu^-1/2,a0 -190C (A),a0 25C (A),a0 140C (A),a0 240C (A),unsure
6LiH,0.8632,1.0763,4.0666,4.0851,4.1013,4.1218,0
7LiH,0.8814,1.0652,4.0657,4.0829,4.1005,4.1224,0
6LiD,1.5095,0.8139,4.0499,4.0708,4.0888,4.1110,0
7LiD,1.5649,0.7993,4.0477,4.0693,4.0893,4.1119,0
7LiT,2.1094,0.6886,4.0403,4.0633,-,-,0
''' ),
    'anderson1970_table3.csv' : ( *ANDERSON, '''\
# Anderson et al., J. Phys. Chem. Solids 31 (1970) 613, Table 3 (p. 616):
# mean linear expansion coefficients (1e-6/K) with errors over -190 to 25,
# 25 to 140 and 140 to 240 C. "-": not measured.
composition,alpha -190..25C,sd,alpha 25..140C,sd,alpha 140..240C,sd,unsure
6LiH,21.0,0.3,34.4,0.8,50.0,1.0,0
7LiH,19.8,0.4,37.4,0.4,53.3,0.6,0
6LiD,24.0,1.0,38.4,1.8,54.3,1.0,0
7LiD,24.8,0.4,42.9,1.0,55.0,1.4,0
7LiT,26.4,0.5,-,-,-,-,0
''' ),
    'calder1962_table1.csv' : ( *CALDER, '''\
# Calder et al., J. Phys. Chem. Solids 23 (1962) 621, Table 1 (p. 623):
# Debye-Waller coefficient B (Aa^2, B = 8 pi^2 <u^2>/3 with <u^2> in three
# dimensions) and apparent rms amplitude u0 (Aa) of Li and H in LiH
# (natural Li, 7.46% 6Li), at room temperature (no value stated). Neutron
# Bragg intensities of a single crystal (ordered), elastic incoherent
# scattering of a powder (disordered) and both combined, X-rays: the
# weighted data of Table 3 of the publication (several form factors of
# Li). Columns: atom, quantity, method, value, error, footnote, unsure.
atom,quantity,method,value,sd,footnote,unsure
Li,B (A^2),neutrons,1.22,0.10,,0
Li,B (A^2),X-rays,1.01,0.02,section,0
Li,u0 (A),neutrons,0.215,0.01,,0
Li,u0 (A),X-rays,0.196,0.002,section,0
H,B (A^2),neutrons ordered,1.83,0.06,*,0
H,B (A^2),neutrons disordered,1.79,0.04,dagger,0
H,B (A^2),neutrons combined,1.80,0.03,,0
H,u0 (A),neutrons,0.261,0.002,,0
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
    fetch.upstream_ncmat( p, 'LiH_sg225_LithiumHydride.ncmat' )
    fetch.cod_cif( p, 2102764, note = ( 'Wu et al. 2007, LiD (minor phase), '
                                        'cited by the old file' ) )
    fetch.cod_cif( p, 1010895, note = 'Zintl and Harder 1935, LiH' )
    fetch.cod_cif( p, 9008668, note = 'Wyckoff 1963, LiH, a=4.0271' )
    fetch.mp_cif( p, 23703, note = 'DFT' )
    fetch.phonondb( p, 23703, 'adb9283f-09c8-4d2a-b40c-1a0a5b5229f1' )
    fetch.mp_phonon_dos( p, 23703, note = 'total phonon DOS' )
    fetch.janaf( p, 'H-014', note = 'Cp and S of crystalline LiH, per mol '
                 'of LiH' )
    tables( p )
    v = 'vidal1986_tables1-2-4.csv'
    p.entries[v] = p.old[v]
    p.write()

if __name__ == '__main__':
    main()
