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



# Writes ThO2_sg225_ThoriumDioxide.ncmat as it is in NCrystal 4.4.6 (no
# error of its data that a quick fix would correct). In output/: the data
# file proposed instead (the same name, a header following
# docs/ncmat_style.md and the VDOS curves of PROPOSED below), the other
# candidates (ThO2_sg225_ThoriumDioxide_<key>.ncmat for the keys of
# CANDIDATES, extra data files of the validation page), and
# ThO2_sg225_ThoriumDioxide_oclimax.ncmat, the data lines of NCrystal 4.4.6
# with that header (the proposal if the VDOS curves are kept).
# Also the measured values the headers and plots use.

import csv
import json
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'ThO2_sg225_ThoriumDioxide.ncmat'
fn_oclimax = 'ThO2_sg225_ThoriumDioxide_oclimax.ncmat'
elements = ( 'Th', 'O' )
fractions = { 'Th' : 1 / 3, 'O' : 2 / 3 }
a = 5.5997
cal = 4.184
# VDOS candidates other than the curves of NCrystal 4.4.6: key -> file in
# output/ with the curves (scripts/phonons.py, scripts/shellmodel.py).
CANDIDATES = { 'clausen' : 'vdos_clausen.txt',
               'phonondb' : 'vdos_phonondb.txt', 'mp' : 'vdos_mp.txt' }
PROPOSED = 'phonondb'

def fn_of( key ):
    # The data file (in output/) of a candidate.
    return fn if key == PROPOSED else fn.replace( '.ncmat', f'_{key}.ncmat' )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def osborne():
    # T (K) and Cp (J/(K mol ThO2)) of Table I of Osborne and Westrum
    # (1953): all measured points, sorted by T.
    r = sorted( ( float( x['T_K'] ), float( x['Cp_cal_per_deg_mol'] ) )
                for x in rows( 'osborne1953_table1.csv' ) )
    return np.array( [ t for t, _ in r ] ), cal * np.array(
        [ c for _, c in r ] )

def willis():
    # [(T (K), crystal, {element: (msd, esd)} (Aa^2))] from B of Table 5 of
    # Willis (1963), neutron diffraction on two single crystals (I and J), in
    # the order of the table. The extinction correction was adjusted to give
    # the values at 20 C of part I of the study (p. 136), which Table 5
    # repeats for both crystals: they are one value, kept once (with the esd
    # of crystal I) as crystal 'part I'.
    out = []
    for x in rows( 'willis1963_table5.csv' ):
        cr = x['crystal']
        if x['T_C'] == '20':
            if cr != 'I':
                continue
            cr = 'part I'
        out.append( ( float( x['T_C'] ) + 273.15, cr, {
            el : ( float( x[f'B_{el}'] ) / ( 8 * np.pi**2 ),
                   float( x[f'B_{el}_esd'] ) / ( 8 * np.pi**2 ) )
            for el in elements } ) )
    return out

def phonopy( key = 'phonondb' ):
    # Results of scripts/phonons.py ('phonondb' or 'mp').
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def shellmodel():
    # Results of scripts/shellmodel.py.
    return json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                       .read_text() )

def ratios( curves ):
    # Harmonic Cv/Cp - 1 at about 21, 50 and 100 K (the nearest measured
    # points of Osborne and Westrum) of curves.
    T, c = osborne()
    E_g = { el : compare.full_curve( *curves[el] ) for el in elements }

    def cv( t ):
        return 3 * sum( fractions[el] * compare.cv( *E_g[el], t )
                        for el in elements )
    out = {}
    for t in ( 21, 50, 100 ):
        i = int( np.argmin( abs( T - t ) ) )
        out[f't{t}'] = T[i]
        out[f'cv{t}'] = cv( T[i] ) / c[i] - 1
    return out

def waschkowski():
    # The total cross section of Th at 1.26eV of Waschkowski et al. (1989),
    # EXFOR 22138002, against that of NCrystal for a free Th atom (free
    # scattering plus capture, 1/v), as a percentage below.
    import NCrystal as NC
    d = json.loads( ( matutils.subdir( 'input' ) / 'exfor_22138002.json' )
                    .read_text() )['data']['data']
    i = d[0].index( 1.26 )
    info = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    th = next( x.atomData for x in info.atominfos
               if x.atomData.displayLabel() == 'Th' )
    free = th.freeScatteringXS() + th.captureXS() * ( 0.0253 / 1.26 )**0.5
    return f'{100 * ( 1 - d[2][i] / free ):.0f}%'

def pct( x, digits = 1 ):
    s = f'{100 * x:+.{digits}f}%'
    return s[1:] if float( s[:-1] ) == 0 else s # no sign on 0.0%

top = """
Thorium dioxide (ThO2, thoria, thorianite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 3643K (melting point
[1]).

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York
    Fluorite structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9009046
   https://www.crystallography.net/cod/9009046.html

Its lattice parameter (a=5.5997Aa) is that of room temperature.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1537721.html
   https://www.crystallography.net/cod/1541590.html
   https://www.materialsproject.org/materials/mp-643
"""

vdos_oclimax = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [8] from the phonopy [2] files of phonondb [3]. They start at
9.5meV (Th) and 10.5meV (O), and NCrystal extends them below as E^2. Their
harmonic heat capacity is {cv21}, {cv50} and {cv100} from the one measured
[4] at {t21:g}, {t50:g} and {t100:g}K. Their mean squared displacements at
293K are Th {mth} and O {mo}Aa^2, while neutron diffraction on single
crystals at room temperature gives {wth} and {wo}Aa^2 [5].
"""

vdos_clausen = """
The VDOS curves were calculated from the shell model of [6], which was
fitted to the phonon dispersion measured at 293K by inelastic neutron
scattering on a single crystal and to the optical zone centre energies,
with the parameters of its Table 1 and the cell of room temperature. The
elastic constants of this calculation (c11, c12 and c44 of {e11}, {e12} and
{e44}GPa) are above those of Table 1 ({p11}, {p12} and {p44}GPa), so its
acoustic phonons are stiffer than those of the published model. Its
harmonic heat capacity is {cv21}, {cv50} and {cv100} from the one measured
[4] at {t21:g}, {t50:g} and {t100:g}K. Its mean squared displacements at
293K are Th {mth} and O {mo}Aa^2, while neutron diffraction on single
crystals at room temperature gives {wth} and {wo}Aa^2 [5].
"""

vdos_phonondb = """
The VDOS curves were calculated with phonopy [2] from the PBEsol phonon
calculation of mp-643 (with Born charges) in phonondb [3], at its relaxed
cell (a={cell:.4f}Aa). Their harmonic heat capacity is {cv21}, {cv50} and
{cv100} from the one measured [4] at {t21:g}, {t50:g} and {t100:g}K. Above
25K the measured heat capacity has a probable error of 0.1%, and a harmonic
heat capacity can only be below it: the phonon energies are somewhat too
low. Their mean squared displacements at 293K are Th {mth} and O {mo}Aa^2,
while neutron diffraction on single crystals at room temperature gives
{wth} and {wo}Aa^2 [5]. The lowest phonon energies at X and L are {dx} and
{dl} from those of the shell model [6], fitted to the dispersion measured
by inelastic neutron scattering at 293K, as calculated here from its Table
1 (stiffer than the published model near the zone centre).
"""

vdos_mp = """
The VDOS curves were calculated with phonopy [2] from the force constants
and Born charges of the Materials Project entry mp-643 [3] (pheasy, so
with the LO-TO splitting), at its relaxed cell (a={cell:.4f}Aa). Their
harmonic heat capacity is {cv21}, {cv50} and {cv100} from the one
measured [4] at {t21:g}, {t50:g} and {t100:g}K. Above 25K the measured
heat capacity has a probable error of 0.1%, and a harmonic heat capacity
can only be below it: the phonon energies are somewhat too low. Their mean
squared displacements at 293K are Th {mth} and O {mo}Aa^2, while neutron
diffraction on single crystals at room temperature gives {wth} and
{wo}Aa^2 [5]. The lowest phonon energies at X and L are {dx} and {dl}
from those of the shell model [6], fitted to the dispersion measured by
inelastic neutron scattering at 293K, as calculated here from its Table 1
(stiffer than the published model near the zone centre).
"""

TEXTS = { 'oclimax' : vdos_oclimax, 'clausen' : vdos_clausen,
          'phonondb' : vdos_phonondb, 'mp' : vdos_mp }

refs = """
Both sites are cubic (m-3m and -43m), so their displacements are isotropic
(no uij).

NCrystal uses the bound coherent scattering length of Th measured with
slow neutrons (10.31fm). The total cross section of Th measured at 1.26eV
[7] is {wa} below that of NCrystal for a free Th atom, so the total cross
section of ThO2 is overestimated at epithermal energies.

References:
 [1]: Fink, J. K., Chasanov, M. G. and Leibowitz, L., "Thermophysical
      properties of thorium and uranium systems for use in reactor safety
      analysis", report ANL-CEN-RSD-77-1 (1977),
      https://doi.org/10.2172/5291605
 [2]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
{phonondb} [4]: Osborne, D. W. and Westrum, E. F., "The heat capacity of thorium
      dioxide from 10 to 305 K. The heat capacity anomalies in uranium
      dioxide and neptunium dioxide", Journal of Chemical Physics 21
      (1953) 1884, https://doi.org/10.1063/1.1698683
 [5]: Willis, B. T. M., "Neutron diffraction studies of the actinide
      oxides II. Thermal motions of the atoms in uranium dioxide and
      thorium dioxide between room temperature and 1100 C", Proceedings of
      the Royal Society A 274 (1963) 134,
      https://doi.org/10.1098/rspa.1963.0118
{clausen} [7]: Waschkowski, W., Knopf, K. and Koester, L., "Streuung langsamer
      Neutronen an Thorium", Zeitschrift fuer Naturforschung A 44 (1989)
      173, https://doi.org/10.1515/zna-1989-0302
{oclimax}"""

url_phonondb = \
    '      https://mdr.nims.go.jp/datasets/c8f67770-6b6e-414f-b41a-8b1ae1236295\n'

ref_phonondb = """\
 [3]: phonondb of A. Togo, PBEsol calculation of ThO2 (mp-643):
""" + url_phonondb

ref_mp = """\
 [3]: Materials Project, phonons of mp-643 (force constants and Born
      charges, pheasy):
      https://www.materialsproject.org/materials/mp-643
"""

ref_2018 = """\
 [3]: Kyoto University database of phonon calculations (phonondb), files
      for ThO2 (mp-643) of its version of 2018-04-17. A later version is
      at:
""" + url_phonondb

ref_clausen = """\
 [6]: Clausen, K., Hayes, W., Macdonald, J. E., Osborn, R., Schnabel, P.
      G., Hutchings, M. T. and Magerl, A., "Inelastic neutron scattering
      investigation of the lattice dynamics of ThO2 and CeO2", Journal of
      the Chemical Society, Faraday Transactions 2 83 (1987) 1109,
      https://doi.org/10.1039/F29878301109
"""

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

def text( key, curves ):
    m = review.msd( review.with_curves( composer( '' ), curves ) )
    w = willis()[0][2]
    r = ratios( curves )
    cell = phonopy( key )['cell'] if key in ( 'phonondb', 'mp' ) else a
    dx = dl = ''
    if key in ( 'phonondb', 'mp' ):
        sm = shellmodel()['bands']
        b = phonopy( key )['bands']
        dx, dl = ( pct( min( y[-1] for y in b[d]['branches'] )
                        / min( y[-1] for y in sm[d]['branches'] ) - 1 )
                   for d in ( 'Gamma-X', 'Gamma-L' ) )
    sm = shellmodel()
    el = { f'e{k[1:]}' : f'{v:.0f}' for k, v in sm['elastic_GPa'].items() }
    el.update( { f'p{k[1:]}' : f'{10 * sm["derived"][k][1]:.0f}'
                 for k in ( 'c11', 'c12', 'c44' ) } )
    s = ( top + fill( TEXTS[key].format(
        mth = m['Th'], mo = m['O'], wth = f'{w["Th"][0]:.4f}',
        wo = f'{w["O"][0]:.4f}', cell = cell, dx = dx, dl = dl, **el,
        **{ k : v for k, v in r.items() if k.startswith( 't' ) },
        **{ k : pct( v ) for k, v in r.items() if k.startswith( 'cv' ) } ) )
          + refs.format( oclimax = ref_oclimax if key == 'oclimax' else '',
                         wa = waschkowski(),
                         clausen = '' if key == 'oclimax' else ref_clausen,
                         phonondb = ref_2018 if key == 'oclimax' else
                         ref_mp if key == 'mp' else ref_phonondb ) )
    # The header alone does not cite the shell model [6]: number its
    # references without a gap.
    return s.replace( '[7]', '[6]' ).replace( '[8]', '[7]' ) \
        if key == 'oclimax' else s

def composer( text ):
    cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
             'gamma' : 90 }
    return review.composer( text, cell, 225, [ ( 'Th', 0, 0, 0 ),
                                               ( 'O', 0.25, 0.25, 0.25 ) ] )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def curves_of( key ):
    if key == 'oclimax':
        return old()
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / CANDIDATES[key], elements )

def main():
    # The file of results/ is that of NCrystal 4.4.6. The header alone
    # keeps its data lines as they are.
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    matutils.write_ncmat_text( matutils.with_header(
        src, text( 'oclimax', old() ) ), fn_oclimax, where = 'output' )
    for key in CANDIDATES:
        c = curves_of( key )
        matutils.write_ncmat( review.with_curves( composer( text( key, c ) ),
                                                  c ), fn_of( key ),
                              where = 'output' )
    for key in ( 'oclimax', *CANDIDATES ):
        print( key, { k : round( float( v ), 4 ) for k, v in
                      ratios( curves_of( key ) ).items() } )

if __name__ == '__main__':
    main()
