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


# Own phonon calculation for Zn with Quantum ESPRESSO (DFPT, PBE, SG15
# pseudopotential) for the measured cell (PBE gets c/a of Zn wrong), and its
# analysis with phonopy: VDOS, also per principal axis of the displacements,
# and displacements (uij) at 293K. Writes output/vdos_qe.txt and
# output/phonons.json.

import json

from ncdataprep import matutils, phonons, qe

KGRID, QGRID, ECUT = ( 12, 12, 7 ), ( 6, 6, 4 ), 80.0
A, C = 2.6648, 4.9467

def main():
    inp = matutils.subdir( 'input' )
    cell = [ [ A, 0, 0 ], [ -0.5 * A, 0.5 * 3**0.5 * A, 0 ], [ 0, 0, C ] ]
    r = qe.Run( 'Zn_sg194', cell = cell,
                pseudos = { 'Zn' : ( 65.38, inp / 'Zn_ONCV_PBE-1.2.upf' ) },
                atoms = [ ( 'Zn', 1 / 3, 2 / 3, 0.25 ),
                          ( 'Zn', 2 / 3, 1 / 3, 0.75 ) ], kpts = KGRID,
                system = { 'ecutwfc' : ECUT, 'occupations' : 'smearing',
                           'smearing' : 'mv', 'degauss' : 0.02 } )
    r.dfpt( QGRID )
    res = phonons.analyse( qe.phonopy_from_fc( r.dir, QGRID ),
                           temperature = 293.0,
                           sites = { 'Zn' : ( 1 / 3, 2 / 3, 0.25 ) } )
    out = matutils.subdir( 'output', create = True )
    phonons.write_curves( out / 'vdos_qe.txt', res,
                          'Zn, own DFPT (Quantum ESPRESSO, PBE)' )
    del res['curves']
    res['dft'] = {
        'code' : f'Quantum ESPRESSO {r.version}', 'functional' : 'PBE',
        'pseudopotential' : 'Zn_ONCV_PBE-1.2.upf (SG15)',
        'ecutwfc_ry' : ECUT, 'smearing' : 'Marzari-Vanderbilt 0.02 Ry',
        'kgrid' : list( KGRID ), 'qgrid' : list( QGRID ),
        'cell_aa' : [ A, C ] }
    ( out / 'phonons.json' ).write_text( json.dumps( res, indent = 1 )
                                         + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
