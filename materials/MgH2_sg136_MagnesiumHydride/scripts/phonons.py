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


# Phonons of MgH2 from the force constants of phonondb (PBEsol) and of the
# Materials Project (pheasy), both with Born charges: VDOS per element and per
# principal axis of the displacements of each site, the displacements (uij) at
# 293K, and the energies at the zone centre.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Mg' : ( 0, 0, 0 ), 'H' : ( 0.194, 0.806, 0.5 ) }

def zone_centre( ph ):
    # Energies (meV) at Gamma, without the non-analytical term (TO modes).
    nac = ph.nac_params
    ph.nac_params = None
    ph.run_qpoints( [ [ 0, 0, 0 ] ] )
    freqs = ph.qpoints.frequencies[0]
    ph.nac_params = nac
    return [ round( float( f ) * 1e3 * phonons.THZ2EV, 2 ) for f in freqs ]

def x_h( ph ):
    # x of H at 4f (x,x,0) of the relaxed cell: the shortest Mg-H distance is
    # sqrt(2) x a.
    uc = ph.unitcell
    A = uc.cell
    pos = uc.scaled_positions
    sym = np.array( uc.symbols )
    d = pos[sym == 'H'][:, None, :] - pos[sym == 'Mg'][None, :, :]
    d -= np.round( d )
    r = np.linalg.norm( d.reshape( -1, 3 ) @ A, axis = 1 ).min()
    return float( r / ( np.sqrt( 2.0 ) * np.linalg.norm( A[0] ) ) )

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output', create = True )
    info = NC.createInfo( str( inp / 'MgH2_sg136_MagnesiumHydride.ncmat' ) )
    res = {}
    for key, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-23710_phonopy_params.yaml.xz' ) ),
                     ( 'mp', phonons.load_mp(
                         inp / 'mp-23710_force_constants.json.xz' ) ) ):
        R, t = phonons.match_setting( ph, info )
        res[key] = phonons.analyse( ph, temperature = 293.0, sites = sites,
                                    rotation = R, shift = t )
        uc = ph.unitcell
        res[key]['cell'] = [ round( float( x ), 6 ) for x in
                             np.linalg.norm( uc.cell, axis = 1 ) ]
        res[key]['x_H'] = round( x_h( ph ), 6 )
        res[key]['zone_centre_meV'] = zone_centre( ph )
    for key, title in ( ( 'phonondb', 'MgH2 from phonondb mp-23710 (PBEsol)' ),
                        ( 'mp', 'MgH2 from the force constants of mp-23710 '
                          '(Materials Project, pheasy)' ) ):
        phonons.write_curves( out / f'vdos_{key}.txt', res[key], title )
        del res[key]['curves']
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
