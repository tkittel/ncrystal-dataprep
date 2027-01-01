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


# Writes ZrO2_sg14_Zirconia.ncmat: structure of Howard et al. (1988, COD
# 9016714, neutron powder), VDOS curves of the file of NCrystal 4.4.6, and
# shapes of the displacements (uij) from phonondb (scripts/phonons.py). Also
# output/ZrO2_sg14_Zirconia.ncmat, the proposed data file, with the VDOS
# curves of the phonondb entry of the NIMS Materials Data Repository
# instead, which agree better with the heat capacity measured by Tojo et al.
# (1999).

import json
import lzma
import re

import NCrystal as NC
import numpy as np
from phonons import cell, sites

from ncdataprep import matutils, phonons

fn = 'ZrO2_sg14_Zirconia.ncmat'
phonondb_params = 'phonondb_mp-2858_phonopy_params.yaml.xz'

head = """
Zirconium dioxide (ZrO2, zirconia, baddeleyite, monoclinic, SG-14 / P2_1/c)

Under usual conditions this phase exists from 0 to about 1440-1480K, where
it turns tetragonal on heating.

Structure converted from:

   "Structures of the ZrO2 polymorphs at room temperature by high-resolution
    neutron powder diffraction"
   Howard, C. J., Hill, R. J. and Reichert, B. E. [Acta Crystallographica B
   44, 1988]
   DOI: https://dx.doi.org/10.1107/S0108768187010279
   Crystallography Open Database entry 9016714
   https://www.crystallography.net/cod/9016714.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE
"""

phonopy_ref = """\
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)"""

cp_ref = """\
Tojo, T., Atake, T., Mori, T. and Yamamura, H., "Heat capacity and
      thermodynamic functions of zirconia and yttria-stabilized
      zirconia", J. Chem. Thermodyn. 31 (1999) 831,
      https://doi.org/10.1006/jcht.1998.0481"""

tail = """
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-2858 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.
"""

# The same for the proposed file, whose reference [2] is the phonondb entry
# of the NIMS Materials Data Repository only:
tail_phonondb = """
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the same phonon calculation. Only the shapes are
used, the magnitudes of the displacements follow from the VDOS curves.
"""

# The file of NCrystal 4.4.6, with the curves of Ramic:
header = head + f"""
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.
They are too soft at low energies: their harmonic heat capacity is above
the measured one [4] by 39% at 20K, 20% at 50K and 9.7% at 100K.

References:
{phonopy_ref}
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for ZrO2 (mp-2858) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/3e0ffbae-6aa5-4053-964b-f33279abc6db
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: {cp_ref}
""" + tail

# The proposed file, with the curves of phonondb (output/vdos_phonondb.txt
# of scripts/phonons.py), at the cell of the phonondb calculation:
header_phonondb = head + """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-2858 (with Born charges) in phonondb [2], made at its
relaxed cell (a={a:.4f}Aa, b={b:.4f}Aa, c={c:.4f}Aa, beta={beta:.2f}deg).
Their harmonic heat capacity is above the measured one [3] by 6.9% at 20K,
7.3% at 50K and 4.8% at 100K, and their entropy at 298.15K is 3.1% above.

References:
PHONOPY,
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: phonondb of A. Togo, ZrO2 (mp-2858):
    https://mdr.nims.go.jp/datasets/3e0ffbae-6aa5-4053-964b-f33279abc6db
 [3]: CPREF
""".replace( 'PHONOPY', phonopy_ref ).replace( 'CPREF', cp_ref ) \
    + tail_phonondb

compatible = ( 'https://www.crystallography.net/cod/1528984.html',
               'https://www.crystallography.net/cod/2300296.html',
               'https://www.materialsproject.org/materials/mp-2858' )

def phonondb_cell():
    # The cell parameters (Aa, degrees) of the unit cell of the phonondb
    # calculation, from the head of its phonopy file.
    with lzma.open( matutils.subdir( 'input' ) / phonondb_params, 'rt' ) as f:
        head = ''.join( next( f ) for _ in range( 200 ) )
    num = r'\s*([-\d.]+)'
    vec = r'  - \[' + ','.join( [ num ] * 3 ) + r' \]'
    m = re.search( r'^unit_cell:\n  lattice:\n' + '.*\n'.join( [ vec ] * 3 ),
                   head, re.MULTILINE )
    va, vb, vc = np.array( m.groups(), dtype = float ).reshape( 3, 3 )
    a, b, c = ( float( np.linalg.norm( v ) ) for v in ( va, vb, vc ) )
    beta = float( np.degrees( np.arccos( va @ vc / ( a * c ) ) ) )
    return { 'a' : a, 'b' : b, 'c' : c, 'beta' : beta }

def uij( site ):
    # Rounded to 4 digits.
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl.rstrip( '12' ), *p,
               *( [ uij( ph[lbl] ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '14:b1' )
    comp.set_atomsites( site_list( with_uij ) )
    return comp

def main():
    compat = '\n'.join( f'   {u}' for u in compatible )
    comp = composer( header.replace( 'COMPATIBLE', compat ) )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( header_phonondb.format( **phonondb_cell() )
                     .replace( 'COMPATIBLE', compat ) )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Zr', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
