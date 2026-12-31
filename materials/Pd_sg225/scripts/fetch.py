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



# Fetches the input files: the data file as it was, CIF files of the structures
# compared and the total cross sections from EXFOR shown on the validation
# page, and writes the values transcribed from a table of a publication (the
# heat capacity of Arblaster 2018). NIST-JANAF has no table of Pd, phonondb no
# elemental metals and the Materials Project no phonons of Pd. The note
# materialsproject.md was written by a search across materials and is kept
# with its entry.

from ncdataprep import fetch

ARBLASTER = ( '10.1595/205651318X696648', (
    'J. W. Arblaster, Johnson Matthey Technol. Rev. 62 (2018) 48' ) )

# Tables of publications, transcribed (all rows, digits as printed).

TABLES = {
    'arblaster2018_table1.csv' : ( *ARBLASTER, '''\
# J. W. Arblaster, "A re-assessment of the thermodynamic properties of
# palladium", Johnson Matthey Technol. Rev. 62 (2018) 48, Table I (p. 49):
# selected low temperature values of palladium, 5 to 298.15 K, Cp, S and
# -(G-H0)/T in J/(K mol), H-H0 and -(G-H0) in J/mol. An evaluation, based
# mainly on the heat capacities of Boerstoel et al., Clusius and Schachinger
# and Mitacek and Aston (p. 48). Totals: the electronic part is included.
T_K,Cp,H_H0,S,minus_G_H0,minus_G_H0_over_T
5,0.0594,0.133,0.0512,0.123,0.0246
10,0.196,0.722,0.128,0.554,0.0554
15,0.490,2.355,0.256,1.485,0.0990
20,0.999,5.978,0.461,3.241,0.162
25,1.768,12.78,0.761,6.253,0.250
30,2.794,24.13,1.172,11.04,0.368
35,3.998,40.97,1.689,18.15,0.519
40,5.388,64.40,2.313,28.11,0.703
45,6.809,94.90,3.030,41.43,0.921
50,8.190,132.4,3.819,58.53,1.171
60,10.724,227.3,5.541,105.2,1.753
70,12.921,345.8,7.364,169.7,2.424
80,14.803,484.6,9.215,252.6,3.157
90,16.411,640.9,11.054,353.9,3.933
100,17.784,812.1,12.856,473.5,4.735
110,18.949,995.9,14.607,610.9,5.554
120,19.926,1190,16.299,765.5,6.379
130,20.746,1394,17.927,936.7,7.205
140,21.443,1605,19.491,1124,8.027
150,22.043,1822,20.991,1326,8.842
160,22.561,2046,22.431,1543,9.646
170,23.012,2273,23.813,1775,10.439
180,23.406,2506,25.139,2020,11.219
190,23.752,2741,26.414,2277,11.986
200,24.059,2980,27.641,2548,12.738
210,24.334,3222,28.821,2830,13.476
220,24.582,3467,29.959,3124,14.200
230,24.806,3714,31.057,3429,14.909
240,25.007,3963,32.117,3745,15.604
250,25.189,4214,33.141,4071,16.285
260,25.352,4467,34.133,4408,16.952
270,25.499,4721,35.092,4754,17.607
280,25.629,4977,36.022,5109,18.248
290,25.751,5234,36.923,5474,18.876
298.15,25.845,5444,37.638,5778,19.379
''' ),
}

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

exfor = [ '31092002', '11926003', '11926004', '21143002', '30828003' ]

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Pd_sg225.ncmat' )
    fetch.cod_cif( p, 9008478, note = 'Wyckoff 1963 (AMCSD 0011155), used' )
    fetch.cod_cif( p, 9009820, note = 'Ellner 1981' )
    fetch.cod_cif( p, 9012962, note = 'Owen and Yates 1933, 18C, in kX' )
    fetch.mp_cif( p, 2, note = 'DFT' )
    fetch.exfor( p, exfor )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
