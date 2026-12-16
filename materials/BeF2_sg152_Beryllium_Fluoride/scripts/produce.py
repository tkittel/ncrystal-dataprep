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



# Writes BeF2_sg152_Beryllium_Fluoride.ncmat: structure of Ghalsasi and
# Ghalsasi (2011, COD 4324085, at 100K) with its representative positions,
# VDOS curves of the earlier file, and shapes of the displacements (uij)
# from phonondb (scripts/phonons.py). Also output/ with the VDOS curves of
# phonondb instead, for comparisons only.

import json

import NCrystal as NC
from phonons import cell, sites

from ncdataprep import matutils, phonons

fn = 'BeF2_sg152_Beryllium_Fluoride.ncmat'

header = """
Beryllium Fluoride (BeF2, alpha-quartz type, trigonal, SG-152 / P3_121)

Under usual conditions this phase exists from 0 to 500K, where it turns
into the high-quartz form, which melts at 825K (NIST-JANAF).

Structure converted from:

   "Single Crystal X-Ray Structure of BeF2: alpha-Quartz"
   Ghalsasi, P. and Ghalsasi, P. S. [Inorganic Chemistry 50, 2011]
   DOI: https://dx.doi.org/10.1021/ic101248g
   Crystallography Open Database entry 4324085
   https://www.crystallography.net/cod/4324085.html

That entry has the cell and positions at 100K. Neutron diffraction at
ambient temperature [4] gives the same positions within 0.0006, and a cell
0.13% (a) and 0.17% (c) smaller, probably a difference of calibration. The
DFT structure of mp-15951 has a 1.5% shorter a axis (Bragg cross sections
5% different).

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for BeF2 (mp-15951) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/f6e6320b-bd90-4fa5-aa66-d94c4c99d73b
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Wright, A. F., Fitch, A. N. and Wright, A. C., "The preparation and
      structure of the alpha- and beta-quartz polymorphs of beryllium
      fluoride", Journal of Solid State Chemistry 73 (1988) 298,
      https://doi.org/10.1016/0022-4596(88)90113-2

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-15951 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves. Neutron diffraction at
ambient temperature [4] gives a similar shape for F (principal axes within
21 degrees) and a more anisotropic one for Be, with Ueq of 0.0121Aa^2 (Be)
and 0.0224Aa^2 (F), while the VDOS curves give {mbe}Aa^2 and {mf}Aa^2 at
293K. The X-ray uij at 100K of the structure reference are 2.7 times those
of the VDOS curves.
"""

def uij( site, lbl ):
    u = [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
          for u in site['uij'] ]
    if lbl == 'Be':
        # Site symmetry 2 (along a): U12=U22/2 and U13=U23/2 exactly.
        u[3], u[4] = u[1] / 2, u[5] / 2
    return u

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl, *p, *( [ uij( ph[lbl], lbl ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = 152 )
    comp.set_atomsites( site_list( with_uij ) )
    return comp

def with_old_curves( comp ):
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    return comp

def main():
    info = with_old_curves( composer( '' ) ).load( 'temp=293K' ).info
    msd = { ai.atomData.displayLabel() : f'{ai.msd:.4f}'
            for ai in info.atominfos }
    comp = with_old_curves( composer( header.format( mbe = msd['Be'],
                                                     mf = msd['F'] ) ) )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the VDOS curves of phonondb '
                     '(scripts/phonons.py).' )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in sites:
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
