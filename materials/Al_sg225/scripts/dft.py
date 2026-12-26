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


# Own phonon calculation for Al with Quantum ESPRESSO (DFPT, PBE, SG15
# pseudopotential) for the relaxed cell, and its analysis with phonopy: VDOS
# and msd at 293K. Writes output/vdos_qe.txt, output/phonons.json and
# output/dfpt_fc.tar.xz (real space force constants of q2r and the SCF input
# with the relaxed cell, for the dispersion in scripts/plots.py).

import json
import tarfile

import numpy as np

from ncdataprep import matutils, phonons, qe

KGRID, QGRID, ECUT = ( 16, 16, 16 ), ( 8, 8, 8 ), 80.0

def main():
    inp = matutils.subdir( 'input' )
    a = 4.04958
    r = qe.Run( 'Al_sg225',
                cell = 0.5 * a * np.array( [ [ -1, 0, 1 ], [ 0, 1, 1 ],
                                             [ -1, 1, 0 ] ] ),
                pseudos = { 'Al' : ( 26.9815, inp / 'Al_ONCV_PBE-1.2.upf' ) },
                atoms = [ ( 'Al', 0.0, 0.0, 0.0 ) ], kpts = KGRID,
                system = { 'ecutwfc' : ECUT, 'occupations' : 'smearing',
                           'smearing' : 'mv', 'degauss' : 0.02 } )
    cell = r.relax()
    r.dfpt( QGRID )
    res = phonons.analyse( qe.phonopy_from_fc( r.dir, QGRID ),
                           temperature = 293.0, sites = { 'Al' : ( 0, 0, 0 ) } )
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / 'dfpt_fc.tar.xz', 'w:xz' ) as t:
        for f in ( 'x.fc', 'scf.in' ):
            t.add( r.dir / f, arcname = f )
    phonons.write_curves( out / 'vdos_qe.txt', res,
                          'Al, own DFPT (Quantum ESPRESSO, PBE)' )
    del res['curves']
    res['dft'] = {
        'code' : f'Quantum ESPRESSO {r.version}', 'functional' : 'PBE',
        'pseudopotential' : 'Al_ONCV_PBE-1.2.upf (SG15)',
        'ecutwfc_ry' : ECUT, 'smearing' : 'Marzari-Vanderbilt 0.02 Ry',
        'kgrid' : list( KGRID ), 'qgrid' : list( QGRID ),
        'a_relaxed_aa' : round( float( np.linalg.norm( cell[0] ) )
                                * 2**0.5, 5 ) }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
