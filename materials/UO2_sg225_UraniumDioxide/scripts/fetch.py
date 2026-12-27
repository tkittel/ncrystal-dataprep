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
# structures compared, the structure of the Materials Project, the data
# file with the VDOS curves of Noguere et al. 2020 at 300K (ncrystal-extra),
# and total cross sections of UO2 and U from EXFOR (see README.md).
# input/materialsproject.md is kept.

from ncdataprep import fetch

EXFOR = [ '30168002', '20161004', '30636004', '30636002' ]
extra = ( 'https://raw.githubusercontent.com/mctools/ncrystal-extra/HEAD/'
          'data/validated/' )
fn300 = 'UO2_sg225_UraniumOxide_vdos300K.ncmat'

def main():
    p = fetch.Provenance()
    # Written by a search across materials, kept as it is.
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'UO2_sg225_UraniumDioxide.ncmat' )
    fetch.cod_cif( p, 9009049, note = 'Wyckoff 1963 (AMCSD 0011728), cited' )
    fetch.cod_cif( p, 1541665, note = 'UO2, compared' )
    fetch.cod_cif( p, 2310001, note = 'UO2, compared' )
    fetch.mp_cif( p, 1597, note = 'DFT' )
    p.add( fn300, origin = ( 'ncrystal-extra: data file with the VDOS curves '
                             'of Noguere et al. 2020 at 300K' ),
           url = extra + fn300, terms = 'Apache-2.0',
           licence_stated_at = 'https://github.com/mctools/ncrystal-extra'
          ).write_bytes( fetch.download( extra + fn300 ) )
    fetch.exfor( p, EXFOR )
    p.write()

if __name__ == '__main__':
    main()
