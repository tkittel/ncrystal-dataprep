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


# Fetches the input files: the data file as it was, the CIF files of two
# compatible measurements at high temperature (COD) and of the Materials
# Project entry, and the heat capacity of gamma-Fe from the NIST-JANAF
# tables. EXFOR has no measurements of gamma-Fe (see README.md). The note
# materialsproject.md was written by a search across materials and is kept
# with its entry.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Fe_sg225_Iron-gamma.ncmat' )
    fetch.cod_cif( p, 9012706, note = ( 'Basinski, Hume-Rothery and Sutton '
                                        '1955, 1189K' ) )
    fetch.cod_cif( p, 9012714, note = ( 'Basinski, Hume-Rothery and Sutton '
                                        '1955, 1661K' ) )
    fetch.mp_cif( p, 150, note = 'DFT' )
    fetch.janaf( p, 'Fe-005', note = 'Cp of gamma-Fe' )
    p.write()

if __name__ == '__main__':
    main()
