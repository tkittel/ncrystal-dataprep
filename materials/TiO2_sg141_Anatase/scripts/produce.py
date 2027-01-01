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

# Writes TiO2_sg141_Anatase.ncmat: structure of Horn et al. (1972, COD
# 9008213), VDOS curves of the earlier file, and shapes of the displacements
# (uij) from phonondb (scripts/phonons.py). Also output/TiO2_sg141_Anatase.ncmat
# with the proposed dynamics: the VDOS curves of phonondb.

import numpy as np
from phonons import cell, sites, spacegroup
from scipy.optimize import brentq

from ncdataprep import compare, matutils, review

fn = 'TiO2_sg141_Anatase.ncmat'
CAL = 4.184 # J per defined calorie
fractions = { 'Ti' : 1 / 3, 'O' : 2 / 3 }
hall = 426 # spglib's number of the setting (141:1)

header = """
Anatase (TiO2, titanium dioxide, tetragonal, SG-141 / I4_1/amd)

Anatase is metastable with respect to rutile at all temperatures. On heating
it transforms slowly and irreversibly to rutile, above about 1200K when pure,
and from about 700K with some impurities (NIST-JANAF).

Structure converted from:

   "Refinement of the structure of anatase at several temperatures"
   Horn, M., Schwerdtfeger, C. F. and Meagher, E. P. [Zeitschrift fur
   Kristallographie 136, 1972] (natural crystal from Binntal, Wallis,
   Switzerland, at 25C)
   DOI: https://dx.doi.org/10.1524/zkri.1972.136.3-4.273
   Crystallography Open Database entry 9008213
   https://www.crystallography.net/cod/9008213.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

DYNAMICS
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-390 of phonondb
in the NIMS repository [2]. Only the shapes are used, the magnitudes of the
displacements follow from the VDOS curves. The shape of Ti (U33 above U11,
as measured by neutron diffraction) comes partly from 4 slightly imaginary
modes of that calculation (to -0.23THz): the stable phonons of mp-390 of the
Materials Project give U33 below U11.
"""

refs_common = """\
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
"""

dyn_old = """\
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
start at 9.75meV (Ti) and 12.75meV (O), below which NCrystal extrapolates
them as E^2, and are too soft: the measured entropy [4] implies phonon
energies {sd} higher at 298K, and the mean squared displacements at 293K are
{mti}Aa^2 (Ti) and {mo}Aa^2 (O), while neutron diffraction [5] gives
0.0058(2)Aa^2 and 0.0072(2)Aa^2.

""" + refs_common + """\
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for TiO2 (mp-390) of its version of 2018-04-17. A later version is at:
    https://mdr.nims.go.jp/datasets/a241b2c3-70d6-4e0a-9230-952b44c6acf1
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table O-042,
      https://doi.org/10.18434/T42S31
 [5]: Howard, C. J., Sabine, T. M. and Dickson, F., "Structural and
      thermal parameters for rutile and anatase", Acta Crystallographica B
      47 (1991) 462, https://doi.org/10.1107/S010876819100335X
"""

dyn_new = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-390 in phonondb [2]. They are too soft at low energies:
their harmonic heat capacity is {c0} above the heat capacity measured by
Shomate [3] at 52.5K and {c1} at 295.8K, and the measured entropy [3]
implies phonon energies {sd} higher at 298K. The mean squared
displacements at 293K are {mti}Aa^2 (Ti) and {mo}Aa^2 (O), while neutron
diffraction [4] gives 0.0058(2)Aa^2 and 0.0072(2)Aa^2. From 573 to 1073K
they are {h0} to {h1} higher than those of X-ray diffraction [5].

""" + refs_common + """\
 [2]: Kyoto University database of phonon calculations (phonondb), TiO2
      (mp-390):
    https://mdr.nims.go.jp/datasets/a241b2c3-70d6-4e0a-9230-952b44c6acf1
 [3]: Shomate, C. H., "Heat capacities at low temperatures of titanium
      dioxide (rutile and anatase)", Journal of the American Chemical
      Society 69 (1947) 218, https://doi.org/10.1021/ja01194a008
 [4]: Howard, C. J., Sabine, T. M. and Dickson, F., "Structural and
      thermal parameters for rutile and anatase", Acta Crystallographica B
      47 (1991) 462, https://doi.org/10.1107/S010876819100335X
 [5]: Horn, M., Schwerdtfeger, C. F. and Meagher, E. P., Zeitschrift fur
      Kristallographie 136 (1972) 273, Table 2
"""

compatible = ( 'https://www.crystallography.net/cod/7206075.html',
               'https://www.materialsproject.org/materials/mp-390' )

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = review.phonopy_results()['sites']
    return [ ( lbl, *p, *( [ review.symmetrised_uij(
        ph[lbl]['uij'], p, cell, hall ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    return review.composer( text, cell, spacegroup, site_list( with_uij ) )

def curves():
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / 'vdos_phonondb.txt', fractions )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def rows( name ):
    # Rows (lists of strings) of a CSV table of input/, without the comment
    # lines and the header.
    return [ ln.split( ',' ) for ln in ( matutils.subdir( 'input' ) / name )
             .read_text().splitlines()
             if ln and not ln.startswith( '#' ) ][1:]

def shomate():
    # T (K) and Cp (J/(K mol TiO2)) measured by Shomate 1947 (Table I, the
    # smooth value at 298.16 K left out), and S(298.16 K) with its
    # uncertainty (Table II).
    r = [ x for x in rows( 'shomate1947_table1_anatase.csv' ) if x[2] == '0' ]
    s = rows( 'shomate1947_table2_anatase.csv' )[-1]
    return ( np.array( [ float( x[0] ) for x in r ] ),
             CAL * np.array( [ float( x[1] ) for x in r ] ),
             CAL * float( s[1] ), CAL * float( s[2] ) )

def softening( c, s298 = None ):
    # Phonon energies implied by the measured entropy at 298.15K (Shomate
    # 1947, or s298 per mol of atoms), relative to those of the curves c (as
    # compare.softening).
    s298 = shomate()[2] / 3 if s298 is None else s298
    return brentq( lambda f: review.entropy( c, fractions, 298.15 / ( 1 + f ) )
                   - s298, -0.7, 2.0 )

def cv_shomate( c ):
    # Cv/Cp-1 of the curves c at the first and last points of Shomate 1947.
    T, cp, _, _ = shomate()
    return [ sum( fractions[el] * compare.cv( *compare.full_curve( *v ), t )
                  for el, v in c.items() ) / ( x / 3 ) - 1
             for t, x in ( ( T[0], cp[0] ), ( T[-1], cp[-1] ) ) ]

def horn_dev( comp ):
    # Lowest and highest msd/Ueq-1 of the composer comp against Horn et al.
    # 1972 (Table 2, Ueq = B/(8 pi^2)) from 300C up.
    d = []
    for r in rows( 'horn1972_table2.csv' )[1:]:
        m = review.msd( comp, float( r[0] ) + 273.15 )
        d += [ float( m[el] ) / ( float( r[k] ) / ( 8 * np.pi**2 ) ) - 1
               for el, k in ( ( 'O', 3 ), ( 'Ti', 5 ) ) ]
    return min( d ), max( d )

def text( dyn ):
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).replace( 'DYNAMICS', dyn )

def main():
    jan = review.janaf_entropy( 'O-042', 3, 298.15 )
    for c, dyn, where, s298 in ( ( old(), dyn_old, 'results', jan ),
                                 ( curves(), dyn_new, 'output', None ) ):
        bare = review.with_curves( composer( '' ), c )
        m = review.msd( bare )
        c0, c1 = cv_shomate( c )
        h0, h1 = horn_dev( bare )
        comp = review.with_curves( composer( text( dyn.format(
            mti = m['Ti'], mo = m['O'], c0 = f'{c0:.0%}', c1 = f'{c1:.0%}',
            sd = f'{softening( c, s298 ):.0%}', h0 = f'{h0:.0%}',
            h1 = f'{h1:.0%}' ) ) ), c )
        matutils.write_ncmat( comp, fn, where = where )

if __name__ == '__main__':
    main()

