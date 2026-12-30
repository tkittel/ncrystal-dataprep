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
# structures compared (Kawada et al. 1986 at 20C used), the phonons of
# phonondb and the force constants of the Materials Project (VDOS curves),
# and the NIST-JANAF table of Li3N. EXFOR has no thermal cross sections of
# Li3N (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Li3N_sg191_LithiumNitride.ncmat' )
    fetch.cod_cif( p, 1544904, note = ( 'Kawada et al. 1986, 20C, neutron, '
                                        'structure used' ) )
    fetch.cod_cif( p, 1544905, note = ( 'Kawada et al. 1986, 400C, '
                                        'compared' ) )
    fetch.cod_cif( p, 4002499, note = ( 'Gregory et al. 2002, neutron, '
                                        'compared' ) )
    fetch.cod_cif( p, 4311893, note = ( 'Cabana et al. 2004, listed by the '
                                        'old file, compared' ) )
    fetch.mp_cif( p, 2251, note = 'DFT' )
    fetch.phonondb( p, 2251, '68608b7d-8a12-4b8f-9d83-93de275e7c2e',
                    note = 'compared' )
    fetch.mp_force_constants( p, 2251, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell' ) )
    fetch.mp_born( p, 2251 )
    fetch.janaf( p, 'Li-034', note = 'Li3N' )
    p.write()

if __name__ == '__main__':
    main()
