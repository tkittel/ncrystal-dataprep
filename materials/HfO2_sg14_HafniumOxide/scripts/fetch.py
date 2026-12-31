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
# structures compared (Ruh and Corfield 1970 for the cell), the phonons of
# phonondb (positions and uij) and of the Materials Project, and measured
# total cross sections of Hf metal (for the absorption), and the heat
# capacities and entropies measured by Zhou et al. (2011) from the ThermoML
# archive of NIST TRC. NIST-JANAF has no table of HfO2.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'HfO2_sg14_HafniumOxide.ncmat' )
    fetch.cod_cif( p, 9013470, note = ( 'Ruh and Corfield 1970, single '
                                        'crystal, cell used' ) )
    fetch.cod_cif( p, 1528988, note = ( 'cited by the old file, positions '
                                        'used' ) )
    fetch.cod_cif( p, 4001331, note = ( 'Henderson et al. 2007, compared '
                                        'only' ) )
    fetch.mp_cif( p, 352, note = 'DFT' )
    fetch.phonondb( p, 352, 'cf4daeab-4022-461b-927b-d8a2b08666d9',
                    note = 'positions and uij used' )
    fetch.mp_phonon_dos( p, 352, note = 'total phonon DOS' )
    fetch.exfor( p, [ '11635007', '12083004' ], note = (
        'Joki et al. 1961 and Moore 1961, natural Hf metal' ) )
    fetch.thermoml( p, '10.1016/j.jct.2011.02.002', 'zhou2011_thermoml.json',
                    'Zhou et al., J. Chem. Thermodyn. 43 (2011) 970,'
                    ' monoclinic HfO2 (99.95%, purity stated by the'
                    ' supplier), relaxation calorimetry (PPMS): data set 1'
                    ' the measured Cp (59 points, 1.92 to 302.51 K), 2 to 4'
                    ' the smoothed Cp, enthalpy and entropy (2 to 298.15 K),'
                    ' per mol of HfO2, with expanded uncertainties (95%)'
                    ' evaluated by NIST TRC.' )
    p.write()

if __name__ == '__main__':
    main()
