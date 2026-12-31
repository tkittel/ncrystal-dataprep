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
# the heat capacity from the NIST-JANAF tables, and the values transcribed
# from tables of publications. EXFOR has no measurements of SrF2 (see
# README.md).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

collocott = ( '10.1088/0022-3719/16/32/010', (
    'S. J. Collocott and J. G. Collins, J. Phys. C: Solid State Phys. 16'
    ' (1983) 6179' ) )

TABLES = {
    'forsyth1989_table1.csv' : ( '10.1107/S0108767388011353', (
        'J. B. Forsyth, C. C. Wilson and T. M. Sabine, Acta Cryst. A45 (1989)'
        ' 244' ), '''\
# J. B. Forsyth, C. C. Wilson and T. M. Sabine, Acta Cryst. A45 (1989) 244,
# https://doi.org/10.1107/S0108767388011353, Table 1 (p. 245): isotropic
# temperature factors B (Aa^2) of SrF2 from time of flight neutron
# diffraction on a single crystal (SXD, ISIS) at room temperature (taken as
# 293 K), 16 reflections hhl with |h|+|k|+|l| = 4n+-1 only, extinction
# corrected. Refinement N: harmonic, refinement A: with the anharmonic term
# of F (beta_F, in 1e-19 J/Aa^3). Only values with an esd were refined:
# B_Sr in N (kept at that value in A), B_F was fixed in both at 0.732 Aa^2,
# the value of a refinement of a full equatorial data set on SXD (Forsyth and
# Wilson 1988, a laboratory report in preparation, not held), as B_F was
# unstable with these reflections (p. 246). B = 8 pi^2 <u^2>, <u^2> the mean
# squared displacement along a direction. Esd in the last digits in
# brackets.
# Columns: refinement, B_Sr, B_F, beta_F, R (unweighted).
refinement,B_Sr,B_F,beta_F,R
N,0.539(30),0.732,,0.0441
A,0.539,0.732,-4.02(28),0.0219
''' ),
    'collocott1983_table1_srf2.csv' : ( *collocott, '''\
# Collocott and Collins, J. Phys. C: Solid State Phys. 16 (1983) 6179,
# Table 1 (p. 6181), SrF2 column: smoothed heat capacity Cp (J/(K mol), per
# mol of SrF2) at rounded temperatures T (K), from a seven-term orthogonal
# polynomial (Table 2) fitted to the measurements, which have an rms
# deviation of 0.53% from it. Measured from 1.7 to 40 K by adiabatic heat
# pulse calorimetry, overall inaccuracy less than 0.5% (p. 6180), on
# optical quality crystals (Harshaw Chemicals, 43.439 g). The measured
# points are only shown in figures.
T_K,Cp_J_per_K_mol
2,0.00084
3,0.00283
4,0.00672
5,0.0132
6,0.0228
7,0.0364
8,0.0550
9,0.079
10,0.109
12,0.195
14,0.321
16,0.499
18,0.736
20,1.04
25,2.07
30,3.49
35,5.19
40,7.64
''' ),
    'collocott1983_table2_srf2.csv' : ( *collocott, '''\
# Collocott and Collins, J. Phys. C: Solid State Phys. 16 (1983) 6179,
# Table 2 (p. 6181), SrF2 column: coefficients a_n of the interpolating
# polynomial Cp = sum over n = 1 to 7 of a_n (T/10)^(2n+1), Cp in J/(K mol)
# per mol of SrF2, T in K, for 0 to 40 K.
n,a_n
1,1.048e-1
2,5.558e-4
3,5.445e-3
4,-1.6384e-3
5,1.9946e-4
6,-1.1239e-5
7,2.4055e-7
''' ),
    'collocott1983_debye_srf2.csv' : ( *collocott, '''\
# Collocott and Collins, J. Phys. C: Solid State Phys. 16 (1983) 6179, text
# of p. 6180 (and abstract): limiting Debye temperatures at 0 K of SrF2 per
# mol of atoms, from the T^3 term of a four-term polynomial fitted to the
# measurements below theta/25 (calorimetric, with its uncertainty), and as
# calculated from the elastic stiffness measurements of Gerlich (1964a)
# (elastic, no uncertainty printed).
quantity,theta_K,err_K
calorimetric,381.7,1.0
elastic,379.1,
''' ),
    'cooper1971_table12_srf2.csv' : ( '10.1107/S0567739471001360',
                                      'M. J. Cooper and K. D. Rouse, Acta'
                                      ' Cryst. A27 (1971) 622', '''\
# M. J. Cooper and K. D. Rouse, Acta Cryst. A27 (1971) 622, Table 12 (p.
# 628), column SrF2: neutron scattering amplitude of Sr, the harmonic
# (alpha) and anharmonic (beta) potential coefficients and the
# Debye-Waller factors B of Sr (M) and F at room temperature (no value in
# K stated), with their standard deviations, from neutron diffraction on
# single crystals (a sphere and a cylinder of radius 1.5 mm) refined with
# anharmonic temperature factors (B = 8 pi^2 kB T / alpha). The sd of
# alpha_M is 0.011 here but 0.11 in Table 8 (p. 626).
quantity,value,sd,unit
b_M,0.688,0.013,1e-12 cm
alpha_M,5.63,0.011,1e-12 erg/Aa^2
alpha_F,3.77,0.06,1e-12 erg/Aa^2
-beta_F,3.95,0.46,1e-12 erg/Aa^3
B_M,0.567,0.011,Aa^2
B_F,0.846,0.013,Aa^2
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'SrF2_sg225_StrontiumFluoride.ncmat' )
    fetch.cod_cif( p, 9009043, note = 'Wyckoff 1963, used' )
    fetch.cod_cif( p, 9016413, note = ( 'Yakovenchuk et al. 2010, natural '
                                        'strontiofluorite' ) )
    fetch.mp_cif( p, 981, note = 'DFT' )
    fetch.phonondb( p, 981, '6b298c45-92b2-43ae-9ed0-b9cbb3dd23ae' )
    fetch.mp_phonon_dos( p, 981, note = ( 'DFT (VASP, pheasy), at its '
                                          'relaxed cell' ) )
    fetch.janaf( p, 'F-102', note = ( 'Cp of crystalline SrF2, per mol of '
                                      'SrF2' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
