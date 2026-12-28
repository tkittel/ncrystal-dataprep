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


# Measured data of LiFePO4 from input/: displacements (uij) at room
# temperature of four refinements, and the zone-centre TO modes of
# Stanislavchuk et al. 2017 (Table I).

import csv
import re

import numpy as np

from ncdataprep import matutils

# Multiplicities of the sites (Pnma: 4a, 4c, 8d).
mult = { 'Li' : 4, 'Fe' : 4, 'P' : 4, 'O1' : 4, 'O2' : 4, 'O3' : 8 }

def _num( s ):
    return float( re.sub( r'\(\d+\)', '', s ) )

def cif_uij( name ):
    # {site: [U11,U22,U33,U12,U13,U23]} from the aniso loop of a CIF file,
    # sites named as in mult (labels Li1, Fe1, Fe2, P1 mapped).
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = next( k for k, line in enumerate( lines )
              if line.strip() == '_atom_site_aniso_label' )
    cols = []
    k = i
    while lines[k].strip().startswith( '_' ):
        cols.append( lines[k].strip() )
        k += 1
    out = {}
    while k < len( lines ) and lines[k].strip() and not lines[k].startswith(
            ( 'loop_', '_' ) ):
        t = lines[k].split()
        d = dict( zip( cols, t, strict = True ) )
        lbl = d['_atom_site_aniso_label']
        site = lbl if lbl in mult else re.sub( r'\d+$', '', lbl )
        out[site] = [ _num( d[f'_atom_site_aniso_U_{ij}'] ) for ij in
                      ( '11', '22', '33', '12', '13', '23' ) ]
        k += 1
    return out

def toft_petersen():
    out = {}
    f = matutils.subdir( 'input' ) / 'toftpetersen2015_table1.csv'
    with f.open() as f:
        for r in csv.DictReader( f ):
            out[r['Atom']] = [ 0.01 * _num( r[k] ) for k in
                               ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' ) ]
    return out

def uij_sets():
    # (label, temperature, probe, {site: uij}) of the measured refinements.
    return (
        ( 'Janssen et al. 2013 (COD 4001849)', 293, 'neutron',
          cif_uij( 'cod_4001849.cif' ) ),
        ( 'Toft-Petersen et al. 2015', 300, 'neutron', toft_petersen() ),
        ( 'Janssen et al. 2013 (COD 4001847)', 293, 'X-ray',
          cif_uij( 'cod_4001847.cif' ) ),
        ( 'Dal Bo and Hatert 2012 (COD 2018541)', 293, 'X-ray',
          cif_uij( 'cod_2018541.cif' ) ) )

def ueq( u ):
    return ( u[0] + u[1] + u[2] ) / 3

def element_ueq( s ):
    # Ueq per element, averaged over its sites by multiplicity.
    out = {}
    for el in ( 'Li', 'Fe', 'P', 'O' ):
        ss = [ k for k in s if k.rstrip( '123' ) == el ]
        out[el] = sum( mult[k] * ueq( s[k] ) for k in ss ) / sum(
            mult[k] for k in ss )
    return out

def _table1( column ):
    # {axis: [(mode number, or None for the c-axis feature without one,
    # omega0 in cm-1)]} of a column of Table I of Stanislavchuk et al. 2017,
    # polarised along a, b, c (B3u, B2u, B1u). Empty cells are left out.
    f = matutils.subdir( 'input' ) / 'stanislavchuk2017_table1.csv'
    out = { 'a' : [], 'b' : [], 'c' : [] }
    with f.open() as fh:
        for r in csv.DictReader( fh ):
            if r[column]:
                n = int( r['mode'] ) if r['mode'] else None
                out[r['polarisation']].append( ( n, float( r[column] ) ) )
    return out

def to_modes():
    # The measured TO modes at 300K.
    return _table1( 'exp_omega0' )

def matrix( u ):
    u11, u22, u33, u12, u13, u23 = u
    return np.array( [ [ u11, u12, u13 ], [ u12, u22, u23 ],
                       [ u13, u23, u33 ] ] )

def anisotropy( u ):
    return matutils.anisotropy( np.linalg.eigvalsh( matrix( u ) ) )

def to_modes_dft():
    # The hybrid DFT modes of the publication at the 300K cell.
    return _table1( 'theory_exptcell_omega0' )
