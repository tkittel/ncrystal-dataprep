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




# Phonons of Bi4Ge3O12 in phonondb (PBEsol, no Born charges in the entry):
# VDOS per element and per principal axis of the displacements of each
# site, the displacements (uij) of the sites at the representative positions
# of COD 1536787 at 293 K and at the temperatures of the refinements of
# Serebrennikova et al. 2026, the msd per element on finer meshes
# (extrapolated in 1/mesh), and the sound velocities along [100], [110] and
# [111] (slopes of the acoustic branches near Gamma) and the lowest
# branches along them. phonondb has its
# structure in another setting (found by phonons.match_setting).

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

a = 10.524
sites = { 'Bi' : ( 0.08751, 0.08751, 0.08751 ), 'Ge' : ( 0.375, 0, 0.25 ),
          'O' : ( 0.06951, 0.12668, 0.2877 ) }
temperatures = ( 140, 180, 220, 260, 293, 300, 320, 360, 400, 440, 480 )
# Directions of the sound velocities: wave vector (units of 2 pi/a of the
# cubic cell) and, for the transverse modes along [110], the polarisations.
directions = { '100' : ( 1, 0, 0 ), '110' : ( 1, 1, 0 ), '111' : ( 1, 1, 1 ) }

def load():
    return phonons.load( matutils.subdir( 'input' )
                         / 'phonondb_mp-23560_phonopy_params.yaml.xz' )

def info():
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 220 )
    c.set_atomsites( [ ( el, *p ) for el, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def site_index( ph, rot, shift ):
    # Index in the primitive cell of phonopy of the atom of each site.
    uc, prim = ph.unitcell, ph.primitive
    out = {}
    for el, pos in sites.items():
        d = uc.scaled_positions - ( rot @ np.asarray( pos ) + shift )
        d -= np.round( d )
        j = int( np.argmin( np.linalg.norm( d, axis = 1 ) ) )
        df = ( uc.positions[j] - prim.positions ) @ np.linalg.inv( prim.cell )
        out[el] = int( np.argmin( np.linalg.norm( df - np.round( df ),
                                                  axis = 1 ) ) )
    return out

def uij_vs_temperature( ph, rot, shift, n = 11 ):
    # uij (CIF convention, cubic cell) of the sites at the temperatures, on a
    # Gamma-centred n^3 mesh.
    ph.run_mesh( [ n ] * 3, with_eigenvectors = True, is_mesh_symmetry = False,
                 is_gamma_center = True )
    ph.run_thermal_displacement_matrices( temperatures = list( temperatures ),
                                          freq_min = 0.05 )
    U = ph.thermal_displacement_matrices.thermal_displacement_matrices
    k = site_index( ph, rot, shift )
    out = { 'mesh' : n, 'temperatures' : list( temperatures ) }
    for el in sites:
        out[el] = [ [ float( x ) for x in (
            ( rot.T @ u[k[el]] @ rot )[i, j] for i, j in phonons._ij ) ]
                    for u in U ]
    return out

def converged( ph, meshes = ( 9, 11, 13 ), temperature = 293.0 ):
    # msd per element (Aa^2) on Gamma-centred n^3 meshes, and extrapolated
    # to an infinite mesh from the last two (linear in 1/n).
    out = { 'meshes' : list( meshes ) }
    for n in meshes:
        ph.run_mesh( [ n ] * 3, is_gamma_center = True,
                     with_eigenvectors = True, is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.05 )
        d = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).mean( axis = 1 )
        for el in sites:
            sel = np.array( ph.primitive.symbols ) == el
            out.setdefault( el, [] ).append( float( d[sel].mean() ) )
    n1, n2 = meshes[-2:]
    for el in sites:
        m1, m2 = out[el][-2:]
        out[f'{el}_extrapolated'] = m2 + ( m2 - m1 ) * n1 / ( n2 - n1 )
    return out

def sound_velocities( ph, rot ):
    # Sound velocities (m/s) of the three acoustic branches along the
    # directions, from their energies at |q| = 0.005 and 0.01 (2 pi/a, with
    # a the cubic cell of phonondb), and the polarisation of each (unit
    # vector in the axes of the cubic cell of the data file).
    acub = np.linalg.norm( ph.unitcell.cell[0] )
    out = { 'a_phonondb' : float( acub ) }
    for name, h in directions.items():
        u = np.asarray( h, dtype = float ) / np.linalg.norm( h )
        # wave vectors in the cubic axes of phonopy, then reduced to those of
        # its primitive cell:
        qs = [ x * ( rot @ u ) for x in ( 0.005, 0.01 ) ]
        qp = [ ph.primitive.cell @ q / acub for q in qs ]
        ph.run_qpoints( qp, with_eigenvectors = True )
        f = ph.qpoints.frequencies[:, :3] * 1e12
        ev = ph.qpoints.eigenvectors[1][:, :3]
        m = np.asarray( ph.primitive.masses )
        pol = []
        for b in range( 3 ):
            v = ev[:, b].reshape( -1, 3 ) / np.sqrt( m )[:, None]
            p = np.abs( rot.T @ v.sum( axis = 0 ).real )
            pol.append( ( p / np.linalg.norm( p ) ).round( 3 ).tolist() )
        dq = 2 * np.pi * 0.005 / ( acub * 1e-10 )
        vel = 2 * np.pi * ( f[1] - f[0] ) / dq
        out[name] = { 'velocity_m_per_s' : [ float( v ) for v in vel ],
                      'polarisation' : pol }
    return out

def low_branches( ph, rot, nbranch = 12, npts = 41 ):
    # The lowest nbranch frequencies (THz, sorted, not followed through
    # crossings) along the directions, from Gamma to the zone boundary of
    # the body-centred cubic lattice (H at 1,0,0, N at 1/2,1/2,0 and P at
    # 1/2,1/2,1/2 in units of 2 pi/a).
    acub = np.linalg.norm( ph.unitcell.cell[0] )
    out = {}
    for name, h in directions.items():
        end = np.asarray( h, dtype = float ) / ( 1 if name == '100' else 2 )
        xi = np.linspace( 0, 1, npts )
        qp = [ ph.primitive.cell @ ( rot @ ( x * end ) ) / acub for x in xi ]
        ph.run_qpoints( qp )
        f = np.sort( ph.qpoints.frequencies, axis = 1 )[:, :nbranch]
        out[name] = { 'q_end' : end.tolist(),
                      'q_length' : ( xi * np.linalg.norm( end ) ).round(
                          5 ).tolist(),
                      'frequencies_THz' : f.round( 4 ).tolist() }
    return out

def main():
    ph = load()
    rot, shift = phonons.match_setting( ph, info() )
    # (dos_qmax lowered to keep the memory use below 1 GB)
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift, dos_qmax = 6e5 )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'Bi4Ge3O12 from phonondb mp-23560 (PBEsol)' )
    del res['curves']
    res['uij_vs_temperature'] = uij_vs_temperature( load(), rot, shift )
    res['msd_meshes'] = converged( load() )
    res['sound_velocities'] = sound_velocities( load(), rot )
    res['low_branches'] = low_branches( load(), rot )
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
