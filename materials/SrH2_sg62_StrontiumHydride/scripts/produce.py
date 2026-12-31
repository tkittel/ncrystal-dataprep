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



# Writes SrH2_sg62_StrontiumHydride.ncmat: the file of NCrystal 4.4.6 as it
# is (structure of Sichla and Jacobs 1996, COD 4030810, VDOS curves from the
# phonondb of 2018 processed with OCLIMAX), as the review found no error of
# its data that a quick fix would correct. In output/:
# - SrH2_sg62_StrontiumHydride.ncmat, proposed: the neutron structure of
#   SrD2 of Verbraeken et al. 2009 (COD 7200688, D->H, D sites taken as
#   full), the VDOS curves and the shapes of the displacements (uij) from
#   the force constants of mp-23714 in the Materials Project
#   (scripts/phonons.py), and the header updated,
# - SrH2_sg62_StrontiumHydride_phonondb.ncmat, the same structure with the
#   VDOS curves and uij of phonondb mp-23714, an alternative shown on the
#   validation page,
# - SrH2_sg62_StrontiumHydride_header.ncmat, the file of NCrystal 4.4.6 with
#   only its header corrected (title, phase range, references, the address
#   of phonondb, the authors of OCLIMAX), in case the proposed file is not
#   taken.

import NCrystal as NC

from ncdataprep import matutils, review

fn = 'SrH2_sg62_StrontiumHydride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_header = fn.replace( '.ncmat', '_header.ncmat' )
cell = { 'a' : 6.3673, 'b' : 3.86291, 'c' : 7.30892, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
hall = 292 # Pnma
# Sites of COD 7200688 (labels of phonons.py: H1 is D1 there, with four Sr
# neighbours, H2 is D2, with five).
positions = ( ( 'Sr', 'Sr', ( 0.2399, 0.25, 0.11074 ) ),
              ( 'H1', 'H', ( 0.3542, 0.25, 0.4265 ) ),
              ( 'H2', 'H', ( 0.9742, 0.25, 0.678 ) ) )

head = """
Strontium hydride (SrH2, orthorhombic, SG-62 / Pnma)

Under usual conditions this phase exists from 0 to 1128K, where it
transforms into another phase (Peterson and Colburn, J. Phys. Chem. 70, 468
(1966)).

Structure converted from:

   "Structural and electrical properties of calcium and strontium hydrides"
   Verbraeken, M.C., Suard, E., Irvine, J.T.S. [J. Mater. Chem. 19, 2766
   (2009)]
   DOI: https://dx.doi.org/10.1039/b820173k
   Crystallography Open Database entry 7200688
   https://www.crystallography.net/cod/7200688.html [with D->H]

The structure is that of SrD2 from neutron powder diffraction at 298K. The
D sites, refined there with occupancies of 0.965 and 0.937, are taken as
fully occupied. Single crystal X-ray diffraction of SrD2 (Sichla and Jacobs,
Eur. J. Solid State Inorg. Chem. 33, 453 (1996)) gives the same cell within
0.3% and Sr position, but H positions known only to about 0.06Aa, which lie
0.11 and 0.17Aa from these. At 2K the cell of SrH2 is 0.97% larger in
volume than that of SrD2, with H positions within 0.016Aa of these (neutron
powder diffraction, Ting et al., Phys. Chem. Chem. Phys. 12, 2083 (2010)),
so the density here is likely about 1% too high for SrH2.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/4030810.html [with D->H]
   https://www.materialsproject.org/materials/mp-23714
"""

vdos_mp = """
The VDOS curves were calculated with Phonopy[1] from the force constants
and Born charges of the Materials Project for mp-23714 [2] (VASP and
pheasy, at its relaxed cell, a={a:.4f}, b={b:.4f}, c={c:.4f}Aa). They
reproduce the energies of the five main peaks of the spectrum of hydrogen
measured by inelastic neutron scattering at 16K [3] within 2.0meV. The
mean squared displacement of Sr at 293K is 0.0098Aa^2, while single
crystal X-ray diffraction of SrD2 gives 0.0089Aa^2 (Sichla and Jacobs).

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K from the same force constants. Only the shapes are used,
the magnitudes of the displacements follow from the VDOS curves.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Materials Project, phonons of mp-23714 (VASP and pheasy),
      https://www.materialsproject.org/materials/mp-23714
 [3]: Colognesi, D., Barrera, G., Ramirez-Cuesta, A.J., Zoppi, M.,
      "Hydrogen self-dynamics in orthorhombic alkaline earth hydrides
      through incoherent inelastic neutron scattering",
      J. Alloys Compd. 427, 18-24 (2007),
      https://doi.org/10.1016/j.jallcom.2006.03.031
"""

vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-23714 (with Born charges) in the phonondb of A. Togo [2],
made at its relaxed cell (a={a:.4f}, b={b:.4f}, c={c:.4f}Aa, its volume
6.2% below that of the neutron refinement). The peaks of the spectrum of
hydrogen lie 1 to 4meV higher than those measured by inelastic neutron
scattering at 16K [3].

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K from the same phonon calculation. Only the shapes are
used, the magnitudes of the displacements follow from the VDOS curves.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Phonon database of A. Togo (phonondb), files for SrH2 (mp-23714):
    https://mdr.nims.go.jp/datasets/97808b94-52f3-47fa-9209-8ce6cffe4377
 [3]: Colognesi, D., Barrera, G., Ramirez-Cuesta, A.J., Zoppi, M.,
      "Hydrogen self-dynamics in orthorhombic alkaline earth hydrides
      through incoherent inelastic neutron scattering",
      J. Alloys Compd. 427, 18-24 (2007),
      https://doi.org/10.1016/j.jallcom.2006.03.031
"""

# Header of the file of NCrystal 4.4.6 corrected (data lines unchanged).
header_446 = """
Strontium hydride (SrH2, orthorhombic, SG-62 / Pnma)

Under usual conditions this phase exists from 0 to 1128K, where it
transforms into another phase (Peterson and Colburn, J. Phys. Chem. 70, 468
(1966)).

Structure converted from:

   "Single crystal X-ray structure determinations on calcium and strontium
    deuteride, CaD2 and SrD2"
   Sichla, T. and Jacobs, H. [Eur. J. Solid State Inorg. Chem. 33, 453
   (1996)]
   Crystallography Open Database entry 4030810
   https://www.crystallography.net/cod/4030810.html [with D->H]

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/7200688.html [with D->H]
   https://www.materialsproject.org/materials/mp-23714

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Phonon database of A. Togo (phonondb), files for SrH2 (mp-23714):
    https://mdr.nims.go.jp/datasets/97808b94-52f3-47fa-9209-8ce6cffe4377
 [3]: Cheng, Y. Q., Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX",
      J. Chem. Theory Comput. 16, 5212-5217 (2020)
"""

def header( key ):
    a, b, c = review.phonopy_results( key )['cell_lengths']
    v = vdos_mp if key == 'mp' else vdos_phonondb
    return head + v.format( a = a, b = b, c = c )

def sites( key ):
    # (element, x, y, z, uij) with the uij of key, symmetrised.
    ph = review.phonopy_results( key )['sites']
    return [ ( el, *p, review.symmetrised_uij( ph[lbl]['uij'], p, cell,
                                               hall ) )
             for lbl, el, p in positions ]

def main():
    inp = matutils.subdir( 'input' )
    out = matutils.subdir( 'output' )
    matutils.write_ncmat_text( ( inp / fn ).read_text(), fn )
    matutils.write_ncmat_text( matutils.with_header( inp / fn, header_446 ),
                               fn_header, where = 'output' )
    for key, f in ( ( 'mp', fn ), ( 'phonondb', fn_phonondb ) ):
        curves = review.ncmat_curves( out / f'vdos_{key}.txt', ( 'Sr', 'H' ) )
        c = review.with_curves( review.composer( header( key ), cell, '62:abc',
                                                 sites( key ) ), curves )
        matutils.write_ncmat( c, f, where = 'output' )
    review.check_uij( out / fn, [ ( el, *p ) for el, *p in sites( 'mp' ) ],
                      hall, lambda _el, u: [ u[0], u[1], u[2], u[3], -u[4],
                                             u[5] ],
                      'with U13 of opposite sign' )
    for lbl, g in ( ( 'NCrystal 4.4.6', inp / fn ), ( 'proposed', out / fn ),
                    ( 'phonondb', out / fn_phonondb ) ):
        info = NC.createInfo( f'{g};temp=293.15K' )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K',
               ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                          for a in info.atominfos ) )

if __name__ == '__main__':
    main()
