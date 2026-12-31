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



# Writes Na4Si3Al3O12Cl_sg218_Sodalite.ncmat to results/: structure of Antao
# et al. (2008, COD 9013320) with its representative positions, shapes of
# the displacements (uij) of Na, Si and O from phonondb (scripts/phonons.py),
# VDOS curves of the file of NCrystal 4.4.6. Also, in output/, the proposed
# data file Na4Si3Al3O12Cl_sg218_Sodalite.ncmat (same structure and uij,
# VDOS curves of phonondb), and the file of results/ again as
# Na4Si3Al3O12Cl_sg218_Sodalite_oclimax.ncmat, for the validation plots.

import json

from phonons import a, sites

from ncdataprep import matutils, review

fn = 'Na4Si3Al3O12Cl_sg218_Sodalite.ncmat'
fn_oclimax = 'Na4Si3Al3O12Cl_sg218_Sodalite_oclimax.ncmat'
with_uij = ( 'Na', 'Si', 'O' )
cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }

header = """
Sodalite (Na4Si3Al3O12Cl, cubic, SG-218 / P-43n)

Under usual conditions this phase exists from 0 to the melting point at
about 1352K (1079C [1]).

Structure converted from:

   "State-of-the-art high-resolution powder X-ray diffraction (HRPXRD)
    illustrated with Rietveld structure refinement of quartz, sodalite,
    tremolite, and meionite"
   Antao, S. M., Hassan, I., Wang, J., Lee, P. L. and Toby, B. H. [The
   Canadian Mineralogist 46, 2008]
   DOI: https://dx.doi.org/10.3749/canmin.46.5.1501
   Crystallography Open Database entry 9013320 (AMCSD 0006211)
   https://www.crystallography.net/cod/9013320.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/2101556.html
   https://www.crystallography.net/cod/1000028.html
   https://www.crystallography.net/cod/9003318.html
   https://www.crystallography.net/cod/1011185.html
   https://www.materialsproject.org/materials/mp-23145

{vdos}
References:
 [1]: Hassan, I., Antao, S. M. and Parise, J. B., "Sodalite:
      High-temperature structures obtained from synchrotron radiation and
      Rietveld refinements", American Mineralogist 89 (2004) 359,
      https://doi.org/10.2138/am-2004-2-315
{refs}"""

# The paragraphs on the VDOS curves and uij, and the further references, of
# the file in results/ (VDOS curves of NCrystal 4.4.6) and of the proposed
# file (VDOS curves of phonondb):
vdos_old = """
The VDOS curves were calculated using Phonopy[2] input files from[3] and
OCLIMAX[4] software by Kemal Ramic from ESS Spallation Physics group.

These curves are softer than the phonondb calculation of mp-23145 [3]
gives: their grid starts at 4.5meV, and NCrystal extends them as E^2 below.
Their mean squared displacements at 293K are 1.20 to 1.38 times those of
Phonopy on that calculation, and above the isotropic displacements of
Antao et al. (room temperature) by 7% (Na), 56% (Al), 52% (Si), 20% (O)
and 11% (Cl).

The shapes of the anisotropic displacements (uij) of Na, Si and O were
calculated with Phonopy [2] for 293K, from the PBEsol phonon calculation
of mp-23145 in phonondb [3] (at its relaxed cell a=8.899Aa). Only the
shapes are used, the magnitudes of the displacements follow from the VDOS
curves. The Cl site is cubic (23), and the displacements of Al are nearly
isotropic (largest and smallest msd differ by 3%), so they have no uij.
"""

refs_old = """\
 [2]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [3]: Kyoto University database of phonon calculations (phonondb), files
      for Na4Si3Al3O12Cl (mp-23145) of its version of 2018-04-17. A later
      version is at:
    https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
 [4]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
"""

vdos_phonondb = """
The VDOS curves and the shapes of the anisotropic displacements (uij) of
Na, Si and O were calculated with Phonopy [2] for 293K, from the PBEsol
phonon calculation of mp-23145 in phonondb [3] (at its relaxed cell
a=8.899Aa). Only the shapes of the uij are used, the magnitudes of the
displacements follow from the VDOS curves. The Cl site is cubic (23), and
the displacements of Al are nearly isotropic (largest and smallest msd
differ by 3%), so they have no uij. The isotropic displacements of Antao
et al. (room temperature) agree with those of the VDOS curves within 25%.
"""

refs_phonondb = """\
 [2]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [3]: Kyoto University database of phonon calculations (phonondb), files
      for Na4Si3Al3O12Cl (mp-23145):
    https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
"""

def uij( site ):
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( uij_of = with_uij ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl, *p, *( [ uij( ph[lbl] ) ] if lbl in uij_of else [] ) )
             for lbl, p in sites.items() ]

def composer( vdos, refs ):
    text = header.replace( '{vdos}', vdos.lstrip( '\n' ) ).replace(
        '{refs}', refs )
    return review.composer( text, cell, 218, site_list() )

def main():
    old = review.with_curves( composer( vdos_old, refs_old ),
                              review.old_curves( matutils.subdir( 'input' )
                                                 / fn ) )
    matutils.write_ncmat( old, fn )
    matutils.write_ncmat( old, fn_oclimax, where = 'output' )
    curves = review.ncmat_curves( matutils.subdir( 'output' )
                                  / 'vdos_phonondb.txt', sites )
    matutils.write_ncmat( review.with_curves(
        composer( vdos_phonondb, refs_phonondb ), curves ), fn,
                          where = 'output' )

if __name__ == '__main__':
    main()
