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



# Writes Ni_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008476, and the VDOS
# digitised from Fig. 4 of Kresch et al. 2007). Also, for comparisons, in
# output/: the same file with the energies of the VDOS scaled by 1.05, and
# files with the VDOS of the Born-von Karman models of Birgeneau et al. 1964
# and of Kresch et al. 2007 (10K).

import csv
import functools

from ncdataprep import bvk, matutils

fn = 'Ni_sg225.ncmat'

# For comparisons only (output/): the same file with the energies of its VDOS
# scaled by 1.05, so that its msd at 293K fits the B=0.37(1)Aa^2 of Butt et
# al. 1988.
fn_scaled = 'Ni_sg225_vdos_x1.05.ncmat'
scale = 1.05

# For comparisons only (output/): the VDOS of the general fourth-neighbour
# Born-von Karman model (a) of Birgeneau et al. 1964 (Table II, fitted to
# the phonons measured at 296K), mass of their Table III.
fn_bvk = 'Ni_sg225_bvk_birgeneau1964.ncmat'
mass_bvk = 58.71

# For comparisons only (output/): the VDOS of the fifth-neighbour Born-von
# Karman model of Kresch et al. 2007 fitted to the phonon DOS measured at 10K
# (Table II), with the mass of natural Ni (not printed in the paper) and the
# cell at 10K of their Table I.
fn_kresch = 'Ni_sg225_bvk_kresch2007.ncmat'
kresch_temp = '10 K'

header = """
Nickel (Ni, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1728K. It is
ferromagnetic below 631K: magnetic scattering is not included.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008476
   https://www.crystallography.net/cod/9008476.html

That entry (also AMCSD 0011153) has a=3.52387Aa. Entry 9012427 (Jette and
Foote 1935) has 3.5168kX (3.5239Aa) at 25C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012427.html
   https://www.crystallography.net/cod/9013024.html
   https://www.materialsproject.org/materials/mp-23

{vdos}

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [2]: R. J. Corruccini and J. J. Gniewek, "Specific heats and enthalpies
      of technical solids at low temperatures", NBS Monograph 21 (1960),
      https://doi.org/10.6028/NBS.MONO.21
"""

vdos_kresch = """
The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 4 of:

   "Neutron scattering measurements of phonons in nickel at elevated
    temperatures"
   M. Kresch, O. Delaire, R. Stevens, J. Y. Y. Lin and B. Fultz
   Phys. Rev. B 75 (2007) 104301
   https://doi.org/10.1103/PhysRevB.75.104301

a phonon density of states measured by inelastic neutron scattering. The
lines of that figure, at 300 to 1275K (which one was used is not known),
are the density of states measured at 10K with its energies scaled by
0.920 to 0.988 and broadened, not independent fits. The curve is too
soft: its mean squared displacement at 293K, 0.00515Aa^2, is 10%
above the 0.0047(1)Aa^2 measured by diffraction (B=0.37(1)Aa^2 [1]), and its
harmonic heat capacity is 20 to 32% above the measured one less the
electronic part [2] from 10 to 30K, 11% at 50K and 3.8% at 100K (Debye
temperature at 0K 401K, against 440K measured). These are lower bounds, as
the magnetic heat capacity is not removed. With its energies scaled by 1.05
to fit the measured displacement, the heat capacity is 3 to 14% above from
10 to 30K and within 2.3% from 40 to 200K, Bragg cross sections at 293K
would be 3.2% higher at 1Aa wavelength and 1.1% at 2Aa, and total cross
sections change by at most 0.3%.
"""

vdos_bvk = """
The VDOS curve was calculated for NCrystal from the force constants of
the general fourth-neighbour Born-von Karman model fitted to the phonon
dispersion measured by inelastic neutron scattering at 296K, Table II (a)
of:

   "Normal modes of vibration in nickel"
   R. J. Birgeneau, J. Cordes, G. Dolling and A. D. B. Woods
   Phys. Rev. 136 (1964) A1359
   https://doi.org/10.1103/PhysRev.136.A1359

The model reproduces the 94 measured frequencies of their Table I with an
rms deviation of 2.5%. Its mean squared displacement at 293K, 0.00474Aa^2,
agrees with the 0.0047(1)Aa^2 measured by diffraction (B=0.37(1)Aa^2 [1]).
Its Debye temperature at 0K is 449K, against 440K from the measured heat
capacity [2]. Its harmonic heat capacity agrees with the measured one less
the electronic part [2] from 15 to 20K, is 4 to 6% above it from 30 to 70K
(too soft, as the magnetic heat capacity, not removed, adds to the measured
one), within 2.4% from 100 to 260K and 4.2% below at 300K, where thermal
expansion also adds to the measured one.
"""

vdos_kresch_bvk = """
The VDOS curve was calculated for NCrystal from the force constants of
the fifth-neighbour Born-von Karman model fitted to the phonon density of
states measured by inelastic neutron scattering at 10K, Table II of:

   "Neutron scattering measurements of phonons in nickel at elevated
    temperatures"
   M. Kresch, O. Delaire, R. Stevens, J. Y. Y. Lin and B. Fultz
   Phys. Rev. B 75 (2007) 104301
   https://doi.org/10.1103/PhysRevB.75.104301

{numbers}
"""

kresch_numbers = """
Its mean squared displacement at 293K, 0.00466Aa^2, agrees with the
0.0047(1)Aa^2 measured by diffraction (B=0.37(1)Aa^2 [1]). It reproduces
the phonon frequencies measured at 296K by Birgeneau et al. (Phys. Rev.
136 (1964) A1359, 94 points) with an rms deviation of 2.6%. Its Debye
temperature at 0K is 457K, against 440K from the measured heat capacity
[2]. Its harmonic heat capacity is 4% below the measured one less the
electronic part [2] at 15 and 20K, 2.6 to 3.9% above it from 30 to 70K and
1.9% at 100K (too soft, as the magnetic heat capacity, not removed, adds
to the measured one), and 4.3% below at 300K, where thermal expansion also
adds to the measured one.
"""

def kresch_shells( temp = kresch_temp ):
    # Force constant matrices (N/m) of Table II of Kresch et al. 2007 at temp
    # (a column of input/kresch2007_table2.csv), completed by symmetry.
    f = matutils.subdir( 'input' ) / 'kresch2007_table2.csv'
    c = { r['constant'] : float( r[temp] ) for r in csv.DictReader(
        r for r in f.read_text().splitlines() if not r.startswith( '#' ) ) }
    return [ bvk.shell( ( 1, 1, 0 ), xx = c['1xx'], xy = c['1xy'],
                        zz = c['1zz'] ),
             bvk.shell( ( 2, 0, 0 ), xx = c['2xx'], yy = c['2yy'] ),
             bvk.shell( ( 2, 1, 1 ), xx = c['3xx'], xy = c['3xy'],
                        xz = c['3xy'], yy = c['3yy'], yz = c['3yz'] ),
             bvk.shell( ( 2, 2, 0 ), xx = c['4xx'], xy = c['4xy'],
                        zz = c['4zz'] ),
             bvk.shell( ( 3, 1, 0 ), xx = c['5xx'], xy = c['5xy'],
                        yy = c['5yy'], zz = c['5zz'] ) ]

@functools.cache
def kresch_model( temp = kresch_temp, n = 64 ):
    # Mesh energies and weights of Table II at temp on an n^3 mesh (as
    # birgeneau_model), for the mass of natural Ni.
    import NCrystal as NC
    return bvk.mesh_energies( kresch_shells( temp ),
                              NC.atomDB( 'Ni' ).averageMassAMU(), 'fcc', n,
                              n // 8, 4 )

def birgeneau_shells( model = 'general' ):
    # Force constant matrices (N/m) of model (a) ('general') or (b)
    # ('axial') of Birgeneau et al. 1964, from input/birgeneau1964_table2.csv
    # (dyn/cm, matrices as in its header, blanks of (b) from axial
    # symmetry).
    f = matutils.subdir( 'input' ) / 'birgeneau1964_table2.csv'
    rows = csv.DictReader( r for r in f.read_text().splitlines()
                           if not r.startswith( '#' ) )
    c = { r['constant'] : 1e-3 * float( r[f'{model}_dyn_per_cm'] )
          for r in rows if r[f'{model}_dyn_per_cm'] }
    if model == 'axial':
        for n in ( 1, 4 ):
            c[f'gamma{n}'] = c[f'alpha{n}'] - c[f'beta{n}']
        c['gamma3'] = 2 * ( c['alpha3'] - c['beta3'] ) / 3
        c['delta3'] = ( c['alpha3'] - c['beta3'] ) / 3
        c['gamma5'] = ( 9 * c['beta5'] - c['alpha5'] ) / 8
        c['delta5'] = 3 * ( c['alpha5'] - c['beta5'] ) / 8
    out = [ bvk.shell( ( 1, 1, 0 ), xx = c['alpha1'], xy = c['gamma1'],
                       zz = c['beta1'] ),
            bvk.shell( ( 2, 0, 0 ), xx = c['alpha2'], yy = c['beta2'] ),
            bvk.shell( ( 2, 1, 1 ), xx = c['alpha3'], yy = c['beta3'],
                       xy = c['gamma3'], xz = c['gamma3'],
                       yz = c['delta3'] ),
            bvk.shell( ( 2, 2, 0 ), xx = c['alpha4'], xy = c['gamma4'],
                       zz = c['beta4'] ) ]
    if 'alpha5' in c:
        out.append( bvk.shell( ( 3, 1, 0 ), xx = c['alpha5'],
                               yy = c['beta5'], zz = c['gamma5'],
                               xy = c['delta5'] ) )
    return out

@functools.cache
def birgeneau_model( model = 'general', n = 64 ):
    # Mesh energies and weights of the model on an n^3 mesh (64 for sums such
    # as the msd, 192 for the curve of the data file).
    return bvk.mesh_energies( birgeneau_shells( model ), mass_bvk, 'fcc', n,
                              n // 8, 4 )

def scaled( src ):
    import NCrystal as NC
    info = NC.createInfo( str( src ) )
    di = info.dyninfos[0]
    c = NC.NCMATComposer( str( src ) )
    E = di.vdosOrigEgrid()
    c.set_dyninfo_vdos( 'Ni', ( scale * E[0], scale * E[-1] ),
                        di.vdosOrigDensity() )
    return c

def main():
    # Only the header changes: the data lines stay as in the file of
    # NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header.format(
        vdos = vdos_kresch.strip( '\n' ) ) ), fn )
    matutils.write_ncmat( scaled( src ), fn_scaled, where = 'output' )
    import NCrystal as NC
    E, g = bvk.curve( birgeneau_model( 'general', 192 ) )
    c = NC.NCMATComposer()
    h = header.format( vdos = vdos_bvk.strip( '\n' ) )
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( 3.52387, spacegroup = 225 )
    c.set_atomsites( [ ( 'Ni', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Ni', ( E[0], E[-1] ), g )
    matutils.write_ncmat( c, fn_bvk, where = 'output' )
    E, g = bvk.curve( kresch_model( kresch_temp, 192 ) )
    c = NC.NCMATComposer()
    h = header.format( vdos = vdos_kresch_bvk.strip( '\n' ).format(
        numbers = kresch_numbers.strip( '\n' ) ) )
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( 3.52387, spacegroup = 225 )
    c.set_atomsites( [ ( 'Ni', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Ni', ( E[0], E[-1] ), g )
    matutils.write_ncmat( c, fn_kresch, where = 'output' )

if __name__ == '__main__':
    main()
