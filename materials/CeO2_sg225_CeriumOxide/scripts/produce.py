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




# Writes CeO2_sg225_CeriumOxide.ncmat as it is in NCrystal 4.4.6 (no error
# of its data that a quick fix would correct). In output/: the data file
# proposed instead (the same name, a header following docs/ncmat_style.md
# and VDOS curves made with phonopy from the force constants of the
# Materials Project, scripts/phonons.py), CeO2_sg225_CeriumOxide_oclimax.ncmat,
# the data lines of NCrystal 4.4.6 with that header (the proposal if the
# VDOS curves are kept), and CeO2_sg225_CeriumOxide_phonondb.ncmat with the
# VDOS curves of the phonondb entry (an extra data file of the validation
# page). Also the measured values the headers and plots use.

import csv
import json
import textwrap

import numpy as np

from ncdataprep import compare, matutils, review

fn = 'CeO2_sg225_CeriumOxide.ncmat'
fn_oclimax = 'CeO2_sg225_CeriumOxide_oclimax.ncmat'
fn_pdb = 'CeO2_sg225_CeriumOxide_phonondb.ncmat'
elements = ( 'Ce', 'O' )
fractions = { 'Ce' : 1 / 3, 'O' : 2 / 3 }
a = 5.40972
cal = 4.184
R = 8.314462618

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def values( f ):
    # {quantity: value} of a CSV file of input/ with values from a text.
    return { r['quantity'] : float( r['value'] ) for r in rows( f ) }

def morrison_theta():
    # Debye temperature (K) of the T^3 law fitted by Morrison et al. (2019)
    # to their heat capacity below 10 K.
    return values( 'morrison2019_text.csv' )['theta_D_below_10K']

def debye_t3( T, theta ):
    # Heat capacity (J/(K mol CeO2)) of the Debye T^3 law, 3 atoms per CeO2.
    return 3 * 12 * np.pi**4 / 5 * R * ( np.asarray( T ) / theta )**3

def konings():
    # {quantity: (value, uncertainty or None)} of Konings et al. (2014).
    return { r['quantity'] : ( float( r['value'] ), float( r['uncertainty'] )
                               if r['uncertainty'] else None )
             for r in rows( 'konings2014_ceo2.csv' ) }

def konings_entropy( T ):
    # Entropy (J/(K mol CeO2)) from 298.15 K up of the evaluation of Konings
    # et al. (2014): S(298.15 K) plus the integral of their Cp/T.
    k = { q : v for q, ( v, _ ) in konings().items() }
    T = np.asarray( T, dtype = float )
    t0 = 298.15
    return ( k['S298'] + k['cp_a'] * np.log( T / t0 ) + k['cp_b'] * ( T - t0 )
             - k['cp_c'] / 2 * ( T**-2 - t0**-2 ) )

def theta_low( curves, T = 5.0 ):
    # Debye temperature (K) of the T^3 law with the harmonic Cv of curves at
    # T (K).
    c = 3 * sum( fractions[el] * compare.cv( *compare.full_curve( *curves[el] ),
                                            T ) for el in elements )
    return float( T * np.cbrt( 3 * 12 * np.pi**4 / 5 * R / c ) )

def phonondb( key = 'phonondb' ):
    # Results of scripts/phonons.py for phonondb (or 'mp').
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def westrum_cp( t ):
    # Cp (J/(K mol CeO2)) of the point of Table I of Westrum and Beale
    # (1961) at t (K).
    return cal * float( next( r['Cp_cal_per_deg_mol']
                              for r in rows( 'westrum1961_table1.csv' )
                              if float( r['T_K'] ) == t ) )

def yashima_u():
    # {element: B/(8 pi^2) (Aa^2)} at 40 C of Table 1 of Yashima et al.
    # (2006).
    r = rows( 'yashima2006_table1.csv' )[0]
    return { el : float( r[f'B_{el}'].split( '(' )[0] ) / ( 8 * np.pi**2 )
             for el in elements }

def ratios( curves ):
    # Debye temperature of the harmonic Cv of curves at 5 K, their Cv / Cp
    # of Westrum and Beale - 1 at 30.37 and 101.64 K, and their entropy at
    # 298.15 K / that of Konings et al. (2014) - 1.
    E_g = { el : compare.full_curve( *curves[el] ) for el in elements }
    s = 3 * sum( fractions[el] * compare.entropy( *E_g[el], 298.15 )
                 for el in elements )

    def cv( t ):
        return 3 * sum( fractions[el] * compare.cv( *E_g[el], t )
                        for el in elements ) / westrum_cp( t ) - 1
    return { 'theta5' : theta_low( curves ), 'cv30' : cv( 30.37 ),
             'cv102' : cv( 101.64 ),
             's298' : s / konings()['S298'][0] - 1 }

def pct( x ):
    return f'{100 * x:+.1f}%'

top = """
Cerium dioxide (CeO2, ceria, cerianite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 3083K, the melting point
of stoichiometric CeO2 [1]. On heating it loses oxygen (CeO2-x), the more so
in reducing atmospheres (melting near 2670K in argon [1]), which this file
does not describe.

Structure converted from:

   "Structural Features of Sm- and Gd-Doped Ceria Studied by Synchrotron
    X-ray Diffraction and mu-Raman Spectroscopy"
   Artini, C., Pani, M., Carnasciali, M. M., Buscaglia, M. T., Plaisier,
   J. R. and Costa, G. A. [Inorganic Chemistry 54, 2015]
   DOI: https://dx.doi.org/10.1021/acs.inorgchem.5b00395
   Crystallography Open Database entry 4343161
   https://www.crystallography.net/cod/4343161.html

Its lattice parameter (a=5.40972Aa) was measured at 295K.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1562989.html
   https://www.crystallography.net/cod/9009008.html
   https://www.materialsproject.org/materials/mp-20194
"""

vdos_oclimax = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [7] from the phonopy [2] files of phonondb [3]. They start at
11.5meV (Ce) and 12.0meV (O), and NCrystal extends them below as E^2. The
Debye temperature of their harmonic heat capacity at 5K is {theta5:.0f}K,
while the heat capacity measured below 10K gives {thm:.0f}K [4]. Their
harmonic heat capacity is {cv30} and {cv102} from the one measured at 30 and
102K [5], and their entropy at 298.15K is {s298} from the calorimetric value
[5]. Their mean squared displacements at 293K are Ce {mce} and O
{mo}Aa^2, while neutron powder diffraction at 313K gives {yce:.4f} and
{yo:.4f}Aa^2 [6].
"""

vdos_phonopy = """
The VDOS curves were calculated with phonopy [2] from the PBEsol phonon
calculation of mp-20194 (with Born charges) in phonondb [3], at its relaxed
cell (a={cell:.4f}Aa). Its sound velocities give a Debye temperature at 0K
of {th:.0f}K, while the heat capacity measured below 10K gives {thm:.0f}K
[4]. Their harmonic heat capacity is {cv30} and {cv102} from the one
measured at 30 and 102K [5], and their entropy at 298.15K is {s298} from the
calorimetric value [5]: above the acoustic range the phonons are a few per
cent too soft, as the Raman active T2g mode at {raman:.1f}meV ({draman} from
the measured 465cm-1 [4]) shows. Their mean squared displacements at 293K
are Ce {mce} and O {mo}Aa^2, while neutron powder diffraction at
313K gives {yce:.4f} and {yo:.4f}Aa^2 [6].
"""

vdos_mp = """
The VDOS curves were calculated with phonopy [2] from the force constants of
the Materials Project entry mp-20194 [3] (pheasy, with Born charges), at
its relaxed cell (a={cell:.4f}Aa). Its sound velocities give a Debye
temperature at 0K of {th:.0f}K, while the heat capacity measured below 10K
gives {thm:.0f}K [4]. Their harmonic heat capacity is {cv30} and {cv102} from
the one measured at 30 and 102K [5], and their entropy at 298.15K is {s298}
from the calorimetric value [5]: above the acoustic range the phonons are a
few per cent too soft, as the Raman active T2g mode at {raman:.1f}meV
({draman} from the measured 465cm-1 [4]) shows. Their mean squared
displacements at 293K are Ce {mce} and O {mo}Aa^2, while neutron
powder diffraction at 313K gives {yce:.4f} and {yo:.4f}Aa^2 [6].
"""

refs = """
Both sites are cubic (m-3m and -43m), so their displacements are isotropic
(no uij).

References:
 [1]: Konings, R. J. M., Benes, O., Kovacs, A., Manara, D., Sedmidubsky,
      D., Gorokhov, L., Iorish, V. S., Yungman, V., Shenyavskaya, E. and
      Osina, E., "The thermodynamic properties of the f-elements and their
      compounds. Part 2. The lanthanide and actinide oxides", Journal of
      Physical and Chemical Reference Data 43 (2014) 013101,
      https://doi.org/10.1063/1.4825256
 [2]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
{phonondb} [4]: Morrison, T. D., Wood, E. S., Weck, P. F., Kim, E., Woo, S. O.,
      Nelson, A. T. and Naugle, D. G., "A comprehensive assessment of the
      low-temperature thermal properties and thermodynamic functions of
      CeO2", Journal of Chemical Physics 151 (2019) 044202,
      https://doi.org/10.1063/1.5110178
 [5]: Westrum, E. F. and Beale, A. F., "Heat capacities and chemical
      thermodynamics of cerium(III) fluoride and of cerium(IV) oxide from 5
      to 300K", Journal of Physical Chemistry 65 (1961) 353,
      https://doi.org/10.1021/j100820a041
 [6]: Yashima, M., Kobayashi, S. and Yasui, T., "Crystal structure and the
      structural disorder of ceria from 40 to 1497C", Solid State Ionics
      177 (2006) 211, https://doi.org/10.1016/j.ssi.2005.10.033
{oclimax}"""

url_phonondb = \
    '      https://mdr.nims.go.jp/datasets/bc026437-ba6c-4125-87ff-b9c8f16c8260\n'

ref_phonondb = """\
 [3]: phonondb of A. Togo, PBEsol calculation of CeO2 (mp-20194):
""" + url_phonondb

ref_mp = """\
 [3]: Materials Project, phonons of mp-20194 (force constants, pheasy):
      https://www.materialsproject.org/materials/mp-20194
"""

ref_2018 = """\
 [3]: Kyoto University database of phonon calculations (phonondb), files
      for CeO2 (mp-20194) of its version of 2018-04-17. A later version is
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

def text( vdos, curves, key = 'phonondb' ):
    m = review.msd( review.with_curves( composer( '' ), curves ) )
    ph = phonondb( key )
    r = ratios( curves )
    oclimax = 'OCLIMAX' in vdos
    y = yashima_u()
    raman = 4.135667696 * { k : v for k, v in ph['gamma']['modes']
                            if v > 0 }['T2g']
    meas = 0.1239841984 * values( 'morrison2019_text.csv' )['raman_F2g']
    return ( top + fill( vdos.format(
        mce = m['Ce'], mo = m['O'], cell = ph['cell'], th = ph['debye0'],
        thm = morrison_theta(), theta5 = r['theta5'], yce = y['Ce'],
        yo = y['O'], raman = raman, draman = pct( raman / meas - 1 ),
        **{ k : pct( r[k] ) for k in ( 'cv30', 'cv102', 's298' ) } ) )
             + refs.format( oclimax = ref_oclimax if oclimax else '',
                            phonondb = ref_2018 if oclimax else
                            ref_mp if key == 'mp' else ref_phonondb ) )

def composer( text ):
    cell = { 'a' : a, 'b' : a, 'c' : a, 'alpha' : 90, 'beta' : 90,
             'gamma' : 90 }
    return review.composer( text, cell, 225, [ ( 'Ce', 0, 0, 0 ),
                                               ( 'O', 0.25, 0.25, 0.25 ) ] )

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
    mp = phonopy_curves( 'mp' )
    matutils.write_ncmat( review.with_curves(
        composer( text( vdos_mp, mp, 'mp' ) ), mp ), fn, where = 'output' )
    pdb = phonopy_curves()
    matutils.write_ncmat( review.with_curves(
        composer( text( vdos_phonopy, pdb ) ), pdb ), fn_pdb,
                          where = 'output' )
    for lbl, c in ( ( 'OCLIMAX', old() ), ( 'phonondb', pdb ),
                    ( 'Materials Project', mp ) ):
        print( lbl, { k : round( float( v ), 4 ) for k, v in
                      ratios( c ).items() } )

if __name__ == '__main__':
    main()
