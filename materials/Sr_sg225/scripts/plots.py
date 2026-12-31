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
# 298.15K. Also the files for ncrystal-datalib: validation plots and the heat
# capacities and entropies of NIST-JANAF and Alcock et al.

import csv

import numpy as np
from produce import fn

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

def alcock():
    # Cp and S of Table 5-8 of Alcock et al. 1993 (5 to 298.15K): T, Cp, S.
    text = ( matutils.subdir( 'input' ) / 'alcock1993_table5-8.csv'
             ).read_text().splitlines()
    rows = list( csv.DictReader( r for r in text if not r.startswith( '#' ) ) )
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T', 'Cp', 'S' ) )

def theta0( E, g ):
    # Debye temperature at 0K (K) of a VDOS curve from E=0 (as full_vdos),
    # from its E^2 part below the grid.
    return ( 3 * E[1]**2 / g[1] )**( 1 / 3 ) / compare.KB

def calorimetry():
    # Cv of the file against Cp - gamma T of Alcock et al. (mean of
    # Cv/(Cp - gamma T) - 1 over the rows in cp_ranges), the entropy against
    # S - gamma T at s_at (S/S-1, and the change of the phonon energies it
    # implies, positive where the measured entropy is lower), and the Debye
    # temperature at 0K.
    T, cp, S = alcock()
    E, g = compare.full_vdos( stdlib() )
    cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
    r = cv / ( cp - gamma * T ) - 1
    for lo, hi in cp_ranges:
        sel = ( lo <= T ) & ( ( hi > T ) | ( hi == T[-1] ) )
        print( f'Cv/(Cp-gamma T)-1 (Alcock et al.) at {lo:g} to {hi:g}K: '
               f'mean {100 * r[sel].mean():+.1f}%, from '
               f'{100 * r[sel].min():+.1f}% to {100 * r[sel].max():+.1f}%' )
    print( 'Cv/(Cp-gamma T)-1 (Alcock et al.) at', ', '.join(
        f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True ) ) )
    for t in s_at:
        sm = S[t == T][0] - gamma * t
        s = compare.entropy( E, g, t )
        print( f'T={t:g}K: S/(S-gamma T)-1 (Alcock et al.) '
               f'{100 * ( s / sm - 1 ):+.1f}%, phonon energies from entropy '
               f'{100 * ( s - sm ) / ( 3 * compare.R ):+.1f}%' )
    print( f'Debye temperature at 0K: file {theta0( E, g ):.1f}K, Roberts '
           f'1957 {theta0_roberts[0]}({theta0_roberts[1]})K' )

def plot_calorimetry( plt ):
    # Cv of the file against Cp - gamma T of Alcock et al.: Cv/T^3 (with the
    # T^3 law of Roberts 1957), Cv/(Cp - gamma T) - 1, and the phonon energies
    # implied by the entropy (S - gamma T).
    T, cp, S = alcock()
    E, g = compare.full_vdos( stdlib() )
    lbl = compare.old( 'Buchenau et al. 1984' )
    st = compare.style( lbl )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.0 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.geomspace( 1, 300, 200 )
    cv = lambda x: np.array( [ compare.cv( E, g, t ) # noqa: E731
                               for t in x ] )
    axs[0].plot( Tc, 1e3 * cv( Tc ) / Tc**3, label = lbl, **st )
    meas = compare.measured( 'Alcock et al. 1993, Table 5-8, less gamma T' )
    axs[0].plot( T, 1e3 * ( cp - gamma * T ) / T**3, 'ko', ms = 3,
                 mfc = 'none', label = meas )
    a = 1e3 * 12 * np.pi**4 * compare.R / ( 5 * theta0_roberts[0]**3 )
    axs[0].plot( [ 1, 5 ], [ a, a ], 'k:', lw = 1.2, label = (
        f'T^3 law of Roberts 1957 (Debye temperature '
        f'{theta0_roberts[0]:g} K)' ) )
    axs[1].plot( T, 100 * ( cv( T ) / ( cp - gamma * T ) - 1 ), marker = 'o',
                 ms = 3, label = lbl, **st )
    s = np.array( [ compare.entropy( E, g, t ) for t in T ] )
    axs[2].plot( T, 100 * ( s - S + gamma * T ) / ( 3 * compare.R ),
                 marker = 'o', ms = 3, label = lbl, **st )
    for x in ( 20, 30 ):
        for ax in axs[1:]:
            ax.axvline( x, color = '0.7', lw = 0.5, ls = ':' )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Cv / T^3 of the lattice\n[mJ/(K^4 mol)]' )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1 [%]' )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 300 )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[1].text( 21, 0.9, 'joining fit\n20 to 30 K', fontsize = 6,
                 va = 'top', transform = axs[1].get_xaxis_transform() )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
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
# Validation of Sr_sg225.ncmat against evaluated heat capacities and
# entropies.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 5
xmax = 300

[[plot.data]]
literature = "alcock1993_sr"
gamma = [3.46e-03, 3.82e-03]
gamma_reference = "10.1063/1.555935"

[[plot.data]]
literature = "janaf1998_sr"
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
    'COMMENT_CP' : """Values adopted by Alcock et al. 1993 below 298.15 K
    (fits to Roberts 1957 below 20 K and to Boerio and Westrum 1978 from 30
    K, joined by a fit in between) and NIST-JANAF from 100 K, less the
    electronic part. The harmonic heat capacity of Sr_sg225.ncmat, from
    phonons at 293 K, is 16 to 37% above Alcock et al. at 5 to 20 K and 1.1%
    below on average at 30 to 100 K. Below 20 K the measurements disagree:
    the smoothed values of Boerio and Westrum 1978 (a purer sample, not
    shown) are 18 to 26% above those of Roberts 1957 at 10 to 20 K, and
    Sr_sg225.ncmat is 2 to 5% below them there. Its Debye temperature at 0 K
    is 133 K, against 147.0(12) K from Roberts 1957 at 2.4 to 4.3 K. Towards
    room temperature the harmonic heat capacity is 1.5 to 4.1% below, as
    thermal expansion and anharmonicity allow, so the plot ends at 300 K.""",
    'COMMENT_S' : """The entropy at a temperature tests the phonon energies
    there. Against Alcock et al. 1993 (less the electronic part)
    Sr_sg225.ncmat is 3.6% above at 50 K, 1.0% above at 100 K and 0.7% below
    at 298 K, which implies phonon energies 1.8% and 1.1% higher at 50 and
    100 K and 1.6% lower at 298 K than those of the spectrum. The standard
    entropy is disputed: Alcock et al. adopt 55.00(30) J/(K mol), with Roberts
    1957 below 20 K, while NIST-JANAF (55.69 J/(K mol)) leaves out Roberts and
    agrees with Boerio and Westrum 1978 (55.702(33) J/(K mol)), against which
    Sr_sg225.ncmat is 2.0%
    below at 298 K (phonon energies 4.4% lower). Below 4.2 meV the spectrum
    is filled as E^2 by NCrystal, which carries 35% of the mean squared
    displacement at 293 K. No measured Debye-Waller factor of fcc strontium
    was found.""",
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
    origin = ( ' of fcc (alpha) strontium from 5 to 298.15 K adopted in Table'
               ' 5-8 of the publication, including the electronic part:'
               ' fits to the measurements of Roberts 1957 below 20 K and of'
               ' Boerio and Westrum 1978 from 30 K, joined by a fit in'
               ' between. Where the fits meet, Cp jumps by 17% at 5 K (the'
               ' T^3 law of Roberts 1957 below) and by 0.6% at 20 and 30 K.'
               ' Boerio and Westrum 1978 (a purer sample) are 18 to 26%'
               ' above Roberts 1957 at 10 to 20 K. An evaluation, so shown'
               ' as calculated.' )
    compare.export_literature(
        'alcock1993_sr', ra, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ],
        calculated = True )
    compare.export_literature(
        'alcock1993_sr_entropy', ra, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ],
        calculated = True )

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
