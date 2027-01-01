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


# Writes MgH2_sg136_MagnesiumHydride.ncmat: the file of NCrystal 4.4.6 as it
# is (structure of Ellinger et al. 1955, COD 4124639, VDOS curves of Campi
# and Bernasconi), as the review found no error of its data that a quick fix
# would correct. In output/:
# - MgH2_sg136_MagnesiumHydride.ncmat, the same structure and VDOS curves
#   with the shapes of the displacements (uij) of phonondb
#   (scripts/phonons.py) and the header updated, proposed,
# - MgH2_sg136_MagnesiumHydride_nouij.ncmat, the data lines of NCrystal
#   4.4.6 with the header updated alone, if the uij are not taken,
# - MgH2_sg136_MagnesiumHydride_phonondb.ncmat, with the VDOS curves of
#   phonondb as well, an alternative shown on the validation page,
# - MgH2_sg136_MagnesiumHydride_x0304.ncmat, the proposed file with H at
#   x=0.304 (Bortz et al. 1999, MgD2), for comparisons only.

import NCrystal as NC

from ncdataprep import matutils, review

fn = 'MgH2_sg136_MagnesiumHydride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_x0304 = fn.replace( '.ncmat', '_x0304.ncmat' )
fn_nouij = fn.replace( '.ncmat', '_nouij.ncmat' )
cell = { 'a' : 4.5168, 'b' : 4.5168, 'c' : 3.0205, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
hall = 419 # P4_2/mnm
x_h = 0.306

head = """
Magnesium hydride (MgH2, tetragonal, SG-136 / P4_2/mnm)

Under usual conditions this phase exists from 0 to 560K, where it
decomposes into Mg and H2 (at 1 bar of hydrogen).

Structure converted from:

   "The Preparation and Some Properties of Magnesium Hydride"
   Ellinger, F.H., et al. [J. Am. Chem. Soc. 77, 2647 (1955)]
   DOI: https://dx.doi.org/10.1021/ja01614a094
   Crystallography Open Database entry 4124639
   https://www.crystallography.net/cod/4124639.html

The cell is from X-ray powder diffraction, which can not locate H: the H
position x=0.306 was chosen there to give six equal Mg-H distances. Neutron
diffraction on MgD2 gives x=0.306 (Zachariasen et al. 1963), 0.3056(5) at
room temperature (Kohlmann et al. 2008, Z. Kristallogr. 223, 706) and
0.3040(2) at 260K (Bortz et al. 1999, J. Alloys Compd. 287, L4).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/2310994.html [with D->H]
   https://www.materialsproject.org/materials/mp-23710

Phonon spectrum calculations were performed, by Davide Campi and
Marco Bernasconi from University of Milano-Bicocca, within Density
Functional Perturbation Theory (DFPT) by using the
Perdew-Burke-Ernzerhof (PBE) approximation to the exchange and
correlation energy functional. Ultrasoft pseudopotentials and a
plane wave expansion of Kohn-Sham orbitals up to a kinetic cutoff of
60 Ry was employed, as implemented in the Quantum-ESPRESSO package.

In the electronic structure calculations, the Brillouin zone (BZ)
integration was performed over a uniform Gamma-centered 10x10x14
k-point mesh.

References:

 [1]: "Phonons and related crystal properties from
      density-functional perturbation theory"
      Baroni, S., De Gironcoli, S., Dal Corso, A., Giannozzi, P.
      Reviews of Modern Physics 73, 515-562.
      doi: 10.1103/RevModPhys.73.515, arXiv:cond-mat/0012092
 [2]: "QUANTUM ESPRESSO: a modular and open-source software
      project for quantum simulations of materials"
      Giannozzi, P., Baroni, S., et al.,
      2009. J. Phys.: Condens. Matter 21, 395502.

The VDOS curves agree with those of the PBEsol phonon calculation of
mp-23710 in the phonondb of A. Togo: mean squared displacements at 293K
within 3%. Their harmonic heat capacity is 1.0 to 1.2% above Cp of
NIST-JANAF from 100 to 200K (0.6% at 298K), which a harmonic heat capacity
should not be, and their entropy at 298.15K is 2.9% above that of
NIST-JANAF and 4.4% above that of Bogdanovic et al. (J. Alloys Compd. 282,
84 (1999)): the phonon energies are 2 to 3% too low.
"""

no_uij = """
The displacements are isotropic, although both sites are strongly
anisotropic in phonon calculations (phonondb, Materials Project). Below
0.1 eV the total cross sections measured at 20 and 293K by Granada et al.
(J. Neutron Res. 23, 167 (2021)) are reproduced with an rms deviation of
2.7% and 2.1% (2.0% and 1.8% with the uij of phonondb).
"""

with_uij = """
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K from the PBEsol phonon calculation of mp-23710 in the
phonondb of A. Togo:
  https://mdr.nims.go.jp/datasets/2cb18663-55e1-413f-8819-63887550d29f
Only the shapes are used, the magnitudes of the displacements follow from
the VDOS curves.
"""

# The cross sections of the files with the uij of phonondb and the VDOS
# curves of Campi and Bernasconi (at x=0.304 within 0.0002 of x=0.306):
xs_uij = """
Below 0.1 eV the total cross sections measured at 20 and 293K by Granada et
al. (J. Neutron Res. 23, 167 (2021)) are reproduced with an rms deviation
of 2.0% and 1.8% (2.7% and 2.1% with isotropic displacements).
"""

# The paragraphs on the VDOS curves of the variant with the curves of
# phonondb (replacing those of Campi and Bernasconi and their references):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of MgH2 (mp-23710, with Born charges) in phonondb [2], made
at its relaxed cell (a={a:g}, c={c:g}Aa). Their harmonic heat capacity is
2.5% and 3.7% above Cp of NIST-JANAF at 100 and 200K, and their entropy at
298.15K is 5.1% above that of NIST-JANAF and 6.6% above that of Bogdanovic
et al. (J. Alloys Compd. 282, 84 (1999)). Below 0.1 eV the total cross
sections measured at 20 and 293K by Granada et al. (J. Neutron Res. 23,
167 (2021)) are reproduced with an rms deviation of 2.6% and 2.3%.

References:

 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for MgH2 (mp-23710):
    https://mdr.nims.go.jp/datasets/2cb18663-55e1-413f-8819-63887550d29f
"""

def phonondb_header():
    a, _, c = review.phonopy_results()['cell']
    start = head.index( 'Phonon spectrum calculations' )
    return ( head[:start] + vdos_phonondb.lstrip( '\n' ).format( a = a, c = c )
             + with_uij )

def sites( x = x_h ):
    # (element, x, y, z, uij) with H at (1/2-x, 1/2+x, 1/2), the position of
    # the file of NCrystal 4.4.6, and the uij of phonondb.
    ph = review.phonopy_results()['sites']
    pos = ( ( 'H', ( round( 0.5 - x, 4 ), round( 0.5 + x, 4 ), 0.5 ) ),
            ( 'Mg', ( 0, 0, 0 ) ) )
    return [ ( el, *p, review.symmetrised_uij( ph[el]['uij'], p, cell, hall ) )
             for el, p in pos ]

def main():
    inp = matutils.subdir( 'input' )
    matutils.write_ncmat_text( ( inp / fn ).read_text(), fn )
    matutils.write_ncmat_text( matutils.with_header(
        inp / fn, head + no_uij ), fn_nouij, where = 'output' )
    old = review.old_curves( inp / fn )
    for x, f in ( ( x_h, fn ), ( 0.304, fn_x0304 ) ):
        c = review.with_curves( review.composer( head + with_uij + xs_uij,
                                                 cell, 136, sites( x ) ),
                                old )
        matutils.write_ncmat( c, f, where = 'output' )
    curves = review.ncmat_curves( matutils.subdir( 'output' )
                                  / 'vdos_phonondb.txt', ( 'H', 'Mg' ) )
    c = review.with_curves( review.composer( phonondb_header(), cell, 136,
                                             sites() ), curves )
    matutils.write_ncmat( c, fn_phonondb, where = 'output' )
    f = matutils.subdir( 'output' ) / fn
    review.check_uij( f, [ ( el, *p ) for el, *p in sites() ], hall,
                      lambda _el, u: [ u[0], u[1], u[2], -u[3], u[4], u[5] ],
                      'with U12 of opposite sign' )
    for lbl, g in ( ( 'NCrystal 4.4.6', inp / fn ), ( 'proposed', f ) ):
        info = NC.createInfo( f'{g};temp=293.15K' )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K',
               ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                          for a in info.atominfos ) )

if __name__ == '__main__':
    main()
