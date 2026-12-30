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



# Writes BaF2_sg225_BariumFluoride.ncmat as it is in NCrystal 4.4.6 (no
# error of its data that a quick fix would correct). In output/: the data
# file proposed instead (the same name, a header following
# docs/ncmat_style.md and VDOS curves made with phonopy from the phonondb
# entry with its Born charges, scripts/phonons.py), and the other
# candidates with the same header: BaF2_sg225_BariumFluoride_oclimax.ncmat
# (the data lines of NCrystal 4.4.6, the proposal if its VDOS curves are
# kept), BaF2_sg225_BariumFluoride_mp.ncmat (VDOS of the Materials Project
# force constants) and BaF2_sg225_BariumFluoride_shellmodel.ncmat (VDOS of
# the shell model of Hurrell and Minkiewicz 1970, scripts/shellmodel.py).
# Also the measured values the headers and plots use.

import csv
import json
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'BaF2_sg225_BariumFluoride.ncmat'
fn_oclimax = 'BaF2_sg225_BariumFluoride_oclimax.ncmat'
fn_mp = 'BaF2_sg225_BariumFluoride_mp.ncmat'
fn_sm = 'BaF2_sg225_BariumFluoride_shellmodel.ncmat'
elements = ( 'Ba', 'F' )
fractions = { 'Ba' : 1 / 3, 'F' : 2 / 3 }
a = 6.2001
THz_meV = 4.135667696
B_msd = 1 / ( 8 * np.pi**2 )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def value( text ):
    # A number as printed with its esd in brackets: (value, esd or None).
    v, _, e = text.strip().partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def butt():
    # {element: (msd, esd)} (Aa^2) at 293K from the recommended B of Butt et
    # al. (1993), Table 1, row BaF2.
    r = { x['quantity'] : ( float( x['value'] ), float( x['esd'] ) )
          for x in rows( 'butt1993_table1.csv' ) }
    return { 'Ba' : tuple( B_msd * v for v in r['B+ (Ba)'] ),
             'F' : tuple( B_msd * v for v in r['B- (F)'] ) }

def bval( text ):
    # A B factor as printed in Table 1 of Srinivasan and Girirajan, without
    # the footnote marker (^a) and the uncertain subscript digit (_5?).
    return float( text.split( '^' )[0].split( '_' )[0] )

def _b_rows( source ):
    # (T, {element: B (Aa^2), with TDS correction}) of the rows of Table 1
    # of Srinivasan and Girirajan (1982) whose source starts with source.
    r = [ x for x in rows( 'srinivasan1982_table1.csv' )
          if x['source'].startswith( source ) ]
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             { 'Ba' : np.array( [ bval( x['Ba_TDS'] ) for x in r ] ),
               'F' : np.array( [ bval( x['F_TDS'] ) for x in r ] ) } )

def srinivasan():
    # X-ray powder diffraction of Srinivasan and Girirajan (1982), Table 1
    # rows 1 to 8, corrected for thermal diffuse scattering.
    return _b_rows( 'present' )

def cooper():
    # Neutron diffraction of Cooper, Rouse and Willis (1968) on a single
    # crystal, as listed in Table 1 of Srinivasan and Girirajan (1982).
    return _b_rows( 'Cooper' )

# Directions of the blocks of Table 1 of Hurrell and Minkiewicz.
hurrell_blocks = { '[0,0,zeta]' : 'Gamma-X', '[zeta,zeta,0]' : 'Gamma-K-X',
                   '[zeta,zeta,zeta]' : 'Gamma-L' }

def hurrell():
    # Measured phonon energies at room temperature of Hurrell and Minkiewicz
    # (1970), Table 1: (direction, xi, branch, energy (meV), esd (meV)),
    # xi in units of 2 pi/a along (xi,0,0), (xi,xi,0) and (xi,xi,xi). The
    # optic labels, printed with a glyph like a zero, with the letter O.
    return [ ( hurrell_blocks[x['block']], float( x['zeta'] ),
               x['branch_label'].replace( '(0', '(O' ),
               float( x['value'] ), float( x['err'] ) )
             for x in rows( 'hurrell1970_table1.csv' ) ]

def hurrell_table3():
    # {quantity: (previous, present measurement, shell model)} of Table 3
    # of Hurrell and Minkiewicz (1970): elastic constants (1e11 dyn/cm2,
    # previous ones of Gerlich 1964 at room temperature), dielectric
    # constants and the TO, LO and Raman frequencies at the zone centre
    # (cm-1).
    def num( s ):
        return float( s ) if s.strip() else None
    return { x['quantity'] : ( num( x['previous'] ), num( x['present'] ),
                               num( x['theory'] ) )
             for x in rows( 'hurrell1970_table3.csv' ) }

def koester():
    # Total cross sections of BaF2 measured by Koester et al. (1985):
    # (energies (eV), sigma per BaF2 (b), esd (b)). At 0.57meV the value of
    # the text (p. 109), at 1.26 to 132eV sigma_t per Ba of Table 4 (row 1)
    # plus the 7.28b per F2 they subtracted from the BaF2 totals.
    E, s, e = [ 0.57e-3 ], [ 9.24 ], [ 0.07 ]
    r = { x['No'] : x for x in rows( 'koester1985_table4.csv' ) }['1']
    for k in ( '1.26', '5.19', '18.8', '132' ):
        v = r[f'E{k}']
        d = len( v.split( '.' )[1] ) if '.' in v else 0
        E.append( float( k ) )
        s.append( round( float( v ) + 7.28, 2 ) )
        e.append( int( r[f'u{k}'] ) / 10**d )
    return np.array( E ), np.array( s ), np.array( e )

def phonondb( key = 'phonondb' ):
    # Results of scripts/phonons.py for phonondb (or 'mp',
    # 'phonondb_nonac').
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def shellmodel():
    # Results of scripts/shellmodel.py.
    return json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                       .read_text() )

def results( key ):
    # Results of phonons.py ('phonondb', 'mp', 'phonondb_nonac') or of
    # shellmodel.py ('shellmodel').
    return shellmodel() if key == 'shellmodel' else phonondb( key )

def branch_deviations( key ):
    # Calculated - measured energy (meV) of each phonon of Hurrell and
    # Minkiewicz, with the nearest calculated branch at its wave vector
    # (linear interpolation in xi): (direction, xi, measured, deviation).
    b = results( key )['bands']
    out = []
    for d, xi, _, e, _ in hurrell():
        f = [ THz_meV * np.interp( xi, b[d]['xi'], y )
              for y in b[d]['branches'] ]
        k = int( np.argmin( [ abs( x - e ) for x in f ] ) )
        out.append( ( d, xi, e, f[k] - e ) )
    return out

def branch_rms( key ):
    # rms of branch_deviations (meV).
    return float( np.sqrt( np.mean( [ x[3]**2 for x in
                                      branch_deviations( key ) ] ) ) )

def thermo( curves ):
    # Harmonic Cv/Cp - 1 at 100, 200 and 298.15K and S/S - 1 at 298.15K
    # against NIST-JANAF (Ba-019), per mol of BaF2.
    E_g = { el : compare.full_curve( *curves[el] ) for el in elements }
    T, cp, S = compare.janaf( 'Ba-019', tmin = 100, tmax = 298.15 )
    res = {}
    for t, c, s in zip( T, cp, S, strict = True ):
        cv = 3 * sum( fractions[el] * compare.cv( *E_g[el], t )
                      for el in elements )
        sv = 3 * sum( fractions[el] * compare.entropy( *E_g[el], t )
                      for el in elements )
        res[f'cv{t:.0f}'] = cv / c - 1
        res[f's{t:.0f}'] = sv / s - 1
    return res

def pct( x, digits = 1 ):
    return f'{100 * x:+.{digits}f}%'

top = """
Barium fluoride (BaF2, frankdicksonite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1641K. From about 1240K
the F ions become mobile (transition in NIST-JANAF at 1240K, another at
1480K), which this file does not describe.

Structure converted from:

   "Second edition. Interscience Publishers,
    New York, New York, Fluorite structure"
   Wyckoff, R. W. G. [Crystal Structures 1, 1963]
   Crystallography Open Database entry 9009004
   https://www.crystallography.net/cod/9009004.html

Its lattice parameter (a=6.2001Aa) is that measured by X-ray powder
diffraction at 26C by Swanson and Tatge [6].

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-1029
"""

vdos_phonopy = """
The VDOS curves were calculated with phonopy [1] from the PBEsol phonon
calculation of mp-1029 (with Born charges) in phonondb [2], at its relaxed
cell (a={cell:.4f}Aa). Its phonon branches are {rms:.1f}meV (rms) from those
measured by inelastic neutron scattering at room temperature [3], and its
sound velocities give a Debye temperature at 0K of {th:.0f}K. {thermo}
"""

vdos_mp = """
The VDOS curves were calculated with phonopy [1] from the force constants of
the Materials Project entry mp-1029 [2] (pheasy, with its Born charges), at
its relaxed cell (a={cell:.4f}Aa). Its phonon branches are {rms:.1f}meV (rms)
from those measured by inelastic neutron scattering at room temperature
[3], and its sound velocities give a Debye temperature at 0K of {th:.0f}K.
{thermo}
"""

vdos_sm = """
The VDOS curves were calculated from the shell model that Hurrell and
Minkiewicz [3] fitted to the phonon branches they measured by inelastic
neutron scattering at room temperature (parameters of their Table 2), on a
mesh of {mesh}^3 wave vectors. Its branches are {rms:.1f}meV (rms) from the
measured ones, and its sound velocities give a Debye temperature at 0K of
{th:.0f}K. {thermo}
"""

vdos_oclimax = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [7] from the phonopy [1] files of phonondb [2], without the
Born charges of the calculation. They start at 5.25meV, and NCrystal
extends them below as E^2. Without Born charges, the phonon branches are
{rms:.1f}meV (rms) from those measured by inelastic neutron scattering at
room temperature [3]. {thermo}
"""

thermo_text = """
The harmonic heat capacity of the curves is {cv100} from that of NIST-JANAF
[4] at 100K and {cv298} at 298.15K (where thermal expansion adds a few per
cent to the measured one), and their entropy at 298.15K is {s298} from it.
Their mean squared displacements at 293K are Ba {mba} and F {mf}Aa^2, while
the values recommended from diffraction at room temperature [5] are
{bba} and {bf}Aa^2.
"""

refs = """
Both sites are cubic (m-3m and -43m), so their displacements are isotropic
(no uij).

References:
 [1]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
{phonondb} [3]: Hurrell, J. P. and Minkiewicz, V. J., "The crystal dynamics
      of barium fluoride", Solid State Communications 8 (1970) 463,
      https://doi.org/10.1016/0038-1098(67)90140-8
 [4]: Chase, M. W., NIST-JANAF Thermochemical Tables, Fourth Edition,
      table Ba-019, Journal of Physical and Chemical Reference Data,
      Monograph 9 (1998), https://janaf.nist.gov/tables/Ba-019.html
 [5]: Butt, N. M., Bashir, J. and Nasir Khan, M., "Compilation of
      temperature factors of cubic compounds", Acta Crystallographica A49
      (1993) 171, https://doi.org/10.1107/S0108767392006974
 [6]: Swanson, H. E. and Tatge, E., "Standard X-ray diffraction powder
      patterns", NBS Circular 539, Volume 1 (1953) 70,
      https://doi.org/10.6028/NBS.CIRC.539v1
{oclimax}"""

url_phonondb = \
    '      https://mdr.nims.go.jp/datasets/6b7104fb-a7cb-45e1-8654-6833b0cc6a8f\n'

ref_phonondb = """\
 [2]: phonondb of A. Togo, PBEsol calculation of BaF2 (mp-1029):
""" + url_phonondb

ref_mp = """\
 [2]: Materials Project, phonons of mp-1029 (force constants, pheasy):
      https://www.materialsproject.org/materials/mp-1029
"""

ref_2018 = """\
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for BaF2 (mp-1029) of its version of 2018-04-17. A later version is
      at:
""" + url_phonondb

ref_oclimax = """\
 [7]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
"""

def fill( s ):
    # Paragraphs of s filled to lines of at most 76 characters.
    return '\n' + '\n\n'.join( textwrap.fill( ' '.join( p.split() ), 76 )
                               for p in s.split( '\n\n' ) if p.strip() ) + '\n'

def text( vdos, curves, key ):
    # Header of the candidate with VDOS curves (vdos text and key of its
    # phonon results: 'phonondb', 'mp', 'shellmodel' or 'phonondb_nonac'
    # for those of NCrystal 4.4.6).
    m = review.msd( review.with_curves( composer( '' ), curves ) )
    b = butt()
    r = thermo( curves )
    ph = results( key )
    th = thermo_text.format(
        cv100 = pct( r['cv100'] ), cv298 = pct( r['cv298'] ),
        s298 = pct( r['s298'] ), mba = m['Ba'], mf = m['F'],
        bba = f'{b["Ba"][0]:.4f}', bf = f'{b["F"][0]:.4f}' )
    body = vdos.format( cell = ph.get( 'cell', a ), th = ph['debye0'],
                        rms = branch_rms( key ), mesh = ph.get( 'mesh' ),
                        thermo = ' '.join( th.split() ) )
    oclimax = 'OCLIMAX' in vdos
    return ( top + fill( body ) + refs.format(
        oclimax = ref_oclimax if oclimax else '',
        phonondb = ref_2018 if oclimax else ref_mp if key == 'mp' else
        ref_phonondb ) )

def composer( text ):
    cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
             'gamma' : 90 }
    return review.composer( text, cell, 225, [ ( 'Ba', 0, 0, 0 ),
                                               ( 'F', 0.25, 0.25, 0.25 ) ] )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def curves( key ):
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', elements )

def main():
    # The file of results/ is that of NCrystal 4.4.6. The header alone
    # keeps its data lines as they are.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    head = text( vdos_oclimax, old(), 'phonondb_nonac' )
    matutils.write_ncmat_text( matutils.with_header( src, head ), fn_oclimax,
                               where = 'output' )
    for f, vdos, key in ( ( fn, vdos_phonopy, 'phonondb' ),
                          ( fn_mp, vdos_mp, 'mp' ),
                          ( fn_sm, vdos_sm, 'shellmodel' ) ):
        c = curves( key )
        matutils.write_ncmat( review.with_curves( composer(
            text( vdos, c, key ) ), c ), f, where = 'output' )
    for lbl, c, key in ( ( 'NCrystal 4.4.6', old(), 'phonondb_nonac' ),
                         ( 'phonondb', curves( 'phonondb' ), 'phonondb' ),
                         ( 'Materials Project', curves( 'mp' ), 'mp' ),
                         ( 'shell model', curves( 'shellmodel' ),
                           'shellmodel' ) ):
        print( lbl, { k : round( float( v ), 4 ) for k, v in
                      thermo( c ).items() },
               f'branches rms {branch_rms( key ):.2f} meV' )

if __name__ == '__main__':
    main()
