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




# Writes AlN_sg186_AluminumNitride.ncmat to results/: the data file of
# NCrystal as it is (no error that needs a quick fix was found). Also, in
# output/, the proposed data file AlN_sg186_AluminumNitride.ncmat
# (structure of Schulz and Thiemann 1977, VDOS curves and the shape of the
# anisotropic displacements (uij) of Al at 293K of the phonondb calculation
# with Born charges, header following docs/ncmat_style.md), and the same
# with the curves and uij of the Materials Project (pheasy, with its Born
# charges) as AlN_sg186_AluminumNitride_mp.ncmat, an alternative shown on
# the validation page.

import json

from ncdataprep import matutils, review

fn = 'AlN_sg186_AluminumNitride.ncmat'
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/ffea10fa-87bd-42ee-ae3c-'
                 'aecfe5e0d7c9' )
elements = ( 'Al', 'N' )

def rows( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts.
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    return [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]

# Lattice parameters (Aa) and z of N of Schulz and Thiemann 1977 (Tables 1
# and 2), Al at (1/3,2/3,0).
a, c = 3.110, 4.980
z_n = float( next( r['z'] for r in rows( 'schulz1977.csv' )
                   if r['site'] == 'N' ) )
cell = { 'a' : a, 'b' : a, 'c' : c, 'alpha' : 90, 'beta' : 90, 'gamma' : 120 }

header = """
Aluminium nitride (AlN, hexagonal, SG-186 / P6_3mc)

Under usual conditions this phase exists from 0K to about 2800K, where it
decomposes into aluminium vapour and nitrogen at 1 bar (NIST-JANAF table
Al-071).

Structure converted from:

   "Crystal structure refinement of AlN and GaN"
   Schulz, H. and Thiemann, K. H. [Solid State Commun. 23, 815-819 (1977)]
   DOI: https://dx.doi.org/10.1016/0038-1098(77)90959-0

Single crystal X-ray data (R=0.015).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011657.html
   https://www.crystallography.net/cod/9008860.html
   https://www.materialsproject.org/materials/mp-661

{vdos}
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: {ref2}

{uij_note}
"""

uij_note_al = """\
The shape of the anisotropic displacements (uij) of Al was calculated with
Phonopy for 293K from the same phonon calculation. Only the shape is used,
the magnitudes of the displacements follow from the VDOS curves. The uij
of N are omitted, as its displacements are nearly isotropic (the largest
and smallest differ by {aniso_n:.0f}% of their mean)."""

uij_note_both = """\
The shape of the anisotropic displacements (uij) of Al and N was
calculated with Phonopy for 293K from the same phonon calculation. Only
the shape is used, the magnitudes of the displacements follow from the
VDOS curves."""

vdos_phonondb = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-661 (with Born charges, so with the LO-TO splitting)
in phonondb [2], made at its relaxed cell (a={a:.4f}, c={c:.4f}Aa).
"""
ref2_phonondb = f"""\
Kyoto University database of phonon calculations (phonondb), files
      for AlN (mp-661):
      {phonondb_url}"""

vdos_mp = """\
The VDOS curves were calculated with Phonopy[1] from the force constants
and Born charges (so with the LO-TO splitting) of the phonons of mp-661
in the Materials Project [2] (pheasy), made at its relaxed cell
(a={a:.4f}, c={c:.4f}Aa).
"""
ref2_mp = """\
Materials Project, phonons of mp-661:
      https://www.materialsproject.org/materials/mp-661"""

def uij( u ):
    # uij of a site at (1/3,2/3,z), site symmetry 3m: U22 = U11,
    # U12 = U11/2, U13 = U23 = 0, kept exact after rounding.
    u11, u33 = float( f'{u[0]:.4g}' ), float( f'{u[2]:.4g}' )
    return [ u11, u11, u33, u11 / 2, 0.0, 0.0 ]

def composer( which ):
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )[which]
    # uij of N only where its anisotropy is above matutils.ANISO_THRESHOLD.
    aniso_n = ph['sites']['N']['anisotropy'] > matutils.ANISO_THRESHOLD
    text = header.format(
        vdos = ( vdos_phonondb if which == 'phonondb' else vdos_mp ).format(
            a = ph['cell'][0], c = ph['cell'][2] ),
        ref2 = ref2_phonondb if which == 'phonondb' else ref2_mp,
        uij_note = ( uij_note_both if aniso_n else uij_note_al.format(
            aniso_n = 100 * ph['sites']['N']['anisotropy'] ) ) )
    n = ( 'N', 1 / 3, 2 / 3, z_n )
    comp = review.composer( text, cell, 186, [
        ( 'Al', 1 / 3, 2 / 3, 0, uij( ph['sites']['Al']['uij'] ) ),
        ( *n, uij( ph['sites']['N']['uij'] ) ) if aniso_n else n ] )
    curves = review.ncmat_curves( matutils.subdir( 'output' )
                                  / f'vdos_{which}.txt', elements )
    # Values below 1e-6 of the maximum (tails of the smearing in the gap) as
    # 0:
    return review.with_curves( comp, { el : ( e, [ x if x > 1e-6 else 0.0
                                                   for x in g ] )
                                       for el, ( e, g ) in curves.items() } )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    matutils.write_ncmat( composer( 'phonondb' ), fn, where = 'output' )
    matutils.write_ncmat( composer( 'mp' ), fn_mp, where = 'output' )

if __name__ == '__main__':
    main()
