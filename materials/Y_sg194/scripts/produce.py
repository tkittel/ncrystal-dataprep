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


# Writes Y_sg194.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Spedding et al. 1956, COD 9010984, and the
# VDOS curve of Landolt-Boernstein). Also the proposed output/Y_sg194.ncmat:
# the same structure with the VDOS of the force constants that Sinha et al.
# 1970 fitted to the dispersion measured at 295K (Table III,
# input/sinha1970_table3.csv), on which the curve of Landolt-Boernstein
# rests.

import NCrystal as NC
import numpy as np
from bvkmodel import cell

from ncdataprep import matutils

fn = 'Y_sg194.ncmat'

header = """
Yttrium (Y, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 1751K.

Structure converted from:

   "The crystal structures and lattice parameters of high-purity
    scandium, yttrium and the rare earth metals"
   F. H. Spedding, A. H. Daane and K. W. Herrmann
   Acta Crystallographica 9 (1956) 559
   DOI: https://dx.doi.org/10.1107/S0365110X5600156X
   Crystallography Open Database entry 9010984
   https://www.crystallography.net/cod/9010984.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008521.html
   https://www.materialsproject.org/materials/mp-112

{vdos}

The site (-6m2) allows different displacements in the basal plane and
along c. They are taken as isotropic (no uij): [1] recommends values 4%
smaller along c.

References:
 [1]: N. Gopi Krishna and D. B. Sirdeshmukh, "Compilation of temperature
      factors of hexagonal close packed elements", Acta Cryst. A54 (1998)
      513, https://doi.org/10.1107/S0108767398004176
 [2]: L. D. Jennings, R. E. Miller and F. H. Spedding, "Lattice heat
      capacity of the rare earths. Heat capacities of yttrium and lutetium
      from 15-350 K", J. Chem. Phys. 33 (1960) 1849,
      https://doi.org/10.1063/1.1731516
 [3]: T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome,
      "Low-temperature heat capacity of electrotransport-purified
      scandium, yttrium, gadolinium, and lutetium", Phys. Rev. B 31 (1985)
      235, https://doi.org/10.1103/PhysRevB.31.235
 [4]: J. W. Arblaster, "Selected values of the thermodynamic properties of
      scandium, yttrium, and the lanthanide elements", Handbook on the
      Physics and Chemistry of Rare Earths 43 (2013) 321, Table 20,
      https://doi.org/10.1016/B978-0-444-59536-2.00005-2
"""

vdos_lb = """
The VDOS curve at 295K was taken from the Y section (H. R. Schober and
P. H. Dederichs, pp. 167-169, https://doi.org/10.1007/10201666_50) of:

   Landolt-B"ornstein - Group III Condensed Matter, Volume 13A 1981
   Metals: Phonon States. Electron States and Fermi Surfaces * Phonon
   States of Elements. Electron States and Fermi Surfaces of Alloys
   Editors: K.-H. Hellwege, J. L. Olsen
   https://doi.org/10.1007/b19988

Its mean squared displacement at 295K is 0.0112Aa^2 (B=0.88Aa^2), 8% above
the value recommended in [1] (B=0.82(2)Aa^2).

The curve has too many low energy phonons: its heat capacity is 16 to 20%
above the evaluated one of [4] less the electronic part of [3] from 5 to
15K, 9% at 20K and 2.2% on average from 30 to 60K, which a harmonic heat
capacity can not exceed. Its Debye temperature at 0K is 232K, against
244.4(5)K measured in [3]. From 60 to 298K it is within -2.5 to +1.7% of
[4], whether or not the enhancement of the electronic part measured at low
temperatures holds. Against the calorimetry of [2] (a less pure sample,
1.4 to 2.3% below [4] from 40 to 100K) it is 9 to 14% above from 15 to 30K
and 3.8% from 30 to 60K.
"""

vdos_sinha = """
The VDOS curve was calculated for NCrystal from the force constants of the
sixth-neighbour modified axially symmetric Born-von Karman model fitted
to the phonon dispersion measured by inelastic neutron scattering at
295K, Table III of:

   "Lattice dynamics of yttrium at 295 K"
   S. K. Sinha, T. O. Brun, L. D. Muhlestein and J. Sakurai
   Phys. Rev. B 1 (1970) 2430
   https://doi.org/10.1103/PhysRevB.1.2430

The model reproduces the 91 frequencies measured (Table I there) with a
root mean square deviation of 3.3% (the transverse acoustic branches
along Gamma-M 7 to 8%). The curve used before, from the Y section of
Landolt-Boernstein III/13A (https://doi.org/10.1007/10201666_50), is the
spectrum of the same model, but starts at 4.2meV, and the E^2 law that
NCrystal puts below its first point gives too many phonons there.

Its mean squared displacement at 295K is {msd:.4f}Aa^2 (B={b:.2f}Aa^2),
{db:.0f}% above the value recommended in [1] (B=0.82(2)Aa^2). Along c the
model gives displacements 6% larger than in the basal plane, where [1]
recommends values 4% smaller. Its Debye temperature at 0K is {theta0:.0f}K,
set by the elastic constants at room temperature that the model is fitted
to, against 244.4(5)K measured in [3]. Its
heat capacity is within 1% of the evaluated one of [4] less the electronic
part of [3] at 5K, but 11 and 13% above it at 10 and 15K and 5% from 20
to 30K, which a harmonic heat capacity can not exceed (2% from 20 to 30K
if the enhancement of the electronic part measured at low temperatures
fades). From 30 to 298K it is within 2.4% of [4]. Against
the calorimetry of [2] (a less pure sample, 1.4 to 2.3% below [4] from 40
to 100K) it is 7% above from 20 to 30K and 3.3% from 30 to 60K.
"""

def sinha_curve():
    # The VDOS curve of output/vdos_sinha1970.txt (scripts/bvkmodel.py).
    return np.loadtxt( matutils.subdir( 'output' ) / 'vdos_sinha1970.txt',
                       unpack = True )

def bvk_file( vdos, E, g ):
    # Composer of the data file with the VDOS curve (E, g) and the header
    # with the text vdos, which may hold {msd}, {b}, {db} (B against 0.82,
    # %) and {theta0}: the msd (Aa^2) at 295K of the file, B and the Debye
    # temperature at 0K.
    from ncdataprep import compare
    def comp( text ):
        c = NC.NCMATComposer()
        c.add_comments( [ '<<disableautotitle>>', '', *header.format(
            vdos = text.strip( '\n' ) ).strip( '\n' ).split( '\n' ) ] )
        c.set_cellsg( a = cell[0], b = cell[0], c = cell[1], alpha = 90,
                      beta = 90, gamma = 120, spacegroup = 194 )
        c.set_atomsites( [ ( 'Y', 1 / 3, 2 / 3, 1 / 4 ) ] )
        c.set_dyninfo_vdos( 'Y', ( E[0], E[-1] ), g )
        return c
    msd = NC.directMultiCreate( comp( '' ).create_ncmat(), 'temp=295K'
                                ).info.atominfos[0].msd
    b = 8 * np.pi**2 * msd
    th = compare.theta0( *compare.full_curve( ( E[0], E[-1] ), g ) )
    return comp( vdos.format( msd = msd, b = b, db = 100 * ( b / 0.82 - 1 ),
                              theta0 = th ) )

def main():
    # Only the header changes: the data lines stay as in NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header.format(
        vdos = vdos_lb.strip( '\n' ) ) ), fn )
    matutils.write_ncmat( bvk_file( vdos_sinha, *sinha_curve() ), fn,
                          where = 'output' )

if __name__ == '__main__':
    main()
