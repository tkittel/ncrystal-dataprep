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


# Writes KOH_sg4_PotassiumHydroxide.ncmat: the measured room temperature
# structure, P2_1/m with H disordered over the two sides of the mirror
# plane: cell and positions of K and O of Jacobs et al. (1985, X-ray), H
# from the neutron study of KOD of Mach et al. (1987). VDOS curves of the
# file in NCrystal 4.4.6, and shapes of the displacements (uij) from
# phonondb (scripts/phonons.py). Also candidates in output/ (not proposed,
# shown on the validation page): H ordered (P2_1, as proposed by Ibers et
# al. 1960), and the VDOS curves of phonondb instead.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons

fn = 'KOH_sg4_PotassiumHydroxide.ncmat'
fn_ordered = 'KOH_sg4_PotassiumHydroxide_ordered.ncmat'
fn_phonondb = 'KOH_sg4_PotassiumHydroxide_phonondb.ncmat'

# H. Jacobs, J. Kockelkorn and Th. Tacke, Z. Anorg. Allg. Chem. 531 (1985)
# 119, Tables 2 and 3: cell and positions of KOH at 294K (single crystal,
# MoKa, P2_1/m, R=0.047, H not located).
cell = { 'a' : 3.957, 'b' : 3.995, 'c' : 5.742, 'alpha' : 90,
         'beta' : 103.93, 'gamma' : 90 }
pos_k = ( 0.1718, 0.25, 0.2876 )
pos_o = ( 0.3194, 0.25, 0.7699 )

# B. Mach, H. Jacobs and W. Schaefer, Z. Anorg. Allg. Chem. 553 (1987) 187,
# Table 3: KOD at 300K (neutron powder diffraction, P2_1/m, R=5.6%), cell
# and positions of O and D (D half occupied on 4f).
cell_kod = { 'a' : 3.965, 'b' : 3.999, 'c' : 5.728, 'beta' : 104.23 }
O_kod = ( 0.332, 0.25, 0.754 )
D_kod = ( 0.441, 0.180, 0.916 )

def lattice( a, b, c, beta, **_ ):
    t = np.radians( beta )
    return np.array( [ [ a, 0, 0 ], [ 0, b, 0 ],
                       [ c * np.cos( t ), 0, c * np.sin( t ) ] ] )

def h_position():
    # H at the O-D vector of KOD (0.964 Aa, Cartesian) from O of KOH:
    # the positions of D in the cell of KOH would give O-H 0.905 Aa, as O
    # of KOH is 0.06 Aa away from O of KOD (O-O 3.35 against 3.45 Aa).
    v = np.subtract( D_kod, O_kod ) @ lattice( **cell_kod )
    h = np.asarray( pos_o ) + v @ np.linalg.inv( lattice( **cell ) )
    return tuple( float( f'{x:.4f}' ) for x in h )

pos_h = h_position()

header = """
Potassium hydroxide (KOH, monoclinic, SG-11 / P2_1/m)

Under usual conditions this phase exists from 227 to 517K. Below 227K, H
orders antiferroelectrically (P2_1/a, doubled cell), and above 517K KOH is
cubic up to the melting point at 679K.

Structure (cell and positions of K and O) converted from:

   "Hydroxide des Natriums, Kaliums und Rubidiums: Einkristallzuechtung
    und roentgenographische Strukturbestimmung an der bei Raumtemperatur
    stabilen Modifikation"
   Jacobs, H., Kockelkorn, J. and Tacke, Th. [Z. Anorg. Allg. Chem. 531,
   1985]
   DOI: https://dx.doi.org/10.1002/zaac.19855311217

That paper has the cell at 294K (single crystal X-ray diffraction). X-rays
do not locate H. H is disordered over two positions on either side of the
mirror plane through K and O, each half occupied, as found by neutron
diffraction on KOD at 300K [1]. H is placed at the O-D vector of [1]
(O-H 0.964Aa, O-H...O 3.35Aa). Ordered H (P2_1, as proposed by Ibers et
al. [2] from infrared spectra) fits the neutron data worse (R=7.9%
against 5.6%) [1].
NCrystal does not model thermal expansion: the volume grows by 6.2% from
227 to 498K (Table 4 of that paper).

The VDOS curves were calculated using Phonopy[3] input files from[4] and
OCLIMAX[5] software by Kemal Ramic from ESS Spallation Physics group.
They are of harmonic phonons of a DFT structure with ordered H. Their
mean squared displacements of K and O at 294K are 6 and 8% below those
of the X-ray study of the structure, and within the uncertainties of
those of [1]. They reproduce the measured heat capacity [6] within
8% from 50 to 140K, but are too stiff above, as the motion of H becomes
strongly anharmonic (26% less heat capacity than measured at 298K).

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-626716 in the
later version of phonondb [4] (relative to the lattice vectors of its
cell, with beta=111.05, in the setting of the file, H mirrored to the
listed position). Only the shapes are used, the magnitudes of the
displacements follow from the VDOS curves.

References:
 [1]: B. Mach, H. Jacobs and W. Schaefer, "Bindungsverhaeltnisse in
      kristallinen Phasen von Kaliumdeuterohydroxid, KOD", Z. Anorg.
      Allg. Chem. 553 (1987) 187, https://doi.org/10.1002/zaac.19875531022
 [2]: J. A. Ibers, J. Kumamoto and R. G. Snyder, "Structure of Potassium
      Hydroxide: An X-Ray and Infrared Study", J. Chem. Phys. 33 (1960)
      1164, https://doi.org/10.1063/1.1731351
 [3]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [4]: Kyoto University database of phonon calculations (phonondb), files
      for KOH (mp-626716) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/15bda656-6f71-49e4-9965-8a5b80497483
 [5]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [6]: M. A. White, A. Perrott, D. Britten and M. J. M. van Oort,
      "Thermodynamic characterization of the low-temperature phase
      transformations in KOH and KOD", J. Chem. Phys. 89 (1988) 4346,
      https://doi.org/10.1063/1.454819
"""

def phonondb_uij():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['sites']

def rounded( u ):
    return [ float( f'{x:.4g}' ) for x in u ]

def mirrored( u ):
    # The tensor of the mirror image (y -> -y): U12 and U23 negated.
    return [ *u[:3], -u[3], u[4], -u[5] ]

def sites( ordered = False ):
    # (element, x, y, z, [occupancy,] uij). K and O lie on the mirror plane
    # (site symmetry m): U12=U23=0 there. The H of phonondb is on the side
    # y>1/4 (as H of the ordered candidate), the listed H of the disordered
    # structure on the other.
    ph = { el : rounded( v['uij'] ) for el, v in phonondb_uij().items() }
    if ordered:
        return [ ( 'K', *pos_k, ph['K'] ), ( 'O', *pos_o, ph['O'] ),
                 ( 'H', pos_h[0], 0.5 - pos_h[1], pos_h[2], ph['H'] ) ]
    onm = lambda u: [ *u[:3], 0.0, u[4], 0.0 ] # noqa: E731
    return [ ( 'K', *pos_k, onm( ph['K'] ) ), ( 'O', *pos_o, onm( ph['O'] ) ),
             ( 'H', *pos_h, 0.5, mirrored( ph['H'] ) ) ]

def composer( text, ordered = False ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '4:b' if ordered else '11:b' )
    comp.set_atomsites( sites( ordered ) )
    return comp

def set_vdos_old( comp ):
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )

def main():
    print( f'H at {pos_h}' )
    comp = composer( header )
    set_vdos_old( comp )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As KOH_sg4_PotassiumHydroxide.ncmat, with H ordered '
                     '(P2_1, on one side of the mirror\nplane of P2_1/m, as'
                     ' proposed by Ibers et al. 1960).', ordered = True )
    set_vdos_old( comp )
    matutils.write_ncmat( comp, fn_ordered, where = 'output' )
    comp = composer( 'As KOH_sg4_PotassiumHydroxide.ncmat, with the VDOS '
                     'curves of phonondb (PBEsol)\ninstead (see '
                     'scripts/phonons.py).' )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'K', 'O', 'H' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
