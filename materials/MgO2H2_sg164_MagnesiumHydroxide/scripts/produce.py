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

# The data file: structure of Catti et al. 1995 (COD 9006330) with the uij of
# H (Mg and O were refined isotropically), and the VDOS curves of the earlier
# file (all phonon calculations found for Mg(OH)2 are unstable, so no
# replacement is proposed). Also data files with the phonondb curves, for
# comparisons only.

from ncdataprep import matutils, review

fn = 'MgO2H2_sg164_MagnesiumHydroxide.ncmat'
fractions = { 'Mg' : 1 / 5, 'O' : 2 / 5, 'H' : 2 / 5 }
hall = 456 # spglib's number of the setting
cell = { 'a' : 3.14979, 'b' : 3.14979, 'c' : 4.7702, 'alpha' : 90,
         'beta' : 90, 'gamma' : 120 }
spacegroup = 164
# Sites and uij (U11 U22 U33 U12 U13 U23) of COD 9006330:
sites = { 'Mg' : ( ( 0, 0, 0 ), None ),
          'O' : ( ( 1/3, 2/3, 0.2203 ), None ),
          'H' : ( ( 1/3, 2/3, 0.413 ),
                  ( 0.04192, 0.04192, 0.01039, 0.02096, 0, 0 ) ) }

header = """
Magnesium hydroxide, Mg(OH)2 (brucite, trigonal, SG-164 / P-3m1)

Under usual conditions this phase exists from 0K until it decomposes into MgO
and water vapour, at about {tdec}K under 1 bar of water vapour (NIST-JANAF),
and at lower temperatures under lower water vapour pressures.

Structure converted from:

   "Static compression and H disorder in brucite, Mg(OH)2, to 11 GPa: a
    powder neutron diffraction study" (at ambient pressure)
   Catti, M., Ferraris, G., Hull, S. and Pavese, A. [Physics and Chemistry
   of Minerals 22, 1995]
   DOI: https://dx.doi.org/10.1007/BF00202300
   Crystallography Open Database entry 9006330
   https://www.crystallography.net/cod/9006330.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The anisotropic displacements (uij) of H are those measured [4]. Only their
shape is used, the magnitude of the displacements follows from the VDOS
curves. Mg and O were refined with isotropic displacements, so no uij are
given for them.

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. The
phonon calculations available for this material are unstable (they have
imaginary modes), and these curves are too soft: they start at 11meV, below
which NCrystal extrapolates them as E^2, the measured entropy [5] implies
phonon energies {sd} higher at 298K, and the mean squared displacements at
293K are {mh}Aa^2 (H), {mo}Aa^2 (O) and {mmg}Aa^2 (Mg), while neutron
diffraction [4] gives 0.0314Aa^2 (H, Ueq), 0.0053Aa^2 (O) and 0.0055Aa^2
(Mg).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Mg(OH)2 (mp-30247) of its version of 2015-11-24. A later version
      is at:
    https://mdr.nims.go.jp/datasets/0cd371ad-3813-43ea-ba14-8aae0c0872b0
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Catti, M. et al., Physics and Chemistry of Minerals 22 (1995) 200,
      https://doi.org/10.1007/BF00202300
 [5]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), tables H-057, Mg-008
      and H-064, https://doi.org/10.18434/T42S31
"""

compatible = ( 'https://www.crystallography.net/cod/1000054.html',
               'https://www.materialsproject.org/materials/mp-30247' )

def site_list():
    # (element, x, y, z[, uij]) of the sites.
    return [ ( lbl, *p, *( [ review.symmetrised_uij( u, p, cell, hall ) ]
                           if u else [] ) )
             for lbl, ( p, u ) in sites.items() ]

def composer( text ):
    return review.composer( text, cell, spacegroup, site_list() )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def softening( c, t = 298.15 ):
    # Phonon energies implied by the NIST-JANAF entropy at t, relative to
    # those of the curves c (mean change of ln E).
    return ( review.entropy( c, fractions, t )
             - review.janaf_entropy( 'H-057', 5, t ) ) / 8.314462618 / 3

def tdec():
    return review.decomposition_temperature( 'H-057', ( 'Mg-008', 'H-064' ) )

def text():
    m = review.msd( review.with_curves( composer( '' ), old() ) )
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).format(
            tdec = f'{tdec():.0f}'[:-1] + '0', sd = f'{softening( old() ):.0%}',
            mh = m['H'], mo = m['O'], mmg = m['Mg'] )

def main():
    matutils.write_ncmat( review.with_curves( composer( text() ), old() ),
                          fn )
    for key in ( 'phonondb', 'c2' ):
        matutils.write_ncmat( review.with_curves( composer(
            f'Comparison only: VDOS curves of output/vdos_{key}.txt.' ),
                                                  review.ncmat_curves(
            matutils.subdir( 'output' ) / f'vdos_{key}.txt', fractions ) ),
                              fn.replace( '.ncmat', f'_{key}.ncmat' ),
                              where = 'output' )

if __name__ == '__main__':
    main()
