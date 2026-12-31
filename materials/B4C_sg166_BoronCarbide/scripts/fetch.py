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
# structures compared (including the B11C(CBC) model of mp-1238815), the
# phonons of phonondb (VDOS and uij used), the force constants of the
# Materials Project for both models (second opinion), the heat capacity
# from the NIST-JANAF tables, and the heat capacity of Kelley 1941
# transcribed from its tables. EXFOR has no thermal cross sections
# of boron carbide (see README.md).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

KELLEY = ( '10.1021/ja01849a072', (
    'K. K. Kelley, J. Am. Chem. Soc. 63 (1941) 1137' ) )
TABLES = {
    'kelley1941_b4c.csv' : ( *KELLEY, '''\
# Kelley, J. Am. Chem. Soc. 63 (1941) 1137, Table I (p. 1138), the B4C part:
# heat capacity Cp of crystalline B4C in defined calories (4.1833
# international joules) per K and gram formula mass (55.29 g). Granular
# crystalline B4C of the Norton Company, 96% B4C and 4% free and included
# graphite, 144.3 g (p. 1137). The values are corrected for the graphite (by
# 10.0% at 54.5 K and 0.97% at 294 K), average error believed not above
# 0.5% apart from that correction (p. 1138). Temperature scale not stated.
T_K,Cp_cal_per_K_mol
54.5,0.162
58.5,0.219
62.3,0.278
66.2,0.351
70.6,0.432
75.0,0.523
80.1,0.638
83.6,0.725
92.1,0.964
102.0,1.281
112.7,1.693
122.7,2.125
133.0,2.631
143.4,3.170
153.5,3.717
163.6,4.307
174.1,4.939
184.3,5.567
194.0,6.163
204.1,6.823
214.0,7.470
224.3,8.124
234.5,8.784
244.7,9.423
254.8,10.05
264.9,10.66
275.3,11.33
284.5,11.85
294.3,12.36
''' ),
    'kelley1941_table2.csv' : ( *KELLEY, '''\
# Kelley, J. Am. Chem. Soc. 63 (1941) 1137, Table II (p. 1139), the B4C
# column: entropy at 298.16 K in defined calories per K and gram formula
# mass, below 53.1 K extrapolated with a T^3 law, from 53.1 K by graphical
# integration of the measurements.
part,S_cal_per_K_mol,uncertainty
0-53.1 K extrapolated,0.047,
53.1-298.16 K graphical,6.427,
S(298.16 K),6.47,0.07
''' ),
}

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'B4C_sg166_BoronCarbide.ncmat' )
    fetch.mp_cif( p, 696746, note = ( 'DFT (PBE), B12 icosahedra and C-C-C '
                                      'chains, cited by the old file' ) )
    fetch.mp_cif( p, 1238815, note = ( 'DFT (PBE), B11C icosahedra and '
                                       'C-B-C chains' ) )
    fetch.cod_cif( p, 4124697, note = ( 'Clark and Hoard 1943, B12 '
                                        'icosahedra and C-C-C chains, '
                                        'cell used' ) )
    fetch.cod_cif( p, 2235962, note = 'Sologub et al. 2012, B12.88C1.99, '
                   '293K' )
    fetch.phonondb( p, 696746, '39169759-a255-4e4e-b235-b609a52a6148',
                    note = 'VDOS, positions and uij used' )
    fetch.mp_force_constants( p, 696746, note = ( 'DFT (VASP, pheasy), at '
                                                  'its relaxed cell' ) )
    fetch.mp_born( p, 696746 )
    fetch.mp_force_constants( p, 1238815, note = ( 'DFT (VASP, pheasy), at '
                                                   'its relaxed cell' ) )
    fetch.mp_born( p, 1238815 )
    fetch.janaf( p, 'C-008', note = 'Cp of crystalline B4C' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
