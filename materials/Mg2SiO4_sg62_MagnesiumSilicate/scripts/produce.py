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


# Writes Mg2SiO4_sg62_MagnesiumSilicate.ncmat: structure of Fujino et al.
# (1981, COD 9016385, single crystal X-ray) converted from Pbnm to Pnma, VDOS
# curves of the file of NCrystal 4.4.6, and shapes of the displacements (uij)
# from the phonondb entry on NIMS MDR (scripts/phonons.py). Also the proposal
# output/Mg2SiO4_sg62_MagnesiumSilicate.ncmat, with the VDOS curves of that
# phonondb entry instead (closer to the measured heat capacity), and
# output/Mg2SiO4_sg62_MagnesiumSilicate_oclimax.ncmat, a copy of the file
# with the curves of NCrystal 4.4.6, shown on the validation page.

import json

import NCrystal as NC
from phonons import cell, sites, spacegroup

from ncdataprep import matutils, phonons

fn = 'Mg2SiO4_sg62_MagnesiumSilicate.ncmat'
fn_oclimax = fn.replace( '.ncmat', '_oclimax.ncmat' )

header = """
Forsterite (Mg2SiO4, magnesium orthosilicate, orthorhombic, SG-62 / Pnma)

Under usual conditions this phase exists from 0 to the melting point at
2163K.

Structure converted from:

   "X-ray determination of electron distributions in forsterite, fayalite
    and tephroite"
   Fujino, K., Sasaki, S., Takeuchi, Y. and Sadanaga, R. [Acta
   Crystallographica B 37, 1981]
   DOI: https://dx.doi.org/10.1107/S0567740881003506
   Crystallography Open Database entry 9016385
   https://www.crystallography.net/cod/9016385.html

That entry is in the setting Pbnm (a=4.7534Aa, b=10.1902Aa, c=5.9783Aa),
converted here to the standard setting Pnma (x,y,z of Pnma are y,z,x of
Pbnm).

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Mg2SiO4 (mp-2895) of its version of 2018-04-17.
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: phonondb, PBEsol phonon calculation of Mg2SiO4 (mp-2895) on NIMS
      MDR:
    https://mdr.nims.go.jp/datasets/0995462c-07bb-441d-8ce3-833074139ad0

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the phonondb calculation [4]. Only the shapes are
used, the magnitudes of the displacements follow from the VDOS curves.
"""

compatible = ( 'https://www.crystallography.net/cod/9015658.html',
               'https://www.crystallography.net/cod/9013093.html',
               'https://www.materialsproject.org/materials/mp-2895' )

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the references [2] and [3], [4] becoming [2]):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-2895 (with Born charges) of phonondb [2], made at its
relaxed cell.
"""

def phonondb_header( text ):
    start = text.index( 'The VDOS curves were calculated' )
    refs = text.index( ' [2]:' )
    nims = text.index( ' [4]:' )
    return ( text[:start] + vdos_phonondb.lstrip( '\n' ) + '\n'
             + text[text.index( 'References:' ):refs]
             + text[nims:].replace( ' [4]:', ' [2]:' )
             .replace( 'calculation [4]', 'calculation [2]' ) )

def uij( site ):
    # Rounded to 4 digits, with the zeros of the site symmetry exact.
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl.rstrip( '123' ), *p,
               *( [ uij( ph[lbl] ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = spacegroup )
    comp.set_atomsites( site_list( with_uij ) )
    return comp

def main():
    text = header.replace( 'COMPATIBLE', '\n'.join( f'   {u}'
                                                    for u in compatible ) )
    comp = composer( text )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    matutils.write_ncmat( comp, fn_oclimax, where = 'output' )
    comp = composer( phonondb_header( text ) )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Mg', 'Si', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
