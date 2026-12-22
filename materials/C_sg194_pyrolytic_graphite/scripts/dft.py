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



# Own phonon calculation for graphite with Quantum ESPRESSO: LDA (SG15 PBE
# pseudopotential with the LDA functional), cell relaxed in LDA, DFPT on a
# q-grid, force constants for phonopy. LDA binds the layers at a c 1% short
# of the measured one and gives the measured interlayer modes, while PBE
# hardly binds them (c 12% long) and the nonlocal van der Waals functionals
# tried gave imaginary interlayer modes (rVV10 and vdW-DF2-B86R in DFPT,
# vdW-DF2-B86R also in frozen phonons). Converged at Gamma (interlayer
# modes, after the on-site correction of the sum rule that q2r applies): 80
# Ry against 100 Ry within 0.3%, 12x12x4 k-points with 0.04 Ry smearing
# against 18x18x4 within 1%, and against 18x18x4 to 24x24x4 with 0.02 Ry
# within 3%. Writes output/dfpt_fc.tar.xz (real space force constants of q2r
# and the SCF input with the relaxed cell), which phonons.py reads with
# phonopy, and output/dft.json. Takes about 4 hours on 4 cores.

import json
import tarfile

import numpy as np

from ncdataprep import matutils, qe

KGRID, QGRID, ECUT = ( 12, 12, 4 ), ( 6, 6, 2 ), 80.0
# Start of the relaxation: the measured cell (Trucano and Chen 1975).
A, C = 2.464, 6.711

def run():
    # The finished Run (relaxed, DFPT done).
    inp = matutils.subdir( 'input' )
    cell = [ [ A, 0, 0 ], [ -0.5 * A, 0.5 * 3**0.5 * A, 0 ], [ 0, 0, C ] ]
    r = qe.Run( 'C_sg194_pyrolytic_graphite', cell = cell,
                pseudos = { 'C' : ( 12.011, inp / 'C_ONCV_PBE-1.2.upf' ) },
                atoms = [ ( 'C', 0.0, 0.0, 0.25 ), ( 'C', 0.0, 0.0, 0.75 ),
                          ( 'C', 1 / 3, 2 / 3, 0.25 ),
                          ( 'C', 2 / 3, 1 / 3, 0.75 ) ], kpts = KGRID,
                system = { 'input_dft' : 'pz', 'ecutwfc' : ECUT,
                           'occupations' : 'smearing', 'smearing' : 'mv',
                           'degauss' : 0.04 } )
    r.relax()
    r.dfpt( QGRID )
    return r

def main():
    r = run()
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / 'dfpt_fc.tar.xz', 'w:xz' ) as t:
        for f in ( 'x.fc', 'scf.in' ):
            t.add( r.dir / f, arcname = f )
    a, _, c = ( float( x ) for x in np.linalg.norm( r.cell, axis = 1 ) )
    res = { 'code' : f'Quantum ESPRESSO {r.version}',
            'functional' : 'LDA (Perdew-Zunger)',
            'pseudopotential' : 'C_ONCV_PBE-1.2.upf (SG15), used with LDA',
            'ecutwfc_ry' : ECUT, 'smearing' : 'Marzari-Vanderbilt 0.04 Ry',
            'kgrid' : list( KGRID ), 'qgrid' : list( QGRID ),
            'relaxed_cell_aa' : [ round( a, 5 ), round( c, 5 ) ] }
    ( out / 'dft.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
