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


# Writes results/Be_sg194.ncmat: the file of NCrystal 4.4.6 as it is (cell
# of Wyckoff 1963, COD 9008488, VDOS curve of ENDF/B-VIII.0), as the review
# found no error of its data that a quick fix would correct. In output/:
# - Be_sg194.ncmat, the same cell and VDOS curve with the shape of the
#   anisotropic displacements (uij) measured by neutron diffraction
#   (Larsen, Lehmann and Merisalo 1980) and the header updated, proposed,
# - Be_sg194_nouij.ncmat, the data lines of NCrystal 4.4.6 with the header
#   updated alone, if the uij are not taken,
# - Be_sg194_mp.ncmat, the proposed file with the VDOS curve of the
#   Materials Project phonons of mp-87 (scripts/phonons.py), an alternative
#   shown on the validation page.

import csv
import textwrap

import NCrystal as NC

from ncdataprep import matutils, phonons, review

fn = 'Be_sg194.ncmat'
fn_nouij = fn.replace( '.ncmat', '_nouij.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
cell = { 'a' : 2.2866, 'b' : 2.2866, 'c' : 3.5833, 'alpha' : 90,
         'beta' : 90, 'gamma' : 120 }
hall = 488 # P6_3/mmc
site = ( 1 / 3, 2 / 3, 1 / 4 )

structure = """
Beryllium (Be, hcp, hexagonal, SG-194 / P6_3/mmc)

Under usual conditions this phase exists from 0 to 1543K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Hexagonal closest packed, hcp, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008488
   https://www.crystallography.net/cod/9008488.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012007.html
   https://www.crystallography.net/cod/9017314.html
   https://www.materialsproject.org/materials/mp-87
"""

ref_larsen = """\
   "Diffraction study of the electron density distribution in beryllium
    metal"
   F. K. Larsen and N. K. Hansen, Acta Cryst. B40 (1984) 169
   https://doi.org/10.1107/S0108768184001932"""

dyn_endf = """
The VDOS curve is the one from which the thermal scattering law of Be metal
of ENDF/B-VIII.0 (tsl-Be-metal) was made, taken from its LEAPR input file.
It was calculated by J. L. Wormald, Y. Zhu and A. I. Hawari (North Carolina
State University) with ab initio lattice dynamics (DFT, at 0K):

   "ENDF/B-VIII.0: The 8th Major Release of the Nuclear Reaction Data
    Library with CIELO-project Cross Sections, New Standards and Thermal
    Scattering Data"
   D. A. Brown et al., Nucl. Data Sheets 148 (2018) 1
   https://doi.org/10.1016/j.nds.2018.02.001

   "Modern Techniques for Inelastic Thermal Neutron Scattering Analysis"
   A. I. Hawari, Nucl. Data Sheets 118 (2014) 172
   https://doi.org/10.1016/j.nds.2014.04.029

{check}"""

check_endf = """\
Its harmonic heat capacity is {cv100} and {cv298}% below Cp of NIST-JANAF
at 100 and 298.15K (electronic part removed), and its mean
squared displacement at 295K is {msd}Aa^2, {dmsd}% below the value measured
by neutron diffraction on a single crystal (Larsen, Lehmann and Merisalo
1980, Acta Cryst. A36, 159).
"""

dyn_mp = """
The VDOS curve was calculated for NCrystal with Phonopy from the force
constants of the Materials Project phonons of mp-87 (DFT, VASP and pheasy,
at the relaxed cell a={amp}, c={cmp}Aa):

   https://www.materialsproject.org/materials/mp-87

Its phonon frequencies at the symmetry points are on average {fmean}% above
those measured at 80K (from {fmin}% below to {fmax}% above, Stedman et al.
1976, J. Phys. F 6, 157), and its
harmonic heat capacity is {cv100} and {cv298}% below Cp of NIST-JANAF at
100 and 298.15K (electronic part removed). Its mean squared
displacement at 295K is {msd}Aa^2, {dmsd}% below the value measured by
neutron diffraction on a single crystal (Larsen, Lehmann and Merisalo 1980,
Acta Cryst. A36, 159).
"""

with_uij = f"""
The shape of the anisotropic displacements (uij) is that measured at 295K
by neutron diffraction on a single crystal (Larsen, Lehmann and Merisalo
1980, Acta Cryst. A36, 159: U11=0.00597(3), U33=0.00540(3)Aa^2), as quoted
in:

{ref_larsen}

X-ray diffraction gives the same shape (U33/U11=0.88 to 0.91). Only the
shape is used, the magnitudes of the displacements follow from the VDOS
curve.
"""

no_uij = """
The displacements are isotropic, although those measured at 295K by neutron
diffraction are 10% smaller along c than in the basal plane (U11=0.00597(3),
U33=0.00540(3)Aa^2, Larsen, Lehmann and Merisalo 1980, Acta Cryst. A36,
159).
"""

def fill( text ):
    # Paragraphs refilled to 75 columns (not at hyphens), except indented
    # ones (references).
    return '\n\n'.join(
        p if p.startswith( ' ' )
        else textwrap.fill( p, 75, break_on_hyphens = False,
                            break_long_words = False )
        for p in text.strip( '\n' ).split( '\n\n' ) ) + '\n'

def measured_uij():
    # U11 and U33 (Aa^2) of the neutron study, from input/.
    with ( matutils.subdir( 'input' ) / 'larsen1984_uij.csv' ).open() as f:
        rows = list( csv.DictReader( r for r in f
                                     if not r.startswith( '#' ) ) )
    r = next( r for r in rows if r['method'] == 'neutron' )
    return float( r['U11'] ), float( r['U33'] )

def sites():
    u11, u33 = measured_uij()
    u = review.symmetrised_uij( [ u11, u11, u33, u11 / 2, 0, 0 ],
                                site, cell, hall )
    return [ ( 'Be', *site, u ) ]

# Numbers quoted in the headers, printed by scripts/plots.py: harmonic Cv
# against Cp of NIST-JANAF less gamma T at 100 and 298.15K (%), msd at 295K
# (Aa^2) and against the neutron Ueq (%), the cell of mp-87 and its
# frequencies at the symmetry points against Stedman et al. 1976 (mean,
# lowest and highest, %).
quoted = { 'endf' : { 'cv100' : '3.3', 'cv298' : '4.0', 'msd' : '0.00548',
                      'dmsd' : '5.2' },
           'mp' : { 'cv100' : '8.9', 'cv298' : '5.5', 'msd' : '0.00538',
                    'dmsd' : '6.9', 'amp' : '2.259', 'cmp' : '3.560',
                    'fmean' : '4.5', 'fmin' : '3.2', 'fmax' : '13.0' } }

def main():
    inp = matutils.subdir( 'input' )
    matutils.write_ncmat_text( ( inp / fn ).read_text(), fn )
    endf = dyn_endf.format( check = check_endf.format( **quoted['endf'] ) )
    matutils.write_ncmat_text( matutils.with_header(
        inp / fn, fill( structure + endf + no_uij ) ), fn_nouij,
                               where = 'output' )
    old = review.old_curves( inp / fn )
    c = review.with_curves( review.composer( fill( structure + endf
                                                   + with_uij ),
                                             cell, 194, sites() ), old )
    matutils.write_ncmat( c, fn, where = 'output' )
    egrid, dens = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                      / 'vdos_mp.txt' )
    c = review.with_curves( review.composer(
        fill( structure + dyn_mp.format( **quoted['mp'] ) + with_uij ),
        cell, 194, sites() ), { 'Be' : ( egrid, dens ) } )
    matutils.write_ncmat( c, fn_mp, where = 'output' )
    f = matutils.subdir( 'output' ) / fn
    review.check_uij( f, [ ( el, 1 / 3, 2 / 3, 1 / 4, u )
                           for el, *_, u in sites() ], hall,
                      lambda _el, u: [ u[0], u[1], u[2], -u[3], u[4], u[5] ],
                      'with U12 of opposite sign' )
    for lbl, g in ( ( 'NCrystal 4.4.6', inp / fn ), ( 'proposed', f ),
                    ( 'mp-87', matutils.subdir( 'output' ) / fn_mp ) ):
        info = NC.createInfo( f'{g};temp=295K' )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 295K',
               ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                          for a in info.atominfos ) )

if __name__ == '__main__':
    main()
