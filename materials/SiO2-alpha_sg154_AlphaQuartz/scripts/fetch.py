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
# structures compared (Antao et al. 2008 used), the phonons of phonondb (of
# the other hand, P3_121) and the force constants of the Materials Project
# (VDOS curves and uij), and the NIST-JANAF table of quartz.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'SiO2-alpha_sg154_AlphaQuartz.ncmat' )
    fetch.cod_cif( p, 9013321, note = ( 'Antao et al. 2008, X-ray powder, '
                                        'structure used' ) )
    fetch.cod_cif( p, 9005017, note = ( 'Kihara 1990, X-ray single crystal, '
                                        '298K, compared' ) )
    fetch.cod_cif( p, 2300370, note = ( 'Lignie et al. 2012, X-ray single '
                                        'crystal, 298K, compared' ) )
    fetch.cod_cif( p, 9000775, note = 'Levien et al. 1980, compared' )
    fetch.cod_cif( p, 5000035, note = 'Will et al. 1988, compared' )
    fetch.cod_cif( p, 2100188, note = 'Caspi et al. 2005, compared' )
    fetch.mp_cif( p, 6930, note = 'DFT' )
    fetch.mp_force_constants( p, 6930, note = ( 'DFT (VASP, pheasy), at '
                                                'its relaxed cell' ) )
    fetch.phonondb( p, 7000, 'ee371b43-32fd-4451-a705-f02fe8f2fb2d',
                    note = 'P3_121 (other hand), compared' )
    fetch.janaf( p, 'O-037', note = 'quartz' )
    p.write()

if __name__ == '__main__':
    main()
