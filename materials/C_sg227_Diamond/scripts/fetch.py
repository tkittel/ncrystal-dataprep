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
# structures compared (the cited Wyckoff entry, precision cells near room
# temperature, the neutron refinement of Houben et al. 2023), the structure
# and phonons of the Materials Project, and total cross sections of carbon
# above 1 eV from EXFOR (see README.md), and writes the values of the heat
# capacity table of NBS Monograph 21. input/materialsproject.md is kept.

from ncdataprep import fetch

EXFOR = [ '11026005', '11361002', '11020003', '21144002' ]

MONO21 = ( '10.6028/NBS.MONO.21', (
    'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)' ) )

TABLES = {
    'corruccini1960_diamond.csv' : ( *MONO21, '''\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 16), columns Diamond: smoothed specific heat Cp (J/(g K)) and
# enthalpy H-H0 (printed as J/g) from 10 to 300K, from Burk and Friedberg
# 1958, Desnoyers and Morrison 1958 and DeSorbo 1953. Stated accuracy at
# best about 1% up to 20K and 0.2% above 40K. Table 3 (p. 6) gives the
# Debye temperature at 0K as 2200K (T^3 law up to 50K). The printed H-H0 is
# 2.87 times the integral of the printed Cp (12.011/4.184: values in
# cal/mol), so only Cp is used.
T (K),Cp (J/(g K)),H-H0 (J/g)
10,.000018,.00017
15,.000053,.00066
20,.000122,.00187
25,.000235,.00438
30,.000404,.00887
40,.000979,.0278
50,.00195,.0688
60,.00341,.144
70,.00592,.276
80,.00934,.489
90,.0140,.821
100,.0204,1.31
120,.0390,2.97
140,.0658,5.94
160,.102,10.7
180,.145,17.8
200,.195,27.5
220,.252,40.3
240,.314,56.6
260,.380,76.5
280,.447,100
300,.518,128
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
    # Written by a search across materials, kept as it is.
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'C_sg227_Diamond.ncmat' )
    fetch.cod_cif( p, 9008564, note = 'Wyckoff 1963 (AMCSD 0011242), cited' )
    fetch.cod_cif( p, 9012290, note = 'Straumanis and Aka 1951, 293.15K' )
    fetch.cod_cif( p, 9011997, note = 'Hom et al. 1975, 298.15K' )
    fetch.cod_cif( p, 2300702, note = ( 'Houben et al. 2023, neutron powder, '
                                        '293K, Uiso' ) )
    fetch.mp_cif( p, 66, note = 'DFT' )
    fetch.mp_phonon_dos( p, 66, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                         'cell' ) )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
