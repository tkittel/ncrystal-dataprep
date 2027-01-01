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

# Writes results/Cu2O_sg224_Cuprite.ncmat: the structure of Kirfel and
# Eichhorn (1990, COD 9007497), the VDOS curves of the file in NCrystal
# 4.4.6 (with a note on their faults) and the shape of the displacements
# (uij) of Cu from the force constants of the Materials Project
# (scripts/phonons.py). Also the proposed output/Cu2O_sg224_Cuprite.ncmat,
# the same with the VDOS curves of the Materials Project, their low
# energies scaled to the measured entropy at 298.15K, and
# output/Cu2O_sg224_Cuprite_unscaled.ncmat with the unscaled curves, a
# candidate shown on the validation page.

import csv
import json

import NCrystal as NC
import numpy as np
from scipy.optimize import brentq

from ncdataprep import compare, matutils, phonons

fn = 'Cu2O_sg224_Cuprite.ncmat'
fn_unscaled = fn.replace( '.ncmat', '_unscaled.ncmat' )
a = 4.2685
fractions = { 'Cu' : 2 / 3, 'O' : 1 / 3 }
e1, e2 = 0.020, 0.040 # eV, see phonons.warp()
# Calorie of Hu and Johnston (1951), who do not state it: the defined
# calorie of 4.1840 J (4.1833 international J would differ by 0.02%).
CAL = 4.1840

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def hu():
    # T (K) and Cp (J/(K mol atoms)) measured by Hu and Johnston (1951,
    # Table I), per mol of Cu2O divided by 3.
    r = rows( 'hu1951_table1.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             np.array( [ CAL * float( x['Cp_cal_per_K_mol'] ) for x in r ] )
             / 3 )

def hu_smoothed():
    # Table II of Hu and Johnston: T (K), Cp and S (J/(K mol atoms)).
    r = rows( 'hu1951_table2.csv' )
    return tuple( np.array( [ float( x[k] ) for x in r ] ) * f
                  for k, f in ( ( 'T_K', 1 ), ( 'Cp', CAL / 3 ),
                                ( 'S', CAL / 3 ) ) )

# Ranges (K) of the comparisons with Hu and Johnston (lo <= T < hi).
hu_ranges = ( ( 14, 20 ), ( 20, 30 ), ( 30, 50 ), ( 50, 100 ),
              ( 100, 200 ), ( 200, 300 ) )

header = """
Cuprite (Cu2O, cubic, SG-224 / Pn-3m)

Under usual conditions this phase exists from 0 to 1517K.

Structure converted from:

   "Accurate structure analysis with synchrotron radiation. The electron
    density in Al2O3 and Cu2O"
   Kirfel, A. and Eichhorn, K. [Acta Crystallographica A46, 1990]
   DOI: https://dx.doi.org/10.1107/S0108767389012596
   Crystallography Open Database entry 9007497
   https://www.crystallography.net/cod/9007497.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9005769.html
   https://www.crystallography.net/cod/1000063.html
   https://www.crystallography.net/cod/1010941.html
   https://www.crystallography.net/cod/1010963.html
   https://www.materialsproject.org/materials/mp-361

The VDOS curves and the shape of the anisotropic displacements (uij) of Cu
were calculated with Phonopy [1] for 293K, from the force constants of the
Materials Project [2] (VASP and pheasy, with Born charges, at its relaxed
cell a=4.231Aa). The calculated low energy phonons (the acoustic and lowest
optical modes, mostly of Cu) are too soft, probably as the cell of the
calculation is 0.9% smaller than the measured one, and the modes of Cu2O
below 6.5meV soften under pressure [8]. Phonon energies below 20meV are
therefore scaled up by a factor {scale:.3f}, tapering linearly to no change
at 40meV, so that the curves reproduce the entropy at 298.15K of the
NIST-JANAF evaluation [3]. This empirical correction does not agree with
all measurements. From 100 to 500K the entropy is then within {sd} of [3]
(instead of up to {sd0} too high). The mean squared displacements are
{m1c}Aa^2 (Cu) and {m1o}Aa^2 (O) at 295K ({m0c}Aa^2 and {m0o}Aa^2
unscaled), while X-ray diffraction [4] gives 0.0190Aa^2 and 0.0188Aa^2,
and {m1c100}Aa^2 and {m1o100}Aa^2 at 100K, where [4] gives 0.00757Aa^2
and 0.00827Aa^2 (its refinement of the data of Restori and
Schwarzenbach). The elastic constant C44 measured at 20C (12.1GPa [5]) is
4.6 times that of the force constants (2.7GPa), so the transverse
acoustic modes of the calculation are too soft, and the scaling does not
fix their slope at small wave vectors. Against the heat capacity
measured from 15 to 300K [6], not used in the fit, the harmonic heat
capacity of the curves is {hu1} on average from 20 to 50K and {hu2} from
50 to 100K (unscaled {hu1u} and {hu2u}), but it exceeds the measured Cp
by up to {cvmax} from {cvt0} to {cvt1}K, where Cp - Cv is far smaller.
Against the phonon energies measured at room temperature [7] the acoustic
branches and the optic branches of 10 to 16meV are {da} and {do} on
average (unscaled {dau} and {dou}), while the scaling raises the optic
branches of 18 to 30meV by about {dg}, to {dg1} above the measured ones
on average.

The site of Cu (-3m) has U12=U13=U23<0: its displacements are smaller
along the O-Cu-O axis [111], as found in [4]. Only the shape of the uij
is used, the magnitude of the displacements follows from the VDOS curve.
The site of O (-43m) is isotropic.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Materials Project, phonons of mp-361,
      https://www.materialsproject.org/materials/mp-361
 [3]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table Cu-019,
      https://doi.org/10.18434/T42S31
 [4]: The structure reference (Kirfel and Eichhorn 1990): Table 4,
      refinements JOIN (295K) and RSH (100K)
 [5]: Hallberg, J. and Hanson, R. C., "The elastic constants of cuprous
      oxide", physica status solidi 42 (1970) 305,
      https://doi.org/10.1002/pssb.19700420131
 [6]: Hu, J.-H. and Johnston, H. L., "Low temperature heat capacities of
      inorganic solids. IX. Heat capacity and thermodynamic properties of
      cuprous oxide from 14 to 300 K", Journal of the American Chemical
      Society 73 (1951) 4550, https://doi.org/10.1021/ja01154a017
 [7]: Beg, M. M. and Shapiro, S. M., "Study of phonon dispersion relations
      in cuprous oxide by inelastic neutron scattering", Physical Review B
      13 (1976) 1728, https://doi.org/10.1103/PhysRevB.13.1728
 [8]: Gupta, M. K., Mittal, R., Chaplot, S. L. and Rols, S., "Phonons,
      nature of bonding, and their relation to anomalous thermal expansion
      behavior of M2O (M = Au, Ag, Cu)", Journal of Applied Physics 115
      (2014) 093507, https://doi.org/10.1063/1.4867437
"""

# The header of results/ (the VDOS curves of NCrystal 4.4.6), from the
# structure part of the header and the paragraph on the uij of Cu:
vdos_old = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [3] from the Phonopy [1] files of phonondb [2]. They are much
too soft at low energies: the mean squared displacements at 295K are
{mc}Aa^2 (Cu) and {mo}Aa^2 (O), while X-ray diffraction [4] gives
0.0190Aa^2 and 0.0188Aa^2, and their harmonic heat capacity is {hu0} and
{hu1} above that measured [5] on average from 14 to 20K and from 20 to
50K. Their entropy at 298.15K is {s298} above the measured one [5].

The shape of the anisotropic displacements (uij) of Cu was calculated with
Phonopy [1] for 293K from the force constants of the Materials Project
[6] (VASP and pheasy, with Born charges).
"""

refs_old = """
References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Cu2O (mp-361) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/68971256-6919-4e62-96cd-8c806ce3f528
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: The structure reference (Kirfel and Eichhorn 1990)
 [5]: Hu, J.-H. and Johnston, H. L., "Low temperature heat capacities of
      inorganic solids. IX. Heat capacity and thermodynamic properties of
      cuprous oxide from 14 to 300 K", Journal of the American Chemical
      Society 73 (1951) 4550, https://doi.org/10.1021/ja01154a017
 [6]: Materials Project, phonons of mp-361,
      https://www.materialsproject.org/materials/mp-361
"""

def results_header():
    start = header.index( 'The VDOS curves and the shape' )
    mid = header.index( 'The site of Cu (-3m)' )
    end = header.index( 'References:' )
    return ( header[:start] + vdos_old.lstrip( '\n' ) + '\n'
             + header[mid:end].rstrip( '\n' ) + '\n' + refs_old )

# The VDOS paragraph of the variant with the unscaled curves (replacing
# that of the header):
vdos_unscaled = """
The VDOS curves and the shape of the anisotropic displacements (uij) of Cu
were calculated with Phonopy [1] for 293K, from the force constants of the
Materials Project [2] (VASP and pheasy, with Born charges, at its relaxed
cell a=4.231Aa, 0.9% smaller than the measured one: the modes of Cu2O
below 6.5meV soften under pressure [8]). The mean squared displacements at
295K are {m0c}Aa^2 (Cu) and {m0o}Aa^2 (O), while X-ray diffraction [4]
gives 0.0190Aa^2 and 0.0188Aa^2. From 100 to 500K the entropy is up to
{sd0} higher than in the NIST-JANAF evaluation [3]. The elastic constant
C44 measured at 20C (12.1GPa [5]) is 4.6 times that of the force
constants (2.7GPa), so the transverse acoustic modes of the calculation
are too soft. The harmonic heat capacity of the curves is {hu0} and {hu1}
above that measured [6] on average from 14 to 20K and from 20 to 50K. Its
acoustic branches and optic branches of 10 to 16meV are {dau} and {dou}
below the phonon energies measured at room temperature [7] on average.
"""

def unscaled_header():
    start = header.index( 'The VDOS curves and the shape' )
    end = header.index( 'The site of Cu (-3m)' )
    return ( header[:start] + vdos_unscaled.lstrip( '\n' ) + '\n'
             + header[end:] )

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['mp']

def uij_cu():
    # Site 4b (-3m): U11=U22=U33, U12=U13=U23.
    u = phonopy_results()['sites']['Cu']['uij']
    u11 = float( f'{sum( u[:3] ) / 3:.4g}' )
    u12 = float( f'{sum( u[3:] ) / 3:.4g}' )
    return [ u11, u11, u11, u12, u12, u12 ]

def curves():
    # VDOS curves of the Materials Project as in the data file: element ->
    # (egrid, density). They start at 1 meV: from 2 meV, the E^2 law NCrystal
    # uses below the first point gives msd 7% (Cu) and 6% (O) below those
    # Phonopy gives for the same force constants, as the acoustic modes below
    # 2 meV lie above that law. From 1 meV the msd agree within 1% (README).
    f = matutils.subdir( 'output' ) / 'vdos_mp.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1, emin = 0.001 )
             for el in fractions }

def warped( c, s ):
    # Values below 1e-9 (tails of the smearing in the gap between the Cu and
    # O bands) set to 0.
    eg, g = phonons.warped( c, lambda E: phonons.warp( E, s, e1, e2 ) )
    return eg, [ x if x >= 1e-9 else 0.0 for x in g ]

def entropy( c, s, t ):
    # Entropy per mol of atoms of the curves c warped with s.
    out = 0.0
    for el, cur in c.items():
        ( e0, e1_ ), g = warped( cur, s )
        E = np.linspace( e0, e1_, len( g ) )
        lo = np.linspace( 0.0, E[0], 50, endpoint = False )
        Ef = np.concatenate( ( lo, E ) )
        gf = np.concatenate( ( g[0] * ( lo / E[0] )**2, g ) )
        out += fractions[el] * compare.entropy( Ef, gf / np.trapezoid( gf, Ef ),
                                                t )
    return out

def janaf_entropy( t ):
    T, _, S = compare.janaf( 'Cu-019' )
    return S[ np.argmin( np.abs( T - t ) ) ] / 3

def scale():
    # Factor of warp matching the NIST-JANAF entropy at 298.15K (3
    # decimals).
    c = curves()
    return round( brentq( lambda s: entropy( c, s, 298.15 )
                          - janaf_entropy( 298.15 ), 0.8, 1.6 ), 3 )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = '224:1' )
    comp.set_atomsites( [ ( 'Cu', .25, .25, .25, uij_cu() ),
                          ( 'O', 0, 0, 0 ) ] )
    return comp

def with_curves( comp, s ):
    for el, c in curves().items():
        comp.set_dyninfo_vdos( el, *warped( c, s ) )
    return comp

def msd( comp, t = 295 ):
    # msd per element at t (K), by default the 295 K of the structure
    # reference.
    info = comp.load( f'temp={t}K;comp=bragg' ).info
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def with_old_curves( comp ):
    # The VDOS curves of the file in NCrystal 4.4.6.
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    return comp

def cv_comp( comp, T ):
    # Harmonic Cv (J/(K mol atoms)) of a composer at temperatures T (K).
    info = comp.load( 'comp=bragg' ).info
    E_g = [ ( di.fraction, compare.full_curve( di.vdosOrigEgrid(),
                                               di.vdosOrigDensity() ) )
            for di in info.dyninfos ]
    return np.array( [ sum( w * compare.cv( *eg, t ) for w, eg in E_g )
                       for t in T ] )

def hu_ratio( comp ):
    # Harmonic Cv/Cp - 1 of a composer at the points of Hu and Johnston:
    # their temperatures (K) and the ratios.
    T, cp = hu()
    return T, cv_comp( comp, T ) / cp - 1

def hu_dev( comp ):
    # Mean harmonic Cv/Cp - 1 of a composer against the points of Hu and
    # Johnston in each of hu_ranges.
    T, d = hu_ratio( comp )
    return [ float( d[k].mean() ) for k in compare.in_ranges( T, hu_ranges ) ]

def cv_excess( comp ):
    # Largest harmonic Cv/Cp - 1 of a composer at the points of Hu and
    # Johnston, and the lowest and highest temperature (K) with Cv/Cp - 1
    # above 1%.
    T, d = hu_ratio( comp )
    over = T[ d > 0.01 ]
    return float( d.max() ), float( over.min() ), float( over.max() )

def upc( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.0f}%'

def main():
    s = scale()
    m0 = msd( with_curves( composer( '' ), 1.0 ) )
    m1 = msd( with_curves( composer( '' ), s ) )
    m100 = msd( with_curves( composer( '' ), s ), 100 )
    cx = cv_excess( with_curves( composer( '' ), s ) )
    c = curves()
    sdev, sdev0 = ( max( abs( entropy( c, x, t ) / janaf_entropy( t ) - 1 )
                         for t in ( 100, 200, 298.15, 400, 500 ) )
                    for x in ( s, 1.0 ) )
    # Means over 20 to 50 K (two ranges of hu_ranges, weighted by points)
    # and 50 to 100 K.
    T, _ = hu()
    def means( comp ):
        d = hu_dev( comp )
        n = [ int( k.sum() ) for k in compare.in_ranges( T, hu_ranges ) ]
        return ( d[0], ( d[1] * n[1] + d[2] * n[2] ) / ( n[1] + n[2] ),
                 d[3] )
    h1 = means( with_curves( composer( '' ), s ) )
    hu_ = means( with_curves( composer( '' ), 1.0 ) )
    import plots
    dn = plots.dispersion_numbers( quiet = True )
    k1, k2 = ( k for k, _ in plots.kinds[:2] )
    def dpc( key, k, sign = True ):
        x = dn[key][k][3]
        return f'{100 * x:+.0f}%' if sign else f'{100 * abs( x ):.0f}%'
    k3 = plots.kinds[2][0]
    dk = { 'da' : dpc( 'scaled', k1 ), 'do' : dpc( 'scaled', k2 ),
           'dau' : dpc( 'mp', k1 ), 'dou' : dpc( 'mp', k2 ),
           'dg' : f'{dn["scaled"][k3][1] - dn["mp"][k3][1]:.0f}meV',
           'dg1' : f'{dn["scaled"][k3][1]:.0f}meV' }
    comp = with_curves( composer( header.format( **dk,
        scale = s, sd = f'{sdev:.1%}', sd0 = f'{sdev0:.0%}',
        m0c = f'{m0["Cu"]:.4f}', m0o = f'{m0["O"]:.4f}',
        m1c = f'{m1["Cu"]:.4f}', m1o = f'{m1["O"]:.4f}',
        m1c100 = f'{m100["Cu"]:.5f}', m1o100 = f'{m100["O"]:.5f}',
        cvmax = f'{100 * cx[0]:.1f}%', cvt0 = f'{cx[1]:.0f}',
        cvt1 = f'{cx[2]:.0f}',
        hu1 = f'{100 * h1[1]:+.1f}%', hu2 = f'{100 * h1[2]:+.1f}%',
        hu1u = f'{100 * hu_[1]:+.0f}%', hu2u = f'{100 * hu_[2]:+.0f}%' ) ),
        s )
    matutils.write_ncmat( comp, fn, where = 'output' )
    old = with_old_curves( composer( '' ) )
    mo, ho = msd( old ), means( old )
    so = compare.entropy_file( matutils.subdir( 'input' ) / fn,
                               [ 298.15 ] )[0]
    _, _, Sh = hu_smoothed()
    Th = hu_smoothed()[0]
    s298 = so / Sh[ list( Th ).index( 298.16 ) ] - 1
    comp = with_old_curves( composer( results_header().format(
        mc = f'{mo["Cu"]:.4f}', mo = f'{mo["O"]:.4f}', hu0 = upc( ho[0] ),
        hu1 = upc( ho[1] ), s298 = f'{100 * s298:.0f}%' ) ) )
    matutils.write_ncmat( comp, fn )
    comp = with_curves( composer( unscaled_header().format(
        dau = dpc( 'mp', k1, False ), dou = dpc( 'mp', k2, False ),
        sd0 = f'{sdev0:.0%}', m0c = f'{m0["Cu"]:.4f}',
        m0o = f'{m0["O"]:.4f}', hu0 = upc( hu_[0] ),
        hu1 = upc( hu_[1] ) ) ), 1.0 )
    matutils.write_ncmat( comp, fn_unscaled, where = 'output' )

if __name__ == '__main__':
    main()
