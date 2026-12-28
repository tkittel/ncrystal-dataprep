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

# Writes LiFePO4_sg62_LithiumIronPhosphate.ncmat (to output/, as proposed):
# structure and uij shapes of Janssen et al. 2013 (COD 4001849, neutron
# single crystal at 293K), VDOS curves of the harmonic phonons of the
# machine-learned potential MACE-OMAT-0 (scripts/mlip.py, phonons.py). Also
# output/ files with the curves of the other potentials, for comparisons.

from measured import cif_uij

from ncdataprep import matutils, paths, review

if not matutils.material_dir().is_relative_to( paths.repo ):
    paths.repo = matutils.material_dir().parent  # outside the repository

fn = 'LiFePO4_sg62_LithiumIronPhosphate.ncmat'
proposed = 'mace-omat-0_2x3x3'
others = ( 'sevennet-omat', 'mattersim-5m', 'mace-mpa-0' )

cell = { 'a' : 10.3165, 'b' : 6.0095, 'c' : 4.6988, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
sites = { 'Li' : ( 0, 0, 0 ), 'Fe' : ( 0.28218, 0.25, 0.97465 ),
          'P' : ( 0.09478, 0.25, 0.41869 ), 'O1' : ( 0.09706, 0.25, 0.74240 ),
          'O2' : ( 0.45717, 0.25, 0.20580 ),
          'O3' : ( 0.16557, 0.04653, 0.28462 ) }
spacegroup = '62:abc'
elements = ( 'Li', 'Fe', 'P', 'O' )

header = """
Lithium iron phosphate (LiFePO4, triphylite, orthorhombic, SG-62 / Pnma)

Olivine structure of the battery cathode material. Antiferromagnetic below
TN = 50K, with no structural transition between 300K and TN (Toft-Petersen
et al. 2015).

Structure converted from:

   "Reciprocal Salt Flux Growth of LiFePO4 Single Crystals with Controlled
    Defect Concentrations"
   Janssen, Y., Santhanagopalan, D., Qian, D., Chi, M., Wang, X.,
   Hoffmann, C., Meng, Y. S. and Khalifah, P. G. [Chemistry of
   Materials 25, 2013]
   DOI: https://dx.doi.org/10.1021/cm4027682
   Crystallography Open Database entry 4001849
   https://www.crystallography.net/cod/4001849.html

Single crystal neutron diffraction at 293K. The table of scattering lengths
of that CIF file swaps those of O and Fe, which NCrystal does not read.

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The VDOS curves are harmonic phonons calculated with Phonopy[1] from the
universal machine-learned interatomic potential MACE-OMAT-0[2], trained on the
PBE and PBE+U calculations of OMat24[3]: positions relaxed in the cell of
Janssen et al., force constants from displacements in a 2x3x3 supercell (504
atoms), partial DOS per element on a 29x51x65 mesh. No antiferromagnetic order
can be set in the potential. The calculated zone-centre modes are 3.7% below
the 31 TO modes measured by infrared ellipsometry at 300K[4] on average (4.0%
mean absolute difference). The mean squared displacements at 293K are 2 to 3%
above the mean of the two neutron refinements (Janssen et al. and [5]), which
differ by 1% (Li) to 16% (P). From 100 to 300K the heat capacity is 1.4% below
the measured one[6] on average, as expected at constant volume.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Batatia, I. et al., "A foundation model for atomistic materials
      chemistry", arXiv:2401.00096, model mace-omat-0-medium,
      https://github.com/ACEsuit/mace-mp
 [3]: Barroso-Luque, L. et al., "Open Materials 2024 (OMat24) Inorganic
      Materials Dataset and Models", arXiv:2410.12771
 [4]: Stanislavchuk, T. N. et al., "Infrared-active optical phonons in
      LiFePO4 single crystals", J. Appl. Phys. 122, 045107 (2017),
      https://doi.org/10.1063/1.4995282
 [5]: Toft-Petersen, R. et al., "Anomalous magnetic structure and spin
      dynamics in magnetoelectric LiFePO4", Phys. Rev. B 92, 024404 (2015),
      https://doi.org/10.1103/PhysRevB.92.024404
 [6]: Loos, S. et al., "Heat capacity (Cp) and entropy of olivine-type
      LiFePO4 in the temperature range (2 to 773) K", J. Chem. Thermodyn.
      85, 77-85 (2015), https://doi.org/10.1016/j.jct.2015.01.007

The anisotropic displacements (uij) are those of the CIF file at 293K. Only
their shapes are used, the magnitudes follow from the VDOS curves.

Limits: NCrystal treats only nuclear scattering. The paramagnetic
scattering of Fe2+ (about 3 barn per formula unit at 25meV, 9 barn at 5meV)
is missing, 2 to 5% of the total cross section from 1 to 100meV. Below TN,
magnetic Bragg peaks (e.g. 001, 012) and magnons are missing as well. The
phonons are harmonic, while LiFePO4 is strongly anharmonic above room
temperature (the measured heat capacity[6] is 12% above the harmonic one at
700K). Li has its natural isotopic composition: 6Li dominates the absorption.
"""

compatible = ( 'https://www.crystallography.net/cod/4001847.html',
               'https://www.crystallography.net/cod/4001845.html',
               'https://www.crystallography.net/cod/2100916.html',
               'https://www.materialsproject.org/materials/mp-19017' )

def site_list():
    u = cif_uij( 'cod_4001849.cif' )
    return [ ( lbl.rstrip( '123' ), *p, u[lbl] ) for lbl, p in sites.items() ]

def curves( model ):
    return review.ncmat_curves( matutils.subdir( 'output' ) / f'mlip_{model}'
                                / 'vdos.txt', elements )

def main():
    text = header.replace( 'COMPATIBLE', '\n'.join( f'   {u}'
                                                    for u in compatible ) )
    comp = review.with_curves( review.composer( text, cell, spacegroup,
                                                site_list() ),
                               curves( proposed ) )
    matutils.write_ncmat( comp, fn )
    for m in others:
        if ( matutils.subdir( 'output' ) / f'mlip_{m}' / 'vdos.txt' ).exists():
            c = review.with_curves( review.composer(
                f'As {fn}, with the VDOS curves of the potential {m}.', cell,
                spacegroup, site_list() ), curves( m ) )
            matutils.write_ncmat( c, fn.replace( '.ncmat', f'_{m}.ncmat' ),
                                  where = 'output' )

if __name__ == '__main__':
    main()
