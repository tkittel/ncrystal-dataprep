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


# Measured data of YBa2Cu3O7 from input/: displacements of Schweiss et al.
# 1994 (twinned single crystals, 45 to 296K) and of the CIF files, the
# zone-centre modes of Bohnen et al. 2003 (Raman, infrared, neutron, and
# their DFT), and the heat capacity of Robie and Hemingway 1994. Sites are
# labelled as by Williams et al. 1988: O1 chain (0,1/2,0), O2 plane
# (1/2,0,z), O3 plane (0,1/2,z), O4 apical (0,0,z).

import csv
import re

import numpy as np

from ncdataprep import matutils

# Multiplicities of the sites (Pmmm: 1h, 2t, 1a, 2q, 1e, 2s, 2r, 2q).
mult = { 'Y' : 1, 'Ba' : 2, 'Cu1' : 1, 'Cu2' : 2, 'O1' : 1, 'O2' : 2,
         'O3' : 2, 'O4' : 2 }
ELEMENTS = ( 'Y', 'Ba', 'Cu', 'O' )
SCHWEISS_T = ( 296, 90, 45 )

def element( site ):
    return site.rstrip( '1234' )

def _num( s ):
    return float( re.sub( r'\(\d+\)', '', s ) )

def _rows( name ):
    f = matutils.subdir( 'input' ) / name
    return list( csv.DictReader( ln for ln in f.read_text().splitlines()
                                 if not ln.startswith( '#' ) ) )

def schweiss( column = 'O6.98_s1' ):
    # {T: {site: [U11, U22, U33]}} of Table II of Schweiss et al. 1994, of
    # the crystal YBa2Cu3O6.98 (sample 1). Twinned crystals: their u11=u22
    # is the mean over a and b. Their apical O1 is O4 in these scripts,
    # their chain O4 is O1. Their plane O2 (O3 tied to it) has u11
    # perpendicular to the Cu-O bond in the plane and u22 along it: O2 (bond
    # along a) and O3 (bond along b).
    r = { ( x['atom'], x['parameter'] ) : x for x in _rows(
        'schweiss1994_table2.csv' ) }
    out = {}
    for t in SCHWEISS_T:
        c = f'{column}_{t}K'
        def v( a, p, c = c ):
            return float( r[( a, p )][c] )
        s = {}
        for ours, theirs in ( ( 'Y', 'Y' ), ( 'Ba', 'Ba' ), ( 'Cu1', 'Cu1' ),
                              ( 'Cu2', 'Cu2' ), ( 'O4', 'O1' ) ):
            ab = v( theirs, 'u11=u22' )
            s[ours] = [ ab, ab, v( theirs, 'u33' ) ]
        perp, par, cc = ( v( 'O2', p ) for p in ( 'u11', 'u22', 'u33' ) )
        s['O2'] = [ par, perp, cc ]
        s['O3'] = [ perp, par, cc ]
        s['O1'] = [ v( 'O4', p ) for p in ( 'u11', 'u22', 'u33' ) ]
        out[t] = s
    return out

def schweiss_esd( column = 'O6.98_s1' ):
    # Standard deviations of schweiss(), as {T: {site: [e11, e22, e33]}}.
    r = { ( x['atom'], x['parameter'] ) : x for x in _rows(
        'schweiss1994_table2.csv' ) }
    out = {}
    for t in SCHWEISS_T:
        c = f'esd_{column}_{t}K'
        def e( a, p, c = c ):
            return 1e-4 * float( r[( a, p )][c] )
        s = {}
        for ours, theirs in ( ( 'Y', 'Y' ), ( 'Ba', 'Ba' ), ( 'Cu1', 'Cu1' ),
                              ( 'Cu2', 'Cu2' ), ( 'O4', 'O1' ) ):
            s[ours] = [ e( theirs, 'u11=u22' ) ] * 2 + [ e( theirs, 'u33' ) ]
        perp, par, cc = ( e( 'O2', p ) for p in ( 'u11', 'u22', 'u33' ) )
        s['O2'] = [ par, perp, cc ]
        s['O3'] = [ perp, par, cc ]
        s['O1'] = [ e( 'O4', p ) for p in ( 'u11', 'u22', 'u33' ) ]
        out[t] = s
    return out

def schweiss_chain_occupancy( t = 296 ):
    r = { ( x['atom'], x['parameter'] ) : x for x in _rows(
        'schweiss1994_table2.csv' ) }
    return float( r[( 'O4', 'occ' )][f'O6.98_s1_{t}K'] )

# Positions of the sites (fractional, z only where free), to name the sites
# of a CIF file as in these scripts.
def _site_by_position( el, x, y, z ):
    if el == 'O':
        if abs( z ) < 1e-3:
            return 'O1'
        if abs( x ) < 1e-3 and abs( y ) < 1e-3:
            return 'O4'
        return 'O2' if abs( x - 0.5 ) < 1e-3 else 'O3'
    if el == 'Cu':
        return 'Cu1' if abs( z ) < 1e-3 else 'Cu2'
    return el

def cif_sites( name ):
    # {site: (x, y, z, occupancy, [U11, U22, U33, U12, U13, U23] or None)}
    # of a CIF file in input/, sites named as in these scripts (by position).
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    def loop( first ):
        i = next( k for k, ln in enumerate( lines )
                  if ln.strip() == first )
        cols, k = [], i
        while lines[k].strip().startswith( '_' ):
            cols.append( lines[k].strip() )
            k += 1
        rows = []
        while k < len( lines ) and lines[k].strip() and not lines[k].strip(
        ).startswith( ( 'loop_', '_' ) ):
            rows.append( dict( zip( cols, lines[k].split(), strict = True ) ) )
            k += 1
        return rows
    aniso = { d['_atom_site_aniso_label'] : [ _num( d[
        f'_atom_site_aniso_U_{ij}'] ) for ij in ( '11', '22', '33', '12',
                                                  '13', '23' ) ]
              for d in loop( '_atom_site_aniso_label' ) } if any(
        ln.strip() == '_atom_site_aniso_label' for ln in lines ) else {}
    out = {}
    for d in loop( '_atom_site_label' ):
        el = re.sub( r'[^A-Za-z]', '', d['_atom_site_type_symbol'] )
        x, y, z = ( _num( d[f'_atom_site_fract_{k}'] ) for k in 'xyz' )
        occ = _num( d.get( '_atom_site_occupancy', '1' ) )
        out[_site_by_position( el, x, y, z )] = ( x, y, z, occ, aniso.get(
            d['_atom_site_label'] ) )
    return out

def uij_sets():
    # (label, temperature or None, probe, {site: [U11, U22, U33]}) of the
    # refinements with anisotropic displacements at room temperature.
    s = schweiss()[296]
    def diag( name ):
        return { k : v[4][:3] for k, v in cif_sites( name ).items() }
    return ( ( 'Schweiss et al. 1994', 296, 'neutron, twinned single crystal',
               s ),
             ( 'Williams et al. 1988 (COD 1000030)', 297, 'neutron and X-ray'
               ' powder', diag( 'cod_1000030.cif' ) ),
             ( 'Sullivan et al. 1993 (COD 1008649)', None, 'X-ray, untwinned'
               ' single crystal', diag( 'cod_1008649.cif' ) ) )

def ueq( u ):
    return ( u[0] + u[1] + u[2] ) / 3

def element_ueq( s, occupancy = None ):
    # Ueq per element, averaged over its sites by multiplicity (times the
    # occupancy of the chain O1, if given).
    w = dict( mult )
    if occupancy:
        w['O1'] = mult['O1'] * occupancy
    out = {}
    for el in ELEMENTS:
        ss = [ k for k in s if element( k ) == el ]
        out[el] = sum( w[k] * ueq( s[k] ) for k in ss ) / sum(
            w[k] for k in ss )
    return out

# Sites named in the tables of Bohnen et al. 2003 (O(1) chain, O(4) apical,
# as in these scripts).
_BOHNEN_SITES = { 'Y' : 'Y', 'Ba' : 'Ba', 'Cu(1)' : 'Cu1', 'Cu(2)' : 'Cu2',
                  'O(1)' : 'O1', 'O(2)' : 'O2', 'O(3)' : 'O3', 'O(4)' : 'O4' }

def bohnen_character( label ):
    # (sites, phase of the c displacements of O2 and O3 or 0) of a mode
    # label of Bohnen et al. 2003, e.g. "Y/Cu(2)" or "O(2)+O(3)".
    if '+' in label or ( '-' in label and label.count( 'O(' ) == 2 ):
        a, b = re.split( r'[+-]', label )
        return ( _BOHNEN_SITES[a], _BOHNEN_SITES[b] ), ( 1 if '+' in label
                                                         else -1 )
    return tuple( _BOHNEN_SITES[x] for x in label.split( '/' ) ), 0

def _range( s ):
    # Midpoint and half width of a value printed as "14.4-14.8", or None.
    if not s or s in ( '-', 'silent' ):
        return None
    a = [ float( x ) for x in s.split( '-' ) ]
    return ( sum( a ) / len( a ), ( a[-1] - a[0] ) / 2 )

def raman():
    # Rows of Table II of Bohnen et al. 2003: irrep, label, DFT (meV),
    # FLAPW (meV), measured (midpoint, half width of the printed range).
    return [ { 'irrep' : r['symmetry'], 'label' : r['Mode'],
               'dft' : float( r['this work'] ), 'flapw' : float(
                   r['FLAPW[9]'] ), 'raman' : _range( r['Exp.[17]'] ) }
             for r in _rows( 'bohnen2003_table2.csv' ) ]

def odd():
    # Rows of Table III of Bohnen et al. 2003: irrep as printed, label, DFT,
    # neutron and infrared values (meV, or None for "-" and "silent").
    return [ { 'irrep' : r['symmetry'], 'label' : r['Mode'],
               'dft' : float( r['Theory'] ), 'neutron' : _range(
                   r['Neutron'] ), 'ir' : _range( r['IR'] ) }
             for r in _rows( 'bohnen2003_table3.csv' ) ]

def robie():
    # Table 7 of Robie and Hemingway 1994: T (K), Cp (J/(K mol) of
    # YBa2Cu3O6.9), without the enthalpy increments across a transition
    # (asterisk), sorted by temperature.
    r = [ ( float( x['T_K'] ), float( x['Cp_J_per_mol_K'] ) )
          for x in _rows( 'robie1994_table7.csv' ) if not x['asterisk'] ]
    r.sort()
    return np.array( [ x[0] for x in r ] ), np.array( [ x[1] for x in r ] )

def matrix( u ):
    u11, u22, u33, u12, u13, u23 = ( *u, 0, 0, 0 )[:6]
    return np.array( [ [ u11, u12, u13 ], [ u12, u22, u23 ],
                       [ u13, u23, u33 ] ] )

def anisotropy( u ):
    return matutils.anisotropy( np.linalg.eigvalsh( matrix( u ) ) )
