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



# Writes Pt_sg225.ncmat: the header rewritten, the data lines as in the file
# of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008480, and the VDOS
# taken from Fig. 3 of the chapter Pt of Landolt-Boernstein III/13a). For
# comparisons only (output/): the VDOS of the eighth neighbour Born-von
# Karman model of Dutton et al. 1972 (Table 4, fitted to the phonons at 90
# K), computed here.

import csv
import functools

from ncdataprep import bvk, matutils

fn = 'Pt_sg225.ncmat'
fn_bvk = 'Pt_sg225_bvk_dutton1972.ncmat'
mass = 195.09 # amu (1961 atomic weight, as in 1972)

header = """
Platinum (Pt, fcc, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 2041K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York, Cubic
    closest packed, ccp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008480
   https://www.crystallography.net/cod/9008480.html

That entry (also AMCSD 0011157) has a=3.9231Aa. Entry 9012957 (Owen and
Yates 1933) has 3.9158kX (3.9237Aa) at 18C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012957.html
   https://www.materialsproject.org/materials/mp-126

The VDOS curve is that of Fig. 3 (0.85 to 5.92THz) of:

   "Pt", H. R. Schober and P. H. Dederichs, Landolt-Boernstein - Group III
   Condensed Matter, Volume 13A (1981) 117
   DOI: https://dx.doi.org/10.1007/10201666_33

calculated from the force constants (sixth neighbour model) fitted to the
phonons measured at 90K by D. H. Dutton, B. N. Brockhouse and A. P.
Miiller, Can. J. Phys. 50 (1972) 2915. The phonons soften by about 2% from
90 to 473K. NCrystal extends the curve below 0.85THz as E^2. Its mean
squared displacement at 293K, 0.0044Aa^2, is 8% above the 0.0041(3)Aa^2
measured by X-ray diffraction (B=0.32(2)Aa^2 [1], 1.4 standard deviations).

The site is cubic (m-3m), so its displacements are isotropic (no uij).

Scattering lengths are taken as constant, so the interference with the
resonance of Pt-195 at 11.9eV is missing: measured total cross sections are
3 to 7% lower at 4.8 to 6.3eV and rise above them from 8eV.

References:
 [1]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
"""

vdos_bvk = """
The VDOS curve was calculated for NCrystal from the force constants of the
eighth neighbour Born-von Karman model fitted to the phonons measured by
inelastic neutron scattering at 90K, Table 4 of:

   "Crystal dynamics of platinum by inelastic neutron scattering"
   D. H. Dutton, B. N. Brockhouse and A. P. Miiller
   Can. J. Phys. 50 (1972) 2915
   https://doi.org/10.1139/p72-385

The phonons soften by about 2% from 90 to 473K. Its mean squared
displacement at 293K is 0.0044Aa^2, against 0.0041(3)Aa^2 measured by
X-ray diffraction (B=0.32(2)Aa^2 [1]).
"""

def dutton_shells( model = 'n8' ):
    # Force constant matrices (N/m) of a model of Table 4 of Dutton et al.
    # 1972 (column n4, n6, n8 or n8_anomaly_removed, dyn/cm), matrices as
    # under that table for the neighbour at a/2 (h,k,l), h >= k >= l >= 0.
    f = matutils.subdir( 'input' ) / 'dutton1972_table4.csv'
    rows = csv.DictReader( r for r in f.read_text().splitlines()
                           if not r.startswith( '#' ) )
    c = { r['AFC'] : 1e-3 * float( r[model] ) for r in rows if r[model] }
    out = [ bvk.shell( ( 1, 1, 0 ), xx = c['1XX'], xy = c['1XY'],
                       zz = c['1ZZ'] ),
            bvk.shell( ( 2, 0, 0 ), xx = c['2XX'], yy = c['2YY'] ),
            bvk.shell( ( 2, 1, 1 ), xx = c['3XX'], yy = c['3YY'],
                       xy = c['3XZ'], xz = c['3XZ'], yz = c['3YZ'] ),
            bvk.shell( ( 2, 2, 0 ), xx = c['4XX'], xy = c['4XY'],
                       zz = c['4ZZ'] ) ]
    if '5XX' in c:
        out += [ bvk.shell( ( 3, 1, 0 ), xx = c['5XX'], yy = c['5YY'],
                            zz = c['5ZZ'], xy = c['5XY'] ),
                 bvk.shell( ( 2, 2, 2 ), xx = c['6XX'], xy = c['6YZ'],
                            xz = c['6YZ'], yz = c['6YZ'] ) ]
    if '7XX' in c:
        out += [ bvk.shell( ( 3, 2, 1 ), xx = c['7XX'], yy = c['7YY'],
                            zz = c['7ZZ'], xy = c['7XY'], xz = c['7XZ'],
                            yz = c['7YZ'] ),
                 bvk.shell( ( 4, 0, 0 ), xx = c['8XX'], yy = c['8YY'] ) ]
    return out

@functools.cache
def dutton_model( model = 'n8', n = 64 ):
    # Mesh energies and weights of a model on an n^3 mesh (64 for sums such
    # as the msd, 192 for the curve of the data file).
    return bvk.mesh_energies( dutton_shells( model ), mass, 'fcc', n,
                              n // 8, 4 )

def main():
    # Only the header changes: the data lines stay as in the file of
    # NCrystal 4.4.6.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    import NCrystal as NC
    E, g = bvk.curve( dutton_model( 'n8', 192 ) )
    i = header.index( 'The VDOS curve is that' )
    j = header.index( 'The site is cubic' )
    h = header[:i] + vdos_bvk.lstrip( '\n' ) + '\n' + header[j:]
    c = NC.NCMATComposer()
    c.add_comments( [ '<<disableautotitle>>', '',
                      *h.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg_cubic( 3.9231, spacegroup = 225 )
    c.set_atomsites( [ ( 'Pt', 0, 0, 0 ) ] )
    c.set_dyninfo_vdos( 'Pt', ( E[0], E[-1] ), g )
    matutils.write_ncmat( c, fn_bvk, where = 'output' )

if __name__ == '__main__':
    main()
