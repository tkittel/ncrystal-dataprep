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
# structures compared (and of the epsilon polytype), and the phonons of
# phonondb (its NIMS entry, and its files of 2018-04-17, from which the VDOS
# curves of NCrystal 4.4.6 were made, as kept by the WMD group).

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
    fetch.upstream_ncmat( p, 'GaSe_sg194_GalliumSelenide.ncmat' )
    fetch.cod_cif( p, 1530863, note = ( 'Tatarinova et al. 1956, cited by '
                                        'the data file of NCrystal 4.4.6' ) )
    fetch.cod_cif( p, 9008968, note = 'Wyckoff 1963' )
    fetch.cod_cif( p, 2105478, note = ( 'epsilon polytype (Cenzual et al. '
                                        '1991), compared' ) )
    fetch.mp_cif( p, 1943, note = 'DFT' )
    fetch.phonondb( p, 1943, '34b3f880-e8f4-4236-9073-ad313db19812',
                    note = 'uij used, VDOS of the candidates' )
    phonondb_2018( p, '1943-gase-p6-3-mmc-194', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    p.write()

if __name__ == '__main__':
    main()
