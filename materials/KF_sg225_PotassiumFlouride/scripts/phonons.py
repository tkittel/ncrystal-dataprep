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


# Phonons of KF in phonondb (PBEsol, with Born charges): VDOS per element,
# msd (also on finer meshes, extrapolated linearly in 1/mesh) and mean
# phonon energies, and the frequencies at Gamma, to check the VDOS curves
# of the data file. The same without the non-analytic term
# (no LO-TO splitting), as the curves of the data file were made. Both
# sites are cubic (m-3m), so the displacements are isotropic and no
# per-axis curves are kept.

import json

from ncdataprep import matutils, phonons

def load( nac = True ):
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-463_phonopy_params.yaml.xz' )
    if not nac:
        ph.nac_params = None
    return ph

def run( ph ):
    res = phonons.analyse( ph, temperature = 293.0,
                           sites = { 'K' : ( 0, 0, 0 ),
                                     'F' : ( 0.5, 0.5, 0.5 ) } )
    for k in [ k for k in res['curves'] if '[' in k ]:
        del res['curves'][k]
    for s in res['sites'].values():
        del s['axes']
    return res

def gamma( ph ):
    # Frequencies (THz) at Gamma: q=0 (TO) and the limit along (1,0,0)
    # (LO split from TO when the non-analytic term is used).
    ph.run_qpoints( [ [ 0, 0, 0 ], [ 0, 1e-4, 1e-4 ] ] )
    return [ [ round( float( x ), 4 ) for x in f ]
             for f in ph.qpoints.frequencies ]

def converged( ph, temperature = 293.0, meshes = ( 31, 41, 61 ) ):
    # msd per element (Aa^2) of phonopy on Gamma-centred n^3 meshes, and
    # extrapolated to an infinite mesh from the last two (linear in 1/n).
    out = { 'meshes' : list( meshes ) }
    for n in meshes:
        ph.run_mesh( [ n ] * 3, is_gamma_center = True,
                     with_eigenvectors = True, is_mesh_symmetry = False )
        ph.run_thermal_displacements( temperatures = [ temperature ],
                                      freq_min = 0.001 )
        d = ph.thermal_displacements.thermal_displacements[0].reshape(
            -1, 3 ).mean( axis = 1 )
        for s, x in zip( ph.primitive.symbols, d, strict = True ):
            out.setdefault( s, [] ).append( float( x ) )
    n1, n2 = meshes[-2:]
    for s in ph.primitive.symbols:
        m1, m2 = out[s][-2:]
        out[f'{s}_extrapolated'] = m2 + ( m2 - m1 ) * n1 / ( n2 - n1 )
    return out

def main():
    out = matutils.subdir( 'output', create = True )
    res = run( load() )
    phonons.write_curves( out / 'vdos_phonondb.txt', res,
                          'KF from phonondb mp-463 (PBEsol)' )
    del res['curves']
    res['gamma_THz'] = gamma( load() )
    res['msd_meshes'] = converged( load() )
    nonac = run( load( nac = False ) )
    del nonac['curves']
    nonac['gamma_THz'] = gamma( load( nac = False ) )
    res['without_nac'] = nonac
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
