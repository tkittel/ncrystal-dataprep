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

# Fetches the input files: CIF files of the structures compared (Williams et
# al. 1988, joint neutron and X-ray powder refinement, used), the Materials
# Project entry, the EXFOR total cross section of YBa2Cu3O7, and lists the
# tables taken from publications (measured displacements, zone-centre modes,
# heat capacity).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.cod_cif( p, 1000030, note = ( 'Williams et al. 1988, joint neutron'
                                        ' and X-ray powder refinement at 297K,'
                                        ' YBa2Cu3O6.91, structure used' ) )
    fetch.cod_cif( p, 1008649, note = ( 'Sullivan et al. 1993, X-ray, '
                                        'untwinned single crystal '
                                        'YBa2Cu3O6.877, uij compared' ) )
    fetch.cod_cif( p, 1008353, note = ( 'Beech et al. 1987, neutron powder,'
                                        ' YBa2Cu3O7, compared' ) )
    fetch.mp_cif( p, 20674, note = 'DFT (GGA), compared' )
    fetch.exfor( p, [ '13731002' ], note = ( 'Mook 1990, total cross section'
                                             ' of YBa2Cu3O7 per Cu atom' ) )
    p.add( 'schweiss1994_table1.csv',
           origin = ( 'P. Schweiss et al., Phys. Rev. B 49 (1994) 1387' ),
           url = 'https://doi.org/10.1103/PhysRevB.49.1387',
           doi = '10.1103/PhysRevB.49.1387', terms = 'publication-values',
           note = 'Table I, the crystals (cell at room temperature)' )
    p.add( 'schweiss1994_table2.csv',
           origin = ( 'P. Schweiss et al., Phys. Rev. B 49 (1994) 1387' ),
           url = 'https://doi.org/10.1103/PhysRevB.49.1387',
           doi = '10.1103/PhysRevB.49.1387', terms = 'publication-values',
           note = ( 'Table II, positions, occupancies and uij (Aa^2) of'
                    ' twinned single crystals, neutron diffraction from 45'
                    ' to 296K' ) )
    p.add( 'bohnen2003_table1.csv',
           origin = 'K.-P. Bohnen et al., Europhys. Lett. 64 (2003) 104',
           url = 'https://doi.org/10.1209/epl/i2003-00143-x',
           doi = '10.1209/epl/i2003-00143-x', terms = 'publication-values',
           note = 'Table I, structure of the DFT (LDA) calculation' )
    p.add( 'bohnen2003_table2.csv',
           origin = 'K.-P. Bohnen et al., Europhys. Lett. 64 (2003) 104',
           url = 'https://doi.org/10.1209/epl/i2003-00143-x',
           doi = '10.1209/epl/i2003-00143-x', terms = 'publication-values',
           note = ( 'Table II, Raman modes (meV) of DFT and measured, with'
                    ' the dominant character of the eigenvectors' ) )
    p.add( 'bohnen2003_table3.csv',
           origin = 'K.-P. Bohnen et al., Europhys. Lett. 64 (2003) 104',
           url = 'https://doi.org/10.1209/epl/i2003-00143-x',
           doi = '10.1209/epl/i2003-00143-x', terms = 'publication-values',
           note = ( 'Table III, odd zone-centre modes (meV) of DFT and'
                    ' measured by neutron scattering and infrared'
                    ' spectroscopy, with the dominant character' ) )
    p.add( 'robie1994_table7.csv',
           origin = ( 'R. A. Robie and B. S. Hemingway, U.S. Geological'
                      ' Survey Open-File Report 94-223 (1994)' ),
           url = 'https://doi.org/10.3133/ofr94223',
           doi = '10.3133/ofr94223', terms = 'publication-values',
           note = ( 'Table 7, Cp (J/(K mol)) of a ceramic of nominal'
                    ' composition YBa2Cu3O6.9 from 8 to 331K, per mol of'
                    ' YBa2Cu3O6.9; asterisk: enthalpy increments across a'
                    ' transition' ) )
    p.write()

if __name__ == '__main__':
    main()
