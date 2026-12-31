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
# heat capacity of NIST-JANAF, the total cross sections of EXFOR shown in
# the README, and a table of a publication (transcribed as printed, in a
# CSV file). input/materialsproject.md (search across materials) is kept.

from ncdataprep import fetch

TABLES = {
    'alcock1993_table3-7.csv' : ( '10.1063/1.555935', (
        'C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. '
        'Ref. Data 22 (1993) 1' ), '''\
# Alcock, Chase and Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1, Table 3-7
# (p. 31): adopted thermodynamic functions of Mg below 298.15K, from their
# Eqs. 3-1 to 3-4 (pp. 25-26): gamma 1.265(10) mJ/(K^2 mol) and Debye
# temperature 403(4)K of Rayne 1958 below 4K, a fit to Smith 1955 (mostly)
# and Craig et al. 1954 from 4 to 20K, and fits to Craig et al. 1954 from 20
# to 100 and 100 to 298.15K. A second Cp value printed in parentheses at
# 20, 100 and 298.15K (that of the equation of the next interval, where the
# fits join) is in its own column. H-H0 at 5K is printed 0.020 (the
# equations give 0.0208). Columns: T (K), Cp, Cp in parentheses (J/(K
# mol)), H-H0 (J/mol), S (J/(K mol)).
T,Cp,Cp_bracket,H_minus_H0,S
5,0.0107,,0.020,0.00764
10,0.0456,,0.1469,0.02379
15,0.1429,,0.5805,0.05766
20,0.3592,0.396,1.774,0.12485
25,0.697,,4.264,0.23473
30,1.414,,9.423,0.42083
35,2.346,,18.755,0.70671
40,3.404,,33.089,1.0880
45,4.536,,52.915,1.5537
50,5.710,,78.519,2.0921
60,8.092,,147.539,3.3439
70,10.398,,240.110,4.7663
80,12.502,,354.829,6.2950
90,14.291,,489.104,7.8745
100,15.653,15.671,639.223,9.4549
120,18.047,,977.932,12.536
140,19.717,,1356.455,15.4502
160,20.957,,1763.771,18.1678
180,21.907,,2192.808,20.6934
200,22.649,,2638.661,23.0415
220,23.241,,3097.777,25.2290
240,23.721,,3567.552,27.2724
260,24.124,,4046.110,29.1875
280,24.477,,4532.181,30.9884
298.15,24.775,24.828,4979.161,32.5351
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
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Mg_sg194.ncmat' )
    fetch.cod_cif( p, 9008506, note = ( 'Wyckoff 1963 (AMCSD 0011183), '
                                        'structure of the file' ) )
    fetch.cod_cif( p, 9012001, note = 'Straumanis 1949, compared' )
    fetch.mp_cif( p, 153, note = 'DFT' )
    fetch.mp_force_constants( p, 153, note = ( 'DFT (VASP, pheasy), at its '
                                              'relaxed cell' ) )
    fetch.janaf( p, 'Mg-002', note = 'Cp and S of crystalline Mg' )
    fetch.exfor( p, [ '11145004', '21660014', '11026008', '10500008',
                      '11782003', '20582002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
