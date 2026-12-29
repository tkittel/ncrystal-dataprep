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


# Names of the phonon branches of a rock salt crystal (two ions per
# primitive cell) along a symmetry direction ([q00], [qq0] or [qqq]), where
# each mode is polarised either along the wave vector (longitudinal) or
# across it (transverse). Modes of the same polarisation do not cross, and
# in NaBr all acoustic modes lie below all optic ones of the same
# polarisation, so the lower half of the longitudinal modes is LA, the
# upper LO, and likewise TA and TO. Used by phonons.py and shellmodel.py.

import numpy as np

def names( freqs, ev, direction ):
    # Names of the six modes of frequencies freqs and eigenvectors ev (6x6,
    # columns: modes, rows: ion 1 x y z, ion 2 x y z), for a wave vector
    # along direction (cartesian).
    d = np.asarray( direction, dtype = float )
    d = d / np.linalg.norm( d )
    e = ev.T.reshape( 6, 2, 3 )
    along = np.array( [ ( np.abs( x @ d )**2 ).sum() / ( np.abs( x )**2 )
                        .sum() for x in e ] )
    out = [ '' ] * 6
    for pol, mask in ( ( 'L', along > 0.5 ), ( 'T', along <= 0.5 ) ):
        sel = np.nonzero( mask )[0]
        sel = sel[np.argsort( np.asarray( freqs )[sel] )]
        for k, i in enumerate( sel ):
            out[i] = pol + ( 'A' if k < len( sel ) // 2 else 'O' )
    return out

def measured_points( rows ):
    # (h, direction, xi, branch, frequency, error) of the rows of Table I of
    # Reid et al. (input/reid1970_table1.csv): h the wave vector in units
    # of 2 pi/a (the zone centre as a small one along [100], for the LO
    # split), direction as in the dispersion plots.
    out = []
    for r in rows:
        h = np.array( [ float( x ) for x in r['q'].strip( '()' )
                        .split( ',' ) ] )
        if not h.any():
            direction, xi, hq = 'Gamma', 0.0, np.array( [ 1e-4, 0, 0 ] )
        else:
            nz = h[h != 0]
            xi = float( nz[0] )
            direction = { 1 : 'Gamma-X', 2 : 'Gamma-K-X',
                          3 : 'Gamma-L' }[len( nz )]
            hq = h
        out.extend( ( hq, direction, xi, b, float( r[b] ),
                      float( r[f'{b}_err'] ) )
                    for b in ( 'LA', 'TA', 'LO', 'TO' ) if r[b] )
    return out

def at_points( modes, points ):
    # Calculated frequencies (THz) at the measured points (as from
    # measured_points): of the modes of the same name at that wave vector
    # (names() along the direction of the wave vector), the one nearest to
    # the measured frequency (the two transverse ones along [qq0] differ).
    # modes(h) gives frequencies (6) and mass weighted eigenvectors (6x6,
    # columns) at a wave vector h in units of 2 pi/a.
    out = []
    # Wave vectors at a zone boundary are taken 1e-4 inside, where the
    # polarisations of degenerate modes are defined.
    for h, _, _, b, f, _ in points:
        fr, ev = modes( h * ( 1 - 1e-4 ) )
        nm = names( fr, ev, h )
        out.append( float( min( ( x for x, n in zip( fr, nm, strict = True )
                                  if n == b ), key = lambda x: abs( x - f )
                                ) ) )
    return out
