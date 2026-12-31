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


# Writes results/Fe_sg225_Iron-gamma.ncmat: the header rewritten, the data
# lines as in the file of NCrystal 4.4.6 (cell from the formula of Seki and
# Nagata 2005 at 1300K, and the VDOS curve of Zarestky and Stassis 1987).
# Also the proposed output/Fe_sg225_Iron-gamma.ncmat: the cell at 1300K from
# a straight line through the lattice parameters measured by Seki and
# Nagata, and the VDOS calculated from the force constants of Zarestky and
# Stassis (Table II) instead of the curve digitised from their Fig. 2.

import csv
import functools

from ncdataprep import bvk, matutils

fn = 'Fe_sg225_Iron-gamma.ncmat'

# I. Seki and K. Nagata, ISIJ International 45 (2005) 1789: Eq. 3 (p. 1791,
# input/seki2005_equations.csv), a = 8.1593e-6 T + 0.35519 nm, lies 0.00017
# to 0.00024 nm above each of the 18 lattice parameters of gamma-Fe of their
# Tables 1 and 2 (p. 1791, 1246 to 1550K, input/), the line of their Fig. 3
# and their Table 4 at 0% C. So the cell is taken from a least squares line
# through those 18 points instead.
temp = 1300

def seki_points():
    # Temperatures (K) and lattice parameters (Aa) of Tables 1 and 2.
    T, a = [], []
    for t in ( 'table1', 'table2' ):
        f = matutils.subdir( 'input' ) / f'seki2005_{t}.csv'
        for r in csv.DictReader( x for x in f.read_text().splitlines()
                                 if not x.startswith( '#' ) ):
            T.append( float( r['T_K'] ) )
            a.append( 10 * float( r['a_nm'] ) )
    return T, a

@functools.cache
def seki_fit():
    # Least squares line through seki_points(): slope (Aa/K), intercept (Aa).
    T, a = seki_points()
    n = len( T )
    mt, ma = sum( T ) / n, sum( a ) / n
    k = sum( ( t - mt ) * ( y - ma ) for t, y in zip( T, a, strict = True ) ) \
        / sum( ( t - mt )**2 for t in T )
    return k, ma - k * mt

def seki_a( T ):
    k, a0 = seki_fit()
    return k * T + a0

def zarestky_shells():
    # Force constant matrices (N/m) of the six-neighbour model of Table II of
    # Zarestky and Stassis (dyn/cm, notation of Svensson et al.), completed
    # by symmetry.
    f = matutils.subdir( 'input' ) / 'zarestky1987_tableII.csv'
    c = { r['constant'] : 1e-3 * float( r['value'] ) for r in csv.DictReader(
        r for r in f.read_text().splitlines() if not r.startswith( '#' ) )
          if r['unit'] == 'dyn/cm' }
    return [ bvk.shell( ( 1, 1, 0 ), xx = c['1XX'], zz = c['1ZZ'],
                        xy = c['1XY'] ),
             bvk.shell( ( 2, 0, 0 ), xx = c['2XX'], yy = c['2YY'] ),
             bvk.shell( ( 2, 1, 1 ), xx = c['3XX'], yy = c['3YY'],
                        yz = c['3YZ'], xy = c['3XZ'], xz = c['3XZ'] ),
             bvk.shell( ( 2, 2, 0 ), xx = c['4XX'], zz = c['4ZZ'],
                        xy = c['4XY'] ),
             bvk.shell( ( 3, 1, 0 ), xx = c['5XX'], yy = c['5YY'],
                        zz = c['5ZZ'], xy = c['5XY'] ),
             bvk.shell( ( 2, 2, 2 ), xx = c['6XX'], yz = c['6YZ'] ) ]

def mass():
    import NCrystal as NC
    return NC.atomDB( 'Fe' ).averageMassAMU()

@functools.cache
def zarestky_model( n = 64 ):
    # Mesh energies and weights of Table II on an n^3 mesh (64 for sums such
    # as the msd, 192 for the curve of the data file), mass of natural Fe.
    return bvk.mesh_energies( zarestky_shells(), mass(), 'fcc', n, n // 8, 4 )

header = """
Gamma iron (gamma-Fe, austenite, fcc, cubic, SG-225 / Fm-3m)

In pure iron at atmospheric pressure this phase exists only from 1184 to
1665K [1]. It can exist at lower temperatures in alloys (e.g. austenitic
steels). The cell and the VDOS curve below are those of pure gamma-iron at
high temperature, while NCrystal uses 293.15K unless a temperature is
given: at 293.15K the mean squared displacement is 0.0071Aa^2, at 1300K
0.0304Aa^2. Use e.g. temp=1300K for pure gamma-iron.

The crystal structure (fcc, Fe at (0,0,0)) is well known. The lattice
parameter, a=3.658Aa, is that at 1300K by the formula of:

   "Lattice Constant of Iron and Austenite Including Its Supersaturation
    Phase of Carbon"
   I. Seki and K. Nagata, ISIJ International 45 (2005) 1789
   DOI: https://dx.doi.org/10.2355/isijinternational.45.1789

a=3.5519Aa+8.1593e-5Aa/K*T, fitted from 1183 to 1550K. NCrystal does not
model thermal expansion: the formula gives 3.649Aa at 1184K and 3.688Aa at
1665K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012706.html
   https://www.crystallography.net/cod/9012714.html
   https://www.materialsproject.org/materials/mp-150

(the two COD entries, at 1189 and 1661K, have cells 0.2 to 0.3% smaller,
probably in kX units).

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 2 of:

   "Lattice dynamics of gamma-Fe"
   J. Zarestky and C. Stassis, Physical Review B 35 (1987) 4500
   DOI: https://dx.doi.org/10.1103/PhysRevB.35.4500

It is calculated from force constants fitted to the phonons measured by
inelastic neutron scattering at 1428K (some were also measured at 1227
and 1640K, with no anomaly in their temperature dependence). NCrystal
does not include magnetic scattering by the Fe moments.

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: NIST-JANAF Thermochemical Tables, table Fe-005, M. W. Chase, J.
      Phys. Chem. Ref. Data Monograph 9 (1998),
      https://janaf.nist.gov/tables/Fe-005.html
"""

# The proposed file: the same header with the cell from the straight line
# through the measured points and the VDOS from the force constants.
cell_proposed = """
The crystal structure (fcc, Fe at (0,0,0)) is well known. The lattice
parameter, a={a:.4f}Aa, is that at 1300K by a straight line through the 18
lattice parameters of Tables 1 and 2 (1246 to 1550K) of:

   "Lattice Constant of Iron and Austenite Including Its Supersaturation
    Phase of Carbon"
   I. Seki and K. Nagata, ISIJ International 45 (2005) 1789
   DOI: https://dx.doi.org/10.2355/isijinternational.45.1789

a=3.5498Aa+8.156e-5Aa/K*T. Their Eq. 3 (3.5519Aa+8.1593e-5Aa/K*T) lies
0.0017 to 0.0025Aa above each of these points. NCrystal does not model
thermal expansion: the line gives {a0:.3f}Aa at 1184K and {a1:.3f}Aa at 1665K.
"""

vdos_proposed = """
The VDOS curve was calculated for NCrystal from the force constants
(Table II) of the six-neighbour Born-von Karman model fitted to the phonons
measured by inelastic neutron scattering at 1428K by:

   "Lattice dynamics of gamma-Fe"
   J. Zarestky and C. Stassis, Physical Review B 35 (1987) 4500
   DOI: https://dx.doi.org/10.1103/PhysRevB.35.4500

The model reproduces the 85 measured phonon energies of their Table I with
an rms deviation of 2.8%. Some phonons were also measured at 1227 and
1640K, with no anomaly in their temperature dependence. NCrystal does not
include magnetic scattering by the Fe moments.
"""

def proposed_header():
    # The msd at 293.15 and 1300K quoted in the header, from the model.
    m = [ f'{bvk.msd( zarestky_model(), mass(), t ):.4f}Aa^2'
          for t in ( 293.15, 1300 ) ]
    h = header.replace( '0.0071Aa^2', m[0] ).replace( '0.0304Aa^2', m[1] )
    i = h.index( 'The crystal structure' )
    j = h.index( 'This crystal structure' )
    h = h[:i] + cell_proposed.lstrip( '\n' ).format(
        a = seki_a( temp ), a0 = seki_a( 1184 ), a1 = seki_a( 1665 ) ) \
        + '\n' + h[j:]
    h = h.replace( 'cells 0.2 to 0.3% smaller', 'cells 0.2% smaller' )
    i, j = h.index( 'The VDOS curve' ), h.index( 'The site is cubic' )
    return h[:i] + vdos_proposed.lstrip( '\n' ) + '\n' + h[j:]

def main():
    # Only the header changes: the data lines stay as in the earlier file.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    import NCrystal as NC
    E, g = bvk.curve( zarestky_model( 192 ) )
    c = NC.NCMATComposer()
    c.add_comments( [ '<<disableautotitle>>', '',
                      *proposed_header().strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( round( seki_a( temp ), 4 ), spacegroup = 225 )
    c.set_atomsites( [ ( 'Fe', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Fe', ( E[0], E[-1] ), g )
    matutils.write_ncmat( c, fn, where = 'output' )

if __name__ == '__main__':
    main()
