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


# Writes Ho2O3_sg206_HolmiumOxide.ncmat: structure of Maslen et al. (1996,
# 293K, COD 2101512), VDOS curves of the earlier file, and shapes of the
# displacements (uij) from phonondb (scripts/phonons.py). Also output/ with
# the VDOS curves of phonondb instead, for comparisons only.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Ho2O3_sg206_HolmiumOxide.ncmat'
a, x = 10.605, -0.03199
o = ( 0.3908, 0.1516, 0.3798 )

header = """
Holmium Oxide (Ho2O3, holmia, C-type, cubic, SG-206 / Ia-3)

Under usual conditions this phase exists from 0 to 2538K.

Structure converted from:

   "A synchrotron X-ray study of the electron density in C-type rare earth
    oxides"
   Maslen, E. N., Streltsov, V. A. and Ishizawa, N. [Acta Crystallographica
   B 52, 1996]
   DOI: https://dx.doi.org/10.1107/S0108768195013371
   Crystallography Open Database entry 2101512
   https://www.crystallography.net/cod/2101512.html

That entry has a=10.6050Aa at 293K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/2106880.html
   https://www.materialsproject.org/materials/mp-812

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Ho2O3 (mp-812) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/df12e7a7-fa60-4966-bf06-1ea723de215f
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-812 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.

Paramagnetic scattering by the Ho3+ ions is not included: measured total
cross sections of Ho from Ho2O3 samples exceed the sum of the 1/v
absorption and free scattering cross sections by about 25 barn at 25meV.
"""

def uij( site ):
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def composer( text ):
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 206 )
    comp.set_atomsites( [ ( 'Ho', 0.25, 0.25, 0.25, uij( ph['Ho8b'] ) ),
                          ( 'Ho', x, 0, 0.25, uij( ph['Ho24d'] ) ),
                          ( 'O', *o, uij( ph['O48e'] ) ) ] )
    return comp

def main():
    comp = composer( header )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the VDOS curves of phonondb '
                     '(scripts/phonons.py).' )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Ho', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
