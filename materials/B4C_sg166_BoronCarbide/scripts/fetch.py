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
# from the NIST-JANAF tables, the heat capacity of Kelley 1941 and the
# measured cells of Aselage and Tissot 1992 and Kwei and Morosin 1996
# (cell used) transcribed from their tables. EXFOR has no thermal cross sections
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
    'aselage1992_table3.csv' : (
        '10.1111/j.1151-2916.1992.tb04485.x', 'T. L. Aselage and R. G.'
        ' Tissot, J. Am. Ceram. Soc. 75 (1992) 2207', '''\
# Aselage and Tissot, J. Am. Ceram. Soc. 75 (1992) 2207, Table III (p.
# 2209): hexagonal cells a, c (Aa) and volumes V (Aa^3) of boron carbide
# powders (amorphous B and graphite reacted at 2000 C) by X-ray powder
# diffraction (Cu Kalpha, Si internal standard, room temperature), with the
# errors printed, against the carbon concentration (at.%) of the batch and
# of the chemical analysis (B:C ratios within about 5%, p. 2209).
C_batch,C_analysis,a,a_sd,c,c_sd,V,V_sd,unsure
20.5,20.2,5.5991,0.0005,12.0740,0.0017,327.809,0.065,0
20.0,19.4,5.5980,0.0005,12.0707,0.0020,327.592,0.065,0
20.0,19.2,5.5995,0.0006,12.0707,0.0028,327.763,0.086,0
19.7,19.6,5.5993,0.0008,12.0655,0.0031,327.596,0.100,0
19.3,19.6,5.6030,0.0008,12.0802,0.0034,328.440,0.107,0
19.0,18.8,5.6030,0.0008,12.0909,0.0028,328.722,0.096,0
18.6,18.7,5.6032,0.0005,12.0909,0.0021,328.745,0.065,0
18.2,17.4,5.6071,0.0003,12.1032,0.0015,329.540,0.044,0
15.4,16.0,5.6152,0.0003,12.1411,0.0013,331.525,0.040,0
13.3,12.8,5.6244,0.0003,12.1727,0.0010,333.482,0.035,0
11.8,12.3,5.6286,0.0003,12.1748,0.0013,334.039,0.042,0
10.0,10.4,5.6344,0.0007,12.1793,0.0030,334.847,0.096,0
8.7,9.3,5.6438,0.0006,12.1750,0.0018,335.851,0.065,0
7.7,8.1,5.6440,0.0009,12.1731,0.0025,335.818,0.095,0
''' ),
    'kwei1996_table5.csv' : (
        '10.1021/jp953235j', 'G. H. Kwei and B. Morosin, J. Phys. Chem. 100'
        ' (1996) 8031', '''\
# Kwei and Morosin, J. Phys. Chem. 100 (1996) 8031, Table 5 (p. 8036): B4C
# ground from single crystals (grown from a Cu melt, 11B enriched), time of
# flight neutron powder diffraction, Rietveld refinement in R-3m with C-B-C
# chains, at 12 and 298 K: cell (Aa, Aa^3) and displacements (Aa^2,
# printed in units of 0.01 Aa^2), with the errors printed. B1 and B2 are
# the icosahedral 18h sites (Uiso), B3 the chain centre (3b) and C4 the
# chain end (6c) (Ueq = Tr U/3). The text (p. 8036) gives the occupancy of
# B3 as 1.01(2), the table 0.978(18) at 298 K. The table footnote prints
# "Units for the thermal parameters are 100 Aa2", used as 0.01 Aa^2.
quantity,T_K,value,sd
a,12,5.5973,0.0006
c,12,12.0642,0.0013
V,12,327.33,0.09
a,298,5.59849,0.00006
c,298,12.06642,0.00021
V,298,327.530,0.008
U_B1,12,0.0016,0.0004
U_B2,12,0.0040,0.0005
U_B3,12,0.005,0.003
U_C4,12,0.0039,0.0014
U_B1,298,0.0045,0.0003
U_B2,298,0.0053,0.0003
U_B3,298,0.0093,0.0014
U_C4,298,0.0044,0.0008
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
