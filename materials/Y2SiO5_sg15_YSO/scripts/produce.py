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


# Writes Y2SiO5_sg15_YSO.ncmat: the cell of Maksimov et al. (1970, COD
# 1542007, converted to the setting C2/c) with the positions of the PBEsol
# relaxation of mp-3520 in phonondb, and shapes of the displacements (uij)
# from phonondb (scripts/phonons.py). The data file in results/ keeps the
# VDOS curves of NCrystal 4.4.6 (made with OCLIMAX from the same phonondb
# calculation). Proposed is output/Y2SiO5_sg15_YSO.ncmat, with VDOS curves
# made with phonopy from that calculation, closer to the measured
# displacements and heat capacity (README.md). The curves made with OCLIMAX
# are also written as output/Y2SiO5_sg15_YSO_oclimax.ncmat, for the
# validation page.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Y2SiO5_sg15_YSO.ncmat'
fn_oclimax = 'Y2SiO5_sg15_YSO_oclimax.ncmat'
# COD 1542007 (I2/a: a=10.41, b=6.721, c=12.49, beta=102.65) as C2/c:
cell = { 'a' : 14.402, 'b' : 6.721, 'c' : 10.410, 'alpha' : 90,
         'beta' : 122.201, 'gamma' : 90 }
labels = ( 'Y1', 'Y2', 'Si', 'O1', 'O2', 'O3', 'O4', 'O5' )

structure = """
Yttrium oxyorthosilicate (Y2SiO5, YSO, X2 form, monoclinic, SG-15 / C2/c)

Under usual conditions this phase exists from 0 to 2343K (the melting
point [3]). It is the form of crystals grown from the melt, metastable
below about 1460K [4], where the X1 form (P2_1/c) is stable.

Lattice parameters of:

   "Crystal structure of yttrium oxyorthosilicate Y2O3 SiO2 and Y2SiO5.
    Dual function of yttrium"
   Maksimov, B. A., Ilyukhin, V. V., Kharitonov, Yu. A. and Belov, N. V.
   [Kristallografiya 15, 1970]
   Crystallography Open Database entry 1542007
   https://www.crystallography.net/cod/1542007.html

(a=10.41Aa, b=6.721Aa, c=12.49Aa, beta=102.65 in the setting I2/a of that
entry). Its cell is 0.2% larger in volume than the powder cell of undoped
Y2SiO5 at 25C quoted by O'Bryan et al. [5]. The atomic positions are those
of the PBEsol calculation of mp-3520 in phonondb [2] (whose cell is 0.6%
smaller in volume) rather than those of that entry, which have three
decimals and no displacements or R factor. They are within 0.033Aa of
those of a single crystal X-ray refinement of Cr-doped Y2SiO5 [4] (with
y=0.03458 for Y1: the 0.3458 printed there does not give its distances),
and the shapes of the displacements below belong to them. With them, the
Bragg cross sections (without uij) agree with those of COD 1542007 within
0.6% on average, and with the measured positions of [4] in the same cell
within 0.5%.

The Materials Project entry of this structure:

   https://www.materialsproject.org/materials/mp-3520

(its DFT cell is 0.7% larger in volume than the one used here).
"""

refs = """
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: A. Togo, phonondb, PBEsol calculation of Y2SiO5 (mp-3520), version
      of 2018-04-17, with the same force constants as:
    https://mdr.nims.go.jp/datasets/941d3c98-49cb-4c0f-84f0-6d7b6292752b
 [3]: C. D. Brandle, A. J. Valentino and G. W. Berkstresser, "Czochralski
      growth of rare-earth orthosilicates (Ln2SiO5)", J. Cryst. Growth 79
      (1986) 308, https://doi.org/10.1016/0022-0248(86)90454-9
 [4]: N. I. Leonyuk, E. L. Belokoneva, G. Bocelli, L. Righi, E. V.
      Shvanskii, R. V. Henrykhson, N. V. Kulman and D. E. Kozhbakhteeva,
      "Crystal growth and structural refinements of the Y2SiO5, Y2Si2O7
      and LaBSiO5 single crystals", Cryst. Res. Technol. 34 (1999) 1175,
      https://doi.org/10/frh8ws (short form of the DOI
      10.1002/(SICI)1521-4079(199911)34:9<1175::AID-CRAT1175>3.0.CO;2-2)
 [5]: H. M. O'Bryan, P. K. Gallagher and G. W. Berkstresser, "Thermal
      expansion of Y2SiO5 single crystals", J. Am. Ceram. Soc. 71 (1988)
      C42, https://doi.org/10.1111/j.1151-2916.1988.tb05779.x
 [6]: D. Serrano, T. Klein, C. Marcenat, P. Goldner, M. T. Hartman, B.
      Fang, Y. Le Coq and S. Seidelin, "From heat capacity to coherence in
      ultranarrow-linewidth solid-state optical emitters at subkelvin
      temperatures", Phys. Rev. Applied 25 (2026) 044032,
      https://doi.org/10.1103/vj7j-jp9y
"""

ref_oclimax = """\
 [7]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
"""

uij = """
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy [1] for 293K from the calculation of [2]. Only the shapes are
used, the magnitudes of the displacements follow from the VDOS curves.
"""

vdos_phonopy = """
The VDOS curves were calculated with Phonopy [1] from the PBEsol phonon
calculation of mp-3520 in phonondb [2] (supercell of 128 atoms, no Born
charges, so no LO-TO splitting). In that calculation the lowest acoustic
branch is imaginary near Gamma in about a third of all directions (along
b* up to a wave vector of 0.015 to 0.02/Aa, 2pi not included), and the
curves have too much weight below about 6meV: their Debye temperature at
0K is 392K, against 562K from the T^3 term of the heat capacity measured
by Serrano et al. [6], and their heat capacity is above the measured one
up to 250K (by 82% at 10K, 30% at 20K, 8% at 44K, 1.5% at 250K). Their
mean squared displacements at 293K are 11% (Y), 0% (Si) and 10% (O)
above those of the X-ray refinement [4], and probably several per cent
too large: scaled down below 4 to 6meV to give the measured heat capacity
at 5K, the curves give 8 to 12% (Y), 9 to 13% (Si) and 5.5 to 8% (O)
less.
"""

vdos_oclimax = """
The VDOS curves were calculated using Phonopy [1] input files from [2] and
OCLIMAX [7] software by Kemal Ramic from ESS Spallation Physics group. Their
mean squared displacements at 293K are 37% (Y), 24% (Si) and 34% (O) above
those of the X-ray refinement [4], and their heat capacity is above the one
measured by Serrano et al. [6] up to 250K (by 200% at 10K, 80% at 20K, 26%
at 44K, 3% at 250K). In the calculation of [2] the lowest acoustic branch
is imaginary near Gamma in about a third of all directions.
"""

def header( vdos ):
    return ( structure + vdos + refs
             + ( ref_oclimax if 'OCLIMAX' in vdos else '' ) + uij )

def sites():
    # (element, position, uij) of the sites, from scripts/phonons.py.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl.rstrip( '12345' ),
               tuple( round( x, 4 ) for x in ph[lbl]['position_phonopy'] ),
               [ float( f'{u:.4g}' ) for u in ph[lbl]['uij'] ] )
             for lbl in labels ]

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '15:b1' )
    comp.set_atomsites( [ ( el, *p, u ) for el, p, u in sites() ] )
    return comp

def main():
    comp = composer( header( vdos_oclimax ) )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    matutils.write_ncmat( comp, fn_oclimax, where = 'output' )
    comp = composer( header( vdos_phonopy ) )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Y', 'Si', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
