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
# structure (COD), of the cell at 78K and of the Materials Project entry, the
# heat capacity from the NIST-JANAF tables, and the total cross sections
# shown on the validation page (EXFOR), and a table of a publication
# (transcribed). The note materialsproject.md was written by a search across
# materials and is kept with its entry.

from ncdataprep import fetch

TABLES = {
    'millington1971_table1.csv' : (
        'A. J. Millington and G. L. Squires, J. Phys. F 1 (1971) 244',
        '10.1088/0305-4608/1/3/306', '''\
# A. J. Millington and G. L. Squires, J. Phys. F 1 (1971) 244, Table 1
# (p. 248): Born-von Karman force constants of sodium for five neighbours
# (dyn/cm, printed "dynes cm^-2"), fitted to about 600 phonons measured by
# cold neutron time of flight on two single crystals at 296 K, with and
# without the constraint of the elastic constants (of Daniels 1960), and
# fitted to the phonons of Woods et al. 1962 at 90 K. Cell 4.29 Aa at 20 C
# (Table 2, p. 252). Neighbour n at a/2 times (1,1,1), (2,0,0), (2,2,0),
# (3,1,1), (2,2,2). As printed, with two misprints marked: the second
# element of neighbour 2 is printed xy, which vanishes by symmetry for
# (2,0,0), so it is yy, and neighbour 4 yy at 296 K with constraints is
# printed 58 without sign: with -58 the model gives elastic constants close
# to those of the other two columns, with +58 it does not (see README.md).
neighbour,element,T296K_constrained,T296K_unconstrained,T90K,misprint
1,xx,1110,1073,1178,0
1,xy,1230,1206,1320,0
2,xx,392,395,472,0
2,xy,187,160,104,1
3,xx,-76,-80,-38,0
3,zz,110,81,0.4,0
3,xy,-67,-44,-65,0
4,xx,42,47,52,0
4,yy,58,-33,-7,1
4,yz,-38,-29,3,0
4,xz,8,23,14,0
5,xx,17,22,17,0
5,xy,2,23,33,0
''' ) }

def tables( p ):
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Na_sg229.ncmat' )
    fetch.cod_cif( p, 9008545, note = ( 'Wyckoff 1963 (AMCSD 0011223), '
                                        'structure of the file' ) )
    fetch.cod_cif( p, 9011002, note = 'Barrett 1956, 78K' )
    fetch.mp_cif( p, 127, note = 'DFT' )
    fetch.janaf( p, 'Na-002', note = 'Cp of crystalline Na' )
    fetch.exfor( p, [ '11443002', '21281003' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
