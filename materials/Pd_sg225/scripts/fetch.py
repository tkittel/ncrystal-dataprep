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
# compared and the total cross sections from EXFOR shown on the validation
# page. NIST-JANAF has no table of Pd, phonondb no elemental metals and the
# Materials Project no phonons of Pd. The note materialsproject.md was written
# by a search across materials and is kept with its entry.

from ncdataprep import fetch

exfor = [ '31092002', '11926003', '11926004', '21143002', '30828003' ]

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Pd_sg225.ncmat' )
    fetch.cod_cif( p, 9008478, note = 'Wyckoff 1963 (AMCSD 0011155), used' )
    fetch.cod_cif( p, 9009820, note = 'Ellner 1981' )
    fetch.cod_cif( p, 9012962, note = 'Owen and Yates 1933, 18C, in kX' )
    fetch.mp_cif( p, 2, note = 'DFT' )
    fetch.exfor( p, exfor )
    p.write()

if __name__ == '__main__':
    main()
