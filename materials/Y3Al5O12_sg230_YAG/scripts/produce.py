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



# Writes Y3Al5O12_sg230_YAG.ncmat: structure of Nakatsuka et al. (1999, COD
# 2003066) with its representative positions, VDOS curves of the file of
# NCrystal 4.4.6, and shapes of the displacements (uij) from phonondb
# (scripts/phonons.py). Also output/Y3Al5O12_sg230_YAG.ncmat, the proposed
# data file, with the VDOS curves of the later phonondb entry instead,
# which agree better with the heat capacity measured by Nikitov et al.
# (2024, read off their figures).

import json

import NCrystal as NC
from phonons import a, sites

from ncdataprep import matutils, phonons

fn = 'Y3Al5O12_sg230_YAG.ncmat'

# The measured heat capacity:
cp_ref = """\
Nikitov, S. A. et al., "Heat capacity and features of the phonon
      spectrum of single crystals of solid solutions of yttrium-lutetium
      aluminum garnets", Acoustical Physics 70 (2024) 259,
      https://doi.org/10.1134/S1063771024601559 (values read off its
      Figs. 3 and 4)"""
cp_ref2 = """\
Konings, R. J. M., van der Laan, R. R., van Genderen, A. C. G. and van
      Miltenburg, J. C., "The heat capacity of Y3Al5O12 from 0 to 900 K",
      Thermochimica Acta 313 (1998) 201,
      https://doi.org/10.1016/S0040-6031(98)00261-5"""

header = f"""
Yttrium aluminium garnet (Y3Al5O12, YAG, cubic, SG-230 / Ia-3d)

Under usual conditions this phase exists from 0 to 2213K.

Structure converted from:

   "Cation distribution and crystal chemistry of Y3Al(5-x)Ga(x)O12
    (0<=x<=5) garnet solid solutions"
   Nakatsuka, A., Yoshiasa, A. and Yamanaka, T. [Acta Crystallographica
   B 55, 1999]
   DOI: https://dx.doi.org/10.1107/S0108768198012567
   Crystallography Open Database entry 2003066
   https://www.crystallography.net/cod/2003066.html

That entry is the x=0 member of the series, a=12.0062Aa at 296K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/4312142.html
   https://www.crystallography.net/cod/4312143.html
   https://www.materialsproject.org/materials/mp-3050

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.
They are too soft at low energies: their harmonic heat capacity is above
the measured one by 65% at 11K, 52% at 20K and 30% at 41K [4], and by 9%
at 100K and 4.5% at 200K [5].

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Y3Al5O12 (mp-3050) of its version of 2018-04-17. A later version
      is at:
    https://mdr.nims.go.jp/datasets/f100a92e-74a1-4050-95b9-974bef0ac861
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: {cp_ref}
 [5]: {cp_ref2}

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-3050 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.
"""

# The VDOS paragraph of the proposed file, with the curves of phonondb
# (replacing that of the header and the references to phonondb and
# OCLIMAX):
vdos_phonondb = f"""
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-3050 (without Born charges) in phonondb [2], made at its
relaxed cell. Their harmonic heat capacity agrees on average with the
measured one [3] below 6K, and is above it by 9% at 11K, 15% at 20K and
14% at 41K [3], and by 4.6% at 100K and 2.9% at 200K [4] (modes below
about 20meV too soft).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: phonondb of A. Togo, Y3Al5O12 (mp-3050):
    https://mdr.nims.go.jp/datasets/f100a92e-74a1-4050-95b9-974bef0ac861
 [3]: {cp_ref}
 [4]: {cp_ref2}
"""

def phonondb_header():
    start = header.index( 'The VDOS curves were calculated' )
    end = header.index( '\n\n', header.index( ' [4]:' ) )
    uij_old = ( 'mp-3050 in the\nlater version of phonondb [2]. Only the'
                ' shapes are used, the magnitudes of\nthe displacements' )
    uij_new = ( 'mp-3050 in\nphonondb [2]. Only the shapes are used, the'
                ' magnitudes of the\ndisplacements' )
    assert uij_old in header
    return ( header[:start] + vdos_phonondb.strip( '\n' )
             + header[end:].replace( uij_old, uij_new ) )

def uij( site ):
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl[:2].rstrip( '1' ), *p,
               *( [ uij( ph[lbl] ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 230 )
    comp.set_atomsites( site_list() )
    return comp

def main():
    comp = composer( header )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( phonondb_header() )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Y', 'Al', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
