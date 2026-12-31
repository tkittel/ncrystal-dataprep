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
# from the NIST-JANAF tables and the ThermoML archive of NIST TRC, EXFOR
# data, and tables of publications (transcribed as printed, in CSV files).
# Also the provenance of points digitised once from figures of publications
# (not open access), kept in input/ as they were written.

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

# W. F. Giauque and P. F. Meads, J. Am. Chem. Soc. 63 (1941) 1897, Table I.
giauque = """\
# Giauque and Meads, J. Am. Chem. Soc. 63 (1941) 1897, Table I: heat capacity
# of single crystal Al (99.944%), in the order printed (left column, then
# right). 0C = 273.10K, 1 cal = 4.1833 international joules (p. 1898). The
# smoothed curve is accurate to 0.1-0.2% above 35K, 1% at 20K, 2-3% at 15K
# (p. 1900).
# Columns: T (K), Cp (cal/(deg g-atom)).
T,Cp
15.29,0.024
17.68,.037
20.08,.055
22.67,.081
27.01,.145
31.61,.243
35.94,.360
40.68,.522
45.98,.736
51.11,.968
55.18,1.157
58.59,1.316
61.90,1.472
65.79,1.654
70.16,1.861
70.52,1.878
74.66,2.075
79.35,2.280
84.00,2.484
88.52,2.672
93.63,2.884
97.97,3.062
102.24,3.193
106.65,3.331
111.17,3.475
115.78,3.621
119.44,3.744
119.74,3.748
124.85,3.868
129.77,3.995
134.95,4.112
138.91,4.202
143.55,4.302
148.50,4.391
153.54,4.492
158.60,4.579
163.66,4.683
167.26,4.754
172.78,4.809
178.45,4.899
183.79,4.968
189.05,5.033
194.06,5.099
199.45,5.161
204.92,5.212
209.38,5.243
210.52,5.285
214.35,5.283
216.53,5.326
220.40,5.335
225.75,5.376
231.37,5.421
236.95,5.480
242.44,5.514
247.80,5.534
253.32,5.572
257.99,5.604
263.44,5.641
268.80,5.653
273.03,5.691
278.57,5.724
284.01,5.743
289.65,5.806
295.40,5.813
295.94,5.801
301.60,5.853
"""

# W. F. Giauque and P. F. Meads, J. Am. Chem. Soc. 63 (1941) 1897, Table III.
giauque3 = """\
# Giauque and Meads, J. Am. Chem. Soc. 63 (1941) 1897, Table III: smoothed
# thermodynamic properties of Al. Cv from Cp with Cp - Cv = A T Cp^2,
# A = 2.23e-5 g-atom/cal (p. 1899). Columns Cv/Cv(Debye), (H-H0)/T and
# -(F-H0)/T left out.
# Columns: T (K), Cp, Cv, S (cal/(deg g-atom)).
T,Cp,Cv,S
15,0.022,0.022,0.007
20,.054,.054,.017
25,.112,.112,.035
30,.203,.203,.063
35,.332,.332,.103
40,.500,.500,.158
45,.698,.698,.229
50,.913,.912,.313
60,1.378,1.375,.520
70,1.851,1.846,.768
80,2.307,2.298,1.046
90,2.729,2.714,1.342
100,3.116,3.094,1.650
110,3.451,3.422,1.964
120,3.741,3.704,2.279
130,3.989,3.943,2.586
140,4.221,4.165,2.891
150,4.427,4.361,3.189
160,4.612,4.536,3.481
170,4.776,4.690,3.765
180,4.920,4.823,4.043
190,5.045,4.938,4.311
200,5.158,5.039,4.572
210,5.251,5.122,4.826
220,5.338,5.198,5.073
230,5.418,5.268,5.312
240,5.490,5.329,5.544
250,5.557,5.383,5.769
260,5.619,5.436,5.989
270,5.677,5.483,6.202
280,5.728,5.523,6.409
290,5.778,5.562,6.610
298.1,5.817,5.592,6.769
300,5.826,5.599,6.806
"""

def tables( p ):
    # The tables above, with their provenance.
    for fn, text, doi, origin in (
            ( 'gilat1966_table1.csv', gilat, '10.1103/PhysRev.143.487',
              'G. Gilat and R. M. Nicklow, Phys. Rev. 143 (1966) 487' ),
            ( 'berg1968_table2.csv', berg, '10.1103/PhysRev.167.583',
              'W. T. Berg, Phys. Rev. 167 (1968) 583' ),
            ( 'phillips1959_table2.csv', phillips, '10.1103/PhysRev.114.676',
              'N. E. Phillips, Phys. Rev. 114 (1959) 676' ),
            ( 'giauque1941_table1.csv', giauque, '10.1021/ja01852a027',
              'W. F. Giauque and P. F. Meads, J. Am. Chem. Soc. 63 (1941)'
              ' 1897' ),
            ( 'giauque1941_table3.csv', giauque3, '10.1021/ja01852a027',
              'W. F. Giauque and P. F. Meads, J. Am. Chem. Soc. 63 (1941)'
              ' 1897' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def digitised( p ):
    # Points digitised once from figures (see the headers of the files).
    scan = 'traced from the page scan by a script, not by eye'
    for fn, origin, doi, fig, how in (
            ( 'nicklow1966_fig4.csv', 'R. M. Nicklow and R. A. Young, Phys.'
              ' Rev. 152 (1966) 591', '10.1103/PhysRev.152.591', 'Fig. 4',
              scan ),
            ( 'flinn1963_fig1.csv', 'P. A. Flinn and G. M. McManus, Phys.'
              ' Rev. 132 (1963) 2458', '10.1103/PhysRev.132.2458',
              'Fig. 1', scan ),
            ( 'mcdonald1967_fig4.csv', 'D. L. McDonald, Acta Cryst. 23'
              ' (1967) 185', '10.1107/S0365110X67002439', 'Fig. 4', scan ),
            ( 'chipman1960_fig3.csv', 'D. R. Chipman, J. Appl. Phys. 31'
              ' (1960) 2012', '10.1063/1.1735487', 'Fig. 3', scan ),
            ( 'stedman1966_fig2.csv', 'R. Stedman and G. Nilsson, Phys. Rev.'
              ' 145 (1966) 492', '10.1103/PhysRev.145.492', 'Fig. 2', scan ),
            ( 'kresch2008_fig2.csv', 'M. Kresch, M. Lucas, O. Delaire, J. Y.'
              ' Y. Lin and B. Fultz, Phys. Rev. B 77 (2008) 024301',
              '10.1103/PhysRevB.77.024301', 'Fig. 2', 'marker positions'
              ' extracted from the vector graphics of the PDF by a script' ) ):
        f = p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
                   doi = doi, terms = 'publication-values',
                   retrieved = '2026-12-22', note = (
                       f'points digitised from {fig} ({how}), see the header'
                       ' of the file' ) )
        assert f.exists(), f

def thermoml( p ):
    fetch.thermoml( p, '10.1016/j.jct.2019.05.009', 'dickson2019_thermoml.json',
                    'Dickson et al., J. Chem. Thermodyn. 136 (2019) 170,'
                    ' aluminium (commercial, purity 99% as estimated by NIST'
                    ' TRC), relaxation calorimetry (method RELAXCAL in the'
                    ' file): data set 2 the measured Cp (92 points, 1.86 to'
                    ' 302.81 K), with expanded uncertainties (95%) evaluated'
                    ' by NIST TRC. Data set 1 is of benzoic acid.' )
    fetch.thermoml( p, '10.1016/j.tca.2011.08.025',
                    'morishita2011_thermoml.json',
                    'Morishita et al., Thermochim. Acta 526 (2011) 90,'
                    ' aluminium (99.99%), relaxation calorimetry: data set 10'
                    ' the measured Cp (70 points, 5.28 to 303.8 K), with'
                    ' expanded uncertainties (95%) evaluated by NIST TRC. The'
                    ' other data sets are of AlNd2 and Nd.' )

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
    digitised( p )
    thermoml( p )
    p.write()

if __name__ == '__main__':
    main()
