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


# Fetches the input files: the data file as it was, the CIF files of the
# structure (COD) and of the Materials Project entry, the total cross
# sections of Th metal shown on the validation page (EXFOR), and the phonon
# frequencies and force constants of Reese et al. 1973 (tables). The note
# materialsproject.md was written by a search across materials and is kept
# with its entry.

from ncdataprep import fetch

# Values transcribed from tables of a publication (two independent
# transcriptions from the page images, compared and checked against them).

REESE = ( 'R. A. Reese, S. K. Sinha and D. T. Peterson, Phys. Rev. B 8 (1973)'
          ' 1332', '10.1103/PhysRevB.8.1332', None )

reese1 = ( """\
# R. A. Reese, S. K. Sinha, D. T. Peterson, 'Phonon spectrum of thorium',
# Phys. Rev. B 8, 1332 (1973)
# Table I: Normal-mode frequencies (in THz) for the symmetry branches in
# thorium at room temperature. Printed p. 1333, PDF p. 2.
# Sample: Th single crystal c. 1 cm diam x 2.0 cm, strain-annealed; typical
# impurities O 80, C 55, N 30 ppm. Room temperature (Fig. 1 says 296 K).
# Triple-axis, constant Q.
# Blocks transcribed branch by branch (T1, T2, L of (0,z,z); (0,0,z) L, T;
# (z,z,z) L, T; (0,z,1) Lambda, Pi'); z = zeta. Error = printed +/- (0.015
# THz estimate or statistical error).
"""
         'branch,zeta,nu (THz),error (THz),unsure\n'
         """"(0,z,z)T1",0.1,0.377,0.015,0
"(0,z,z)T1",0.2,0.657,0.015,0
"(0,z,z)T1",0.3,0.998,0.015,0
"(0,z,z)T1",0.35,1.168,0.015,0
"(0,z,z)T1",0.4,1.302,0.015,0
"(0,z,z)T1",0.45,1.407,0.015,0
"(0,z,z)T1",0.50,1.500,0.015,0
"(0,z,z)T1",0.55,1.558,0.015,0
"(0,z,z)T1",0.6,1.631,0.015,0
"(0,z,z)T1",0.65,1.720,0.015,0
"(0,z,z)T1",0.7,1.808,0.015,0
"(0,z,z)T1",0.75,1.883,0.015,0
"(0,z,z)T1",0.80,2.002,0.015,0
"(0,z,z)T1",0.85,2.113,0.015,0
"(0,z,z)T1",0.9,2.202,0.015,0
"(0,z,z)T1",0.95,2.246,0.015,0
"(0,z,z)T1",1.0,2.259,0.015,0
"(0,z,z)T2",0.1,0.545,0.015,0
"(0,z,z)T2",0.2,1.071,0.015,0
"(0,z,z)T2",0.3,1.553,0.015,0
"(0,z,z)T2",0.35,1.744,0.015,0
"(0,z,z)T2",0.40,1.934,0.015,0
"(0,z,z)T2",0.45,2.080,0.015,0
"(0,z,z)T2",0.50,2.241,0.015,0
"(0,z,z)T2",0.55,2.463,0.015,0
"(0,z,z)T2",0.60,2.693,0.015,0
"(0,z,z)T2",0.7,3.083,0.015,0
"(0,z,z)T2",0.8,3.32,0.03,0
"(0,z,z)T2",0.9,3.45,0.02,0
"(0,z,z)T2",1.0,3.474,0.015,0
"(0,z,z)L",0.1,0.825,0.01,0
"(0,z,z)L",0.2,1.549,0.015,0
"(0,z,z)L",0.3,2.06,0.02,0
"(0,z,z)L",0.4,2.630,0.015,0
"(0,z,z)L",0.5,3.056,0.015,0
"(0,z,z)L",0.6,3.116,0.015,0
"(0,z,z)L",0.7,2.80,0.04,0
"(0,z,z)L",0.8,2.666,0.015,0
"(0,z,z)L",0.9,2.355,0.015,0
"(0,z,z)L",1.0,2.259,0.015,0
"(0,0,z)L",0.2,1.013,0.015,0
"(0,0,z)L",0.3,1.48,0.01,0
"(0,0,z)L",0.4,1.94,0.02,0
"(0,0,z)L",0.5,2.417,0.015,0
"(0,0,z)L",0.6,2.81,0.01,0
"(0,0,z)L",0.7,3.08,0.02,0
"(0,0,z)L",0.8,3.347,0.015,0
"(0,0,z)L",0.9,3.45,0.03,0
"(0,0,z)L",1.0,3.474,0.015,0
"(0,0,z)T",0.2,0.75,0.015,0
"(0,0,z)T",0.3,1.071,0.015,0
"(0,0,z)T",0.4,1.364,0.015,0
"(0,0,z)T",0.5,1.585,0.015,0
"(0,0,z)T",0.6,1.836,0.015,0
"(0,0,z)T",0.7,1.977,0.015,0
"(0,0,z)T",0.8,2.135,0.015,0
"(0,0,z)T",0.9,2.243,0.015,0
"(0,0,z)T",1.0,2.259,0.015,0
"(z,z,z)L",0.1,1.055,0.015,0
"(z,z,z)L",0.15,1.502,0.015,0
"(z,z,z)L",0.2,1.864,0.015,0
"(z,z,z)L",0.25,2.25,0.04,0
"(z,z,z)L",0.3,2.542,0.015,0
"(z,z,z)L",0.35,2.841,0.015,0
"(z,z,z)L",0.4,3.054,0.015,0
"(z,z,z)L",0.425,3.163,0.015,0
"(z,z,z)L",0.45,3.160,0.015,0
"(z,z,z)L",0.475,3.3,0.1,0
"(z,z,z)L",0.5,3.24,0.08,0
"(z,z,z)T",0.1,0.465,0.03,0
"(z,z,z)T",0.2,0.85,0.015,0
"(z,z,z)T",0.25,0.98,0.02,0
"(z,z,z)T",0.3,1.11,0.015,0
"(z,z,z)T",0.35,1.215,0.015,0
"(z,z,z)T",0.4,1.23,0.03,0
"(z,z,z)T",0.45,1.25,0.02,0
"(z,z,z)T",0.5,1.28,0.02,0
"(0,z,1)Lambda",0.0,2.259,0.015,0
"(0,z,1)Lambda",0.2,2.20,0.015,0
"(0,z,1)Lambda",0.4,2.21,0.05,0
"(0,z,1)Lambda",0.6,2.22,0.05,0
"(0,z,1)Lambda",0.8,2.213,0.015,0
"(0,z,1)Lambda",1.0,2.259,0.015,0
"(0,z,1)Pi'",0.0,2.259,0.015,0
"(0,z,1)Pi'",0.2,2.358,0.015,0
"(0,z,1)Pi'",0.4,2.60,0.015,0
"(0,z,1)Pi'",0.6,3.15,0.015,0
"(0,z,1)Pi'",0.8,3.42,0.015,0
"(0,z,1)Pi'",1.0,3.476,0.015,0
""" )

reese3 = ( """\
# R. A. Reese, S. K. Sinha, D. T. Peterson, 'Phonon spectrum of thorium',
# Phys. Rev. B 8, 1332 (1973)
# Table III: Interatomic force constants for thorium at room temperature
# (units in 10^4 dyn/cm). Footnote a: notation as in Ref. 6 (Squires).
# Printed p. 1336, PDF p. 5.
# Fit: 7th-neighbour model; 5th and 7th neighbour forces restricted to
# axially symmetric. The printed 7th-neighbour constants are not: the axial
# value of alpha2(321) from the other five is -0.008 (printed 0.043), with
# which the model is unstable. Used as printed (they reproduce Table I).
# Sample: Th single crystal c. 1 cm diam x 2.0 cm, strain-annealed; typical
# impurities O 80, C 55, N 30 ppm. Room temperature (Fig. 1 says 296 K).
# Triple-axis, constant Q.
"""
         'parameter,subscript,neighbour (lmn),value (10^4 dyn/cm),'
         'error (10^4 dyn/cm),unsure\n'
         """alpha,1,110,1.181,0.025,0
alpha,3,110,-0.218,0.049,0
beta,3,110,1.176,0.037,0
alpha,1,200,-0.090,0.044,0
alpha,3,200,-0.093,0.025,0
alpha,1,211,-0.035,0.028,0
alpha,2,211,0.015,0.015,0
beta,1,211,0.060,0.017,0
beta,2,211,-0.072,0.011,0
alpha,1,220,-0.013,0.013,0
alpha,3,220,0.096,0.022,0
beta,3,220,0.054,0.039,0
alpha,1,310,-0.041,0.025,0
alpha,2,310,-0.008,0.010,0
alpha,3,310,-0.003,0.014,0
beta,3,310,-0.013,0.012,0
alpha,1,222,-0.034,0.011,0
beta,1,222,-0.061,0.018,0
alpha,1,321,0.013,0.012,0
alpha,2,321,0.043,0.012,0
alpha,3,321,-0.021,0.006,0
beta,1,321,0.009,0.002,0
beta,2,321,0.013,0.002,0
beta,3,321,0.026,0.005,0
""" )

TABLES = {
    'reese1973_tableI.csv' : ( reese1, *REESE ),
    'reese1973_tableIII.csv' : ( reese3, *REESE ) }

def tables( p ):
    for fn, ( text, origin, doi, url ) in TABLES.items():
        p.add( fn, origin = origin, url = url or f'https://doi.org/{doi}',
               **( { 'doi' : doi } if doi else {} ),
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Th_sg225.ncmat' )
    fetch.cod_cif( p, 9008485, note = ( 'Wyckoff 1963 (AMCSD 0011162), '
                                        'structure of the file' ) )
    fetch.mp_cif( p, 37, note = 'DFT' )
    fetch.exfor( p, [ '10956002', '10973002', '21964002', '21759002',
                      '12247002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
