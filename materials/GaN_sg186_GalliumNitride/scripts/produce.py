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


# Writes GaN_sg186_GalliumNitride.ncmat to results/: structure of Schulz and
# Thiemann (1977, single crystal X-ray: the cell of NCrystal 4.4.6, with N at
# their u=0.377 instead of the ideal 0.375 of COD 9011658), VDOS curves of
# the file of NCrystal 4.4.6, no uij (both sites nearly isotropic in
# phonondb, scripts/phonons.py). Also, in output/, the proposed data file
# GaN_sg186_GalliumNitride.ncmat (same structure, VDOS curves of phonondb
# with the LO-TO splitting), a copy of it as
# GaN_sg186_GalliumNitride_phonondb.ncmat (the candidate in the README),
# and GaN_sg186_GalliumNitride_mp.ncmat with the VDOS curves of the force
# constants and Born charges of the Materials Project, the alternative
# shown on the validation page.

import json

from ncdataprep import matutils, review

fn = 'GaN_sg186_GalliumNitride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
u = 0.377
cell = { 'a' : 3.190, 'b' : 3.190, 'c' : 5.189, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
sites = [ ( 'Ga', 1 / 3, 2 / 3, 0 ), ( 'N', 1 / 3, 2 / 3, u ) ]

header = """
Gallium nitride (GaN, hexagonal, SG-186 / P6_3mc)

Under usual conditions this phase exists from 0 to about 1170K, where it
decomposes into Ga and N2 at a nitrogen pressure of 1 bar (earlier work as
quoted by Karpinski et al., Journal of Crystal Growth 66 (1984) 1).

Wurtzite structure, with the cell and N position measured by:

   "Crystal structure refinement of AlN and GaN"
   Schulz, H. and Thiemann, K. H. [Solid State Communications 23, 1977]
   DOI: https://dx.doi.org/10.1016/0038-1098(77)90959-0

Single crystal X-ray diffraction: a=3.190Aa, c=5.189Aa and N at u=0.377
(Ga at z=0). Crystallography Open Database entry 9011658 (Xu and Ching
1993) has the same cell with the ideal u=0.375. The neutron powder
diffraction of Nipko et al. (1998) gives u=0.3772 at 297K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011658.html
   https://www.crystallography.net/cod/7234259.html
   https://www.materialsproject.org/materials/mp-804

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for GaN (mp-804) of its version of 2015-11-24. A later version is
      at:
    https://mdr.nims.go.jp/datasets/cac95cd9-d717-4dd7-b051-cd330d744e0a
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The displacements of both sites are nearly isotropic (largest and smallest
msd differ by {ga}% for Ga and {n}% for N in the phonondb calculation of
mp-804), so they have no uij.
"""

# The paragraphs on the VDOS curves and the references of the variants
# (replacing those of the header):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-804 (with Born charges, so with the LO-TO splitting) in
phonondb [2], made at its relaxed cell (a={a:.4f}Aa, c={c:.4f}Aa).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for GaN (mp-804):
    https://mdr.nims.go.jp/datasets/cac95cd9-d717-4dd7-b051-cd330d744e0a
"""

vdos_mp = """
The VDOS curves were calculated with Phonopy[1] from the force constants
and Born charges (so with the LO-TO splitting) of the phonon calculation
of mp-804 (VASP and pheasy) of the Materials Project [2], made at its
relaxed cell (a={a:.4f}Aa, c={c:.4f}Aa).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: https://www.materialsproject.org/materials/mp-804
"""

def phonopy( key ):
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def anisotropy_pct():
    # Largest over smallest msd of the principal axes, minus 1, in percent,
    # per site in phonondb.
    s = phonopy( 'phonondb' )['sites']
    return { lbl : round( 100 * ( max( v ) / min( v ) - 1 ) ) for lbl, v in (
        ( k, [ a['U'] for a in x['axes'] ] ) for k, x in s.items() ) }

def cell_of( key ):
    c = phonopy( key )['cell']
    return c[0][0], c[2][2]

def full_header():
    p = anisotropy_pct()
    return header.replace( '{ga}', str( p['Ga'] ) ).replace(
        '{n}', str( p['N'] ) )

def variant_header( vdos ):
    # The header with the paragraph on the VDOS curves and the references
    # replaced.
    h = full_header()
    start = h.index( 'The VDOS curves were calculated' )
    end = h.index( 'The displacements of both sites' )
    return h[:start] + vdos.lstrip( '\n' ) + '\n' + h[end:]

def composer( text ):
    return review.composer( text, cell, 186, sites )

def main():
    old = review.old_curves( matutils.subdir( 'input' ) / fn )
    matutils.write_ncmat( review.with_curves( composer( full_header() ),
                                              old ), fn )
    for key, f, vdos in ( ( 'phonondb', fn_phonondb, vdos_phonondb ),
                          ( 'mp', fn_mp, vdos_mp ) ):
        a, c = cell_of( key )
        comp = composer( variant_header( vdos.format( a = a, c = c ) ) )
        curves = review.ncmat_curves( matutils.subdir( 'output' )
                                      / f'vdos_{key}.txt', ( 'Ga', 'N' ) )
        review.with_curves( comp, curves )
        for g in ( ( fn, f ) if key == 'phonondb' else ( f, ) ):
            matutils.write_ncmat( comp, g, where = 'output' )

if __name__ == '__main__':
    main()
