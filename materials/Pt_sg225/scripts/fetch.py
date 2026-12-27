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
# no table of Pt, and phonondb no elemental metals. The note
# materialsproject.md was written by a search across materials and is kept with
# its entry.

from ncdataprep import fetch

exfor = [ '31092003', '12184003', '11879002', '11897006' ]

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Pt_sg225.ncmat' )
    fetch.cod_cif( p, 9008480, note = 'Wyckoff 1963 (AMCSD 0011157), used' )
    fetch.cod_cif( p, 9012957, note = 'Owen and Yates 1933, 18C, in kX' )
    fetch.mp_cif( p, 126, note = 'DFT' )
    fetch.mp_phonon_dos( p, 126, note = ( 'DFT (VASP, pheasy), at its '
                                          'relaxed cell' ) )
    fetch.exfor( p, exfor )
    p.write()

if __name__ == '__main__':
    main()
