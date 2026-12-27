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


# Phonons of the force constants of the Materials Project (mp-131, pheasy),
# with phonopy: msd and displacements in the plane and along c at a few
# temperatures, and the VDOS, in output/. For comparisons only: the data
# file keeps its VDOS (see README.md).

import json

import numpy as np

from ncdataprep import matutils, phonons

mpid = 131
temps = ( 20, 100, 200, 293.15 )

def main():
    ph = phonons.load_mp( matutils.subdir( 'input' )
                          / f'mp-{mpid}_force_constants.json.xz' )
    mesh = phonons.mesh_numbers( ph )
    ph.run_mesh( mesh, with_eigenvectors = True, is_mesh_symmetry = False,
                 is_gamma_center = True )
    f = ph.mesh.frequencies
    ph.run_thermal_displacement_matrices( temperatures = temps,
                                          freq_min = 0.05 )
    cell = ph.primitive.cell
    c = cell[2] / np.linalg.norm( cell[2] )
    out = { 'mpid' : f'mp-{mpid}', 'mesh' : [ int( x ) for x in mesh ],
            'a' : float( np.linalg.norm( cell[0] ) ),
            'c' : float( np.linalg.norm( cell[2] ) ),
            'n_imaginary' : int( ( f < -0.05 ).sum() ),
            'min_frequency_THz' : float( f.min() ), 'temperatures' : {} }
    for t, U in zip( temps, ph.thermal_displacement_matrices
                     .thermal_displacement_matrices, strict = True ):
        u = U[0]
        ev = np.linalg.eigvalsh( u )
        uc = float( c @ u @ c )
        out['temperatures'][str( t )] = {
            'msd' : float( np.trace( u ) / 3 ), 'U_plane' : float(
                ( np.trace( u ) - uc ) / 2 ), 'U_c' : uc,
            'anisotropy' : matutils.anisotropy( ev ) }
    ph.run_mesh( mesh, is_mesh_symmetry = True, is_gamma_center = True )
    ph.run_total_dos( sigma = 0.05, freq_min = 0.0, freq_pitch = 0.01 )
    d = ph.total_dos
    E = d.frequency_points * 4.135667696e-3
    g = np.clip( d.dos, 0.0, None )
    sel = E >= 0.0
    E, g = E[sel], g[sel] / np.trapezoid( g[sel], E[sel] )
    o = matutils.subdir( 'output', create = True )
    ( o / 'phonons_mp.json' ).write_text( json.dumps( out, indent = 1 )
                                          + '\n' )
    np.savetxt( o / 'vdos_mp.txt', np.c_[E, g], fmt = '%.5f %.5g',
                header = ( f'VDOS of the force constants of mp-{mpid} '
                           '(phonopy, smeared by 0.05 THz)\nColumns: E (eV),'
                           ' density (1/eV)' ) )
    print( json.dumps( out, indent = 1 ) )
    matutils.record_versions( o )

if __name__ == '__main__':
    main()
