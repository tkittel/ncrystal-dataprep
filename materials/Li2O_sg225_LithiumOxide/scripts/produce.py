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


# Writes Li2O_sg225_LithiumOxide.ncmat as it is in NCrystal 4.4.6 (no
# error of its data that a quick fix would correct). In output/: the data
# file of the validation page (the same name, a header following
# docs/ncmat_style.md and VDOS curves made with phonopy from the phonondb
# entry, scripts/phonons.py), Li2O_sg225_LithiumOxide_oclimax.ncmat, the
# data lines of NCrystal 4.4.6 with that header (the proposal if the VDOS
# curves are kept), Li2O_sg225_LithiumOxide_mp.ncmat with the VDOS curves
# of the Materials Project force constants and
# Li2O_sg225_LithiumOxide_farley.ncmat with those of the shell model of
# Farley et al. 1988 (scripts/shellmodel.py), the last two extra data files
# of the validation page. Also the measured values the headers and plots
# use.

import csv
import json
import re
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'Li2O_sg225_LithiumOxide.ncmat'
fn_oclimax = 'Li2O_sg225_LithiumOxide_oclimax.ncmat'
fn_mp = 'Li2O_sg225_LithiumOxide_mp.ncmat'
fn_farley = 'Li2O_sg225_LithiumOxide_farley.ncmat'
elements = ( 'Li', 'O' )
fractions = { 'Li' : 2 / 3, 'O' : 1 / 3 }
a = 4.619
cal = 4.184

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def text_value( q ):
    return float( next( r['value'] for r in rows( 'text_values.csv' )
                        if r['quantity'] == q ) )

def johnston():
    # T (K) and Cp (J/(K mol Li2O)) of the measured points of Table I of
    # Johnston and Bauer (1951), sorted by T.
    r = sorted( ( float( x['T_av_K'] ), float( x['Cp_cal_per_deg_mol'] ) )
                for x in rows( 'johnston1951_table1.csv' ) )
    return np.array( [ t for t, _ in r ] ), cal * np.array(
        [ c for _, c in r ] )

def johnston_smoothed():
    # T (K), Cp and S (J/(K mol Li2O)) of Table II of Johnston and Bauer.
    r = rows( 'johnston1951_table2.csv' )
    return tuple( np.array( [ f * float( x[k] ) for x in r ] ) for k, f in
                  ( ( 'T_K', 1.0 ), ( 'Cp', cal ), ( 'S', cal ) ) )

def johnston_s298():
    # Entropy at 298.16K (J/(K mol Li2O)) from the measured Cp of Table I of
    # Johnston and Bauer (trapezoid of Cp/T from 16K, with Cp at 16K of
    # their Table II, Cp at 298.16K interpolated, plus their 0.003 cal/(K
    # mol) below 16K), and the uncertainty they give (0.03 cal/(K mol)).
    # Their printed S (9.056 cal/(K mol) in Table II, 9.06 in the text) does
    # not follow from their Cp from 100K upwards.
    T, cp = johnston()
    ts, cs, _ = johnston_smoothed()
    c298 = np.interp( 298.16, T, cp )
    sel = T < 298.16
    t = np.concatenate( ( [ ts[0] ], T[sel], [ 298.16 ] ) )
    c = np.concatenate( ( [ cs[0] ], cp[sel], [ c298 ] ) )
    return ( np.trapezoid( c / t, t ) + cal * 0.003,
             cal * text_value( 'S298.16_err' ) )

def johnston_s298_printed():
    return cal * text_value( 'S298.16' )

def hull_elastic():
    # {T (K): (a0 (Aa), rho (g/cm3) of 7Li2O, C11, C12, C44 (GPa))} of Table
    # 3 of Hull et al. (1988), errors dropped. rho from a0, as the printed
    # density at 293 K (2.046) does not follow from a0 (2.041), while the
    # other rows agree with it within 0.001.
    def v( s ):
        return float( s.partition( '(' )[0] )
    def rho( a0 ):
        return 4 * ( 2 * 7.016 + 15.999 ) / ( 6.02214076e23
                                              * ( 1e-7 * a0 )**3 )
    return { v( x['T_K'] ) : ( 10 * v( x['a0_nm'] ), rho( v( x['a0_nm'] ) ),
                               v( x['C11_GPa'] ), v( x['C12_GPa'] ),
                               v( x['C44_GPa'] ) )
             for x in rows( 'hull1988_table3.csv' ) }

def cp_minus_cv_factor():
    # A of Cp - Cv = A Cp^2 T (J/(K^2 mol Li2O) per (J/(K mol))^2): Cp - Cv
    # = 9 alpha^2 K_T V T at 293K (linear expansion alpha of Hull et al.,
    # eq. (5), K_T = (C11+2 C12)/3 of their Table 3, V of a0 at 293K),
    # carried to other temperatures through the Grueneisen relation
    # (alpha proportional to Cv, here to Cp).
    a0, _, c11, c12, _ = hull_elastic()[293.0]
    K = 1e9 * ( c11 + 2 * c12 ) / 3
    V = 6.02214076e23 * ( 1e-10 * a0 )**3 / 4
    alpha = text_value( 'alpha293' )
    _, cp, _ = compare.janaf( 'Li-014', tmin = 298.15, tmax = 298.15 )
    return 9 * alpha**2 * K * V / cp[0]**2

def cv_measured( T, cp, scale = 1.0 ):
    # Harmonic Cv from measured Cp: Cp - A Cp^2 T (Cp - Cv times scale).
    return cp - scale * cp_minus_cv_factor() * cp**2 * T

def alpha293_grueneisen( f ):
    # Linear expansion (1/K) at 293K if it were proportional to the harmonic
    # Cv of data file f (Grueneisen relation with constant gamma and K_T),
    # matched to eq. (5) of Hull et al. at 773K. Eq. (5) comes from a fit
    # whose form makes d alpha/dT zero at 293K, so its value there is
    # uncertain.
    a773 = ( text_value( 'alpha293' )
             + text_value( 'alpha_quadratic' ) * ( 773 - 293 )**2 )
    c293, c773 = compare.cv_file( f, [ 293.0, 773.0 ] )
    return a773 * c293 / c773

def farley_msd():
    # {T (K): {element: (msd, uncertainty)}} (Aa^2) from B of Table 4 of
    # Farley et al. (1991), single crystal of 7Li2O, neutron diffraction,
    # model Ia (the first of the two analyses at 873K).
    res = {}
    for x in rows( 'farley1991_table4.csv' ):
        t = float( x['T_K'] )
        if x['model'] != 'Ia' or t in res:
            continue
        res[t] = {}
        for el in elements:
            b = float( x[f'B_{el}'] )
            d = len( x[f'B_{el}'].split( '.' )[1] )
            e = int( x[f'B_{el}_err'] ) / 10**d
            res[t][el] = ( b / ( 8 * np.pi**2 ), e / ( 8 * np.pi**2 ) )
    return res

def osaka():
    # Zone centre energies (meV) at room temperature, Osaka and Shindo
    # (1984), from cm-1.
    return { k : text_value( k ) * 0.1239841984 for k in ( 'TO', 'Raman',
                                                           'LO' ) }

def phonondb( key = 'phonondb' ):
    # Results of scripts/phonons.py for phonondb (or 'mp').
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def shellmodel():
    return json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                       .read_text() )

def ratios( curves ):
    # Harmonic Cv / measured Cv - 1 (Cv from Cp of Johnston and Bauer) at
    # the measured points nearest to 52, 97 and 205K, and entropy at
    # 298.16K / that from the Cp of Johnston and Bauer - 1, of curves.
    T, cp = johnston()
    cv_m = cv_measured( T, cp )
    E_g = { el : compare.full_curve( *curves[el] ) for el in elements }

    def cv( t ):
        return 3 * sum( fractions[el] * compare.cv( *E_g[el], t )
                        for el in elements )
    res = {}
    for k in ( 52, 97, 205 ):
        i = int( np.argmin( abs( T - k ) ) )
        res[f't{k}'] = T[i]
        res[f'cv{k}'] = cv( T[i] ) / cv_m[i] - 1
    s = 3 * sum( fractions[el] * compare.entropy( *E_g[el], 298.16 )
                 for el in elements )
    res['s298'] = s / johnston_s298()[0] - 1
    return res

def pct( x ):
    return f'{100 * x:+.0f}%'

top = """
Lithium oxide (Li2O, antifluorite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1711K. From about 1200K
Li ions leave their sites (Frenkel defects) and become mobile (fast ion
conduction), which this file does not describe.

Structure converted from:

   "Second edition. Interscience Publishers, New York, Anti-fluorite
    structure"
   Wyckoff, R. W. G. (1963)
   Crystallography Open Database entry 9009059
   https://www.crystallography.net/cod/9009059.html

Its lattice parameter (a=4.619Aa) is that of Zintl et al. (1934, entry
1011372 below). Neutron diffraction on a single crystal at 293K gives
4.610Aa (entry 1514086), X-ray powder diffraction at room temperature
4.6124Aa (entry 4121515).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1011372.html
   https://www.crystallography.net/cod/1514086.html
   https://www.crystallography.net/cod/4121515.html
   https://www.crystallography.net/cod/4311895.html
   https://www.materialsproject.org/materials/mp-1960
"""

checks = """
The harmonic heat capacity of the curves is {cv52} at {t52:.0f}K, {cv97} at
{t97:.0f}K and {cv205} at {t205:.0f}K from the one measured [3] (Cp less the
part of thermal expansion [4]), and their entropy at 298.16K is {s298} from
the one of the measured heat capacity [3]. Their mean squared
displacements at 293K are Li {mli} and O {mo}Aa^2, while neutron
diffraction on a single crystal of 7Li2O at 293K gives {fli} and {fo}Aa^2 [5].
"""

vdos_oclimax = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [6] from the phonopy [1] files of phonondb [2]. They start at
24.7meV, and NCrystal extends them below as E^2.
""" + checks

vdos_phonopy = """
The VDOS curves were calculated with phonopy [1] from the PBEsol phonon
calculation of mp-1960 (with Born charges) in phonondb [2], at its relaxed
cell (a={cell:.4f}Aa). Its zone centre modes are {to} (TO), {raman} (Raman)
and {lo} (LO) from those measured at room temperature [7], and its sound
velocities within {snd:.0f}% of those of the elastic constants measured at
293K [4].
""" + checks

vdos_mp = """
The VDOS curves were calculated with phonopy [1] from the force constants
and Born charges of the Materials Project entry mp-1960 [2] (pheasy), at
its relaxed cell (a={cell:.4f}Aa). Its zone centre modes are {to} (TO),
{raman} (Raman) and {lo} (LO) from those measured at room temperature [7].
""" + checks

vdos_farley = """
The VDOS curves were calculated from the shell model fitted by Farley et
al. [8] to the phonon dispersion of 7Li2O measured by inelastic neutron
scattering at 293K and to the zone centre modes [7], with the parameters of
their Table 1 except three signs (d(O) = +0.76 and d(Li) = -0.02 e, printed
-0.76 and 0.02, and B2 = +0.09 e^2/v, printed -0.09: as printed the model
is unstable, with them it gives the elastic constants they state),
at a={cell:.3f}Aa and with the mass of natural Li. Its zone centre modes are
{to} (TO), {raman} (Raman) and {lo} (LO) from those measured [7].
""" + checks

refs = """
Both sites are cubic (m-3m and -43m), so their displacements are isotropic
(no uij).

References:
 [1]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
{phonondb} [3]: Johnston, H. L. and Bauer, T. W., "Low temperature heat
      capacities of inorganic solids. VII. Heat capacity and thermodynamic
      functions of Li2O. Thermodynamics of the Li2O-H2O system", Journal of
      the American Chemical Society 73 (1951) 1119,
      https://doi.org/10.1021/ja01147a070
 [4]: Hull, S., Farley, T. W. D., Hayes, W. and Hutchings, M. T., "The
      elastic properties of lithium oxide and their variation with
      temperature", Journal of Nuclear Materials 160 (1988) 125,
      https://doi.org/10.1016/0022-3115(88)90039-6
 [5]: Farley, T. W. D., Hayes, W., Hull, S., Hutchings, M. T. and Vrtis,
      M., "Investigation of thermally induced Li+ ion disorder in Li2O using
      neutron diffraction", Journal of Physics: Condensed Matter 3 (1991)
      4761, https://doi.org/10.1088/0953-8984/3/26/001
{oclimax} [7]: Osaka, T. and Shindo, I., "Infrared reflectivity and Raman
      scattering of lithium oxide single crystals", Solid State
      Communications 51 (1984) 421,
      https://doi.org/10.1016/0038-1098(84)90126-1
{farley}"""

url_phonondb = \
    '      https://mdr.nims.go.jp/datasets/48e44fc4-465b-471f-af63-83589cfc2e7a\n'

ref_phonondb = """\
 [2]: phonondb of A. Togo, PBEsol calculation of Li2O (mp-1960):
""" + url_phonondb

ref_mp = """\
 [2]: Materials Project, phonons of mp-1960 (force constants and Born
      charges, pheasy):
      https://www.materialsproject.org/materials/mp-1960
"""

ref_2018 = """\
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Li2O (mp-1960) of its version of 2018-04-17. A later version is
      at:
""" + url_phonondb

ref_oclimax = """\
 [6]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
"""

ref_farley = """\
 [8]: Farley, T. W. D., Hayes, W., Hull, S., Ward, R., Hutchings, M. T.
      and Alba, M., "The dynamic properties of lithium oxide investigated
      by neutron scattering techniques", Solid State Ionics 28-30 (1988)
      189,
      https://doi.org/10.1016/S0167-2738(88)80031-6
"""

def fill( s ):
    # Paragraphs of s filled to lines of at most 76 characters.
    return '\n' + '\n\n'.join( textwrap.fill( ' '.join( p.split() ), 76 )
                               for p in s.split( '\n\n' ) if p.strip() ) + '\n'

def sound_ratio( key ):
    # Largest |sound velocity of phonondb or the Materials Project / that of
    # the elastic constants of Hull et al. at 293K - 1|, along [100],
    # [110] and [111].
    v = { ( p, w ) : x for p, w, x in phonondb( key )['sound'] }
    return max( abs( 1e3 * x / velocity( p, w ) - 1 ) for ( p, w ), x in
                v.items() )

# Sound waves (propagation, polarisation): the combination of C11, C12 and
# C44 that gives rho v^2, and its divisor.
SOUND = { ( '[100]', '[100]' ) : ( ( 1, 0, 0 ), 1 ),
          ( '[100]', '[010]' ) : ( ( 0, 0, 1 ), 1 ),
          ( '[110]', '[110]' ) : ( ( 1, 1, 2 ), 2 ),
          ( '[110]', '[001]' ) : ( ( 0, 0, 1 ), 1 ),
          ( '[110]', '[1-10]' ) : ( ( 1, -1, 0 ), 2 ),
          ( '[111]', '[111]' ) : ( ( 1, 2, 4 ), 3 ),
          ( '[111]', '[1-10]' ) : ( ( 1, -1, 1 ), 3 ) }

def velocity( prop, pol, T = 293.0 ):
    # Sound velocity (m/s) of the elastic constants of Hull et al. at T in
    # natural Li2O (density of 7Li2O of their Table 3 scaled by the molar
    # masses).
    _, rho, c11, c12, c44 = hull_elastic()[T]
    rho *= ( 2 * 6.941 + 15.999 ) / ( 2 * 7.016 + 15.999 )
    combo, div = SOUND[( prop, pol )]
    c = ( combo[0] * c11 + combo[1] * c12 + combo[2] * c44 ) / div
    return float( np.sqrt( 1e9 * c / ( 1e3 * rho ) ) )

def gamma_ratios( key ):
    # Zone centre energies of a candidate / measured - 1 (TO, Raman, LO).
    m = osaka()
    if key == 'farley':
        g = shellmodel()['gamma_THz']
        calc = { k : g[k] for k in m }
    else:
        ph = phonondb( key )
        modes = { k : v for k, v in ph['gamma']['modes'] if v > 0 }
        calc = { 'TO' : modes['T1u'], 'Raman' : modes['T2g'],
                 'LO' : max( [ *ph['gamma']['lo_100'], modes['T1u'] ] ) }
    return { k : 4.135667696 * calc[k] / m[k] - 1 for k in m }

def text( vdos, curves, key = 'phonondb' ):
    m = review.msd( review.with_curves( composer( '' ), curves ) )
    f = farley_msd()[293.0]
    r = ratios( curves )
    oclimax = 'OCLIMAX' in vdos
    if key == 'farley':
        cell, snd = shellmodel()['cell'], 0.0
    else:
        cell, snd = phonondb( key )['cell'], 100 * sound_ratio( key )
    g = { k : f'{100 * v:+.1f}%' for k, v in gamma_ratios( key ).items() }
    return renumber( top + fill( vdos.format(
        mli = m['Li'], mo = m['O'], fli = f'{f["Li"][0]:.4f}',
        fo = f'{f["O"][0]:.4f}', cell = cell, snd = np.ceil( snd ),
        to = g['TO'], raman = g['Raman'], lo = g['LO'],
        t52 = r['t52'], t97 = r['t97'], t205 = r['t205'],
        **{ k : pct( r[k] ) for k in ( 'cv52', 'cv97', 'cv205', 's298' ) } ) )
             + refs.format( oclimax = ref_oclimax if oclimax else '',
                            phonondb = ref_2018 if oclimax else
                            ref_mp if key == 'mp' else ref_phonondb,
                            farley = ref_farley if key == 'farley' else '' ) )

def renumber( s ):
    # References numbered in the order of their list, without gaps.
    new = { o : str( i + 1 ) for i, o in
            enumerate( re.findall( r'^ \[(\d+)\]:', s, re.M ) ) }
    return re.sub( r'\[(\d+)\]',
                   lambda m: f'[{new.get( m.group( 1 ), m.group( 1 ) )}]', s )

def composer( text ):
    cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
             'gamma' : 90 }
    return review.composer( text, cell, 225, [ ( 'Li', 0.25, 0.25, 0.25 ),
                                               ( 'O', 0, 0, 0 ) ] )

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
    for key, f, vdos in ( ( 'phonondb', fn, vdos_phonopy ),
                          ( 'mp', fn_mp, vdos_mp ),
                          ( 'farley', fn_farley, vdos_farley ) ):
        cur = phonopy_curves( key )
        matutils.write_ncmat( review.with_curves(
            composer( text( vdos, cur, key ) ), cur ), f, where = 'output' )
    print( f'Cp - Cv = A Cp^2 T, A = {cp_minus_cv_factor():.4g}' )
    for lbl, key in ( ( 'OCLIMAX', None ), ( 'phonondb', 'phonondb' ),
                      ( 'Materials Project', 'mp' ),
                      ( 'shell model', 'farley' ) ):
        c = old() if key is None else phonopy_curves( key )
        print( lbl, { k : round( float( v ), 4 ) for k, v in
                      ratios( c ).items() } )
        if key:
            print( '  zone centre / measured - 1', { k : round( v, 4 ) for
                                                     k, v in gamma_ratios(
                                                         key ).items() } )

if __name__ == '__main__':
    main()
