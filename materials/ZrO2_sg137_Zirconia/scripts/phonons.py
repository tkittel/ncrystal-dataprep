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


# Phonons of tetragonal ZrO2 from phonondb (mp-2574, PBEsol, with Born
# charges) and from the force constants of the Materials Project (mp-2574,
# pheasy, without Born charges): VDOS per element and per principal axis of
# the displacements of each site, the displacements (uij) at 293K in the
# setting of the data file (whose sites are found in the cells of both by
# phonons.match_setting), the msd on finer meshes (extrapolated linearly in
# 1/mesh), the share of the msd from phonons below the start of the VDOS
# grid of the data file, and the frequencies at Gamma (with and without the
# non-analytic term for phonondb).

import gc
import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Zr' : ( 0, 0, 0 ), 'O' : ( 0, 0.5, 0.203 ) }
fn = 'ZrO2_sg137_Zirconia.ncmat'
calcs = { 'phonondb' : 'phonondb_mp-2574_phonopy_params.yaml.xz',
          'mp' : 'mp-2574_force_constants.json.xz' }
temperatures = ( 20.0, 77.0, 293.0, 773.0, 1473.0 )

def load( name, nac = True ):
    f = matutils.subdir( 'input' ) / calcs[name]
    ph = phonons.load( f ) if name == 'phonondb' else phonons.load_mp( f )
    if not nac:
        ph.nac_params = None
    return ph

def setting( ph ):
    # Rotation and shift from the sites of the data file to those of ph.
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    return phonons.match_setting( ph, info )

def run( name ):
    ph = load( name )
    R, t = setting( ph )
    res = phonons.analyse( ph, temperature = 293.0, sites = sites,
                           rotation = R, shift = t, dos_qmax = 1e6 )
    res['rotation'], res['shift'] = R.tolist(), [ float( x ) for x in t ]
    res['cell'] = ph.unitcell.cell.round( 5 ).tolist()
    res['nac'] = ph.nac_params is not None
    return res

def uij_temperatures( name ):
    # Principal msd (Aa^2) of the sites at several temperatures (mesh as in
    # analyse), to see how the shape changes with temperature.
    ph = load( name )
    R, t = setting( ph )
    out = {}
    for T in temperatures:
        r = phonons.analyse( ph, temperature = T, sites = sites,
                             rotation = R, shift = t, dos_qmax = 1e4 )
        out[f'{T:g}'] = { s : sorted( a['U'] for a in v['axes'] )
                          for s, v in r['sites'].items() }
        out[f'{T:g}']['axes'] = { s : { a['name'] : a['U']
                                        for a in v['axes'] }
                                  for s, v in r['sites'].items() }
        del r
        gc.collect()
    return out

def converged( name, temperature = 293.0, meshes = ( ( 23, 23, 15 ),
                                                    ( 31, 31, 21 ),
                                                    ( 41, 41, 29 ) ) ):
    # msd per element (Aa^2) of phonopy on Gamma-centred meshes, and
    # extrapolated to an infinite mesh from the last two (linear in 1/n).
    out = { 'meshes' : [ list( m ) for m in meshes ] }
    for m in meshes:
        ph = load( name )
        ph.run_mesh( list( m ), is_gamma_center = True,
                     with_eigenvectors = True, is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.05 )
        d = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).mean( axis = 1 )
        for el in dict.fromkeys( ph.primitive.symbols ):
            out.setdefault( el, [] ).append( float( np.mean(
                [ x for s, x in zip( ph.primitive.symbols, d, strict = True )
                  if s == el ] ) ) )
        del ph
        gc.collect()
    n1, n2 = meshes[-2][0], meshes[-1][0]
    for el in [ k for k in out if k != 'meshes' ]:
        m1, m2 = out[el][-2:]
        out[f'{el}_extrapolated'] = m2 + ( m2 - m1 ) * n1 / ( n2 - n1 )
    return out

def gamma( name, nac = True ):
    # Frequencies (THz) at Gamma: q=0 and the limits along (1,0,0) and
    # (0,0,1) (LO split from TO with the non-analytic term).
    ph = load( name, nac )
    ph.run_qpoints( [ [ 0, 0, 0 ], [ 1e-4, 0, 0 ], [ 0, 0, 1e-4 ] ] )
    return [ [ round( float( x ), 4 ) for x in f ]
             for f in ph.qpoints.frequencies ]

def main():
    out = matutils.subdir( 'output', create = True )
    allres = {}
    for name in calcs:
        res = run( name )
        title = { 'phonondb' : 'ZrO2 from phonondb mp-2574 (PBEsol)',
                  'mp' : ( 'ZrO2 from the force constants of the Materials'
                           ' Project mp-2574 (pheasy)' ) }[name]
        phonons.write_curves( out / f'vdos_{name}.txt', res, title )
        del res['curves']
        gc.collect()
        res['gamma_THz'] = gamma( name )
        if name == 'phonondb':
            res['gamma_THz_without_nac'] = gamma( name, nac = False )
        res['msd_meshes'] = converged( name )
        res['principal_msd'] = uij_temperatures( name )
        allres[name] = res
    ( out / 'phonons.json' ).write_text( json.dumps( allres, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
