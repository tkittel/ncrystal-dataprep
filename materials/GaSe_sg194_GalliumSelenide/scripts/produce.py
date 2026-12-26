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


# Writes results/GaSe_sg194_GalliumSelenide.ncmat: the structure of the
# single crystal study of Benazeth et al. (1988, 293K), with Ga and Se on the
# sites where all studies of the structure put them, shapes of the
# displacements (uij) from phonondb (scripts/phonons.py), and the VDOS curves
# of the data file of NCrystal 4.4.6 (made with OCLIMAX from phonondb).
# Proposed is output/GaSe_sg194_GalliumSelenide.ncmat, the same with VDOS
# curves made with phonopy from the same calculation, closer to the measured
# displacements and heat capacity (README.md). The curves made with OCLIMAX
# are also written as output/GaSe_sg194_GalliumSelenide_oclimax.ncmat, for
# the validation page.

import json

import numpy as np

from ncdataprep import matutils, review

fn = 'GaSe_sg194_GalliumSelenide.ncmat'
fn_oclimax = 'GaSe_sg194_GalliumSelenide_oclimax.ncmat'
spacegroup = 194
# S. Benazeth, Nguyen-Huy Dung, M. Guittard and P. Laruelle, Acta Cryst. C 44
# (1988) 234: cell (abstract), positions and Beq (Aa^2) on 4f (Table 1).
cell = { 'a' : 3.750, 'b' : 3.750, 'c' : 15.995, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
benazeth = { 'Ga' : ( 0.1736, 1.04 ), 'Se' : ( 0.60151, 0.97 ) }

structure = """
Gallium selenide (GaSe, beta polytype, hexagonal, SG-194 / P6_3/mmc)

Crystals of the epsilon polytype of GaSe decompose at 1194K into a melt
and gamma-GaSe [3]. The layers of GaSe (Se-Ga-Ga-Se) stack in several
polytypes, of which the beta polytype (2H) is described. Most grown
crystals are reported to be of the epsilon polytype (P-6m2), with the same
layers stacked otherwise.
With the layers of this file, the Bragg cross sections of epsilon differ
from those of this file by {eps} on average from 0.5 to 16.5Aa at 293K,
but many of its peaks are several times stronger or weaker (e.g. 13 against
53 barn at d=3.25Aa, 45 against 4 at d=3.18Aa), so this file does not
describe the diffraction peaks of epsilon crystals.

Structure converted from:

   "Affinement sur monocristal de la structure du polytype 2H du
    seleniure de gallium GaSe forme beta"
   Benazeth, S., Nguyen-Huy Dung, Guittard, M. and Laruelle, P.
   [Acta Crystallographica C 44, 1988]
   DOI: https://dx.doi.org/10.1107/S0108270187010102

Single crystal X-ray diffraction at 293K: Ga at z={zga} and Se at
z={zse} (Ga-Ga {gaga}Aa, Ga-Se {gase}Aa within a layer).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008968.html
   https://www.materialsproject.org/materials/mp-1943

The second is relaxed by DFT, with c 3.3% larger. Entry 1530863 of the
Crystallography Open Database (Tatarinova, Auleitner and Pinsker 1956,
electron diffraction) has Ga and Se swapped (Se-Se pairs at 2.32Aa).
"""

vdos_phonopy = """
The VDOS curves were calculated with phonopy [1] from the PBEsol phonon
calculation of mp-1943 in phonondb [2]. The mean squared displacements they
give at 293K (Ga {mga}, Se {mse}Aa^2) are {rga} (Ga) and {rse} (Se) times
those of the Beq measured by Benazeth et al. (Ga {bga}, Se {bse}Aa^2),
which X-ray absorption may have lowered. So Bragg intensities are {dw1}
too low at d=2Aa and {dw2} at d=1Aa, if the measured values are right. Their
heat capacity is above the one measured by Tyurin et al. [4] (epsilon
polytype) below 200K, by 23% at 20K and 6% at 50K: the lowest phonon
energies are somewhat too low.
"""

vdos_oclimax = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [5] from the phonopy [1] files of phonondb [2]. Above their
first point (2.25meV) they agree with the phonon density of states of
phonondb, but that point is too high and NCrystal extends the curves below
it as E^2. So the mean squared displacements they give at 293K (Ga {mga},
Se {mse}Aa^2) are about 16% above those of phonopy on the same force
constants, and {rga} (Ga) and {rse} (Se) times those of the Beq measured
by Benazeth et al. (Ga {bga}, Se {bse}Aa^2), which X-ray absorption may
have lowered. So Bragg intensities are {dw1} too low at d=2Aa and {dw2} at
d=1Aa, if the measured values are right. Their heat capacity is above the
one measured by Tyurin et al. [4] (epsilon polytype) below 200K, by 31% at
20K and 8% at 50K.
"""

refs = """
The shapes of the anisotropic displacements (uij) were calculated with
phonopy [1] for 293K from the calculation of [2]: Ga and Se move about
1.5 and 1.7 times more along c than normal to it. Only the shapes are
used, the magnitudes of the displacements follow from the VDOS curves.

References:
 [1]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: phonondb of A. Togo, PBEsol calculation of GaSe (mp-1943), version
      of 2018-04-17, with the same force constants as:
     https://mdr.nims.go.jp/datasets/34b3f880-e8f4-4236-9073-ad313db19812
 [3]: Kosyakov, A. V., Nekrylov, I. N., Brezhnev, N. Yu., Malygina, E. N.
      and Zavrazhnov, A. Yu., "T-x diagram of the Ga-Se system from 48.0
      to 61.5 mol% Se by thermal analysis" (in Russian), Kondensirovannye
      Sredy i Mezhfaznye Granitsy 21 (2019) 519,
      https://doi.org/10.17308/kcmf.2019.21/2363
 [4]: Tyurin, A. V., Gavrichev, K. S., Khoroshilov, A. V. and Zlomanov, V.
      P., "Heat capacity and thermodynamic functions of GaSe from 300 to
      700 K", Inorganic Materials 50 (2014) 233,
      https://doi.org/10.1134/S0020168514030157 (smoothed values, below
      300K from adiabatic calorimetry of the same group, 2004)
{oclimax}"""

ref_oclimax = """\
 [5]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
"""

def uij():
    # uij (CIF convention) of the sites at 293K from phonondb, with the
    # symmetry of the sites (3m: U11=U22=2*U12, U13=U23=0) imposed.
    s = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json'
                      ).read_text() )['sites']
    res = {}
    for el in benazeth:
        u = s[el]['uij']
        u11, u33 = float( f'{u[0]:.4g}' ), float( f'{u[2]:.4g}' )
        res[el] = [ u11, u11, u33, u11 / 2, 0, 0 ]
    return res

def site_list():
    u = uij()
    return [ ( el, 1 / 3, 2 / 3, z, u[el] )
             for el, ( z, _ ) in benazeth.items() ]

def measured_msd():
    # msd (Aa^2) of the Beq of Benazeth et al.
    return { el : b / ( 8 * np.pi**2 ) for el, ( _, b ) in benazeth.items() }

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def phonopy_curves():
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / 'vdos_phonondb.txt', tuple( benazeth ) )

def composer( text ):
    return review.composer( text, cell, spacegroup, site_list() )

def epsilon_sites():
    # The epsilon polytype (P-6m2, two layers per cell) built from the layer
    # of this file: Ga at +-dg and Se at +-ds from the centre of a layer.
    dg = 0.25 - benazeth['Ga'][0]
    ds = 0.75 - benazeth['Se'][0]
    # (one site per pair, the other at -z)
    return [ ( 'Ga', 0, 0, dg ), ( 'Se', 2 / 3, 1 / 3, ds ),
             ( 'Ga', 1 / 3, 2 / 3, 0.5 - dg ), ( 'Se', 0, 0, 0.5 - ds ) ]

def epsilon_difference( curves ):
    # Mean |difference| of the Bragg cross sections (0.5 to 16.5Aa, 293.15K)
    # of epsilon (epsilon_sites, same cell, isotropic) and of this file.
    import NCrystal as NC
    wl = np.linspace( 0.5, 16.5, 4001 )
    beta = review.with_curves( composer( '' ), curves ).load(
        'temp=293.15K;comp=bragg' )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 187 )
    c.set_atomsites( epsilon_sites() )
    c = review.with_curves( c, curves )
    eps = c.load( 'temp=293.15K;comp=bragg' )
    a, b = beta.scatter.xsect( wl = wl ), eps.scatter.xsect( wl = wl )
    return float( np.abs( b - a ).mean() / a.mean() )

def text( vdos, curves ):
    m = review.msd( review.with_curves( composer( '' ), curves ) )
    b = measured_msd()
    c = cell['c']
    zga, zse = benazeth['Ga'][0], benazeth['Se'][0]
    gaga = ( 0.5 - 2 * zga ) * c
    gase = np.hypot( cell['a'] / np.sqrt( 3 ), ( zga - zse + 0.5 ) * c )
    excess = np.mean( [ float( m[el] ) - b[el] for el in b ] )

    def dw( d ):
        # Bragg intensities too low at d by exp(-Q^2 excess of the msd).
        return f'{1 - np.exp( -excess * ( 2 * np.pi / d )**2 ):.0%}'

    return ( structure.format( eps = f'{epsilon_difference( curves ):.0%}',
                               zga = zga, zse = zse, gaga = f'{gaga:.3f}',
                               gase = f'{gase:.3f}' )
             + vdos.format( mga = m['Ga'], mse = m['Se'],
                            rga = f'{float( m["Ga"] ) / b["Ga"]:.2f}',
                            rse = f'{float( m["Se"] ) / b["Se"]:.2f}',
                            bga = f'{b["Ga"]:.4f}', bse = f'{b["Se"]:.4f}',
                            dw1 = dw( 2.0 ), dw2 = dw( 1.0 ) )
             + refs.format( oclimax = ref_oclimax if 'OCLIMAX' in vdos
                            else '' ) )

def main():
    comp = review.with_curves( composer( text( vdos_oclimax, old() ) ),
                               old() )
    matutils.write_ncmat( comp, fn )
    matutils.write_ncmat( comp, fn_oclimax, where = 'output' )
    cur = phonopy_curves()
    matutils.write_ncmat( review.with_curves(
        composer( text( vdos_phonopy, cur ) ), cur ), fn, where = 'output' )

if __name__ == '__main__':
    main()
