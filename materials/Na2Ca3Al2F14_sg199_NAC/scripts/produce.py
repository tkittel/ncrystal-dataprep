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



# Writes Na2Ca3Al2F14_sg199_NAC.ncmat: the structure of Courbion and Ferey
# (1988, COD 1000236) with the VDOS curves and the shapes of the
# displacements (uij) of the phonons of the Materials Project (mp-555730,
# pheasy, with Born effective charges), see scripts/phonons.py. Also a
# candidate in output/ (not proposed, shown on the validation page): the
# VDOS curves and uij shapes of phonondb (mp-555730) instead.

import json

from phonons import a, sites

from ncdataprep import matutils, review

fn = 'Na2Ca3Al2F14_sg199_NAC.ncmat'
fn_phonondb = 'Na2Ca3Al2F14_sg199_NAC_phonondb.ncmat'
hall = 493 # I 2b 2c 3 (I2_13, standard setting, as COD 1000236)
elements = ( 'Na', 'Ca', 'Al', 'F' )
cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }

refs = """
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Materials Project, phonons of mp-555730,
      https://www.materialsproject.org/materials/mp-555730
 [3]: phonondb of A. Togo (PBEsol), mp-555730,
    https://mdr.nims.go.jp/datasets/47ba3351-ef85-4549-8f94-22cfa695ec26
 [4]: T. Balic-Zunic, A. Garavelli, D. Pinto and D. Mitolo, "Verneite,
      Na2Ca3Al2F14, a new aluminum fluoride mineral from Icelandic and
      Vesuvius fumaroles", Minerals 8 (2018) 553,
      https://doi.org/10.3390/min8120553
"""

header = """
Sodium calcium aluminium fluoride (Na2Ca3Al2F14, NAC, verneite, cubic,
SG-199 / I2_13)

Under usual conditions this phase exists from 0 to 992K (it decomposes
above 719C, as quoted in [4]). It is used as a standard for the
calibration of neutron powder diffractometers.

Structure converted from:

   "Na2Ca3Al2F14: A new example of a structure with "independent F-" - A
    new method of comparison between fluorides and oxides of different
    formula"
   Courbion, G. and Ferey, G. [Journal of Solid State Chemistry 76, 1988]
   DOI: https://dx.doi.org/10.1016/0022-4596(88)90239-3
   Crystallography Open Database entry 1000236
   https://www.crystallography.net/cod/1000236.html

Single crystal X-ray at a temperature not stated, a=10.257Aa.
Natural verneite has a=10.264Aa [4].

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-555730

The VDOS curves and the shapes of the anisotropic displacements (uij) were
calculated with Phonopy [1] for 293K, from the force constants of the
Materials Project [2] (VASP and pheasy, 336 atom supercell, at its relaxed
cell with a=10.212Aa), with the Born effective charges and dielectric
tensor of the same calculation (LO-TO splitting). Only the shapes of the
uij are used, the magnitudes of the displacements follow from the VDOS
curves. Their mean squared displacements at 293.15K,

   Na {Na}Aa^2, Ca {Ca}Aa^2, Al {Al}Aa^2 and F {F}Aa^2,

are {dev} below the Ueq of Courbion and Ferey, those of phonondb [3]
{dev3} above. The acoustic branches of phonondb (84 atom supercell) are
unstable near Gamma, which gives it 1.5 to 1.8 times the VDOS of the
Materials Project from 2 to 6meV. The uij shapes agree with those of
Courbion and Ferey (principal axes within 5 degrees).
The CIF file of the database entry has U12 and U23 of the sites F1 and F2
exchanged relative to the publication.

No measured heat capacities, phonon spectra or neutron cross sections of
Na2Ca3Al2F14 were found to test the curves.
""" + refs

def site_list( key ):
    # (element, x, y, z, uij) of the sites, uij of output/phonons.json
    # symmetrised to the site.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )[key]['sites']
    return [ ( lbl.rstrip( '123' ), *p, review.symmetrised_uij(
        ph[lbl]['uij'], p, cell, hall ) ) for lbl, p in sites.items() ]

def composer( text, key ):
    return review.composer( text, cell, 199, site_list( key ) )

def curves( key ):
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', elements )

def deviations( key ):
    # msd at 293K (4 decimals) and its deviations (%) from the Ueq of
    # Courbion and Ferey (F: mean of the sites by multiplicity).
    comp = review.with_curves( composer( '(placeholder)', key ),
                               curves( key ) )
    msd = review.msd( comp, 293.15 )
    exact = { ai.atomData.displayLabel() : ai.msd for ai in comp.load(
        'temp=293.15K;comp=bragg' ).info.atominfos }
    ueq = { 'Na' : 0.0273, 'Ca' : 0.00823, 'Al' : 0.0075, 'F' : 0.012886 }
    return msd, [ 100 * ( exact[e] / ueq[e] - 1 ) for e in elements ]

def main():
    msd, d = deviations( 'mp' )
    _, d3 = deviations( 'phonondb' )
    text = header.format( **msd, dev = f'{-max( d ):.0f} to '
                          f'{-min( d ):.0f}%', dev3 = f'{min( d3 ):.0f} to '
                          f'{max( d3 ):.0f}%' )
    comp = review.with_curves( composer( text, 'mp' ), curves( 'mp' ) )
    matutils.write_ncmat( comp, fn )
    comp = review.with_curves( composer(
        'As Na2Ca3Al2F14_sg199_NAC.ncmat, with the VDOS curves and uij '
        'shapes of phonondb (mp-555730, PBEsol) instead.', 'phonondb' ),
                               curves( 'phonondb' ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
