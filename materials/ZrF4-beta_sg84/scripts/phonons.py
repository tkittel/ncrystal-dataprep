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

# Phonons of alpha-ZrF4 from the force constants of the Materials Project
# (mp-561384, VASP and pheasy, PBE, 2x2x2 supercell, with its Born charges
# and dielectric tensor) and from phonondb (mp-561384, PBEsol, 1x1x2
# supercell, no Born charges, unstable): VDOS per element and per principal
# axis of the displacements of each site, and the displacements (uij) at
# 293.15K at the positions of the CIF file. Also the harmonic heat capacity
# and entropy (phonopy) of both and of monoclinic beta-ZrF4 (mp-1194272,
# Materials Project), whose heat capacity was measured (Westrum 1965).
# Memory: the mesh with eigenvectors of the analysis is kept small (9x9x9),
# about 0.6 GB per analysis (peak about 1 GB for the whole script).

import gc
import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

# The sites of COD 2108041 (Papiernik et al. 1982), as listed there:
sites = { 'Zr' : ( .18264, .31935, .23077 ), 'F1' : ( .7122, .4406, .1931 ),
          'F2' : ( .2038, .0635, .2134 ), 'F3' : ( .6943, .1820, 0 ),
          'F4' : ( .3274, .2922, 0 ), 'F5' : ( .0391, .3355, 0 ),
          'F6' : ( 0, .5, .2974 ) }
cell = { 'a' : 7.896, 'b' : 7.896, 'c' : 7.724, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
# Temperatures (K) of the thermal properties: those of Table II of Westrum
# 1965 and of NIST-JANAF up to 700K.
temps = [ 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 120,
          130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240, 250,
          260, 270, 280, 290, 298.15, 300, 400, 500, 600, 700 ]
NAC_FACTOR = 14.399652 # e^2/(4 pi eps0) in eV Aa, for VASP units

def load_mp( mpid ):
    inp = matutils.subdir( 'input' )
    ph = phonons.load_mp( inp / f'mp-{mpid}_force_constants.json.xz' )
    nac = json.loads( ( inp / f'mp-{mpid}_nac.json' ).read_text() )
    uc = ph.unitcell
    assert list( uc.symbols ) == nac['species']
    assert np.allclose( uc.scaled_positions, nac['frac_coords'], atol = 1e-6 )
    ph.nac_params = { 'born' : np.asarray( nac['born'] ),
                      'dielectric' : np.asarray( nac['dielectric'] ),
                      'factor' : NAC_FACTOR }
    return ph

def thermal( ph, length = 160.0 ):
    # Harmonic Cv and S (J/(K mol ZrF4)) at temps, with phonopy on a dense
    # symmetry-reduced mesh, and the imaginary modes there.
    ph.run_mesh( phonons.mesh_numbers( ph, length ), is_mesh_symmetry = True,
                 is_gamma_center = True )
    f, w = ph.mesh.frequencies, ph.mesh.weights
    ph.run_thermal_properties( temperatures = temps, cutoff_frequency = 0.05 )
    tp = ph.get_thermal_properties_dict()
    nfu = len( ph.primitive.symbols ) / 5
    return { 'mesh' : [ int( x ) for x in ph.mesh.mesh_numbers ],
             'imaginary_fraction' : float( ( ( f < -0.05 ) * w[:, None] )
                                           .sum() / ( w.sum() * f.shape[1] ) ),
             'min_frequency_THz' : float( f.min() ),
             'temperatures' : temps,
             'cv' : [ round( float( x ) / nfu, 4 )
                      for x in tp['heat_capacity'] ],
             's' : [ round( float( x ) / nfu, 4 ) for x in tp['entropy'] ] }

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    info = NC.createInfo( str( inp / 'ZrF4-beta_sg84.ncmat' ) )
    titles = { 'mp' : ( 'alpha-ZrF4 from the force constants of mp-561384 '
                        '(Materials Project, pheasy, PBE, with Born charges)' ),
               'phonondb' : ( 'alpha-ZrF4 from phonondb mp-561384 (PBEsol, '
                              'no Born charges, unstable)' ) }
    res = {}
    for key in ( 'mp', 'phonondb' ):
        ph = load_mp( 561384 ) if key == 'mp' else phonons.load(
            inp / 'phonondb_mp-561384_phonopy_params.yaml.xz' )
        rot, shift = phonons.match_setting( ph, info )
        r = phonons.analyse( ph, temperature = 293.15, sites = sites,
                             rotation = rot, shift = shift, length = 60.0,
                             dos_qmax = 3e5 )
        r['cell'] = [ round( float( x ), 4 ) for x in
                      np.linalg.norm( ph.unitcell.cell, axis = 1 ) ]
        phonons.write_curves( out / f'vdos_{key}.txt', r, titles[key] )
        del r['curves']
        r['thermal'] = thermal( ph )
        res[key] = r
        del ph
        gc.collect()
    ph = load_mp( 1194272 )
    res['mp_beta'] = { 'cell' : [ round( float( x ), 4 ) for x in
                                  np.linalg.norm( ph.unitcell.cell,
                                                  axis = 1 ) ],
                       'thermal' : thermal( ph ) }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
