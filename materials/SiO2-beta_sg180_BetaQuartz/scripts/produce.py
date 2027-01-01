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

# The data files: results/ with the structure of Kihara 1990 at 848K (COD
# 9005025) with its measured uij, and the VDOS curves of the earlier file,
# and output/SiO2-beta_sg180_BetaQuartz_alphavdos.ncmat with the same
# structure and, as proposed dynamics, the VDOS curves of alpha-quartz from
# phonondb (harmonic calculations of beta-quartz are unstable), a candidate
# shown on the validation page. Also data files with the beta-quartz curves
# of phonondb and the Materials Project, for comparisons only.

from phonons import cell, sites, spacegroup, temperature
from scipy.optimize import brentq

from ncdataprep import matutils, review

fn = 'SiO2-beta_sg180_BetaQuartz.ncmat'
fn_alpha = fn.replace( '.ncmat', '_alphavdos.ncmat' )
fractions = { 'Si' : 1 / 3, 'O' : 2 / 3 }
hall = 474 # spglib's number of the setting
# uij (U11 U22 U33 U12 U13 U23) of COD 9005025 (Kihara 1990, 848K):
uij = { 'Si' : ( 0.02646, 0.02011, 0.01991, 0.01005, 0, 0 ),
        'O' : ( 0.04942, 0.05464, 0.05853, 0.02471, 0, -0.03218 ) }
# Ueq of COD 9005025, see plots.py:
ueq = { 'Si' : 0.0229, 'O' : 0.0548 }

header = """
Beta-quartz (beta-SiO2, high quartz, hexagonal, SG-180 / P6_222)

Under usual conditions this phase exists from 847K, where it forms from
alpha-quartz, to about 1079K, where cristobalite becomes the stable phase.
That transition is sluggish: quartz can persist above it, and melts
metastably at 1696K (NIST-JANAF).

Structure converted from:

   "An X-ray study of the temperature dependence of the quartz structure"
   Kihara, K. [European Journal of Mineralogy 2, 1990] (at 848K)
   DOI: https://dx.doi.org/10.1127/ejm/2/1/0063
   Crystallography Open Database entry 9005025
   https://www.crystallography.net/cod/9005025.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The anisotropic displacements (uij) are those measured [4] at 848K. Only
their shapes are used, the magnitudes of the displacements follow from the
VDOS curves.

DYNAMICS

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb) REF2
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Kihara, K., "An X-ray study of the temperature dependence of the
      quartz structure", European Journal of Mineralogy 2 (1990) 63,
      https://doi.org/10.1127/ejm/2/1/0063
 [5]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table O-037,
      https://doi.org/10.18434/T42S31
"""

ref2_old = """, files
      for SiO2 (mp-6922) of its version of 2018-04-17. A later version is at:
    https://mdr.nims.go.jp/datasets/93d8ebae-5983-49de-b34c-61e055f72d0b"""

ref2_new = """, SiO2
      (mp-7000):
    https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d"""

dyn_old = """\
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.
Harmonic calculations of beta-quartz have many unstable (imaginary) modes,
and the curves are too soft: they start at 3.7meV, below which NCrystal
extrapolates them as E^2, the measured entropy [5] implies phonon energies
{sd} higher at 1000K, and the mean squared displacements at 848K are
{msi}Aa^2 (Si) and {mo}Aa^2 (O), while X-ray diffraction [4] gives
{usi}Aa^2 and {uo}Aa^2 (Ueq)."""

dyn_new = """\
The VDOS curves are those of alpha-quartz, calculated with Phonopy[1]
from the PBEsol phonon calculation of mp-7000 in phonondb [2], as harmonic
calculations of beta-quartz are unstable. The measured entropy [5] implies
phonon energies within {sd} of the curves from 900 to 1100K. The mean
squared displacements at 848K are {msi}Aa^2 (Si) and {mo}Aa^2 (O), while
X-ray diffraction [4] gives {usi}Aa^2 and {uo}Aa^2 (Ueq), which include
the large anharmonic motion of O in beta-quartz."""

compatible = ( 'https://www.crystallography.net/cod/9005029.html',
               'https://www.crystallography.net/cod/9005033.html',
               'https://www.materialsproject.org/materials/mp-6922' )

def site_list():
    # (element, x, y, z, uij) of the sites.
    return [ ( lbl, *p, review.symmetrised_uij( uij[lbl], p, cell, hall ) )
             for lbl, p in sites.items() ]

def composer( text ):
    return review.composer( text, cell, spacegroup, site_list() )

def curves( key ):
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', fractions )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def softening( c, temps ):
    # Phonon energies implied by the NIST-JANAF entropy at temps, relative to
    # those of the curves c (as compare.softening, the one of largest
    # magnitude).
    def one( t ):
        s = review.janaf_entropy( 'O-037', 3, t )
        return brentq( lambda f: review.entropy( c, fractions, t / ( 1 + f ) )
                       - s, -0.7, 2.0 )
    return max( ( one( t ) for t in temps ), key = abs )

def text( dyn, ref2 ):
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).replace( 'DYNAMICS', dyn ).replace(
            ' REF2', ref2 )

def main():
    for c, dyn, ref2, temps, f, where in (
            ( old(), dyn_old, ref2_old, ( 1000, ), fn, 'results' ),
            ( curves( 'alpha' ), dyn_new, ref2_new, ( 900, 1000, 1100 ),
              fn_alpha, 'output' ) ):
        m = review.msd( review.with_curves( composer( '' ), c ),
                        temperature )
        sd = softening( c, temps )
        comp = review.with_curves( composer( text( dyn.format(
            msi = m['Si'], mo = m['O'], usi = ueq['Si'], uo = ueq['O'],
            sd = f'{abs( sd ):.0%}' if where == 'results'
            else f'{abs( sd ):.1%}' ), ref2 ) ), c )
        matutils.write_ncmat( comp, f, where = where )
    for key in ( 'phonondb', 'mp' ):
        matutils.write_ncmat( review.with_curves( composer(
            f'Comparison only: VDOS curves of output/vdos_{key}.txt.' ),
                                                  curves( key ) ),
                              fn.replace( '.ncmat', f'_{key}.ncmat' ),
                              where = 'output' )

if __name__ == '__main__':
    main()
