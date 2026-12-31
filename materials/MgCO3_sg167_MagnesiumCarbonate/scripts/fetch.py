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


# Fetches the input files: the data file as it is in NCrystal, CIF files of
# the structures compared (with the measured displacements of Maslen et al.
# 1995, Markgraf and Reeder 1985 at five temperatures and Oh et al. 1973),
# the phonons of phonondb and of the Materials Project, the NIST-JANAF
# tables of MgO and CO2 (for the decomposition temperature), and values
# from tables of publications: heat capacities and entropies, elastic
# constants. EXFOR has no cross sections of MgCO3 and NIST-JANAF no table
# of it (see README.md).

from ncdataprep import fetch

# Values of the tables (independent transcriptions from the page images,
# checked against them, rows sorted by temperature).
HEMINGWAY = """\
5,0.001,0.0004
10,0.011,0.003
15,0.049,0.013
20,0.169,0.040
25,0.413,0.102
30,0.795,0.208
35,1.359,0.370
40,2.126,0.599
45,3.176,0.908
50,4.436,1.306
60,7.695,2.391
70,11.61,3.864
80,15.88,5.690
90,20.28,7.814
100,24.63,10.18
110,28.83,12.72
120,32.82,15.40
130,36.59,18.18
140,40.14,21.02
150,43.47,23.91
160,46.59,26.82
170,49.52,29.73
180,52.28,32.64
190,54.89,35.53
200,57.35,38.41
210,59.66,41.27
220,61.84,44.09
230,63.93,46.89
240,65.97,49.65
250,67.97,52.39
260,69.88,55.09
270,71.66,57.76
273.15,72.19,58.60
280,73.30,60.40
290,74.85,63.00
298.15,76.09,65.09
300,76.37,65.56
310,77.90,68.09
320,79.40,70.59
330,80.84,73.05
340,82.21,75.49
350,83.55,77.89
360,84.84,80.26
370,86.12,82.60
380,87.37,84.92
"""
ROBIE1994 = """\
25,0.393,0.061
30,0.764,0.162
35,1.37,0.322
40,2.21,0.557
45,3.30,0.878
50,4.61,1.29
60,7.86,2.41
70,11.73,3.90
80,15.95,5.74
90,20.31,7.87
100,24.65,10.24
110,28.85,12.79
120,32.85,15.47
130,36.62,18.25
140,40.15,21.09
150,43.46,23.98
160,46.54,26.88
170,49.44,29.79
180,52.16,32.70
190,54.72,35.59
200,57.15,38.45
210,59.43,41.30
220,61.60,44.11
230,63.66,46.90
240,65.63,49.65
250,67.52,52.37
260,69.33,55.05
270,71.09,57.70
273.15,71.63,58.53
280,72.78,60.32
290,74.42,62.90
298.15,75.71,64.98
300,76.00,65.45
310,77.54,67.97
320,79.05,70.45
330,80.53,72.91
340,82.00,75.33
"""
ROBIE1995 = """\
298.15,76.09,65.09,-1029.5
300,76.44,65.56,-1029.0
400,90.57,89.67,-1000.9
500,99.92,110.94,-973.0
600,107.38,129.83,-945.3
700,113.96,146.89,-917.9
800,120.06,162.51,-890.7
900,125.88,176.98,-863.7
1000,131.54,190.54,-836.3
"""
SANCHEZVALLE = """\
C11,262,2
C33,157,2
C44,58.4,0.5
C12,75.5,2.0
C13,61,1
C14,19.8,0.3
density,3.034,0.005
"""

# Values transcribed from tables of publications (see README.md).

# B. S. Hemingway, R. A. Robie, J. R. Fisher and W. H. Wilson, U.S. Geol.
# Survey J. Research 5 (1977) 797, Table 6 (p. 805): smoothed molar heat
# capacity and entropy of synthetic magnesite.
hemingway = """\
# B. S. Hemingway, R. A. Robie, J. R. Fisher and W. H. Wilson, J. Research
# U.S. Geol. Survey 5 (1977) 797, Table 6 (p. 805): smoothed molar heat
# capacity Cp and entropy S (J/(K mol MgCO3)) of synthetic magnesite
# (adiabatic calorimetry from 13 to 380K, extrapolated below). The text
# gives S(298.15K) = 65.09 +- 0.13 J/(K mol).
T_K,Cp,S
""" + HEMINGWAY

# R. A. Robie and B. S. Hemingway, U.S. Geol. Survey Open-File Report 94-223
# (1994), Table 5 (p. 11): smoothed molar heat capacity and entropy of
# natural magnesite from Brazil, corrected to MgCO3.
robie1994 = """\
# R. A. Robie and B. S. Hemingway, U.S. Geol. Survey Open-File Report 94-223
# (1994), Table 5 (p. 11): smoothed molar heat capacity Cp and entropy S
# (J/(K mol MgCO3)) of natural magnesite crystals from Brazil
# ((Mg0.991Fe0.005Ca0.003Mn0.001)CO3), corrected to MgCO3.
T_K,Cp,S
""" + ROBIE1994

# R. A. Robie and B. S. Hemingway, U.S. Geol. Survey Bulletin 2131 (1995),
# p. 271, magnesite.
robie1995 = """\
# R. A. Robie and B. S. Hemingway, U.S. Geol. Survey Bulletin 2131 (1995),
# p. 271, magnesite: Cp and S (J/(K mol MgCO3)) and the Gibbs energy of
# formation from the elements DfG (kJ/mol).
T_K,Cp,S,DfG_kJ
""" + ROBIE1995

# C. Sanchez-Valle, S. Ghosh and A. D. Rosa, Geophys. Res. Lett. 38 (2011)
# L24315, Table 1, column Sid0 (magnesite from Brumado, Brazil).
sanchezvalle = """\
# C. Sanchez-Valle, S. Ghosh and A. D. Rosa, Geophys. Res. Lett. 38 (2011)
# L24315, Table 1 (p. 2 of the article), column Sid0: elastic constants
# (GPa, with their uncertainties) of magnesite from Brumado (Brazil) by
# Brillouin spectroscopy at room conditions, and the density (g/cm3). C14
# as printed, for the obverse setting of the publication.
quantity,value,uncertainty
""" + SANCHEZVALLE

# S. A. Markgraf and R. J. Reeder, Am. Mineral. 70 (1985) 590.
markgraf1 = """\
# S. A. Markgraf and R. J. Reeder, Am. Mineral. 70 (1985) 590, Table 1 (p.
# 591), magnesite rows (the calcite rows are left out): cell a, c (Aa) and
# V (Aa^3) of a natural single crystal from Brumado
# (Mg0.984Mn0.008Fe0.007Ca0.001CO3) at T (C), with the errors printed.
""" + """mineral,T_C,a,a_sd,c,c_sd,V,V_sd,unsure
Magnesite,24,4.635,0.002,15.019,0.003,279.3,0.2,0
Magnesite,200,4.639,0.002,15.065,0.003,280.7,0.2,0
Magnesite,300,4.642,0.002,15.096,0.003,281.6,0.2,0
Magnesite,400,4.646,0.001,15.139,0.002,282.9,0.1,0
Magnesite,500,4.650,0.001,15.186,0.002,284.3,0.1,0
"""

markgraf4 = """\
# S. A. Markgraf and R. J. Reeder, Am. Mineral. 70 (1985) 590, Table 4 (p.
# 593), magnesite block: x of O and the anisotropic displacement factors
# beta_ij of the anisotropic refinements at T (C), with the errors printed
# (the columns of the rigid-body refinements are left out). The values
# are dimensionless beta_ij (exp(-(beta11 h^2 + ... + 2 beta23 kl))),
# although the caption says Aa^2. beta12 and beta13 are not printed (fixed
# by symmetry), nor beta22 of Mg and C (= beta11). Printed oddities: C
# b11 at 500 C is 0.01360(6), with an error ten times smaller than the
# others (probably 0.0136(6), unsure = 1), and in the rigid-body columns
# Mg b11 at 200 C is 0.0027(3) (its anisotropic value 0.0087(3) and the
# neighbours suggest 0.0087).
""" + """T_C,atom,x_O,x_O_sd,b11,b11_sd,b22,b22_sd,b33,b33_sd,b23,b23_sd,unsure
24,C,,,0.0071,0.0005,,,0.0005,0.0001,,,0
24,O,0.2778,0.0002,0.0058,0.0004,0.0091,0.0004,0.00082,0.00004,-0.0003,0.0001,0
24,Mg,,,0.0059,0.0003,,,0.00056,0.00003,,,0
200,C,,,0.0089,0.0005,,,0.00065,0.00006,,,0
200,O,0.2775,0.0002,0.0081,0.0004,0.0121,0.0004,0.00109,0.00004,-0.0004,0.0001,0
200,Mg,,,0.0087,0.0003,,,0.00080,0.00003,,,0
300,C,,,0.0104,0.0005,,,0.00076,0.00006,,,0
300,O,0.2772,0.0002,0.0097,0.0004,0.0144,0.0004,0.00132,0.00003,-0.0006,0.0001,0
300,Mg,,,0.0107,0.0003,,,0.00099,0.00003,,,0
400,C,,,0.0121,0.0005,,,0.00090,0.00006,,,0
400,O,0.2767,0.0002,0.0122,0.0004,0.0175,0.0005,0.00160,0.00004,-0.0007,0.0001,0
400,Mg,,,0.0134,0.0003,,,0.00120,0.00003,,,0
500,C,,,0.01360,0.00006,,,0.00118,0.00007,,,1
500,O,0.2764,0.0002,0.0138,0.0004,0.0202,0.0006,0.00202,0.00005,-0.0008,0.0001,0
500,Mg,,,0.0158,0.0004,,,0.00154,0.00002,,,0
"""

mar = ( 'S. A. Markgraf and R. J. Reeder, Am. Mineral. 70 (1985) 590', None,
        'https://www.minsocam.org/ammin/AM70/AM70_590.pdf' )

TABLES = {
    'hemingway1977_table6.csv' : (
        hemingway, 'B. S. Hemingway, R. A. Robie, J. R. Fisher and W. H.'
        ' Wilson, J. Research U.S. Geol. Survey 5 (1977) 797', None,
        'https://pubs.usgs.gov/journal/1977/vol5issue6/report.pdf' ),
    'robie1994_table5.csv' : (
        robie1994, 'R. A. Robie and B. S. Hemingway, U.S. Geol. Survey'
        ' Open-File Report 94-223 (1994)', '10.3133/ofr94223', None ),
    'robie1995_magnesite.csv' : (
        robie1995, 'R. A. Robie and B. S. Hemingway, U.S. Geol. Survey'
        ' Bulletin 2131 (1995)', '10.3133/b2131', None ),
    'sanchezvalle2011_table1.csv' : (
        sanchezvalle, 'C. Sanchez-Valle, S. Ghosh and A. D. Rosa, Geophys.'
        ' Res. Lett. 38 (2011) L24315', '10.1029/2011GL049981', None ),
    'markgraf1985_table1.csv' : ( markgraf1, *mar ),
    'markgraf1985_table4.csv' : ( markgraf4, *mar ) }

def tables( p ):
    for fn, ( text, origin, doi, url ) in TABLES.items():
        p.add( fn, origin = origin, url = url or f'https://doi.org/{doi}',
               **( { 'doi' : doi } if doi else {} ),
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgCO3_sg167_MagnesiumCarbonate.ncmat' )
    fetch.cod_cif( p, 9007692, note = ( 'Maslen et al. 1995, synchrotron'
                                        ' X-ray at 295K, cited by the data'
                                        ' file (c=15.002, the paper has'
                                        ' 15.007)' ) )
    fetch.cod_cif( p, 2101057, note = ( 'Maslen et al. 1993, X-ray,'
                                        ' compared' ) )
    for codid, t in ( ( 9000971, 297 ), ( 9000972, 473 ), ( 9000973, 573 ),
                      ( 9000974, 673 ), ( 9000975, 773 ) ):
        fetch.cod_cif( p, codid, note = ( 'Markgraf and Reeder 1985, X-ray'
                                          f' single crystal at {t}K' ) )
    fetch.cod_cif( p, 9000380, note = 'Oh et al. 1973, X-ray, compared' )
    fetch.cod_cif( p, 9000096, note = 'Graf 1961, compared' )
    fetch.cod_cif( p, 9001849, note = 'Ross 1997, at 0 GPa, compared' )
    fetch.cod_cif( p, 9010210, note = 'Bromiley et al. 2007, compared' )
    fetch.mp_cif( p, 5348, note = 'DFT, compared' )
    fetch.phonondb( p, 5348, '461961af-f73e-4665-9e6e-2c17a2b0bb4b' )
    fetch.mp_force_constants( p, 5348, note = 'pheasy' )
    fetch.mp_born( p, 5348 )
    fetch.janaf( p, 'Mg-008', note = 'MgO (crystal), for the decomposition'
                 ' temperature of MgCO3' )
    fetch.janaf( p, 'C-095', note = 'CO2 (gas), for the decomposition'
                 ' temperature of MgCO3' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
