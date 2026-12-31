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
# structures compared (Antao and Hassan 2009 used), the phonons of phonondb
# and the force constants of the Materials Project (VDOS curves and uij).
# NIST-JANAF has no table of aragonite (Robie and Hemingway 1995 is typed
# into scripts/produce.py), and EXFOR no thermal cross sections (see
# README.md). Also the neutron refinement of Jarosch and Heger 1986,
# transcribed from its tables.

from ncdataprep import fetch

JAROSCH = ( 'D. Jarosch and G. Heger, TMPM Tschermaks Mineral. Petrogr.'
            ' Mitt. 35 (1986) 127', '10.1007/BF01140844' )
TABLES = {
    'jarosch1986_table1.csv' : ( *JAROSCH, '''\
# D. Jarosch and G. Heger, TMPM Tschermaks Mineral. Petrogr. Mitt. 35 (1986)
# 127, Table 1 (p. 129): positions and anisotropic displacement parameters
# beta (T = exp[-(h^2 beta11 + ... + 2hk beta12 + ...)]) of aragonite (Pmcn)
# from single crystal neutron diffraction at room temperature (0.8314 Aa,
# 666 reflections, Rw 0.014), natural crystal with 0.15 wt% SrO. All values
# and their sd are the printed integers, true value = entry x 1e-5. Cell (p.
# 128, X-ray): a = 4.9611(4), b = 7.9672(6), c = 5.7407(4) Aa.
atom,x,x_sd,y,y_sd,z,z_sd,beta11,beta11_sd,beta22,beta22_sd,beta33,beta33_sd,beta12,beta12_sd,beta13,beta13_sd,beta23,beta23_sd
Ca,25000,,41508,5,24046,8,676,12,264,5,505,9,0,,0,,11,6
C,25000,,76211,4,8518,6,450,8,226,3,304,6,0,,0,,4,4
O1,25000,,92224,4,9557,8,1152,12,213,4,664,8,0,,0,,-32,5
O2,47347,5,68065,3,8726,5,518,7,365,3,700,6,114,4,-12,6,46,3
''' ),
    'jarosch1986_table3.csv' : ( *JAROSCH, '''\
# D. Jarosch and G. Heger, TMPM Tschermaks Mineral. Petrogr. Mitt. 35 (1986)
# 127, Table 3 (p. 130): r.m.s. amplitudes (Aa) of the ellipsoids of thermal
# vibration, with the angles (deg) of their axes to a, b and c.
atom,rms_A,rms_sd,angle_a_deg,angle_b_deg,angle_c_deg
Ca,0.091,0.001,90,132.8,42.8
Ca,0.092,0.001,0,90,90
Ca,0.093,0.002,90,42.8,47.2
C,0.071,0.001,90,92.1,2.1
C,0.075,0.001,0,90,90
C,0.085,0.001,90,2.1,87.7
O1,0.082,0.001,90,9.6,80.4
O1,0.106,0.002,90,80.4,170.4
O1,0.120,0.002,0,90,90
O2,0.075,0.001,21.6,111.0,84.9
O2,0.105,0.001,74.7,61.4,146.8
O2,0.115,0.001,75.1,36.7,57.3
''' ),
}

def tables( p ):
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaCO3_sg62_Aragonite.ncmat' )
    fetch.cod_cif( p, 9013799, note = ( 'Antao and Hassan 2009, single '
                                        'crystal, structure used' ) )
    fetch.cod_cif( p, 9000229, note = ( 'Dal Negro and Ungaretti 1971, '
                                        'displacements compared' ) )
    fetch.cod_cif( p, 5000085, note = ( 'de Villiers 1971, displacements '
                                        'compared' ) )
    fetch.cod_cif( p, 2103119, note = ( 'Bevan et al. 2002, single crystal '
                                        '(refined in P-1), displacements '
                                        'compared' ) )
    fetch.cod_cif( p, 2100187, note = 'Caspi et al. 2005, compared' )
    fetch.cod_cif( p, 4001361, note = ( 'Pokroy et al. 2007, geological, '
                                        'displacements compared' ) )
    fetch.cod_cif( p, 4001363, note = ( 'Pokroy et al. 2007, geological, '
                                        'annealed, compared' ) )
    fetch.mp_cif( p, 4626, note = 'DFT' )
    fetch.phonondb( p, 4626, '9c201aca-fba6-4c53-9a09-7cca8c931937',
                    note = 'compared' )
    fetch.mp_force_constants( p, 4626, note = ( 'DFT (VASP, pheasy), at its '
                                                'relaxed cell' ) )
    fetch.mp_born( p, 4626 )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
