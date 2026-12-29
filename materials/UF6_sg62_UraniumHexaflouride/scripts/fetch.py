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

# Fetches the input files: the data file as it is in NCrystal, the CIF files
# of the three UF6 structures in COD (Levy et al. 1976, single crystal
# neutron at 293K, used, Taylor and Wilson 1975, neutron powder at 293K, and
# Levy et al. 1983, neutron powder at 77K) and of the Materials Project, the
# phonons of phonondb, the vibrational frequencies of the UF6 molecule (NIST
# Chemistry WebBook), and EXFOR data of natural uranium (no total cross
# sections of UF6 are in EXFOR) as a check of the element data. Also writes
# the tables transcribed from publications, with their provenance.

import html
import json
import re

from ncdataprep import fetch

levy1976 = """\
# Levy, Taylor and Wilson, J. Chem. Soc. Dalton Trans. 1976, 219, Table 3
# (p. 221): positional and thermal parameters (x 1e4) of UF6 at 293K, from
# single crystal neutron diffraction, as printed (spaces between digit
# groups, uncertainties of the last digits in parentheses, none printed
# for the values fixed by the mirror plane).
# Columns: atom, x, y, z, b11, b22, b33, b12, b13, b23.
atom,x,y,z,b11,b22,b33,b12,b13,b23
U,1 295(2),2 500,0 799(4),72(2),87(4),248(7),0,-4(4),0
F(1),0 126(4),2 500,-2 289(7),111(5),153(9),330(15),0,-51(7),0
F(2),2 471(4),2 500,3 895(7),101(5),153(8),308(14),0,-48(6),0
F(3),0 143(3),0 947(4),2 378(5),110(3),121(6),389(11),-28(3),22(5),25(6)
F(4),2 443(3),0 937(4),-0 760(5),117(4),125(6),433(11),30(3),33(5),-33(6)
"""

levy1976_t6 = """\
# Levy, Taylor and Wilson, J. Chem. Soc. Dalton Trans. 1976, 219, Table 6
# (p. 223): principal axes R1-R3 of the vibration ellipsoids, their angles
# with a, b and c (deg), the rms displacement along them (Aa) and B_i =
# 8 pi^2 u_i^2 (Aa^2), uncertainties (units of the last digit) in the
# columns after each value. The angles belong to a site equivalent to that
# of Table 3 (they match the betas of Table 3 with b12 and b13 negated),
# the amplitudes are those of the betas of Table 3.
atom,axis,ang_a,ang_a_err,ang_b,ang_b_err,ang_c,ang_c_err,rms,rms_err,B,B_err
U,R1,63,13,90,,153,13,0.183,4,2.65,6
U,R2,90,,0,,90,,0.188,8,2.79,12
U,R3,26,30,90,,64,30,0.190,5,2.85,8
F(1),R1,55,3,90,,145,3,0.190,4,2.85,6
F(1),R2,90,,0,,90,,0.250,6,4.94,12
F(1),R3,35,3,90,,55,3,0.254,4,5.10,8
F(2),R1,54,3,90,,144,3,0.182,4,2.62,6
F(2),R2,144,3,90,,126,3,0.244,5,4.70,10
F(2),R3,90,,0,,90,,0.250,6,4.94,12
F(3),R1,55,3,135,3,66,3,0.188,4,2.79,6
F(3),R2,101,8,68,6,25,3,0.239,3,4.51,6
F(3),R3,38,5,53,6,95,8,0.254,4,5.10,8
F(4),R1,125,2,135,3,115,3,0.188,4,2.79,6
F(4),R2,94,10,56,7,146,8,0.253,3,5.06,6
F(4),R3,35,3,116,9,111,13,0.264,3,5.51,6
"""

levy1983 = """\
# Levy, Taylor and Waugh, J. Fluorine Chem. 23 (1983) 29, Table 4(b)
# (p. 32): isotropic Debye-Waller factors B (Aa^2) of UF6 at 77K, from
# neutron powder diffraction (profile refinement, preferred orientation
# corrected), metal and fluorine, one B for all F sites (77K from the
# caption of Table 4).
# Columns: compound, B of the metal, B of F.
compound,B_M,B_F
UF6,1.53(14),2.02(13)
"""

brickwedde1948 = """\
# Brickwedde, Hoge and Scott, J. Chem. Phys. 16 (1948) 429, Table III
# (p. 435): thermodynamic properties of UF6, the heat capacity Csat of the
# condensed phase in equilibrium with its saturated vapour (vapour
# corrections of Table I applied), enthalpy and entropy from 0K, in
# international joules (1/4.1833 cal) per mol. The solid up to the triple
# point (337.212K), measured from 14K, extrapolated below by the authors
# (no rows printed between 0 and 20K). Thousands separators removed.
# Csat(215K) = 141.31 is as printed (smoother would be about 141.6, but
# H-H0 agrees with the printed value).
# Columns: T (K), Csat (J/(K mol)), H-H0 (J/mol), S-S0 (J/(K mol)),
# T(S-S0) (J/mol).
T_K,csat_J_per_K_mol,h_J_per_mol,s_J_per_K_mol,ts_J_per_mol
0,0,0,0,0
20,17.00,117.1,8.2,164
25,23.14,217.6,12.7,318
30,28.95,347.9,17.4,522
35,34.59,506.8,22.3,780
40,40.31,694.0,27.3,1092
45,46.01,909.8,32.3,1454
50,51.62,1154,37.5,1875
55,57.13,1426,42.7,2348
60,62.33,1725,47.9,2874
65,67.23,2049,53.1,3452
70,71.80,2396,58.2,4074
75,76.24,2767,63.3,4748
80,80.32,3158,68.4,5472
85,84.24,3570,73.4,6239
90,87.80,4000,78.3,7047
95,91.03,4447,83.1,7894
100,94.07,4910,87.8,8780
105,96.92,5388,92.5,9712
110,99.65,5879,97.1,10681
115,102.34,6384,101.6,11684
120,104.91,6902,106.0,12720
125,107.35,7433,110.3,13788
130,109.73,7976,114.6,14898
135,112.00,8530,118.8,16038
140,114.20,9096,122.9,17206
145,116.28,9672,126.9,18400
150,118.39,10258,130.9,19635
155,120.38,10855,134.8,20894
160,122.33,11462,138.7,22192
165,124.27,12079,142.4,23496
170,126.14,12705,146.2,24854
175,128.00,13340,149.9,26232
180,129.80,13985,153.5,27630
185,131.45,14638,157.1,29064
190,133.31,15299,160.6,30514
195,134.98,15970,164.1,32000
200,136.60,16649,167.5,33500
205,138.24,17336,170.9,35034
210,139.96,18032,174.3,36603
215,141.31,18735,177.6,38184
220,143.17,19446,180.9,39798
225,144.73,20165,184.1,41422
230,146.26,20893,187.3,43079
235,147.82,21628,190.4,44744
240,149.36,22371,193.6,46464
245,150.89,23122,196.7,48192
250,152.40,23880,199.7,49925
255,153.88,24646,202.8,51714
260,155.38,25419,205.8,53508
265,156.86,26199,208.7,55306
270,158.37,26987,211.7,57159
273.16,159.32,27490,213.5,58320
275,159.87,27783,214.6,59015
280,161.30,28586,217.5,60900
285,162.72,29396,220.4,62814
290,164.15,30214,223.2,64728
295,165.71,31039,226.0,66670
298.16,166.75,31565,227.8,67921
300,167.35,31871,228.8,68640
305,169.10,32714,231.6,70638
310,170.96,33564,234.4,72664
315,172.88,34424,237.1,74686
320,174.85,35295,239.9,76768
325,176.82,36176,242.6,78845
330,178.93,37066,245.3,80949
335,181.01,37969,248.0,83080
337.212,181.92,38371,249.2,84033
"""

bernstein1977 = """\
# Bernstein and Meredith, Chem. Phys. 24 (1977) 289, Table 4 (p. 293): Raman
# spectrum of a neat UF6 crystal at 77K, Stokes shifts (cm^-1), widths
# (FWHH, cm^-1, where given) and assignments as printed (nu for the Greek
# letter, an assignment against a brace repeated on each line of it, empty
# where none is printed, as for 197.18 and 229.64 just outside the braces).
# Columns: Stokes shift, FWHH, assignment.
shift_invcm,fwhh_invcm,assignment
28.4,,phonons
34.6,,phonons
47.0,,phonons
72.5,,phonons
77.8,,phonons
89.8,,phonons
103.2,,phonons
145.82,1.9,nu6
149.03,2.4,nu6
155.27,2.2,nu6
163.25,2.8,nu6
175.33,2.1,nu4
185.83,1.4,nu4
191.64,1.2,nu4
197.18,,
206.73,1.3,nu5
211.22,1.1,nu5
215.65,1.6,nu5
226.12,1.8,nu5
229.64,,
308.4,22,2nu6
335.7,,nu4+nu6
374.8,41,"2nu4, nu5+nu6"
399.6,,nu4+nu5
426.0,36,2nu5
452.3,36,2nu5
470.0,,
491.8,,
510.80,0.4,nu2
516.89,0.35,nu2
518.29,0.4,nu2
534.36,0.5,nu2
586.39,,nu3
590.06,,nu3
608.43,,nu3
610.74,,nu3
649.08,,nu3
663.96,0.5,nu1
700.3,,
718.2,,nu2+nu5
752.1,,nu1 (ReF6)?
819.4,29,nu1+nu6
870.15,,nu1+nu5
877.12,,nu1+nu5
887.37,,nu1+nu5
1035.97,54,2nu2
1181.47,30,"nu1+nu2, 2nu3"
1327.96,1.6,2nu1
"""

def tables( p ):
    # The tables above, with their provenance.
    for fn, text, ref, doi in (
            ( 'levy1976_table3.csv', levy1976, 'J. H. Levy, J. C. Taylor and'
              ' P. W. Wilson, J. Chem. Soc. Dalton Trans. 1976, 219',
              '10.1039/DT9760000219' ),
            ( 'levy1976_table6.csv', levy1976_t6, 'J. H. Levy, J. C. Taylor'
              ' and P. W. Wilson, J. Chem. Soc. Dalton Trans. 1976, 219',
              '10.1039/DT9760000219' ),
            ( 'levy1983_table4b.csv', levy1983, 'J. H. Levy, J. C. Taylor and'
              ' A. B. Waugh, J. Fluorine Chem. 23 (1983) 29',
              '10.1016/S0022-1139(00)81276-2' ),
            ( 'brickwedde1948_table3.csv', brickwedde1948, 'F. G.'
              ' Brickwedde, H. J. Hoge and R. B. Scott, J. Chem. Phys. 16'
              ' (1948) 429', '10.1063/1.1746914' ),
            ( 'bernstein1977_table4.csv', bernstein1977, 'E. R. Bernstein'
              ' and G. R. Meredith, Chem. Phys. 24 (1977) 289',
              '10.1016/0301-0104(77)85089-1' ) ):
        p.add( fn, origin = ref, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def webbook( p ):
    # The fundamental frequencies (cm^-1) of the UF6 molecule selected by
    # Shimanouchi (1972), from the NIST Chemistry WebBook, with their
    # symmetry species and ratings.
    url = 'https://webbook.nist.gov/cgi/cbook.cgi?ID=C7783815&Mask=800'
    t = html.unescape( re.sub( r'<[^>]+>', ' ',
                               fetch.download( url ).decode() ) )
    t = re.sub( r'\s+', ' ', t )
    rows = re.findall( r'\b([aef]) ?([12]?) ?([gu]) (\d) (Sym str|Deg str|'
                       r'Deg deform) (\d+) ([A-E])', t )
    modes = [ { 'mode' : f'nu{n}', 'species' : f'{s}{i}{g}',
                'degeneracy' : { 'a' : 1, 'e' : 2, 'f' : 3 }[s],
                'type' : kind, 'wavenumber_invcm' : int( v ),
                'rating' : r } for s, i, g, n, kind, v, r in rows ]
    if [ m['mode'] for m in modes ] != [ f'nu{i}' for i in range( 1, 7 ) ]:
        raise SystemExit( f'unexpected contents of {url}: {modes}' )
    p.add( 'webbook_uf6_vibrations.json', origin = (
        'NIST Chemistry WebBook (NIST Standard Reference Database 69),'
        ' vibrational energy levels of UF6 compiled by T. Shimanouchi,'
        ' Tables of Molecular Vibrational Frequencies Consolidated Volume I,'
        ' National Bureau of Standards (1972)' ), url = url,
           terms = 'publication-values',
           note = ( 'selected fundamental frequencies of the gas molecule;'
                    ' ratings B: 1-3, C: 3-6, E: 15-30 cm^-1 uncertainty' )
          ).write_text( json.dumps( modes, indent = 1 ) + '\n' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'UF6_sg62_UraniumHexaflouride.ncmat' )
    fetch.cod_cif( p, 1008004, note = ( 'Levy et al. 1976, single crystal'
                                        ' neutron diffraction at 293K, the'
                                        ' structure of the data file' ) )
    fetch.cod_cif( p, 1522029, note = ( 'Taylor and Wilson 1975, neutron'
                                        ' powder at 293K, compared' ) )
    fetch.cod_cif( p, 1008211, note = ( 'Levy et al. 1983, neutron powder'
                                        ' at 77K, compared' ) )
    fetch.mp_cif( p, 2275, note = 'DFT' )
    fetch.phonondb( p, 2275, '40b2b146-d7c4-4e4a-ae1c-9ab536c801a4',
                    note = 'PBEsol, compared' )
    fetch.exfor( p, [ '21070003', '12386002', '30636002' ],
                 note = 'natural uranium, check of the element data' )
    webbook( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
