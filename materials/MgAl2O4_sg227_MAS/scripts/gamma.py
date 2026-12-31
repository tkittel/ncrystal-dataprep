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
# Zone centre phonons of MgAl2O4 from the force constants of phonondb mp-3536
# (PBEsol, at its cell, no Born charges, so no LO frequencies): frequency,
# irreducible representation and degeneracy of each mode, for the
# comparison with the measured infrared and Raman frequencies quoted by
# Ishii et al. 1982 (Tables 3 to 5). Writes output/gamma.json.

import json

from ncdataprep import matutils, phonons

# cm^-1 per THz.
CM_THZ = 1e12 / 2.99792458e10

def main():
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-3536_phonopy_params.yaml.xz' )
    assert ph.nac_params is None
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-3 )
    ir = ph.irreps
    # The labels (Mulliken symbols) have no public accessor in phonopy.
    modes = [ { 'irrep' : lbl, 'degeneracy' : len( d ),
                'THz' : round( float( ir.frequencies[d[0]] ), 4 ),
                'cm-1' : round( float( ir.frequencies[d[0]] ) * CM_THZ, 1 ) }
              for d, lbl in zip( ir.band_indices, ir._ir_labels,
                                 strict = True ) ]
    res = { 'a' : round( 2 * float( ph.primitive.cell[0][1] ), 5 ),
            'modes' : modes }
    out = matutils.subdir( 'output', create = True )
    ( out / 'gamma.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    for m in modes:
        print( m )

if __name__ == '__main__':
    main()
