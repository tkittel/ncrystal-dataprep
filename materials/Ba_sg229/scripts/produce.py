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

# Writes results/Ba_sg229.ncmat: the cell of Wyckoff (1963, COD 9008529) at
# 300K, and a Debye model fitted to the Debye-Waller factors of Peng et al.
# (1996) at 280K. Also output/ with the VDOS curve of the file in NCrystal
# 4.4.6 instead, for comparisons only.

import NCrystal as NC
import numpy as np
from scipy.optimize import brentq

from ncdataprep import matutils

fn = 'Ba_sg229.ncmat'
a = 5.025

# L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52 (1996)
# 456, Table 1, column Ba: Debye-Waller B factors (Aa^2) calculated from a
# phonon density of states of Ba compiled by Sears and Shelley (1991).
peng_T = [ 85, 90, 110, 120, 130, 140, 160, 170, 180, 190, 210, 220, 230,
           240, 260, 270, 280 ]
peng_B = [ 0.8961, 0.9488, 1.1591, 1.2641, 1.3691, 1.4739, 1.6833, 1.7878,
           1.8922, 1.9965, 2.2046, 2.3085, 2.4121, 2.5157, 2.7222, 2.8251,
           2.9279 ]

header = """
Barium (Ba, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 1000K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, body centered
    cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008529
   https://www.crystallography.net/cod/9008529.html

That entry has a=5.025Aa at 300K. Entry 9012729 (Hirst et al. 1956) has
a=5.013Aa at 25C, the value adopted in [3].

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012729.html

The Debye temperature of {theta:.1f}K is fitted to the Debye-Waller factor
of Ba at 280K tabulated in [1] (the values from 85 to 280K give 89.5 to
90.5K), calculated there from a phonon density of states of Ba compiled in
[2] from the phonons measured by J. Mizuki et al. (Phys. Rev. B 32 (1985)
666). The model of [2] gives a mean squared displacement at 293K within 1%
of that of this Debye model. The measured entropies [3] correspond to
Debye temperatures of 101K at 50 to 100K, 99K at 200K and 96K at 298K
(where the mean squared displacement would be 13% smaller than with
{theta:.1f}K).

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, "Debye-Waller
      factors and absorptive scattering factors of elemental crystals",
      Acta Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X
 [2]: V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
      crystals", Acta Cryst. A47 (1991) 441,
      https://doi.org/10.1107/S0108767391002970
 [3]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IIA elements", J. Phys. Chem. Ref. Data 22
      (1993) 1, https://doi.org/10.1063/1.555935
"""

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Ba', 0, 0, 0 ) ] )
    return comp

def debye_msd( theta, t ):
    c = composer( '' )
    c.set_dyninfo_debyetemp( 'Ba', theta )
    return c.load( f'temp={t}K;comp=bragg' ).info.atominfos[0].msd

def theta_from_msd( t, msd ):
    return brentq( lambda th: debye_msd( th, t ) - msd, 30.0, 300.0 )

def theta():
    # Fitted to B at 280K (msd = B / (8 pi^2)), rounded to 0.1K.
    msd = peng_B[-1] / ( 8 * np.pi**2 )
    return round( theta_from_msd( peng_T[-1], msd ), 1 )

def main():
    th = theta()
    comp = composer( header.format( theta = th ) )
    comp.set_dyninfo_debyetemp( 'Ba', th )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the VDOS curve of the file in '
                     'NCrystal 4.4.6 (Oli 1988, calculated).' )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    comp.set_dyninfo_vdos( 'Ba', di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
