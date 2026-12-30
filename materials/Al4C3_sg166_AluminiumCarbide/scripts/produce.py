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



# Writes Al4C3_sg166_AluminiumCarbide.ncmat to results/: the data file of
# NCrystal as it is (no error that needs a quick fix was found). Also, in
# output/, the proposed data file Al4C3_sg166_AluminiumCarbide.ncmat
# (structure of Gesing and Jeitschko 1995, VDOS curves and shapes of the
# displacements (uij) at 293K of the phonondb calculation with Born charges,
# header following docs/ncmat_style.md), and the same with the curves and
# uij of the Materials Project (pheasy) as
# Al4C3_sg166_AluminiumCarbide_mp.ncmat, an alternative shown on the
# validation page.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Al4C3_sg166_AluminiumCarbide.ncmat'
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/476a167f-09d6-4154-95b2-'
                 '61e7296f901c' )
# Lattice parameters (Aa) of Gesing and Jeitschko 1995 (Guinier powder data).
a, c = 3.335, 24.967

header = """
Aluminium carbide (Al4C3, trigonal, SG-166 / R-3m)

Under usual conditions this phase exists from 0 to 2425K, where it
decomposes peritectically (Deffrennes et al., Calphad 66 (2019) 101648,
https://doi.org/10.1016/j.calphad.2019.101648).

Structure converted from:

   "The Crystal Structure and Chemical Properties of U2Al3C4 and
    Structure Refinement of Al4C3"
   Gesing, T. M. and Jeitschko, W. [Z. Naturforsch. B 50, 196-200 (1995)]
   DOI: https://dx.doi.org/10.1515/znb-1995-0206

Positions from single crystal X-ray data (R=0.033), lattice parameters
from Guinier powder data with an internal standard.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1540874.html
   https://www.materialsproject.org/materials/mp-1591

{vdos}
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: {ref2}

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K from the same phonon calculation. Only the shapes are
used, the magnitudes of the displacements follow from the VDOS curves.
"""

vdos_phonondb = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-1591 (with Born charges, so with the LO-TO splitting)
in phonondb [2], made at its relaxed cell (a={a:.4f}, c={c:.3f}Aa).
"""
ref2_phonondb = f"""\
Kyoto University database of phonon calculations (phonondb), files
      for Al4C3 (mp-1591):
    {phonondb_url}"""

vdos_mp = """\
The VDOS curves were calculated with Phonopy[1] from the force constants
of the phonons of mp-1591 in the Materials Project [2] (pheasy, with Born
charges, so with the LO-TO splitting), made at its relaxed cell
(a={a:.4f}, c={c:.3f}Aa).
"""
ref2_mp = """\
Materials Project, phonons of mp-1591:
      https://www.materialsproject.org/materials/mp-1591"""

def gesing_sites():
    # {label: z} of the sites of Gesing and Jeitschko 1995 (all at 0,0,z).
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / 'gesing1995.csv' )
              .read_text().splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    rows = [ dict( zip( keys, ln.split( ',' ), strict = True ) )
             for ln in lines[1:] ]
    return { r['site'] : float( r['z'] ) for r in rows }

def uij( u ):
    # uij of a site at (0,0,z), site symmetry 3m: U22 = U11, U12 = U11/2,
    # U13 = U23 = 0, kept exact after rounding.
    u11, u33 = float( f'{u[0]:.4g}' ), float( f'{u[2]:.4g}' )
    return [ u11, u11, u33, u11 / 2, 0.0, 0.0 ]

def composer( which ):
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )[which]
    cell = ph['cell']
    text = header.format(
        vdos = ( vdos_phonondb if which == 'phonondb' else vdos_mp ).format(
            a = ( cell[0][0]**2 + cell[0][1]**2 )**0.5, c = cell[2][2] ),
        ref2 = ref2_phonondb if which == 'phonondb' else ref2_mp )
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 120,
                     spacegroup = '166:h' )
    # The sites of phonons.py (those of the data file of NCrystal 4.4.6) are
    # the same atoms as those of Gesing and Jeitschko 1995.
    comp.set_atomsites( [ ( lbl[:-1], 0, 0, z, uij( ph['sites'][lbl]['uij'] ) )
                          for lbl, z in gesing_sites().items() ] )
    curves = matutils.subdir( 'output' ) / f'vdos_{which}.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Al', 'C' ):
        egrid, g = phonons.ncmat_vdos( curves, keys.index( el ) + 1 )
        # Values below 1e-6 of the maximum (tails of the smearing in the gap
        # near 80meV) as 0:
        comp.set_dyninfo_vdos( el, egrid, [ x if x > 1e-6 else 0.0
                                            for x in g ] )
    return comp

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    matutils.write_ncmat( composer( 'phonondb' ), fn, where = 'output' )
    matutils.write_ncmat( composer( 'mp' ), fn_mp, where = 'output' )

if __name__ == '__main__':
    main()
