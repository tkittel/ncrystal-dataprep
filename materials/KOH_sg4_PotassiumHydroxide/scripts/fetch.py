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
# Materials Project for the ordered structure of the file (mp-626716) and
# for the antiferroelectric low temperature phase (mp-642817), the phonons
# of phonondb for both, and the phonon DOS of the Materials Project for the
# latter (it has none for mp-626716), and the files of mp-626716 in the
# version of phonondb of 2018-04-17 (those of the VDOS curves of the file,
# kept by the WMD group). COD has no structure of KOH at room temperature,
# and EXFOR no measurements of it (see README.md). The structure (Jacobs et
# al. 1985, Mach et al. 1987) and the heat capacities (White et al. 1988)
# are typed into the scripts.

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
    fetch.upstream_ncmat( p, 'KOH_sg4_PotassiumHydroxide.ncmat' )
    fetch.mp_cif( p, 626716, note = 'DFT, ordered H, compared' )
    fetch.mp_cif( p, 642817, note = ( 'DFT, low temperature phase '
                                      '(antiferroelectric, P2_1/a)' ) )
    fetch.phonondb( p, 626716, '15bda656-6f71-49e4-9965-8a5b80497483',
                    note = 'uij used' )
    fetch.phonondb( p, 642817, 'ad6fbcd4-551a-4424-8329-e8fcbf9c9eba',
                    note = 'for comparison' )
    phonondb_2018( p, '626716-kho-p2-1-4', 'source of the VDOS curves of '
                   'the file, compared with the NIMS entry' )
    fetch.mp_phonon_dos( p, 642817, note = ( 'DFT (VASP, pheasy), at its '
                                             'relaxed cell' ) )
    p.write()

if __name__ == '__main__':
    main()
