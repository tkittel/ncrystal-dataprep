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


# Writes results/GaSe_sg194_GalliumSelenide.ncmat: the structure of the
# single crystal study of Benazeth et al. (1988, 293K), with Ga and Se on the
# sites where all studies of the structure put them, and the VDOS curves of
# the data file of NCrystal 4.4.6.

import numpy as np

from ncdataprep import matutils, review

fn = 'GaSe_sg194_GalliumSelenide.ncmat'
spacegroup = 194
# S. Benazeth, Nguyen-Huy Dung, M. Guittard and P. Laruelle, Acta Cryst. C 44
# (1988) 234: cell (abstract), positions and Beq (Aa^2) on 4f (Table 1).
cell = { 'a' : 3.750, 'b' : 3.750, 'c' : 15.995, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
benazeth = { 'Ga' : ( 0.1736, 1.04 ), 'Se' : ( 0.60151, 0.97 ) }

header = """
Gallium selenide (GaSe, beta polytype, hexagonal, SG-194 / P6_3/mmc)

GaSe melts at about 1230K. Its layers (Se-Ga-Ga-Se) stack in several
polytypes, of which the beta polytype (2H) is described. Most grown
crystals are reported to be of the epsilon polytype (P-6m2), and stacking
faults make the two hard to tell apart in powder diffraction (Benazeth et
al.).

Structure converted from:

   "Affinement sur monocristal de la structure du polytype 2H du
    seleniure de gallium GaSe forme beta"
   Benazeth, S., Nguyen-Huy Dung, Guittard, M. and Laruelle, P.
   [Acta Crystallographica C 44, 1988]
   DOI: https://dx.doi.org/10.1107/S0108270187010102

Single crystal X-ray diffraction at 293K: Ga at z={zga} and Se at
z={zse} (Ga-Ga {gaga}Aa, Ga-Se {gase}Aa within a layer).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008968.html
   https://www.materialsproject.org/materials/mp-1943

The second is relaxed by DFT, with c 3.3% larger. Entry 1530863 of the
Crystallography Open Database (Tatarinova, Auleitner and Pinsker 1956,
electron diffraction) has Ga and Se swapped (Se-Se pairs at 2.32Aa).

The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [1] from the phonopy [2] files of phonondb [3]. Above their
first point (2.25meV) they agree with the phonon density of states of
phonondb, but that point is too high and NCrystal extends the curves below
it as E^2. So the mean squared displacements they give at 293K (Ga {mga},
Se {mse}Aa^2) are about 16% above those of phonopy on the same force
constants, and {rga} (Ga) and {rse} (Se) times those of the Beq measured
by Benazeth et al. (Ga {bga}, Se {bse}Aa^2). By phonondb, Ga and Se move
about 1.5 and 1.7 times more along c than normal to it, but the file has
no uij.

References:
 [1]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [2]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
 [3]: phonondb of A. Togo, files for GaSe (mp-1943) of its version of
      2018-04-17. A later version is at:
     https://mdr.nims.go.jp/datasets/34b3f880-e8f4-4236-9073-ad313db19812
"""

def site_list():
    return [ ( el, 1 / 3, 2 / 3, z ) for el, ( z, _ ) in benazeth.items() ]

def measured_msd():
    # msd (Aa^2) of the Beq of Benazeth et al.
    return { el : b / ( 8 * np.pi**2 ) for el, ( _, b ) in benazeth.items() }

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def composer( text ):
    return review.composer( text, cell, spacegroup, site_list() )

def text():
    m = review.msd( review.with_curves( composer( '' ), old() ) )
    b = measured_msd()
    c = cell['c']
    zga, zse = benazeth['Ga'][0], benazeth['Se'][0]
    gaga = ( 0.5 - 2 * zga ) * c
    gase = np.hypot( cell['a'] / np.sqrt( 3 ), ( zga - zse + 0.5 ) * c )
    return header.format(
        zga = zga, zse = zse, gaga = f'{gaga:.3f}', gase = f'{gase:.3f}',
        mga = m['Ga'], mse = m['Se'],
        rga = f'{float( m["Ga"] ) / b["Ga"]:.2f}',
        rse = f'{float( m["Se"] ) / b["Se"]:.2f}',
        bga = f'{b["Ga"]:.4f}', bse = f'{b["Se"]:.4f}' )

def main():
    matutils.write_ncmat( review.with_curves( composer( text() ), old() ),
                          fn )

if __name__ == '__main__':
    main()
