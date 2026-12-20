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
# structures compared, a pseudopotential for own DFT, the heat capacity
# from the NIST-JANAF tables, EXFOR data, and tables of publications
# (transcribed as printed, in CSV files).

from ncdataprep import fetch

# G. Gilat and R. M. Nicklow, Phys. Rev. 143 (1966) 487, Table I.
gilat = """\
# Gilat and Nicklow, Phys. Rev. 143 (1966) 487, Table I: force constants of the
# 8-neighbour axially symmetric models fitted to the dispersion measured at 80K
# and 300K. Components (Eq. 1): alpha1 xx, alpha2 yy, alpha3 zz, beta1 yz,
# beta2 xz, beta3 xy of the neighbour at (neighbour) a/2, others by symmetry.
# Columns: shell, neighbour, component, 80K and 300K (dyn/cm, 1e-3 N/m).
shell,neighbour,component,fc_80K,fc_300K
1,110,alpha1,10107,9808
1,110,alpha3,-1337,-1616
1,110,beta3,11444,11424
2,200,alpha1,2452,2494
2,200,alpha2,-529,-515
3,211,alpha1,-625,-439
3,211,alpha2,-182,-167
3,211,beta1,-148,-91
3,211,beta2,-296,-182
4,220,alpha1,271,27
4,220,alpha3,321,465
4,220,beta3,-50,-438
5,310,alpha1,461,518
5,310,alpha2,227,141
5,310,alpha3,198,94
5,310,beta3,88,141
6,222,alpha1,142,76
6,222,beta1,-109,-61
7,321,alpha1,-64,-49
7,321,alpha2,-94,-65
7,321,alpha3,-111,-74
7,321,beta1,12,6
7,321,beta2,18,9
7,321,beta3,36,19
8,400,alpha1,-534,-756
8,400,alpha2,-116,-63
"""

# W. T. Berg, Phys. Rev. 167 (1968) 583, Table II.
berg = """\
# Berg, Phys. Rev. 167 (1968) 583, Table II: heat capacity of Al, in the order
# printed. Inaccuracy 2% below 4K, 0.5% from 10 to 20K (p. 585). The row printed
# 14.581K is inconsistent with its Cp and Theta_D (14.851K fits).
# Columns: T (K), Cp (J/(K mol)), Theta_D (K, after subtracting gamma T).
T,Cp,Theta_D
2.770,0.004264,428.8
3.248,0.005224,429.8
3.522,0.005833,428.7
3.735,0.006322,429.3
4.008,0.006992,429.5
4.223,0.007543,429.8
4.521,0.008366,429.8
4.702,0.008880,430.4
5.035,0.009901,430.7
5.188,0.01040,430.6
5.570,0.01171,431.2
5.702,0.01219,431.4
6.128,0.01383,431.8
6.234,0.01426,431.8
6.694,0.01623,432.6
6.770,0.01658,432.7
7.488,0.02015,433.2
7.532,0.02038,433.3
8.457,0.02572,434.8
8.536,0.02623,434.8
9.403,0.03221,435.9
9.562,0.03341,436.0
10.400,0.04028,436.8
10.575,0.04181,437.1
11.518,0.05104,437.4
11.574,0.05115,437.7
12.581,0.06310,437.8
12.644,0.06391,437.8
13.609,0.07674,437.8
13.768,0.07901,437.9
14.786,0.09481,437.9
14.581,0.09599,437.7
15.836,0.1140,436.8
15.898,0.1152,436.7
16.815,0.1343,435.8
16.923,0.1369,435.6
17.763,0.1571,434.2
17.926,0.1614,433.7
18.702,0.1826,432.3
18.915,0.1892,431.6
19.753,0.2153,429.9
19.952,0.2222,429.2
20.755,0.2514,426.9
21.024,0.2617,426.2
"""

# N. E. Phillips, Phys. Rev. 114 (1959) 676, Table II.
phillips = """\
# Phillips, Phys. Rev. 114 (1959) 676, Table II: normal-state heat capacity of
# Al in the liquid helium region (Leiden 1955 scale), in the order printed. The
# row 3.0774K is inconsistent with the others (4% below the fit of the paper).
# Columns: T (K), Cn (mJ/(K mol)).
T,Cn
1.2182,1.685
1.3017,1.808
1.4064,1.964
1.5300,2.152
1.6774,2.380
1.8286,2.620
1.9832,2.872
2.1669,3.180
2.3866,3.559
2.6017,3.947
2.8060,4.333
3.0409,4.795
3.3163,5.362
3.6431,6.094
4.0097,6.992
1.1879,1.644
1.2565,1.745
1.3532,1.889
1.4668,2.057
1.6012,2.263
1.7632,2.515
1.9313,2.787
2.1047,3.072
2.3121,3.428
2.5138,3.789
2.7040,4.142
2.9229,4.563
3.1783,5.075
3.4773,5.711
3.8296,6.538
2.7818,4.290
3.0774,4.689
3.3951,5.535
3.7374,6.319
"""

def tables( p ):
    # The tables above, with their provenance.
    for fn, text, doi, origin in (
            ( 'gilat1966_table1.csv', gilat, '10.1103/PhysRev.143.487',
              'G. Gilat and R. M. Nicklow, Phys. Rev. 143 (1966) 487' ),
            ( 'berg1968_table2.csv', berg, '10.1103/PhysRev.167.583',
              'W. T. Berg, Phys. Rev. 167 (1968) 583' ),
            ( 'phillips1959_table2.csv', phillips, '10.1103/PhysRev.114.676',
              'N. E. Phillips, Phys. Rev. 114 (1959) 676' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Al_sg225.ncmat' )
    for c in ( 9008460, 9012428, 9011602, 9012002 ):
        fetch.cod_cif( p, c )
    fetch.mp_cif( p, 134 )
    fetch.sg15( p, 'Al' )
    fetch.janaf( p, 'Al-001', note = 'Cp of crystalline Al' )
    fetch.exfor( p, [ '11782004', '21017002', '21017003', '21017004',
                      '11468002', '30528002', '11361003', '30206002',
                      '41323002', '10501003' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
