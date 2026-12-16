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
# structures compared, and the NIST-JANAF table of boric acid.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'BO3H3_sg2_BoricAcid.ncmat' )
    fetch.cod_cif( p, 9007675, note = 'Gajhede et al. 1986, X-ray, 105K' )
    fetch.cod_cif( p, 7134159, note = 'X-ray, 167K' )
    fetch.cod_cif( p, 9014010, note = 'Zachariasen 1934' )
    fetch.mp_cif( p, 23791, note = 'DFT' )
    fetch.janaf( p, 'B-056', note = 'boric acid, crystal' )
    p.write()

if __name__ == '__main__':
    main()
