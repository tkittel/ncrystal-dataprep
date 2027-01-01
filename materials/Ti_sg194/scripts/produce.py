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


# Writes Ti_sg194.ncmat: the header rewritten, the data lines as in the
# file of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008517, and the
# VDOS curve digitised from Stassis et al. 1979). Also, for comparison
# only, output/Ti_sg194_bvk_stassis1979.ncmat: the same structure with the
# VDOS calculated from the force constants of Table II of that paper
# (scripts/bvkmodel.py), not adopted (see README.md).

import NCrystal as NC
import numpy as np
from bvkmodel import cell

from ncdataprep import compare, matutils

fn = 'Ti_sg194.ncmat'
fn_bvk = 'Ti_sg194_bvk_stassis1979.ncmat'

header = """
Titanium (alpha-Ti, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 1166K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Hexagonal closest packed, hcp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008517
   https://www.crystallography.net/cod/9008517.html
   (also AMCSD entry 0011195)

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9016190.html
   https://www.crystallography.net/cod/9017383.html
   https://www.materialsproject.org/materials/mp-46

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 5 of:

   "Lattice dynamics of hcp Ti"
   C. Stassis, D. Arch, B. N. Harmon and N. Wakabayashi
   Phys. Rev. B 19 (1979) 181
   https://doi.org/10.1103/PhysRevB.19.181

It is the frequency distribution of the force constants fitted there to the
phonon dispersion measured by neutron scattering at 295K. The curve is
somewhat soft at low temperatures: against the heat capacity of R. J.
Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), less gamma T, its Cv is
2 to 6% above from 25 to 90K. Below 20K it is 5 to 19% below, from the part
below 5meV, where the curve is extended as E^2 (Debye temperature at 0K 445K,
against 420K measured). Its mean squared displacement at 293K is 0.00668Aa^2
(B=0.527Aa^2).

The site (-6m2) allows different displacements in the basal plane and
along c. No measured values were found, and they are taken as isotropic
(no uij).
"""

header_bvk = """
Titanium (alpha-Ti, hcp, hexagonal, SG-194 / P6_3/mmc), for comparison
only: the structure of Ti_sg194.ncmat with the VDOS curve calculated for
NCrystal from the force constants of the sixth-neighbour modified axially
symmetric Born-von Karman model fitted to the phonon dispersion measured
by neutron scattering at 295K, Table II of:

   "Lattice dynamics of hcp Ti"
   C. Stassis, D. Arch, B. N. Harmon and N. Wakabayashi
   Phys. Rev. B 19 (1979) 181
   https://doi.org/10.1103/PhysRevB.19.181

(the row printed C_BZ(6,1-2) taken as C_BZ(5,1-2)). The model reproduces
the 79 frequencies measured at 295K with a root mean square deviation of
3.1%, but its sound velocities are about 10% off those of the measured
elastic constants. Its Debye temperature at 0K is {theta0:.0f}K (420K
measured), and its heat capacity is up to 15% above that of R. J.
Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), less gamma T below
100K (10% on average from 30 to 60K). Its mean squared displacement at
293K is {msd:.5f}Aa^2 (B={b:.3f}Aa^2).
"""

def theta0_first( c ):
    # Debye temperature at 0K (K) of a curve from compare.full_curve: that
    # of the E^2 law below its first point, as NCrystal extends it (as
    # compare.theta0_e2 for a data file). The first 401 points of c are the
    # E^2 part.
    E, g = c
    return ( 3 * E[401]**2 / g[401] )**( 1 / 3 ) / compare.KB

def bvk_curve():
    # The VDOS curve of output/vdos_stassis1979.txt (scripts/bvkmodel.py).
    return np.loadtxt( matutils.subdir( 'output' ) / 'vdos_stassis1979.txt',
                       unpack = True )

def bvk_file( E, g ):
    # Composer of the comparison file with the VDOS curve (E, g).
    def comp( text ):
        c = NC.NCMATComposer()
        c.add_comments( [ '<<disableautotitle>>', '',
                          *text.strip( '\n' ).split( '\n' ) ] )
        c.set_cellsg( a = cell[0], b = cell[0], c = cell[1], alpha = 90,
                      beta = 90, gamma = 120, spacegroup = 194 )
        c.set_atomsites( [ ( 'Ti', 1 / 3, 2 / 3, 1 / 4 ) ] )
        c.set_dyninfo_vdos( 'Ti', ( E[0], E[-1] ), g )
        return c
    # msd and Debye temperature at 0K of the curve as the file holds it.
    info = NC.directMultiCreate( comp( 'x' ).create_ncmat(), 'temp=293K'
                                 ).info
    msd = info.atominfos[0].msd
    di = info.dyninfos[0]
    th = theta0_first( compare.full_curve( di.vdosOrigEgrid(),
                                           di.vdosOrigDensity() ) )
    return comp( header_bvk.format( msd = msd, b = 8 * np.pi**2 * msd,
                                    theta0 = th ) )

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    matutils.write_ncmat( bvk_file( *bvk_curve() ), fn_bvk, where = 'output' )

if __name__ == '__main__':
    main()
