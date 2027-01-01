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

# Writes results/Bi_sg166.ncmat: the structure of Cucka and Barrett (1962,
# COD 2310889), the shape of the uij from the refinement of Wei et al. (2019)
# at 298K, and the VDOS curve of the data file as it was (Keinert et al.
# 1992). Also output/: the proposed file (Bi_sg166.ncmat), whose VDOS
# below 3meV is replaced by the Debye limit of the measured heat capacity,
# and for comparisons a Debye model fitted to the displacements measured at
# 298K (Bi_sg166_debye.ncmat) and the VDOS of the fourth-neighbour
# axially symmetric force constant model of Smith (1967) fitted to the
# measured phonons (Bi_sg166_smith.ncmat, scripts/bifc.py).

import functools
import textwrap

import bifc
import numpy as np
from scipy.optimize import brentq

from ncdataprep import compare, matutils, review

fn = 'Bi_sg166.ncmat'
cell = { 'a' : 4.546, 'b' : 4.546, 'c' : 11.862, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
hall = 458   # spglib, R-3m hexagonal axes
z = 0.23389

# Wei et al. 2019, COD 7123352 (298K) and 7123351 (100K): U11 U22 U33 U12 U13
# U23 (Aa^2) of the site at (2/3, 1/3, z'), equivalent to (0, 0, z) by a
# centring translation, so the same uij. U12 = U11/2 by the site symmetry:
# at 298K the CIF has U12 0.00996(6), here 0.009965 so that the relation
# holds with the digits of U11 (symmetrised_uij then keeps the values).
wei_uij = { 298 : ( 0.01993, 0.01993, 0.01684, 0.009965, 0.0, 0.0 ),
            100 : ( 0.00718, 0.00718, 0.00472, 0.00359, 0.0, 0.0 ) }
wei_ueq = { 298 : ( 0.01890, 0.00012 ), 100 : ( 0.00636, 0.00014 ) }

# Low-energy end of the proposed curve: the Debye limit of the measured heat
# capacity (theta0, K) up to e_a, joined linearly to the curve of Keinert et
# al. at e_b (eV). e_a is fitted to the heat capacity of Cetas et al. from 1
# to 30K with e_b fixed (scripts/plots.py prints the fit), e_b barely
# matters (2.4 to 3.4meV change the msd at 298K by less than 0.2%).
theta0 = 120.0
e_a, e_b = 0.0021, 0.0030

def sites():
    return [ ( 'Bi', 0, 0, z, review.symmetrised_uij( wei_uij[298],
                                                     ( 0, 0, z ), cell,
                                                     hall ) ) ]

def keinert():
    # VDOS curve (egrid, density) of the data file as it was.
    return review.old_curves( matutils.subdir( 'input' ) / fn )['Bi']

def debye_limit( E ):
    # Low-energy limit of a VDOS normalised to 1 (per eV), from theta0.
    return 3 * E**2 / ( compare.KB * theta0 )**3

def area( egrid, d ):
    # Area of a VDOS curve as in a data file (E^2 below the grid).
    E = np.linspace( *egrid, len( d ) )
    return d[0] * E[0] / 3 + np.trapezoid( d, E )

def proposed():
    # The curve of Keinert et al. above e_b (scaled to unit area of the
    # whole curve), the Debye limit below e_a, a straight line between.
    eg, d = keinert()
    E = np.linspace( *eg, len( d ) )
    f = np.asarray( d ) / area( eg, d )
    def build( s ):
        fb = s * np.interp( e_b, E, f )
        ramp = debye_limit( e_a ) + ( fb - debye_limit( e_a ) ) * (
            E - e_a ) / ( e_b - e_a )
        return np.where( e_a >= E, debye_limit( E ),
                         np.where( e_b > E, ramp, s * f ) )
    s = brentq( lambda s: area( eg, build( s ) ) - 1, 0.5, 1.5 )
    return eg, [ float( f'{v:.6g}' ) for v in build( s ) ]

def composer( text ):
    return review.composer( text, cell, '166:h', sites() )

def msd( set_dyn, t ):
    c = composer( '' )
    set_dyn( c )
    return c.load( f'temp={t}K;comp=bragg' ).info.atominfos[0].msd

def theta_debye():
    # Debye temperature with the Ueq of Wei et al. at 298K, rounded to 0.1K.
    return round( brentq( lambda th: msd(
        lambda c: c.set_dyninfo_debyetemp( 'Bi', th ), 298 )
                          - wei_ueq[298][0], 60.0, 200.0 ), 1 )

@functools.cache
def smith():
    # VDOS curve of the fourth-neighbour axially symmetric model of Smith.
    return bifc.curve( '4nn' )

header = """
Bismuth (Bi, trigonal, SG-166 / R-3m)

Under usual conditions this phase exists from 0 to the melting point at
544.55K (271.4C [WEI]).

Structure converted from:

   "The crystal structure of Bi and of solid solutions
    of Pb, Sn, Sb and Te in Bi"
   Cucka, P. and Barrett, C.S. [Acta Crystallographica 15, 1962]
   DOI: https://dx.doi.org/10.1107/S0365110X62002297
   Crystallography Open Database entry 2310889
   https://www.crystallography.net/cod/2310889.html
   (room temperature)

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/5000215.html
   https://www.crystallography.net/cod/7123351.html
   https://www.crystallography.net/cod/7123352.html
   https://www.crystallography.net/cod/9008576.html
   https://www.materialsproject.org/materials/mp-23152

DYNAMICS
WRAP The shape of the anisotropic displacements (uij) is from the single
crystal X-ray refinement of [WEI] at 298K (U33/U11 = 0.845). Only the shape
is used, the magnitudes follow from the VDOS curve. Their refinement at 100K
gives 0.657, but there the displacements are three times smaller, so the
same error from the strong absorption (transmission 0.4 to 5%) changes the
shape three times more. The uij change the coherent elastic cross section at
293K by 0.1% rms (0.3% at most), with the shape of 100K by 0.5% (1.5%).

WRAP Bi scatters almost only coherently, but NCrystal treats inelastic
scattering in the incoherent approximation. Below the Bragg cut-off
(7.9Aa), where only inelastic scattering and absorption remain, the total
cross section of polycrystals measured at 300K [HUGHES] is {h300}b from
9.2 to 21.8Aa, against {n300}b from NCrystal, so the calculated inelastic
part is {r300} times the measured one ({r100} at 100K, {r500} at 500K). All
VDOS curves compared, including the force constants of [SMITH] and a Debye
model, give ratios within 10% of each other at 300K (13% at 100K): the
excess comes from the approximation, not from the VDOS. For Bi filters of
cold neutrons, use measured cross sections.

References:
REFERENCES"""

ref_keinert = """\
"Evaluation of coherent and incoherent thermal neutron
 scattering cross-sections for polycrystalline bismuth"
 Keinert, J., Kaefer, S. and Mattes, M., Kerntechnik 57 (1992) 233,
 https://doi.org/10.1515/kern-1992-570412"""

references = {
    'KEINERT' : ref_keinert,
    'CETAS' : """\
"Heat capacities from 1 to 30 K of Zn, Cd, Sn, Bi, and Y"
 Cetas, T. C., Holste, J. C. and Swenson, C. A., Physical Review
 182 (1969) 679, https://doi.org/10.1103/PhysRev.182.679""",
    'WEI' : """\
"From a volatile molecular precursor to twin-free single crystals
 of bismuth", Wei, Z., Dubceac, C., Petrukhina, M. A. and Dikarev,
 E. V., Chemical Communications 55 (2019) 5717,
 https://doi.org/10.1039/C9CC02820J (COD 7123351, 7123352)""",
    'HUGHES' : """\
"Formation of the long-lived Bi-210 isomer", Hughes, D. J. and
 Palevsky, H., Physical Review 92 (1953) 1206,
 https://doi.org/10.1103/PhysRev.92.1206 (EXFOR 12243002, 12243005)""",
    'ANDERSON' : """\
"The heat capacities of bismuth and bismuth trioxide at low
 temperatures", Anderson, C. T., Journal of the American Chemical
 Society 52 (1930) 2720, https://doi.org/10.1021/ja01370a019""",
    'SMITH' : """\
"Lattice dynamics of bismuth", Smith, H. G., Los Alamos Scientific
 Laboratory report LA-3773 (1967), https://doi.org/10.2172/4497956""",
    'YARNELL' : """\
"Phonon dispersion curves in bismuth", Yarnell, J. L., Warren, J. L.,
 Wenzel, R. G. and Koenig, S. H., IBM Journal of Research and
 Development 8 (1964) 234, https://doi.org/10.1147/rd.83.0234""" }

dyn_keinert = """\
WRAP The VDOS curve is that of [KEINERT], an average of the phonon spectra
compiled by W. Kress (Physik Daten 26-1, Fachinformationszentrum Karlsruhe,
1987). Below 2meV it lies above the Debye limit of the measured heat
capacity (Debye temperature 120K at 0K [CETAS]): linear in E from 0.2 to
0.8meV (5.2 to 1.3 times that limit), and 1.8 to 2.0 times the limit from
1.4 to 2meV, so its heat capacity is {c5}% above the measured one at 5K
and {c2}% at 2K, and
the mean squared displacement is {m298}Aa^2 at 298K and {m100}Aa^2 at 100K,
against 0.01890(12) and 0.00636(14)Aa^2 from single crystal X-ray
diffraction [WEI].
"""

dyn_proposed = """\
WRAP The VDOS curve above 3.0meV is that of [KEINERT], an average of the
phonon spectra compiled by W. Kress (Physik Daten 26-1, Fachinformationszentrum
Karlsruhe, 1987). Below 2.1meV it follows the E^2 law of the Debye
temperature at 0K from the heat capacity measured at 1 to 2K (120K [CETAS]),
and a straight line joins the two parts between 2.1 and 3.0meV. The point
2.1meV gives the best fit to the heat capacity measured from 1 to 30K
[CETAS]: {crms}% rms, from {cmin} to {cmax}% (at 1K, where linear
interpolation between the points of the 0.2meV grid adds 4%), against a
stated accuracy of 0.5%. The curve of [KEINERT] alone lies above the E^2
limit below 2meV (linear in E from 0.2 to 0.8meV, 1.8 to 2.0 times the
limit from 1.4 to 2meV), which puts the heat capacity
{c5k}% above the measured one at 5K and the mean squared displacement
{m298k}% above the measured one at 298K. With the E^2 limit, the mean
squared displacement is {m298}Aa^2 at 298K and {m100}Aa^2 at 100K, against
0.01890(12) and 0.00636(14)Aa^2 from single crystal X-ray diffraction
[WEI], which were not used to make the curve. The harmonic heat capacity is
within {amax}% of that measured from 60 to 298K [ANDERSON] (Cp
- Cv is about 1%). The force constant models of [SMITH], fitted to the
phonons measured along the trigonal axis [YARNELL], are 13 to 15% (rms)
from the phonons measured in all three directions (14 to 19% in the two
other directions), with mean squared displacements 29 to 34% above the
measured ones.
"""

dyn_debye = """\
WRAP The Debye temperature of {theta}K is fitted to the mean squared
displacement measured at 298K by single crystal X-ray diffraction [WEI]
(0.01890(12)Aa^2). At 100K it gives {m100}Aa^2 (measured 0.00636(14)Aa^2).
The Debye temperature from the heat capacity measured from 1 to 2K is
120K [CETAS], so the heat capacity of this model is {c2}% above the
measured one at 2K.
"""

dyn_smith = """\
WRAP The VDOS curve was calculated for NCrystal from the fourth-neighbour
axially symmetric force constant model of [SMITH] (Table 13), fitted to the
phonons measured along the trigonal axis [YARNELL], on a 48^3 mesh
in histogram bins of 0.1meV, from 1meV. Its phonon energies are {rms}%
(rms) from those measured along the trigonal axis and the two directions
in the basal plane at 75K [SMITH, YARNELL], up to 39% too low for the
longitudinal acoustic branch along the binary axis. The mean squared
displacement is {m298}Aa^2 at 298K, against 0.01890(12)Aa^2 measured
[WEI], and the heat capacity is {c4}% above the measured one at 4K [CETAS].
"""

def text( dyn, **kw ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation, paragraphs starting with WRAP refilled.
    t = header.replace( 'DYNAMICS', dyn )
    t = t.replace( '[SMITH, YARNELL]', '[SMITH] [YARNELL]' )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'     {x}' for x in lines[1:] ) ]
    t = t.replace( '] [', ',' ).replace( 'REFERENCES', '\n'.join( refs ) )
    out = [ textwrap.fill( ' '.join( par[5:].split() ), 76 )
            if par.startswith( 'WRAP ' ) else par
            for par in t.format( **kw ).split( '\n\n' ) ]
    return '\n\n'.join( out )

# Numbers quoted in the headers (printed by scripts/plots.py): total cross
# sections below the Bragg cut-off (measured and calculated at 300K, and
# the ratio of the inelastic parts at 300, 100 and 500K), heat capacities
# against the measured ones (%), msd (Aa^2) at 298 and 100K.
quoted = {
    'xs' : { 'h300' : '0.54 to 0.98' },
    'keinert' : { 'n300' : '0.79 to 1.42', 'r300' : '2.0', 'r100' : '1.7',
                  'r500' : '1.9', 'c5' : '32', 'c2' : '87',
                  'm298' : '0.0223', 'm100' : '0.0076' },
    'proposed' : { 'n300' : '0.76 to 1.40', 'r300' : '2.0', 'r100' : '1.6',
                   'r500' : '1.8', 'crms' : '2.2', 'cmin' : '-3.6',
                   'cmax' : '+7.8', 'c5k' : '32', 'm298k' : '18',
                   'm298' : '0.0186',
                   'm100' : '0.0064', 'amax' : '4' },
    'debye' : { 'n300' : '0.79 to 1.47', 'r300' : '2.1', 'r100' : '1.8',
                'r500' : '2.0', 'm100' : '0.0065', 'c2' : '46' },
    'smith' : { 'n300' : '0.83 to 1.48', 'r300' : '2.2', 'r100' : '1.9',
                'r500' : '2.0', 'rms' : '12.7', 'm298' : '0.0239',
                'c4' : '61' } }

def write( dyn, name, where, set_dyn, **kw ):
    c = composer( text( dyn, **quoted['xs'], **kw ) )
    set_dyn( c )
    matutils.write_ncmat( c, name, where = where )

def vdos( curve ):
    return lambda c: c.set_dyninfo_vdos( 'Bi', *curve )

def main():
    write( dyn_keinert, fn, 'results', vdos( keinert() ),
           **quoted['keinert'] )
    write( dyn_proposed, fn, 'output', vdos( proposed() ),
           **quoted['proposed'] )
    th = theta_debye()
    write( dyn_debye, fn.replace( '.ncmat', '_debye.ncmat' ), 'output',
           lambda c: c.set_dyninfo_debyetemp( 'Bi', th ), theta = th,
           **quoted['debye'] )
    write( dyn_smith, fn.replace( '.ncmat', '_smith.ncmat' ), 'output',
           vdos( smith() ), **quoted['smith'] )

if __name__ == '__main__':
    main()
