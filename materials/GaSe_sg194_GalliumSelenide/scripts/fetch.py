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
# structures compared (and of the epsilon polytype), and the phonons of
# phonondb (its NIMS entry, and its files of 2018-04-17, from which the VDOS
# curves of NCrystal 4.4.6 were made, as kept by the WMD group). Also the
# bonds and force constants of the Born-von Karman model of Jandl et al.
# 1976, transcribed from the tables.

from ncdataprep import fetch

JANDL = ( 'S. Jandl, J. L. Brebner and B. M. Powell, Phys. Rev. B 13 (1976)'
          ' 686', '10.1103/PhysRevB.13.686' )
TABLES = {
    'jandl1976_table1.csv' : ( *JANDL, '''\
# S. Jandl, J. L. Brebner and B. M. Powell, Phys. Rev. B 13 (1976) 686,
# Table I (p. 688): bonds of the axially symmetric Born-von Karman model of
# GaSe (crystal mostly epsilon polytype, cell a 3.75, c 15.9 Aa of Fig. 1),
# with a typical pair of atoms (numbers of Fig. 1) and the bond length (Aa).
bond,pair,location,typical_pair,r_A
1,Ga-Ga,same layer,"(5,6)",2.388
2,Ga-Se,same layer,"(1,6)",2.473
3,Se-Se,two adjacent layers,"(1,3)",3.850
4,Ga-Ga,"same layer, different unit cells","(6,6)",3.750
5,Ga-Se,same layer,"(1,5)",4.186
''' ),
    'jandl1976_table2.csv' : ( *JANDL, '''\
# S. Jandl, J. L. Brebner and B. M. Powell, Phys. Rev. B 13 (1976) 686,
# Table II (p. 688): force constants A = d2V/dr2 and B = (1/r) dV/dr (N/m)
# of the bonds of Table I, fitted to the dispersion measured at 100 K. B5
# has no error: it follows from the equal slopes of the acoustic Delta3 and
# Sigma3 branches.
bond,A_N_per_m,A_sd,B_N_per_m,B_sd
1,131,7,43,5
2,66,2,19,1
3,2.5,0.3,0.3,0.1
4,14,1,-3.7,0.4
5,7,1,-5,
''' ),
}

def tables( p ):
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def phonondb_2018( p, name, note ):
    # The files of an entry of phonondb of 2018-04-17 (VASP inputs,
    # FORCE_SETS, BORN), as archived in https://github.com/WMD-group/phonondb.
    fn = f'materials-id-{name}.tar.lzma'
    url = ( 'https://raw.githubusercontent.com/WMD-group/phonondb/HEAD/'
            f'phonon_db_tarred/{fn}' )
    p.add( f'phonondb_2018_{fn}', origin = (
        'phonondb (A. Togo), version 2018-04-17, as archived by the WMD group'
        ' (Imperial College London)' ), url = url, terms = 'CC-BY-4.0',
           licence_stated_at = 'https://github.com/WMD-group/phonondb',
           note = note ).write_bytes( fetch.download( url ) )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'GaSe_sg194_GalliumSelenide.ncmat' )
    fetch.cod_cif( p, 1530863, note = ( 'Tatarinova et al. 1956, cited by '
                                        'the data file of NCrystal 4.4.6' ) )
    fetch.cod_cif( p, 9008968, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 2105478, note = ( 'epsilon polytype (Cenzual et al. '
                                        '1991), compared' ) )
    fetch.mp_cif( p, 1943, note = 'DFT' )
    fetch.phonondb( p, 1943, '34b3f880-e8f4-4236-9073-ad313db19812',
                    note = 'uij used, VDOS of the candidates' )
    phonondb_2018( p, '1943-gase-p6-3-mmc-194', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
