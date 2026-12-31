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
# structures compared (with measured displacements), the phonons of
# phonondb (the Materials Project has none for mp-3050), and the heat
# capacity of Sagi and Hayun 2016 (298 to 1600 K, ThermoML). Also the
# provenance of the heat capacities digitised once from the figures of
# Nikitov et al. 2024 (see the headers of the files). NIST-JANAF has no
# table of Y3Al5O12, and EXFOR no measurements of it (see README.md).

from ncdataprep import fetch

def digitised( p ):
    # Points digitised once from figures (see the headers of the files).
    for fn, fig in ( ( 'nikitov2024_fig3.csv', 'the lower panel of Fig. 3' ),
                     ( 'nikitov2024_fig4.csv', 'Fig. 4' ) ):
        f = p.add( fn, origin = ( 'S. A. Nikitov, A. V. Taranov, E. N.'
                                  ' Khazanov, E. V. Charnaya, M. V.'
                                  ' Likholetova and E. V. Shevchenko,'
                                  ' Acoust. Phys. 70 (2024) 259' ),
                   url = 'https://doi.org/10.1134/S1063771024601559',
                   doi = '10.1134/S1063771024601559',
                   terms = 'publication-values',
                   licence_stated_at = ( 'https://link.springer.com/article/'
                                         '10.1134/S1063771024601559' ),
                   retrieved = '2026-12-31', note = (
                       f'points digitised from {fig} (raster image of the'
                       ' open access PDF, CC BY 4.0) by a script, not by'
                       ' eye, see the header of the file' ) )
        assert f.exists(), f

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Y3Al5O12_sg230_YAG.ncmat' )
    fetch.cod_cif( p, 2003066, note = 'Nakatsuka et al. 1999, used' )
    fetch.cod_cif( p, 4312142, note = ( 'Dobrzycki et al. 2004, pure YAG '
                                        '(block y100), a=11.990' ) )
    fetch.cod_cif( p, 4312143, note = ( 'Dobrzycki et al. 2004, pure YAG '
                                        '(block y100), a=12.0003' ) )
    fetch.cod_cif( p, 1529037, note = 'Yoder and Keith 1950, cell only' )
    fetch.mp_cif( p, 3050, note = 'DFT' )
    fetch.phonondb( p, 3050, 'f100a92e-74a1-4050-95b9-974bef0ac861',
                    note = 'uij used' )
    fetch.thermoml( p, '10.1016/j.jct.2015.09.035', 'sagi2016_thermoml.json',
                    'Sagi and Hayun, J. Chem. Thermodyn. 93 (2016) 123:'
                    ' Cp of spark plasma sintered Y3Al5O12 (99.995%, as'
                    ' stated by the supplier) by DSC, 298 to 1600 K,'
                    ' smoothed values of a fit, data sets 1 and 2 of the two'
                    ' samples listed (purification "high temperature'
                    ' treatment" and "treated with oxygen"), with expanded'
                    ' uncertainties evaluated by NIST TRC.' )
    digitised( p )
    p.write()

if __name__ == '__main__':
    main()
