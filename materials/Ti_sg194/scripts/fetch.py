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


# Fetches the input files: the data file as it was, the CIF files of the
# structures compared, the force constants of the Materials Project, the
# heat capacity of NIST-JANAF and the total cross sections of EXFOR shown
# in the README, and writes the values of a table of a publication (the
# heat capacity from 1 to 300K of Corruccini and Gniewek 1960).
# input/materialsproject.md (search across materials) is kept.

from ncdataprep import fetch

STASSIS = ( (
    'C. Stassis, D. Arch, B. N. Harmon and N. Wakabayashi,'
    ' Phys. Rev. B 19 (1979) 181' ), '10.1103/PhysRevB.19.181' )

TABLES = {
    'corruccini1960_titanium.csv' : (
        'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)',
        '10.6028/NBS.MONO.21', '''\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 13), columns Titanium: smoothed specific heat Cp (J/(g K))
# and enthalpy H-H0 (J/g) from 1 to 300K, from Aven, Craig, Waite and
# Wallace 1956, Kothen and Johnston 1953 and Wolcott 1955. Stated accuracy
# at best about 1% up to 20K and 0.2% above 40K. Table 3 (printed p. 6)
# gives Cp = gamma T + alpha T^3 below 10K, with gamma = 3.4 mJ/(K^2
# g-atom) and the Debye temperature at 0K 420K.
T (K),Cp (J/(g K)),H-H0 (J/g)
1,.000071,.000035
2,.000146,.000143
3,.000226,.000329
4,.000317,.000599
6,.00054,.00145
8,.00084,.00281
10,.00126,.00489
15,.0033,.0156
20,.0070,.040
25,.0134,.090
30,.0245,.182
40,.0571,.581
50,.0992,1.358
60,.1467,2.592
70,.189,4.27
80,.230,6.37
90,.267,8.86
100,.300,11.69
120,.352,18.24
140,.391,25.69
160,.422,33.84
180,.446,42.54
200,.465,51.66
220,.480,61.11
240,.493,70.84
260,.504,80.82
280,.514,91.01
300,.522,101.39
''' ),
    'stassis1979_table1.csv' : ( *STASSIS, '''\
# Stassis, Arch, Harmon and Wakabayashi, Phys. Rev. B 19 (1979) 181, Table I
# (p. 183): measured phonon frequencies (THz) of hcp Ti with their errors
# at 295, 773 and 1054 K (inelastic neutron scattering, triple axis) on
# single crystals of 3 to 4 cm3, along [00xi], [xi00] and [xixi0] (xi the
# reduced wave vector), branches as printed (perp and par: polarised
# perpendicular and parallel to the basal plane). Blank: printed "..." or
# no value. As printed: LA [xi00] at xi=0.3 is 5.58 at 1054 K and 5.50 at
# 773 K, against the trend of all other points.
branch,xi,nu_295K_THz,sd_295K,nu_773K_THz,sd_773K,nu_1054K_THz,sd_1054K
TA [00xi],0.1,0.74,0.03,0.66,0.02,0.57,0.02
TA [00xi],0.2,1.38,0.03,1.26,0.03,1.16,0.02
TA [00xi],0.3,2.03,0.03,1.83,0.03,1.68,0.02
TA [00xi],0.4,2.56,0.03,2.36,0.02,2.19,0.04
TA [00xi],0.5,3.05,0.03,2.81,0.08,2.63,0.04
TO [00xi],0.0,4.1,0.15,3.77,0.12,3.53,0.12
TO [00xi],0.1,4.07,0.15,3.6,0.05,3.5,0.06
TO [00xi],0.2,3.95,0.10,3.54,0.05,3.45,0.08
TO [00xi],0.3,3.79,0.05,3.40,0.05,3.31,0.04
TO [00xi],0.4,3.43,0.05,3.13,0.06,3.0,0.06
LA [00xi],0.1,1.45,0.05,1.34,0.03,1.33,0.04
LA [00xi],0.2,2.74,0.06,2.61,0.03,2.55,0.04
LA [00xi],0.3,3.91,0.05,3.77,0.08,3.69,0.06
LA [00xi],0.4,4.97,0.06,4.79,0.04,4.67,0.06
LA [00xi],0.5,5.73,0.05,5.59,0.04,5.50,0.06
LO [00xi],0,5.54,0.15,6.14,0.15,6.33,0.2
LO [00xi],0.1,5.67,0.15,6.13,0.12,6.44,0.12
LO [00xi],0.2,5.75,0.20,6.24,0.10,6.46,0.1
LO [00xi],0.3,6.06,0.20,6.31,0.10,6.40,0.2
LO [00xi],0.4,6.28,0.12,6.11,0.1,6.06,0.06
LO [00xi],0.5,5.73,0.05,5.59,0.04,5.50,0.06
TA_perp [xi00],0.1,1.29,0.03,1.14,0.03,1.03,0.03
TA_perp [xi00],0.2,2.46,0.05,2.17,0.03,2.01,0.03
TA_perp [xi00],0.3,3.32,0.10,3.03,0.02,2.9,0.03
TA_perp [xi00],0.4,3.78,0.10,3.64,0.06,3.5,0.04
TA_perp [xi00],0.5,3.82,0.1,3.73,0.08,3.65,0.08
LA [xi00],0.05,1.16,0.03,1.05,0.03,1.02,0.02
LA [xi00],0.1,2.45,0.1,2.25,0.06,2.09,0.04
LA [xi00],0.2,4.45,0.1,4.19,0.04,4.0,0.04
LA [xi00],0.3,5.8,0.10,5.50,0.08,5.58,0.08
LA [xi00],0.4,6.58,0.2,,,,
LA [xi00],0.5,7.1,0.06,6.72,0.12,,
TA_par [xi00],0.1,1.13,0.03,0.9,0.04,0.77,0.02
TA_par [xi00],0.2,2.12,0.02,1.78,0.04,1.63,0.03
TA_par [xi00],0.3,2.83,0.04,2.55,0.03,2.35,0.03
TA_par [xi00],0.4,3.15,0.03,3.07,0.06,3.00,0.03
TA_par [xi00],0.5,3.4,0.04,3.2,0.08,3.1,0.05
TO_perp [xi00],0.1,5.5,0.2,6.17,0.15,6.3,0.12
TO_perp [xi00],0.2,5.62,0.15,6.10,0.10,6.20,0.15
TO_perp [xi00],0.3,5.86,0.15,6.05,0.15,6.25,0.12
TO_perp [xi00],0.4,6.12,0.12,6.07,0.12,6.02,0.15
TO_perp [xi00],0.5,6.06,0.15,5.96,0.15,5.94,0.12
TO_par [xi00],0.1,4.64,0.08,4.21,0.06,4.03,0.06
TO_par [xi00],0.2,5.45,0.04,5.03,0.06,4.83,0.05
TO_par [xi00],0.3,6.24,0.06,6.04,0.12,,
TO_par [xi00],0.4,6.62,0.08,6.4,0.2,6.42,0.04
TO_par [xi00],0.5,6.95,0.12,6.82,0.12,6.73,0.1
LO [xi00],0.1,4.7,0.06,,,,
LO [xi00],0.15,,,5.07,0.06,4.7,0.05
LO [xi00],0.2,6.26,0.04,5.7,0.06,5.4,0.04
LO [xi00],0.25,,,6.2,0.06,5.92,0.1
LO [xi00],0.4,7.59,0.04,7.1,0.03,6.8,0.1
LO [xi00],0.5,7.69,0.04,,,,
TA_perp [xixi0],0.05,1.07,0.04,0.95,0.04,0.88,0.04
TA_perp [xixi0],0.1,2.1,0.03,1.88,0.02,1.74,0.02
TA_perp [xixi0],0.2,3.7,0.04,3.45,0.03,3.32,0.04
TA_perp [xixi0],0.3,4.82,0.06,4.8,0.15,4.64,0.06
TA_perp [xixi0],0.4,5.93,0.04,,,,
LA [xixi0],0.1,3.7,0.08,3.32,0.09,3.04,0.05
LA [xixi0],0.2,4.96,0.08,4.69,0.04,4.28,0.04
LA [xixi0],0.33,6.23,0.03,,,,
LA [xixi0],0.4,6.65,0.03,6.18,0.2,6.04,0.05
TA_par [xixi0],0.05,1.09,0.04,0.86,0.03,0.78,0.03
TA_par [xixi0],0.1,2.26,0.05,2.05,0.1,1.88,0.03
TA_par [xixi0],0.2,4.75,0.04,4.65,0.03,4.02,0.04
TA_par [xixi0],0.33,6.0,0.02,5.58,0.04,,
TA_par [xixi0],0.4,5.09,0.02,4.7,0.02,,
TO_perp [xixi0],0.1,5.88,0.04,5.5,0.02,5.22,0.04
TO_perp [xixi0],0.2,5.9,0.02,5.35,0.02,5.14,0.1
TO_perp [xixi0],0.3,5.44,0.02,5.02,0.02,4.76,0.12
TO_perp [xixi0],0.4,4.5,0.04,4.34,0.1,4.23,0.1
TO_par [xixi0],0.1,5.41,0.04,4.95,0.06,4.83,0.04
TO_par [xixi0],0.15,6.03,0.06,5.87,0.25,5.3,0.03
TO_par [xixi0],0.2,6.6,0.04,6.2,0.08,,
TO_par [xixi0],0.25,6.9,0.03,,,,
TO_par [xixi0],0.3,7.1,0.2,,,,
TO_par [xixi0],0.33,7.01,0.04,6.87,0.06,6.84,0.1
LO [xixi0],0.1,5.73,0.1,5.3,0.04,4.78,0.06
LO [xixi0],0.2,7.3,0.1,,,,
LO [xixi0],0.3,6.59,0.1,6.42,0.1,,
LO [xixi0],0.4,6.6,0.1,,,,
''' ),
    'stassis1979_table2.csv' : ( *STASSIS, '''\
# Stassis, Arch, Harmon and Wakabayashi, Phys. Rev. B 19 (1979) 181, Table
# II (p. 185): force constants of the modified axially symmetric model of
# DeWames et al. fitted to the dispersion measured at 295 K, unit printed
# "10^3 dyn cm" (10^3 dyn/cm = N/m), notation as for Zr in Stassis et al.,
# Phys. Rev. B 18 (1978) 2632. Row C_BZ(6,1-2) as printed: in the place of
# C_BZ(5,1-2), as which Table 3 Ti of Landolt-Boernstein III/13a (p. 153)
# lists the same value.
constant,value_as_printed_1e3_dyn_cm
"K(1,1-2)",41.38
"C_BX(1,1-2)",-3.03
"C_BZ(1,1-2)",-17.21
"K(2,1-1)",22.28
"C_BX(2,1-1)",0.171
"C_BZ(2,1-1)",3.78
"K(3,1-2)",-8.33
"C_BX(3,1-2)",1.10
"C_BZ(3,1-2)",0.22
"K(4,1-1)+C_BZ(4,1-1)",12.20
"C_BX(4,1-1)",0.68
"K(5,1-2)",2.26
"C_BX(5,1-2)",0.17
"C_BZ(6,1-2)",0.02
"K(6,1-1)",0.65
"C_BX(6,1-1)",1.51
"C_BZ(6,1-1)",0.23
''' ) }

def tables( p ):
    # Numbers of publications, transcribed as printed (see the headers).
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Ti_sg194.ncmat' )
    fetch.cod_cif( p, 9008517, note = ( 'Wyckoff 1963 (AMCSD 0011195), '
                                        'structure of the file' ) )
    fetch.cod_cif( p, 9016190, note = 'compared' )
    fetch.cod_cif( p, 9017383, note = 'compared' )
    fetch.mp_cif( p, 46, note = 'DFT' )
    fetch.mp_force_constants( p, 46, note = ( 'DFT (VASP, pheasy), at its '
                                              'relaxed cell' ) )
    fetch.janaf( p, 'Ti-002', note = 'Cp and S of crystalline alpha-Ti' )
    fetch.exfor( p, [ '11635004', '22241011', '11634002', '31581003',
                      '12747002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
