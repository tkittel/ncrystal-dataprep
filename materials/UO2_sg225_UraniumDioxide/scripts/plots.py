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
# against Willis 1963, the heat capacity and entropy at 298.15K, and
# total cross sections against EXFOR. Also the files for ncrystal-datalib:
# validation plots, data from publications and the data file with the
# curves at 300K.

import NCrystal as NC
import numpy as np
from produce import fn, fn300

from ncdataprep import compare, matutils, plots, review

R = 8.314462618

# B. T. M. Willis, Proc. R. Soc. A 274 (1963) 134, Table 2 (crystal G,
# neutron diffraction): B of U and O at 20C (Aa^2), with their standard
# deviations.
willis = { 'U' : ( 0.31, 0.04 ), 'O' : ( 0.49, 0.06 ) }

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

def plot_msd():
    b = 8 * np.pi**2
    review.plot_msd( files(), [ 'U', 'O' ], [ ( compare.measured(
        'Willis 1963 (neutron, 20C)' ), 293, { e : v[0] / b for e, v
                                               in willis.items() } ) ],
                     tmax = 1500 )
    for e, ( x, dx ) in willis.items():
        print( f'Willis 1963, {e}: msd {x / b:.5f}({dx / b:.5f}) Aa^2' )
    for lbl, f in files():
        for t in ( 20, 293.15, 600 ):
            m = review.msd_at( f, t )
            print( f'{lbl}: msd at {t}K: U {m["U"]:.5f}, O {m["O"]:.5f} Aa^2'
                   + ( ' (against Willis 1963: ' + ', '.join(
                       f'{e} {m[e] / ( willis[e][0] / b ) - 1:+.3f}'
                       for e in ( 'U', 'O' ) ) + ')' if t == 293.15
                       else '' ) )

def thermo():
    # Harmonic entropy and Cv per mol of UO2 at 298.15K, and the entropy
    # with R ln 3 added for the triplet ground state of U4+.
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
# sections and displacements.

[[datafile]]
file = "UO2_sg225_UraniumDioxide_300K.ncmat"
label = "Noguere et al. 2020, 300 K"
reason = "The phonon spectra Noguere et al. 2020 derived at 300 K, instead of \
those at 600 K: the mean squared displacement of U at 293 K is 8% smaller \
(0.00249 against 0.00272 Aa^2), further below the measured 0.0039(5) Aa^2, \
that of O 1% smaller, and the scattering cross section at 293 K changes by \
less than 2%."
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
comment = "Willis 1963 measured the displacements of U and O by neutron \
diffraction on a single crystal from 20 to 1087 C. At 20 C: O 0.0062(8) \
Aa^2, as UO2_sg225_UraniumDioxide.ncmat (0.00605 Aa^2), and U 0.0039(5) \
Aa^2, against 0.00272 Aa^2 (31% less, 2.4 standard deviations). The phonon \
spectra at 300 K of Noguere et al. 2020 give 0.00249 Aa^2 for U. The \
higher temperatures of the table are not yet included."
xmin = 2
xmax = 1500

[[plot.data]]
literature = "willis1963_uo2_u"
element = "U"

[[plot.data]]
literature = "willis1963_uo2_o"
element = "O"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The phonon spectra of UO2_sg225_UraniumDioxide.ncmat are \
those Noguere et al. 2020 fitted to their inelastic neutron scattering \
spectra at 600 K. The measured spectra of Pang et al. 2014 and of Noguere et \
al. are only in figures."
"""

def datalib():
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    compare.export_datafile( fn300 )
    wref = { 'authors' : [ 'B.T.M.Willis' ], 'title' : 'Neutron '
             'diffraction studies of the actinide oxides II. Thermal motions '
             'of the atoms in uranium dioxide and thorium dioxide between '
             'room temperature and 1100 C', 'publication' : 'Proceedings of '
             'the Royal Society of London A 274 (1963) 134-144', 'year' :
             1963, 'doi' : '10.1098/rspa.1963.0118' }
    for e, name in ( ( 'U', 'uranium' ), ( 'O', 'oxygen' ) ):
        compare.export_literature(
            f'willis1963_uo2_{e.lower()}', wref, f'Debye-Waller factor B of '
            f'the {name} atoms of UO2 at 20 C, from neutron diffraction on a '
            'small crystal of fused UO2 (O/U 2.000(5)), Table 2 of the '
            'publication (fluorite structure with isotropic temperature '
            'factors).', 'debye_waller_b', [ {
                'temperatures_K' : [ 293.15 ], 'b_AA2' : [ willis[e][0] ],
                'b_err_AA2' : [ willis[e][1] ] } ] )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos()
    plot_msd()
    thermo()
    plot_xs_exfor( plt )
    adib_metal()
    datalib()

if __name__ == '__main__':
    main()
