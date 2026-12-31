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

# Writes results/Sn_sg141.ncmat: the file of NCrystal 4.4.6 with the cell
# of Straumanis (1949, 25C, COD 9012005) in Aa instead of kX units and the
# header brought up to date, its VDOS curve (Brovman and Kagan 1966,
# digitised) and data lines kept. Also output/: the proposed file
# (Sn_sg141.ncmat), with the VDOS curve and the shapes of the displacements
# (uij) from the force constants of the Materials Project
# (scripts/phonons.py), and the file of results/ for the validation plots
# (Sn_sg141_brovman.ncmat).

import json
import textwrap

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Sn_sg141.ncmat'
a, c = 5.83146, 3.18129

structure = """
Tin (beta-Sn, white tin, tetragonal, SG-141 / I4_1/amd)

Under usual conditions this phase exists from 286 to 505K. Below 286K
alpha-Sn (grey tin) is stable, but the transformation is very slow, so
beta-Sn is also commonly found at lower temperatures.

Structure converted from:

   "The precision determination of lattice constants by the powder and
    rotating crystal methods and applications"
   Straumanis, M. E. [Journal of Applied Physics 20, 1949]
   DOI: https://dx.doi.org/10.1063/1.1698520
   Crystallography Open Database entry 9012005
   https://www.crystallography.net/cod/9012005.html

That entry has a=5.83146Aa and c=3.18129Aa at 25C (the values of the
paper, converted from kX units). COD 9008570 (Wyckoff 1963) has the same
values in kX units as if in Aa (a=5.8197, c=3.17488).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1534488.html
   https://www.crystallography.net/cod/7040217.html
   https://www.crystallography.net/cod/7222460.html
   https://www.materialsproject.org/materials/mp-84

{dynamics}
"""

ref_cox = """\
J. D. Cox, D. D. Wagman and V. A. Medvedev, "CODATA Key Values for
      Thermodynamics", Hemisphere, New York (1989)"""

ref_corruccini = """\
R. J. Corruccini and J. J. Gniewek, "Specific heats and enthalpies of
      technical solids at low temperatures", NBS Monograph 21 (1960),
      https://doi.org/10.6028/NBS.MONO.21"""

dyn_mp = f"""
The VDOS curve and the shapes of the anisotropic displacements (uij) were
calculated with Phonopy [1] for 293K, from the force constants of the
Materials Project [2] (DFT, VASP and pheasy, at its relaxed cell a=5.837Aa,
c=3.155Aa). Only the shapes of the uij are used, the magnitudes of the
displacements follow from the VDOS curve. The uij have U33/U11=1.13, in line
with the anisotropy of the Mossbauer effect in single crystals [3].

The harmonic heat capacity is within {{cvmax}}% of the measured one [4] from
15 to 80K, but {{cv6}}% above it at 6K: the sound velocities of the force
constants give a Debye temperature of {{th0}}K at 0K, against {{th0cal}}K
from the measured heat capacity. The measured entropy at 298.15K [5]
implies phonon energies {{soft}}% lower than those of the curve, as the
phonons of tin soften on heating, and a mean squared displacement about
{{msdx}}% larger than the {{msd}}Aa^2 of the curve at 293K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Materials Project, phonons of mp-84,
      https://www.materialsproject.org/materials/mp-84
 [3]: A. A. Opalenko and A. A. Kornilova, "Anisotropy of the Mossbauer
      Effect in beta-Sn under Pressure and the Lattice Dynamics", Phys.
      Status Solidi B 150 (1988) 25,
      https://doi.org/10.1002/pssb.2221500104
 [4]: {ref_corruccini}
 [5]: {ref_cox}
"""

dyn_old = f"""
The VDOS curve at 300K was extracted by T. Kittelmann using the engauge
digitizer software from Fig. 4 (solid curve) of:

   "Direct determination of the phonon density of states in beta-Sn"
   A. Barla, R. Rueffer, A. I. Chumakov, J. Metge, J. Plessel and
   M. M. Abd-Elmeguid, Phys. Rev. B 61 (2000) R14881
   https://doi.org/10.1103/PhysRevB.61.R14881

It is not the density of states measured there, but the calculation shown
with it, of E. G. Brovman and Yu. Kagan, Sov. Phys. Solid State 8 (1966)
1120. The curve is too soft: the measured entropy at 298.15K [1] implies
phonon energies {{soft}}% higher than those of the curve, and its harmonic
heat capacity is {{cv10}}% above the measured one [2] at 10K and {{cv30}}% at
30K. So its mean squared displacement at 293K, {{msd}}Aa^2, is too large: the
force constants of the Materials Project (mp-84) give {{msdmp}}Aa^2.

The site is anisotropic, but no uij are given.

References:
 [1]: {ref_cox}
 [2]: {ref_corruccini}
"""

# Numbers quoted in the headers (printed by scripts/plots.py): heat
# capacity against Corruccini and Gniewek (%), Debye temperatures at 0K (K),
# phonon energies from the entropy at 298.15K (%), msd at 293K (Aa^2) and
# its change when scaled to the entropy (%).
quoted = { 'mp' : { 'cvmax' : '2', 'cv6' : '49', 'th0' : '135',
                    'th0cal' : '195', 'soft' : '3.5', 'msdx' : '7',
                    'msd' : '0.0199' },
           'old' : { 'soft' : '7.8', 'cv10' : '65', 'cv30' : '14',
                     'msd' : '0.0260', 'msdmp' : '0.0199' } }

def fill( text ):
    # Paragraphs refilled to 74 columns (not at hyphens), except indented
    # ones (references) and those starting with "References".
    return '\n\n'.join(
        p if p.startswith( ( ' ', 'References' ) )
        else textwrap.fill( p, 74, break_on_hyphens = False,
                            break_long_words = False )
        for p in text.strip( '\n' ).split( '\n\n' ) )

def header( dyn, **kw ):
    return structure.format( dynamics = fill( dyn.format( **kw ) ) )

def uij():
    # Site 4a (-4m2): U11=U22, U33, no off-diagonal parts.
    u = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                    .read_text() )['sites']['Sn']['uij']
    u11 = float( f'{( u[0] + u[1] ) / 2:.4g}' )
    return [ u11, u11, float( f'{u[2]:.4g}' ), 0, 0, 0 ]

def main():
    # The file of NCrystal 4.4.6 with the cell in Aa and a new header, its
    # data lines otherwise kept.
    old = matutils.with_header( matutils.subdir( 'input' ) / fn,
                                header( dyn_old, **quoted['old'] ) )
    kx = '  lengths 5.8197 !! 3.17488\n'
    assert old.count( kx ) == 1
    old = old.replace( kx, f'  lengths {a} !! {c}\n' )
    matutils.write_ncmat_text( old, fn )
    matutils.write_ncmat_text( old, fn.replace( '.ncmat', '_brovman.ncmat' ),
                               where = 'output' )
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *header( dyn_mp, **quoted['mp'] ).strip( '\n' )
                         .split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = '141:1' )
    comp.set_atomsites( [ ( 'Sn', 0, 0, 0, uij() ) ] )
    comp.set_dyninfo_vdos( 'Sn', *phonons.ncmat_vdos(
        matutils.subdir( 'output' ) / 'vdos_mp.txt', 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
