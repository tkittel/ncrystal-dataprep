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

# Writes results/W_sg229.ncmat: the cell of Wyckoff (1963, COD 9008558) and
# the VDOS curve of NCrystal 4.4.6 (digitised from Crocombette et al.
# 2015), with the header brought up to date. Also output/, for
# comparisons: the proposed file (W_sg229.ncmat), with the VDOS of the
# force constants that Larose and Brockhouse (1976) fitted to measured
# phonons and the elastic constants (their fit C b), the VDOS of
# the force constants of Chen and Brockhouse 1964 (W_sg229_chen.ncmat), of
# the Materials Project phonons of mp-91 (W_sg229_mp.ncmat,
# scripts/phonons.py), and the curve of NCrystal 4.4.6 with a header for
# the validation plots (W_sg229_crocombette.ncmat).

import csv
import functools
import textwrap

import NCrystal as NC

from ncdataprep import bvk, matutils, phonons

fn = 'W_sg229.ncmat'
a = 3.16469
mass = 183.84

structure = """
Tungsten (W, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 3680K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, body centered
    cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008558
   https://www.crystallography.net/cod/9008558.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9006486.html
   https://www.materialsproject.org/materials/mp-91

{dynamics}
The site is cubic (m-3m), so its displacements are isotropic (no uij).
"""

ref_larose = """\
   "Lattice vibrations in tungsten at 22 C studied by neutron scattering"
   A. Larose and B. N. Brockhouse, Can. J. Phys. 54 (1976) 1819
   https://doi.org/10.1139/p76-215"""

ref_butt = """\
N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
(1988) 396, https://doi.org/10.1107/S0108767387011929"""

ref_bullard = """\
B. R. Bullard, J. G. Mullen and G. Schupp, Phys. Rev. B 43 (1991) 7405,
https://doi.org/10.1103/PhysRevB.43.7405"""

ref_white = """\
G. K. White and S. J. Collocott, J. Phys. Chem. Ref. Data 13 (1984) 1251,
https://doi.org/10.1063/1.555728"""

dyn_larose = f"""
The VDOS curve was calculated for NCrystal from the force constants of
the third-neighbour Born-von Karman model that was fitted to the phonon
dispersion measured at 22C by Larose and Brockhouse and that of the thesis
of S. H. Chen (1964), and to the elastic constants (Table 2, fit C b) of:

{ref_larose}

The mean squared displacement at 293K is {{msd}}Aa^2 (B={{b}}Aa^2), and up
to 5% less for the other fits of the same publication. That measured by
Mossbauer spectroscopy of 183W from 80 to 1067K ({ref_bullard}) is
{{mbelow}}% higher at 297K (B={{bmb}}Aa^2) and rises faster on heating, to
{{mb968}}% above the curve at 968K. Diffraction gave B=0.18(1)Aa^2 at 293K
({ref_butt}). The entropy is {{s298}}% above that of NIST-JANAF (an
evaluation) at 298K, and the heat capacity is within {{cvmax}}% of the
recommended values from 10 to 300K ({ref_white}).
"""

dyn_chen = f"""
The VDOS curve was calculated for NCrystal from the force constants of
the third-neighbour Born-von Karman model that S. H. Chen and B. N.
Brockhouse (Solid State Commun. 2 (1964) 73,
https://doi.org/10.1016/0038-1098(64)90043-2) fitted to the phonon
dispersion they measured at room temperature, as listed in Table 2 (fit
A) of:

{ref_larose}

The mean squared displacement at 293K is {{msd}}Aa^2. Without the elastic
constants in the fit, the heat capacity is {{c10}}% below the recommended
values at 10K ({ref_white}).
"""

dyn_mp = """
The VDOS curve was calculated for NCrystal from the force constants of
the Materials Project phonons of mp-91 (DFT, VASP and pheasy, at the
relaxed cell a={amp}Aa, {damp}% below the measured one):

   https://www.materialsproject.org/materials/mp-91

The mean squared displacement at 293K is {msd}Aa^2. The L phonons along
[xi,0,0] are 7 to 14% below those measured near H by Larose and Brockhouse
(Can. J. Phys. 54 (1976) 1819, https://doi.org/10.1139/p76-215), the heat
capacity is 10% above the recommended values at 30K and 16% below at 10K,
and the entropy is {s298}% above that of NIST-JANAF at 298K.
"""

dyn_old = f"""
The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Fig. 2 of:

   "Effect of the variation of the electronic density of states of
    zirconium and tungsten on their respective thermal conductivity
    evolution with temperature"
   J.-P. Crocombette, P. Notargiacomo and M.-C. Marinica,
   J. Phys.: Condens. Matter 27 (2015) 165501
   https://doi.org/10.1088/0953-8984/27/16/165501

It is the phonon density of states of an embedded atom potential of W
(Marinica et al., J. Phys.: Condens. Matter 25 (2013) 395502). It ends at
22.7meV, where the force constants fitted to the measured phonon dispersion
in [1] reach 27.5meV. The mean squared
displacement at 293K is {{msd}}Aa^2 (B={{b}}Aa^2), {{x}}% above that of
the force constants fitted to the measured phonon dispersion in [1], and
{{xmb}}% above that measured by Mossbauer spectroscopy of 183W at 297K
(B={{bmb}}Aa^2, {ref_bullard}).

[1]:
{ref_larose}
"""

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'W', 0, 0, 0 ) ] )
    return comp

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

# Neighbours of the shells of a bcc lattice (units a/2), in the order of the
# tables of force constants.
neighbour = { '1' : ( 1, 1, 1 ), '2' : ( 2, 0, 0 ), '3' : ( 2, 2, 0 ) }

def shells( fit ):
    # Force constant matrices (N/m) of a fit of Table 2 of Larose and
    # Brockhouse (column A, Ba, Bb, Ca or Cb), from 10^4 dyn/cm (10 N/m).
    out = {}
    for r in table( 'larose1976_table2.csv' ):
        c = r['AFC']
        out.setdefault( c[0], {} )[c[1:]] = 10.0 * float( r[fit] )
    return [ bvk.shell( neighbour[s], **c ) for s, c in sorted( out.items() ) ]

@functools.cache
def model( fit, n = 64 ):
    # Mesh energies and weights of a fit on an n^3 mesh (64 is enough for
    # sums such as the msd, the curves of the data files use 128 against the
    # noise of the histogram).
    return bvk.mesh_energies( shells( fit ), mass, 'bcc', n, n // 8, 4 )

def fill( text ):
    # Paragraphs refilled to 74 columns (not at hyphens), except indented
    # ones (references) and those starting with [.
    return '\n\n'.join(
        p if p.startswith( ( ' ', '[' ) )
        else textwrap.fill( p, 74, break_on_hyphens = False,
                            break_long_words = False )
        for p in text.strip( '\n' ).split( '\n\n' ) )

def write( dyn, name, set_dyn, where = 'output', **kw ):
    # A data file with the dynamics text dyn (formatted with kw).
    c = composer( structure.format( dynamics = fill( dyn.format( **kw ) )
                                    + '\n' ) )
    set_dyn( c )
    matutils.write_ncmat( c, name, where = where )

# Numbers quoted in the headers (printed by scripts/plots.py): msd at 293K
# (Aa^2), B (Aa^2), entropy at 298K against NIST-JANAF (%), heat capacity
# against White and Collocott (%), cell of mp-91, and the msd measured by
# Bullard et al. 1991 (B at 297K, curve below it at 297K and 968K, in %).
quoted = { 'larose' : { 'msd' : '0.00210', 'b' : '0.166', 's298' : '0.9',
                        'cvmax' : '5.6', 'bmb' : '0.172', 'mbelow' : '2.4',
                        'mb968' : '4.8' },
           'chen' : { 'msd' : '0.00199', 'c10' : '17' },
           'mp' : { 'msd' : '0.00210', 'amp' : '3.1556', 'damp' : '0.3',
                    's298' : '1.6' },
           'old' : { 'msd' : '0.00277', 'b' : '0.219', 'x' : '32',
                     'xmb' : '29', 'bmb' : '0.172' } }

def main():
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    def old_vdos( c ):
        c.set_dyninfo_vdos( 'W', di.vdosOrigEgrid(),
                            list( di.vdosOrigDensity() ) )
    write( dyn_old, fn, old_vdos, where = 'results', **quoted['old'] )
    write( dyn_old, fn.replace( '.ncmat', '_crocombette.ncmat' ), old_vdos,
           **quoted['old'] )
    def vdos( fit ):
        E, g = bvk.curve( model( fit, 128 ) )
        return lambda c: c.set_dyninfo_vdos( 'W', ( E[0], E[-1] ), g )
    write( dyn_larose, fn, vdos( 'Cb' ), **quoted['larose'] )
    write( dyn_chen, fn.replace( '.ncmat', '_chen.ncmat' ), vdos( 'A' ),
           **quoted['chen'] )
    egrid, dens = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                      / 'vdos_mp.txt' )
    write( dyn_mp, fn.replace( '.ncmat', '_mp.ncmat' ),
           lambda c: c.set_dyninfo_vdos( 'W', egrid, dens ),
           **quoted['mp'] )

if __name__ == '__main__':
    main()
