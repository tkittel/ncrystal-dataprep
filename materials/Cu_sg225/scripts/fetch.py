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



# Fetches the input files: the data file as it was, CIF files of the structures
# compared, the phonons of the Materials Project (for comparison only), the
# heat capacity from the NIST-JANAF tables, the heat capacities measured by
# adiabatic calorimetry (Stevens and Boerio-Goates 2004, Bissengaliyeva et al.
# 2011) and relaxation calorimetry (Dai et al. 2016) from the ThermoML archive
# of NIST TRC, and the total cross sections from EXFOR shown on the validation
# page. phonondb has no elemental metals. The note materialsproject.md was
# written by a search across materials and is kept with its entry.

from ncdataprep import fetch

exfor = [ '30362002', '11795002', '31579004', '20965004', '22505002',
          '22505003', '41323004', '30776010', '13733008', '13733006',
          '13733007', '11791002' ]

def thermoml( p ):
    fetch.thermoml( p, '10.1016/j.jct.2004.06.008', 'stevens2004_thermoml.json',
                    'Stevens and Boerio-Goates, J. Chem. Thermodyn. 36 (2004)'
                    ' 857, copper (99.999%), adiabatic calorimetry on ITS-90:'
                    ' the measured Cp (113 points, 6.56 to 397.62 K), with'
                    ' expanded uncertainties (95%) evaluated by NIST TRC.' )
    fetch.thermoml( p, '10.1021/je100658y', 'bissengaliyeva2011_thermoml.json',
                    'Bissengaliyeva et al., J. Chem. Eng. Data 56 (2011) 195,'
                    ' copper (99.995%) as a calibration substance, vacuum'
                    ' adiabatic calorimetry: data set 1 the measured Cp (293'
                    ' points, 4.34 to 323.56 K), 2 to 4 the smoothed Cp,'
                    ' enthalpy and entropy (5 to 320 K), with expanded'
                    ' uncertainties (95%) evaluated by NIST TRC. Data sets 5'
                    ' on are of benzoic acid and heptane.' )
    fetch.thermoml( p, '10.1016/j.jct.2015.08.031', 'dai2016_thermoml.json',
                    'Dai et al., J. Chem. Thermodyn. 92 (2016) 60, copper'
                    ' (99.9999%), relaxation calorimetry (method RELAXCAL in'
                    ' the file): data set 6 the measured Cp (80 points, 1.93 to'
                    ' 398.65 K), with expanded uncertainties (95%) evaluated'
                    ' by NIST TRC. The other data sets are of other'
                    ' substances.' )

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Cu_sg225.ncmat' )
    fetch.cod_cif( p, 9008468, note = 'Wyckoff 1963 (AMCSD 0011145), used' )
    fetch.cod_cif( p, 5000216, note = ( 'Swanson and Tatge 1953, NBS Circular '
                                        '539 (printed as volume 359)' ) )
    fetch.cod_cif( p, 9013014, note = 'Suh et al. 1988, 293K' )
    fetch.mp_cif( p, 30, note = 'DFT' )
    fetch.mp_phonon_dos( p, 30, note = ( 'DFT (VASP, pheasy), at its '
                                         'relaxed cell' ) )
    fetch.janaf( p, 'Cu-001', note = 'Cp of crystalline Cu' )
    fetch.exfor( p, exfor )
    thermoml( p )
    p.write()

if __name__ == '__main__':
    main()
