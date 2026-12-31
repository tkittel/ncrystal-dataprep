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
# and the heat capacities and entropies measured by Gurevich et al. (2016)
# from the ThermoML archive of NIST TRC.

from ncdataprep import fetch

def thermoml( p, doi, fn, note ):
    # The ThermoML file (JSON version) of a publication in the ThermoML
    # archive of NIST TRC, which holds the measured values of articles of
    # several journals (in cooperation with Elsevier).
    page = f'https://trc.nist.gov/ThermoML/{doi}.html'
    url = f'https://trc.nist.gov/ThermoML/{doi}.json'
    p.add( fn, origin = 'ThermoML archive of NIST TRC', url = url,
           terms = 'publication-values', doi = doi,
           licence_stated_at = 'https://www.nist.gov/open/license',
           note = ( f'{note} Listed at {page}, which gives the licence'
                    ' https://www.nist.gov/open/license: works of NIST'
                    ' employees are not subject to copyright in the US, and'
                    ' elsewhere NIST grants the right to publish and'
                    ' distribute them, with acknowledgement of NIST as the'
                    ' source.' ) ).write_bytes( fetch.download( url ) )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZnS_sg216_Sphalerite.ncmat' )
    fetch.cod_cif( p, 9000107, note = ( 'Skinner 1961, synthetic ZnS, '
                                        'a=5.4093 at 25C, used' ) )
    fetch.cod_cif( p, 1100043, note = ( 'Jumpertz 1955, a=5.4145(90), cited '
                                        'by the old file' ) )
    fetch.cod_cif( p, 1538617, note = 'Juza et al. 1956' )
    fetch.mp_cif( p, 10695, note = 'DFT' )
    fetch.phonondb( p, 10695, 'e55ae1b3-b556-49b8-a1bd-83a061435410' )
    fetch.mp_phonon_dos( p, 10695, note = 'total phonon DOS' )
    thermoml( p, '10.1016/j.tca.2016.08.006', 'gurevich2016_thermoml.json',
              'Gurevich et al., Thermochim. Acta 641 (2016) 14, sphalerite'
              ' (99.99% ZnS), vacuum adiabatic calorimetry: data set 1 the'
              ' measured Cp (75 points, 13.23 to 312.85 K), 2 to 4 the'
              ' smoothed Cp, entropy and enthalpy (1 to 320 K), per mol of'
              ' ZnS, with expanded uncertainties (95%) evaluated by NIST'
              ' TRC.' )
    p.write()

if __name__ == '__main__':
    main()
