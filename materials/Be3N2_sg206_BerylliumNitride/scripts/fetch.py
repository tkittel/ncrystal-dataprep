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
# of the structure (COD 7222775, Reckeweg et al. 2003, and Materials Project
# mp-18337), the phonons of phonondb and the force constants of the
# Materials Project (VDOS candidates and uij), the NIST-JANAF table of
# Be3N2, and EXFOR total cross sections of N2 gas and Be metal (checks of the
# element data: EXFOR has no data of Be3N2 below 0.1 MeV). Also records the
# tables transcribed from publications, placed in input/ by hand, and writes
# those in TABLES.

from ncdataprep import fetch

# Tables transcribed from publications (two independent transcriptions,
# checked against the page), each with the DOI of the publication.
TABLES = {
    'justice1969_table1.csv' : ( '10.1021/je60042a033', (
        'B. H. Justice, J. Chem. Eng. Data 14 (1969) 384' ), '''\
# Justice, J. Chem. Eng. Data 14 (1969) 384, Table I (p. 385): heat capacity
# Cp of alpha-Be3N2 (cal/(K mol), 1 cal = 4.1840 J, per mol of Be3N2 of
# 55.0500 g) measured by adiabatic calorimetry, in chronological order, in
# three series (series as in the printed sub-headings, the top of the right
# column continuing series II). Sample of 96.7% Be3N2, 2.7% BeO, 0.2% Be,
# 0.1% C and 0.3% Fe (p. 384), corrected for these impurities (3.5(5)% of
# the heat capacity, p. 385). Scatter within 0.5% above 100 K, rising to 20%
# at 25 K (p. 386).
series,T_K,Cp_cal_per_K_mol
I,156.18,5.00
I,165.39,5.71
I,174.92,6.46
I,183.97,7.24
I,192.63,7.86
I,201.61,8.59
I,211.54,9.37
I,221.72,10.16
I,241.49,11.62
I,251.75,12.31
I,261.69,13.02
I,271.36,13.63
I,280.76,14.27
I,289.94,14.85
I,298.92,15.43
I,307.70,15.89
II,25.29,0.006
II,28.11,0.017
II,30.90,0.020
II,33.91,0.043
II,37.26,0.050
II,40.97,0.064
II,44.97,0.129
II,49.43,0.156
II,54.25,0.203
II,59.52,0.255
II,65.32,0.359
II,71.87,0.481
II,79.12,0.667
II,87.27,0.954
II,95.77,1.28
II,104.73,1.67
II,114.10,2.18
II,122.88,2.71
II,131.04,3.24
II,139.90,3.86
II,149.43,4.52
II,158.38,5.21
II,166.87,5.85
II,174.96,6.47
II,182.71,7.10
II,190.17,7.72
II,197.37,8.25
II,204.77,8.85
II,213.75,9.57
II,223.80,10.34
II,244.51,11.85
II,254.66,12.57
II,264.50,13.23
II,274.06,13.83
II,283.38,14.46
II,292.49,15.07
II,301.40,15.58
II,310.11,16.09
III,26.69,0.012
III,29.16,0.016
III,32.02,0.022
III,35.44,0.058
III,39.12,0.076
III,42.88,0.109
III,47.12,0.130
III,52.20,0.179
III,57.71,0.235
III,63.57,0.336
III,70.08,0.443
III,77.21,0.602
III,85.22,0.886
III,93.97,1.21
III,103.22,1.61
III,112.63,2.11
III,121.57,2.63
III,129.87,3.18
III,138.26,3.75
III,146.78,4.37
III,154.82,4.95
III,162.48,5.54
III,169.79,6.10
III,176.82,6.62
III,183.59,7.21
III,190.14,7.73
III,198.21,8.34
III,208.36,9.18
III,218.73,9.97
III,238.28,11.45
III,248.15,12.11
III,258.29,12.83
III,268.13,13.49
III,277.70,14.10
III,287.04,14.68
III,296.17,15.29
III,305.10,15.78
''' ),
    'justice1969_table2.csv' : ( '10.1021/je60042a033', (
        'B. H. Justice, J. Chem. Eng. Data 14 (1969) 384' ), '''\
# Justice, J. Chem. Eng. Data 14 (1969) 384, Table II (p. 385): smoothed
# thermodynamic functions of alpha-Be3N2 per mol of Be3N2 (55.0500 g), in
# cal, mol and K (1 cal = 4.1840 J): Cp, S, H-H0 and -(G-H0)/T. The values
# at 25 K are printed in parentheses (from a Debye T^3 extrapolation below
# 25 K, no coefficient given, p. 386): extrapolated = 1. S(298.15 K) =
# 8.17(10) cal/(K mol), functions not better than 1% (p. 386). Units: Cp,
# S and -(G-H0)/T in cal/(K mol), H-H0 in cal/mol.
T_K,Cp,S,H_minus_H0,minus_G_minus_H0_over_T,extrapolated
25,0.009,0.003,0.056,0.001,1
30,0.020,0.005,0.118,0.001,0
35,0.043,0.010,0.269,0.002,0
40,0.078,0.018,0.567,0.003,0
45,0.116,0.029,1.059,0.006,0
50,0.154,0.043,1.722,0.009,0
60,0.267,0.080,3.781,0.017,0
70,0.444,0.134,7.274,0.030,0
80,0.699,0.209,12.919,0.047,0
90,1.039,0.310,21.539,0.071,0
100,1.463,0.441,33.981,0.101,0
110,1.966,0.603,51.06,0.139,0
120,2.540,0.798,73.54,0.186,0
130,3.175,1.026,102.07,0.241,0
140,3.861,1.287,137.22,0.306,0
150,4.587,1.577,179.43,0.381,0
160,5.342,1.897,229.05,0.466,0
170,6.119,2.245,286.34,0.560,0
180,6.907,2.617,351.47,0.664,0
190,7.700,3.011,424.50,0.777,0
200,8.492,3.426,505.5,0.899,0
210,9.278,3.860,594.3,1.030,0
220,10.051,4.309,691.0,1.168,0
230,10.809,4.773,795.3,1.315,0
240,11.548,5.249,907.1,1.469,0
250,12.265,5.735,1026.2,1.630,0
260,12.958,6.229,1152.3,1.797,0
270,13.626,6.731,1285.2,1.971,0
273.15,13.832,6.890,1328.5,2.026,0
280,14.271,7.238,1424.8,2.150,0
290,14.895,7.750,1570.6,2.334,0
298.15,15.39,8.170,1694.0,2.488,0
300,15.50,8.265,1722.6,2.523,0
310,16.11,8.783,1880.7,2.717,0
''' ) }


def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def transcribed( p ):
    # Tables transcribed from publications (independent transcriptions,
    # checked against the page), placed in input/ by hand.
    for fn, origin, doi, what in (
            ( 'furukawa1970_table4.csv', 'G. T. Furukawa and M. L. Reilly, '
              'J. Res. Natl. Bur. Stand. 74A (1970) 617',
              '10.6028/jres.074A.049', 'Table 4' ),
            ( 'reckeweg2003_table2.csv', 'O. Reckeweg, C. Lind, A. Simon '
              'and F. J. DiSalvo, Z. Naturforsch. B 58 (2003) 159',
              '10.1515/znb-2003-0124', 'Table 2' ) ):
        f = p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
                   doi = doi, terms = 'publication-values',
                   note = f'values transcribed from {what}' )
        if not f.exists():
            raise SystemExit( f'missing transcription {f}' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Be3N2_sg206_BerylliumNitride.ncmat' )
    fetch.cod_cif( p, 7222775, note = ( 'Reckeweg et al. 2003, X-ray powder '
                                        'at 293K, the structure of the data '
                                        'file' ) )
    fetch.mp_cif( p, 18337, note = 'DFT' )
    fetch.phonondb( p, 18337, '0d487846-2d76-4a7e-8dfa-a44dac59b913' )
    fetch.mp_force_constants( p, 18337, note = ( 'DFT (VASP, pheasy), at '
                                                 'its relaxed cell, VDOS '
                                                 'candidate' ) )
    fetch.mp_born( p, 18337 )
    fetch.janaf( p, 'Be-061', note = 'Be3N2 (cr), alpha phase' )
    fetch.exfor( p, [ '11150004' ], note = 'Melkonian 1949, N2 gas' )
    fetch.exfor( p, [ '13728002' ], note = 'Harvey et al. 1991, N2 gas' )
    fetch.exfor( p, [ '13733002' ], note = 'Harvey et al., Be metal' )
    transcribed( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
