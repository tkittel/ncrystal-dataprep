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



# Fetches the input files: the CIF file of the structure (Courbion and Ferey
# 1988, the only refinement in COD), the structure, phonon DOS and force
# constants (pheasy) of Materials Project mp-555730, and the phonons of
# phonondb for mp-555730. NIST-JANAF has no table of Na2Ca3Al2F14, and EXFOR
# no measurements of it (see README.md).

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.cod_cif( p, 1000236, note = ( 'Courbion and Ferey 1988, single '
                                        'crystal X-ray, used' ) )
    fetch.mp_cif( p, 555730, note = 'DFT (PBE), relaxed cell' )
    fetch.phonondb( p, 555730, '47ba3351-ef85-4549-8f94-22cfa695ec26',
                    note = 'uij and VDOS used' )
    fetch.mp_phonon_dos( p, 555730, note = ( 'DFT (VASP, pheasy), at its '
                                             'relaxed cell' ) )
    fetch.mp_force_constants( p, 555730, note = ( 'DFT (VASP, pheasy), at '
                                                  'its relaxed cell' ) )
    fetch.mp_born( p, 555730 )
    p.write()

if __name__ == '__main__':
    main()
