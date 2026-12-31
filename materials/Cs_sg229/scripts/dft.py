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



# Own phonon calculations for bcc Cs with Quantum ESPRESSO (DFPT, PBE, SG15
# pseudopotential) at two fixed cells: the X-ray cell at 5K of Barrett 1956
# (a=6.045Aa) and a=6.160Aa, the all-electron PBE equilibrium (ACWF, input/
# acwf_ae_pbe_cs.json). k-points 16x16x16 and smearing 0.01 Ry: the soft
# transverse branch along [110] needs them (10x10x10 and 0.02 Ry make it up
# to 17% too stiff). q-points 6x6x6: on 4x4x4 the Fourier interpolation
# makes that branch 28% too soft at q=(1/8,1/8,0)2pi/a against a direct
# calculation. On four cores about 4 hours per cell. Writes
# output/dfpt_<a>.tar.xz (real space force constants of q2r and the SCF
# input, read by scripts/produce.py and scripts/plots.py) and
# output/dft.json (settings, pressures).

import json
import re
import tarfile

import numpy as np

from ncdataprep import matutils, qe

KGRID, QGRID, ECUT, DEGAUSS = ( 16, 16, 16 ), ( 6, 6, 6 ), 40.0, 0.01
CELLS = ( 6.045, 6.160 )
MASS = 132.90545196

def run( a ):
    inp = matutils.subdir( 'input' )
    r = qe.Run( f'Cs_sg229_a{a:.3f}', nprocs = 4,
                cell = 0.5 * a * np.array( [ [ -1, 1, 1 ], [ 1, -1, 1 ],
                                             [ 1, 1, -1 ] ] ),
                pseudos = { 'Cs' : ( MASS, inp / 'Cs_ONCV_PBE-1.2.upf' ) },
                atoms = [ ( 'Cs', 0.0, 0.0, 0.0 ) ], kpts = KGRID,
                system = { 'ecutwfc' : ECUT, 'occupations' : 'smearing',
                           'smearing' : 'mv', 'degauss' : DEGAUSS } )
    r.dfpt( QGRID )
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / f'dfpt_{a:.3f}.tar.xz', 'w:xz' ) as t:
        for f in ( 'x.fc', 'scf.in' ):
            t.add( r.dir / f, arcname = f )
    scf = ( r.dir / 'scf.out' ).read_text()
    return r.version, float( re.findall( r'P= *(\S+)', scf )[-1] )

def main():
    res = { 'cells' : {} }
    for a in CELLS:
        version, p = run( a )
        res['cells'][f'{a:.3f}'] = { 'pressure_kbar' : p }
    res['dft'] = {
        'code' : f'Quantum ESPRESSO {version}', 'functional' : 'PBE',
        'pseudopotential' : 'Cs_ONCV_PBE-1.2.upf (SG15)',
        'ecutwfc_ry' : ECUT, 'smearing' : f'Marzari-Vanderbilt {DEGAUSS} Ry',
        'kgrid' : list( KGRID ), 'qgrid' : list( QGRID ) }
    out = matutils.subdir( 'output' )
    ( out / 'dft.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
