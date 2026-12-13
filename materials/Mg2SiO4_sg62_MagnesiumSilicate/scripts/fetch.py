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
# structures compared (Fujino et al. 1981 used), the phonons of phonondb
# (uij) and of the Materials Project, and the NIST-JANAF table of Mg2SiO4.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Mg2SiO4_sg62_MagnesiumSilicate.ncmat' )
    fetch.cod_cif( p, 9016385, note = ( 'Fujino et al. 1981, single crystal,'
                                        ' structure used (setting Pbnm)' ) )
    fetch.cod_cif( p, 9015658, note = ( 'Yamazaki and Toraya 1999, powder, '
                                        'cited by the old file' ) )
    fetch.cod_cif( p, 9013093, note = ( 'Takeuchi et al. 1984, single '
                                        'crystal at 298K, compared only' ) )
    fetch.cod_cif( p, 9007377, note = ( 'Kirfel et al. 2005, single crystal,'
                                        ' compared only' ) )
    fetch.mp_cif( p, 2895, note = 'DFT' )
    fetch.phonondb( p, 2895, '0995462c-07bb-441d-8ce3-833074139ad0',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 2895, note = 'total phonon DOS' )
    fetch.janaf( p, 'Mg-028', note = 'Mg2SiO4 (forsterite)' )
    p.write()

if __name__ == '__main__':
    main()
