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

# Writes results/B4C_sg166_BoronCarbide.ncmat: the cell of Kwei and Morosin
# (1996, Table 5, 298 K, input/kwei1996_table5.csv) with the positions of
# the PBEsol relaxation of mp-696746 in phonondb, and the VDOS curves and
# shapes of the displacements (uij) of phonondb (scripts/phonons.py). Also
# output/ with the Debye models of the file in NCrystal 4.4.6 instead, for
# comparisons only.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'B4C_sg166_BoronCarbide.ncmat'
a, c = 5.59849, 12.06642
labels = ( 'B_eq', 'B_pol', 'C_end', 'C_mid' )

header = """
Boron carbide (B4C, ideal B12C3 form, trigonal, SG-166 / R-3m)

Under usual conditions this phase exists from 0 to 2743K. Boron carbide
near the composition B4C mostly has B11C icosahedra and C-B-C chains,
partly disordered. This file uses the ordered model with B12 icosahedra and
C-C-C chains, which has the same composition.

Lattice parameters of:

   "Structures of the boron-rich boron carbides from neutron powder
   diffraction: implications for the nature of the inter-icosahedral
   chains"
   Kwei, G. H. and Morosin, B. [Journal of Physical Chemistry 100, 1996]
   DOI: https://dx.doi.org/10.1021/jp953235j

(a=5.59849Aa, c=12.06642Aa, B4C ground from single crystals, neutron
powder diffraction at 298K), with the atomic positions of the PBEsol
calculation of mp-696746 in phonondb [2], whose cell is 0.8% larger in
volume. X-ray cells of carbon-rich boron carbide powders near B4C agree
within 0.1%.

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-696746

The VDOS curves and the shapes of the anisotropic displacements (uij) were
calculated with Phonopy [1] for 293K, from the PBEsol phonon calculation of
mp-696746 in phonondb [2]. Only the shapes of the uij are used, the
magnitudes of the displacements follow from the VDOS curves. The curves
reproduce the measured entropy of B4C [3] within 3.5% from 100 to 1000K.

Natural boron contains 20% B-10, a strong absorber: at thermal energies
the absorption cross section of this material is more than 100 times
larger than its scattering cross section.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for B4C (mp-696746):
    https://mdr.nims.go.jp/datasets/39169759-a255-4e4e-b235-b609a52a6148
 [3]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table C-008,
      https://doi.org/10.18434/T42S31
"""

def uij( lbl, u ):
    # Site symmetry: 18h (x,-x,z): U11=U22, U23=-U13. 6c and 3b (on the
    # 3-fold axis): U11=U22=2*U12, U13=U23=0.
    r = lambda x: float( f'{x:.4g}' ) # noqa: E731
    u11 = r( ( u[0] + u[1] ) / 2 )
    if lbl.startswith( 'B' ):
        u13 = r( ( u[4] - u[5] ) / 2 )
        return [ u11, u11, r( u[2] ), r( u[3] ), u13, -u13 ]
    return [ u11, u11, r( u[2] ), u11 / 2, 0, 0 ]

def sites():
    # (element, position, uij) of the sites, from scripts/phonons.py, with
    # positions of the form (x,-x,z) and (0,0,z) as in the setting used.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    out = []
    for lbl in labels:
        x, _, z = ph[lbl]['position_phonopy']
        p = ( round( x, 5 ), round( -x % 1.0, 5 ), round( z, 5 ) )
        out.append( ( lbl[0], p, uij( lbl, ph[lbl]['uij'] ) ) )
    return out

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90,
                     gamma = 120, spacegroup = '166:h' )
    comp.set_atomsites( [ ( el, *p, u ) for el, p, u in sites() ] )
    return comp

def main():
    comp = composer( header )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'B', 'C' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the Debye models of the file '
                     'in NCrystal 4.4.6 instead (B 940K, C 770K).' )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_debyetemp( di.atomData.displayLabel(),
                                    di.debyeTemperature() )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
