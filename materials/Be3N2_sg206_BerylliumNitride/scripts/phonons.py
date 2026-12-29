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

# Fetches the input files: the data file as it is in NCrystal, the CIF files
# of the three UF6 structures in COD (Levy et al. 1976, single crystal

# Phonons of alpha-Be3N2 from phonondb (mp-18337, PBEsol, force constants
# of the conventional cell of 80 atoms, no Born charges) and from the force
# constants of the Materials Project (mp-18337, VASP and pheasy, 2x2x2
# primitive cells of 320 atoms, with its Born charges): VDOS per element and
# per principal axis of the displacements of each site, and the
# displacements (uij) at 293K and 20K. Both use another origin or hand than
# the setting of the data file (found by phonons.match_setting).
#
# The meshes are kept small (memory), so the msd of phonopy here are a
# little low (they rise slowly with the mesh, see README.md): the msd
# compared are those of the curves, as NCrystal computes them.

import json
import lzma

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

a = 8.14518
sites = { 'Be' : ( 0.3865, 0.1465, 0.3758 ), 'N1' : ( 0.9785, 0, 0.25 ),
          'N2' : ( 0.25, 0.25, 0.25 ) }
# Mesh length (Aa) of the uij and per-axis curves, and the most q-points
# times atoms of the element curves (see phonons.analyse).
LENGTH, DOS_QMAX = 50.0, 6e5
NAC_FACTOR = 14.399652 # e^2/(4 pi eps0) in eV Aa, for VASP units

def info():
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 206 )
    c.set_atomsites( [ ( lbl[0] if lbl[0] == 'N' else lbl, *p )
                       for lbl, p in sites.items() ] )
    for el in ( 'Be', 'N' ):
        c.set_dyninfo_debyetemp( el, 900 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def with_nac( ph, f ):
    # Born charges and dielectric tensor of the Materials Project (same
    # atoms in the same order as its force constants, checked).
    d = json.loads( f.read_text() )
    assert d['species'] == list( ph.primitive.symbols )
    dp = np.array( d['frac_coords'] ) - ph.primitive.scaled_positions
    assert np.abs( dp - np.round( dp ) ).max() < 1e-5
    ph.nac_params = { 'born' : np.array( d['born'] ),
                      'dielectric' : np.array( d['epsilon'] ),
                      'factor' : NAC_FACTOR }
    return ph

def match( ph, inf, conv ):
    # As phonons.match_setting, for a unit cell of phonopy which may be the
    # primitive one: rotation R (signed permutation of the cubic axes) and
    # shift t (fractions of the unit cell of phonopy) such that R @ p, in
    # the conventional cell conv (rows, Aa, the cartesian axes of phonopy),
    # plus t are the positions of the atoms of the Info at p.
    import itertools
    uc = ph.unitcell
    to_uc = np.linalg.inv( uc.cell.T ) @ conv.T
    ours = [ ( ai.atomData.displayLabel(), np.array( p ) )
             for ai in inf.atominfos for p in ai.positions ]
    syms = np.array( uc.symbols )
    best = None
    for perm in itertools.permutations( range( 3 ) ):
        for signs in itertools.product( ( 1, -1 ), repeat = 3 ):
            R = np.zeros( ( 3, 3 ) )
            for i, j in enumerate( perm ):
                R[i, j] = signs[i]
            el0, p0 = ours[0]
            for q in uc.scaled_positions[ syms == el0 ]:
                t = q - to_uc @ R @ p0
                dev = 0.0
                for el, p in ours:
                    d = uc.scaled_positions[ syms == el ] - ( to_uc @ R @ p
                                                              + t )
                    d -= np.round( d )
                    dev = max( dev, np.linalg.norm( d @ uc.cell,
                                                    axis = 1 ).min() )
                    if best and dev >= best[0]:
                        break
                if not best or dev < best[0]:
                    best = ( dev, R, t % 1.0 )
    if best[0] > 0.2:
        raise SystemExit( f'no setting of phonopy matches (deviation '
                          f'{best[0]:.3f} Aa)' )
    return best

def one( ph, inf ):
    # Conventional cubic cell of phonopy's cell (the unit cell itself, or
    # twice the body centred primitive one).
    uc = ph.unitcell.cell
    if np.allclose( uc, np.diag( np.diag( uc ) ) ):
        conv, cell = uc, None
    else:
        conv = np.eye( 3 ) * 2 * abs( uc[0, 0] )
        cell = conv
    dev, rot, shift = match( ph, inf, conv )
    kw = { 'sites' : sites, 'rotation' : rot, 'shift' : shift,
           'cell' : cell, 'length' : LENGTH }
    res = phonons.analyse( ph, temperature = 293.0, dos_qmax = DOS_QMAX,
                           **kw )
    r20 = phonons.analyse( ph, temperature = 20.0, dos_qmax = 1.0, **kw )
    res['uij_20K'] = { k : v['uij'] for k, v in r20['sites'].items() }
    res['msd_20K'] = { k : v['msd'] for k, v in r20['elements'].items() }
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist(),
                       'max_deviation_Aa' : round( float( dev ), 4 ) }
    res['phonopy_a'] = round( float( conv[0, 0] ), 5 )
    return res

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    inf = info()
    res = { 'phonondb' : one( phonons.load(
        inp / 'phonondb_mp-18337_phonopy_params.yaml.xz' ), inf ) }
    mp = phonons.load_mp( inp / 'mp-18337_force_constants.json.xz' )
    res['mp'] = one( with_nac( mp, inp / 'mp-18337_born.json' ), inf )
    with lzma.open( inp / 'mp-18337_force_constants.json.xz' ) as f:
        res['mp']['supercell_matrix'] = json.load( f )['supercell_matrix']
    for key, title in ( ( 'phonondb', 'Be3N2 from phonondb mp-18337 '
                          '(PBEsol)' ),
                        ( 'mp', 'Be3N2 from the force constants of '
                          'mp-18337 (VASP, pheasy, Born charges)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
