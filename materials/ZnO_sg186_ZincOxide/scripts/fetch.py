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
# structures compared, the phonons of phonondb and of the Materials Project,
# and the heat capacities and entropies measured by Ma et al. (2013) from the
# ThermoML archive of NIST TRC.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZnO_sg186_ZincOxide.ncmat' )
    fetch.cod_cif( p, 9004178, note = ( 'Kihara and Donnay 1985, model 2-c '
                                        'at 293K, used' ) )
    fetch.cod_cif( p, 9004179, note = ( 'Kihara and Donnay 1985, model 2-c '
                                        'at 473K, cited by the old file' ) )
    fetch.cod_cif( p, 2300112, note = ( 'Sowa and Ahsbahs 2006, lowest '
                                        'pressure of a series, 293K' ) )
    fetch.cod_cif( p, 2300450, note = 'Schreyer et al. 2014, powder, 298K' )
    fetch.mp_cif( p, 2133, note = 'DFT' )
    fetch.phonondb( p, 2133, 'b6e707f8-ae4c-4315-a365-12c1de2a7a9e' )
    fetch.mp_phonon_dos( p, 2133, note = 'total phonon DOS' )
    fetch.thermoml( p, '10.1016/j.jct.2013.01.004', 'ma2013_thermoml.json',
                    'Ma et al., J. Chem. Thermodyn. 60 (2013) 191, bulk'
                    ' ZnO (commercial, 99.99% stated by the supplier, oven'
                    ' dried), relaxation calorimetry (PPMS): data set 1 the'
                    ' measured Cp (59 points, 1.906 to 302.585 K), 2 to 4'
                    ' the smoothed Cp, enthalpy and entropy (1 to 300 K),'
                    ' per mol of ZnO, with expanded uncertainties (95%)'
                    ' evaluated by NIST TRC. Data sets 5 and 6 (the solid'
                    ' solution with 17.6% CoO) are not used.' )
    p.write()

if __name__ == '__main__':
    main()
