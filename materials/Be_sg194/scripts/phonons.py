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


# Phonons of hcp Be from the force constants of the Materials Project
# (mp-87, VASP and pheasy), with phonopy: the VDOS and the VDOS along the
# principal axes of the displacements (in the basal plane and along c) at
# 293.15K, in output/vdos_mp.txt, and in output/phonons.json the msd and
# uij at 293.15K with, for a few temperatures, the msd in the plane and
# along c.

import json

import numpy as np

from ncdataprep import matutils, phonons

mpid = 87
temps = ( 20, 80, 100, 200, 293.15, 600, 1000 )

def main():
    inp = matutils.subdir( 'input' )
    ph = phonons.load_mp( inp / f'mp-{mpid}_force_constants.json.xz' )
    # The atoms of phonopy are at (1/6,1/3,1/4) and (5/6,2/3,3/4) of its
    # hexagonal cell (c along -y): the inversion of the sites of the data file
    # shifted by (1/2,0,1/2). Inversion is the same operation in cartesian
    # and fractional coordinates (match_setting gives permutations of the
    # axes, which are rotations only for cubic cells).
    res = phonons.analyse( ph, temperature = 293.15, rotation = -np.eye( 3 ),
                           shift = ( 0.5, 0.0, 0.5 ),
                           length = 120.0, de = 0.0005,
                           sites = { 'Be' : ( 1 / 3, 2 / 3, 1 / 4 ) } )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_mp.txt', res,
                          'hcp Be from the force constants of mp-87 '
                          '(Materials Project, pheasy)' )
    del res['curves']
    cell = ph.primitive.cell
    c = cell[2] / np.linalg.norm( cell[2] )
    ph.run_mesh( phonons.mesh_numbers( ph, 120.0 ), with_eigenvectors = True,
                 is_mesh_symmetry = False,
                 is_gamma_center = True )
    ph.run_thermal_displacement_matrices( temperatures = temps,
                                          freq_min = 0.05 )
    res['cell_a'] = float( np.linalg.norm( cell[0] ) )
    res['cell_c'] = float( np.linalg.norm( cell[2] ) )
    res['temperatures'] = {}
    for T, U in zip( temps, ph.thermal_displacement_matrices
                     .thermal_displacement_matrices, strict = True ):
        u = U[0]
        uc = float( c @ u @ c )
        res['temperatures'][str( T )] = {
            'msd' : float( np.trace( u ) / 3 ),
            'U_plane' : float( ( np.trace( u ) - uc ) / 2 ), 'U_c' : uc,
            'anisotropy' : matutils.anisotropy( np.linalg.eigvalsh( u ) ) }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    print( json.dumps( res, indent = 1 ) )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
