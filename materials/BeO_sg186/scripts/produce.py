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





# Writes BeO_sg186.ncmat to results/: the data file of NCrystal as it is (no
# error in cell, density or positions, so no quick fix). Also, in output/,
# the proposed data file BeO_sg186.ncmat: the same data lines with a header
# following docs/ncmat_style.md (matutils.with_header), and data files with
# the same structure and the VDOS curves of the other candidates: phonondb
# mp-2542 (_phonondb.ncmat) and the force constants of the Materials
# Project mp-2542 (_mp.ncmat), the alternatives on the validation page.

import json
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'BeO_sg186.ncmat'
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
elements = ( 'Be', 'O' )
fractions = { 'Be' : 0.5, 'O' : 0.5 }
cell = { 'a' : 2.698, 'b' : 2.698, 'c' : 4.38, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
site_list = [ ( 'Be', 1 / 3, 2 / 3, 0 ), ( 'O', 1 / 3, 2 / 3, 0.378 ) ]
phonondb_uuid = '5a14f80b-4436-4bad-845a-57362adef6b6'
# Room temperature single crystal refinements of Hazen and Finger 1986 with
# anisotropic displacements (crystals 1, 2 and 3), in input/.
HAZEN_RT = ( 'cod_9014120.cif', 'cod_9014858.cif', 'cod_9014411.cif' )

header = """
Beryllium oxide (BeO, bromellite, hexagonal, SG-186 / P6_3mc)

Under usual conditions this phase exists from 0 to 2373K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, Wurtzite structure"
   Wyckoff, R. W. G. (1963) [Crystal Structures 1, 85-237]
   Crystallography Open Database entry 9008861
   https://www.crystallography.net/cod/9008861.html

WRAP The cell and the position of O agree with the refinements of single
crystals at room temperature of Hazen and Finger [HF] (a={ahf:.4f}Aa,
c={chf:.4f}Aa, z(O) from {zlo:.4f} to {zhi:.4f}).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9014120.html
   https://www.crystallography.net/cod/9014858.html
   https://www.crystallography.net/cod/9014411.html
   https://www.crystallography.net/cod/1010526.html
   https://www.materialsproject.org/materials/mp-2542

DYNAMICS

WRAP Both sites have the symmetry 3m. Their displacements are nearly
isotropic (the largest and smallest msd differ by {abe:.0%} for Be and
{ao:.0%} for O in phonondb [PHONONDB] at 293K), so no uij are given.

References:
REFERENCES"""

dyn_endf = """\
WRAP The VDOS curves are those of the thermal scattering data of
ENDF/B-VIII.0 [ENDF] (files tsl-BeinBeO.leapr and tsl-OinBeO.leapr),
developed by the Low Energy Interaction Physics group of North Carolina
State University [NCSU] from VASP forces (GGA, 2x2x2 supercell) with the
PHONON code. The mean phonon energies are {ebe:.1f}meV (Be) and
{eo:.1f}meV (O), against {ebe_pdb:.1f} and {eo_pdb:.1f}meV in phonondb
[PHONONDB]. The harmonic heat capacity differs from the
measured one [FR] by {c20:+.1%} at 20K, {c50:+.1%} at 50K, {c100:+.1%}
at 100K, {c200:+.1%} at 200K and {c298:+.1%} at 298.15K, and the entropy
by {s298:+.1%} at 298.15K. The mean squared
displacements at 293K are {mbe}Aa^2 (Be) and {mo}Aa^2 (O).
"""

dyn_pdb = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the PBEsol
phonon calculation of mp-2542 (with Born charges) in phonondb
[PHONONDB], made at its relaxed cell (a={apdb:.4f}Aa, c={cpdb:.4f}Aa).
The harmonic heat capacity differs from the
measured one [FR] by {c20:+.1%} at 20K, {c50:+.1%} at 50K, {c100:+.1%}
at 100K, {c200:+.1%} at 200K and {c298:+.1%} at 298.15K, and the entropy
by {s298:+.1%} at 298.15K. The mean squared displacements at
293K are {mbe}Aa^2 (Be) and {mo}Aa^2 (O).
"""

dyn_mp = """\
WRAP The VDOS curves were calculated with Phonopy [PHONOPY] from the force
constants of mp-2542 of the Materials Project [MP] (pheasy), which have no
non-analytic term (no Born charges), so the longitudinal optical modes
near Gamma are too low. The harmonic heat capacity differs from the
measured one [FR] by {c20:+.1%} at 20K, {c50:+.1%} at 50K, {c100:+.1%}
at 100K, {c200:+.1%} at 200K and {c298:+.1%} at 298.15K, and the entropy
by {s298:+.1%} at 298.15K. The
mean squared displacements at 293K are {mbe}Aa^2 (Be) and {mo}Aa^2 (O).
"""

references = {
    'HF' : """\
Hazen, R. M. and Finger, L. W., "High-pressure and high-temperature
crystal chemistry of beryllium oxide", Journal of Applied Physics 59
(1986) 3728, https://doi.org/10.1063/1.336756""",
    'ENDF' : """\
Brown, D. A. et al., "ENDF/B-VIII.0: The 8th major release of the
nuclear reaction data library ...", Nuclear Data Sheets 148 (2018) 1,
https://doi.org/10.1016/j.nds.2018.02.001""",
    'NCSU' : """\
Hawari, A. I., "Development and validation of temperature dependent
thermal neutron scattering laws for applications and safety
implications in Generation IV reactor designs", final report
DOE/SF/22514, North Carolina State University (2008),
https://doi.org/10.2172/934786""",
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)""",
    'PHONONDB' : f"""\
phonondb of A. Togo, BeO (mp-2542):
https://mdr.nims.go.jp/datasets/{phonondb_uuid}""",
    'MP' : """\
Materials Project, phonons of BeO (mp-2542):
https://www.materialsproject.org/materials/mp-2542""",
    'FR' : """\
Furukawa, G. T. and Reilly, M. L., "Heat capacity and thermodynamic
properties of beryllium oxide, BeO, from 15 to 370 K", NBS Report 9905
(1968) 28, https://doi.org/10.6028/nbs.rpt.9905""" }

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def phonopy():
    return json.loads( out( 'phonons.json' ).read_text() )

def cif_values( f ):
    # a, c and z(O) of a CIF file of Hazen and Finger in input/.
    import NCrystal.cifutils as ncc
    cif = ncc.CIFLoader( inp( f ).read_text(), quiet = True )
    z = next( s['position'][2] for s in cif.sites
              if s['composition'][0][1] == 'O' )
    return cif.cellsg['a'], cif.cellsg['c'], z

def hazen_rt():
    # Cell and range of z(O) of the room temperature refinements.
    v = [ cif_values( f ) for f in HAZEN_RT ]
    a = { x[0] for x in v }
    c = { x[1] for x in v }
    assert len( a ) == 1 and len( c ) == 1, ( a, c )
    zs = [ x[2] for x in v ]
    return { 'ahf' : a.pop(), 'chf' : c.pop(), 'zlo' : min( zs ),
             'zhi' : max( zs ) }

def anisotropy():
    # Anisotropy (matutils.anisotropy) of the displacements of phonondb at
    # 293K, per site.
    s = phonopy()['phonondb']['sites']
    return { el : matutils.anisotropy( [ a['U'] for a in s[el]['axes'] ] )
             for el in elements }

def text( dyn, **kw ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation, paragraphs starting with WRAP refilled.
    an = anisotropy()
    t = header.replace( '{', '{{' ).replace( '}', '}}' )
    for k in ( 'ahf:.4f', 'chf:.4f', 'zlo:.4f', 'zhi:.4f', 'abe:.0%',
               'ao:.0%' ):
        t = t.replace( '{{' + k + '}}', '{' + k + '}' )
    t = t.format( **hazen_rt(), abe = an['Be'], ao = an['O'] )
    t = t.replace( 'DYNAMICS', dyn.format( **kw ).strip( '\n' ) )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    t = t.replace( 'REFERENCES', '\n'.join( refs ) )
    return '\n\n'.join( textwrap.fill( ' '.join( p[5:].split() ), 76 )
                        if p.startswith( 'WRAP ' ) else p
                        for p in t.split( '\n\n' ) )

def fr_ratios( f ):
    # Harmonic Cv at 20, 50, 100, 200 and 298.15K and entropy at 298.15K of
    # data file f over the Cp and S of Furukawa and Reilly (Table 2, per mol
    # BeO), minus 1.
    import csv
    rows = { float( r['T_K'] ) : r for r in csv.DictReader(
        line for line in inp( 'furukawa1968_table2.csv' ).read_text()
        .splitlines() if not line.startswith( '#' ) ) }
    out = {}
    for t in ( 20, 50, 100, 200, 298.15 ):
        cp = 4.184 * float( rows[t]['Cp_cal_per_K_mol'] )
        out[f'c{int( t )}'] = 2 * compare.cv_file( f, [ t ] )[0] / cp - 1
    s = 4.184 * float( rows[298.15]['S_cal_per_K_mol'] )
    out['s298'] = 2 * compare.entropy_file( f, [ 298.15 ] )[0] / s - 1
    return out

def msd_mean_energy( f, t = 293.0 ):
    # msd (Aa^2, 4 digits) and mean phonon energy (meV) per element.
    m = review.load( f, temp = t )
    out = {}
    for ai in m.info.atominfos:
        el = ai.atomData.displayLabel()
        E, g = compare.full_vdos( f, el )
        out[el] = ( f'{ai.msd:.5f}', 1e3 * np.trapezoid( E * g, E ) )
    return out

def numbers( f ):
    r = fr_ratios( f )
    m = msd_mean_energy( f )
    return dict( r, mbe = m['Be'][0], mo = m['O'][0], ebe = m['Be'][1],
                 eo = m['O'][1] )

def candidate( key, dyn, filename, **kw ):
    # Data file in output/ with the curves of output/vdos_<key>.txt and the
    # dynamics text dyn (its numbers from a first version without them).
    curves = review.ncmat_curves( out( f'vdos_{key}.txt' ), elements )
    tmp = review.with_curves( review.composer(
        text( '' ), cell, 186, site_list ), curves )
    f = matutils.write_ncmat( tmp, filename, where = 'output' )
    comp = review.with_curves( review.composer(
        text( dyn, **numbers( f ), **kw ), cell, 186, site_list ), curves )
    return matutils.write_ncmat( comp, filename, where = 'output' )

def main():
    src = inp( fn )
    matutils.write_ncmat_text( src.read_text(), fn )
    pdb = phonopy()['phonondb']
    f = candidate( 'phonondb', dyn_pdb, fn_pdb, apdb = pdb['cell'][0],
                   cpdb = pdb['cell'][2] )
    candidate( 'mp', dyn_mp, fn_mp )
    e_pdb = msd_mean_energy( f )
    txt = text( dyn_endf, **numbers( src ), ebe_pdb = e_pdb['Be'][1],
                eo_pdb = e_pdb['O'][1] )
    matutils.write_ncmat_text( matutils.with_header( src, txt ), fn,
                               where = 'output' )

if __name__ == '__main__':
    main()
