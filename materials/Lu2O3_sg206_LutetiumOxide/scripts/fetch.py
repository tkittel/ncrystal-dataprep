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
# Materials Project. The cell used (Zeler et al. 2014) is not in COD (see
# README.md). Also measured total cross sections of Lu from Lu2O3 samples
# (EXFOR, oxygen subtracted). NIST-JANAF has no table of Lu2O3, and EXFOR no
# total cross sections of Lu2O3 itself (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Lu2O3_sg206_LutetiumOxide.ncmat' )
    fetch.cod_cif( p, 1548517, note = ( 'Pavlik et al. 2017, at 1123K, cited '
                                        'by the old file' ) )
    fetch.cod_cif( p, 1537844, note = 'Bommer 1939, no refined positions' )
    fetch.mp_cif( p, 1427, note = 'DFT, positions used' )
    fetch.phonondb( p, 1427, '11b3d71d-b553-461d-89de-b3c05486374d' )
    fetch.mp_phonon_dos( p, 1427, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    fetch.exfor( p, [ '21025004', '30224021' ],
                 note = ( 'Brunner and Widder 1967 and Zimmerman et al. '
                          '1967, Lu2O3 powders, O subtracted' ) )
    p.write()

if __name__ == '__main__':
    main()
