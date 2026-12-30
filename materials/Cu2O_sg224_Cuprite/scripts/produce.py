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

# Writes results/Cu2O_sg224_Cuprite.ncmat: the structure of Kirfel and
# Eichhorn (1990, COD 9007497), the VDOS curves of the force constants of
# the Materials Project with their low energies scaled to the measured
# entropy at 298.15K, and the shape of the displacements (uij) of Cu from
# the same (scripts/phonons.py). Also output/ with the VDOS curves of the
# file in NCrystal 4.4.6, for comparisons only, and
# output/Cu2O_sg224_Cuprite_unscaled.ncmat with the unscaled curves, a
# candidate shown on the validation page.

import json

import NCrystal as NC
import numpy as np
from scipy.optimize import brentq

from ncdataprep import compare, matutils, phonons

fn = 'Cu2O_sg224_Cuprite.ncmat'
fn_unscaled = fn.replace( '.ncmat', '_unscaled.ncmat' )
a = 4.2685
fractions = { 'Cu' : 2 / 3, 'O' : 1 / 3 }
e1, e2 = 0.020, 0.040 # eV, see phonons.warp()

header = """
Cuprite (Cu2O, cubic, SG-224 / Pn-3m)

Under usual conditions this phase exists from 0 to 1517K.

Structure converted from:

   "Accurate structure analysis with synchrotron radiation. The electron
    density in Al2O3 and Cu2O"
   Kirfel, A. and Eichhorn, K. [Acta Crystallographica A46, 1990]
   DOI: https://dx.doi.org/10.1107/S0108767389012596
   Crystallography Open Database entry 9007497
   https://www.crystallography.net/cod/9007497.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9005769.html
   https://www.crystallography.net/cod/1000063.html
   https://www.crystallography.net/cod/1010941.html
   https://www.crystallography.net/cod/1010963.html
   https://www.materialsproject.org/materials/mp-361

The VDOS curves and the shape of the anisotropic displacements (uij) of Cu
were calculated with Phonopy [1] for 293K, from the force constants of the
Materials Project [2] (VASP and pheasy, with Born charges, at its relaxed
cell a=4.231Aa). The calculated low energy phonons (the acoustic and lowest
optical modes, mostly of Cu) are too soft, probably as the cell of the
calculation is 0.9% smaller than the measured one, and these modes of Cu2O
soften under pressure. Phonon energies below 20meV are therefore scaled up
by a factor {scale:.3f}, tapering linearly to no change at 40meV, so that the
curves reproduce the measured entropy at 298.15K [3]. From 100 to 500K
the entropy is then within {sd} of [3] (instead of up to {sd0} too high),
and the mean squared displacements at 293K are {m1c}Aa^2 (Cu) and
{m1o}Aa^2 (O), instead of {m0c}Aa^2 and {m0o}Aa^2. X-ray diffraction [4]
gives 0.0190Aa^2 and 0.0188Aa^2. The measured elastic constant C44
(10.9GPa, as quoted in [5]) is also 4 times that of the force constants
(2.7GPa), so the transverse acoustic modes of the calculation are too
soft.

The site of Cu (-3m) has U12=U13=U23<0: its displacements are smaller
along the O-Cu-O axis [111], as found in [4]. Only the shape of the uij
is used, the magnitude of the displacements follows from the VDOS curve.
The site of O (-43m) is isotropic.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Materials Project, phonons of mp-361,
      https://www.materialsproject.org/materials/mp-361
 [3]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table Cu-019,
      https://doi.org/10.18434/T42S31
 [4]: The structure reference above.
 [5]: Gupta, M. K., Mittal, R., Chaplot, S. L. and Rols, S., "Phonons,
      nature of bonding, and their relation to anomalous thermal expansion
      behavior of M2O (M = Au, Ag, Cu)", Journal of Applied Physics 115
      (2014) 093507, https://doi.org/10.1063/1.4867437
"""

# The VDOS paragraph of the variant with the unscaled curves (replacing
# that of the header):
vdos_unscaled = """
The VDOS curves and the shape of the anisotropic displacements (uij) of Cu
were calculated with Phonopy [1] for 293K, from the force constants of the
Materials Project [2] (VASP and pheasy, with Born charges, at its relaxed
cell a=4.231Aa). The mean squared displacements at 293K are {m0c}Aa^2 (Cu) and
{m0o}Aa^2 (O), while X-ray diffraction [4] gives 0.0190Aa^2 and 0.0188Aa^2.
From 100 to 500K the entropy is up to {sd0} higher than measured [3]. The
measured elastic constant C44 (10.9GPa, as quoted in [5]) is 4 times that
of the force constants (2.7GPa), so the transverse acoustic modes of the
calculation are too soft.
"""

def unscaled_header():
    start = header.index( 'The VDOS curves and the shape' )
    end = header.index( 'The site of Cu (-3m)' )
    return ( header[:start] + vdos_unscaled.lstrip( '\n' ) + '\n'
             + header[end:] )

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['mp']

def uij_cu():
    # Site 4b (-3m): U11=U22=U33, U12=U13=U23.
    u = phonopy_results()['sites']['Cu']['uij']
    u11 = float( f'{sum( u[:3] ) / 3:.4g}' )
    u12 = float( f'{sum( u[3:] ) / 3:.4g}' )
    return [ u11, u11, u11, u12, u12, u12 ]

def curves():
    # VDOS curves of the Materials Project as in the data file: element ->
    # (egrid, density).
    f = matutils.subdir( 'output' ) / 'vdos_mp.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1 )
             for el in fractions }

def warped( c, s ):
    return phonons.warped( c, lambda E: phonons.warp( E, s, e1, e2 ) )

def entropy( c, s, t ):
    # Entropy per mol of atoms of the curves c warped with s.
    out = 0.0
    for el, cur in c.items():
        ( e0, e1_ ), g = warped( cur, s )
        E = np.linspace( e0, e1_, len( g ) )
        lo = np.linspace( 0.0, E[0], 50, endpoint = False )
        Ef = np.concatenate( ( lo, E ) )
        gf = np.concatenate( ( g[0] * ( lo / E[0] )**2, g ) )
        out += fractions[el] * compare.entropy( Ef, gf / np.trapezoid( gf, Ef ),
                                                t )
    return out

def janaf_entropy( t ):
    T, _, S = compare.janaf( 'Cu-019' )
    return S[ np.argmin( np.abs( T - t ) ) ] / 3

def scale():
    # Factor of warp matching the NIST-JANAF entropy at 298.15K (3
    # decimals).
    c = curves()
    return round( brentq( lambda s: entropy( c, s, 298.15 )
                          - janaf_entropy( 298.15 ), 0.8, 1.6 ), 3 )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = '224:1' )
    comp.set_atomsites( [ ( 'Cu', .25, .25, .25, uij_cu() ),
                          ( 'O', 0, 0, 0 ) ] )
    return comp

def with_curves( comp, s ):
    for el, c in curves().items():
        comp.set_dyninfo_vdos( el, *warped( c, s ) )
    return comp

def msd( comp ):
    info = comp.load( 'temp=293K;comp=bragg' ).info
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def main():
    s = scale()
    m0 = msd( with_curves( composer( '' ), 1.0 ) )
    m1 = msd( with_curves( composer( '' ), s ) )
    c = curves()
    sdev, sdev0 = ( max( abs( entropy( c, x, t ) / janaf_entropy( t ) - 1 )
                         for t in ( 100, 200, 298.15, 400, 500 ) )
                    for x in ( s, 1.0 ) )
    comp = with_curves( composer( header.format(
        scale = s, sd = f'{sdev:.1%}', sd0 = f'{sdev0:.0%}',
        m0c = f'{m0["Cu"]:.4f}', m0o = f'{m0["O"]:.4f}',
        m1c = f'{m1["Cu"]:.4f}', m1o = f'{m1["O"]:.4f}' ) ), s )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the VDOS curves of the file in '
                     'NCrystal 4.4.6 (phonondb 2018 and OCLIMAX, Ramic).' )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn, where = 'output' )
    comp = with_curves( composer( unscaled_header().format(
        sd0 = f'{sdev0:.0%}', m0c = f'{m0["Cu"]:.4f}',
        m0o = f'{m0["O"]:.4f}' ) ), 1.0 )
    matutils.write_ncmat( comp, fn_unscaled, where = 'output' )

if __name__ == '__main__':
    main()
