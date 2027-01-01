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
# VDOS curves of phonondb), the file of results/ again as
# Na4Si3Al3O12Cl_sg218_Sodalite_oclimax.ncmat, and a candidate with the VDOS
# curves from the force constants of the Materials Project (same structure
# and uij) as Na4Si3Al3O12Cl_sg218_Sodalite_mp.ncmat, for the validation
# plots.

import json

from phonons import a, sites

from ncdataprep import matutils, review

fn = 'Na4Si3Al3O12Cl_sg218_Sodalite.ncmat'
fn_oclimax = 'Na4Si3Al3O12Cl_sg218_Sodalite_oclimax.ncmat'
fn_mp = 'Na4Si3Al3O12Cl_sg218_Sodalite_mp.ncmat'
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
# the file in results/ (VDOS curves of NCrystal 4.4.6), of the proposed
# file (VDOS curves of phonondb) and of the candidate of the Materials
# Project:
vdos_old = """
The VDOS curves were calculated using Phonopy[2] input files from[3] and
OCLIMAX[4] software by Kemal Ramic from ESS Spallation Physics group.

These curves are softer than the phonondb calculation of mp-23145 [3]
gives: their grid starts at 4.5meV, and NCrystal extends them as E^2 below.
Their mean squared displacements at 293K are 1.20 to 1.38 times those of
Phonopy on that calculation. Against the single crystal neutron Ueq at
295K [5] they are off by -6% (Na), +11% (Al), +13% (Si), +16% (O) and +8%
(Cl), but from 500 to 700K they are 1.23 to 1.37 times the measured
values of Al, Si and O. Their harmonic heat capacity is 23 to 38% above
the measured one of natural sodalite [6] from 15 to 30K.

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
{measured}"""

vdos_phonondb = """
The VDOS curves and the shapes of the anisotropic displacements (uij) of
Na, Si and O were calculated with Phonopy [2] for 293K, from the PBEsol
phonon calculation of mp-23145 in phonondb [3] (at its relaxed cell
a=8.899Aa, force constants from a supercell of one cell of 46 atoms,
without Born effective charges). Only the shapes of the uij are used, the
magnitudes of the displacements follow from the VDOS curves. The Cl site
is cubic (23), and the displacements of Al are nearly isotropic (largest
and smallest msd differ by 3%), so they have no uij.

The mean squared displacements at 295K are 7 to 20% below the single
crystal neutron Ueq [4] (Na -20%, Al -13%, Si -14%, O -7%, Cl -12%), and
within 3% of those of Al, Si and O from 500 to 700K. The harmonic heat
capacity is above the measured Cp of natural sodalite [5] from 28 to 221K,
by up to 3.7% at 74K, so these curves are somewhat too soft at the
energies that count there.
"""

refs_phonondb = """\
 [2]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [3]: Kyoto University database of phonon calculations (phonondb), files
      for Na4Si3Al3O12Cl (mp-23145):
    https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
{measured}"""

vdos_mp = """
The VDOS curves were calculated with Phonopy [2] from the force constants
of the PBEsol phonon calculation of mp-23145 of the Materials Project [3]
(VASP and pheasy, 2x2x2 supercell, with its Born effective charges, at its
relaxed cell a=8.892Aa). The shapes of the anisotropic displacements (uij)
of Na, Si and O were calculated with Phonopy for 293K from the phonondb
calculation of mp-23145 [4]. Only the shapes of the uij are used, the
magnitudes of the displacements follow from the VDOS curves. The Cl site is
cubic (23), and the displacements of Al are nearly isotropic, so they have
no uij.

The mean squared displacements at 295K are off from the single crystal
neutron Ueq [5] by -18% (Na), 0% (Al), -1% (Si), +1% (O) and -18% (Cl),
but from 500 to 700K the measured values of Al, Si and O are 0.83 to 0.93
times them. The harmonic heat capacity is above the measured Cp of natural
sodalite [6] from 18 to 210K, by up to 3.4% at 74K. Much of the weight of
these curves at low energies comes from the Born charges, with which the
longitudinal acoustic branch along [100] lies below the transverse ones
near Gamma.
"""

refs_mp = """\
 [2]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [3]: Materials Project, phonons of mp-23145:
    https://www.materialsproject.org/materials/mp-23145
 [4]: Kyoto University database of phonon calculations (phonondb), files
      for Na4Si3Al3O12Cl (mp-23145):
    https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
{measured}"""

# References of the measurements quoted, numbered after the others.
measured = """\
 [{}]: McMullan, R. K., Ghose, S., Haga, N. and Schomaker, V., "Sodalite,
      Na4Si3Al3O12Cl: structure and ionic mobility at high temperatures by
      neutron diffraction", Acta Cryst. B 52 (1996) 616,
      https://doi.org/10.1107/S0108768196004132
 [{}]: Komada, N., Westrum, E. F., Hemingway, B. S., Zolotov, M. Yu.,
      Semenov, Y. V., Khodakovsky, I. L. and Anovitz, L. M.,
      "Thermodynamic properties of sodalite at temperatures from 15 K to
      1000 K", J. Chem. Thermodyn. 27 (1995) 1119,
      https://doi.org/10.1006/jcht.1995.0116
"""

def refs( text, first ):
    return text.replace( '{measured}',
                         measured.format( first, first + 1 ) )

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
    old = review.with_curves( composer( vdos_old, refs( refs_old, 5 ) ),
                              review.old_curves( matutils.subdir( 'input' )
                                                 / fn ) )
    matutils.write_ncmat( old, fn )
    matutils.write_ncmat( old, fn_oclimax, where = 'output' )
    curves = review.ncmat_curves( matutils.subdir( 'output' )
                                  / 'vdos_phonondb.txt', sites )
    matutils.write_ncmat( review.with_curves(
        composer( vdos_phonondb, refs( refs_phonondb, 4 ) ), curves ), fn,
                          where = 'output' )
    curves = review.ncmat_curves( matutils.subdir( 'output' )
                                  / 'vdos_mp.txt', sites )
    matutils.write_ncmat( review.with_curves(
        composer( vdos_mp, refs( refs_mp, 5 ) ), curves ), fn_mp,
        where = 'output' )

if __name__ == '__main__':
    main()
