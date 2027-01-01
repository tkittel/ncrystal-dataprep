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


# Writes Co_sg194.ncmat (to results/): cell of Taylor and Floyd 1950 (COD
# 9010967), VDOS of the Born-von Karman model fitted by Svensson et al.
# 1979 to the phonon dispersion of fcc Co0.92Fe0.08 measured at 297K
# (input/svensson1979_table3.csv, with the mass of Co). Also, for
# comparisons, output/ files with the VDOS of the machine-learned potentials
# (scripts/mlip.py, phonons.py), and one with the uij shape of the
# potential MACE-OMAT-0, to see their effect.

import sys

import numpy as np

from ncdataprep import bvk, matutils, review

sys.path.insert( 0, str( matutils.material_dir() / 'scripts' ) )
from phonons import MASS_CO, svensson_shells

fn = 'Co_sg194.ncmat'
cell = { 'a' : 2.5074, 'b' : 2.5074, 'c' : 4.0699, 'alpha' : 90,
         'beta' : 90, 'gamma' : 120 }
spacegroup = 194
sites = [ ( 'Co', 1 / 3, 2 / 3, 1 / 4 ) ]
# Candidates in output/: (file suffix, potential, cell of the phonons)
others = ( ( 'mace-omat-0', 'mace-omat-0', 'relaxed' ),
           ( 'sevennet-omat', 'sevennet-omat', 'relaxed' ),
           ( 'mace-omat-0_measuredcell', 'mace-omat-0', 'measured' ) )

header = """
Cobalt (Co, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase (alpha-Co) exists from 0 to about 700K,
where it transforms to fcc cobalt (NIST-JANAF table Co-002). Real samples
often hold stacking faults and some fcc cobalt, which this file does not
describe. It is ferromagnetic (Curie point 1394K). NCrystal does not model
magnetic scattering: for unpolarised neutrons, with a moment of 1.7 Bohr
magnetons along c and the magnetic form factor of Co, the magnetic Bragg
scattering adds 132% to the (100) peak, 81% to (101), 25% to (102) and 30%
to (110), and nothing to (00l) peaks, as the nuclear scattering length of
Co is small. Scattering by spin waves is missing too. Both are small
against the total, which absorption dominates: the magnetic Bragg cross
section is 0.26 barn at 2Aa, where the total is 46.8 barn.

Structure converted from:

   "Precision measurements of lattice parameters of non-cubic crystals"
   Taylor, A. and Floyd, R. W. [Acta Crystallographica 3, 1950]
   DOI: https://dx.doi.org/10.1107/S0365110X50000732
   Crystallography Open Database entry 9010967
   https://www.crystallography.net/cod/9010967.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The VDOS is that of the Born-von Karman model fitted by [1] to the phonon
dispersion of fcc Co0.92Fe0.08 measured by neutron scattering at 297K
(force constants as tabulated in [2]), with the mass of Co. The dispersion
of hcp cobalt measured by [3] is only drawn in a figure, with no Born-von
Karman constants. Fcc and hcp cobalt have the same nearest neighbours:
placed on the hcp lattice, the force constants of [1] are within 0.34THz
(rms, 6.9%) of the nearest branch to the 96 frequencies of [3]
(digitised), but miss the hcp modes at Gamma (3.87 and 8.42THz, measured
4.30 and 7.61THz).

Against NIST-JANAF (an evaluation of calorimetry, without stated
uncertainties) less the electronic part (4.73mJ/(K^2 mol) times T), Cv of
the curve is 1.7% higher at 100K and 0.9 to 1.9% lower from 200 to 298K,
and its entropy is 3.5%, 0.9%, 0.5% and 0.1% higher at 100, 200, 250 and
298K (28.68J/(K mol) at 298K, NIST-JANAF less gamma T 28.66, NIST-JANAF
30.07). The sound velocities of the curve give an elastic Debye
temperature of 434K, 4% below the 453K of the elastic constants of hcp
cobalt [4]. So the curve is probably a few per cent too
soft at low energies, as expected of fcc phonons used for hcp. The
electronic part at 100K is uncertain too (3.4% of Cp there). Scaled to the
elastic or to the calorimetric Debye temperature (453 and 445K), the curve
would give an 8 or 5% lower mean squared displacement and 1.6 or 1.0%
stronger Bragg peaks at d=1Aa, but an entropy at 298K 3 or 2% below
NIST-JANAF less gamma T.

The mean squared displacement at 293K is 0.00507Aa^2 (B=0.400Aa^2). No
measured value was found. Phonons of the machine-learned potentials
MACE-OMAT-0 and SevenNet-MF-ompa (OMat24 head) give 0.0044 to 0.0050Aa^2.
In the cells they relax to, MACE-OMAT-0 is too stiff at low energies
(elastic Debye temperature 494K, entropy at 298K 3% low), and
SevenNet-MF-ompa (OMat24 head), the closest to the dispersion of [3]
(0.27THz), has transverse sound velocities 13 to 17% off those of [4] and
Cv 2.9% above NIST-JANAF less gamma T at 100K. In the measured cell both
give Cv above Cp of NIST-JANAF at 100K.

The site (-6m2) allows different displacements in the basal plane and along
c. No measured values were found. Phonons of machine-learned potentials
give 4 to 12% larger values along c, which change Bragg cross sections by
0.02% on average: the displacements are taken as isotropic (no uij).

References:
 [1]: Svensson, E. C., Powell, B. M., Woods, A. D. B. and Teuchert, W. D.,
      "Phonon dispersion in Co0.92Fe0.08", Can. J. Phys. 57, 253-262
      (1979), https://doi.org/10.1139/p79-032
 [2]: Schober, H. R. and Dederichs, P. H., Landolt-Boernstein III/13a,
      Phonon states of elements: Co, pp. 37-39 (1981),
      https://doi.org/10.1007/10201666_12
 [3]: Wakabayashi, N., Scherm, R. H. and Smith, H. G., "Lattice dynamics
      of Ti, Co, Tc, and other hcp transition metals", Phys. Rev. B 25,
      5122-5132 (1982), https://doi.org/10.1103/PhysRevB.25.5122
 [4]: McSkimin, H. J., "Measurement of the elastic constants of single
      crystal cobalt", J. Appl. Phys. 26, 406-409 (1955),
      https://doi.org/10.1063/1.1722007
"""

compatible = ( 'https://www.crystallography.net/cod/9008492.html',
               'https://www.crystallography.net/cod/9012950.html',
               'https://www.materialsproject.org/materials/mp-54' )

def svensson_curve():
    Ew = bvk.mesh_energies( svensson_shells(), MASS_CO, 'fcc', 64, 8, 4 )
    x, g = bvk.curve( Ew )
    return { 'Co' : ( ( float( x[0] ), float( x[-1] ) ),
                      [ float( f'{v:.5g}' ) for v in g / g.max() ] ) }

def mlip_curve( model, tag ):
    return review.ncmat_curves( matutils.subdir( 'output' ) / f'mlip_{model}'
                                / f'vdos_hcp_{tag}.txt', ( 'Co', ) )

def mlip_uij( model, tag ):
    import json
    d = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                    .read_text() )
    u = np.array( d['models'][model][tag]['sites']['Co']['uij'] )
    u = u / u[:3].mean() * 0.005
    # site symmetry -6m2: U11 = U22 = 2 U12, U13 = U23 = 0
    u11 = round( float( ( u[0] + u[1] + 2 * u[3] ) / 3 ), 6 )
    return [ u11, u11, round( float( u[2] ), 6 ), u11 / 2, 0.0, 0.0 ]

def text():
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) )

def main():
    comp = review.with_curves( review.composer( text(), cell,
                                                spacegroup, sites ),
                               svensson_curve() )
    matutils.write_ncmat( comp, fn )
    for suffix, model, tag in others:
        c = review.with_curves( review.composer(
            f'As {fn}, with the VDOS of the potential {model} ({tag} cell).',
            cell, spacegroup, sites ), mlip_curve( model, tag ) )
        matutils.write_ncmat( c, fn.replace( '.ncmat', f'_{suffix}.ncmat' ),
                              where = 'output' )
    u = mlip_uij( 'mace-omat-0', 'relaxed' )
    c = review.with_curves( review.composer(
        f'As {fn}, with the uij shape of the potential mace-omat-0.', cell,
        spacegroup, [ ( *sites[0], u ) ] ), svensson_curve() )
    matutils.write_ncmat( c, fn.replace( '.ncmat', '_uij.ncmat' ),
                          where = 'output' )

if __name__ == '__main__':
    main()
