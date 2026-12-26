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
# latter (it has none for mp-626716). COD has no structure of KOH at room
# temperature, and EXFOR no measurements of it (see README.md). The
# structure (Jacobs et al. 1985, Mach et al. 1987) and the heat capacities
# (White et al. 1988) are typed into the scripts.

from ncdataprep import fetch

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
    fetch.mp_phonon_dos( p, 642817, note = ( 'DFT (VASP, pheasy), at its '
                                             'relaxed cell' ) )
    p.write()

if __name__ == '__main__':
    main()
