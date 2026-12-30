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


# Writes MgD2_sg136_MagnesiumDeuteride.ncmat: structure of Zachariasen et
# al. (1963, COD 2310994), VDOS curves of the earlier file, and shapes of
# the displacements (uij) from phonondb (scripts/phonons.py). Also
# output/MgD2_sg136_MagnesiumDeuteride_phonondb.ncmat with the VDOS curves
# of phonondb instead, a candidate shown on the validation page.

import json
import lzma

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'MgD2_sg136_MagnesiumDeuteride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )

header = """
Magnesium deuteride (MgD2, tetragonal, SG-136 / P4_2/mnm)

Under usual conditions this phase exists from 0 to 600K.

Structure converted from:

   "Neutron diffraction study of magnesium deuteride"
   Zachariasen, W.H., et al. [Acta Crystallographica (1,1948-23,1967), 1963]
   DOI: https://dx.doi.org/10.1107/S0365110X63000967
   Crystallography Open Database entry 2310994
   https://www.crystallography.net/cod/2310994.html [with H->D]

That entry has the sample of the paper, Mg(D0.9H0.1)2, with H on 10% of
the D sites (here all D). Its cell agrees with the abstract of the paper.
The other COD entry of the paper (2310000) has a wrong cell: that of MgH2,
with two digits of a swapped (4.5618 for 4.5168).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/4124639.html [with H->D]
   https://www.materialsproject.org/materials/mp-23710 [with H->D]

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

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, with the mass of D instead of H, from the PBEsol phonon
calculation of mp-23710 in the phonondb of A. Togo:
  https://mdr.nims.go.jp/datasets/2cb18663-55e1-413f-8819-63887550d29f
Only the shapes are used, the magnitudes of the displacements follow from
the VDOS curves.
"""

# The paragraph on the VDOS curves of the variant with the curves of
# phonondb (replacing that of the header and its references):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of MgH2 (mp-23710, with Born charges) in the later version of
phonondb [2], with the mass of D instead of H, made at its relaxed cell
(a={a:g}, c={c:g}Aa).

References:

 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for MgH2 (mp-23710):
    https://mdr.nims.go.jp/datasets/2cb18663-55e1-413f-8819-63887550d29f
"""

def cell_phonondb():
    # a and c (Aa) of the unit cell of the phonondb calculation.
    with lzma.open( matutils.subdir( 'input' )
                    / 'phonondb_mp-23710_phonopy_params.yaml.xz', 'rt' ) as f:
        lines = f.read().split( 'unit_cell:' )[1].splitlines()
    i = next( i for i, t in enumerate( lines ) if 'lattice:' in t )
    rows = [ [ float( x ) for x in t.split( '[' )[1].split( ']' )[0]
               .split( ',' ) ] for t in lines[i+1:i+4] ]
    return rows[0][0], rows[2][2]

def phonondb_header():
    a, c = cell_phonondb()
    start = header.index( 'Phonon spectrum calculations' )
    end = header.index( 'The shapes of the anisotropic' )
    return ( header[:start]
             + vdos_phonondb.lstrip( '\n' ).format( a = a, c = c ) + '\n'
             + header[end:] )

def uij( site ):
    return [ float( f'{x:.4g}' ) + 0.0 for x in site['uij'] ]

def composer( text ):
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    c = NC.NCMATComposer()
    c.add_comments( [ '<<disableautotitle>>', '',
                      *text.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg( a = 4.5025, b = 4.5025, c = 3.0123, alpha = 90, beta = 90,
                  gamma = 90, spacegroup = 136 )
    c.set_atomsites( [ ( 'D', 0.194, 0.806, 0.5, uij( ph['D'] ) ),
                       ( 'Mg', 0, 0, 0, uij( ph['Mg'] ) ) ] )
    return c

def main():
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    c = composer( header )
    for di in old.dyninfos:
        c.set_dyninfo_vdos( di.atomData.displayLabel(), di.vdosOrigEgrid(),
                            di.vdosOrigDensity() )
    matutils.write_ncmat( c, fn )
    c = composer( phonondb_header() )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'D', 'Mg' ):
        c.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( c, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
