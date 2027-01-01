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


# Writes CaF2_sg225_CalciumFlouride.ncmat as it is in NCrystal 4.4.6 (no
# error of its data that a quick fix would correct). In output/: the data
# file proposed instead (the same name, a header following
# docs/ncmat_style.md and VDOS curves made with phonopy from the phonondb
# entry, scripts/phonons.py), and CaF2_sg225_CalciumFlouride_oclimax.ncmat,
# the data lines of NCrystal 4.4.6 with that header (the proposal if the
# VDOS curves are kept), and CaF2_sg225_CalciumFlouride_mp.ncmat with the
# VDOS curves of the Materials Project force constants (both extra data
# files of the validation page).
# Also the measured values the headers and plots use.

import csv
import json
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'CaF2_sg225_CalciumFlouride.ncmat'
fn_oclimax = 'CaF2_sg225_CalciumFlouride_oclimax.ncmat'
fn_mp = 'CaF2_sg225_CalciumFlouride_mp.ncmat'
elements = ( 'Ca', 'F' )
fractions = { 'Ca' : 1 / 3, 'F' : 2 / 3 }
a = 5.4631
cal = 4.184

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def huffman():
    # T (K) and Cp (J/(K mol CaF2)) of Table I of Huffman and Norwood
    # (1960), single crystal, 3.6 to 30K, sorted by T. The table gives
    # 1e-3 cal/(K mol) from 3 to 8K and cal/(K mol) from 14 to 30K, per mol
    # of CaF2 (their Debye law has the factor 3 for the atoms of CaF2).
    scale = { '1e-3 cal/(mole K)' : 1e-3, 'cal/(mole K)' : 1.0 }
    r = sorted( ( float( x['T_K'] ), float( x['Cp'] ) * scale[x['unit']] )
                for x in rows( 'huffman1960_table1.csv' ) )
    return np.array( [ t for t, _ in r ] ), cal * np.array(
        [ c for _, c in r ] )

def huffman_elastic():
    # {T (K): (density (g/cm3), c11, c44, c12 (GPa))} of Table II of
    # Huffman and Norwood (1960), 1e11 dyn/cm2 = 10 GPa.
    return { float( x['T_K'] ) : ( float( x['density_g_cm3'] ),
                                   *( 10 * float( x[k] ) for k in
                                      ( 'c11', 'c44', 'c12' ) ) )
             for x in rows( 'huffman1960_table2.csv' ) }

def todd():
    # T (K) and Cp (J/(K mol CaF2)) of Table I of Todd (1949), natural
    # crystals, 53 to 297K, without the extrapolated row at 298.16K.
    r = [ ( float( x['T_K'] ), float( x['Cp_cal_per_deg_mol'] ) )
          for x in rows( 'todd1949_table1.csv' ) if not x['note'] ]
    return np.array( [ t for t, _ in r ] ), cal * np.array(
        [ c for _, c in r ] )

def todd_entropy():
    # Entropy at 298.16K of Todd (1949, Table II), J/(K mol CaF2), and its
    # uncertainty (of which 0.64 cal/(K mol) are extrapolated below 51K).
    r = { x['row_label'] : x for x in rows( 'todd1949_table2.csv' ) }
    return cal * float( r['S298.16']['value'] ), cal * float(
        r['S298.16']['esd'] )

todd_s298 = todd_entropy()

def cheetham():
    # {element: (msd, uncertainty)} (Aa^2) from B of Table 4 of Cheetham et
    # al. (1971): neutron powder diffraction, room temperature.
    b = { x['row_label'] : ( float( x['value'] ), float( x['esd'] or 0 ) )
          for x in rows( 'cheetham1971_table4.csv' ) }
    return { el : tuple( v / ( 8 * np.pi**2 ) for v in b[k] )
             for el, k in ( ( 'Ca', 'B(M)' ), ( 'F', 'B(F or O)' ) ) }

def butt():
    # {element: (msd, uncertainty)} (Aa^2) from the recommended B at 293K of
    # Butt et al. (1993, Table 1, row CaF2), weighted means of seven studies.
    b = { x['quantity'] : ( float( x['value'] ), float( x['esd'] ) )
          for x in rows( 'butt1993_table1.csv' ) }
    return { el : tuple( v / ( 8 * np.pi**2 ) for v in b[k] )
             for el, k in ( ( 'Ca', 'B+ (Ca)' ), ( 'F', 'B- (F)' ) ) }

KB_ERG = 1.380649e-16   # erg/K

def cooper():
    # {element: msd (Aa^2)} from B of Table 12 of Cooper and Rouse (1971)
    # for CaF2 at room temperature, held fixed there at values calculated
    # from the phonons measured by Elcombe and Pryor (1970), and the
    # temperature (K) of B = 8 pi^2 kT / alpha with their alpha.
    r = { x['quantity'] : x for x in rows( 'cooper1971_table12.csv' ) }
    res, temps = {}, []
    for el, k in ( ( 'Ca', 'M' ), ( 'F', 'F' ) ):
        b = float( r[f'B_{k}']['CaF2'] )
        res[el] = b / ( 8 * np.pi**2 )
        temps.append( b * float( r[f'alpha_{k}']['CaF2'] ) * 1e-12
                      / ( 8 * np.pi**2 * KB_ERG ) )
    return res, temps

def debye0_elastic( T = 4.2 ):
    # Debye temperature (K) of the elastic constants of Huffman and Norwood
    # at T (K), from the sound velocities in 2000 directions, with 3 atoms
    # per CaF2 of 78.075 g/mol.
    rho, c11, c44, c12 = huffman_elastic()[T]
    v = compare.christoffel( compare.elastic_cubic( 1e9 * c11, 1e9 * c12,
                                                    1e9 * c44 ),
                             1e3 * rho, compare.sphere_directions( 2000 ) )
    return compare.debye_from_sound( v, 3 * 6.02214076e23 * 1e6 * rho / 78.075 )

def phonondb( key = 'phonondb' ):
    # Results of scripts/phonons.py for phonondb (or 'mp').
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def ratios( curves ):
    # Harmonic Cv/Cp - 1 at 10 and 30K (Huffman and Norwood, interpolated
    # in log(Cv) against log(T)) and at 95K (Todd), and entropy at 298.16K
    # / that of Todd - 1, of curves.
    T, c = huffman()
    tt, ct = todd()
    E_g = { el : compare.full_curve( *curves[el] ) for el in elements }

    def cv( t ):
        return 3 * sum( fractions[el] * compare.cv( *E_g[el], t )
                        for el in elements )
    s = 3 * sum( fractions[el] * compare.entropy( *E_g[el], 298.16 )
                 for el in elements )
    i95 = int( np.argmin( abs( tt - 95 ) ) )

    def meas( t ):
        return np.exp( np.interp( np.log( t ), np.log( T ), np.log( c ) ) )
    return { 'cv10' : cv( 10.0 ) / meas( 10.0 ) - 1,
             'cv30' : cv( 30.0 ) / meas( 30.0 ) - 1,
             't95' : tt[i95], 'cv95' : cv( tt[i95] ) / ct[i95] - 1,
             's298' : s / todd_s298[0] - 1 }

def pct( x ):
    return f'{100 * x:+.0f}%'

top = """
Calcium fluoride (CaF2, fluorite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1691K. From about 1400K
the F ions become mobile (superionic transition, at 1424K in NIST-JANAF),
which this file does not describe.

Structure converted from:

   "Single-crystal elastic constants of fluorite (CaF2) to 9.3 GPa"
   Speziale, S. and Duffy, T. S. [Physics and Chemistry of Minerals 29, 2002]
   DOI: https://dx.doi.org/10.1007/s00269-002-0250-x
   Crystallography Open Database entry 9007060
   https://www.crystallography.net/cod/9007060.html

Its lattice parameter (a=5.4631Aa) is that of ambient conditions. X-ray
powder diffraction at 298K gives a=5.46321Aa (entry 2300449 below).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9009005.html
   https://www.crystallography.net/cod/5000222.html
   https://www.crystallography.net/cod/2300449.html
   https://www.crystallography.net/cod/1000043.html
   https://www.materialsproject.org/materials/mp-2741
"""

vdos_oclimax = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [8] from the phonopy [1] files of phonondb [2]. They start at
15.6meV, and NCrystal extends them below as E^2, which puts too many
phonons at low energies: their harmonic heat capacity is {cv10} and {cv30}
from the one measured on a single crystal [3] at 10 and 30K (interpolated),
{cv95} from the one of [4] at {t95:g}K, and their entropy at 298.16K is
{s298} from that of [4]. Their mean squared displacements at 293K are
Ca {mca} and F
{mf}Aa^2, while neutron powder diffraction at room temperature gives
{cca} and {cf}Aa^2 [5], the values recommended from seven diffraction
studies [7] {bca} and {bf}Aa^2, and the temperature factors used by
Cooper and Rouse [6] (from the measured phonons) {kca} and {kf}Aa^2.
"""

vdos_phonopy = """
The VDOS curves were calculated with phonopy [1] from the PBEsol phonon
calculation of mp-2741 (with Born charges) in phonondb [2], at its relaxed
cell (a={cell:.4f}Aa). Its sound velocities give a Debye temperature at 0K
of {th:.0f}K, the elastic constants measured at 4.2K [3] {thm:.0f}K. The
harmonic heat capacity of the curves is {cv10} and {cv30} from the one
measured on a single crystal [3] at 10 and 30K (interpolated), {cv95} from
the one of [4]
at {t95:g}K, and their entropy at 298.16K is {s298} from that of [4]: the
phonons are a few per cent too soft. Their mean squared displacements at
293K are Ca {mca} and F {mf}Aa^2, while neutron powder diffraction at room
temperature gives {cca} and {cf}Aa^2 [5], the values recommended from seven
diffraction studies [7] {bca} and {bf}Aa^2, and the temperature factors
used by Cooper and Rouse [6] (from the measured phonons) {kca} and
{kf}Aa^2.
"""

vdos_mp = """
The VDOS curves were calculated with phonopy [1] from the force constants of
the Materials Project entry mp-2741 [2] (pheasy, with its Born charges), at
its relaxed cell (a={cell:.4f}Aa). Its sound velocities give a Debye
temperature at 0K of {th:.0f}K, the elastic constants measured at 4.2K [3]
{thm:.0f}K. The harmonic heat capacity of the curves is {cv10} and {cv30}
from the one measured on a single crystal [3] at 10 and 30K (interpolated),
{cv95} from the one of [4] at {t95:g}K, and their entropy at 298.16K is
{s298} from that of [4]. Their mean squared displacements at 293K are
Ca {mca} and F
{mf}Aa^2, while neutron powder diffraction at room temperature gives {cca}
and {cf}Aa^2 [5], the values recommended from seven diffraction studies
[7] {bca} and {bf}Aa^2, and the temperature factors used by Cooper and
Rouse [6] (from the measured phonons) {kca} and {kf}Aa^2.
"""

refs = """
Both sites are cubic (m-3m and -43m), so their displacements are isotropic
(no uij).

References:
 [1]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
{phonondb} [3]: Huffman, D. R. and Norwood, M. H., "Specific heat and elastic
      constants of calcium fluoride at low temperatures", Physical Review
      117 (1960) 709, https://doi.org/10.1103/PhysRev.117.709
 [4]: Todd, S. S., "Heat capacities at low temperatures and entropies of
      magnesium and calcium fluorides", Journal of the American Chemical
      Society 71 (1949) 4115, https://doi.org/10.1021/ja01180a068
 [5]: Cheetham, A. K., Fender, B. E. F. and Cooper, M. J., "Defect
      structure of calcium fluoride containing excess anions: I. Bragg
      scattering", Journal of Physics C 4 (1971) 3107,
      https://doi.org/10.1088/0022-3719/4/18/016
 [6]: Cooper, M. J. and Rouse, K. D., "A neutron diffraction study of SrF2
      and CaF2", Acta Crystallographica A27 (1971) 622,
      https://doi.org/10.1107/S0567739471001360
 [7]: Butt, N. M., Bashir, J. and Nasir Khan, M., "Compilation of
      temperature factors of cubic compounds", Acta Crystallographica A49
      (1993) 171, https://doi.org/10.1107/S0108767392006974
{oclimax}"""

url_phonondb = \
    '      https://mdr.nims.go.jp/datasets/e656e00b-aeae-46a8-b882-7e828ae0bbb7\n'

ref_phonondb = """\
 [2]: phonondb of A. Togo, PBEsol calculation of CaF2 (mp-2741):
""" + url_phonondb

ref_mp = """\
 [2]: Materials Project, phonons of mp-2741 (force constants, pheasy):
      https://www.materialsproject.org/materials/mp-2741
"""

ref_2018 = """\
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for CaF2 (mp-2741) of its version of 2018-04-17. A later version is
      at:
""" + url_phonondb

ref_oclimax = """\
 [8]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
"""

def fill( s ):
    # Paragraphs of s filled to lines of at most 76 characters.
    return '\n' + '\n\n'.join( textwrap.fill( ' '.join( p.split() ), 76 )
                               for p in s.split( '\n\n' ) if p.strip() ) + '\n'

def text( vdos, curves, key = 'phonondb' ):
    m = review.msd( review.with_curves( composer( '' ), curves ) )
    c = cheetham()
    b = butt()
    k, _ = cooper()
    ph = phonondb( key )
    r = ratios( curves )
    oclimax = 'OCLIMAX' in vdos
    return ( top + fill( vdos.format(
        mca = m['Ca'], mf = m['F'], cca = f'{c["Ca"][0]:.4f}',
        cf = f'{c["F"][0]:.4f}', bca = f'{b["Ca"][0]:.4f}',
        bf = f'{b["F"][0]:.4f}', kca = f'{k["Ca"]:.5f}',
        kf = f'{k["F"]:.5f}', cell = ph['cell'], th = ph['debye0'],
        thm = debye0_elastic(), t95 = r['t95'],
        **{ k : pct( r[k] ) for k in ( 'cv10', 'cv30', 'cv95', 's298' ) } ) )
             + refs.format( oclimax = ref_oclimax if oclimax else '',
                            phonondb = ref_2018 if oclimax else
                            ref_mp if key == 'mp' else ref_phonondb ) )

def composer( text ):
    cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
             'gamma' : 90 }
    return review.composer( text, cell, 225, [ ( 'Ca', 0, 0, 0 ),
                                               ( 'F', 0.25, 0.25, 0.25 ) ] )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def phonopy_curves( key = 'phonondb' ):
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', elements )

def main():
    # The file of results/ is that of NCrystal 4.4.6. The header alone
    # keeps its data lines as they are.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    head = text( vdos_oclimax, old() )
    matutils.write_ncmat_text( matutils.with_header( src, head ), fn_oclimax,
                               where = 'output' )
    cur = phonopy_curves()
    matutils.write_ncmat( review.with_curves(
        composer( text( vdos_phonopy, cur ) ), cur ), fn, where = 'output' )
    mp = phonopy_curves( 'mp' )
    matutils.write_ncmat( review.with_curves(
        composer( text( vdos_mp, mp, 'mp' ) ), mp ), fn_mp, where = 'output' )
    print( f'Debye temperature at 0K of the elastic constants at 4.2K: '
           f'{debye0_elastic():.1f}K, at 300K: {debye0_elastic( 300 ):.1f}K' )
    for lbl, c in ( ( 'OCLIMAX', old() ), ( 'phonopy', cur ),
                    ( 'Materials Project', mp ) ):
        print( lbl, { k : round( float( v ), 4 ) for k, v in
                      ratios( c ).items() } )

if __name__ == '__main__':
    main()
