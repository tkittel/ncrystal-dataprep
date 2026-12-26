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

# The own DFPT of scripts/dft.py (same pseudopotentials, cutoffs and grids)
# at the measured cell (CELL of dft.py) instead of the relaxed one, with
# the position of F relaxed at that cell (with ECUT). The pressure of the
# LDA at that cell is recorded. Writes output/dfpt_measured.json,
# output/vdos_dfpt_measured.txt and output/dfpt_measured_fc.tar.xz.

import numpy as np
from dft import CELL, ECUT, KGRID, atoms, dfpt, pseudos

from ncdataprep import matutils, qe

def main():
    a, c, x = CELL
    cell = np.diag( [ a, a, c ] )
    rel = qe.Run( 'MgF2_sg136_MagnesiumFlouride_measured', cell = cell,
                  pseudos = pseudos(), atoms = atoms( x ), kpts = KGRID,
                  system = { 'ecutwfc' : ECUT } )
    p = rel.relax_atoms()
    dfpt( 'MgF2_sg136_MagnesiumFlouride_measured_ph', cell, rel.atoms,
          '_measured', { 'pressure_kbar' : round( p, 1 ) } )
    matutils.record_versions( matutils.subdir( 'output' ), tools = True )

if __name__ == '__main__':
    main()
