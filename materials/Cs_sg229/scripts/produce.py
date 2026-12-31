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



# Writes results/Cs_sg229.ncmat: the X-ray cell at 78K of Barrett (1956, COD
# 9011011), and the VDOS of the own DFPT calculation (PBE, scripts/dft.py)
# at the cell where PBE gives zero pressure, a=6.160Aa, with its energies
# scaled to the entropy of Alcock et al. 1994 at 298.15K. Also the other
# candidates in output/, for comparisons: that VDOS unscaled
# (Cs_sg229_dfpt.ncmat), the same calculation at the measured cell at 5K
# (Cs_sg229_dfpt_5K.ncmat), and two machine-learned potentials
# (Cs_sg229_sevennet.ncmat, Cs_sg229_mace.ncmat, scripts/mlip.py).

import functools

import candidates
import NCrystal as NC
import numpy as np
from measured import alcock, alcock_entropy

from ncdataprep import bvk, compare, matutils

fn = 'Cs_sg229.ncmat'
a = 6.067

# Candidates: label, source and cell of the force constants, data file.
CANDS = { '298K' : ( 'DFPT (PBE), a=6.160Aa, scaled to the entropy at 298K',
                     'dfpt', 6.160, fn ),
          'dfpt' : ( 'DFPT (PBE), a=6.160Aa', 'dfpt', 6.160,
                     'Cs_sg229_dfpt.ncmat' ),
          'dfpt_5K' : ( 'DFPT (PBE) at the cell at 5K, a=6.045Aa', 'dfpt',
                        6.045, 'Cs_sg229_dfpt_5K.ncmat' ),
          'sevennet' : ( 'SevenNet-omat, a=6.160Aa', 'sevennet-omat',
                         6.160, 'Cs_sg229_sevennet.ncmat' ),
          'mace' : ( 'MACE-MPA-0, a=6.045Aa', 'mace-mpa-0', 6.045,
                     'Cs_sg229_mace.ncmat' ) }
PROPOSED = '298K'

def path( key ):
    f = CANDS[key][3]
    return matutils.subdir( 'results' if f == fn else 'output' ) / f

@functools.cache
def scale_298K():
    # Factor on the energies of the proposed VDOS which matches the entropy
    # of Alcock et al. at 298.15K (electronic part removed).
    x, g = bvk.curve( candidates.at_cell( 'dfpt', 6.160 ) )
    T, S = alcock_entropy()
    return float( np.exp( compare.softening(
        *compare.full_curve( ( x[0], x[-1] ), g ), T[-1:], S[-1:],
        alcock['gamma'] )[0] ) )

def mesh( key ):
    _, src, c, _ = CANDS[key]
    E, w = candidates.at_cell( src, c )
    return ( E * scale_298K() if key == '298K' else E ), w

header = """
Caesium (Cs, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 301.6K (melting point).

Structure converted from:

   "X-ray study of the alkali metals at low temperatures"
   Barrett, C. S. [Acta Crystallographica 9, 1956]
   DOI: https://dx.doi.org/10.1107/S0365110X56001790
   Crystallography Open Database entry 9011011
   https://www.crystallography.net/cod/9011011.html

The cell is that measured at 78K, a=6.067Aa (6.045Aa at 5K, entry 9011010
below). NCrystal does not model thermal expansion: at room temperature the
cell is about 1.6% larger (an estimate, no measured cell of solid Cs near
room temperature was found), so densities and cross sections per volume
are about 5% too high there, and Bragg edges about 1.6% too short in
wavelength.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011010.html
   https://www.materialsproject.org/materials/mp-1

{vdos}

The site is cubic (m-3m), so its displacements are isotropic (no uij).
"""

common = """
The VDOS curve was calculated for NCrystal by density functional
perturbation theory (Quantum ESPRESSO, PBE, SG15 pseudopotential, 4x4x4
q-points) at a=6.160Aa, the cell where PBE gives zero pressure. PBE
overestimates the cell of Cs (6.045Aa at 5K): calculated there, the
phonons are 4% too stiff at 20K.
"""

vdos = {
    '298K' : common + """
Cs melts at 301.6K and its phonons soften strongly on heating: at 298K
the measured entropy implies energies 10% below those calculated, and
their mean squared displacement at 293K, 0.186Aa^2, is 16% below 0.221Aa^2
obtained from the phonons measured by neutron scattering (Nuecker and
Buchenau 1985, via Peng et al. 1996). The energies of this curve are
therefore scaled by {scale:.3f}, to match the entropy at 298.15K (an
empirical correction). This gives 0.226Aa^2 at 293K and 0.061Aa^2 at
78K, 2% above and 1% below the values from the measured phonons. Below
200K the entropy implies energies 5 to 10% above those of this curve, and
its heat capacity is 16% too high at 10K: there the unscaled curve, shown
on the validation page of this file, fits the entropy within 1.2% and the
heat capacity within 4%.

References:

   "Thermodynamic properties of the group IA elements"
   Alcock, C. B. et al. [J. Phys. Chem. Ref. Data 23, 1994]
   DOI: https://dx.doi.org/10.1063/1.555945

   "Debye-Waller factors and absorptive scattering factors of elemental
   crystals"
   Peng, L.-M. et al. [Acta Crystallographica A52, 1996]
   DOI: https://dx.doi.org/10.1107/S010876739600089X""",
    'dfpt' : common + """
Unscaled, so too stiff near room temperature (10% in energy at 298K by
the measured entropy, see Cs_sg229.ncmat).""",
    'dfpt_5K' : """
The VDOS curve was calculated by density functional perturbation theory
(Quantum ESPRESSO, PBE, SG15 pseudopotential, 4x4x4 q-points) at the cell
at 5K, a=6.045Aa.""",
    'sevennet' : """
The VDOS curve is from harmonic phonons of the machine-learned potential
SevenNet-omat (7net-mf-ompa, omat24 modality) at a=6.160Aa.""",
    'mace' : """
The VDOS curve is from harmonic phonons of the machine-learned potential
MACE-MPA-0 at the cell at 5K, a=6.045Aa (unstable at larger cells).""" }

def composer( key ):
    comp = NC.NCMATComposer()
    v = vdos[key].strip( '\n' )
    if key == '298K':
        v = v.format( scale = scale_298K() )
    h = header.format( vdos = v )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Cs', 0, 0, 0 ) ] )
    return comp

def main():
    for key, ( lbl, _, _, f ) in CANDS.items():
        comp = composer( key )
        Ew = mesh( key )
        comp.set_dyninfo_vdos( 'Cs', *bvk.curve( Ew ) )
        matutils.write_ncmat( comp, f, where = 'results' if f == fn
                              else 'output' )
        s = candidates.stats( Ew )
        print( f'{lbl}: msd at 293.15K {s["msd"]:.4f} Aa^2, mean energy'
               f' {s["mean"]:.3f} meV, largest {s["emax"]:.3f} meV' )

if __name__ == '__main__':
    main()
