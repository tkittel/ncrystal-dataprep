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


# Writes Zr_sg194.ncmat: the header rewritten, the data lines as in the
# file of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008523, and the
# VDOS curve digitised from Crocombette et al. 2015). Also the proposed
# output/Zr_sg194.ncmat: the same structure with the VDOS of the force
# constants that Stassis et al. 1978 fitted to the dispersion measured at
# 295K (Table II, input/stassis1978_table2.csv).

import numpy as np
from bvkmodel import cell

from ncdataprep import matutils

fn = 'Zr_sg194.ncmat'

header = """
Zirconium (alpha-Zr, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 1135K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Hexagonal closest packed, hcp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008523
   https://www.crystallography.net/cod/9008523.html
   (also AMCSD entry 0011201)

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-131

{vdos}

The site (-6m2) allows different displacements in the basal plane and
along c. No measured values were found, and they are taken as isotropic
(no uij).
"""

vdos_crocombette = """
The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 1 of:

   "Effect of the variation of the electronic density of states of
    zirconium and tungsten on their respective thermal conductivity
    evolution with temperature"
   J.-P. Crocombette, P. Notargiacomo and M.-C. Marinica,
   J. Phys.: Condens. Matter 27 (2015) 165501
   https://doi.org/10.1088/0953-8984/27/16/165501

It is the phonon density of states of an embedded atom potential of Zr
(no. 2 of M. I. Mendelev and G. J. Ackland, Phil. Mag. Lett. 87 (2007) 349,
https://doi.org/10.1080/09500830701191393), and is too soft: its heat
capacity is above Cp measured by G. B. Skinner and H. L. Johnston, J. Am.
Chem. Soc. 73 (1951) 4549, https://doi.org/10.1021/ja01154a016 (electronic
part included) by 10% from 30 to 60K and 5% from 60 to 100K, and 2.9%
above Cp of NIST-JANAF at 100K, which a harmonic heat capacity can not
exceed. Its mean squared displacement at 293K is 0.00767Aa^2
(B=0.606Aa^2), 6% above that of the model of V. F. Sears and S. A.
Shelley, Acta Cryst. A47 (1991) 441,
https://doi.org/10.1107/S0108767391002970, fitted to the phonon spectrum
from the dispersion measured by C. Stassis et al., Phys. Rev. B 18 (1978)
2632, https://doi.org/10.1103/PhysRevB.18.2632. The force constants that
Stassis et al. fitted to that dispersion give 5% above it too, so the msd
does not tell the two apart.
"""

vdos_stassis = """
The VDOS curve was calculated for NCrystal from the force constants of the
sixth-neighbour modified axially symmetric Born-von Karman model fitted
to the phonon dispersion measured by inelastic neutron scattering at
295K, Table II of:

   "Temperature dependence of the normal vibrational modes of hcp Zr"
   C. Stassis, J. Zarestky, D. Arch, O. D. McMasters and B. N. Harmon
   Phys. Rev. B 18 (1978) 2632
   https://doi.org/10.1103/PhysRevB.18.2632

The model reproduces the 93 frequencies measured at 295K (Table I there,
about 80 distinct modes) with a root mean square deviation of 2.5%. Its
heat capacity is above Cp measured by G. B. Skinner and H. L. Johnston, J.
Am. Chem. Soc. 73 (1951) 4549, https://doi.org/10.1021/ja01154a016
(electronic part included) from 25 to 95K, by up to 7.9% at 31K, 3.4 to
3.6% from 41 to 54K and 0.1 to 1.3% from 65 to 95K, which a harmonic heat
capacity can not be, and 0.4 to 1.9% below it from 100 to 150K. Phonons at
low temperatures are stiffer than at 295K: of the seven modes Stassis et
al. measured at 5.5K and 295K, the transverse acoustic mode at A and the
E2g mode at Gamma are 4 to 5% higher at 5.5K (one more 1.2%, one 0.8%,
three 1.9 to 8.2% lower). Its mean squared displacement at 293K is
{msd:.5f}Aa^2 (B={b:.3f}Aa^2).
"""

def stassis_curve():
    # The VDOS curve of output/vdos_stassis1978.txt (scripts/bvkmodel.py).
    E, g = np.loadtxt( matutils.subdir( 'output' ) / 'vdos_stassis1978.txt',
                       unpack = True )
    return E, g

def bvk_file( vdos, E, g ):
    # Composer of the data file with the VDOS curve (E, g) and the header
    # with the text vdos, which may hold {msd} and {b}: the msd (Aa^2) at
    # 293K of the file and B.
    import NCrystal as NC
    def comp( text ):
        c = NC.NCMATComposer()
        c.add_comments( [ '<<disableautotitle>>', '', *header.format(
            vdos = text.strip( '\n' ) ).strip( '\n' ).split( '\n' ) ] )
        c.set_cellsg( a = cell[0], b = cell[0], c = cell[1], alpha = 90,
                      beta = 90, gamma = 120, spacegroup = 194 )
        c.set_atomsites( [ ( 'Zr', 1 / 3, 2 / 3, 1 / 4 ) ] )
        c.set_dyninfo_vdos( 'Zr', ( E[0], E[-1] ), g )
        return c
    msd = NC.directMultiCreate( comp( '' ).create_ncmat(), 'temp=293K'
                                ).info.atominfos[0].msd
    return comp( vdos.format( msd = msd, b = 8 * np.pi**2 * msd ) )

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header.format(
        vdos = vdos_crocombette.strip( '\n' ) ) ), fn )
    matutils.write_ncmat( bvk_file( vdos_stassis, *stassis_curve() ), fn,
                          where = 'output' )

if __name__ == '__main__':
    main()
