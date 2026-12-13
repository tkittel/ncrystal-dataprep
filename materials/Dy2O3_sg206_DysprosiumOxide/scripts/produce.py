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


# Writes Dy2O3_sg206_DysprosiumOxide.ncmat: the cell of Maslen et al. (1996,
# 293K) with the positions of mp-2345 (DFT), VDOS curves of the earlier
# file, and shapes of the displacements (uij) from phonondb
# (scripts/phonons.py). Also output/ with the VDOS curves of phonondb
# instead, for comparisons only.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Dy2O3_sg206_DysprosiumOxide.ncmat'
a, x = 10.6706, -0.0323
o = ( 0.3912, 0.1515, 0.3794 )

header = """
Dysprosium Oxide (Dy2O3, dysprosia, C-type, cubic, SG-206 / Ia-3)

Under usual conditions this phase exists from 0 to 2223K.

Lattice parameter (a=10.6706Aa at 293K) of:

   "A synchrotron X-ray study of the electron density in C-type rare earth
    oxides"
   Maslen, E. N., Streltsov, V. A. and Ishizawa, N. [Acta Crystallographica
   B 52, 1996]
   DOI: https://dx.doi.org/10.1107/S0108768195013371

with the atomic positions of the DFT calculation of the Materials Project:

   https://www.materialsproject.org/materials/mp-2345

That study also refined the positions, which are not in the
Crystallography Open Database. Positions of DFT calculations of the
Materials Project, scaled to the measured cells, agree with the refined
positions of Ho2O3, Y2O3 and Lu2O3 within 0.006Aa in the metal-oxygen
distances.

Crystallography Open Database entry 1539592 (Antic et al. 1993, Dy2O3)
has a=10.63Aa, the cell of the Y1.26Dy0.74O3 sample of that study.

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Dy2O3 (mp-2345) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/96fcb480-6949-4c69-bb9f-5f3df69dc851
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-2345 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.

Dy is a strong absorber. NCrystal models absorption as 1/v: measured total
cross sections of Dy from Dy2O3 samples are 6% below the sum of the
absorption and free scattering cross sections at 25meV, 14% at 0.14eV and
45% near 1eV, below a resonance at 1.7eV. Magnetic scattering by the Dy3+
ions is not included.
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
    comp.set_atomsites( [ ( 'Dy', 0.25, 0.25, 0.25, uij( ph['Dy8b'] ) ),
                          ( 'Dy', x, 0, 0.25, uij( ph['Dy24d'] ) ),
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
    for el in ( 'Dy', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
