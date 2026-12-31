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
# the structures compared (Lang et al. 2010 used by the data file, and the
# neutron powder refinements of CaD2 of Andresen et al. 1977 and Verbraeken
# et al. 2009, and the X-ray one of Sichla and Jacobs 1996), the phonons of
# phonondb and the force constants of the Materials Project. Also writes
# the values transcribed from Tables 1 and 2 of Wu et al. 2007 (neutron
# powder diffraction of CaD2 at 9 and 298K), and digitises the neutron
# spectrum of CaH2 at 20K of Colognesi et al. 2007 (Fig. 3a), and in TABLES
# the band energies of Morris et al. 2004 (295 and 10K). NIST-JANAF
# has no table of CaH2, and EXFOR no cross sections of CaH2 or CaD2 (see
# README.md).

import itertools

import numpy as np

from ncdataprep import digitise, fetch

wu_doi = '10.1016/j.jallcom.2006.07.042'
wu_url = ( 'https://webarchive.library.unt.edu/eot2008/20080917090120id_/'
           'http://www.ncnr.nist.gov/instruments/fans/fans_pdf_files/'
           'Wu_2007.pdf' )

# Wu et al. 2007, Table 1 (cell) and Table 2 with its footnote (positions,
# Uiso and anisotropic U, in units of 0.01 Aa^2, U12 = U23 = 0), with the
# esd in units of the last digit. Setting of the paper (Pnma, Ca at about
# 0.24 1/4 0.11).
wu_text = """# Wu et al., J. Alloys Compd. 436 (2007) 51, CaD2, neutron powder
# diffraction (BT-1, NIST), Tables 1 and 2 (with footnote a of Table 2).
# Cell in Aa, x and z fractional, U in units of 0.01 Aa^2, esd in
# parentheses in units of the last digit. y = 1/4, U12 = U23 = 0.
# As printed: U13 of D1 is +0.161(30) at 9K and -0.070(38) at 298K, and
# Uiso differs from the mean of U11, U22 and U33 by up to 0.043 (D2, 9K).
T_K,a,b,c,V
9,5.92852(5),3.57774(3),6.78956(6),144.011(1)
298,5.94753(6),3.59326(3),6.80185(7),145.362(2)
T_K,site,x,z,Uiso,U11,U22,U33,U13
9,Ca1,0.2387(1),0.1102(1),0.344(15),0.426(44),0.268(43),0.397(45),-0.123(32)
9,D1,0.3558(1),0.4276(1),1.293(18),1.389(37),1.215(38),1.224(32),0.161(30)
9,D2,0.9750(1),0.6756(1),1.656(19),1.687(39),1.763(39),1.646(41),-0.265(32)
298,Ca1,0.2397(2),0.1093(1),0.904(20),0.955(57),0.816(51),1.015(57),-0.115(41)
298,D1,0.3551(1),0.4268(1),1.871(23),1.919(49),1.948(50),1.759(43),-0.070(38)
298,D2,0.9743(2),0.6759(1),2.400(24),2.426(51),2.400(52),2.444(55),-0.297(42)
"""

col_doi = '10.1016/j.jallcom.2006.03.031'
col_url = ( 'https://ri.conicet.gov.ar/server/api/core/bitstreams/'
            'ff7f39f5-3008-4240-a22b-69a7d2d53c7a/content' )

def closed( col, gap = 3 ):
    # A column of dark pixels with gaps of up to gap pixels filled (the
    # error bars of the figure break the curve into pieces).
    out = col.copy()
    idx = np.flatnonzero( col )
    for a, b in itertools.pairwise( idx ):
        if 1 < b - a <= gap + 1:
            out[a:b] = True
    return out

def trace( img, x0, x1, ystart, ylo, yhi, maxjump = 14, maxrun = 150 ):
    # Pixel rows of a black curve as digitise.trace, for a curve with steep
    # edges and error bars: dark runs up to maxrun pixels tall (inside the
    # frame, which has no text there) with gaps closed, the one nearest to
    # (or containing) the row predicted from the previous columns with half
    # their slope.
    dark = img.max( axis = 2 ) < 120
    ys, prev = [], [ ystart, ystart ]
    for x in range( x0, x1 + 1 ):
        col = closed( dark[ylo:yhi, x] )
        edges = np.flatnonzero( np.diff( np.r_[0, col.astype( int ), 0] ) )
        runs = [ ( ylo + a, ylo + b - 1 ) for a, b
                 in zip( edges[::2], edges[1::2], strict = True ) ]
        pred = prev[-1] + 0.5 * ( prev[-1] - prev[-2] )
        best = min( ( ( max( a - pred, pred - b, 0 ), 0.5 * ( a + b ) )
                      for a, b in runs if b - a <= maxrun ), default = None )
        assert best is not None and best[0] <= maxjump, f'curve lost at {x}'
        ys.append( best[1] )
        prev = [ prev[-1], best[1] ]
    return np.array( ys )

def colognesi( p ):
    # Fig. 3a of Colognesi et al. 2007 (image 2 of its PDF): the generalised
    # self-inelastic structure factor of CaH2 at 20K (TOSCA, ISIS), from 50
    # to 150meV (below, the curve has Ca(OH)2 features and overlapping error
    # bars). Calibration: ticks of 25 to 150meV at columns 100.5 to 512.5
    # (3.296 columns per meV). Rows of the curve (the centre of its dark
    # run: line and error bars) counted upwards from the first point.
    img = digitise.pdf_images( fetch.download( col_url ) )[2]
    x0, x1 = 185, 510
    rows = trace( img, x0, x1, ystart = 291, ylo = 20, yhi = 324 )
    x = ( np.arange( x0, x1 + 1 ) - 18.1 ) / 3.296
    fn = 'colognesi2007_fig3a.txt'
    origin = ( 'D. Colognesi, G. Barrera, A. J. Ramirez-Cuesta and M. Zoppi, '
               'J. Alloys Compd. 427 (2007) 18' )
    f = p.add( fn, origin = origin, url = col_url, doi = col_doi,
               terms = 'publication-values',
               note = ( 'neutron spectrum of CaH2 at 20K (TOSCA), digitised '
                        'from Fig. 3a of the copy in CONICET Digital, by a '
                        'script, not by eye' ) )
    np.savetxt( f, np.c_[x, rows[0] - rows], fmt = '%.3f %.1f',
                header = ( f'{origin}, Fig. 3a (CaH2, 20K, TOSCA), digitised '
                           f'(from its PDF at\n{col_url}).\nColumns: E (meV),'
                           ' Sigma(Q,E) (arbitrary units, pixels above the '
                           'first point)' ) )

# Values transcribed from publications that are not open: file name: (doi,
# origin, note, text).
TABLES = {
    'morris2004_text.csv' : ( '10.1016/S0925-8388(03)00631-5', (
        'P. Morris, D. K. Ross, S. Ivanov, D. R. Weaver and O. Serot, J. '
        'Alloys Compd. 363 (2004) 85' ), 'values given in the text', """\
# Morris et al., J. Alloys Compd. 363 (2004) 85, text (abstract and pp. 87
# to 88): features of the neutron spectrum of CaH2 (about 95% pure, Ca(OH)2
# the main impurity) measured at 295 and 10 K with the IN1 Be filter
# spectrometer (ILL, 15 to 200 meV, final energy about 3.4 meV). Energies
# in meV as stated (a range, or one value for "about", or an upper limit).
# The two optic bands are of H (abstract: the lower one of the distorted
# octahedral site, the upper one of the distorted tetrahedral site, each
# split into three peaks). The 10 K spectrum differs by sharper peaks only
# (p. 87). Only figures give the spectra.
feature,low_meV,high_meV,page
acoustic modes at or below about,,20,87
acoustic mode centred at about,25,25,87
O-H libration of the Ca(OH)2 impurity at about,40,40,87
first optic band,70,100,87
highest sub-peak of the first band just below,,80,87
second optic band,110,140,87
centre of the second band at about,125,130,88
optic modes tail off at about,200,200,88
""" ) }

def tables( p ):
    for fn, ( doi, origin, note, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaH2_sg62_CalciumHydride.ncmat' )
    fetch.cod_cif( p, 4103660, note = ( 'Lang et al. 2010, single crystal '
                                        'X-ray, 150K, structure of the data '
                                        'file' ) )
    fetch.cod_cif( p, 7200685, note = ( 'Verbraeken et al. 2009, CaD2, '
                                        'neutron powder, 298K, compared' ) )
    fetch.cod_cif( p, 1527087, note = ( 'Andresen et al. 1977, CaD2, neutron '
                                        'powder, compared' ) )
    fetch.cod_cif( p, 4030809, note = ( 'Sichla and Jacobs 1996, CaD2, '
                                        'single crystal X-ray, compared' ) )
    fetch.mp_cif( p, 23713, note = 'DFT, compared' )
    fetch.phonondb( p, 23713, '90dc38af-e65c-4bf1-8988-9376513af1a6',
                    note = 'compared' )
    fetch.mp_force_constants( p, 23713, note = ( 'DFT (VASP, pheasy), at its '
                                                 'relaxed cell, used' ) )
    fetch.mp_born( p, 23713 )
    p.add( 'wu2007_tables.csv', origin = ( 'H. Wu, W. Zhou, T. J. Udovic, '
                                           'J. J. Rush and T. Yildirim, J. '
                                           'Alloys Compd. 436 (2007) 51' ),
           url = wu_url, doi = wu_doi, terms = 'publication-values',
           note = ( 'values transcribed from Tables 1 and 2 and the footnote '
                    'of Table 2 of the NIST version of the paper (UNT web '
                    'archive), checked against an independent transcription' )
           ).write_text(
                        wu_text )
    colognesi( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
