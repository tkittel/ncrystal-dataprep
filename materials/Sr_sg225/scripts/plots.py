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


# Plots for the README: Bragg cross sections of the structures compared,
# heat capacity and entropy against NIST-JANAF (with the phonon energies the
# entropy implies), and against the values adopted by Alcock et al. 1993 below
# 298.15K and the measurements of Boerio and Westrum 1978. Also the files
# for ncrystal-datalib: validation plots, the heat capacities and entropies
# of NIST-JANAF and Alcock et al., and the heat capacities of Boerio and
# Westrum.

import csv

import numpy as np
from produce import fn
from scipy.interpolate import CubicSpline

from ncdataprep import compare, matutils, plots, review

el = 'Sr'
table = 'Sr-002'
# Electronic heat capacity coefficient adopted by C. B. Alcock, M. W. Chase
# and V. P. Itkin, J. Phys. Chem. Ref. Data 22 (1993) 1 (section on Sr),
# from Roberts 1957: 3.64(18) mJ/(K^2 mol).
gamma = 3.64e-3
# Same publication, Eq. 5-1 and Sec. 5.7: Debye temperature at 0K, from the
# measurements of Roberts 1957 at 2.4 to 4.3K (K).
theta0_roberts = ( 147.0, 1.2 )
# Ranges (K) of the rows of Table 5-8 of Alcock et al. compared: fits to
# Roberts 1957 (5 to 20K), the joining equation (20 to 30K), and fits to
# Boerio and Westrum 1978 (30 to 100 and 100 to 298.15K). Temperatures (K)
# of the entropy compared.
cp_ranges = ( ( 5, 20 ), ( 20, 30 ), ( 30, 100 ), ( 100, 298.15 ) )
s_at = ( 20, 50, 100, 200, 298.15 )
# Same publication, Table 5-12: Cp measured by J. Boerio and E. F. Westrum
# Jr., J. Chem. Thermodyn. 10 (1978) 1 (series, T as printed), left out as
# misprints (see input/alcock1993_table5-12.csv), and the ranges (K) of the
# comparison.
boerio_misprints = { ( 'I', '58.55' ), ( 'V', '128.10' ) }
bw_ranges = ( ( 6, 10 ), ( 10, 20 ), ( 20, 30 ), ( 30, 100 ), ( 100, 200 ),
              ( 200, 350 ) )
# Cp - Cv = T V beta^2 K (printed, not removed), beta = 3 alpha: linear
# expansion coefficient of Sr (1e-6/K, provisional, 7%) from Y. S.
# Touloukian, R. K. Kirby, R. E. Taylor and P. D. Desai, Thermal Expansion:
# Metallic Elements and Alloys, Thermophysical Properties of Matter 12
# (1975), Table 50R (p. 313), and the bulk modulus at 293K, c11 - 4c'/3
# with c11=15.3 GPa (calculated there from the known bulk modulus) and
# c'=2.48 GPa, of Buchenau et al., Phys. Rev. B 30 (1984) 3502, Table I.
# Above 293K Cp - Cv is held at its value there.
alpha_tprc = ( ( 5, 25, 50, 100, 200, 293 ),
               ( -0.04, 6.0, 14.5, 19.3, 22.1, 22.5 ) )
bulk_buchenau = ( 15.3 - 4 * 2.48 / 3 ) * 1e9

def stdlib():
    return matutils.subdir( 'results' ) / fn

def plot_structures():
    inp = matutils.subdir( 'input' )
    n = review.load( stdlib(), ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, n.info ) # noqa: E731
    review.plot_structures(
        [ ( 'Sr_sg225.ncmat (a=6.0847)', n, '-' ),
          ( 'COD 9008484 (Wyckoff 1963)', cif( 'cod_9008484.cif' ), ':' ),
          ( 'COD 9012726 (Hirst et al. 1956, 298K, a=6.076)',
            cif( 'cod_9012726.cif' ), ':' ),
          ( 'mp-76 (DFT, a=6.0672)', cif( 'mp-76.cif' ), '--' ) ], 0, 'Sr',
        wl = np.linspace( 0.5, 8.0, 751 ) )

def thermo():
    T, cp, S = compare.janaf( table, tmin = 100, tmax = 820 )
    dev = compare.plot_thermo( [ ( compare.old( 'Buchenau et al. 1984' ),
                                   stdlib() ) ], T, cp - gamma * T,
                               S - gamma * T, 'NIST-JANAF, less gamma T',
                               820 )
    for dc, ds in dev.values():
        for t, c, s in zip( T, dc, ds, strict = True ):
            if t in ( 100, 200, 298.15, 500, 800 ):
                print( f'T={t:g}K: Cv/(Cp-gamma T)-1 {c:+.3f}, phonon '
                       f'energies from entropy {100 * s:+.1f}%' )

def read_table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    text = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in text if not r.startswith( '#' ) ) )

def alcock():
    # Cp and S of Table 5-8 of Alcock et al. 1993 (5 to 298.15K): T, Cp, S.
    rows = read_table( 'alcock1993_table5-8.csv' )
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T', 'Cp', 'S' ) )

def boerio():
    # Cp measured by Boerio and Westrum 1978 (Table 5-12 of Alcock et al.),
    # sorted by T, without the points excluded from their fit and the
    # misprints: T, Cp.
    rows = [ r for r in read_table( 'alcock1993_table5-12.csv' )
             if r['excluded'] == '0'
             and ( r['series'], r['T'] ) not in boerio_misprints ]
    T, cp = ( np.array( [ float( r[k] ) for r in rows ] )
              for k in ( 'T', 'Cp' ) )
    o = np.argsort( T )
    return T[o], cp[o]

def boerio_entropy( T ):
    # Entropy (J/(K mol)) at temperatures T from the smoothed Cp of Boerio and
    # Westrum (Table 5-13 of Alcock et al., cubic spline of Cp/T from 5K),
    # with S(5K) of a T^3 law and gamma T.
    rows = read_table( 'alcock1993_table5-13.csv' )
    ts, cs = ( np.array( [ float( r[k] ) for r in rows ] )
               for k in ( 'T', 'Cp' ) )
    f = CubicSpline( ts, cs / ts ).antiderivative()
    s5 = ( cs[0] - gamma * ts[0] ) / 3 + gamma * ts[0]
    return s5 + f( np.asarray( T, dtype = float ) ) - f( ts[0] )

def theta0( E, g ):
    # Debye temperature at 0K (K) of a VDOS curve from E=0 (as full_vdos),
    # from its E^2 part below the grid.
    return ( 3 * E[1]**2 / g[1] )**( 1 / 3 ) / compare.KB

def cv_of( E, g, T ):
    return np.array( [ compare.cv( E, g, t ) for t in T ] )

def calorimetry():
    # Cv of the file against Cp - gamma T of Alcock et al. (mean of
    # Cv/(Cp - gamma T) - 1 over the rows in cp_ranges) and of the points
    # of Boerio and Westrum (in bw_ranges), the entropy against S - gamma T
    # of both at s_at (S/S-1, and the change of the phonon energies it
    # implies, positive where the measured entropy is lower), and the Debye
    # temperature at 0K.
    E, g = compare.full_vdos( stdlib() )
    T, cp, S = alcock()
    tb, cb = boerio()
    for src, ( x, y ), ranges in ( ( 'Alcock et al.', ( T, cp ), cp_ranges ),
                                   ( 'Boerio and Westrum', ( tb, cb ),
                                     bw_ranges ) ):
        r = cv_of( E, g, x ) / ( y - gamma * x ) - 1
        for lo, hi in ranges:
            sel = ( lo <= x ) & ( ( hi > x ) | ( hi == x[-1] ) )
            print( f'Cv/(Cp-gamma T)-1 ({src}) at {lo:g} to {hi:g}K: '
                   f'mean {100 * r[sel].mean():+.1f}%, from '
                   f'{100 * r[sel].min():+.1f}% to {100 * r[sel].max():+.1f}%'
                   f' ({sel.sum()} values)' )
        print( f'Cv/(Cp-gamma T)-1 ({src}) at', ', '.join(
            f'{t:g}K {100 * v:+.1f}%' for t, v in zip( x, r, strict = True ) ) )
    for src, sm in ( ( 'Alcock et al.', [ S[t == T][0] for t in s_at ] ),
                     ( 'Boerio and Westrum', boerio_entropy( s_at ) ) ):
        for t, x in zip( s_at, sm, strict = True ):
            s, v = compare.entropy( E, g, t ), x - gamma * t
            print( f'T={t:g}K: S/(S-gamma T)-1 ({src}) '
                   f'{100 * ( s / v - 1 ):+.1f}%, phonon energies from '
                   f'entropy {100 * ( s - v ) / ( 3 * compare.R ):+.1f}%' )
    ta, al = ( np.asarray( x, dtype = float ) for x in alpha_tprc )
    d = compare.cp_minus_cv( stdlib(), ta, 3e-6 * al, bulk_buchenau )
    c = np.interp( ta, T, cp - gamma * T )
    print( f'Cp - Cv (K={bulk_buchenau / 1e9:.1f}GPa) over Cp - gamma T at',
           ', '.join( f'{t:g}K {x:.3f} J/(K mol) {100 * x / y:.2f}%' for
                      t, x, y in zip( ta, d, c, strict = True ) ) )
    r = cv_of( E, g, tb ) / ( cb - gamma * tb - np.interp( tb, ta, d ) ) - 1
    print( 'Cv/(Cp-gamma T-(Cp-Cv))-1 (Boerio and Westrum) at', ', '.join(
        f'{lo:g} to {hi:g}K {100 * r[k].min():+.1f}% to '
        f'{100 * r[k].max():+.1f}%' for ( lo, hi ), k in zip(
            bw_ranges[2:], compare.in_ranges( tb, bw_ranges[2:] ),
            strict = True ) ) )
    print( 'Boerio and Westrum: S(298.15K) from Table 5-13 '
           f'{boerio_entropy( [ 298.15 ] )[0]:.3f} J/(K mol) (given: 55.702)' )
    print( f'Debye temperature at 0K: file {theta0( E, g ):.1f}K, Roberts '
           f'1957 {theta0_roberts[0]}({theta0_roberts[1]})K' )
    d = lambda c, t: ( 12 * np.pi**4 * compare.R / 5 * t**3 # noqa: E731
                       / c )**( 1 / 3 )
    print( 'Debye temperatures of Cv at the lowest points of Boerio and'
           ' Westrum:', ', '.join(
               f'{t:g}K {d( c - gamma * t, t ):.1f}K (file '
               f'{d( compare.cv( E, g, t ), t ):.1f}K)'
               for t, c in zip( tb[:3], cb[:3], strict = True ) ) )

def plot_calorimetry( plt ):
    # Cv of the file against Cp - gamma T of Alcock et al. and of the points
    # of Boerio and Westrum: Cv/T^3 (with the T^3 law of Roberts 1957),
    # Cv/(Cp - gamma T) - 1, and the phonon energies implied by the entropy
    # (S - gamma T).
    T, cp, S = alcock()
    tb, cb = boerio()
    E, g = compare.full_vdos( stdlib() )
    lbl = compare.old( 'Buchenau et al. 1984' )
    st = compare.style( lbl )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.geomspace( 1, 350, 200 )
    axs[0].plot( Tc, 1e3 * cv_of( E, g, Tc ) / Tc**3, label = lbl, **st )
    srcs = ( ( 'Alcock et al. 1993, Table 5-8 (fits to Roberts 1957 below 20 '
               'K)', ( T, cp ), 'o' ),
             ( 'Boerio and Westrum 1978 (Table 5-12 of Alcock et al.)',
               ( tb, cb ), 'x' ) )
    for src, ( x, y ), mk in srcs:
        axs[0].plot( x, 1e3 * ( y - gamma * x ) / x**3, mk, ms = 3,
                     color = 'k', mfc = 'none',
                     label = compare.measured( f'{src}, less gamma T' ) )
        axs[1].plot( x, 100 * ( cv_of( E, g, x ) / ( y - gamma * x ) - 1 ),
                     mk, ms = 3, mfc = 'none', color = st['color'],
                     label = f'{lbl}, against {src.split( " (" )[0]}' )
    a = 1e3 * 12 * np.pi**4 * compare.R / ( 5 * theta0_roberts[0]**3 )
    axs[0].plot( [ 1, 5 ], [ a, a ], 'k:', lw = 1.2, label = (
        f'T^3 law of Roberts 1957 (Debye temperature '
        f'{theta0_roberts[0]:g} K)' ) )
    s = np.array( [ compare.entropy( E, g, t ) for t in T ] )
    axs[2].plot( T, 100 * ( s - S + gamma * T ) / ( 3 * compare.R ), 'o',
                 ms = 3, mfc = 'none', color = st['color'],
                 label = f'{lbl}, against Alcock et al. 1993' )
    ts = np.geomspace( 10, 350, 40 )
    sb = np.array( [ compare.entropy( E, g, t ) for t in ts ] )
    axs[2].plot( ts, 100 * ( sb - boerio_entropy( ts ) + gamma * ts )
                 / ( 3 * compare.R ), 'x', ms = 3, color = st['color'],
                 label = f'{lbl}, against Boerio and Westrum 1978 (Cp of '
                 'Table 5-13 integrated)' )
    for x in ( 20, 30 ):
        for ax in axs[1:]:
            ax.axvline( x, color = '0.7', lw = 0.5, ls = ':' )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Cv / T^3 of the lattice\n[mJ/(K^4 mol)]' )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1 [%]' )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 350 )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[1].text( 21, 0.95, 'joining fit of\nAlcock et al.\n20 to 30 K',
                 fontsize = 6, va = 'top',
                 transform = axs[1].get_xaxis_transform() )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'upper right' )
    for ax in axs[1:]:
        ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'calorimetry.svg' )

def fill():
    # Share of the msd at 293.15K carried by the E^2 part below the grid.
    E, g = compare.full_vdos( stdlib() )
    kt = compare.KB * 293.15
    w = g[1:] / E[1:] / np.tanh( E[1:] / ( 2 * kt ) )
    lo = E[1:] < E[50]
    tot = np.trapezoid( w, E[1:] ) + 2 * kt * g[1] / E[1]**2 * E[1]
    part = np.trapezoid( w[lo], E[1:][lo] ) + 2 * kt * g[1] / E[1]**2 * E[1]
    modes = np.trapezoid( g[:51], E[:51] )
    print( f'grid from {1e3 * E[50]:.2f} meV: {modes:.3f} of the modes and '
           f'{part / tot:.2f} of the msd at 293.15K below it' )

validation = """
# Validation of Sr_sg225.ncmat against measured and evaluated heat
# capacities and evaluated entropies.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 5
xmax = 300

[[plot.data]]
literature = "boerio1978_sr"
gamma = [3.46e-03, 3.82e-03]
gamma_reference = "10.1063/1.555935"

[[plot.data]]
literature = "alcock1993_sr"
gamma = [3.46e-03, 3.82e-03]
gamma_reference = "10.1063/1.555935"

[[plot.data]]
literature = "janaf1998_sr"
extra = true
gamma = [3.46e-03, 3.82e-03]
gamma_reference = "10.1063/1.555935"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "COMMENT_S"
xmin = 5
xmax = 820

[[plot.data]]
literature = "alcock1993_sr_entropy"
gamma = [3.46e-03, 3.82e-03]
gamma_reference = "10.1063/1.555935"

[[plot.data]]
literature = "janaf1998_sr_entropy"
gamma = [3.46e-03, 3.82e-03]
gamma_reference = "10.1063/1.555935"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The measured spectra of Buchenau et al. 1984 are shown only \
as the density of states of their force constant model, the source of the \
spectrum of Sr_sg225.ncmat."
"""

comments = {
    'COMMENT_CP' : """Heat capacity measured by Boerio and Westrum 1978
    (adiabatic calorimetry of sublimed Sr from 6 K, accuracy stated as 5% at
    10 K and 0.1% from 25 K, as quoted by Alcock et al. 1993) and, below 30
    K, the values Alcock et al. adopt from Roberts 1957 (an impure sample),
    less the electronic part. NIST-JANAF on request. The harmonic heat
    capacity of Sr_sg225.ncmat, from phonons at 293 K, is below the values
    of Boerio and Westrum at all temperatures: by 3.5 to 19% at 6 to 10 K,
    1.1 to 7% at 10 to 20 K, 0.9 to 1.8% at 20 to 100 K, and more towards
    room temperature (about 4% from 280 K), as thermal expansion and
    anharmonicity allow: Cp - Cv, from the expansion of Touloukian et al.
    1975 and the bulk modulus of Buchenau et al. 1984, is 0.6% at 100 K and
    2.1% at 293 K, and with it removed the file is still 0.5 to 2.0% below
    from 20 to 350 K. It is 19 to 37% above Roberts 1957 at 5 to 20 K,
    where Boerio and Westrum are 18 to 26% above Roberts. Its Debye
    temperature at 0 K is 133 K, against 147.0(12) K from Roberts 1957 at
    2.4 to 4.3 K. Left out: two misprinted points of Boerio and Westrum
    (58.55 and 128.10 K) and those they excluded from their fit. The plot
    ends at 300 K.""",
    'COMMENT_S' : """The entropy at a temperature tests the phonon energies
    there. Two evaluations, less the electronic part: Alcock et al. 1993 use
    Roberts 1957 below 20 K (S = 55.00(30) J/(K mol) at 298.15 K), while
    NIST-JANAF (55.69 J/(K mol)) agrees with Boerio and Westrum 1978
    (55.702(33) J/(K mol)). Against the smoothed heat capacity of Boerio and
    Westrum, integrated, Sr_sg225.ncmat is 1.8%, 1.4% and 1.9% below at 50,
    100 and 298 K, which implies phonon energies 0.9%, 1.6% and 4.2% lower
    than those of the spectrum. Against Alcock et al. it is 3.6% above at 50
    K and 0.7% below at 298 K (phonon energies 1.8% higher and 1.6% lower).
    Below 4.2 meV the spectrum is filled as E^2 by NCrystal, which carries
    35% of the mean squared displacement at 293 K. No measured Debye-Waller
    factor of fcc strontium was found.""",
}

def datalib():
    text = validation.lstrip( '\n' )
    for k, v in comments.items():
        text = text.replace( k, ' '.join( v.split() ) )
    compare.export_validation( fn, text )
    T, cp, S = compare.janaf( table, tmin = 100, tmax = 820 )
    r = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
          ' Thermochemical Tables, Fourth Edition, table Sr-002 (strontium,'
          ' alpha)', 'publication' : 'Journal of Physical and Chemical'
          ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
          'doi' : '10.18434/T42S31',
          'url' : 'https://janaf.nist.gov/tables/Sr-002.html' }
    origin = ( ' of fcc (alpha) strontium from 100 to 820 K, the values of'
               ' the table, including the electronic part. An evaluation,'
               ' so shown as calculated.' )
    compare.export_literature(
        'janaf1998_sr', r, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ],
        calculated = True )
    compare.export_literature(
        'janaf1998_sr_entropy', r, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ],
        calculated = True )
    T, cp, S = alcock()
    ra = { 'authors' : [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ],
           'title' : 'Thermodynamic properties of the group IIA elements',
           'publication' : 'Journal of Physical and Chemical Reference'
           ' Data 22 (1993) 1-85', 'year' : 1993,
           'doi' : '10.1063/1.555935' }
    origin = ( ' of fcc (alpha) strontium adopted in Table 5-8 of the'
               ' publication, including the electronic part: fits to the'
               ' measurements of Roberts 1957 below 20 K and of Boerio and'
               ' Westrum 1978 from 30 K, joined by a fit in between. Where the'
               ' fits meet, Cp jumps by 17% at 5 K (the T^3 law of Roberts'
               ' 1957 below) and by 0.6% at 20 and 30 K. Boerio and Westrum'
               ' 1978 (a purer sample) are 18 to 26% above Roberts 1957 at 10'
               ' to 20 K. An evaluation, so shown as calculated.' )
    k = T <= 30
    compare.export_literature(
        'alcock1993_sr', ra, 'Heat capacity Cp from 5 to 30 K (above, the'
        ' table follows the measurements of Boerio and Westrum 1978, shown'
        ' along)' + origin, 'heat_capacity',
        [ { 'temperatures_K' : T[k], 'cp_J_per_K_mol' : cp[k] } ],
        calculated = True )
    compare.export_literature(
        'alcock1993_sr_entropy', ra, 'Entropy from 5 to 298.15 K' + origin,
        'entropy', [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ],
        calculated = True )
    T, cp = boerio()
    compare.export_literature(
        'boerio1978_sr', ra, 'Heat capacity Cp of fcc (alpha) strontium'
        ' measured by J. Boerio and E. F. Westrum Jr., J. Chem. Thermodyn. 10'
        ' (1978) 1 (https://doi.org/10.1016/0021-9614(78)90142-8), as quoted'
        ' in Table 5-12 of the publication, including the electronic part:'
        f' {len( T )} points from {T[0]:g} to {T[-1]:g} K, adiabatic'
        ' calorimetry of sublimed Sr (10 to 24 ppm H, 423 ppm Ca, 615 ppm'
        ' Ba), accuracy stated as 5% at 10 K, 0.1% at 25 K and 0.06% from 25'
        ' to 350 K. Left out: the 7 points marked as excluded from their fit,'
        ' and two misprints (Cp 18.836 at 58.55 K, 5% below the smoothed'
        ' curve of Table 5-13, likely 19.836, and the point printed at'
        ' 128.10 K, likely 138.10 K).', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )

def main():
    plot_structures()
    thermo()
    calorimetry()
    plot_calorimetry( plots.plt() )
    fill()
    datalib()
    review.summary( [ ( 'Sr_sg225.ncmat', stdlib() ) ], [ el ] )
    print( 'msd at 20, 80K:', [ f'{review.msd_at( stdlib(), t )[el]:.5f}'
                                for t in ( 20, 80 ) ] )

if __name__ == '__main__':
    main()
