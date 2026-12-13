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



# Writes Na4Si3Al3O12Cl_sg218_Sodalite.ncmat: structure of Antao et al.
# (2008, COD 9013320) with its representative positions, VDOS curves and
# shapes of the displacements (uij) of Na, Si and O from phonondb
# (scripts/phonons.py). Also output/ with the VDOS curves of the file in
# NCrystal 4.4.6 instead, for comparisons only.

import json

import NCrystal as NC
from phonons import a, sites

from ncdataprep import matutils, phonons

fn = 'Na4Si3Al3O12Cl_sg218_Sodalite.ncmat'
with_uij = ( 'Na', 'Si', 'O' )

header = """
Sodalite (Na4Si3Al3O12Cl, cubic, SG-218 / P-43n)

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

The VDOS curves and the shapes of the anisotropic displacements (uij) of
Na, Si and O were calculated with Phonopy [1] for 293K, from the PBEsol
phonon calculation of mp-23145 in phonondb [2] (at its relaxed cell
a=8.899Aa). Only the shapes of the uij are used, the magnitudes of the
displacements follow from the VDOS curves. The Cl site is cubic (23), and
the displacements of Al are nearly isotropic (largest and smallest msd
differ by 3%), so they have no uij. The isotropic displacements of the
structure reference above (room temperature) agree with those of the VDOS
curves within 25%.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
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

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 218 )
    comp.set_atomsites( site_list() )
    return comp

def main():
    comp = composer( header )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in sites:
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the VDOS curves of the file '
                     'in NCrystal 4.4.6 (phonondb 2018 and OCLIMAX).' )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
