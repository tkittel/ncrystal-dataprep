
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


"""Curves digitised from raster figures of published papers."""

import subprocess
import tempfile
from pathlib import Path

import numpy as np

def pdf_images( pdf ):
    # The raster images of a PDF (bytes), as RGB arrays, in document order
    # (needs pdfimages of poppler-utils).
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        ( Path( d ) / 'a.pdf' ).write_bytes( pdf )
        subprocess.run( [ 'pdfimages', '-j', 'a.pdf', 'img' ], cwd = d,
                        check = True )
        return [ np.asarray( Image.open( f ).convert( 'RGB' ) ).astype( int )
                 for f in sorted( Path( d ).glob( 'img-*.jpg' ) ) ]

def trace( img, x0, x1, ystart, ylo, yhi, maxjump = 14 ):
    # Pixel rows (float) of a black curve in columns x0..x1 of an RGB image,
    # starting near row ystart and searching rows ylo..yhi: in each column
    # the dark run (no taller than 30 px, so not text or frames) nearest to
    # the row extrapolated from the two previous columns, within maxjump.
    # Columns without one get the extrapolated row. Returns (rows, found).
    dark = img.max( axis = 2 ) < 120
    ys, found = [], []
    prev = [ ystart, ystart ]
    for x in range( x0, x1 + 1 ):
        col = dark[ylo:yhi, x]
        edges = np.flatnonzero( np.diff( np.r_[0, col.astype( int ), 0] ) )
        runs = [ ( ylo + a, ylo + b - 1 ) for a, b
                 in zip( edges[::2], edges[1::2], strict = True ) ]
        pred = 2 * prev[-1] - prev[-2]
        best = min( ( ( abs( 0.5 * ( a + b ) - pred ), 0.5 * ( a + b ) )
                      for a, b in runs if b - a <= 30 ), default = None )
        ok = best is not None and best[0] <= maxjump
        y = best[1] if ok else pred
        ys.append( y )
        found.append( ok )
        prev = [ prev[-1], y ]
    return np.array( ys ), np.array( found )

def curve( img, *, x0, x1, ystart, ylo, yhi, xpix0, xpix_per_unit ):
    # A curve as (x, y): x from the pixel column of x=0 (xpix0) and the
    # columns per unit, y in pixels upwards, minus its value at x0.
    rows, found = trace( img, x0, x1, ystart, ylo, yhi )
    assert found.all(), 'curve lost'
    x = ( np.arange( x0, x1 + 1 ) - xpix0 ) / xpix_per_unit
    return x, rows[0] - rows
