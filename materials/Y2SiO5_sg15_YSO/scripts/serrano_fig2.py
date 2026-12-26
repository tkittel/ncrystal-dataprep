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


# The heat capacity of Serrano et al. (Phys. Rev. Applied 25 (2026) 044032)
# from 2 to 250K, which is only in their Fig. 2 (data from the authors on
# request): the markers of the relaxation calorimetry (PPMS, a 31 mg
# crystal of Eu(0.1%):Y2SiO5) are vector graphics in the PDF of the arXiv
# version, so their centres give the values to the precision of the
# drawing. Page 2 is converted to SVG (pdftocairo of poppler-utils), and
# the log-log axes calibrated with the major ticks (checked with the minor
# ones). The PDF itself is not kept. Used by scripts/fetch.py.

import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from ncdataprep import fetch

url = 'https://arxiv.org/pdf/2504.21422v3'
blue = 'rgb(12.156677%, 46.665955%, 70.587158%)'
black = 'rgb(0%, 0%, 0%)'

def matrix( p ):
    m = re.search( r'transform="matrix\(([^)]*)\)"', p )
    return [ float( x ) for x in m.group( 1 ).split( ',' ) ] if m else None

def points( p, m ):
    v = [ float( x ) for x in re.findall( r'-?[\d.]+(?:e-?\d+)?',
                                          re.search( r'(?<![\w-])d="([^"]*)"',
                                                     p ).group( 1 ) ) ]
    xy = np.array( v ).reshape( -1, 2 )
    if m:
        a, b, c, d, e, f = m
        xy = xy @ np.array( [ [ a, b ], [ c, d ] ] ) + [ e, f ]
    return xy

def calibration( ticks, n, horizontal ):
    # Positions of the major ticks (the longer ones) of a log axis with n
    # decades, as (position of the lowest value, length of a decade, negative
    # for a vertical axis as SVG counts downwards), after checking
    # their spacing and that the minor ticks sit at log10(2..9).
    long = max( ticks, key = lambda t: t[1] )[1]
    major = sorted( p for p, L in ticks if abs( L - long ) < 0.05 )
    minor = sorted( p for p, L in ticks if abs( L - long ) >= 0.05 )
    assert len( major ) == n + 1, major
    step = np.diff( major )
    assert np.allclose( step, step.mean(), atol = 0.01 ), step
    d = step.mean() * ( 1 if horizontal else -1 )
    frac = np.array( [ ( ( p - major[0] ) / d ) % 1 for p in minor ] )
    dev = np.abs( frac[:, None] - np.log10( range( 2, 10 ) ) ).min( 1 )
    assert len( minor ) >= 8 * n and dev.max() < 0.002, dev.max()
    return ( major[0] if horizontal else major[-1] ), d

def trace( svg ):
    # (T [K], cv [uJ/(g K)]) of the blue markers of Fig. 2 (page 2 as SVG).
    xt, yt, pts = [], [], []
    for p in re.findall( r'<path ([^>]*)>', svg ):
        m = matrix( p )
        fill = re.search( r'(?<![\w-])fill="([^"]*)"', p )
        stroke = re.search( r'(?<![\w-])stroke="([^"]*)"', p )
        if m and fill and fill.group( 1 ) == blue:
            xy = points( p, m )
            pts.append( [ *( ( xy.min( 0 ) + xy.max( 0 ) ) / 2 ), m[0] ] )
        elif ( stroke and stroke.group( 1 ) == black and fill
               and fill.group( 1 ) == 'none' ):
            xy = points( p, m )
            if len( xy ) != 2 or xy[:, 0].min() < 300 or xy[:, 1].max() > 300:
                continue # not a tick of Fig. 2
            ( x0, y0 ), ( x1, y1 ) = xy
            if abs( x0 - x1 ) < 1e-3 and abs( y1 - y0 ) < 2:
                xt.append( ( y0, x0, abs( y1 - y0 ) ) )
            elif abs( y0 - y1 ) < 1e-3 and abs( x1 - x0 ) < 2:
                yt.append( ( x0, y0, abs( x1 - x0 ) ) )
    # the ticks of the main axes: on the bottom and on the left edge
    yb = max( t[0] for t in xt )
    xl = min( t[0] for t in yt )
    x0, dx = calibration( [ t[1:] for t in xt if abs( t[0] - yb ) < 0.01 ],
                          4, True )
    y0, dy = calibration( [ t[1:] for t in yt if abs( t[0] - xl ) < 0.01 ],
                          9, False )
    # the markers of the main panel, larger than those of the inset (which
    # repeats some of them on other axes)
    pts = np.array( pts )
    pts = pts[ pts[:, 2] > 0.9 * pts[:, 2].max() ]
    T = 10**( -1 + ( pts[:, 0] - x0 ) / dx )
    cv = 10**( -3 + ( pts[:, 1] - y0 ) / dy )
    keep = T > 1.0 # the marker in the legend is drawn at 0.17 K
    return T[keep], cv[keep]

def serrano( p ):
    # Adds input/serrano2026_fig2.txt to the provenance p.
    with tempfile.TemporaryDirectory() as d:
        ( Path( d ) / 'a.pdf' ).write_bytes( fetch.download( url ) )
        subprocess.run( [ 'pdftocairo', '-svg', '-f', '2', '-l', '2', 'a.pdf',
                          'p.svg' ], cwd = d, check = True )
        T, cv = trace( ( Path( d ) / 'p.svg' ).read_text() )
    o = np.argsort( T )
    f = p.add( 'serrano2026_fig2.txt', origin = (
        'D. Serrano, T. Klein, C. Marcenat, P. Goldner, M. T. Hartman, B.'
        ' Fang, Y. Le Coq and S. Seidelin, Phys. Rev. Applied 25 (2026)'
        ' 044032, Fig. 2' ), url = url, doi = '10.1103/vj7j-jp9y',
               terms = 'publication-values', note = (
                   'specific heat of Eu(0.1%):Y2SiO5 from 2 to 250 K'
                   ' (relaxation calorimetry), traced from the vector'
                   ' markers of Fig. 2 of the arXiv version (v3) by'
                   ' scripts/serrano_fig2.py' ) )
    np.savetxt( f, np.c_[T[o], cv[o]], fmt = '%.5g', header = (
        'Serrano et al. 2026, Fig. 2, markers of the data at intermediate'
        ' temperatures (PPMS), traced\nfrom the vector graphics of'
        f' {url}.\nColumns: T [K], specific heat cv [uJ/(g K)]' ) )
