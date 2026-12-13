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
# structures compared (Hill 1985 used), the phonons of phonondb (uij) and
# of the Materials Project, and the NIST-JANAF table of yellow PbO.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'PbO-beta_sg57_Massicot.ncmat' )
    fetch.cod_cif( p, 9007710, note = ( 'Hill 1985, neutron powder, '
                                        'structure used' ) )
    fetch.cod_cif( p, 2311040, note = 'Kay 1961, cited by the old file' )
    fetch.cod_cif( p, 2310433, note = 'Leciejewicz 1961, compared only' )
    fetch.mp_cif( p, 20878, note = 'DFT' )
    fetch.phonondb( p, 20878, 'b6ebd37d-2db1-4e84-bd23-a7ac956f39ad',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 20878, note = 'total phonon DOS' )
    fetch.janaf( p, 'O-006', note = 'yellow PbO (massicot)' )
    p.write()

if __name__ == '__main__':
    main()
