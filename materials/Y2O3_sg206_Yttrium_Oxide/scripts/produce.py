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


# Writes Y2O3_sg206_Yttrium_Oxide.ncmat: structure of Ferreira et al. (2006,
# 295K, COD 1513300), VDOS curves of the earlier file, and shapes of the
# displacements (uij) from phonondb (scripts/phonons.py). Also output/ with
# the VDOS curves of phonondb instead, for comparisons only.

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Y2O3_sg206_Yttrium_Oxide.ncmat'
a, x = 10.604, -0.03235
o = ( 0.3905, 0.1515, 0.3806 )

header = """
Yttrium Oxide (Y2O3, yttria, C-type, cubic, SG-206 / Ia-3)

Under usual conditions this phase exists from 0 to 2620K.

Structure converted from:

   "X-ray powder diffraction beamline at D10B of LNLS: application to the
    Ba2FeReO6 double perovskite"
   Ferreira, F. F., Granado, E., Carvalho Jr, W., Kycia, S. W., Bruno, D.
   and Droppa Jr, R. [Journal of Synchrotron Radiation 13, 2006]
   DOI: https://dx.doi.org/10.1107/S0909049505039208
   Crystallography Open Database entry 1513300
   https://www.crystallography.net/cod/1513300.html

That entry has a=10.604Aa at 295K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1009013.html
   https://www.materialsproject.org/materials/mp-2652

The VDOS curves were extracted by T. Kittelmann using the engauge digitizer
software from Figure 3 (Cubic, 0 GPa, Ab-initio curve) of:

   "Phase transitions and thermodynamic properties of yttria, Y2O3:
    Inelastic neutron scattering shell model and first-principles
    calculations"
   Bose, P. P., Gupta, M. K., Mittal, R., Rols, S., Achary, S. N.,
   Tyagi, A. K. and Chaplot, S. L. [Physical Review B 84, 2011]
   DOI: https://dx.doi.org/10.1103/PhysRevB.84.094301

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy (A. Togo and I. Tanaka, Scr. Mater. 108, 1-5, 2015) for 293K, from
the PBEsol phonon calculation of mp-2652 in phonondb, at:

   https://mdr.nims.go.jp/datasets/424b8fc4-9b50-4d20-a5c5-2cc0c7fdd995

Only the shapes are used, the magnitudes of the displacements follow from
the VDOS curves.
"""

def uij( site ):
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def composer( text ):
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 206 )
    comp.set_atomsites( [ ( 'Y', 0.25, 0.25, 0.25, uij( ph['Y8b'] ) ),
                          ( 'Y', x, 0, 0.25, uij( ph['Y24d'] ) ),
                          ( 'O', *o, uij( ph['O48e'] ) ) ] )
    return comp

def main():
    comp = composer( header )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( 'As the stdlib file, with the VDOS curves of phonondb '
                     '(scripts/phonons.py).' )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Y', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn, where = 'output' )

if __name__ == '__main__':
    main()
