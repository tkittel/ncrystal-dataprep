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


# Writes KF_sg225_PotassiumFlouride.ncmat to results/: the data file of
# NCrystal as it is (no error that needs a quick fix was found). Also, in
# output/, the proposed data file KF_sg225_PotassiumFlouride.ncmat (same
# structure, VDOS curves of the later phonondb calculation with the LO-TO
# splitting, header following docs/ncmat_style.md), and a copy of it as
# KF_sg225_PotassiumFlouride_phonondb.ncmat, the candidate in the README.
# The validation page is written for the proposed file as the data file.

import lzma

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'KF_sg225_PotassiumFlouride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
a = 5.347
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/9f410c8e-1a31-4e42-b083-'
                 'bd3c4b0834e8' )

header = """
Potassium fluoride (KF, carobbiite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1131K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    rocksalt structure"
   Wyckoff R W G [Crystal Structures 1, 1963]
   Crystallography Open Database entry 9008652
   https://www.crystallography.net/cod/9008652.html

That entry has a=5.347Aa, the value of NBS Circular 539, vol. I (1953) at
26C (H. E. Swanson and E. Tatge, https://doi.org/10.6028/NBS.CIRC.539v1).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1010978.html
   https://www.materialsproject.org/materials/mp-463

The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-463 (with Born charges, so with the LO-TO splitting) in
phonondb [2], made at its relaxed cell (a={apdb:.4f}Aa).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for KF (mp-463):
    {url}

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

def cell_phonondb():
    # Lattice parameter (Aa) of the cubic cell of the phonondb calculation.
    with lzma.open( matutils.subdir( 'input' )
                    / 'phonondb_mp-463_phonopy_params.yaml.xz', 'rt' ) as f:
        lines = f.read().split( 'unit_cell:' )[1].splitlines()
    i = next( i for i, t in enumerate( lines ) if 'lattice:' in t )
    return float( lines[i+1].split( '[' )[1].split( ',' )[0] )

def proposed():
    comp = NC.NCMATComposer()
    text = header.format( apdb = cell_phonondb(), url = phonondb_url )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 225 )
    comp.set_atomsites( [ ( 'K', 0, 0, 0 ), ( 'F', 0.5, 0.5, 0.5 ) ] )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'K', 'F' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    return comp

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    comp = proposed()
    for f in ( fn, fn_phonondb ):
        matutils.write_ncmat( comp, f, where = 'output' )

if __name__ == '__main__':
    main()
