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


# Phonons of alpha-quartz from phonondb (mp-7000, PBEsol, the mirror image
# P3_121) and from the force constants of the Materials Project (mp-6930,
# VASP and pheasy, with the Born effective charges of the same calculation,
# applied by phonons.load_mp): VDOS per element, and per principal axis of
# the displacements of each site and the displacements (uij) at 293K, in the
# setting of Antao et al. (2008), and the branches along the directions
# measured by Strauch and Dorner (1993).

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 4.913437, 'b' : 4.913437, 'c' : 5.405118, 'alpha' : 90,
         'beta' : 90, 'gamma' : 120 }
sites = { 'Si' : ( 0.47, 0, 2/3 ), 'O' : ( 0.4146, 0.2678, 0.78543 ) }
spacegroup = 154

def info():
    # The structure of the data file, for phonons.match_setting.
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = spacegroup )
    c.set_atomsites( [ ( lbl, *p ) for lbl, p in sites.items() ] )
    for el in sites:
        c.set_dyninfo_debyetemp( el, 300 )
    return NC.directMultiCreate( c.create_ncmat() ).info

# Directions of the measured dispersion (Strauch and Dorner 1993, Tables 1
# to 4): (0,0,xi) to A, and along a twofold axis (the real space a axis)
# through K to M, (2xi,-xi,0) in reciprocal lattice units (K at xi=1/3, M at
# xi=1/2, as their q=[xi,0,0] in units of 4pi/a). The same in the cells of
# phonondb and of the Materials Project (hexagonal, gamma=120, so that a is
# a twofold axis in both hands).
DIRECTIONS = { 'Gamma-A' : ( 0, 0, 1 ), 'Gamma-K-M' : ( 2, -1, 0 ) }

def bands( ph ):
    # Branches (THz) along DIRECTIONS, xi 0 to 0.5 in steps of 0.01,
    # followed through crossings by the eigenvector overlap of neighbouring
    # wave vectors (phonopy's band connection), and per direction the largest
    # second difference of any branch.
    c = np.asarray( ph.primitive.cell )
    assert abs( np.dot( c[0], c[1] ) / np.dot( c[0], c[0] ) + 0.5 ) < 1e-3
    xi = np.round( np.arange( 0, 0.5001, 0.01 ), 2 )
    out = {}
    for name, h in DIRECTIONS.items():
        q = np.outer( xi, h )
        ph.run_band_structure( [ q ], is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    res = {}
    for key, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-7000_phonopy_params.yaml.xz' ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-6930_force_constants.json.xz' ) ) ):
        rot, shift = phonons.match_setting( ph, info(), tol = 0.05 )
        res[key] = phonons.analyse( ph, temperature = 293.0, sites = sites,
                                    rotation = rot, shift = shift )
        res[key]['cell'] = [ round( float( x ), 5 ) for x in
                             np.linalg.norm( ph.unitcell.cell, axis = 1 ) ]
        res[key]['bands'] = bands( ph )
    for key, title in ( ( 'phonondb', 'SiO2 from phonondb mp-7000 (PBEsol)' ),
                        ( 'mp', 'SiO2 from the force constants of mp-6930 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
