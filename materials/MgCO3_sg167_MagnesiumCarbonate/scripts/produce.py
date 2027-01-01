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


# Writes MgCO3_sg167_MagnesiumCarbonate.ncmat to results/: the data file of
# NCrystal as it is (no error that needs a quick fix was found). Also, in
# output/, the proposed data file MgCO3_sg167_MagnesiumCarbonate.ncmat:
# structure of Maslen et al. 1995 with the c of the paper (15.007Aa, the
# COD entry has 15.002Aa), the shapes of their measured anisotropic
# displacements (uij), VDOS curves of the Materials Project force
# constants, header following docs/ncmat_style.md. And the same with the
# other VDOS curves of the Materials Project (fn_other) and with those of
# phonondb (MgCO3_sg167_MagnesiumCarbonate_phonondb.ncmat), shown on the
# validation page.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, phonons, review

fn = 'MgCO3_sg167_MagnesiumCarbonate.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
# The calculation behind the proposed file, 'mp' (with the non-analytic
# term) or 'mp_nonac' (without it), and the other one. The choice between
# the two is open (open.json): the page is written for 'mp'.
proposed = 'mp'
other = 'mp_nonac' if proposed == 'mp' else 'mp'
fn_other = fn.replace( '.ncmat', f'_{other}.ncmat' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/461961af-f73e-4665-9e6e-'
                 '2c17a2b0bb4b' )
mp_url = 'https://www.materialsproject.org/materials/mp-5348'

# Maslen et al. 1995, Table 2 and 3 (295K): cell, x of O, and U11, U33 of
# Mg and C, U11, U22, U33, U13 of O (Aa^2). The other uij follow from the
# site symmetries: U22 = U11, U12 = U11/2 (Mg on -3, C on 32), U12 = U22/2,
# U23 = 2 U13 (O on 2 along a). U13 = U23 = 0 for Mg and C.
cell = { 'a' : 4.632, 'b' : 4.632, 'c' : 15.007, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
x_o = 0.27748
uij = { 'Mg' : [ 0.00623, 0.00623, 0.0075, 0.003115, 0, 0 ],
        'C' : [ 0.0056, 0.0056, 0.0059, 0.0028, 0, 0 ],
        'O' : [ 0.00548, 0.0077, 0.0096, 0.00385, -0.00057, -0.00114 ] }
positions = { 'Mg' : ( 0, 0, 0 ), 'C' : ( 0, 0, 0.25 ),
              'O' : ( x_o, 0, 0.25 ) }

header = """
Magnesium carbonate (MgCO3, magnesite, trigonal, SG-167 / R-3c)

Under usual conditions this phase exists from 0 to about {tdec:.0f}K, where it
decomposes into MgO and CO2 under 1 bar of CO2.

Structure converted from:

   "Electron density and optical anisotropy in rhombohedral carbonates.
    III. Synchrotron X-ray studies of CaCO3, MgCO3 and MnCO3"
   Maslen, E. N., Streltsov, V. A., Streltsova, N. R. and Ishizawa, N.
   [Acta Crystallographica B 51, 1995]
   DOI: https://dx.doi.org/10.1107/S0108768195006434
   Crystallography Open Database entry 9007692
   https://www.crystallography.net/cod/9007692.html

The cell is that of the paper, a=4.632Aa and c=15.007Aa at 295K (the
entry has c=15.002Aa).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9000971.html
   https://www.crystallography.net/cod/9000380.html
   https://www.crystallography.net/cod/2101057.html
   https://www.materialsproject.org/materials/mp-5348

{vdos}
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: {ref2}

The shapes of the anisotropic displacements (uij) are those measured by
Maslen et al. at 295K. Only the shapes are used, the magnitudes follow
from the VDOS curves: at 293K their mean squared displacements are
{msd_mg}, {msd_c} and {msd_o}Aa^2 for Mg, C and O. Measured Ueq:
{maslen}Aa^2 (Maslen et al., 295K),
{markgraf}Aa^2 (Markgraf and Reeder, Am. Mineral. 70,
1985, 297K).

{softness}
"""

vdos_mp = """\
The VDOS curves were calculated with Phonopy[1] from the force constants
of the Materials Project for mp-5348 [2] (pheasy), made at its relaxed cell
(a={a:.3f}Aa, c={c:.3f}Aa), {nac}.
"""
nac_text = { 'mp' : 'with the non-analytic term from the Born charges\nof'
             ' the same calculation',
             'mp_nonac' : 'without the non-analytic term (no LO-TO\n'
             'splitting)' }

vdos_phonondb = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-5348 (with Born charges) in phonondb [2], made at its
relaxed cell (a={a:.3f}Aa, c={c:.3f}Aa).
"""

ref_mp = """Materials Project, phonons of mp-5348:
      https://www.materialsproject.org/materials/mp-5348"""

ref_phonondb = """\
Kyoto University database of phonon calculations (phonondb), files
      for MgCO3 (mp-5348):
    {url}"""

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def read_csv( name ):
    # Rows of a CSV file of input/ (comment lines skipped) as dicts of floats
    # (or strings where not numbers).
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    keys = lines[0].split( ',' )
    def num( s ):
        try:
            return float( s )
        except ValueError:
            return s
    return [ { k : num( v ) for k, v in zip( keys, ln.split( ',' ),
                                             strict = True ) }
             for ln in lines[1:] ]

def decomposition():
    # Temperature (K) where MgCO3 -> MgO + CO2 (1 bar) has zero Gibbs energy
    # of reaction: Gibbs energy of formation of MgCO3 of Robie and Hemingway
    # 1995, those of MgO and CO2 of NIST-JANAF (linear interpolation).
    r = read_csv( 'robie1995_magnesite.csv' )
    T = np.array( [ x['T_K'] for x in r ] )
    g = np.array( [ x['DfG_kJ'] for x in r ] )
    dg = sum( np.interp( T, *review._janaf_dfg( t ) )
              for t in ( 'Mg-008', 'C-095' ) ) - g
    i = np.nonzero( np.diff( np.sign( dg ) ) )[0][0]
    return float( T[i] - dg[i] * ( T[i+1] - T[i] ) / ( dg[i+1] - dg[i] ) )

def cif_uij( name ):
    # Cell (a, b, c, alpha, beta, gamma), x of O and uij (CIF convention)
    # per element of a CIF file of input/ (sites Mg, C and O).
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    cel = [ float( next( ln.split()[1] for ln in lines
                         if ln.startswith( f'_cell_{k}' ) ).split( '(' )[0] )
            for k in ( 'length_a', 'length_b', 'length_c', 'angle_alpha',
                       'angle_beta', 'angle_gamma' ) ]
    u, x = {}, None
    for ln in lines:
        p = ln.split()
        if len( p ) == 7 and p[0] in ( 'Mg', 'C', 'O' ):
            u[p[0]] = [ float( v.split( '(' )[0] ) for v in p[1:] ]
        if len( p ) == 4 and p[0] == 'O':
            x = float( p[1].split( '(' )[0] )
    return cel, x, u

def ueq( name ):
    # Ueq (Aa^2) per element of a CIF file of input/.
    cel, _, u = cif_uij( name )
    return { el : review.ueq( cel, v ) for el, v in u.items() }

def curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1 )
             for el in ( 'Mg', 'C', 'O' ) }

def composer( text, vdos ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '167:h' )
    comp.set_atomsites( [ ( el, *positions[el], uij[el] )
                          for el in ( 'Mg', 'C', 'O' ) ] )
    for el, v in vdos.items():
        comp.set_dyninfo_vdos( el, *v )
    return comp

def msd293( comp ):
    info = comp.load( 'temp=293K;comp=bragg' ).info
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def cv_deviation( comp ):
    # Smallest and largest Cv/Cp-1 against Hemingway et al. 1977 from 25 to
    # 100K and from 100 to 300K.
    f = matutils.subdir( 'output' ) / '_tmp_cv.ncmat'
    f.write_text( comp.create_ncmat() )
    rows = read_csv( 'hemingway1977_table6.csv' )
    out = []
    for t0, t1 in ( ( 25, 100 ), ( 100, 300 ) ):
        r = [ x for x in rows if t0 <= x['T_K'] <= t1 ]
        d = compare.cv_file( f, [ x['T_K'] for x in r ] ) * 5 / np.array(
            [ x['Cp'] for x in r ] ) - 1
        out.append( ( float( d.min() ), float( d.max() ) ) )
    f.unlink()
    return out

def three( u ):
    return f'{u["Mg"]:.4f}, {u["C"]:.4f} and {u["O"]:.4f}'

def text_for( key ):
    ph = phonopy_results()[key]
    a, c = ph['a_hex'], ph['c_hex']
    if key.startswith( 'mp' ):
        vdos = vdos_mp.format( a = a, c = c, nac = nac_text[key] )
        ref2 = ref_mp
    else:
        vdos = vdos_phonondb.format( a = a, c = c )
        ref2 = ref_phonondb.format( url = phonondb_url )
    cur = curves( key )
    comp = composer( '', cur )
    m = msd293( comp )
    ue = ueq( 'cod_9000971.cif' )
    um = ueq( 'cod_9007692.cif' )
    ( a0, a1 ), ( b0, b1 ) = cv_deviation( comp )
    softness = (
        'The harmonic heat capacity of the VDOS curves differs from the\n'
        f'measured Cp by {100 * a0:+.0f} to {100 * a1:+.0f}% from 25 to 100K,'
        f' and by {100 * b0:+.1f} to\n{100 * b1:+.1f}% from 100 to 300K'
        ' (Hemingway et al., J. Research U.S.\nGeol. Survey 5, 1977, 797,'
        ' synthetic magnesite).' )
    text = header.format( tdec = round( decomposition(), -1 ), vdos = vdos,
                          ref2 = ref2,
                          msd_mg = f'{m["Mg"]:.4f}', msd_c = f'{m["C"]:.4f}',
                          msd_o = f'{m["O"]:.4f}', maslen = three( um ),
                          markgraf = three( ue ),
                          softness = softness )
    return composer( text, cur )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    for key, f in ( ( proposed, fn ), ( 'phonondb', fn_phonondb ),
                    ( other, fn_other ) ):
        matutils.write_ncmat( text_for( key ), f, where = 'output' )

if __name__ == '__main__':
    main()
