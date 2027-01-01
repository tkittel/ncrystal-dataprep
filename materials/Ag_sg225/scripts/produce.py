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


# Writes results/Ag_sg225.ncmat: the header rewritten, the data lines as in
# the file of NCrystal 4.4.6 (cell of Wyckoff 1963, COD 9008459, and the VDOS
# curve of Hart et al. 2017). Also the proposed data file output/Ag_sg225.ncmat
# (the same cell): the VDOS of the fourth neighbour Born-von Karman model of
# silver at 296 K of Kamitakahara and Brockhouse 1969, computed here (a new
# VDOS is a decision for the maintainer, see docs/process.md). The eighth
# neighbour model of Table 5 of Dutton et al. 1972 is compared in plots.py.

import csv
import functools

from ncdataprep import bvk, matutils

fn = 'Ag_sg225.ncmat'
mass = 107.87

header = """
Silver (Ag, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1235K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, Cubic closest
    packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008459
   https://www.crystallography.net/cod/9008459.html

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-124

The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 6 of:

   "Revisiting the revised Ag-Pt phase diagram"
   G. L. W. Hart, L. J. Nelson, R. R. Vanfleet, B. J. Campbell, M. H. F.
   Sluiter, J. H. Neethling, E. J. Olivier, S. Allies, C. I. Lang, B.
   Meredig and C. Wolverton, Acta Materialia 124 (2017) 325
   DOI: https://dx.doi.org/10.1016/j.actamat.2016.10.053

It is a calculation at 0K (density functional theory, PBE functional),
at a=4.1594Aa, 1.8% above the measured cell. Its phonon energies are too
low: by the heat capacities and entropies evaluated in [1], by 9.6% at
50K and 7 to 9% from 100 to 298K, and its harmonic heat capacity exceeds
the measured one by 27 to 34% from 5 to 25K and by 11% at 50K. Its mean
squared displacement at 293K, 0.0109Aa^2, is 9% above that of the
measured Debye-Waller factor, B=0.79(2)Aa^2 [2] (0.0100(3)Aa^2). With its
energies scaled by 1.072 to fit the entropy at 298K it gives 0.0095Aa^2,
and Bragg cross sections at 293K 15%, 12% and 9% higher at 0.5, 0.8 and
1Aa wavelength. Total cross sections change by less than 0.1% (absorption
dominates).

The site is cubic (m-3m), so its displacements are isotropic (no uij).

NCrystal models absorption as proportional to 1/v: the resonance of Ag-109
at 5.19eV, which raises the measured total cross section by up to 5% at
0.1 to 0.3eV and by 10 to 20% at 0.6 to 1eV, is not included.

References:
 [1]: G. T. Furukawa, W. G. Saba and M. L. Reilly, "Critical analysis of
      the heat-capacity data of the literature and evaluation of
      thermodynamic properties of copper, silver, and gold from 0 to 300
      K", NSRDS-NBS 18 (1968), https://doi.org/10.6028/NBS.NSRDS.18
 [2]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

vdos_bvk = """
The VDOS curve was calculated for NCrystal from the force constants of the
fourth neighbour Born-von Karman model of silver (Table 1) of:

   "Crystal dynamics of silver"
   W. A. Kamitakahara and B. N. Brockhouse
   Phys. Lett. A 29 (1969) 639
   https://doi.org/10.1016/0375-9601(69)91142-6

fitted there to the phonons they measured by neutron spectrometry at 296K.
It fits the phonons measured at room temperature by Drexel (Z. Physik 255
(1972) 281) with an rms deviation of 0.15THz. Against the heat capacities
evaluated in [1], its harmonic heat capacity is 2 to 8% too high from 5
to 30K (phonons at room temperature are softer than at low temperature),
and its entropy is 0.2% high at 298K.

Near q=0 the fit is stiffer than silver at room temperature: its shear
constants C44=51.7GPa and (C11-C12)/2=16.5GPa are 12% and 9% above the
adiabatic elastic constants at 300K (46.1 and 15.2GPa, Neighbours and
Alers, Phys. Rev. 111 (1958) 707), close to those at 0K (51.1 and
17.1GPa), while its C11=124.8GPa is 5% below that at 0K. So its Debye
temperature at 0K, 225.7K, agrees with the calorimetric 226.6K in part by
chance. Modes below 6meV give 28% of its mean squared displacement at
293K: with their energies 5% lower it would be 3% higher.

That displacement, 0.0090Aa^2, is 10% below that of the measured
Debye-Waller factor, B=0.79(2)Aa^2 [2] (0.0100(3)Aa^2, the mean of five
diffraction studies, whose typical error Sears and Shelley, Acta Cryst.
A47 (1991) 441, put at 7%), and 3% below the 0.0093Aa^2 of the model of
Sears and Shelley fitted to a phonon density of states from the measured
dispersion.
"""

def dutton_shells( yz7 = None ):
    # Force constant matrices (N/m) of silver, Table 5 of Dutton et al. 1972
    # (dyn/cm), matrices as under their Table 4 for the neighbour at a/2
    # (h,k,l), h >= k >= l >= 0. yz7 (dyn/cm) replaces 7YZ, printed 0 where
    # constraint [3] of their Table 4, 3(7YZ) = 7XY, gives 44/3.
    f = matutils.subdir( 'input' ) / 'dutton1972_table5.csv'
    rows = csv.DictReader( r for r in f.read_text().splitlines()
                           if not r.startswith( '#' ) )
    c = { r['AFC'] : 1e-3 * float( r['Ag'] ) for r in rows }
    if yz7 is not None:
        c['7YZ'] = 1e-3 * yz7
    return [ bvk.shell( ( 1, 1, 0 ), xx = c['1XX'], xy = c['1XY'],
                        zz = c['1ZZ'] ),
             bvk.shell( ( 2, 0, 0 ), xx = c['2XX'], yy = c['2YY'] ),
             bvk.shell( ( 2, 1, 1 ), xx = c['3XX'], yy = c['3YY'],
                        xy = c['3XZ'], xz = c['3XZ'], yz = c['3YZ'] ),
             bvk.shell( ( 2, 2, 0 ), xx = c['4XX'], xy = c['4XY'],
                        zz = c['4ZZ'] ),
             bvk.shell( ( 3, 1, 0 ), xx = c['5XX'], yy = c['5YY'],
                        zz = c['5ZZ'], xy = c['5XY'] ),
             bvk.shell( ( 2, 2, 2 ), xx = c['6XX'], xy = c['6YZ'],
                        xz = c['6YZ'], yz = c['6YZ'] ),
             bvk.shell( ( 3, 2, 1 ), xx = c['7XX'], yy = c['7YY'],
                        zz = c['7ZZ'], xy = c['7XY'], xz = c['7XZ'],
                        yz = c['7YZ'] ),
             bvk.shell( ( 4, 0, 0 ), xx = c['8XX'], yy = c['8YY'] ) ]

def kamitakahara_shells( yz3 = None ):
    # Force constant matrices (N/m) of silver at 296 K, present work of
    # Table 1 of Kamitakahara and Brockhouse 1969 (10^4 dyn/cm, 4
    # neighbours), matrices as in Dutton et al. 1972. yz3 replaces 3YZ (to
    # test its sign, printed unclearly).
    f = matutils.subdir( 'input' ) / 'kamitakahara1969_table1.csv'
    rows = csv.DictReader( r for r in f.read_text().splitlines()
                           if not r.startswith( '#' ) )
    c = { r['AFC'] : 10 * float( r['Ag_present'] ) for r in rows }
    if yz3 is not None:
        c['3YZ'] = 10 * yz3
    return [ bvk.shell( ( 1, 1, 0 ), xx = c['1XX'], xy = c['1XY'],
                        zz = c['1ZZ'] ),
             bvk.shell( ( 2, 0, 0 ), xx = c['2XX'], yy = c['2YY'] ),
             bvk.shell( ( 2, 1, 1 ), xx = c['3XX'], yy = c['3YY'],
                        xy = c['3XZ'], xz = c['3XZ'], yz = c['3YZ'] ),
             bvk.shell( ( 2, 2, 0 ), xx = c['4XX'], xy = c['4XY'],
                        zz = c['4ZZ'] ) ]

@functools.cache
def bvk_model( n = 64 ):
    # Mesh energies and weights of the model of Kamitakahara and Brockhouse
    # on an n^3 mesh (64 for sums such as the msd, 192 for the curve of the
    # data file).
    return bvk.mesh_energies( kamitakahara_shells(), mass, 'fcc', n, n // 8,
                              4 )

def main():
    # results/: only the header changes, the data lines are those of the
    # file of NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    import NCrystal as NC
    E, g = bvk.curve( bvk_model( 192 ) )
    i = header.index( 'The VDOS curve was extracted' )
    j = header.index( 'The site is cubic' )
    h = header[:i] + vdos_bvk.lstrip( '\n' ) + '\n' + header[j:]
    c = NC.NCMATComposer()
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( 4.0862, spacegroup = 225 )
    c.set_atomsites( [ ( 'Ag', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Ag', ( E[0], E[-1] ), g )
    matutils.write_ncmat( c, fn, where = 'output' )

if __name__ == '__main__':
    main()
