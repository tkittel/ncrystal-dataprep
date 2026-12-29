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
# in NaCl all acoustic modes lie below all optic ones of the same
# polarisation, so the lower half of the longitudinal modes is LA, the
# upper LO, and likewise TA and TO. Along [qq0] the two transverse
# polarisations differ: T1 along [001], T2 along [1-10] (as Raunio et al.
# 1969 name them). Also the measured frequencies (measured_points). Used
# by phonons.py, shellmodel.py and plots.py.

import csv

import numpy as np

from ncdataprep import matutils

# 1e13 rad/s in THz.
RAD = 10 / ( 2 * np.pi )
# Cubic directions of the tables, as named in the dispersion plot.
DIRS = { '[100]' : ( 'Gamma-X', ( 1, 0, 0 ) ),
         '[110]' : ( 'Gamma-K-X', ( 1, 1, 0 ) ),
         '[111]' : ( 'Gamma-L', ( 1, 1, 1 ) ) }

def names( freqs, ev, direction ):
    # Names of the six modes of frequencies freqs and eigenvectors ev (6x6,
    # columns: modes, rows: ion 1 x y z, ion 2 x y z), for a wave vector
    # along direction (cartesian): LA, LO, and TA, TO, or along [qq0] T1A,
    # T1O, T2A, T2O.
    d = np.asarray( direction, dtype = float )
    d = d / np.linalg.norm( d )
    e = ev.T.reshape( 6, 2, 3 )
    def share( u ):
        return np.array( [ ( np.abs( x @ u )**2 ).sum() / ( np.abs( x )**2 )
                           .sum() for x in e ] )
    along = share( d )
    groups = [ ( 'L', along > 0.5 ) ]
    nz = np.count_nonzero( np.abs( d ) > 1e-9 )
    if nz == 2:
        t1 = share( np.array( [ 0.0, 0.0, 1.0 ] ) )
        groups += [ ( 'T1', ( along <= 0.5 ) & ( t1 > 0.5 ) ),
                    ( 'T2', ( along <= 0.5 ) & ( t1 <= 0.5 ) ) ]
    else:
        groups.append( ( 'T', along <= 0.5 ) )
    out = [ '' ] * 6
    for pol, mask in groups:
        sel = np.nonzero( mask )[0]
        sel = sel[np.argsort( np.asarray( freqs )[sel] )]
        for k, i in enumerate( sel ):
            out[i] = pol + ( 'A' if k < len( sel ) // 2 else 'O' )
    return out

def rows( f ):
    # Rows of a CSV file of input/ (lines starting with # left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def measured_points():
    # Measured phonon frequencies of NaCl, as dicts: source, temperature (K),
    # direction (as in the dispersion plot, 'Gamma' or 'W'), xi, h (units of
    # 2 pi/a), branch, f and err (THz). Raunio et al. 1969: Table I (80K,
    # relative error 0.5%, which the caption gives for all but the higher
    # frequencies, taken as 1% above 4e13 rad/s), the zone centre at 80K
    # and the zone boundary at 300K of Table II, and W at 80K (Table III).
    out = []
    def add( src, t, dn, xi, h, br, w, err ):
        out.append( { 'source' : src, 'temperature' : t, 'direction' : dn,
                      'xi' : xi, 'h' : [ float( x ) for x in h ],
                      'branch' : br, 'f' : round( RAD * w, 4 ),
                      'err' : round( RAD * err, 4 ) } )
    for r in rows( 'raunio1969_table1.csv' ):
        dn, v = DIRS[r['direction']]
        xi, w = float( r['xi'] ), float( r['omega'] )
        add( 'raunio1969_table1', 80.0, dn, xi, xi * np.array( v ),
             r['branch'], w, ( 0.01 if w > 4 else 0.005 ) * w )
    for r in rows( 'raunio1969_table2.csv' ):
        h = np.array( [ float( x ) for x in r['q'].split() ] )
        if not h.any():
            if r['omega_80K']:
                add( 'raunio1969_table2', 80.0, 'Gamma', 0.0, h,
                     r['branch'], float( r['omega_80K'] ),
                     float( r['err_80K'] ) )
            continue
        if r['omega_300K']:
            dn = 'Gamma-X' if h[1] == 0 else 'Gamma-L'
            add( 'raunio1969_table2', 300.0, dn, float( h[0] ), h,
                 r['branch'], float( r['omega_300K'] ),
                 float( r['err_300K'] ) )
    for r in rows( 'raunio1969_table3.csv' ):
        add( 'raunio1969_table3', 80.0, 'W', 0.0, ( 1, 0.5, 0 ), r['mode'],
             float( r['omega_80K'] ), float( r['err'] ) )
    return out

def at_points( modes, points ):
    # Calculated frequencies (THz) at measured points (measured_points): of
    # the modes of that name at the wave vector h (units of 2 pi/a), the one
    # nearest to the measured frequency. modes(h) gives frequencies (6) and
    # mass weighted eigenvectors (6x6, columns). Wave vectors at a zone
    # boundary are taken 1e-4 inside, where the polarisations of degenerate
    # modes are defined, and the zone centre as a small wave vector along
    # [100] (LO split). At W, off the symmetry directions, the four distinct
    # frequencies in increasing order are TA, LA, TO and LO, as Raunio et
    # al. name them.
    out = []
    for pt in points:
        h, b, f = np.asarray( pt['h'], dtype = float ), pt['branch'], pt['f']
        if pt['direction'] == 'W':
            fr = np.sort( modes( h )[0] )
            lv = [ x for i, x in enumerate( fr ) if i == 0
                   or x - fr[i-1] > 1e-3 ]
            if len( lv ) != 4:
                raise SystemExit( f'{len( lv )} distinct frequencies at W' )
            out.append( float( lv[ ( 'TA', 'LA', 'TO', 'LO' ).index( b ) ] ) )
            continue
        if not h.any():
            h = np.array( [ 1e-4, 0, 0 ] )
        fr, ev = modes( h * ( 1 - 1e-4 ) )
        nm = names( fr, ev, h )
        out.append( float( min( ( x for x, n in zip( fr, nm, strict = True )
                                  if n == b ), key = lambda x: abs( x - f )
                                ) ) )
    return out
