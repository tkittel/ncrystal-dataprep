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


# Writes ZrO2_sg137_Zirconia.ncmat to results/: the data file of NCrystal as
# it is (no error that needs a quick fix was found). Also, in output/, the
# proposed data file ZrO2_sg137_Zirconia.ncmat (same structure and VDOS
# curves, with the shape of the anisotropic displacements (uij) of O from
# phonondb, and a header following docs/ncmat_style.md), and variants with
# the VDOS curves of phonondb and of the Materials Project instead
# (ZrO2_sg137_Zirconia_phonondb.ncmat, ZrO2_sg137_Zirconia_mp.ncmat).

import json
import lzma
import re

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

fn = 'ZrO2_sg137_Zirconia.ncmat'
variants = { k : fn.replace( '.ncmat', f'_{k}.ncmat' )
             for k in ( 'phonondb', 'mp' ) }
cell = { 'a' : 3.5961, 'b' : 3.5961, 'c' : 5.177, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/c83522d9-dd7e-4f0c-991c-'
                 'f8e4c90cf312' )

header = """
Zirconium dioxide (ZrO2, zirconia, tetragonal, SG-137 / P4_2/nmc)

Under usual conditions this phase exists from about 1440-1480K, where
monoclinic zirconia turns tetragonal on heating, to about 2640K, where it
turns cubic. The structure is that of undoped zirconia kept tetragonal at
room temperature in crystallites of about 9nm.

Structure converted from:

   "Simultaneous structure and size-strain refinement by the Rietveld
    method"
   Lutterotti, L. and Scardi, P. [Journal of Applied Crystallography 23,
   1990]
   DOI: https://dx.doi.org/10.1107/S0021889890002382
   Crystallography Open Database entry 2300612
   https://www.crystallography.net/cod/2300612.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1539831.html
   https://www.crystallography.net/cod/1526427.html (at 773K)
   https://www.materialsproject.org/materials/mp-2574

VDOS

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for ZrO2 (mp-2574) of its version of 2018-04-17. A later version is
      at:
    {url}
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shape of the anisotropic displacements (uij) of O was calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-2574 in the
later version of phonondb [2] (the force constants of the Materials
Project give the same shape within 2%). Only the shape is used, the
magnitude of the displacements follows from the VDOS curves, at all
temperatures with the shape at 293K (calculated U11/U22 = {r20} at 20K,
{r293} at 293K, {r1473} at 1473K). The site of Zr is calculated nearly
isotropic (its largest and smallest msd differ by {zr:.1f}%), so its uij
are omitted. Neutron diffraction of the stable phase at 1190-1900K finds
Zr elongated along c by about 25% (U33/U11 = 1.20-1.28, Boysen, Frey and
Vogt, Acta Cryst. B47 (1991) 881, https://doi.org/10.1107/S010876819100856X).
"""

vdos_file = """
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
start at 11.5meV, below which NCrystal extends them as E^2.
"""

vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-2574 (with Born charges) in the later version of phonondb
[2], made at its relaxed cell (a={a:.4f}Aa, c={c:.4f}Aa).
"""

vdos_mp = """
The VDOS curves were calculated with Phonopy[1] from the force constants of
the Materials Project for mp-2574 (pheasy, with Born charges), made at
its relaxed cell (a={a:.4f}Aa, c={c:.4f}Aa):
   https://www.materialsproject.org/materials/mp-2574
"""

def phonon_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def phonondb_cell():
    # a and c (Aa) of the unit cell of the phonondb calculation.
    with lzma.open( matutils.subdir( 'input' )
                    / 'phonondb_mp-2574_phonopy_params.yaml.xz', 'rt' ) as f:
        head = ''.join( next( f ) for _ in range( 80 ) )
    m = re.search( r'^unit_cell:\n  lattice:\n((?:  - \[.*\n){3})', head,
                   re.MULTILINE )
    rows = [ [ float( x ) for x in ln.split( '[' )[1].split( ']' )[0]
               .split( ',' ) ] for ln in m.group( 1 ).splitlines() ]
    return { 'a' : rows[0][0], 'c' : rows[2][2] }

def mp_cell():
    c = phonon_results()['mp']['cell']
    return { 'a' : c[0][0], 'c' : c[2][2] }

def uij_O():
    # uij (CIF convention) of O at (0,1/2,0.203) from phonondb, 4 digits.
    u = phonon_results()['phonondb']['sites']['O']['uij']
    return [ float( f'{x:.4g}' ) if abs( x ) > 1e-8 else 0.0 for x in u ]

def zr_anisotropy():
    ax = phonon_results()['phonondb']['sites']['Zr']['axes']
    return 100 * matutils.anisotropy( [ a['U'] for a in ax ] )

def o_shape( t ):
    # U11/U22 of O from phonondb at temperature t (K, a key of phonons.json).
    o = phonon_results()['phonondb']['principal_msd'][t]['axes']['O']
    return f"{o['O[100]'] / o['O[010]']:.2f}"

def text( vdos ):
    t = header.replace( '{url}', phonondb_url ).replace(
        '{zr:.1f}', f'{zr_anisotropy():.1f}' )
    for k in ( '20', '293', '1473' ):
        t = t.replace( '{r' + k + '}', o_shape( k ) )
    t = t.replace( 'VDOS\n', vdos.lstrip( '\n' ) )
    if vdos is not vdos_file:
        start = t.index( ' [3]:' )
        t = t[:start] + t[t.index( '\n\n', start ) + 1:]
    return t

def composer( txt ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *txt.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '137:1' )
    comp.set_atomsites( [ ( 'Zr', 0, 0, 0 ),
                          ( 'O', 0, 0.5, 0.203, uij_O() ) ] )
    return comp

def proposed():
    comp = composer( text( vdos_file ) )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    return comp

def from_curves( name, vdos ):
    comp = composer( text( vdos ) )
    curves = matutils.subdir( 'output' ) / f'vdos_{name}.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Zr', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    return comp

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    comp = proposed()
    matutils.write_ncmat( comp, fn, where = 'output' )
    matutils.write_ncmat( from_curves( 'phonondb', vdos_phonondb.format(
        **phonondb_cell() ) ), variants['phonondb'], where = 'output' )
    matutils.write_ncmat( from_curves( 'mp', vdos_mp.format( **mp_cell() ) ),
                          variants['mp'], where = 'output' )
    assert np.isfinite( zr_anisotropy() )

if __name__ == '__main__':
    main()
