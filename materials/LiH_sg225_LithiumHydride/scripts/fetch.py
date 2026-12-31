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

VERBLE = ( '10.2172/4506438',
           'J. L. Verble, Lattice dynamics of lithium hydride, Los Alamos'
           ' Scientific Laboratory report LA-3750 (1967)' )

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
    'verble1967_table1.csv' : ( *VERBLE, '''\
# Verble, LA-3750 (1967), Table 1 (p. 41): phonon frequencies (1e13 rad/s)
# of 7LiD at 300 K along Delta, q = (2 pi/a0) (zeta, 0, 0), branches by their
# irreducible representations as printed (Delta5 transverse, Delta1
# longitudinal).
# 7LiD single crystal (a cylinder 3 1/4 in long and 1 in across), triple
# axis spectrometer at constant Q, a0 = 4.0693 Aa (p. 40), no error per
# point (3 to 5%, abstract). Empty: not measured (blank in print).
zeta,Delta5(TA),Delta1(LA),Delta5(TO),Delta1(LO),unsure
0,,,8.60,,0
0.1,,,8.62,,0
0.2,,,8.79,,0
0.3,2.95,,9.15,,0
0.4,3.75,5.03,9.48,,0
0.5,4.38,5.82,9.87,,0
0.6,4.84,6.52,10.20,,0
0.7,5.09,6.99,10.57,,0
0.8,5.25,7.29,10.92,,0
0.9,5.31,,11.05,,0
1.0,,7.50,11.04,,0
''' ),
    'verble1967_table2.csv' : ( *VERBLE, '''\
# Verble, LA-3750 (1967), Table 2 (p. 42): phonon frequencies (1e13 rad/s)
# of 7LiD at 300 K along Sigma, q = (2 pi/a0) (0, zeta, zeta), branches by
# their irreducible representations as printed (Sigma1 polarised along
# [011], Sigma3 along [100] and Sigma4 along [01-1], as the shell model of
# Table 4 shows). The columns Sigma4(TA1) and Sigma4(TO1) are empty in
# print.
# 7LiD single crystal (a cylinder 3 1/4 in long and 1 in across), triple
# axis spectrometer at constant Q, a0 = 4.0693 Aa (p. 40), no error per
# point (3 to 5%, abstract). Empty: not measured (blank in print).
zeta,Sigma4(TA1),Sigma3(TA2),Sigma1(LA),Sigma4(TO1),Sigma3(TO2),Sigma1(LO),unsure
0,,,,,8.60,,0
0.1,,,,,8.80,,0
0.2,,,,,9.20,,0
0.3,,4.10,5.76,,9.60,,0
0.4,,5.08,7.06,,10.20,,0
0.5,,5.90,7.59,,10.60,,0
0.6,,6.60,,,,,0
0.7,,,,,,12.10,0
0.8,,,6.80,,,11.40,0
0.9,,,5.90,,,11.20,0
1.0,,7.50,,,,11.04,0
''' ),
    'verble1967_table3.csv' : ( *VERBLE, '''\
# Verble, LA-3750 (1967), Table 3 (p. 43): phonon frequencies (1e13 rad/s)
# of 7LiD at 300 K along Lambda, q = (2 pi/a0) (zeta, zeta, zeta), branches
# by their irreducible representations as printed (Lambda3 transverse,
# Lambda1 longitudinal). Lambda3(TO) is 8.65 at 0.05 and 8.60 at 0.10 as
# printed.
# 7LiD single crystal (a cylinder 3 1/4 in long and 1 in across), triple
# axis spectrometer at constant Q, a0 = 4.0693 Aa (p. 40), no error per
# point (3 to 5%, abstract). Empty: not measured (blank in print).
zeta,Lambda3(TA),Lambda1(LA),Lambda3(TO),Lambda1(LO),unsure
0,,,8.60,,0
0.05,,,8.65,,0
0.10,,,8.60,,0
0.15,,,8.85,,0
0.20,,5.40,9.20,,0
0.25,3.39,6.58,9.40,,0
0.30,3.80,7.50,9.60,,0
0.35,4.40,9.10,9.79,,0
0.40,4.80,10.00,10.00,,0
0.45,5.00,10.50,10.29,,0
0.50,5.20,10.60,10.49,,0
''' ),
    'verble1967_table4.csv' : ( *VERBLE, '''\
# Verble, LA-3750 (1967), Table 4 (p. 55): parameters of the point ion
# models I and II and the shell models III and IV fitted to the frequencies
# of Tables 1 to 3, to C11 and C44 and to the high frequency dielectric
# constant of Table 5. Short range forces (units e^2/2v, v the volume of the
# primitive cell) A, B between nearest neighbours, A1, B1 (printed A', B')
# between second neighbour positive ions and A2, B2 (printed A", B")
# between negative ions, ionic charge Z (e), electrical polarisabilities
# alpha+ and alpha- (printed in 1e-24 cm^3, but in units of v: only so do
# they give the dielectric constants of Table 5) and mechanical
# polarisabilities d+, d- (e). No error: held fixed in the fit. Fitting
# error in percent. Columns: model, value and error of each parameter,
# unsure (0: read without doubt).
Model,A,err_A,B,err_B,A1,err_A1,B1,err_B1,A2,err_A2,B2,err_B2,Z,err_Z,alpha+,err_alpha+,d+,err_d+,alpha-,err_alpha-,d-,err_d-,fitting_error_%,unsure
I,8.013,0.014,-1.362,0.007,0,,0,,-1.518,0.016,0.506,0.006,1.0,,0,,0,,0,,0,,21.3,0
II,2.286,0.032,0.126,0.010,0.881,0.017,-0.141,0.005,0.082,0.016,0.158,0.006,0.516,0.004,0,,0,,0,,0,,5.7,0
III,7.941,0.006,-1.165,,0,,0,,0,,0,,1.0,,0,,0,,0.1502,0.0006,0.6341,0.0016,8.8,0
IV,6.146,0.068,-0.748,0.017,0,,0,,-0.400,0.028,0.253,0.009,0.878,0.005,0,,0,,0.092,0.002,0.362,0.006,4.0,0
''' ),
    'verble1967_table5.csv' : ( *VERBLE, '''\
# Verble, LA-3750 (1967), Table 5 (p. 57): elastic constants (1e11
# dyn/cm^2) of 7LiD calculated from the models of Table 4 and measured (C11
# and C44, unpublished work of S. P. Marsh, p. 56), shell charges Y1, Y2
# (e), shell-core force constants k1, k2 (printed in e^2/2v, inf: rigid
# ions) and the high frequency dielectric constant eps_inf. Columns as
# printed, unsure (0: read without doubt).
row,C11,C12,C44,Y1,Y2,k1,k2,eps_inf,unsure
Model I,6.36,-1.47,4.02,0,0,inf,inf,1,0
Model II,6.41,1.25,4.42,0,0,inf,inf,1,0
Model III,9.52,4.68,4.68,0,-1.33,inf,6.15,6.09,0
Model IV,6.93,0.304,4.71,0,-1.19,inf,10.59,2.89,0
Experiment,6.26,,4.19,,,,,3.61,0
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
