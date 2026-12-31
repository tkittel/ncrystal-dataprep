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
