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
# structures compared (Maksimov et al. 1970 for the cell), the phonons of
# phonondb (positions and uij), its files of 2018-04-17 (those of the VDOS
# curves of NCrystal 4.4.6, kept by the WMD group), the phonon DOS of the
# Materials Project, and the heat capacity of Serrano et al. 2026 traced
# from their figure (scripts/serrano_fig2.py). NIST-JANAF has no table of
# Y2SiO5, and EXFOR no measurements of it (see README.md).

import serrano_fig2

from ncdataprep import fetch

def phonondb_2018( p, name, note ):
    # The files of an entry of phonondb of 2018-04-17 (VASP inputs,
    # FORCE_SETS, BORN), as archived in https://github.com/WMD-group/phonondb.
    fn = f'materials-id-{name}.tar.lzma'
    url = ( 'https://raw.githubusercontent.com/WMD-group/phonondb/HEAD/'
            f'phonon_db_tarred/{fn}' )
    p.add( f'phonondb_2018_{fn}', origin = (
        'phonondb (A. Togo), version 2018-04-17, as archived by the WMD group'
        ' (Imperial College London)' ), url = url, terms = 'CC-BY-4.0',
           licence_stated_at = 'https://github.com/WMD-group/phonondb',
           note = note ).write_bytes( fetch.download( url ) )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Y2SiO5_sg15_YSO.ncmat' )
    fetch.cod_cif( p, 1542007, note = 'Maksimov et al. 1970, cell used' )
    fetch.cod_cif( p, 1001838, note = ( 'Michel et al. 1967, cell 3.8% '
                                        'larger, poor Si-O distances' ) )
    fetch.mp_cif( p, 3520, note = ( 'DFT, relaxation of the Materials '
                                    'Project (V=858.4Aa^3, NCrystal 4.4.6 '
                                    'has one with 890.0Aa^3)' ) )
    fetch.phonondb( p, 3520, '941d3c98-49cb-4c0f-84f0-6d7b6292752b',
                    note = 'positions and uij used' )
    phonondb_2018( p, '3520-y2sio5-c2-c-15', 'source of the VDOS curves of '
                   'NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.mp_phonon_dos( p, 3520, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    serrano_fig2.serrano( p )
    p.write()

if __name__ == '__main__':
    main()
