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

# Writes MgO_sg225_Periclase.ncmat: rock salt structure of Hazen (1976, COD
# 9000490) and the VDOS curves of NCrystal 4.4.6. Also output/ with the
# proposed dynamics (VDOS curves of the breathing shell model D of
# Sangster et al. 1970, scripts/shellmodel.py) and, for comparisons only,
# those of their shell model G and of the Materials Project and phonondb
# (scripts/phonons.py).

import csv
import json
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'MgO_sg225_Periclase.ncmat'
fractions = { 'Mg' : 0.5, 'O' : 0.5 }
cell = { 'a' : 4.211, 'b' : 4.211, 'c' : 4.211, 'alpha' : 90, 'beta' : 90,
         'gamma' : 90 }
sites = [ ( 'Mg', 0, 0, 0 ), ( 'O', 0.5, 0.5, 0.5 ) ]
# Lowest energy (eV) of the curves of the shell model in the data file:
# below, NCrystal extends them as E^2, as sound waves do (VDOS/E^2 of the
# curves of models D and G varies by at most 6% from 3 to 9meV, max over
# min, and is noisier below).
emin_shell = 0.003

header = """
Magnesium oxide (MgO, periclase, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 3105K.

Structure converted from:

   "Effects of temperature and pressure on the cell dimension and X-ray
    temperature factors of periclase"
   Hazen, R. M. [American Mineralogist 61, 266-271, 1976]
   Crystallography Open Database entry 9000490 (AMCSD 0000501, T = 24C)
   https://www.crystallography.net/cod/9000490.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1011117.html
   https://www.crystallography.net/cod/9005513.html
   https://www.crystallography.net/cod/9007058.html
   https://www.crystallography.net/cod/9000493.html
   https://www.materialsproject.org/materials/mp-1265

DYNAMICS

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).

References:
REFERENCES"""

measured = """\
X-ray and electron diffraction on single crystals at room temperature give
mean squared displacements of 0.0039 (Mg) and 0.0043Aa^2 (O) [ZUO], and
other high-order refinements agree within 0.0003Aa^2 [TSIR]."""

dyn_old = """\
WRAP The VDOS curves were calculated using Phonopy [PHONOPY] input files from
phonondb [PHONONDB2018] (without the non-analytic term) and OCLIMAX
[OCLIMAX] software by Kemal Ramic from ESS Spallation Physics group. Their
harmonic heat capacity differs from the measured one [BBM] by {c20:+.0%} at
20K, {c50:+.0%} at 50K and {c100:+.1%} at 100K, and from that of NIST-JANAF
[JANAF] by {c298:+.1%} at 298.15K. Their mean squared displacements at 293K
are {mmg} (Mg) and {mo}Aa^2 (O).

WRAP MEASURED
"""

dyn_shell = """\
WRAP The VDOS curves were calculated for NCrystal on a 120x120x120 mesh from the
breathing shell model D of Sangster et al. [SPS] (Table 3: rigid Mg, O with
a shell that can also change its radius) at a=4.211Aa. Its parameters
follow from the measured elastic and dielectric constants and infrared
dispersion frequency, except two, fitted to the phonons measured by
inelastic neutron scattering at room temperature. It gives the sound
velocities of the elastic constants it was fitted to within {sound:.1%},
those of the elastic constants measured by ultrasound [YON] within
{sound_y:.1%},
and the longitudinal optical frequencies measured by neutrons within
{lo:.1f}THz.
Below {emin:g}meV the curves follow the E^2 law of sound waves. Their
harmonic heat capacity differs from the measured one [BBM] by {c20:+.1%} at
20K, {c50:+.1%} at 50K and {c100:+.1%} at 100K, and from that of NIST-JANAF
[JANAF] by {c298:+.1%} at 298.15K (where Cp exceeds Cv by about 1%), and
their entropy at 298.15K by {s298:+.1%}. The curves describe the phonons at
room temperature: below 30K their heat capacity is 4% high, as their Debye
temperature ({theta:.0f}K) is below the 946K measured at 0K [BBM] (the
ultrasonic elastic constants at room temperature [YON] give
{theta_y:.0f}K). Their mean squared
displacements at 293K are {mmg} (Mg) and {mo}Aa^2 (O).

WRAP MEASURED
"""

dyn_shell_g = """\
WRAP The VDOS curves were calculated for NCrystal on a 120x120x120 mesh from the
breathing shell model G of Sangster et al. [SPS] (Table 3: rigid Mg, O with
a shell that can also change its radius) at a=4.211Aa. All nine of its
parameters are fitted to the phonons measured by inelastic neutron
scattering at room temperature, none to the elastic and dielectric
constants: its static and high frequency dielectric constants differ from
the measured ones by {eps0:+.0%} and {epsi:+.0%} [SPS]. It gives the sound
velocities of the elastic constants measured by ultrasound [YON] within
{sound_y:.1%}, and the longitudinal optical frequencies measured by
neutrons within {lo:.1f}THz. Below {emin:g}meV the curves follow the E^2
law of sound waves. Their harmonic heat capacity differs from the measured
one [BBM] by {c20:+.1%} at 20K, {c50:+.1%} at 50K and {c100:+.1%} at 100K,
and from that of NIST-JANAF [JANAF] by {c298:+.1%} at 298.15K, and their
entropy at 298.15K by {s298:+.1%}. Their Debye temperature at low
temperatures is {theta:.0f}K (946K measured at 0K [BBM]). Their mean
squared displacements at 293K are {mmg} (Mg) and {mo}Aa^2 (O).

WRAP MEASURED
"""

dyn_phonondb = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-1265 in phonondb [PHONONDB] (with the
non-analytic term), whose shear waves set by C44 are 4.5% slower than
those of the measured elastic constants. Their harmonic heat capacity
differs from the measured one [BBM] by {c20:+.1%} at 20K, {c50:+.1%} at 50K
and {c100:+.1%} at 100K, and from that of NIST-JANAF [JANAF] by
{c298:+.1%} at 298.15K, and their entropy at 298.15K by {s298:+.1%}. Their
mean squared displacements at 293K are {mmg} (Mg) and {mo}Aa^2 (O).

WRAP MEASURED
"""

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the force
constants of mp-1265 of the Materials Project [MP] (pheasy), with the
non-analytic term from its Born charges. Their harmonic heat
capacity differs from the measured one [BBM] by {c20:+.1%} at 20K,
{c50:+.1%} at 50K and {c100:+.1%} at 100K, and from that of NIST-JANAF
[JANAF] by {c298:+.1%} at 298.15K, and their entropy at 298.15K by
{s298:+.1%}.
Their mean squared displacements at 293K are {mmg} (Mg) and {mo}Aa^2
(O).

WRAP MEASURED
"""

references = {
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)""",
    'PHONONDB' : """\
phonondb of A. Togo, MgO (mp-1265):
https://mdr.nims.go.jp/datasets/ff262e33-6acb-4d33-b084-7764a54eca35""",
    'PHONONDB2018' : """\
Kyoto University database of phonon calculations (phonondb), files
for MgO (mp-1265) of its version of 2018-04-17. A later version is
at: https://mdr.nims.go.jp/datasets/ff262e33-6acb-4d33-b084-7764a54eca35""",
    'OCLIMAX' : """\
Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
Chemical Theory and Computation 16 (2020) 5212,
https://doi.org/10.1021/acs.jctc.0c00569""",
    'MP' : """\
Materials Project, phonons of MgO (mp-1265):
https://www.materialsproject.org/materials/mp-1265""",
    'SPS' : """\
Sangster, M. J. L., Peckham, G. and Saunderson, D. H., "Lattice
dynamics of magnesium oxide", J. Phys. C: Solid State Phys. 3 (1970)
1026, https://doi.org/10.1088/0022-3719/3/5/017""",
    'YON' : """\
Yoneda, A., "Pressure derivatives of elastic constants of single crystal
MgO and MgAl2O4", J. Phys. Earth 38 (1990) 19,
https://doi.org/10.4294/jpe1952.38.19""",
    'BBM' : """\
Barron, T. H. K., Berg, W. T. and Morrison, J. A., "On the heat capacity
of crystalline magnesium oxide", Proc. R. Soc. A 250 (1959) 70,
https://doi.org/10.1098/rspa.1959.0051""",
    'JANAF' : """\
NIST-JANAF Thermochemical Tables, table Mg-008 (magnesium oxide),
https://doi.org/10.18434/T42S31""",
    'ZUO' : """\
Zuo, J. M., O'Keeffe, M., Rez, P. and Spence, J. C. H., "Charge
density of MgO: implications of precise new measurements for theory",
Phys. Rev. Lett. 78 (1997) 4777,
https://doi.org/10.1103/PhysRevLett.78.4777""",
    'TSIR' : """\
Tsirelson, V. G., Avilov, A. S., Abramov, Yu. A., Belokoneva, E. L.,
Kitaneh, R. and Feil, D., "X-ray and electron diffraction study of
MgO", Acta Cryst. B 54 (1998) 8,
https://doi.org/10.1107/S0108768197008963""" }

def text( dyn ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation.
    t = header.replace( 'DYNAMICS', dyn )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    return t.replace( 'REFERENCES', '\n'.join( refs ) )

def wrapped( t ):
    # Paragraphs of t starting with WRAP refilled to 76 columns.
    out = [ textwrap.fill( ' '.join( par[5:].split() ), 76 )
            if par.startswith( 'WRAP ' ) else par
            for par in t.split( '\n\n' ) ]
    return '\n\n'.join( out ) + ( '\n' if t.endswith( '\n' ) else '' )

def composer( txt ):
    return review.composer( txt, cell, 225, sites )

def curves( key, emin = 0.002 ):
    # VDOS curves of output/vdos_<key>.txt as in a data file.
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', fractions, emin = emin )

def janaf_ratio( c, t, col ):
    # Harmonic Cv (col 1) or entropy (col 2) of curves c over NIST-JANAF
    # Cp or S (per mol of MgO) - 1 at t.
    T, cp, S = compare.janaf( 'Mg-008' )
    ref = ( cp if col == 1 else S )[np.argmin( np.abs( T - t ) )]
    f = compare.cv if col == 1 else compare.entropy
    return 2 * sum( fractions[el] * f( *compare.full_curve( *v ), t )
                    for el, v in c.items() ) / ref - 1

def barron_ratio( c, t ):
    # Harmonic Cv of curves c over that of Table 2 of Barron et al. (Cp
    # minus Cp-Cv, per mol of MgO) - 1 at t.
    rows = csv.DictReader(
        line for line in ( matutils.subdir( 'input' )
                           / 'barron1959_table2.csv' ).read_text()
        .splitlines() if not line.startswith( '#' ) )
    r = next( r for r in rows if float( r['T'] ) == t )
    cv = 4.184 * ( float( r['Cp'].strip( '()' ) )
                   - float( r['CpCv'] or 0 ) )
    return 2 * sum( fractions[el] * compare.cv( *compare.full_curve( *v ), t )
                    for el, v in c.items() ) / cv - 1

def debye_temperature( c, t = 2.0 ):
    # Apparent Debye temperature (K) of curves c at t (low temperature
    # limit).
    cv = sum( fractions[el] * compare.cv( *compare.full_curve( *v ), t )
              for el, v in c.items() )
    return t * ( 12 * np.pi**4 / 5 * 8.314462618 / cv )**( 1 / 3 )

def table1():
    # Rows of Table 1 of Sangster et al. (LO frequencies, THz).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' )
                           / 'sangster1970_table1.csv' ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def lo_deviations( model = 'D' ):
    # Calculated minus measured LO frequencies (THz) of Table 1, for a
    # model of output/shellmodel.json: the calculated frequency nearest to
    # that printed for the model.
    calc = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                       .read_text() )['models'][model]['table1']
    out = []
    for r, ( d, q, f ) in zip( table1(), calc, strict = True ):
        assert ( d, q ) == ( r['direction'], float( r['q'] ) )
        fc = min( f, key = lambda x: abs( x - float( r[model] ) ) )
        out.append( fc - float( r['experiment_THz'] ) )
    return np.array( out )

def elastic_velocities( rho = None, c = None ):
    # Sound velocities (km/s) of the elastic constants c = (C11, C12, C44) in
    # GPa, by default those measured in Table 4 of Sangster et al. (1e12
    # dyn/cm2 = 100 GPa), with the density rho (kg/m3, by default from the
    # cell and the standard atomic weights): [(direction, polarisation, v)]
    # as in phonons.py.
    if c is None:
        r = next( csv.DictReader(
            line for line in ( matutils.subdir( 'input' )
                               / 'sangster1970_table4.csv' ).read_text()
            .splitlines() if not line.startswith( '#' ) ) )
        c = tuple( 100 * float( r[k] ) for k in ( 'C11', 'C12', 'C44' ) )
    c11, c12, c44 = ( 1e9 * x for x in c )
    if rho is None:
        rho = ( 4 * ( 24.305 + 15.999 ) * 1.66053906660e-27
                / ( 1e-10 * cell['a'] )**3 )
    v = { ( '[100]', '[100]' ) : c11, ( '[100]', '[010]' ) : c44,
          ( '[110]', '[110]' ) : ( c11 + c12 + 2 * c44 ) / 2,
          ( '[110]', '[1-10]' ) : ( c11 - c12 ) / 2,
          ( '[110]', '[001]' ) : c44,
          ( '[111]', '[111]' ) : ( c11 + 2 * c12 + 4 * c44 ) / 3,
          ( '[111]', '[1-10]' ) : ( c11 - c12 + c44 ) / 3 }
    return [ ( d, p, np.sqrt( x / rho ) / 1e3 ) for ( d, p ), x in v.items() ]

def eps_deviations( source ):
    # Static and high frequency dielectric constants of a model of Table 4
    # of Sangster et al. over the measured ones - 1.
    r = { x['source'] : x for x in csv.DictReader(
        line for line in ( matutils.subdir( 'input' )
                           / 'sangster1970_table4.csv' ).read_text()
        .splitlines() if not line.startswith( '#' ) ) }
    return { k : float( r[source][c] ) / float( r['Experiment'][c] ) - 1
             for k, c in ( ( 'eps0', 'eps0' ), ( 'epsi', 'eps_inf' ) ) }

def yoneda_c():
    # Adiabatic elastic constants C11, C12, C44 (GPa) of MgO at room
    # temperature measured by Yoneda 1990 (Table 4).
    r = next( x for x in csv.DictReader(
        line for line in ( matutils.subdir( 'input' )
                           / 'yoneda1990_table4.csv' ).read_text()
        .splitlines() if not line.startswith( '#' ) )
              if x['source'] == 'Present work'
              and x['quantity'].startswith( 'C0' ) )
    return tuple( float( r[k] ) for k in ( 'C11', 'C12', 'C44' ) )

def elastic_debye( c ):
    # Debye temperature (K) of the T^3 law of elastic constants c (GPa) at
    # the cell (standard atomic weights), from the sound velocities in 4000
    # directions.
    rho = ( 4 * ( 24.305 + 15.999 ) * 1.66053906660e-27
            / ( 1e-10 * cell['a'] )**3 )
    v = compare.christoffel( compare.elastic_cubic( *( 1e9 * x for x in c ) ),
                             rho, compare.sphere_directions( 4000 ) )
    return compare.debye_from_sound( v, 1e30 * 8 / cell['a']**3 )

def sound_deviation( calc, rho = None, c = None ):
    # Largest relative deviation of the sound velocities calc (as
    # elastic_velocities) from those of measured elastic constants c (GPa,
    # by default those of Sangster et al.).
    return max( ( x[2] / v - 1 for x, ( _, _, v ) in zip(
        calc, elastic_velocities( rho, c ), strict = True ) ), key = abs )

def write( c, dyn, filename, where, **kw ):
    m = review.msd( review.with_curves( composer( '' ), c ), 293 )
    txt = dyn.replace( 'MEASURED', measured ).format(
        c20 = barron_ratio( c, 20 ), c50 = barron_ratio( c, 50 ),
        c100 = barron_ratio( c, 100 ), c298 = janaf_ratio( c, 298.15, 1 ),
        theta = debye_temperature( c ),
        s298 = janaf_ratio( c, 298.15, 2 ), mmg = m['Mg'], mo = m['O'], **kw )
    comp = review.with_curves( composer( wrapped( text(
        txt.rstrip( '\n' ) ) ) ), c )
    matutils.write_ncmat( comp, filename, where = where )

def main():
    old = review.old_curves( matutils.subdir( 'input' ) / fn )
    write( old, dyn_old, fn, 'results' )
    sound_d = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                          .read_text() )['models']['D']['sound']
    write( curves( 'sangsterD', emin_shell ), dyn_shell, fn, 'output',
           emin = 1e3 * emin_shell,
           lo = np.abs( lo_deviations() ).max(),
           sound = abs( sound_deviation( sound_d ) ),
           sound_y = abs( sound_deviation( sound_d, c = yoneda_c() ) ),
           theta_y = elastic_debye( yoneda_c() ) )
    sound_g = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                          .read_text() )['models']['G']['sound']
    write( curves( 'sangsterG', emin_shell ), dyn_shell_g,
           fn.replace( '.ncmat', '_shellG.ncmat' ), 'output',
           emin = 1e3 * emin_shell,
           lo = np.abs( lo_deviations( 'G' ) ).max(),
           sound_y = abs( sound_deviation( sound_g, c = yoneda_c() ) ),
           **eps_deviations( 'Model G' ) )
    write( curves( 'mp' ), dyn_mp, fn.replace( '.ncmat', '_mp.ncmat' ),
           'output' )
    write( curves( 'phonondb' ), dyn_phonondb,
           fn.replace( '.ncmat', '_phonondb.ncmat' ), 'output' )

if __name__ == '__main__':
    main()
