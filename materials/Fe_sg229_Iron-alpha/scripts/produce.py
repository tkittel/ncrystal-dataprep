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



# Writes results/Fe_sg229_Iron-alpha.ncmat: the data file of NCrystal 4.4.6
# with its header rewritten (lattice parameter of Seki and Nagata 2005 at
# 300K, VDOS digitised from Minkiewicz et al. 1967, its heat capacity above
# the measured one at 40 to 100K), and the comment on the lattice parameter
# in its data lines corrected (four decimals, not five). Also two
# candidates in output/, shown on the validation page: the VDOS of the
# force constants of Minkiewicz et al. 1967 as quoted by Dornes et al. 2019
# (Fe_sg229_Iron-alpha_minkiewicz.ncmat) and of those of Abou-Helal 1967
# (Fe_sg229_Iron-alpha_abouhelal.ncmat), both fitted to phonons measured at
# room temperature.

import csv
import functools
import textwrap

import NCrystal as NC

from ncdataprep import bvk, matutils

fn = 'Fe_sg229_Iron-alpha.ncmat'
fn_mink = 'Fe_sg229_Iron-alpha_minkiewicz.ncmat'
fn_abou = 'Fe_sg229_Iron-alpha_abouhelal.ncmat'
fn_maug = 'Fe_sg229_Iron-alpha_mauger30K.ncmat'
key_maug = 'mauger2_0' # Table II of Mauger et al., 30K
a = 2.8676
mass = 55.845

# Neighbours of the tables of force constants (units a/2), and the tables:
# file in input/ and unit (N/m).
neighbour = { '111' : ( 1, 1, 1 ), '200' : ( 2, 0, 0 ), '220' : ( 2, 2, 0 ),
              '311' : ( 3, 1, 1 ), '222' : ( 2, 2, 2 ) }
fc_tables = { 'minkiewicz' : ( 'dornes2019_edt1.csv', 1.0 ),
              'abouhelal' : ( 'abouhelal1967_table5.csv', 10.0 ) }
# Mauger et al. 2014 (Tables II and III of the Supplemental Material):
# columns nXY of neighbour n (1: 111, 2: 200, 3: 220, 4: 311), and the
# values fixed in the fits of Table II (caption, N/m).
mauger_n = { '1' : '111', '2' : '200', '3' : '220', '4' : '311' }
mauger_fixed = { '220' : { 'xx' : 0.92, 'xy' : 0.69, 'zz' : -0.57 },
                 '311' : { 'xx' : -0.12, 'xz' : 0.0007, 'yy' : 0.03,
                           'yz' : 0.520 },
                 '222' : { 'xx' : -0.29, 'xy' : 0.32 } }

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

def mauger( row ):
    # Force constants {neighbour: {component: N/m}} of a row of Table II or
    # III of Mauger et al., with the fixed ones of the captions.
    out = { n : dict( c ) for n, c in mauger_fixed.items() }
    fitted = {}
    for k, v in row.items():
        if k != 'T_K':
            fitted.setdefault( mauger_n[k[0]], {} )[k[1:].lower()] = float( v )
    out.update( fitted )
    return out

def mauger_rows( t ):
    # Rows of Table II (t=2) or III (t=3) of Mauger et al.
    return table( f'mauger2014_table{t}.csv' )

def shells( key ):
    # Force constant matrices (N/m) of the model 'minkiewicz', 'abouhelal'
    # or 'mauger<t>_<i>' (row i of Table t of Mauger et al.), as springs
    # (positive for a stiff first shell, the sign of the tables, checked by
    # the branches against the measured phonons).
    if key.startswith( 'mauger' ):
        t, i = key[6:].split( '_' )
        out = mauger( mauger_rows( int( t ) )[int( i )] )
    else:
        name, unit = fc_tables[key]
        out = {}
        for r in table( name ):
            out.setdefault( r['neighbour'], {} )[r['component']] = (
                unit * float( r['value'] ) )
    return [ bvk.shell( neighbour[n], **c ) for n, c in out.items() ]

@functools.cache
def model( key, n = 64 ):
    # Mesh energies and weights of a model on an n^3 mesh (64 for sums such
    # as the msd, 128 for the curves of the data files, against the noise of
    # the histogram).
    return bvk.mesh_energies( shells( key ), mass, 'bcc', n, n // 8, 4 )

intro = """
Alpha iron (alpha-Fe, ferrite, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 1184K, and again as
delta-iron from 1665 to 1809K [1]. It is ferromagnetic below its Curie point
at 1042K [1]. NCrystal does not model magnetic scattering: for unpolarised
neutrons the magnetic Bragg scattering adds about 8% to the dominant (110)
peak [{shull}], and the scattering by spin waves and, over the Curie point,
the paramagnetic scattering are missing: at 1100K the measured cross section
below the Bragg cut-off exceeds the calculated one by 19% [2], largely for
this reason (the softening of the phonons measured at high temperatures,
see below, accounts for 3 to 5%).

Can be used to model low-carbon steel, where it is the primary phase.

The crystal structure (229, bcc) is well known and available from many
sources. The only parameter to determine is the lattice parameter, which
affects d-spacings and material density. It is the value at 300K, a=2.8676Aa,
of the parameterisation a=1.602e-8 T^2 + 2.059e-5 T + 2.860 (a in Aa, T in K,
for 295 to 1183K) of:

   "Lattice Constant of Iron and Austenite Including Its Supersaturation
    Phase of Carbon"
   I. Seki and K. Nagata, ISIJ International 45 (2005) 1789
   https://doi.org/10.2355/isijinternational.45.1789

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008536.html
   https://www.crystallography.net/cod/9006588.html
   https://www.crystallography.net/cod/9013414.html
   https://www.crystallography.net/cod/9013463.html
   https://www.materialsproject.org/materials/mp-13
"""

site = """
The site is cubic (m-3m), so its displacements are isotropic (no uij).
"""

vdos_old = """
The VDOS curve was extracted by T. Kittelmann using the engauge digitizer
software from Figure 5 of:

   "Phonon Dispersion Relation for Iron"
   V. J. Minkiewicz, G. Shirane and R. Nathans
   Phys. Rev. 162 (1967) 528
   https://doi.org/10.1103/PhysRev.162.528

The VDOS curve was validated with experimental data in:

   "Inelastic nuclear resonant scattering with sub-meV energy resolution"
   T. S. Toellner, M. Y. Hu, W. Sturhahn, K. Quast and E. E. Alp
   Appl. Phys. Lett. 71 (1997) 2112
   https://doi.org/10.1063/1.120448

The VDOS curve was also compared with the one of the alpha-iron scattering
kernel of ENDF/B-VIII.0 [5] (a distribution due to Stedman, Almqvist and
Nilsson): the two are roughly compatible in shape, and the curve of
Minkiewicz et al. is more detailed.
"""

vdos_old_note = """
The mean squared displacement of the curve at 293K, 0.00431Aa^2
(B=0.340Aa^2), is 2.8% below the measured B=0.35(1)Aa^2 [3]. Its harmonic
heat capacity is 14 to 18% above the recommended Cp [4] less the electronic
part (gamma=4.942mJ/(K^2 mol) [4]) at 40 to 60K, 5% at 80K and 2.6% at 100K,
beyond the uncertainty of 1.5% of Cp stated there (1.6 to 1.7% for its
lattice part, with that of gamma). This rests on a single evaluation, which
lists measurements deviating from it by up to 26% below 140K, but if it
holds, the curve has too many phonons below about 20meV for low
temperatures. The spectra of the force
constants fitted to the phonons measured at room temperature by Minkiewicz
et al. (as quoted in [6]) and by Abou-Helal [7] give the same excess, within
{dc_mink} and {dc_abou} at 40 to 60K, so it does not come from the
digitisation. The force constants fitted to the phonon spectra measured by
nuclear resonant scattering at 30 to 130K [9] give an excess of {c_low} at
40 to 60K, those at 298 to 300K of {c_rt}: the phonons are stiffer at low
temperatures, which explains part of the excess only. Its Debye temperature
at 0K is 458K (465(3)K [4], and {th_mink}K from the force constants of
Minkiewicz et al.). The entropy [4] less the electronic part implies phonon
energies 3.8% higher than those of the curve at 100K, 2.4% at 200K and 1.0%
at 298K.

The entropies of the phonon spectra measured from 510 to 1180K [9] imply
phonon energies {soft} below those of the curve, which is harmonic: with its
energies so scaled, the mean squared displacement is {dmsd773} larger at
773K and {dmsd1000} at 1000K.
"""

mauger_ref = """
 [{n}]: L. Mauger, M. S. Lucas, J. A. Munoz, S. J. Tracy, M. Kresch, Y. Xiao,
      P. Chow and B. Fultz, "Nonharmonic phonons in alpha-iron at high
      temperatures", Phys. Rev. B 90 (2014) 064303,
      https://doi.org/10.1103/PhysRevB.90.064303 (Supplemental Material)
"""

refs_old = """
References:
 [1]: NIST-JANAF Thermochemical Tables, table Fe-004,
      https://janaf.nist.gov/tables/Fe-004.html
 [2]: H. Palevsky and D. J. Hughes, "Magnetic Inelastic Scattering of
      Slow Neutrons", Phys. Rev. 92 (1953) 202 (abstract), EXFOR
      11714002
 [3]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [4]: P. D. Desai, "Thermodynamic Properties of Iron and Silicon",
      J. Phys. Chem. Ref. Data 15 (1986) 967,
      https://doi.org/10.1063/1.555761
 [5]: D. A. Brown et al., "ENDF/B-VIII.0: The 8th Major Release of the
      Nuclear Reaction Data Library with CIELO-project Cross Sections, New
      Standards and Thermal Scattering Data", Nucl. Data Sheets 148 (2018)
      1, https://doi.org/10.1016/j.nds.2018.02.001
 [6]: C. Dornes et al., "The ultrafast Einstein-de Haas effect", Nature 565
      (2019) 209, https://doi.org/10.1038/s41586-018-0822-7
 [7]: H. E. Abou-Helal, "Neutron scattering studies of lattice vibrations
      in b.c.c. metals", M.Sc. thesis, McMaster University (1967),
      https://macsphere.mcmaster.ca/bitstream/11375/13146/1/fulltext.pdf
 [8]: C. G. Shull, "Recent magnetic structure studies by neutron
      diffraction", J. Phys. Radium 20 (1959) 169,
      https://doi.org/10.1051/jphysrad:01959002002-3016900
""" + mauger_ref.format( n = 9 ).lstrip( '\n' )

refs_fc = """
References:
 [1]: NIST-JANAF Thermochemical Tables, table Fe-004,
      https://janaf.nist.gov/tables/Fe-004.html
 [2]: H. Palevsky and D. J. Hughes, "Magnetic Inelastic Scattering of
      Slow Neutrons", Phys. Rev. 92 (1953) 202 (abstract), EXFOR
      11714002
 [3]: N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation
      of temperature factors of cubic elements", Acta Cryst. A44 (1988)
      396, https://doi.org/10.1107/S0108767387011929
 [4]: P. D. Desai, "Thermodynamic Properties of Iron and Silicon",
      J. Phys. Chem. Ref. Data 15 (1986) 967,
      https://doi.org/10.1063/1.555761
 [5]: H. E. Abou-Helal, "Neutron scattering studies of lattice vibrations
      in b.c.c. metals", M.Sc. thesis, McMaster University (1967),
      https://macsphere.mcmaster.ca/bitstream/11375/13146/1/fulltext.pdf
 [6]: C. G. Shull, "Recent magnetic structure studies by neutron
      diffraction", J. Phys. Radium 20 (1959) 169,
      https://doi.org/10.1051/jphysrad:01959002002-3016900
"""


vdos_maug = """
The VDOS curve was calculated for NCrystal from the force constants that
Mauger et al. [7] fitted to the phonon spectrum of bcc 57Fe measured by
nuclear resonant inelastic X-ray scattering at 30K (first and second
neighbours, Table II of the Supplemental Material, the third to fifth fixed
to the room temperature values of Minkiewicz et al. 1967 given there).
"""

vdos_maug_note = """
It is a low temperature candidate. Its harmonic heat capacity is {c4060}
above the recommended Cp [4] less the electronic part (gamma=4.942mJ/(K^2
mol) [4]) at 40 to 60K, against 14 to 18% for the curve digitised from
Figure 5 of Minkiewicz et al. (Fe_sg229_Iron-alpha.ncmat), but {c20} at
20K, and its Debye temperature at 0K is {th0}K (465(3)K [4]). Its branches
are within {rms}% (rms) of the phonon frequencies measured at room
temperature in [5] ({mean} on average). The mean squared displacement at
293K is {msd}Aa^2, {dmsd} below the measured B=0.35(1)Aa^2 [3], as expected
for phonons of 30K.
"""

vdos_mink = """
The VDOS curve was calculated for NCrystal from the force constants of a
fifth neighbour Born-von Karman model fitted to the phonons of iron
measured at room temperature by:

   "Phonon Dispersion Relation for Iron"
   V. J. Minkiewicz, G. Shirane and R. Nathans
   Phys. Rev. 162 (1967) 528
   https://doi.org/10.1103/PhysRev.162.528

as quoted in Extended Data Table 1 of:

   "The ultrafast Einstein-de Haas effect"
   C. Dornes et al., Nature 565 (2019) 209
   https://doi.org/10.1038/s41586-018-0822-7
"""

vdos_abou = """
The VDOS curve was calculated for NCrystal from the force constants (Table
5) of a fifth neighbour Born-von Karman model fitted to the phonons of iron
measured at room temperature (Tables 3 and 4) in [5].
"""

vdos_fc = """
Its branches are within {rms}% (rms) of the phonon frequencies measured at
room temperature in [5]. The mean squared displacement at 293K is
{msd}Aa^2 (B={b}Aa^2), {dmsd} below the measured B=0.35(1)Aa^2 [3]. Its
harmonic heat capacity is {c4060} above the recommended Cp [4] less the
electronic part (gamma=4.942mJ/(K^2 mol) [4]) at 40 to 60K, beyond the
uncertainty of 1.5% of Cp stated there (1.6 to 1.7% for its lattice part,
with that of gamma), as is that of the curve digitised from
Figure 5 of Minkiewicz et al. (Fe_sg229_Iron-alpha.ncmat): either the
phonons are stiffer at low temperatures, or the recommended Cp is too low
there ([4] lists measurements deviating from it by up to 26% below 140K). Its
Debye temperature at 0K is {th0}K (465(3)K [4]).
"""

# Numbers quoted in the headers (printed by scripts/plots.py): for the
# file of NCrystal 4.4.6, the largest difference of the heat capacity of
# each model to that of the curve at 40 to 60K, and the Debye temperature at
# 0K of the model of Minkiewicz et al., Cv against Desai at 40 to 60K of
# the fits of Mauger et al. (Table II) at 30 to 130K and at 298 to 300K, the
# change of the phonon energies implied by their entropies at 510 to 1180K,
# and the msd with the energies so changed at 773 and 1000K. For each model
# (and the mean of the branches, and Cv at 20K, for that of Mauger et al. at
# 30K), the rms of calculated/measured-1 of the phonon frequencies of
# Abou-Helal (%), the msd and B at 293K (Aa^2), the msd against that of Butt
# et al., Cv/Cv-1 against Desai at 40 to 60K and the Debye temperature at 0K
# (K).
quoted_old = { 'dc_mink' : '0.6%', 'dc_abou' : '0.9%', 'th_mink' : '467',
               'c_low' : '2 to 10% with first and second neighbours (-0.4'
               ' to +4.7% with four neighbour shells at 30K)',
               'c_rt' : '9 to 17%', 'soft' : '2 to 19%',
               'dmsd773' : '15%', 'dmsd1000' : '28%' }
quoted = { 'minkiewicz' : { 'rms' : '2.2', 'msd' : '0.00429', 'b' : '0.339',
                            'dmsd' : '3.2%', 'c4060' : '14 to 19%',
                            'th0' : '467' },
           'abouhelal' : { 'rms' : '1.6', 'msd' : '0.00421', 'b' : '0.332',
                           'dmsd' : '5.0%', 'c4060' : '15 to 18%',
                           'th0' : '489' },
           key_maug : { 'rms' : '4.3', 'mean' : '3.9% higher',
                        'msd' : '0.00396', 'dmsd' : '10.6%',
                        'c4060' : '2 to 6%', 'c20' : '12% below it',
                        'th0' : '492' } }

def fill( text ):
    # Paragraphs refilled to 78 columns (80 in the data file).
    return '\n\n'.join( textwrap.fill( p, 78 )
                         for p in text.strip( '\n' ).split( '\n\n' ) )

def header( vdos, refs, shull ):
    # shull: the number of the reference of Shull 1959 in refs.
    return '\n'.join( x.strip( '\n' ) + '\n' for x in (
        intro.format( shull = shull ), vdos, site, refs ) )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Fe', 0, 0, 0 ) ] )
    return comp

def main():
    # The file of NCrystal 4.4.6: only the header changes, and the comment
    # on the lattice parameter in the data lines (the value 2.8676 has four
    # decimals, not five, and the line had 86 characters).
    src = matutils.subdir( 'input' ) / fn
    text = matutils.with_header( src, header(
        vdos_old.strip( '\n' ) + '\n\n' + fill( vdos_old_note.format(
            **quoted_old ) ), refs_old, 8 ) )
    old = ( '  #Value calculated (to five decimals) as a0=1.602e-8*T**2'
            '+2.059e-5*T+2.860 with T=300\n  #which is a formula from'
            ' https://doi.org/10.2355/isijinternational.45.1789\n' )
    assert old in text
    text = text.replace( old, (
        '  #a0=1.602e-8*T**2+2.059e-5*T+2.860 at T=300 (to four decimals),\n'
        '  #a formula from https://doi.org/10.2355/isijinternational.45.1789\n'
    ) )
    matutils.write_ncmat_text( text, fn )
    # The candidates of the force constants.
    for key, f, vdos, note, refs in (
            ( 'minkiewicz', fn_mink, vdos_mink, vdos_fc, refs_fc ),
            ( 'abouhelal', fn_abou, vdos_abou, vdos_fc, refs_fc ),
            ( key_maug, fn_maug, vdos_maug, vdos_maug_note,
              refs_fc + mauger_ref.format( n = 7 ).lstrip( '\n' ) ) ):
        E, g = bvk.curve( model( key, 128 ) )
        comp = composer( header( vdos.strip( '\n' ) + '\n\n'
                                 + fill( note.format( **quoted[key] ) ),
                                 refs, 6 ) )
        comp.set_dyninfo_vdos( 'Fe', ( E[0], E[-1] ), g )
        matutils.write_ncmat( comp, f, where = 'output' )

if __name__ == '__main__':
    main()
