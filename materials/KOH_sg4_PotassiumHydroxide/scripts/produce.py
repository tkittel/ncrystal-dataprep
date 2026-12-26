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
# plane: cell, positions and shapes of the displacements (uij) of K and O
# of Jacobs et al. (1985, X-ray), H from the neutron study of KOD of Mach
# et al. (1987), with the uij shape of phonondb (scripts/phonons.py). VDOS
# curves of the file in NCrystal 4.4.6 (phonondb through OCLIMAX). Also
# candidates in output/ (shown on the validation page): H ordered (P2_1,
# as proposed by Ibers et al. 1960), and the VDOS curves of phonondb made
# with phonopy.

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
# Table 3: U (Aa^2, CIF convention) of K and O at 294K, with their
# uncertainties (U12=U23=0 on the mirror plane).
jacobs_u = { 'K' : { 'U11' : ( 0.0218, 0.0002 ), 'U22' : ( 0.0199, 0.0002 ),
                     'U33' : ( 0.0327, 0.0002 ), 'U13' : ( 0.0085, 0.0002 ) },
             'O' : { 'U11' : ( 0.0242, 0.0008 ), 'U22' : ( 0.0263, 0.0009 ),
                     'U33' : ( 0.041, 0.001 ), 'U13' : ( 0.0058, 0.0008 ) } }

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
cubic up to the melting point at 679K. The name of this file gives space
group 4 (P2_1) of the model with ordered H of Ibers et al. [2].

Structure (cell, and positions and anisotropic displacements of K and O)
converted from:

   "Hydroxide des Natriums, Kaliums und Rubidiums: Einkristallzuechtung
    und roentgenographische Strukturbestimmung an der bei Raumtemperatur
    stabilen Modifikation"
   Jacobs, H., Kockelkorn, J. and Tacke, Th. [Z. Anorg. Allg. Chem. 531,
   1985]
   DOI: https://dx.doi.org/10.1002/zaac.19855311217

Jacobs et al. measured at 294K by single crystal X-ray diffraction, which
does not locate H. H is disordered over two positions on either side of
the mirror plane through K and O, each half occupied, as found by neutron
diffraction on KOD at 300K [1]. H is placed at the O-D vector of [1] (O-H
0.964Aa, O-O 3.35Aa). Ordered H (P2_1, as proposed by Ibers et al. [2]
from infrared spectra) fits the neutron data worse (R=7.9% against 5.6%)
[1]. NCrystal does not model thermal expansion: the volume grows by 6.2%
from 227 to 498K (Jacobs et al.).

The Materials Project entry of KOH is a DFT structure with ordered H
(P2_1), with 8.7% less volume than measured (density 2.315g/cm3):

   https://www.materialsproject.org/materials/mp-626716

The VDOS curves were calculated by Kemal Ramic (ESS Spallation Physics
group) with OCLIMAX [5] from the Phonopy [3] files of the PBEsol phonon
calculation of mp-626716 (ordered H) in phonondb [4]. Phonopy gives 25 to
32% smaller mean squared displacements on the same force constants: the
curves have more weight at low energy. Their displacements of K and O at
294K are 6 and 8% below those of Jacobs et al., and within the
uncertainties of those of [1]. Their heat capacity is above the measured
one [6] from 20 to 77K (by up to 45% near 29K), which a harmonic heat
capacity can not be: the lowest phonon energies are too low. It is within
8% from 53 to 140K, and 26% below at 298K, as the reorientation of OH is
not harmonic.

The shapes of the anisotropic displacements (uij) of K and O are those
measured by Jacobs et al. (at 294K). The DFT phonons of [4] would make
U33 of K and O 24 and 31% smaller than measured and give O its largest
displacement along a instead of nearly along c (changing the Bragg cross
sections by 0.4% on average). Those of H were calculated with Phonopy for
293K from [4] (relative to the lattice vectors of its cell, with
beta=111.05, in the setting of this file, mirrored to the listed
position). Only the shapes are used, the magnitudes of the displacements
follow from the VDOS curves.

References:
 [1]: B. Mach, H. Jacobs and W. Schaefer, "Bindungsverhaeltnisse in
      kristallinen Phasen von Kaliumdeuterohydroxid, KOD", Z. Anorg.
      Allg. Chem. 553 (1987) 187, https://doi.org/10.1002/zaac.19875531022
 [2]: J. A. Ibers, J. Kumamoto and R. G. Snyder, "Structure of Potassium
      Hydroxide: An X-Ray and Infrared Study", J. Chem. Phys. 33 (1960)
      1164, https://doi.org/10.1063/1.1731351
 [3]: A. Togo and I. Tanaka, "First principles phonon calculations in
      materials science", Scr. Mater. 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
 [4]: A. Togo, phonondb, PBEsol calculation of KOH (mp-626716), version
      of 2018-04-17, with the same force constants as:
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

def measured_uij( el ):
    # U11 U22 U33 U12 U13 U23 of Jacobs et al. (U12=U23=0 on the mirror).
    u = { k : v[0] for k, v in jacobs_u[el].items() }
    return [ u['U11'], u['U22'], u['U33'], 0.0, u['U13'], 0.0 ]

def sites( ordered = False, dft_uij = False ):
    # (element, x, y, z, [occupancy,] uij). K and O lie on the mirror plane
    # (site symmetry m): U12=U23=0 there. Their uij are measured, or with
    # dft_uij those of phonondb (U12, U23 of 7e-5 to 4e-4 Aa^2 set to 0).
    # The H of phonondb is on the side y>1/4 (as H of the ordered
    # candidate), the listed H of the disordered structure on the other.
    ph = { el : rounded( v['uij'] ) for el, v in phonondb_uij().items() }
    onm = lambda u: [ *u[:3], 0.0, u[4], 0.0 ] # noqa: E731
    u = { el : onm( ph[el] ) if dft_uij else measured_uij( el )
          for el in ( 'K', 'O' ) }
    if ordered:
        return [ ( 'K', *pos_k, u['K'] ), ( 'O', *pos_o, u['O'] ),
                 ( 'H', pos_h[0], 0.5 - pos_h[1], pos_h[2], ph['H'] ) ]
    return [ ( 'K', *pos_k, u['K'] ), ( 'O', *pos_o, u['O'] ),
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
    comp = composer( 'As KOH_sg4_PotassiumHydroxide.ncmat, with VDOS curves '
                     'made with Phonopy from\nthe phonondb calculation of '
                     'mp-626716 (PBEsol) instead of OCLIMAX.' )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'K', 'O', 'H' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
