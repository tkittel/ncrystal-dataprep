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


# Symmetry labels of the calculated phonon branches (phonondb and Materials
# Project, as in phonons.py) along the directions measured by Schober et al.
# (1993): the irreducible representation of the little group of q (from the
# characters of phonopy) and the number in frequency order within it, as in
# Tables 5 to 11 of the paper. Checks the labels against the band connection
# of phonons.py and compares the measured values branch by branch.

import itertools
import json

import numpy as np
import phonons as calc

from ncdataprep import matutils, phonons

# Character tables of Schober et al. (Table 2), by class of operation: E,
# three-fold rotations (C3) and the glide planes containing q (sigma, with
# the phase of the glide removed). Names as in the paper (Lambda for
# Gamma-Z, Sigma for Gamma-A, Sigma' for Gamma-D), with the Mulliken names
# in the point group of q (3m or m). The input CSV file uses these names.
chartab = {
    'Gamma-Z' : ( ( 'E', 'C3', 'sigma' ), ( 1, 2, 3 ), {
        'Lambda1' : ( ( 1, 1, 1 ), 'A1' ),
        'Lambda2' : ( ( 1, 1, -1 ), 'A2' ),
        'Lambda3' : ( ( 2, -1, 0 ), 'E' ) } ),
    'Gamma-A' : ( ( 'E', 'sigma' ), ( 1, 1 ), {
        'Sigma1' : ( ( 1, 1 ), "A'" ),
        'Sigma2' : ( ( 1, -1 ), "A''" ) } ),
    'Gamma-D' : ( ( 'E', 'sigma' ), ( 1, 1 ), {
        "Sigma'1" : ( ( 1, 1 ), "A'" ),
        "Sigma'2" : ( ( 1, -1 ), "A''" ) } ) }
xi = np.round( np.arange( 0, 0.5001, 0.01 ), 2 )
# THz: modes closer than this are one degenerate set, by candidate (the
# force constants of the Materials Project split degenerate modes by up to
# 7e-5 THz).
TOL = { 'phonondb' : 1e-5, 'mp' : 1e-4 }

def qpoints( ph, hr, x ):
    # Wave vectors (reduced, primitive cell of ph) at x along the rhombohedral
    # direction hr of Schober et al., as in phonons.bands.
    Ah, _ = calc.hex_setting( ph, calc.sites_schober )
    hh = np.linalg.solve( calc.M, np.outer( x, hr ).T ).T
    return ( hh @ np.linalg.inv( Ah ).T ) @ ph.primitive.cell.T

def opclass( r ):
    # Class of a rotation (reduced) of the little group along these lines.
    det, tr = round( np.linalg.det( r ) ), int( np.trace( r ) )
    return { ( 1, 3 ) : 'E', ( 1, 0 ) : 'C3', ( -1, 1 ) : 'sigma' }[det, tr]

def little_group( ph, q ):
    # Operations (rotation, translation) of the little group of q inside the
    # Brillouin zone (q @ r = q), as in phonopy's run_irreps (same order,
    # translations near 1 set to 0).
    ds = ph.primitive_symmetry.dataset
    return [ ( r, np.where( np.abs( t - 1 ) < 1e-5, 0.0, t ) )
             for r, t in zip( ds.rotations, ds.translations, strict = True )
             if np.allclose( q @ r, q, atol = 1e-9 ) ]

def modes( ph, q, name, tol ):
    # (frequency, labels, eigenvectors) of each set of degenerate modes at q
    # (inside the zone), labels as {label: multiplicity}, by Table 2 of
    # Schober et al. from the characters of phonopy's run_irreps (its default
    # representation, times exp(2 pi i q.t) of each operation, which removes
    # the phase of the glides). More than one label: an exact crossing.
    # Also the largest deviation of the characters from a sum of irreducible
    # ones (imaginary part, non-integer multiplicities).
    classes, size, tab = chartab[name]
    ops = little_group( ph, q )
    cls = [ opclass( r ) for r, _ in ops ]
    ir = ph.run_irreps( q, degeneracy_tolerance = tol )
    if tuple( cls.count( c ) for c in classes ) != size \
       or ir.characters.shape[1] != len( ops ):
        raise SystemExit( f'{name}: unexpected little group at {q}' )
    phase = np.exp( 2j * np.pi * np.array( [ q @ t for _, t in ops ] ) )
    out, dev = [], 0.0
    for bi, ch in zip( ir.band_indices, ir.characters * phase,
                       strict = True ):
        n = { lbl : sum( c * v[0][classes.index( k )]
                         for c, k in zip( ch, cls, strict = True ) )
              / len( ops ) for lbl, v in tab.items() }
        dev = max( dev, *( abs( x - round( x.real ) ) for x in n.values() ) )
        out.append( ( float( ir.frequencies[bi[0]] ),
                      { lbl : round( x.real ) for lbl, x in n.items()
                        if round( x.real ) > 0 },
                      ir.eigenvectors[:, bi] ) )
    return out, float( dev )

def acoustic( ph, name, q, tol ):
    # Label and polarisation of the three lowest modes at q (near Gamma):
    # |cos| of the angle of the displacement of the cell to q and to the
    # three-fold axis (Gamma-Z) or to the normal of the glide plane.
    lat = ph.primitive.cell.T
    qc = q @ np.linalg.inv( lat )
    qc /= np.linalg.norm( qc )
    kind, ev = ( 'C3', 1 ) if name == 'Gamma-Z' else ( 'sigma', -1 )
    r = next( r for r, _ in little_group( ph, q ) if opclass( r ) == kind )
    w, v = np.linalg.eig( lat @ r @ np.linalg.inv( lat ) )
    axis = np.real( v[:, np.argmin( abs( w - ev ) )] )
    sm = np.sqrt( ph.primitive.masses )[:, None]
    out = []
    for f, lbls, vecs in modes( ph, q, name, tol )[0]:
        lbl = ' + '.join( lbls )
        for e in vecs.T:
            u = ( e.reshape( -1, 3 ) * sm ).sum( axis = 0 )
            u /= np.linalg.norm( u )
            out.append( [ round( f, 3 ), lbl, round( float( abs( u @ qc ) ),
                                                     3 ),
                          round( float( abs( u @ axis ) ), 3 ) ] )
    return out[:3]

def analyse( ph, name, hr, tol ):
    # Labels of the band-connected branches of phonons.bands (same order):
    # the representation (which must not change along a branch), and the
    # number in frequency order within it, as [xi from, xi to, number] where
    # it changes (an avoided crossing followed by eigenvector overlap). Also
    # the band-connected frequencies, per label the frequencies of its
    # branches in increasing order at each xi (a degenerate pair once), and
    # checks.
    tab = chartab[name][2]
    q = qpoints( ph, hr, xi )
    ph.run_band_structure( [ q ], is_band_connection = True )
    F = np.array( ph.band_structure.frequencies[0] )
    per_xi, dev, mixed = [], 0.0, []
    seen = [ set() for _ in F.T ]
    for i in range( 1, len( xi ) - 1 ):
        ms, d = modes( ph, q[i], name, tol )
        dev = max( dev, d )
        num = {}
        for f, lbls, _ in ms:
            if len( lbls ) > 1:
                mixed.append( [ float( xi[i] ), round( f, 3 ) ] )
            for lbl, n in lbls.items():
                num.setdefault( lbl, [] ).extend( [ f ] * n )
        per_xi.append( num )
        for b, f in enumerate( F[i] ):
            m = [ lbls for g, lbls, _ in ms if abs( g - f ) < tol ]
            if len( m ) == 1 and len( m[0] ) == 1:
                seen[b] |= set( m[0] )
    if any( len( x ) != 1 for x in seen ):
        raise SystemExit( f'{name}: label changes along a branch' )
    rep = [ next( iter( x ) ) for x in seen ]
    # Branches of each label in frequency order (at xi 0 and 0.5 from the
    # band-connected branches, where the little group is larger), checked
    # against the characters inside the zone:
    ordered = {}
    for lbl, v in tab.items():
        f = np.sort( F[:, [ r == lbl for r in rep ]], axis = 1 )[:, ::v[0][0]]
        for i in range( 1, len( xi ) - 1 ):
            if np.abs( f[i] - per_xi[i - 1][lbl] ).max() > tol:
                raise SystemExit( f'{name} {lbl}: labels inconsistent' )
        ordered[lbl] = f
    branches = []
    for b, lbl in enumerate( rep ):
        f = ordered[lbl]
        k = [ int( np.argmin( np.abs( f[i] - F[i, b] ) ) ) + 1
              for i in range( len( xi ) ) ]
        # Gamma is the limit of xi 0.01, and at xi 0.5 a tie (degenerate
        # branches) keeps the number of xi 0.49:
        k[0] = k[1]
        if abs( f[-1][k[-2] - 1] - F[-1, b] ) < tol:
            k[-1] = k[-2]
        seg = [ [ float( xi[0] ), float( xi[0] ), k[0] ] ]
        for x, n in zip( xi[1:], k[1:], strict = True ):
            if n == seg[-1][2]:
                seg[-1][1] = float( x )
            else:
                seg.append( [ float( x ), float( x ), n ] )
        branches.append( { 'label' : lbl,
                           'number' : k[0] if len( seg ) == 1 else seg } )
    # Smallest gap between neighbouring branches of one label inside the
    # zone, and where:
    gaps = { lbl : min( ( float( np.diff( f[i] ).min() ), float( xi[i] ) )
                        for i in range( 1, len( xi ) - 1 ) )
             for lbl, f in ordered.items() }
    # Where the band connection goes from number k to k+1 of a label, the
    # smallest gap between these two on a grid 100 times finer:
    swaps = sorted( { ( x['label'], min( p[2], n[2] ), n[0] )
                      for x in branches if not isinstance( x['number'], int )
                      for p, n in itertools.pairwise( x['number'] ) } )
    avoided = []
    for lbl, k, x0 in swaps:
        fine = np.linspace( x0 - 0.01, x0, 101 )
        g = [ np.diff( sorted( f for f, lbls, _ in modes( ph, qq, name,
                                                         tol )[0]
                               if lbl in lbls ) )[k - 1]
              for qq in qpoints( ph, hr, fine ) ]
        i = int( np.argmin( g ) )
        avoided.append( [ lbl, k, k + 1, round( float( fine[i] ), 4 ),
                          round( float( g[i] ), 4 ) ] )
    return { 'branches' : branches,
             'counts' : { lbl : len( f[1] ) for lbl, f in ordered.items() },
             'smallest_gap_same_label' : { k : [ round( v[0], 4 ), v[1] ]
                                           for k, v in gaps.items() },
             'avoided_crossings' : avoided,
             'mixed_sets' : mixed,
             'character_deviation' : dev,
             'acoustic_xi_0.01' : acoustic( ph, name, q[1], tol ) }, \
        F, ordered

def compare( name, ordered ):
    # Measured values of Schober et al. (rows of phonons.measured) with the
    # calculated frequencies of all branches of the same label at the same
    # xi, as ( label, xi, number, measured, error, calculated ).
    return [ ( rep, x, k, nu, err, ordered[rep][round( x / 0.01 )] )
             for t, rep, x, k, nu, err in calc.measured()
             if calc.tables[t] == name ]

def summary( rows ):
    # Measured against calculated branches of the same label and number:
    # s = median of measured/calculated above 8.5 THz, mean and rms of
    # calculated/measured - 1 there, and per label and number: n, mean and
    # largest calculated - measured (THz). Rows where, with the calculated
    # frequencies times s, another branch of the label is closer than the
    # one of the same number by more than the error (label, xi, number,
    # measured, error, calculated times s, nearest number and its frequency
    # times s).
    opt = np.array( [ f[k - 1] / nu for _, _, k, nu, _, f in rows
                      if nu > 8.5 ] )
    s = float( np.median( 1 / opt ) )
    per, flagged = {}, []
    for lbl, x, k, nu, err, f in rows:
        per.setdefault( ( lbl, k ), [] ).append( f[k - 1] - nu )
        j = int( np.argmin( np.abs( s * f - nu ) ) )
        if abs( s * f[k - 1] - nu ) - abs( s * f[j] - nu ) > err:
            flagged.append( [ lbl, x, k, nu, err,
                              round( float( s * f[k - 1] ), 2 ), j + 1,
                              round( float( s * f[j] ), 2 ) ] )
    return { 'scale' : round( s, 4 ),
             'optical_mean_rel' : round( float( np.mean( opt - 1 ) ), 4 ),
             'optical_rms_rel' : round( float( np.sqrt( np.mean( np.square(
                 opt - 1 ) ) ) ), 4 ),
             'optical_n' : len( opt ),
             'per_branch' : { f'{lbl} {k}' : [
                 len( d ), round( float( np.mean( d ) ), 2 ),
                 round( float( max( d, key = abs ) ), 2 ) ]
                              for ( lbl, k ), d in sorted( per.items() ) },
             'closer_to_other_branch' : flagged }

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output' )
    stored = json.loads( ( out / 'phonons.json' ).read_text() )
    res = { 'representations' : {
        name : { 'classes' : list( cl ), 'labels' : {
            k : { 'characters' : list( v[0] ), 'mulliken' : v[1] }
            for k, v in tab.items() } }
        for name, ( cl, _, tab ) in chartab.items() } }
    keep = {}
    for key, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-1143_phonopy_params.yaml.xz' ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-1143_force_constants.json.xz' ) ) ):
        res[key], rows = {}, []
        for name, hr in calc.directions.items():
            r, F, ordered = analyse( ph, name, hr, TOL[key] )
            # The branches must be those of output/phonons.json (the
            # series of the dispersion plot):
            ref = np.array( stored[key]['bands'][name]['branches'] ).T
            r['same_as_phonons_json'] = bool( np.abs( F - ref ).max()
                                              < 1e-3 )
            res[key][name] = r
            rows += compare( name, ordered )
            keep[key, name] = ordered
        res[key]['schober'] = summary( rows )
    # phonondb - MP per label and number: largest difference, and its xi.
    res['phonondb_minus_mp'] = {}
    for name in calc.directions:
        a, b = keep['phonondb', name], keep['mp', name]
        res['phonondb_minus_mp'][name] = {
            f'{lbl} {k + 1}' : [ round( float( d[i] ), 2 ), float( xi[i] ) ]
            for lbl in a for k, d in enumerate( ( a[lbl] - b[lbl] ).T )
            for i in ( int( np.argmax( np.abs( d ) ) ), ) }
    ( out / 'branch_labels.json' ).write_text( json.dumps( res, indent = 1 )
                                               + '\n' )
    for key in ( 'phonondb', 'mp' ):
        for name in calc.directions:
            r = res[key][name]
            ch = sum( not isinstance( b['number'], int )
                      for b in r['branches'] )
            print( f'{key} {name}: counts {r["counts"]}, branches of '
                   f'phonons.json {r["same_as_phonons_json"]}, crossings on '
                   f'the grid {len( r["mixed_sets"] )}, number changes along '
                   f'{ch} branches, character deviation '
                   f'{r["character_deviation"]:.0e}' )
            print( '  smallest gap within a label [THz, xi]:',
                   r['smallest_gap_same_label'] )
            if r['avoided_crossings']:
                print( '  numbers swapped along branches [label, k, k+1, '
                       'xi, smallest gap THz]:', r['avoided_crossings'] )
        s = res[key]['schober']
        print( f'{key} against Schober 1993, same label and number: above '
               f'8.5 THz calculated/measured-1 '
               f'{100 * s["optical_mean_rel"]:+.1f}% (rms '
               f'{100 * s["optical_rms_rel"]:.1f}%, {s["optical_n"]} '
               f'values), {len( s["closer_to_other_branch"] )} values closer '
               f'to another branch of the label (calculated times '
               f'{s["scale"]})' )

if __name__ == '__main__':
    main()
