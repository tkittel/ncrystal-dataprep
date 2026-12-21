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
# of their fit at 80K (Al_sg225_gn80.ncmat), and the file with the curve of
# own DFPT (Al_sg225_dfpt.ncmat, scripts/dft.py).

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
low temperatures: below 20K the heat capacity of this curve is 16% above
the measured one.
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
    egrid, dens = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                      / 'vdos_qe.txt' )
    matutils.write_ncmat( compose( vdos_dft, egrid, dens, **kw ),
                          fn.replace( '.ncmat', '_dfpt.ncmat' ),
                          where = 'output' )

if __name__ == '__main__':
    main()
