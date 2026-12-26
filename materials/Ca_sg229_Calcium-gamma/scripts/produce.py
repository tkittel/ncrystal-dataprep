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



# Writes results/Ca_sg229_Calcium-gamma.ncmat: the cell of Bernstein and
# Smith (1959, COD 9011034) at 740K, and the Debye temperature of the file
# in NCrystal 4.4.6 (from Peng et al. 1996). Also a candidate in output/
# (not proposed, shown on the validation page): a VDOS curve from the force
# constants of Heiroth et al. (1986) at 726K instead.

import functools

import bvk
import NCrystal as NC
import numpy as np

from ncdataprep import matutils

fn = 'Ca_sg229_Calcium-gamma.ncmat'
fn_heiroth = 'Ca_sg229_Calcium-gamma_heiroth.ncmat'
a = 4.480
mass = 40.078

# M. Heiroth, U. Buchenau, H. R. Schober and J. Evers, Phys. Rev. B 34 (1986)
# 6681, Table II: axially symmetric force constants (N/m) of three-neighbour
# fits to the phonons of bcc Ca measured at 726 and 750K, in the order 1xx
# 1xy 2xx 2yy 3xx 3zz 3xy (neighbours (111), (200), (220) in units a/2. The
# table has "2xy", which can only be 2yy for a (200) bond).
heiroth = { 726 : [ 4.014, 3.503, 1.443, -1.182, 0.042, -0.108, 0.150 ],
            750 : [ 3.936, 3.582, 1.441, -0.926, 0.062, -0.104, 0.166 ] }

def shells( t ):
    c = heiroth[t]
    return [ bvk.shell( ( 1, 1, 1 ), xx = c[0], xy = c[1] ),
             bvk.shell( ( 2, 0, 0 ), xx = c[2], yy = c[3] ),
             bvk.shell( ( 2, 2, 0 ), xx = c[4], zz = c[5], xy = c[6] ) ]

@functools.cache
def model( t ):
    # Mesh energies and weights of the model at t (K).
    return bvk.mesh_energies( shells( t ), mass, 'bcc', 64, 8, 4 )

def zone_boundary( t ):
    # Energies (THz) at H, N and P.
    q = np.array( [ [ 1, 0, 0 ], [ 0.5, 0.5, 0 ], [ 0.5, 0.5, 0.5 ] ] )
    return bvk.energies( shells( t ), mass, q ) / 4.135667696

header = """
Calcium (beta-Ca, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 716 to 1115K. Use it at
these temperatures (e.g. temp=800K), not at the default of 293.15K. It is
called gamma-Ca in older literature.

Structure converted from:

   "Coefficients of thermal expansion for face-centered cubic and
    body-centered cubic calcium"
   Bernstein, B. T. and Smith, J. F. [Acta Crystallographica 12, 1959]
   DOI: https://dx.doi.org/10.1107/S0365110X59001268
   Crystallography Open Database entry 9011034
   https://www.crystallography.net/cod/9011034.html

That entry has a=4.480(5)Aa at 467C (740K). NCrystal does not model
thermal expansion: with the coefficient measured in that paper,
3.36(16)e-5/K from 740 to 876K, a is 1.3% larger at 1115K. Entry 9012732
below has a=4.488Aa at 888K, 0.3% below that expansion.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012732.html
   https://www.materialsproject.org/materials/mp-21

{dyn}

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
 [4]: M. Heiroth, U. Buchenau, H. R. Schober and J. Evers, "Lattice
      dynamics of fcc and bcc calcium", Phys. Rev. B 34 (1986) 6681,
      https://doi.org/10.1103/PhysRevB.34.6681
"""

dyn_old = """
The Debye temperature of 180.7K is derived from the Debye-Waller factor
of bcc Ca at 293K tabulated in [1] (Table 14), calculated there from the
phonon density of states of bcc Ca compiled in [2], from the phonons
measured at 726K in [4]. The entropies of beta-Ca evaluated in [3]
correspond to Debye temperatures of 183K at 716K, 180K at 800K and 168K
at 1115K (where the mean squared displacement is then about 16% larger
than with 180.7K).
"""

dyn_new = """
The VDOS curve was calculated for NCrystal from the force constants fitted
in [4] to the phonons measured at 726K (Table II there). Its mean squared
displacement is within 1% of that of a Debye model with 180.7K, derived
in [1] (Table 14) from a VDOS compiled in [2] from the same measurement.
The force constants fitted at 750K [4] give 4% less. The entropies of
beta-Ca evaluated in [3] imply phonon energies 8% lower than those of
this curve at 716K and 16% lower at 1115K. Near 716K the force constants
of fcc Ca fitted at 705K in [4] fall short by 6% too, so most of this is
not specific to this curve.
"""

def composer( dyn ):
    comp = NC.NCMATComposer()
    h = header.format( dyn = dyn.strip( '\n' ) )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Ca', 0, 0, 0 ) ] )
    return comp

def main():
    comp = composer( dyn_old )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    comp.set_dyninfo_debyetemp( 'Ca', old.dyninfos[0].debyeTemperature() )
    matutils.write_ncmat( comp, fn )
    for t in heiroth:
        print( f'{t}K: H, N, P at', ' '.join(
            f'{v:.3f}' for v in zone_boundary( t ).ravel() ), 'THz, msd at '
            f'740K {bvk.msd( model( t ), mass, 740 ):.5f} Aa^2' )
    comp = composer( dyn_new )
    comp.set_dyninfo_vdos( 'Ca', *bvk.curve( model( 726 ) ) )
    matutils.write_ncmat( comp, fn_heiroth, where = 'output' )

if __name__ == '__main__':
    main()
