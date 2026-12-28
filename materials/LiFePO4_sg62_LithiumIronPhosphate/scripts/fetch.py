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

# Fetches the input files: CIF files of the structures compared (Janssen et
# al. 2013, neutron, used), the Materials Project entry, and lists the
# tables taken from publications (measured displacements, TO modes and
# heat capacities).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.cod_cif( p, 4001849, note = ( 'Janssen et al. 2013, neutron single'
                                        ' crystal at 293K, structure and uij'
                                        ' used' ) )
    fetch.cod_cif( p, 4001847, note = ( 'Janssen et al. 2013, X-ray single '
                                        'crystal at 293K, compared' ) )
    fetch.cod_cif( p, 4001845, note = ( 'Janssen et al. 2013, X-ray single '
                                        'crystal at 293K, compared' ) )
    fetch.cod_cif( p, 2018541, note = ( 'Dal Bo and Hatert 2012, X-ray, '
                                        'oxidised Li0.97Fe0.94PO4, uij '
                                        'compared' ) )
    fetch.cod_cif( p, 2100916, note = ( 'Streltsov et al. 1993, X-ray, '
                                        'compared' ) )
    fetch.mp_cif( p, 19017, note = 'DFT (GGA+U), compared' )
    p.add( 'toftpetersen2015_table1.csv',
           origin = 'R. Toft-Petersen et al., Phys. Rev. B 92 (2015) 024404',
           url = 'https://doi.org/10.1103/PhysRevB.92.024404',
           doi = '10.1103/PhysRevB.92.024404', terms = 'publication-values',
           note = ( 'Table I, uij at 300K (neutron single crystal), in'
                    ' 0.01 Aa^2' ) )
    p.add( 'stanislavchuk2017_table1.csv',
           origin = ( 'T. N. Stanislavchuk et al., J. Appl. Phys. 122 (2017)'
                      ' 045107' ),
           url = 'https://doi.org/10.1063/1.4995282',
           doi = '10.1063/1.4995282', terms = 'publication-values',
           note = ( 'Table I, TO modes at 300K measured by ellipsometry,'
                    ' and of hybrid DFT' ) )
    p.add( 'loos2015_table8.csv',
           origin = 'S. Loos et al., J. Chem. Thermodyn. 85 (2015) 77-85',
           url = 'https://doi.org/10.1016/j.jct.2015.01.007',
           doi = '10.1016/j.jct.2015.01.007', terms = 'publication-values',
           note = ( 'Table 8, Cp of LiFePO4 from 2 to 773K (per mol of'
                    ' LiFePO4)' ) )
    p.write()

if __name__ == '__main__':
    main()
