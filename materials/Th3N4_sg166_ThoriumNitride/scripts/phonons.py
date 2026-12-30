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



# Phonons of Th3N4 from the force constants and Born charges of phonondb
# (PBEsol) and of the Materials Project (pheasy), to check and replace the VDOS
# curves of the data file: VDOS per element and per principal axis of the
# displacements of each site (output/vdos_*.txt), msd per element (also on
# finer meshes), uij of the sites at 293K, harmonic Cv and entropy from mode
# sums, the frequencies at Gamma, the lowest frequencies near Gamma (without
# Born charges the acoustic branch of phonondb is slightly unstable there) and
# the phonon branches along high symmetry directions. phonondb also without the
# non-analytic term, as the curves of the data file were made from the 2018
# version of that entry. Sites as in the data file (Bowman and Arnold 1971).
# phonondb has the hexagonal cell (setting found with phonons.match_setting),
# the Materials Project the rhombohedral primitive cell (conventional cell
# built from it).

import json
import tarfile
import tempfile
from fractions import Fraction
from pathlib import Path

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 3.875, 'b' : 3.875, 'c' : 27.39, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = { 'Th1' : ( 0, 0, 0 ), 'Th2' : ( 0, 0, 0.2221 ),
          'N1' : ( 0, 0, 0.132 ), 'N2' : ( 0, 0, 0.3766 ) }
elements = ( 'Th', 'N' )
# Small meshes for the analysis, as memory is limited to well below 1 GB:
# the VDOS curves from a symmetry-reduced mesh of up to 1.5e6 q-points
# times atoms, smeared accordingly.
dos_qmax = 1.5e6

def info():
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '166:h' )
    c.set_atomsites( [ ( lbl[:-1], *p ) for lbl, p in sites.items() ] )
    for el in elements:
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def load( which, nac = True ):
    inp = matutils.subdir( 'input' )
    if which == 'mp':
        return phonons.load_mp( inp / 'mp-467_force_constants.json.xz' )
    ph = phonons.load( inp / 'phonondb_mp-467_phonopy_params.yaml.xz' )
    if not nac:
        ph.nac_params = None
    return ph

def load_2018( nac = False ):
    # A phonopy object from the phonondb files of 2018-04-17 (POSCAR-unitcell,
    # FORCE_SETS, the DIM and PRIMITIVE_AXIS of phonopy.conf, with BORN if
    # nac). Its phonopy.conf has no NAC tag.
    import phonopy
    tarball = ( matutils.subdir( 'input' )
                / 'phonondb_2018_materials-id-467-th3n4-r-3m-166.tar.lzma' )
    with tempfile.TemporaryDirectory() as t:
        with tarfile.open( tarball ) as tf:
            tf.extractall( t, filter = 'data' )
        d = next( Path( t ).glob( '*/phonopy.conf' ) ).parent
        conf = { k.strip() : v.split() for k, v in (
            line.split( '=' ) for line in
            ( d / 'phonopy.conf' ).read_text().splitlines() if '=' in line ) }
        mat = lambda k: np.array( # noqa: E731
            [ float( Fraction( x ) ) for x in conf[k] ] ).reshape( 3, 3 )
        ph = phonopy.load(
            unitcell_filename = str( d / 'POSCAR-unitcell' ),
            supercell_matrix = mat( 'DIM' ),
            primitive_matrix = mat( 'PRIMITIVE_AXIS' ),
            force_sets_filename = str( d / 'FORCE_SETS' ),
            born_filename = str( d / 'BORN' ) if nac else None,
            is_nac = nac, log_level = 0 )
    return ph, sorted( conf )

def compare_2018():
    # Largest difference of the frequencies (THz) of the 2018 files and of
    # the NIMS entry (both without the non-analytic term) on a 9^3 mesh, and
    # the tags of the 2018 phonopy.conf.
    old, conf = load_2018()
    new = load( 'phonondb', nac = False )
    f = []
    for ph in ( old, new ):
        ph.run_mesh( [ 9 ] * 3, is_gamma_center = True )
        f.append( ph.mesh.frequencies )
    return { 'max_frequency_difference_THz' : float( np.abs( f[0] - f[1] )
                                                     .max() ),
             'phonopy_conf_tags' : conf }

def uij_meshes( ph, which, lengths = ( 50.0, 80.0, 110.0 ) ):
    # Anisotropy and Ueq of the sites, and msd per element, at 293K for
    # meshes of these lengths (Aa, see phonons.mesh_numbers), as the soft
    # acoustic branches near Gamma make them depend on the mesh.
    out = []
    for length in lengths:
        kw = { 'temperature' : 293.0, 'sites' : sites, 'dos_qmax' : 2e5,
               'length' : length }
        if which == 'mp':
            kw['cell'] = conventional( ph )
        else:
            rot, shift = phonons.match_setting( ph, info() )
            kw.update( rotation = rot, shift = shift )
        r = phonons.analyse( ph, **kw )
        out.append( { 'mesh' : r['mesh'], 'msd' : { e : v['msd'] for e, v
                                                    in r['elements'].items() },
                      'sites' : { lbl : {
                          'anisotropy' : matutils.anisotropy(
                              [ a['U'] for a in s['axes'] ] ),
                          'U' : [ a['U'] for a in s['axes'] ] }
                                  for lbl, s in r['sites'].items() } } )
    return out

def conventional( ph ):
    # Hexagonal cell (rows, Aa) of the obverse setting of the rhombohedral
    # primitive cell a1, a2, a3 of phonopy, with a along x as in the data
    # file: the permutation of the vectors of the Materials Project (a1 at
    # -30 degrees from x) for which a1-a2 is along x.
    best = None
    for p in ( ( 0, 1, 2 ), ( 1, 2, 0 ), ( 2, 0, 1 ) ):
        a1, a2, a3 = ph.primitive.cell[list( p )]
        h = np.array( [ a1 - a2, a2 - a3, a1 + a2 + a3 ] )
        if best is None or abs( h[0][1] ) < abs( best[0][1] ):
            best = h
    return best

def run( ph, which ):
    kw = { 'temperature' : 293.0, 'sites' : sites, 'dos_qmax' : dos_qmax,
           'labels' : {} }
    if which == 'mp':
        kw['cell'] = conventional( ph )
    else:
        rot, shift = phonons.match_setting( ph, info() )
        kw.update( rotation = rot, shift = shift )
    res = phonons.analyse( ph, **kw )
    for lbl, s in res['sites'].items():
        ev = [ a['U'] for a in s['axes'] ]
        s['anisotropy'] = matutils.anisotropy( ev )
        s['label'] = lbl
    return res

def converged( ph, temperature = 293.0, meshes = ( 15, 21, 29, 37 ) ):
    # msd per element (Aa^2) of phonopy on Gamma-centred n^3 meshes of the
    # primitive cell. Modes below 0.05 THz left out, as in analyse.
    out = { 'meshes' : list( meshes ) }
    for n in meshes:
        ph.run_mesh( [ n ] * 3, is_gamma_center = True,
                     with_eigenvectors = True, is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.05 )
        d = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).mean( axis = 1 )
        for el in elements:
            sel = np.array( ph.primitive.symbols ) == el
            out.setdefault( el, [] ).append( float( d[sel].mean() ) )
    return out

def thermal( ph, temperatures, n = 29 ):
    # Harmonic Cv and entropy (J/(K mol Th3N4)) from mode sums on an n^3
    # mesh of the primitive cell (one formula unit).
    ph.run_mesh( [ n ] * 3, is_gamma_center = True )
    ph.run_thermal_properties( temperatures = temperatures, cutoff_frequency
                               = 0.05 )
    tp = ph.thermal_properties
    return { 'temperatures' : [ float( t ) for t in tp.temperatures ],
             'cv' : [ float( x ) for x in tp.heat_capacity ],
             'entropy' : [ float( x ) for x in tp.entropy ] }

def gamma( ph ):
    # Frequencies (THz) at Gamma: q=0 and the limits along c and along a
    # direction in the basal plane (LO split from TO with the non-analytic
    # term). Both cells have c along z.
    qs = [ [ 0, 0, 0 ] ] + [ ( ph.primitive.cell @ np.asarray( d ) ).tolist()
                             for d in ( ( 0, 0, 1e-5 ), ( 1e-5, 0, 0 ) ) ]
    ph.run_qpoints( qs )
    return [ [ round( float( x ), 4 ) for x in f ]
             for f in ph.qpoints.frequencies ]

# Directions of the branches, in reduced coordinates of the reciprocal
# lattice of the hexagonal cell: along c (Gamma-Z, to the zone boundary of
# the primitive cell at (0,0,3/2)), along a* (Gamma-M) and along a*+b*
# (Gamma-K, to (1/3,1/3,0)).
paths = { 'Gamma-Z' : ( 0, 0, 1.5 ), 'Gamma-M' : ( 0.5, 0, 0 ),
          'Gamma-K' : ( 1 / 3, 1 / 3, 0 ) }

def branches( ph, hexcell, n = 61 ):
    # Phonon energies (meV) along paths, from Gamma, at n points each
    # (xi from 0 to 1 along the path). The q of the hexagonal reciprocal
    # lattice are converted to that of phonopy's primitive cell.
    out = {}
    B = np.linalg.inv( hexcell ).T # rows: hexagonal reciprocal vectors
    P = ph.primitive.cell # rows: primitive vectors
    for name, end in paths.items():
        xi = np.linspace( 0, 1, n )
        qcart = np.outer( xi, B.T @ np.asarray( end ) ) # cartesian / 2 pi
        qprim = qcart @ P.T
        ph.run_qpoints( qprim.tolist() )
        f = ph.qpoints.frequencies * phonons.THZ2EV * 1e3
        out[name] = { 'xi' : xi.round( 4 ).tolist(),
                      'energy_meV' : f.T.round( 4 ).tolist() }
    return out

def lowest_near_gamma( ph, hexcell ):
    # Lowest frequency (THz) along a* and along c at small reduced q, to
    # show the unstable acoustic branch.
    B = np.linalg.inv( hexcell ).T
    P = ph.primitive.cell
    out = {}
    for name, d in ( ( 'a*', ( 1, 0, 0 ) ), ( 'c*', ( 0, 0, 1 ) ),
                     ( 'a*-b*', ( 1, -1, 0 ) ) ):
        xs = [ 0.002, 0.005, 0.01, 0.02, 0.05, 0.1 ]
        q = [ ( ( B.T @ ( x * np.asarray( d, dtype = float ) ) ) @ P.T )
              .tolist() for x in xs ]
        ph.run_qpoints( q )
        out[name] = { 'xi' : xs, 'lowest_THz' : [
            round( float( f[0] ), 5 ) for f in ph.qpoints.frequencies ] }
    return out

temps = [ 5, 10, 15, 20, 30, 40, 50, 60, 80, 100, 150, 200, 250, 298.15,
          400, 600, 1000 ]

def candidate( which, nac = True ):
    out = matutils.subdir( 'output', create = True )
    res = run( load( which, nac ), which )
    if nac:
        title = { 'phonondb' : 'Th3N4 from phonondb mp-467 (PBEsol)',
                  'mp' : 'Th3N4 from the Materials Project mp-467'
                  ' (pheasy)' }[which]
        phonons.write_curves( out / f'vdos_{which}.txt', res, title )
    del res['curves']
    hexcell = ( conventional( load( which ) ) if which == 'mp'
                else load( which ).unitcell.cell )
    res['msd_meshes'] = converged( load( which, nac ) )
    res['uij_meshes'] = uij_meshes( load( which, nac ), which )
    res['thermal'] = thermal( load( which, nac ), temps )
    res['gamma_THz'] = gamma( load( which, nac ) )
    res['near_gamma'] = lowest_near_gamma( load( which, nac ), hexcell )
    res['bands'] = branches( load( which, nac ), hexcell )
    res['cell'] = np.asarray( hexcell ).round( 5 ).tolist()
    return res

def main():
    out = matutils.subdir( 'output', create = True )
    res = { 'phonondb' : candidate( 'phonondb' ),
            'phonondb_without_nac' : candidate( 'phonondb', nac = False ),
            'mp' : candidate( 'mp' ), 'phonondb_2018' : compare_2018() }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
