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
# structures compared (Desgranges et al. 1993 used, with its uij), phonons of
# phonondb (the P-3m1 entry and a C2 one with H off the 3-fold axis) and the
# force constants of the Materials Project, and the NIST-JANAF table of
# Ca(OH)2.

from ncdataprep import fetch

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaO2H2_sg164_CalciumHydroxide.ncmat' )
    fetch.cod_cif( p, 1001768, note = ( 'Desgranges et al. 1993, neutron, H '
                                        'on the 3-fold axis, structure and '
                                        'uij used' ) )
    fetch.cod_cif( p, 1001787, note = ( 'Desgranges et al. 1993, H '
                                        'disordered off the axis, compared' ) )
    fetch.cod_cif( p, 1008781, note = ( 'Busing and Levy 1957, neutron, '
                                        'compared' ) )
    fetch.cod_cif( p, 1000045, note = 'Busing and Levy 1957, compared' )
    fetch.cod_cif( p, 1529752, note = 'Chaix-Pluchery et al. 1987, compared' )
    fetch.cod_cif( p, 9000113, note = 'Henderson and Gutowsky 1962, compared' )
    fetch.cod_cif( p, 7020138, note = 'Nielsen et al. 2012, 298K, compared' )
    fetch.mp_cif( p, 23879, note = 'DFT' )
    fetch.mp_force_constants( p, 23879, note = ( 'DFT (VASP, pheasy), at '
                                                 'its relaxed cell' ) )
    fetch.mp_born( p, 23879 )
    fetch.phonondb( p, 23879, 'f5b9281b-dded-4072-9be7-00e15e28beb5',
                    note = 'P-3m1, compared' )
    fetch.phonondb( p, 626644, '5b9a8d57-0582-41cf-8eab-46698beb0ff2',
                    note = 'C2, H off the 3-fold axis, compared' )
    fetch.janaf( p, 'Ca-020', note = 'Ca(OH)2 crystal' )
    fetch.janaf( p, 'Ca-027', note = 'CaO crystal, for the decomposition' )
    fetch.janaf( p, 'H-064', note = 'H2O gas, for the decomposition' )
    p.write()

if __name__ == '__main__':
    main()
