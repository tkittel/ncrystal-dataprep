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


# Analyses the phonons of each machine-learned potential (scripts/mlip.py,
# output/mlip_<model>/): VDOS per element and per principal axis of each
# site, msd and uij at 293K (ncdataprep.phonons.analyse), and the zone-centre
# modes polarised along a, b and c (B3u, B2u, B1u, checked by the dipole of
# formal charges) for the comparison with measured TO modes, and branches
# along the three axes.

import json
import lzma
import sys

import numpy as np

from ncdataprep import matutils, phonons

sites = { 'Li' : ( 0.0, 0.0, 0.0 ), 'Fe' : ( 0.28218, 0.25, 0.97465 ),
          'P' : ( 0.09478, 0.25, 0.41869 ), 'O1' : ( 0.09706, 0.25, 0.74240 ),
          'O2' : ( 0.45717, 0.25, 0.20580 ),
          'O3' : ( 0.16557, 0.04653, 0.28462 ) }
charges = { 'Li' : 1.0, 'Fe' : 2.0, 'P' : 5.0, 'O' : -2.0 }
THZ2CM = 33.35641

def load( d ):
    import phonopy
    with lzma.open( d / 'phonopy_params.yaml.xz' ) as f:
        raw = f.read()
    tmp = d / '_tmp_params.yaml'
    tmp.write_bytes( raw )
    try:
        ph = phonopy.load( tmp, log_level = 0, produce_fc = True,
                           symmetrize_fc = True )
    finally:
        tmp.unlink()
    return ph

def gamma_modes( ph ):
    # Frequencies (cm-1) at Gamma with irreps, and for each mode the axis
    # (0,1,2 for a,b,c) of the dipole of formal charges, if any.
    ph.set_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-4 )
    irr = ph.irreps
    lab = [ None ] * len( irr.frequencies )
    for deg, lb in zip( irr.band_indices, irr._ir_labels, strict = True ):
        for i in deg:
            lab[i] = lb
    ev = irr.eigenvectors
    m = np.repeat( ph.primitive.masses, 3 )
    q = np.repeat( [ charges[s] for s in ph.primitive.symbols ], 3 )
    out = []
    for i, f in enumerate( irr.frequencies ):
        u = ( ev[:, i] / np.sqrt( m ) ).real * q
        dip = np.array( [ u[k::3].sum() for k in range( 3 ) ] )
        ax = int( np.argmax( np.abs( dip ) ) ) if np.abs( dip ).max() > \
            1e-3 * np.abs( u ).max() else None
        out.append( { 'cm1' : float( f * THZ2CM ), 'irrep' : lab[i],
                      'axis' : ax } )
    return out

DIRECTIONS = { 'Gamma-X' : ( 1, 0, 0 ), 'Gamma-Y' : ( 0, 1, 0 ),
               'Gamma-Z' : ( 0, 0, 1 ) }

def bands( ph ):
    # Branches (THz) along DIRECTIONS, xi 0 to 0.5 in steps of 0.02,
    # followed through crossings by the eigenvector overlap of neighbouring
    # wave vectors (phonopy's band connection), and per direction the largest
    # second difference of any branch.
    xi = np.round( np.arange( 0, 0.5001, 0.02 ), 2 )
    out = {}
    for name, h in DIRECTIONS.items():
        ph.run_band_structure( [ np.outer( xi, h ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = {
            'xi' : xi.tolist(),
            'branches' : [ [ round( float( x ), 3 ) for x in b ]
                           for b in f.T ],
            'max_second_difference' : round( float(
                np.abs( np.diff( f, 2, axis = 0 ) ).max() ), 4 ) }
    return out

def main():
    out = matutils.subdir( 'output' )
    dirs = sorted( out.glob( 'mlip_*' ) ) if len( sys.argv ) < 2 else [
        out / f'mlip_{m}' for m in sys.argv[1:] ]
    for d in dirs:
        model = d.name.removeprefix( 'mlip_' )
        ph = load( d )
        modes = gamma_modes( ph )
        res = phonons.analyse( ph, temperature = 293.0, sites = sites )
        phonons.write_curves( d / 'vdos.txt', res,
                              f'LiFePO4 from {model} (phonopy, cell of COD '
                              '4001849)' )
        del res['curves']
        res['gamma_modes'] = modes
        res['bands'] = bands( ph )
        ( d / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                           + '\n' )
        el = res['elements']
        print( f'{model}: mesh {res["mesh"]}, imaginary {res["n_imaginary"]}'
               f' (min {res["min_frequency_THz"]:.3f} THz), msd 293K '
               + ', '.join( f'{e} {v["msd"]:.5f}' for e, v in el.items() ) )
    matutils.record_versions( out )

if __name__ == '__main__':
    main()
