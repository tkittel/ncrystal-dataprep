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


# Writes results/Al_sg225.ncmat: structure of Wyckoff (1963, COD 9008460)
# and the VDOS curve of the file in NCrystal 4.4.6 (digitised, Togo and
# Tanaka 2015). Also, for comparisons, in output/: the proposed file
# (Al_sg225.ncmat), with the VDOS of the force constants fitted to the
# dispersion measured at 300K by Gilat and Nicklow 1966, the file with that
# of their fit at 80K (Al_sg225_gn80.ncmat), the file with that of the force
# constants Kresch et al. 2008 fitted at 300K (Al_sg225_kresch300.ncmat),
# and the file with the curve of own DFPT (Al_sg225_dfpt.ncmat,
# scripts/dft.py).

import csv
import functools
import json

import bvk
import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'Al_sg225.ncmat'
mass = 26.9815

header = """
Aluminium (Al, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 933K.

Structure converted from:

   "Second edition. Interscience Publishers,
    New York, Cubic closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008460
   https://www.crystallography.net/cod/9008460.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012428.html
   https://www.crystallography.net/cod/9011602.html
   https://www.crystallography.net/cod/9012002.html
   https://www.materialsproject.org/materials/mp-134

{vdos}"""

vdos_digitised = """
The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 1 of:

   "First principles phonon calculations in materials science"
   A. Togo and I. Tanaka, Scripta Materialia 108 (2015) 1-5
   https://doi.org/10.1016/j.scriptamat.2015.07.021

It agrees with a DFPT calculation made for NCrystal (Quantum ESPRESSO
{qe}, PBE): the mean squared displacement at 293K differs by 3%.
"""

vdos_dft = """
The VDOS curve was calculated for NCrystal with Density Functional
Perturbation Theory (DFPT) as implemented in Quantum ESPRESSO {qe}, with
the PBE functional and an SG15 norm-conserving pseudopotential (80 Ry
cutoff), for the relaxed cell (a={arel}Aa), with a {k} k-point mesh and
force constants from a {q} q-point grid.
"""

vdos_gilat = """
The VDOS curve was calculated for NCrystal from the force constants of
the 8-neighbour Born-von Karman model fitted to the phonon dispersion
measured at 300K, Table I of:

   "Normal Vibrations in Aluminum and Derived Thermodynamic Properties"
   G. Gilat and R. M. Nicklow, Phys. Rev. 143 (1966) 487
   https://doi.org/10.1103/PhysRev.143.487

It describes the phonons at room temperature: the mean squared
displacement at 293K (0.0109Aa^2) agrees with the measured Debye-Waller
factor, B=0.86(1)Aa^2 (N. M. Butt et al., Acta Cryst. A44 (1988) 396,
https://doi.org/10.1107/S0108767387011929). The phonons are stiffer at
low temperatures: below 21K the heat capacity of this curve is 15 to 19%
above the measured one. Above room temperature the measured mean squared
displacement rises faster than that of any fixed VDOS curve (anharmonicity
and thermal expansion): this curve is 11% below it at 485K and 32% below
it at 863K (D. L. McDonald, Acta Cryst. 23 (1967) 185,
https://doi.org/10.1107/S0365110X67002439), so it underestimates the
Debye-Waller damping of Bragg scattering at high temperatures.
"""

vdos_gilat80 = """
The VDOS curve was calculated for NCrystal from the force constants of
the 8-neighbour Born-von Karman model fitted to the phonon dispersion
measured at 80K, Table I of:

   "Normal Vibrations in Aluminum and Derived Thermodynamic Properties"
   G. Gilat and R. M. Nicklow, Phys. Rev. 143 (1966) 487
   https://doi.org/10.1103/PhysRev.143.487

It describes the phonons at low temperatures: below 20K its heat capacity
is within 2% of the measured one. At room temperature the phonons are
softer: the mean squared displacement at 293K (0.0101Aa^2) is 7%
below the one of the measured Debye-Waller factor, B=0.86(1)Aa^2
(N. M. Butt et al., Acta Cryst. A44 (1988) 396,
https://doi.org/10.1107/S0108767387011929).
"""

vdos_kresch = """
The VDOS curve was calculated for NCrystal from the force constants of
the 8-neighbour Born-von Karman model fitted to the phonon density of
states measured by inelastic neutron scattering at 300K, Table II of:

   "Phonons in aluminum at high temperatures studied by inelastic neutron
    scattering"
   M. Kresch, M. Lucas, O. Delaire, J. Y. Y. Lin and B. Fultz, Phys. Rev.
   B 77 (2008) 024301
   https://doi.org/10.1103/PhysRevB.77.024301

It describes the phonons at room temperature: the mean squared
displacement at 293K (0.0107Aa^2) is 2% below the one of the measured
Debye-Waller factor, B=0.86(1)Aa^2 (N. M. Butt et al., Acta Cryst. A44
(1988) 396, https://doi.org/10.1107/S0108767387011929). The phonons are
stiffer at low temperatures: below 21K the heat capacity of this curve is
1 to 7% above the measured one.
"""

# M. Kresch et al., Phys. Rev. B 77 (2008) 024301, Table II: force constants
# (N/m) of Born-von Karman models fitted to the phonon DOS measured at 10,
# 150, 300, 525 and 775K, in the order 1xx 1xy 1zz 2xx 2yy 3xx 3xy 3yy 3yz
# 4xx 4xy 4zz 5xx 5xy 5yy 5zz 6xx 6xy 7xx 7xy 7xz 7yy 7yz 7zz 8xx 8yy
# (neighbours (110), (200), (211), (220), (310), (222), (321), (400) in units
# a/2). Shells 4 to 8 are the same at 10, 150 and 300K, and not used at 525
# and 775K.
kresch_far = [ 0.273, -0.051, 0.324, 0.469, 0.090, 0.229, 0.199, 0.144,
               -0.110, -0.061, 0.032, 0.016, -0.088, 0.011, -0.105, -0.536,
               -0.117 ]
kresch = { 10 : [ 10.112, 11.148, -1.356, 2.454, -0.532, -0.634, -0.185,
                  -0.298, -0.149, *kresch_far ],
           150 : [ 9.708, 10.697, -1.201, 2.408, -0.508, -0.636, -0.301,
                   -0.183, -0.147, *kresch_far ],
           300 : [ 9.708, 10.378, -2.059, 2.224, -0.367, -0.635, -0.294,
                   -0.181, -0.148, *kresch_far ],
           525 : [ 10.542, 9.232, -3.370, 1.972, -0.148, -0.707, -0.301,
                   -0.225, -0.151, *[ 0.0 ] * 17 ],
           775 : [ 10.112, 8.970, -3.463, 1.956, -0.144, -0.706, -0.299,
                   -0.222, -0.151, *[ 0.0 ] * 17 ] }

def kresch_shells( t ):
    # Force constant matrices (N/m) of the model of Kresch et al. at t (K).
    c = kresch[t]
    return [ bvk.shell( ( 1, 1, 0 ), xx = c[0], xy = c[1], zz = c[2] ),
             bvk.shell( ( 2, 0, 0 ), xx = c[3], yy = c[4] ),
             bvk.shell( ( 2, 1, 1 ), xx = c[5], xy = c[6], yy = c[7],
                        yz = c[8] ),
             bvk.shell( ( 2, 2, 0 ), xx = c[9], xy = c[10], zz = c[11] ),
             bvk.shell( ( 3, 1, 0 ), xx = c[12], xy = c[13], yy = c[14],
                        zz = c[15] ),
             bvk.shell( ( 2, 2, 2 ), xx = c[16], xy = c[17] ),
             bvk.shell( ( 3, 2, 1 ), xx = c[18], xy = c[19], xz = c[20],
                        yy = c[21], yz = c[22], zz = c[23] ),
             bvk.shell( ( 4, 0, 0 ), xx = c[24], yy = c[25] ) ]

@functools.cache
def kresch_model( t, n = 64 ):
    # Mesh energies and weights of the model of Kresch et al. at t (K), on an
    # n^3 mesh (as gilat_model).
    return bvk.mesh_energies( kresch_shells( t ), mass, 'fcc', n, n // 8, 4 )

def gilat_shells( t ):
    # Force constant matrices (N/m) of the model of Gilat and Nicklow at t
    # (80 or 300K), from input/gilat1966_table1.csv (dyn/cm, components in
    # the notation of their Eq. 1).
    comp = { 'alpha1' : 'xx', 'alpha2' : 'yy', 'alpha3' : 'zz',
             'beta1' : 'yz', 'beta2' : 'xz', 'beta3' : 'xy' }
    f = matutils.subdir( 'input' ) / 'gilat1966_table1.csv'
    rows = csv.DictReader( r for r in f.read_text().splitlines()
                           if not r.startswith( '#' ) )
    out = {}
    for r in rows:
        out.setdefault( r['neighbour'], {} )[comp[r['component']]] = (
            1e-3 * float( r[f'fc_{t}K'] ) )
    return [ bvk.shell( tuple( int( x ) for x in n ), **c )
             for n, c in out.items() ]

@functools.cache
def gilat_model( t, n = 64 ):
    # Mesh energies and weights of the model of Gilat and Nicklow at t, on an
    # n^3 mesh (64 is enough for sums such as the msd, the curves of the data
    # files use 192 against the noise of the histogram).
    return bvk.mesh_energies( gilat_shells( t ), mass, 'fcc', n, n // 8, 4 )

def compose( vdos_text, egrid, dens, **kw ):
    c = NC.NCMATComposer()
    h = header.format( vdos = vdos_text.strip( '\n' ).format( **kw ) )
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( 4.04958, spacegroup = 225 )
    c.set_atomsites( [ ( 'Al', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Al', egrid, dens )
    return c

def main():
    dft = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                      .read_text() )['dft']
    kw = { 'qe' : dft['code'].split()[-1],
           'arel' : f"{dft['a_relaxed_aa']:.4f}",
           'k' : 'x'.join( map( str, dft['kgrid'] ) ),
           'q' : 'x'.join( map( str, dft['qgrid'] ) ) }
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = info.dyninfos[0]
    matutils.write_ncmat( compose( vdos_digitised, di.vdosOrigEgrid(),
                                   list( di.vdosOrigDensity() ), **kw ), fn )
    E, g = bvk.curve( gilat_model( 300, 192 ) )
    matutils.write_ncmat( compose( vdos_gilat, ( E[0], E[-1] ), g ), fn,
                          where = 'output' )
    E, g = bvk.curve( gilat_model( 80, 192 ) )
    matutils.write_ncmat( compose( vdos_gilat80, ( E[0], E[-1] ), g ),
                          fn.replace( '.ncmat', '_gn80.ncmat' ),
                          where = 'output' )
    E, g = bvk.curve( kresch_model( 300, 192 ) )
    matutils.write_ncmat( compose( vdos_kresch, ( E[0], E[-1] ), g ),
                          fn.replace( '.ncmat', '_kresch300.ncmat' ),
                          where = 'output' )
    egrid, dens = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                      / 'vdos_qe.txt' )
    matutils.write_ncmat( compose( vdos_dft, egrid, dens, **kw ),
                          fn.replace( '.ncmat', '_dfpt.ncmat' ),
                          where = 'output' )

if __name__ == '__main__':
    main()
