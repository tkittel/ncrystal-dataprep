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
# structures compared, the phonons of phonondb and the phonon DOS of the
# Materials Project, and measured total cross sections of Ho from Ho2O3
# samples (EXFOR, oxygen subtracted). NIST-JANAF has no table of Ho2O3, and
# EXFOR no total cross sections of Ho2O3 itself (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Ho2O3_sg206_HolmiumOxide.ncmat' )
    fetch.cod_cif( p, 2101512, note = 'Maslen et al. 1996, 293K, used' )
    fetch.cod_cif( p, 2106880, note = 'Bartos et al. 1993' )
    fetch.cod_cif( p, 1541744, note = 'Fert 1962' )
    fetch.mp_cif( p, 812, note = 'DFT' )
    fetch.phonondb( p, 812, 'df12e7a7-fa60-4966-bf06-1ea723de215f' )
    fetch.mp_phonon_dos( p, 812, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                          'cell' ) )
    fetch.exfor( p, [ '30224006', '12123002' ],
                 note = ( 'Zimmerman et al. 1967 and Schermer 1964, Ho2O3 '
                          'powders, O subtracted' ) )
    p.write()

if __name__ == '__main__':
    main()
