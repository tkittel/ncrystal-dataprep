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
# structures compared (Meagher and Lager 1979 used), the phonons of phonondb
# and the force constants of the Materials Project (VDOS curves and uij),
# and the NIST-JANAF table of rutile. EXFOR has no thermal cross sections of
# TiO2 (see README.md).

from ncdataprep import fetch

def lan( p ):
    # Neutron-weighted phonon DOS at 300K of Lan et al. 2015, digitised from
    # Figs. 2 and 3 of the arXiv version (calibration: axis frames and ticks,
    # with 0-65meV over columns 76.5-717.5 in Fig. 2, 16.6 columns per meV
    # from 176.5 in Fig. 3).
    common = { 'url' : 'https://arxiv.org/pdf/1502.04667v2',
               'origin' : ( 'Lan et al., Phys. Rev. B 92 (2015) 054304 '
                            '(arXiv:1502.04667)' ),
               'doi' : '10.1103/PhysRevB.92.054304', 'unit' : 'meV' }
    f2 = { 'image' : 1, 'xpix0' : 76.5, 'xpix_per_unit' : 640 / 65,
           'x0' : 80, 'x1' : 716 }
    fetch.digitised( p, 'lan2015_fig2a_300K.txt', **common, **f2,
                     figure = 'Fig. 2(a), measured, 300K, Ei=75meV',
                     note = 'measured DOS, compared', ystart = 650, ylo = 22,
                     yhi = 657 )
    fetch.digitised( p, 'lan2015_fig2b_300K_aimd.txt', **common, **f2,
                     figure = 'Fig. 2(b), AIMD (LDA), 300K',
                     note = 'calculated DOS, compared', ystart = 1155,
                     ylo = 786, yhi = 1162 )
    fetch.digitised( p, 'lan2015_fig3a_300K.txt', **common, image = 2,
                     figure = 'Fig. 3(a), measured, 300K, Ei=30meV',
                     note = 'measured DOS, compared', xpix0 = 176.5,
                     xpix_per_unit = 16.6, x0 = 180, x1 = 612,
                     ystart = 912, ylo = 336, yhi = 922 )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'TiO2_sg136_Rutile.ncmat' )
    fetch.cod_cif( p, 9004141, note = ( 'Meagher and Lager 1979, 25C, '
                                        'structure used' ) )
    fetch.cod_cif( p, 9015662, note = ( 'Howard et al. 1991, neutron, '
                                        'displacements compared (the uij '
                                        'columns are mixed up)' ) )
    fetch.cod_cif( p, 9001681, note = ( 'Swope et al. 1995, synthetic, '
                                        '300K, displacements compared' ) )
    fetch.cod_cif( p, 9007531, note = 'Baur and Khan 1971, compared' )
    fetch.cod_cif( p, 1534781, note = ( 'Seki et al. 1984, listed by the '
                                        'old file, compared' ) )
    fetch.mp_cif( p, 2657, note = 'DFT' )
    fetch.phonondb( p, 2657, '52c93f4e-c19d-4dec-8d63-616f19207388',
                    note = 'compared' )
    fetch.mp_force_constants( p, 2657, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell' ) )
    fetch.janaf( p, 'O-043', note = 'rutile' )
    lan( p )
    p.write()

if __name__ == '__main__':
    main()
