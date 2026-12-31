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


# Shapes of the displacements (uij divided by Ueq) of the four sites: those
# of the measured refinements at room temperature (transformed to the
# setting and representative positions of the data file) against those of
# phonondb and of the Materials Project (scripts/uij_shapes.py, several
# meshes and cut-offs). Also the neutron refinement of Jarosch and Heger
# 1986 (input/jarosch1986_table1.csv). Prints the differences, and plots
# the principal values.

import csv
import itertools
import json
import re

import numpy as np
import spglib
from phonons import sites

from ncdataprep import compare, matutils, plots

hall = 296
cell = ( 4.96062, 7.97006, 5.74181 )
# Multiplicities of the sites:
multiplicity = { 'Ca' : 4, 'C' : 4, 'O1' : 4, 'O2' : 8 }
# CIF files with anisotropic displacements at room temperature (all X-ray),
# and the sites left out (not positive definite):
refinements = {
    'Bevan 2002' : ( 'cod_2103119.cif', () ),
    'Antao 2009' : ( 'cod_9013799.cif', () ),
    'Dal Negro 1971' : ( 'cod_9000229.cif', () ),
    'de Villiers 1971' : ( 'cod_5000085.cif', () ),
    'Caspi 2005' : ( 'cod_2100187.cif', ( 'O2', ) ),
    'Pokroy 2007 (COD 4001361)' : ( 'cod_4001361.cif', () ),
    'Pokroy 2007 (COD 4001363)' : ( 'cod_4001363.cif', () ) }
NEUTRON = 'Jarosch 1986 (neutron)'
JAROSCH_CELL = ( 4.9611, 7.9672, 5.7407 )
CANDIDATES = { 'mp' : 'Materials Project', 'phonondb' : 'phonondb' }
# Mesh (index in output/uij_shapes.json) and cut-off (THz) of the shapes
# compared:
MESH, FMIN = 3, '0.05'

def number( s ):
    return float( re.sub( r'\(\d+\)$', '', s ) )

def read_cif( name ):
    # Cell lengths, and the loops of atom sites ({first column: rows as
    # dicts}), of a CIF file in input/.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    abc = [ number( ln.split()[1] ) for c in 'abc' for ln in lines
            if ln.startswith( f'_cell_length_{c} ' ) ]
    out = {}
    i = 0
    while i < len( lines ):
        if lines[i].strip() != 'loop_':
            i += 1
            continue
        i += 1
        cols = []
        while lines[i].startswith( '_' ):
            cols.append( lines[i].strip() )
            i += 1
        if not cols[0].startswith( '_atom_site' ):
            continue
        rows = []
        while i < len( lines ) and lines[i].strip() and \
                not lines[i].startswith( ( '_', 'loop_', '#' ) ):
            rows.append( dict( zip( cols, lines[i].split(), strict = True ) ) )
            i += 1
        out[cols[0]] = rows
    return abc, out

def cif_sites( name ):
    # Cell lengths and {label: (fractional position, uij as a 3x3 matrix)} of
    # a CIF file, with a fix for COD 5000085 (de Villiers 1971): U23 of O2 is
    # -0.00695 Aa^2 there, from beta23 = -0.003(4) as printed in Table 1 of the
    # publication, but the r.m.s. displacements of Table 3 (0.079, 0.106,
    # 0.119 Aa) need beta23 = -0.0003 (-0.00695 gives 0.070, 0.084, 0.140).
    abc, lp = read_cif( name )
    pos = { r['_atom_site_label'] : np.array( [
        number( r[f'_atom_site_fract_{c}'] ) for c in 'xyz' ] )
        for rows in lp.values() for r in rows if '_atom_site_label' in r }
    out = {}
    for r in lp['_atom_site_aniso_label']:
        lbl = r['_atom_site_aniso_label']
        u = [ number( r[f'_atom_site_aniso_U_{c}'] )
              for c in ( '11', '22', '33', '12', '13', '23' ) ]
        if name == 'cod_5000085.cif' and lbl == 'O2':
            assert u[5] == -0.00695
            u[5] = -0.0003 * abc[1] * abc[2] / ( 2 * np.pi**2 )
        out[lbl] = ( pos[lbl], matrix( u ) )
    return abc, out

def jarosch_sites():
    # Cell lengths and {label: (fractional position, uij as a 3x3 matrix)} of
    # Table 1 of Jarosch and Heger 1986 (values x 1e-5). Orthorhombic, so
    # U_ij = beta_ij a_i a_j / (2 pi^2).
    lines = [ ln for ln in ( matutils.subdir( 'input' )
                             / 'jarosch1986_table1.csv' ).read_text()
              .splitlines() if not ln.startswith( '#' ) ]
    a = np.array( JAROSCH_CELL )
    out = {}
    for r in csv.DictReader( lines ):
        b = [ 1e-5 * float( r[f'beta{c}'] )
              for c in ( '11', '22', '33', '12', '13', '23' ) ]
        B = matrix( b )
        out[r['atom']] = ( 1e-5 * np.array( [ float( r[c] ) for c in 'xyz' ] ),
                           B * np.outer( a, a ) / ( 2 * np.pi**2 ) )
    return JAROSCH_CELL, out

def matrix( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def ops():
    s = spglib.get_symmetry_from_database( hall )
    return list( zip( s['rotations'], s['translations'], strict = True ) )

def to_setting( abc, cs, tol = 0.03 ):
    # {site: uij} of the atoms of a CIF file at the representative positions
    # of the data file. The CIF may use other axes (a permutation, as for the
    # pseudo-orthorhombic cell of Bevan et al. 2002, refined in P-1), origin
    # or hand (a sign change and half shift of each axis): the one which maps
    # all atoms onto sites of the data file is applied, then the operation of
    # the space group which maps each atom onto the position listed. Atoms
    # which map onto the same site (only in P-1) are averaged. All cells are
    # orthogonal, so the uij transform as cartesian tensors.
    found = []
    for perm in itertools.permutations( range( 3 ) ):
        P = np.eye( 3 )[list( perm )]
        if np.abs( P @ abc / cell - 1 ).max() > 0.01:
            continue
        for signs in itertools.product( ( 1, -1 ), repeat = 3 ):
            for t in itertools.product( ( 0, 0.5 ), repeat = 3 ):
                S = np.diag( signs ) @ P
                res = {}
                for lbl, ( p, U ) in cs.items():
                    q = S @ p + t
                    for s in sites:
                        if s.rstrip( '12' ) != lbl.rstrip( '0123456789' ):
                            continue
                        # All operations onto the site, so that the uij of
                        # P-1 get the symmetry of the site:
                        Ms = [ R @ S for R, tau in ops() if np.abs(
                            ( d := R @ q + tau - np.asarray( sites[s] ) )
                            - np.round( d ) ).max() < tol ]
                        if Ms:
                            res.setdefault( s, [] ).append( np.mean(
                                [ M @ U @ M.T for M in Ms ], axis = 0 ) )
                            break
                if sum( len( v ) for v in res.values() ) == len( cs ):
                    found.append( { s : np.mean( v, axis = 0 )
                                    for s, v in res.items() } )
    assert found
    for r in found[1:]:
        assert all( np.allclose( r[k], found[0][k], atol = 1e-12 )
                    for k in r )
    return found[0]

def measured( neutron = True ):
    # {refinement: {site: uij (3x3)}}, in the setting of the data file: the
    # X-ray refinements, and the neutron one with neutron = True.
    out = {}
    for lbl, ( name, skip ) in refinements.items():
        u = to_setting( *cif_sites( name ) )
        assert set( u ) == set( sites )
        for s, U in u.items():
            assert s in skip or np.linalg.eigvalsh( U ).min() > 0, ( lbl, s )
        out[lbl] = { s : U for s, U in u.items() if s not in skip }
    if neutron:
        out[NEUTRON] = to_setting( *jarosch_sites() )
    return out

def calculated( mesh = MESH, fmin = FMIN ):
    # {candidate: {site: uij (3x3)}} of scripts/uij_shapes.py.
    d = json.loads( ( matutils.subdir( 'output' ) / 'uij_shapes.json' )
                    .read_text() )
    return { CANDIDATES[k] : { s : matrix( u ) for s, u in
                               v[mesh]['uij'][fmin].items() }
             for k, v in d.items() }, d

def shape( U ):
    return 3 * U / np.trace( U )

def dist( U, V ):
    # Difference of the shapes: Frobenius norm of the difference of uij/Ueq,
    # over sqrt(3) (so about the rms difference of the principal values,
    # relative to Ueq).
    return float( np.linalg.norm( shape( U ) - shape( V ) ) / np.sqrt( 3 ) )

def overall( a, b ):
    # rms of dist over the sites both have, weighted by multiplicity.
    s = [ k for k in a if k in b ]
    return float( np.sqrt( sum( multiplicity[k] * dist( a[k], b[k] )**2
                                for k in s )
                           / sum( multiplicity[k] for k in s ) ) )

def anisotropy( U ):
    return matutils.anisotropy( np.linalg.eigvalsh( U ) )

def fmt( x ):
    return f'{x:.2f}'

def table( meas, calc ):
    # Rows (name, per site, overall) of the differences of the shapes.
    sl = list( sites )
    print( 'Shape differences (|uij/Ueq - uij/Ueq|_F/sqrt3), per site '
           + ' '.join( sl ) + ', overall (rms by multiplicity):' )
    for cl, c in calc.items():
        for ml, m in meas.items():
            print( f'  {cl} vs {ml}: ' + ' '.join(
                fmt( dist( c[s], m[s] ) ) if s in m else '-' for s in sl )
                   + f', overall {fmt( overall( c, m ) )}' )
    a, b = calc.values()
    print( '  Materials Project vs phonondb: ' + ' '.join(
        fmt( dist( a[s], b[s] ) ) for s in sl )
           + f', overall {fmt( overall( a, b ) )}' )
    pairs = list( itertools.combinations( meas, 2 ) )
    print( 'Between the refinements:' )
    for a, b in pairs:
        print( f'  {a} vs {b}: ' + ' '.join(
            fmt( dist( meas[a][s], meas[b][s] ) ) if s in meas[a]
            and s in meas[b] else '-' for s in sl )
               + f', overall {fmt( overall( meas[a], meas[b] ) )}' )
    print( 'Anisotropy per site ' + ' '.join( sl ) + ':' )
    for lbl, u in ( *meas.items(), *calc.items() ):
        print( f'  {lbl}: ' + ' '.join( fmt( anisotropy( u[s] ) ) if s in u
                                        else '-' for s in sl ) )

def numbers( meas, calc ):
    # {candidate: overall differences to the refinements}, and the overall
    # differences between pairs of refinements.
    d = { cl : [ overall( c, m ) for m in meas.values() ]
          for cl, c in calc.items() }
    return d, [ overall( meas[a], meas[b] )
                for a, b in itertools.combinations( meas, 2 ) ]

def summary( meas, calc ):
    # Mean over the refinements of the overall difference of each candidate,
    # the number of refinements each candidate is closer to, and the median
    # of the overall differences between pairs of refinements.
    d, pairs = numbers( meas, calc )
    n = sum( a < b for a, b in zip( d['Materials Project'], d['phonondb'],
                                    strict = True ) )
    print( 'Overall difference to the refinements: '
           + ', '.join( f'{cl} mean {np.mean( v ):.2f} (range '
                        f'{min( v ):.2f} to {max( v ):.2f})'
                        for cl, v in d.items() )
           + f'. Materials Project closer for {n} of {len( meas )}'
           f' refinements. Between refinements: median'
           f' {np.median( pairs ):.2f} (range {min( pairs ):.2f} to'
           f' {max( pairs ):.2f}).' )
    return d, pairs

def convergence( meas, raw ):
    # Against mesh and cut-off, for each candidate: the overall difference of
    # the shapes to those of the mesh and cut-off compared, the mean overall
    # difference to the refinements, that to Bevan 2002, the anisotropy and
    # Ueq of the sites.
    print( 'Mesh and cut-off dependence (overall shape difference to the mesh'
           ' and cut-off compared, mean to the refinements, to Bevan 2002;'
           ' anisotropy and Ueq of ' + ' '.join( sites ) + '):' )
    for key, runs in raw.items():
        ref = { s : matrix( u ) for s, u in runs[MESH]['uij'][FMIN].items() }
        for r in runs:
            for fm, us in r['uij'].items():
                u = { s : matrix( v ) for s, v in us.items() }
                mesh = 'x'.join( map( str, r['mesh'] ) )
                print( f'  {CANDIDATES[key]} {mesh}'
                       f' ({r["fraction_imaginary"]:.2%} of modes imaginary),'
                       ' cut-off'
                       f' {fm} THz: {overall( u, ref ):.3f}, ' + fmt( np.mean(
                           [ overall( u, m ) for m in meas.values() ] ) )
                       + f', {fmt( overall( u, meas["Bevan 2002"] ) )}; '
                       + ' '.join( fmt( anisotropy( u[s] ) ) for s in sites )
                       + ', Ueq ' + ' '.join( f'{np.trace( u[s] ) / 3:.5f}'
                                              for s in sites ) )

def plot( meas, calc, raw ):
    # Principal values of uij/Ueq per site, sorted, for each refinement and
    # candidate.
    mesh = 'x'.join( map( str, raw['mp'][MESH]['mesh'] ) )
    labels = { 'Materials Project' : compare.proposed(
        f'Materials Project (mp-4626), mesh {mesh}' ),
               'phonondb' : compare.candidate( 'phonondb (mp-4626)' ) }
    plt = plots.plt()
    fig, axs = plt.subplots( 1, len( sites ), figsize = ( 7.0, 4.0 ),
                             sharey = True, layout = 'constrained' )
    for ax, s in zip( axs, sites, strict = True ):
        for ( lbl, m ), mk in zip( meas.items(), 'osDv^<>*', strict = True ):
            if s in m:
                ax.plot( range( 3 ), np.linalg.eigvalsh( shape( m[s] ) ),
                         mk, ms = 4, mfc = 'none', color = 'k',
                         label = compare.measured( lbl ) )
        for ( lbl, c ), st in zip( calc.items(), compare.styles(
                [ labels[k] for k in calc ] ), strict = True ):
            ax.plot( range( 3 ), np.linalg.eigvalsh( shape( c[s] ) ),
                     label = labels[lbl], **st )
        ax.set_title( s, loc = 'left' )
        ax.set_xticks( range( 3 ), [ 'smallest', 'middle', 'largest' ] )
    axs[0].set_ylabel( 'Principal values of uij / Ueq' )
    fig.legend( *axs[0].get_legend_handles_labels(), frameon = False,
                fontsize = 6, ncol = 3, loc = 'outside lower center' )
    plots.save( fig, 'uij_shapes.svg' )

def main():
    meas = measured()
    calc, raw = calculated()
    for lbl, m in meas.items():
        print( f'{lbl}, in the setting of the data file: ' + ', '.join(
            f'{s} ' + ' '.join( f'{m[s][a, b]:.5f}' for a, b in (
                ( 0, 0 ), ( 1, 1 ), ( 2, 2 ), ( 0, 1 ), ( 0, 2 ), ( 1, 2 ) ) )
            for s in m ) )
    table( meas, calc )
    summary( meas, calc )
    convergence( meas, raw )
    plot( meas, calc, raw )

if __name__ == '__main__':
    main()
