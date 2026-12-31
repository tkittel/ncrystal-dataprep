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
# structures compared, the phonons of the Materials Project (DOS and force
# constants) and total cross sections from EXFOR, and writes the values of
# two tables of publications (heat capacity, and properties of a measured
# phonon spectrum). phonondb has no entry for Sn (see README.md), NIST-JANAF
# no table.

from ncdataprep import fetch

CORRUCCINI1960_TIN = """\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 13), columns Tin (white): smoothed specific heat Cp (J/(g K))
# and enthalpy H-H0 (J/g) of the normal state from 4 to 300K (the rows below
# 4K, about the superconducting transition at 3.72K, left out), from Corak
# and Satterthwaite 1956, Goodman 1957, Keesom and van den Ende 1932, Lange
# 1924 and Rodebush 1923. Stated accuracy at best about 1% up to 20K and
# 0.2% above 40K.
T (K),Cp (J/(g K)),H-H0 (J/g)
4,.000245,.000283
5,.00054,.00065
6,.00127,.00151
8,.0042,.0068
10,.0081,.0190
15,.0226,.093
20,.040,.251
25,.058,.498
30,.076,.834
40,.106,1.75
50,.130,2.93
60,.148,4.33
70,.162,5.88
80,.173,7.55
90,.182,9.33
100,.189,11.18
120,.198,15.05
140,.204,19.1
160,.208,23.2
180,.212,27.4
200,.214,31.7
220,.216,36.0
240,.218,40.3
260,.220,44.7
280,.221,49.1
300,.222,53.6
"""

HOUBEN2019_TABLE4 = """\
# K. Houben et al., Phys. Rev. B 100 (2019) 075408, Table IV, row beta-Sn
# foil: properties of the phonon density of states of 119Sn measured by
# nuclear inelastic scattering at 110K (resolution 1 meV): vibrational
# entropy S and heat capacity C per atom (kB), mean internal energy per atom
# Uint (meV), Lamb-Mossbauer factor fLM, mean squared displacement u2 (pm^2)
# and mean force constant B (N/m), with the errors of the publication.
T_K,S_kB,S_err,Uint_meV,Uint_err,fLM,fLM_err,u2_pm2,u2_err,B_N_per_m,B_err,C_kB,C_err
110,2.9,0.1,32,2,0.41,0.02,61,3,69,3,2.6,0.1
"""

def tables( p ):
    for fn, text, origin, doi in (
            ( 'corruccini1960_tin.csv', CORRUCCINI1960_TIN,
              'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)',
              '10.6028/NBS.MONO.21' ),
            ( 'houben2019_table4.csv', HOUBEN2019_TABLE4,
              'K. Houben et al., Phys. Rev. B 100 (2019) 075408',
              '10.1103/PhysRevB.100.075408' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               doi = doi, terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Sn_sg141.ncmat' )
    fetch.cod_cif( p, 9012005, note = 'Straumanis 1949, 25C, used' )
    fetch.cod_cif( p, 9008570, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, the cell of Straumanis 1949 '
                                        'in kX units' ) )
    fetch.cod_cif( p, 1534488, note = 'Lee and Raynor 1954' )
    fetch.cod_cif( p, 7040217, note = 'Allison et al. 2016, neutron, 298K' )
    fetch.cod_cif( p, 7222460, note = 'Oehl et al. 2015' )
    fetch.mp_cif( p, 84, note = 'DFT' )
    fetch.mp_phonon_dos( p, 84, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                         'cell' ) )
    fetch.mp_force_constants( p, 84, note = ( 'DFT (VASP, pheasy), at its '
                                              'relaxed cell' ) )
    fetch.exfor( p, [ '30592002', '11355003', '11355004', '11795003',
                      '41323007', '22451016' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
