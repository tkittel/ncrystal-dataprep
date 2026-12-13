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
# structures compared (with the TmxY2-xO3 series of the cited study, for its
# lattice parameters), the phonons of phonondb and the phonon DOS of the
# Materials Project, and measured total cross sections of Tm from a Tm2O3
# sample (EXFOR, oxygen subtracted). NIST-JANAF has no table of Tm2O3, and
# EXFOR no total cross sections of Tm2O3 itself (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Tm2O3_sg206_ThuliumOxide.ncmat' )
    fetch.cod_cif( p, 1520870, note = 'Blanusa et al. 2000, Tm2O3, used' )
    for codid, x in ( ( 1520859, '0.1' ), ( 1520861, '0.4' ),
                      ( 1520863, '0.6' ), ( 1520865, '1' ),
                      ( 1520866, '1.4' ), ( 1520869, '1.8' ) ):
        fetch.cod_cif( p, codid, note = f'Blanusa et al. 2000, TmxY2-xO3, '
                       f'x={x}' )
    fetch.mp_cif( p, 1767, note = 'DFT' )
    fetch.phonondb( p, 1767, '28c01bc3-718c-42a2-ab7a-5a2e7cac943b' )
    fetch.mp_phonon_dos( p, 1767, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    fetch.exfor( p, [ '30224013' ], note = ( 'Zimmerman et al. 1967, Tm2O3 '
                                            'powder, O subtracted' ) )
    p.write()

if __name__ == '__main__':
    main()
