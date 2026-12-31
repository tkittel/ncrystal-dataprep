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
# structures compared, the phonons of phonondb and of the Materials Project
# (VDOS candidates), total cross sections from EXFOR, the O-16 total cross
# section of ENDF/B-VII.1 (subtracted from the ThO2 data of Hu et al. 2022,
# so added back here), and the tables of publications used (transcribed).
# The Materials Project files need an API key: without one, earlier copies
# and their provenance are kept.

import io
import os
import re
import urllib.request
import zipfile

from ncdataprep import fetch

ENDF_ZIP = 'https://www.nndc.bnl.gov/endf-b7.1/zips/ENDF-B-VII.1-neutrons.zip'
ENDF_MEMBER = 'neutrons/n-008_O_016.endf'

class _Remote( io.RawIOBase ):
    # A file read by HTTP range requests, so that one member of a large zip
    # archive can be read without downloading the archive.

    def __init__( self, url ):
        self.url, self.pos = url, 0
        req = urllib.request.Request( url, method = 'HEAD' )
        with urllib.request.urlopen( req, timeout = 60 ) as r:
            self.size = int( r.headers['Content-Length'] )

    def readable( self ):
        return True

    def seekable( self ):
        return True

    def tell( self ):
        return self.pos

    def seek( self, offset, whence = 0 ):
        self.pos = ( offset, self.pos + offset, self.size + offset )[whence]
        return self.pos

    def readinto( self, b ):
        n = min( len( b ), self.size - self.pos )
        if n <= 0:
            return 0
        req = urllib.request.Request( self.url, headers = {
            'Range' : f'bytes={self.pos}-{self.pos + n - 1}' } )
        with urllib.request.urlopen( req, timeout = 120 ) as r:
            d = r.read()
        b[:len( d )] = d
        self.pos += len( d )
        return len( d )

def _endf_float( s ):
    s = s.strip()
    return float( re.sub( r'(?<=\d)([+-])(\d+)$', r'e\1\2', s ) ) if s else 0.0

def endf_o16( p ):
    # The total cross section (MF=3, MT=1) of O-16 in ENDF/B-VII.1 up to
    # 100 eV, as two columns (energy in eV, barn).
    with zipfile.ZipFile( io.BufferedReader( _Remote( ENDF_ZIP ),
                                             buffer_size = 1 << 16 ) ) as z:
        lines = z.read( ENDF_MEMBER ).decode().splitlines()
    sec = [ ln for ln in lines if len( ln ) >= 75 and ln[70:72] == ' 3'
            and ln[72:75] == '  1' ]
    nr, npts = int( sec[1][44:55] ), int( sec[1][55:66] )
    vals = [ _endf_float( ln[11 * i:11 * i + 11] )
             for ln in sec[2 + ( 2 * nr + 5 ) // 6:] for i in range( 6 ) ]
    pts = [ ( vals[2 * i], vals[2 * i + 1] ) for i in range( npts )
            if vals[2 * i] <= 100.0 ]
    text = ( '# Total cross section of O-16 (MF=3, MT=1) in ENDF/B-VII.1, '
             f'from {ENDF_MEMBER}\n# of the NNDC distribution, up to 100 eV.\n'
             '# Columns: energy (eV), cross section (barn)\n'
             + ''.join( f'{e:.6g} {s:.6g}\n' for e, s in pts ) )
    p.add( 'endf71_o16_total.txt', origin = ( 'ENDF/B-VII.1, O-16 (MAT 825),'
                                              ' total cross section' ),
           url = ENDF_ZIP, doi = '10.1016/j.nds.2011.11.002',
           terms = 'publication-values',
           note = ( 'subtracted by Hu et al. 2022 (EXFOR 32865) from their '
                    'ThO2 data, added back here' ) ).write_text( text )

# Values of tables of publications, as CSV (columns as in the table, units
# in the names, uncertainties in the columns ending in _esd), transcribed
# from the page images and checked in a second pass.

OSBORNE1 = """\
# Table I, measured points in printed order (three blocks, down each block)
T_K,Cp_cal_per_deg_mol
10.19,0.034
11.85,0.048
13.44,0.070
15.15,0.099
17.09,0.142
19.14,0.207
21.18,0.290
23.27,0.394
25.46,0.521
27.83,0.674
30.52,0.865
33.59,1.100
37.00,1.369
40.93,1.693
45.48,2.061
50.49,2.470
55.86,2.898
61.63,3.356
61.43,3.340
67.15,3.786
72.93,4.230
79.41,4.722
86.35,5.257
61.39,3.337
67.11,3.784
74.95,4.380
84.37,5.103
92.34,5.697
99.61,6.219
106.97,6.745
114.43,7.269
122.30,7.804
130.77,8.359
139.55,8.924
148.37,9.450
157.30,9.956
166.27,10.43
175.73,10.90
185.75,11.36
195.89,11.80
185.66,11.35
195.64,11.78
205.69,12.19
215.83,12.56
226.06,12.91
236.26,13.24
246.35,13.54
256.45,13.81
266.58,14.07
276.62,14.31
286.58,14.53
296.52,14.73
305.40,14.91
"""

OSBORNE2 = """\
# Table II, smoothed values (cal, deg, mole). Probable errors printed under
# the 298.16 K row: Cp 0.015, H-H0 3, S 0.02, -(F-H0)/T 0.01.
# At 300 K, -(F-H0)/T is printed 7.159, while S - (H-H0)/T is 7.178.
T_K,Cp,H_minus_H0,S,minus_F_minus_H0_over_T
10,0.032,0.08,0.011,0.003
15,0.096,,,
20,0.240,,,
25,0.492,,,
30,0.827,,,
40,1.614,,,
50,2.430,38.60,1.068,0.296
60,3.226,,,
70,4.006,,,
80,4.767,,,
90,5.525,,,
100,6.246,257.3,3.948,1.375
110,6.960,,,
120,7.649,,,
130,8.315,,,
140,8.951,,,
150,9.546,655.1,7.129,2.762
160,10.10,,,
170,10.62,,,
180,11.10,,,
190,11.55,,,
200,11.97,1196.5,10.227,4.244
210,12.35,,,
220,12.71,,,
230,13.04,,,
240,13.35,,,
250,13.64,1839.1,13.088,5.732
260,13.90,,,
270,14.15,,,
280,14.38,,,
290,14.60,,,
300,14.80,2551.6,15.683,7.159
298.16,14.76,2524.4,15.593,7.126
"""

WILLIS5 = """\
# Table 5: B from fits without relaxation of O, delta from the fit with
# relaxation, bracketed numbers as esd. Empty: no value in print.
crystal,T_C,B_Th,B_Th_esd,B_O,B_O_esd,delta,delta_esd
I,20,0.20,0.03,0.37,0.04,,
I,298,0.39,0.04,0.72,0.04,0.006,0.004
I,573,0.65,0.03,1.09,0.04,0.009,0.001
I,781,0.81,0.06,1.38,0.07,0.012,0.001
I,1020,1.05,0.06,1.68,0.07,0.014,0.001
J,20,0.20,0.04,0.37,0.05,,
J,137,0.26,0.04,0.40,0.05,,
J,442,0.55,0.06,0.94,0.07,0.008,0.003
J,890,0.99,0.07,1.45,0.08,0.013,0.002
"""

CLAUSEN1 = """\
# Table 1, ThO2 column. esd from the bracketed errors in the last figures.
# footnote b: fixed value. e^2/v (v: primitive cell volume) printed on A1,
# k_M and k_O only, taken for all short range parameters.
parameter,unit,ThO2,ThO2_esd,footnote
A1,e^2/v,62.6,1.2,
B1,e^2/v,-12.5,0.4,
A2,e^2/v,-5.4,0.1,
B2,e^2/v,1.40,0.02,
A3,e^2/v,1.0,0.1,
B3,e^2/v,2.00,0.02,
A4,e^2/v,-0.90,0.02,
B4,e^2/v,0.16,0.07,
alpha_M,Aa^3,4.93,0.08,
alpha_O,Aa^3,0.11,0.24,
d_M,e,-1.60,0.04,
d_O,e,-0.05,0.03,
Z_cat,e,4.0,,b
chi2,,1.71,,
Y_M,e,7.1,,
Y_O,e,2.4,,
k_M,e^2/v,342,,
k_O,e^2/v,2290,,
c11,1e10 N/m^2,37.7,,
c12,1e10 N/m^2,14.6,,
c44,1e10 N/m^2,8.9,,
omega_LO,meV,70.7,,
omega_TO,meV,33.4,,
eps_inf,,4.12,,
eps_0,,18.5,,
"""

MACEDO = """\
# Macedo, Capps and Wachtman, J. Am. Ceram. Soc. 47 (1964) 651, values of
# the text (p. 651, no table): sound velocities at 25 C along [110] of an
# arc melt grown single crystal (45 MHz pulse echo, uncertainty about 0.5%,
# standard deviation 0.2%), the elastic constants (1e11 N/m^2, with their
# stated uncertainties) and compliances (1e-12 m^2/N) derived from them,
# the bulk modulus, the anisotropy 2 c44/(c11 - c12) and the bounds of the
# shear modulus of the aggregate (1e11 N/m^2). The Reuss bound is printed
# 0.956, while the printed constants give 0.944. No density is given.
quantity,value,uncertainty,unit
v_L_110,5624,,m/s
v_T_110_pol_001,2824,,m/s
v_T_110_pol_1-10,3612,,m/s
c11,3.67,0.04,1e11 N/m^2
c12,1.06,0.02,1e11 N/m^2
c44,0.797,0.008,1e11 N/m^2
s11,3.13,,1e-12 m^2/N
s12,-0.703,,1e-12 m^2/N
s44,12.5,,1e-12 m^2/N
bulk_modulus,1.93,,1e11 N/m^2
anisotropy,0.61,,
G_Voigt,0.999,,1e11 N/m^2
G_Reuss,0.956,,1e11 N/m^2
G_HS_upper,0.974,,1e11 N/m^2
G_HS_lower,0.969,,1e11 N/m^2
"""

def tables( p ):
    osborne = ( 'D. W. Osborne and E. F. Westrum, report ANL-5085 (1953),'
                ' also J. Chem. Phys. 21 (1953) 1884' )
    for fn, text, origin, doi, note in (
            ( 'osborne1953_table1.csv', OSBORNE1, osborne + ', Table I',
              '10.2172/4428729', 'values transcribed from the table '
              '(measured heat capacity, cal/(deg mol), 1 cal = 4.184 J)' ),
            ( 'osborne1953_table2.csv', OSBORNE2, osborne + ', Table II',
              '10.2172/4428729', 'values transcribed from the table '
              '(smoothed thermodynamic functions, cal and deg, per mol)' ),
            ( 'willis1963_table5.csv', WILLIS5, 'B. T. M. Willis, Proc. R. '
              'Soc. Lond. A 274 (1963) 134, Table 5', '10.1098/rspa.1963.0118',
              'values transcribed from the table (B in Aa^2, T in C)' ),
            ( 'clausen1987_table1.csv', CLAUSEN1, 'K. Clausen et al., J. Chem.'
              ' Soc., Faraday Trans. 2 83 (1987) 1109, Table 1',
              '10.1039/F29878301109', 'values transcribed from the table '
              '(shell model parameters)' ),
            ( 'macedo1964_text.csv', MACEDO, 'P. M. Macedo, W. Capps and J. '
              'B. Wachtman, J. Am. Ceram. Soc. 47 (1964) 651, text',
              '10.1111/j.1151-2916.1964.tb13130.x', 'values transcribed from'
              ' the text (sound velocities and elastic constants at 25 C)' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ThO2_sg225_ThoriumDioxide.ncmat' )
    fetch.cod_cif( p, 9009046, note = 'Wyckoff 1963, used' )
    fetch.cod_cif( p, 1537721, note = 'Chiotti and White 1967, compared' )
    fetch.cod_cif( p, 1541590, note = ( 'Hund and Duerrwaechter 1951, '
                                        'compared' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 643, note = 'DFT' )
        fetch.mp_force_constants( p, 643, note = 'VDOS candidate' )
        fetch.mp_born( p, 643 )
    else:
        for f in ( 'mp-643.cif', 'mp-643_force_constants.json.xz',
                   'mp-643_born.json' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.phonondb( p, 643, 'c8f67770-6b6e-414f-b41a-8b1ae1236295',
                    note = 'VDOS candidate' )
    fetch.exfor( p, [ '32865002', '32865003' ],
                 note = ( 'Hu et al. 2022, sintered ThO2, per Th with the '
                          'O-16 total of ENDF/B-VII.1 subtracted' ) )
    fetch.exfor( p, [ '20161002', '20161005' ],
                 note = ( 'Beshai 1966, ceramic ThO2 at 20 and 750 C, from a '
                          'figure (by the EXFOR compiler)' ) )
    fetch.exfor( p, [ '22138002' ], note = ( 'Waschkowski et al. 1989, Th '
                                             'from ThO2 above 1 eV' ) )
    endf_o16( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
