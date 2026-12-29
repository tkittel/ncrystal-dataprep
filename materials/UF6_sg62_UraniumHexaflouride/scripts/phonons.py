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

# Phonons of UF6 in phonondb (mp-2275, PBEsol, at its relaxed cell, which
# is 3.8% larger in volume than measured at 293K and 11% larger than at
# 77K): VDOS per element and per principal axis of the displacements of each
# site, msd and uij at 293K (modes below 0.05THz left out, and also with
# those below 0.2THz left out, as the calculation is unstable), the modes at
# the zone centre with their representations, and the external (lattice)
# branches along the three axes, for the zone-centre energies measured by
# Raman scattering. phonondb has the structure of the data file with
# another origin (found by phonons.match_setting).
# Run on one core with a coarse mesh for the eigenvectors (a few minutes,
# less than 1 GB of memory).

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

cell = { 'a' : 9.900, 'b' : 8.962, 'c' : 5.207, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
# Sites of COD 1008004 (labels as there):
sites = { 'U1' : ( 0.1295, 0.25, 0.0799 ), 'F1' : ( 0.0126, 0.25, -0.2289 ),
          'F2' : ( 0.2471, 0.25, 0.3895 ), 'F3' : ( 0.0143, 0.0947, 0.2378 ),
          'F4' : ( 0.2443, 0.0937, -0.0760 ) }
# Directions of the wave vector (reciprocal lattice units of the cell):
directions = { 'Gamma-X' : ( 0.5, 0, 0 ), 'Gamma-Y' : ( 0, 0.5, 0 ),
               'Gamma-Z' : ( 0, 0, 0.5 ) }
NEXT = 24 # external branches (3 translations and 3 rotations of 4 molecules)

def info():
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '62:abc' )
    c.set_atomsites( [ ( lbl[0], *p ) for lbl, p in sites.items() ] )
    for el in ( 'U', 'F' ):
        c.set_dyninfo_debyetemp( el, 100 )
    return NC.directMultiCreate( c.create_ncmat() ).info

def zone_centre( ph ):
    # Frequencies (THz) and representations of the modes at Gamma.
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-4 )
    ir = ph.irreps
    return [ { 'frequency_THz' : round( float( ir.frequencies[b[0]] ), 5 ),
               'irrep' : lbl } for b, lbl in zip( ir.band_indices,
                                                  ir._ir_labels,
                                                  strict = True )
             for _ in b ]

def branches( ph, steps = 20 ):
    # Frequencies (THz) of the external branches along each direction, at
    # xi = 0 to 1 (xi = 1 at the zone boundary).
    out = {}
    for name, q1 in directions.items():
        xi = np.linspace( 0.0, 1.0, steps + 1 )
        ph.run_qpoints( [ x * np.asarray( q1 ) for x in xi ] )
        f = ph.qpoints.frequencies[:, :NEXT]
        out[name] = { 'xi' : xi.round( 4 ).tolist(),
                      'frequencies_THz' : f.round( 5 ).tolist() }
    return out

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-2275_phonopy_params.yaml.xz' )
    ph.symmetrize_force_constants()
    rot, shift = phonons.match_setting( ph, info() )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = rot, shift = shift, length = 80.0,
                           dos_qmax = 3e5 )
    res['phonopy_volume'] = float( ph.unitcell.volume )
    res['setting'] = { 'rotation' : rot.astype( int ).tolist(),
                       'shift' : shift.round( 5 ).tolist() }
    # msd with the modes below 0.2 THz left out:
    ph.run_mesh( res['mesh'], is_gamma_center = True,
                 with_eigenvectors = True, is_mesh_symmetry = False )
    ph.run_thermal_displacements( temperatures = [ 293.0 ], freq_min = 0.2 )
    d = ph.thermal_displacements.thermal_displacements[0].reshape( -1, 3 )
    syms = ph.primitive.symbols
    res['msd_freq_min_0.2THz'] = {
        el : float( np.mean( [ d[k].sum() / 3 for k, s in enumerate( syms )
                               if s == el ] ) ) for el in ( 'U', 'F' ) }
    res['zone_centre'] = zone_centre( ph )
    res['branches'] = branches( ph )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'UF6 from phonondb mp-2275 (PBEsol)' )
    del res['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( { 'phonondb' : res },
                                                     indent = 1 ) + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
