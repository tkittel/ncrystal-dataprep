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





# Plots for the README: Bragg cross sections of the structures compared, the
# VDOS curves at 600K (the file) and 300K of Noguere et al. 2020, msd
# against Willis 1963 (20 to 1087C) and Butt et al. 1993 (293K), heat
# capacity and entropy against Huntzicker and Westrum 1971 (and Fink 1982
# at 298K), and total cross sections against EXFOR. Also
# the files for ncrystal-datalib: validation plots, data from publications
# and the data file with the curves at 300K.

import NCrystal as NC
import numpy as np
from produce import fn, fn300

from ncdataprep import compare, matutils, plots, review

R = 8.314462618

# B. T. M. Willis, Proc. R. Soc. A 274 (1963) 134, Table 2 (crystal G,
# neutron diffraction, checked against the page): temperature (C), B of U
# and O (Aa^2), each with its standard deviation. From 325C the refinement
# also displaces O along <111> (relaxation parameter of the table).
willis_C = [ 20, 213, 325, 455, 608, 763, 908, 995, 1087 ]
willis_B = { 'U' : ( [ 0.31, 0.38, 0.51, 0.61, 0.79, 0.85, 1.02, 1.13, 1.21 ],
                     [ 0.04, 0.02, 0.02, 0.02, 0.02, 0.03, 0.03, 0.05,
                       0.05 ] ),
             'O' : ( [ 0.49, 0.75, 0.88, 1.05, 1.26, 1.55, 1.78, 1.86, 2.09 ],
                     [ 0.06, 0.03, 0.03, 0.03, 0.03, 0.07, 0.06, 0.10,
                       0.10 ] ) }
willis = { e : ( v[0][0], v[1][0] ) for e, v in willis_B.items() }

def table( f ):
    import csv
    with ( matutils.subdir( 'input' ) / f ).open() as fh:
        return list( csv.DictReader( x for x in fh
                                     if not x.startswith( '#' ) ) )

def butt():
    # B (Aa^2) and esd of U and O recommended at 293K by Butt et al. 1993
    # (Table 1, from three diffraction studies).
    r = { x['quantity'] : ( float( x['value'] ), float( x['esd'] ) )
          for x in table( 'butt1993_table1_uo2.csv' ) }
    return { 'U' : r['B+ (U)'], 'O' : r['B- (O)'] }

def fink():
    # Cp and Cv (J/(K mol UO2)) at 298K of Fink 1982.
    r = table( 'fink1982_298K.csv' )[0]
    return float( r['Cp_J_per_K_mol'] ), float( r['Cv_J_per_K_mol'] )

# J. J. Huntzicker and E. F. Westrum, J. Chem. Thermodyn. 3 (1971) 61,
# Table 2 (smoothed, checked against the page): Cp and S of UO2 (cal/(K
# mol UO2)). The 30 K row, in the magnetic transition (Cp printed in
# parentheses, no S), is left out. Rows of 273.15 and 298.15 K (printed at
# the end) put in order.
CAL = 4.184
huntz_T = [ 5, 10, 15, 20, 25, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 120,
            130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240, 250,
            260, 270, 273.15, 280, 290, 298.15, 300, 350 ]
huntz_cp = [ 0.0059, 0.0636, 0.277, 0.807, 1.84, 2.37, 2.63, 2.93, 3.27, 3.98,
             4.71, 5.43, 6.14, 6.83, 7.51, 8.17, 8.80, 9.41, 9.98, 10.52,
             11.02, 11.49, 11.92, 12.32, 12.70, 13.05, 13.38, 13.69, 13.99,
             14.27, 14.53, 14.61, 14.79, 15.02, 15.20, 15.24, 16.23 ]
huntz_S = [ 0.0017, 0.0173, 0.0756, 0.219, 0.497, 1.953, 2.285, 2.612, 2.938,
            3.597, 4.265, 4.941, 5.622, 6.304, 6.987, 7.669, 8.348, 9.023,
            9.692, 10.353, 11.006, 11.650, 12.283, 12.904, 13.515, 14.114,
            14.701, 15.277, 15.842, 16.396, 16.940, 17.11, 17.473, 17.996,
            18.41, 18.509, 20.934 ]

# Cp of UO2 at 298.15K, 63.6 J/(K mol), recommended by J. K. Fink, M. G.
# Chasanov and L. Leibowitz, report ANL-CEN-RSD-77-1 (1977),
# https://doi.org/10.2172/5291605, and the standard entropy, 77.03(20)
# J/(K mol), of the CODATA Key Values for Thermodynamics (J. D. Cox, D. D.
# Wagman and V. A. Medvedev, Hemisphere, New York 1989).
thermo298 = { 'cp' : 63.6, 'S' : 77.03 }

def files():
    inp, out = matutils.subdir( 'input' ), matutils.subdir( 'output' )
    return ( ( compare.old( 'Noguere et al. 2020, 600K (kept)' ),
               inp / fn ),
             ( compare.candidate( 'Noguere et al. 2020, 300K' ),
               out / fn300 ) )

def plot_structures():
    inp = matutils.subdir( 'input' )
    s = review.structures(
        matutils.subdir( 'results' ) / fn, inp / fn,
        'NCrystal 4.4.6 (COD 9009049, Wyckoff 1963)',
        [ ( 'COD 1541665 (Wasserstein 1951, uraninite)',
            inp / 'cod_1541665.cif', None ),
          ( 'COD 2310001 (993K)', inp / 'cod_2310001.cif', None ),
          ( 'mp-1597 (DFT)', inp / 'mp-1597.cif', None ) ] )
    review.print_distances( s, [ ( 'U', 'O', 8 ) ] )
    review.plot_structures( s, 0, 'UO2', wl = np.linspace( 0.5, 6.5, 1201 ) )
    a = 5.4682
    print( f'Bragg cut-off: d111 {a / 3**0.5:.4f} Aa, wavelength '
           f'{2 * a / 3**0.5:.3f} Aa, energy '
           f'{1e3 * NC.wl2ekin( 2 * a / 3**0.5 ):.3f} meV' )

def plot_vdos():
    curves = [ ( lbl, { e : compare.full_vdos( f, e ) for e in ( 'U', 'O' ) } )
               for lbl, f in files() ]
    review.plot_vdos( curves, { 'U' : 1 / 3, 'O' : 2 / 3 }, 0.085 )
    for lbl, f in files():
        for e in ( 'U', 'O' ):
            E, g = compare.full_vdos( f, e )
            print( f'{lbl}, {e}: mean phonon energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )

def plot_msd( plt ):
    # msd of U and O of the files against Willis 1963 at all temperatures.
    b = 8 * np.pi**2
    T = np.linspace( 5, 1400, 60 )
    Tw = np.asarray( willis_C, dtype = float ) + 273.15
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    lbls = [ lb for lb, _ in files() ]
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in files() ]
    for ax, e in zip( axs, ( 'U', 'O' ), strict = True ):
        for lbl, m, st in zip( lbls, msd, compare.styles( lbls ),
                               strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if e == 'O'
                     else None, **st )
        B, dB = ( np.asarray( x ) for x in willis_B[e] )
        ax.errorbar( Tw, B / b, dB / b, fmt = 'o', ms = 4, mfc = 'none',
                     color = 'k', capsize = 2, label = compare.measured(
                         'Willis 1963 (neutron, single crystal)' ) if e == 'O'
                     else None )
        bt = butt()[e]
        ax.errorbar( [ 293.0 ], [ bt[0] / b ], [ bt[1] / b ], fmt = 's',
                     ms = 4, color = 'k', capsize = 2, label =
                     compare.measured( 'Butt et al. 1993 (recommended,'
                                       ' 3 studies)' ) if e == 'O' else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, f in files():
        for t in ( 20, 293.15, 600 ):
            m = review.msd_at( f, t )
            print( f'{lbl}: msd at {t}K: U {m["U"]:.5f}, O {m["O"]:.5f} Aa^2' )
        m = review.msd_at( f, 293.0 )
        print( '  against Butt et al. 1993 at 293K: ' + ', '.join(
            f'{e} {m[e]:.5f} / {x / b:.5f} - 1 = {m[e] * b / x - 1:+.1%}'
            f' ({( m[e] * b - x ) / d:+.1f} sigma)'
            for e, ( x, d ) in butt().items() ) )
        for e in ( 'U', 'O' ):
            B, dB = willis_B[e]
            r = [ ( review.msd_at( f, t )[e] * b / x, d / x ) for t, x, d
                  in zip( Tw, B, dB, strict = True ) ]
            print( f'  {e}: file/Willis 1963 at', ', '.join(
                f'{t:g}C {x:.3f}({d:.3f})' for t, ( x, d ) in zip(
                    willis_C, r, strict = True ) ) )

def thermo():
    # Harmonic Cv and entropy against Huntzicker and Westrum 1971 per mol of
    # atoms (plot, the entropy less R ln3 per mol UO2 from 120 K only), and
    # per mol UO2 (printed).
    T = np.asarray( huntz_T, dtype = float )
    cp = CAL * np.asarray( huntz_cp )
    S = CAL * np.asarray( huntz_S )
    sm = np.where( T >= 120, S - R * np.log( 3 ), np.nan )
    compare.plot_thermo( files(), T, cp / 3, sm / 3, 'Huntzicker and Westrum'
                         ' 1971 (with magnetic and crystal-field parts, S'
                         ' less R ln3 from 120 K)', 360 )
    for lbl, f in files():
        cv = 3 * compare.cv_file( f, T )
        s = 3 * compare.entropy_file( f, T )
        print( f'{lbl}: per mol UO2, Cv/Cp-1 at', ', '.join(
            f'{t:g}K {x / y - 1:+.3f}' for t, x, y in zip( T, cv, cp,
                                                         strict = True )
            if t in ( 10, 20, 25, 35, 50, 80, 120, 200, 298.15, 350 ) ) )
        print( '  (S + R ln3)/S - 1 at', ', '.join(
            f'{t:g}K {( x + R * np.log( 3 ) ) / y - 1:+.4f}' for t, x, y in
            zip( T, s, S, strict = True ) if t in ( 120, 200, 298.15,
                                                   350 ) ) )
    cpf, cvf = fink()
    for lbl, f in files():
        cv = 3 * compare.cv_file( f, [ 298.0 ] )[0]
        print( f'{lbl}: Cv at 298K {cv:.2f} J/(K mol UO2), Fink 1982 Cp'
               f' {cpf:.2f} ({cv / cpf - 1:+.2%}), Cv {cvf:.2f}'
               f' ({cv / cvf - 1:+.2%}), (Cp - Cv)/Cp of Fink'
               f' {1 - cvf / cpf:.2%}' )
    for lbl, f in files():
        s = 3 * compare.entropy_file( f, [ 298.15 ] )[0]
        cv = 3 * compare.cv_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: per mol UO2 at 298.15K: S {s:.2f}, S + R ln3 '
               f'{s + R * np.log( 3 ):.2f} against {thermo298["S"]:.2f}'
               f' J/(K mol), Cv {cv:.2f} against Cp {thermo298["cp"]:.2f}'
               ' J/(K mol); Cv at 20, 50, 100, 200K', ' '.join(
                   f'{3 * x:.2f}' for x in compare.cv_file(
                       f, [ 20, 50, 100, 200 ] ) ) )

def exfor_sets():
    # (label, energies, cross sections per UO2, temperature) of the
    # measurements of UO2.
    out = []
    for s, lbl in ( ( '30168002', 'Rodriguez et al. 1967, sintered' ),
                    ( '20161004', 'Beshai 1966, sintered' ) ):
        E, xs, _ = compare.exfor( s )
        out.append( ( f'{lbl} (EXFOR {s})', E, xs, 293.15 ) )
    E, xs, c = compare.exfor( '30636004' )
    for t in sorted( set( c['TEMP'] ) ):
        sel = np.asarray( c['TEMP'] ) == t
        out.append( ( f'Adib et al. 1982, powder, {t:g}K (EXFOR 30636004)',
                      E[sel], xs[sel], t ) )
    return out

def adib_metal():
    # Natural U metal of Adib et al. 1982 (EXFOR 30636002, 293K) against
    # free U atoms above 0.1 eV, a check of their normalisation.
    E, xs, c = compare.exfor( '30636002' )
    sel = ( np.asarray( c['TEMP'] ) == 293 ) & ( E > 0.1 )
    m = NC.load( 'freegas::U/19.1gcm3;temp=293K' )
    r = xs[sel] / compare.total_xs( m, NC.ekin2wl( E[sel] ) )
    print( f'Adib et al. 1982, U metal, 293K, above 0.1 eV: data/free U '
           f'{r.mean():.3f}, std {r.std():.3f} ({sel.sum()} points)' )

def plot_xs_exfor( plt ):
    f = matutils.subdir( 'results' ) / fn
    ecut = NC.wl2ekin( 2 * 5.4682 / 3**0.5 )
    Em = np.geomspace( 1e-3, 2.0, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for t, ls in ( ( 293.15, '-' ), ( 483, '--' ) ):
        m = NC.load( f'{f};temp={t}K' )
        axs[0].plot( Em, 3 * compare.total_xs( m, NC.ekin2wl( Em ) ), ls,
                     lw = 1, color = 'k', label = f'{fn}, {t:g}K' )
    for i, ( lbl, E, xs, t ) in enumerate( exfor_sets() ):
        m = NC.load( f'{f};temp={t}K' )
        r = xs / ( 3 * compare.total_xs( m, NC.ekin2wl( E ) ) )
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}', label = lbl )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, ecut ), ( ecut, 0.1 ), ( 0.1, 2.0 ) ):
            sel = ( lo < E ) & ( hi >= E )
            if sel.sum() > 2:
                print( f'{lbl}: data/file from {1e3 * lo:.4g} to '
                       f'{1e3 * hi:.4g} meV: mean {r[sel].mean():.3f}, '
                       f'std {r[sel].std():.3f} ({sel.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn per UO2]' )
    axs[0].set_ylim( 0, 120 )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].axvline( ecut, color = 'k', lw = 0.5, ls = ':' )
    axs[1].set_ylim( 0.5, 1.5 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    m0, m1 = ( NC.load( f'{g};temp=293.15K' ) for _, g in files() )
    E = np.array( [ 1e-3, 0.01, 0.0253, 0.1, 1.0 ] )
    print( 'Scattering cross section at 293.15K, curves at 300K over 600K at',
           ', '.join( f'{1e3 * e:g} meV {x / y - 1:+.4f}' for e, x, y in zip(
               E, m1.scatter.xsect( ekin = E ), m0.scatter.xsect( ekin = E ),
               strict = True ) ) )

validation = """
# Validation of UO2_sg225_UraniumDioxide.ncmat against measured total cross
# sections, displacements, heat capacity and entropy.

[[datafile]]
file = "UO2_sg225_UraniumDioxide_300K.ncmat"
label = "Noguere et al. 2020, 300 K"
reason = "The phonon spectra Noguere et al. 2020 derived at 300 K, instead of \
those at 600 K: the mean squared displacement of U at 293 K is 8% smaller \
(0.00249 against 0.00272 Aa^2), 11% below the 0.00279(13) Aa^2 recommended \
by Butt et al. 1993 (the curves at 600 K: 2% below) and further below the \
values of Willis 1963 (0.73 to 0.85 of them from 213 to 1087 C), that of O 1% \
smaller, the entropy at 298 K (with R ln3 for the magnetic ground state) \
1.7% below the measured one, and the scattering cross section at 293 K \
changes by less than 2%."
extra = true

[[plot]]
kind = "total_xs"
title = "thermal neutrons"
cfg = [""]
extra_cfg = ["temp=483K"]
comment = "Sintered UO2 at room temperature. Rodriguez et al. 1967 are 1.3% \
below UO2_sg225_UraniumDioxide.ncmat on average above the Bragg cut-off \
(2.05 meV, 6.31 Aa), with a scatter of 4% and the Bragg edges at the right \
energies, and 7% above it below the cut-off. NCrystal leaves out the \
magnetic (paramagnetic) scattering of the U ions, and the sample (95% of \
the crystal density) may scatter at small angles from its pores. Beshai \
1966 (digitised from a figure, not corrected for the resolution) is 12% \
above on average, with a scatter of 20%, mostly at the Bragg edges. The \
powder of Adib et al. 1982 (on request) is 23% below above 0.1 eV, and \
erratic below, while their U metal agrees with free U atoms within 1.5% \
there: the normalisation of the powder is in doubt."
xmin = 1e-4
xmax = 2

[[plot.data]]
exfor = "30168002"
divide_by = 3
note = "sintered"

[[plot.data]]
exfor = "20161004"
divide_by = 3
note = "sintered"

[[plot.data]]
exfor = "30636004"
divide_by = 3
note = "powder"
extra = true

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "COMMENT_MSD"
xmin = 2
xmax = 1500

[[plot.data]]
literature = "willis1963_uo2_u"
element = "U"

[[plot.data]]
literature = "willis1963_uo2_o"
element = "O"

[[plot.data]]
literature = "butt1993_uo2_u"
element = "U"

[[plot.data]]
literature = "butt1993_uo2_o"
element = "O"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 5
xmax = 350

[[plot.data]]
literature = "huntzicker1971_uo2"
divide_by = 3
gamma_reason = "GAMMA_REASON"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "COMMENT_S"
xmin = 5
xmax = 350

[[plot.data]]
literature = "huntzicker1971_uo2_entropy"
divide_by = 3
gamma_reason = "GAMMA_REASON"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The phonon spectra of UO2_sg225_UraniumDioxide.ncmat are \
those Noguere et al. 2020 fitted to their inelastic neutron scattering \
spectra at 600 K. The measured spectra of Pang et al. 2014 and of Noguere et \
al. are only in figures."
"""

comments = {
    'COMMENT_MSD' : """Willis 1963 measured the displacements of U and O
    by neutron diffraction on a single crystal from 20 to 1087 C (293 to
    1360 K). O agrees with UO2_sg225_UraniumDioxide.ncmat within 3% from
    20 to 608 C and is 3 to 8% above it at higher temperatures. U is above
    it at all temperatures: the file gives 0.69(13) of the measured value
    at 20 C, 0.85(4) at 325 C (598 K, about the temperature of its phonon
    spectra), and 0.80 to 0.93 elsewhere (1.4 to 8 standard deviations).
    The phonon spectra at 300 K of Noguere et al. 2020 give 8% less for U.
    Butt et al. 1993 recommend B = 0.22(1) Aa^2 for U and 0.43(1) Aa^2
    for O at 293 K, combined from three later diffraction studies (Rouse,
    Willis and Pryor 1968, Faber and Lander 1976, Ahmed et al. 1977), well
    below the 0.31(4) and 0.49(6) Aa^2 of Willis 1963 at 20 C. Against
    these the file is 2% below for U (0.5 standard deviations) and 11%
    above for O (5 standard deviations), the spectra at 300 K 11% below
    for U and 10% above for O. The measurements disagree among themselves
    by more than their errors, so the U deficit against Willis 1963 alone
    is not established.
    The file uses the phonon spectra of 600 K and the cell of room
    temperature at all temperatures, so it can not follow the further
    softening and thermal expansion far above 600 K. From 325 C the
    refinement also displaces O along the body diagonals (anharmonic
    motion), so B of O is not a plain isotropic displacement there.""",
    'COMMENT_CP' : """Huntzicker and Westrum 1971 (smoothed, per mol of
    UO2, divided by 3). The measured heat capacity of UO2 is not all from
    phonons. Below the antiferromagnetic transition at 30.44 K (its row at
    30 K left out, peak 391 cal/(K mol)) magnons add to it. From there to
    about 120 K the publication finds a large excess, which it ascribes to
    magnetic short-range order and coupling of the U4+ ions to the lattice.
    Above, the crystal-field levels of U4+ add 0.38 cal/(K mol) at 300 K
    (2.5% of Cp). So the harmonic heat capacity of
    UO2_sg225_UraniumDioxide.ncmat is far below at low temperatures (by 71%
    at 10 to 25 K, 19% at 50 K), which says nothing about its phonons.
    Above 120 K the publication accounts for the measured Cp within 1% by
    phonons from the measured dispersion, the crystal-field part and Cp -
    Cv (about 1.6% at 300 K, 1.1% in the tables of Fink 1982): a harmonic
    heat capacity about 3.5 to 4% below Cp at 300 K.
    UO2_sg225_UraniumDioxide.ncmat is 0.2 to 0.5% below at 120 to 200 K
    and 2.9% below at 298 K, consistent within the 1 to 2% such a split
    allows. At these temperatures the heat capacity is close to its
    classical limit: the phonon spectra at 300 K of Noguere et al. 2020,
    rather than those at 600 K, give 0.4% less at 298 K.""",
    'COMMENT_S' : """Huntzicker and Westrum 1971 (per mol of UO2, divided
    by 3). The measured entropy includes that of the magnetic ground state
    of U4+, a triplet according to the publication: R ln3 per mol of UO2
    (3.0 J/(K mol) per atom) once disordered, expected to be released by the
    magnetic transition at 30.44 K and the excess heat capacity up to about
    120 K. So the harmonic entropy of the phonons is expected to be below
    the measured one by about that much. With R ln3 added,
    UO2_sg225_UraniumDioxide.ncmat is 1.9% above the measured entropy at
    120 K, 1.0% at 200 K and 0.3% at 298 K, and the phonon spectra at 300
    K of Noguere et al. 2020 1.6 to 2.0% below. The crystal-field levels
    add a little more entropy near room temperature, not subtracted.""",
    'GAMMA_REASON' : """UO2 is an insulator: its heat capacity beyond the
    phonons, from magnetic order and the crystal-field levels of U4+, is
    not of the form gamma T, so nothing is subtracted.""",
}

def datalib():
    text = validation.lstrip( '\n' )
    for k, v in comments.items():
        text = text.replace( k, ' '.join( v.split() ) )
    compare.export_validation( fn, text )
    compare.export_datafile( fn300 )
    wref = { 'authors' : [ 'B.T.M.Willis' ], 'title' : 'Neutron '
             'diffraction studies of the actinide oxides II. Thermal motions '
             'of the atoms in uranium dioxide and thorium dioxide between '
             'room temperature and 1100 C', 'publication' : 'Proceedings of '
             'the Royal Society of London A 274 (1963) 134-144', 'year' :
             1963, 'doi' : '10.1098/rspa.1963.0118' }
    T = [ t + 273.15 for t in willis_C ]
    for e, name in ( ( 'U', 'uranium' ), ( 'O', 'oxygen' ) ):
        compare.export_literature(
            f'willis1963_uo2_{e.lower()}', wref, f'Debye-Waller factor B of '
            f'the {name} atoms of UO2 from 20 to 1087 C, from neutron '
            'diffraction on a small crystal of fused UO2 (O/U 2.000(5)), '
            'Table 2 of the publication (fluorite structure with isotropic '
            'temperature factors, and from 325 C the O atoms displaced along '
            'the body diagonals), with the standard deviations of the '
            'refinement.', 'debye_waller_b', [ {
                'temperatures_K' : T, 'b_AA2' : willis_B[e][0],
                'b_err_AA2' : willis_B[e][1] } ] )
    bref = { 'authors' : [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ],
             'title' : 'Compilation of temperature factors of cubic'
             ' compounds',
             'publication' : 'Acta Crystallographica A49 (1993) 171-174',
             'year' : 1993, 'doi' : '10.1107/S0108767392006974' }
    for e, name, sign in ( ( 'U', 'uranium', 'B+' ),
                           ( 'O', 'oxygen', 'B-' ) ):
        x, d = butt()[e]
        compare.export_literature(
            f'butt1993_uo2_{e.lower()}', bref, f'Debye-Waller factor B of'
            f' the {name} atoms of UO2 recommended at room temperature (293'
            f' K), {sign} of Table 1 of the publication, combined from the'
            ' diffraction data of Ahmed et al. 1977, Faber and Lander 1976'
            ' and Rouse, Willis and Pryor 1968 (with and without correction'
            ' for thermal diffuse scattering), with its esd.',
            'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                                  'b_AA2' : [ x ], 'b_err_AA2' : [ d ] } ] )
    href = { 'authors' : [ 'J.J.Huntzicker', 'E.F.Westrum' ], 'title' :
             'The magnetic transition, heat capacity, and thermodynamic '
             'properties of uranium dioxide from 5 to 350 K', 'publication' :
             'The Journal of Chemical Thermodynamics 3 (1971) 61-76',
             'year' : 1971, 'doi' : '10.1016/S0021-9614(71)80067-8' }
    origin = ( ' of UO2 per mol of UO2, measured by adiabatic calorimetry, as'
               ' smoothed in Table 2 of the publication, converted from'
               ' cal/(K mol) with 1 cal = 4.184 J. The row at 30 K, in the'
               ' antiferromagnetic transition at 30.44 K, is left out. The'
               ' values include the magnetic part (transition, magnons and'
               ' an excess up to about 120 K) and that of the crystal-field'
               ' levels of U4+ (0.38 cal/(K mol) at 300 K).' )
    j = lambda v: [ float( f'{CAL * x:.5g}' ) for x in v ] # noqa: E731
    compare.export_literature(
        'huntzicker1971_uo2', href, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : huntz_T,
                             'cp_J_per_K_mol' : j( huntz_cp ) } ] )
    compare.export_literature(
        'huntzicker1971_uo2_entropy', href, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : huntz_T, 's_J_per_K_mol' : j( huntz_S ) } ] )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos()
    plot_msd( plt )
    thermo()
    plot_xs_exfor( plt )
    adib_metal()
    datalib()

if __name__ == '__main__':
    main()
