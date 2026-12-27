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



# Fetches the input files: the data file as it was, CIF files of the structures
# compared, the phonons of the Materials Project (for comparison only) and the
# total cross sections from EXFOR shown on the validation page. NIST-JANAF has
# no table of Au, and phonondb no elemental metals. The note
# materialsproject.md was written by a search across materials and is kept with
# its entry.

from ncdataprep import fetch

exfor = [ '20823002', '11211004', '30166002', '21017014', '21178004',
          '30165002', '40109005', '11762005', '11198003', '20105007',
          '21323002', '30164002', '30232002', '12029005', '12241002' ]

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Au_sg225.ncmat' )
    fetch.cod_cif( p, 9008463, note = 'Wyckoff 1963 (AMCSD 0011140), used' )
    fetch.cod_cif( p, 9012430, note = 'Jette and Foote 1935, 25C, in kX' )
    fetch.cod_cif( p, 9013035, note = 'Suh et al. 1988, 293K' )
    fetch.mp_cif( p, 81, note = 'DFT' )
    fetch.mp_phonon_dos( p, 81, note = ( 'DFT (VASP, pheasy), at its '
                                         'relaxed cell' ) )
    fetch.exfor( p, exfor )
    p.write()

if __name__ == '__main__':
    main()
