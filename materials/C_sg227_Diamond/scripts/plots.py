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
# VDOS curves of the file and of the Materials Project, msd, heat capacity
# and entropy against DeSorbo 1953, and total cross sections of carbon above
# 1 eV against EXFOR. Also the files for ncrystal-datalib: validation
# plots, data from publications and the data file with the VDOS of the
# Materials Project.

import NCrystal as NC
import numpy as np
from produce import fn, fn_mp, mpid

from ncdataprep import compare, matutils, plots, review

R = 8.314462618
CAL = 4.184

# W. DeSorbo, J. Chem. Phys. 21 (1953) 876, Table II: smoothed Cp and S
# (cal/(g-atom K)) of his calorimetry, checked against the page. Rows below
# 40 K left out: the paper calls its data below about 30 K of heuristic
# value only (p. 876), and prints the 25 and 30 K rows in parentheses. It
# states an inaccuracy of perhaps 5% at 70 K and about 30% at 40 K, and the
# entropy at 298.16 K as 0.568(5) cal/(g-atom K) (abstract).
desorbo_T = [ 40, 50, 60, 70, 75, 80, 90, 100, 110, 120, 125, 130, 140, 150,
              160, 170, 175, 180, 190, 200, 210, 220, 225, 230, 240, 250, 260,
              270, 275, 280, 290, 298.16, 300 ]
desorbo_cp = [ 0.0034, 0.0054, 0.0089, 0.0154, 0.0203, 0.0262, 0.0418,
               0.0590, 0.0820, 0.1120, 0.1295, 0.1481, 0.1899, 0.2391,
               0.2941, 0.3516, 0.3829, 0.4156, 0.4842, 0.5584, 0.6382,
               0.7223, 0.7653, 0.8078, 0.8953, 0.9884, 1.0859, 1.1829,
               1.2319, 1.2810, 1.3790, 1.4615, 1.4805 ]
desorbo_TS = [ 50, 75, 100, 125, 150, 175, 200, 225, 250, 275, 298.16, 300 ]
desorbo_S = [ 0.0032, 0.0083, 0.0192, 0.0393, 0.0722, 0.1202, 0.1828, 0.2601,
              0.3524, 0.4596, 0.5684, 0.5775 ]

# COD 2300702 (Houben et al., J. Appl. Cryst. 56 (2023) 633): Uiso of C
# from neutron powder diffraction (time of flight, Rietveld) at 293K. COD
# 2300703 (the same sample, other data) has 0.00050(3) Aa^2.
houben = ( 293.0, 0.001710, 0.000004 )

EXFOR = ( ( '11026005', 'Rayburn and Wollan 1965, diamond dust' ),
          ( '11361002', 'Havens 1952, carbon' ),
          ( '11020003', 'Simpson et al. 1964, carbon' ),
          ( '21144002', 'Egelstaff 1952, natural carbon' ) )
# Shown on the validation page: all but Egelstaff 1952 (3.4% below the
# others on average, with a scatter of 4%).

def files():
    inp, out = matutils.subdir( 'input' ), matutils.subdir( 'output' )
    return ( ( compare.old( 'Xie et al. 1999 (kept)' ), inp / fn ),
             ( compare.candidate( f'Materials Project mp-{mpid}' ),
               out / fn_mp ) )

def plot_structures():
    inp = matutils.subdir( 'input' )
    s = review.structures(
        matutils.subdir( 'results' ) / fn, inp / fn,
        'NCrystal 4.4.6 (COD 9008564, Wyckoff 1963)',
        [ ( 'COD 9012290 (Straumanis and Aka 1951, 293K)',
            inp / 'cod_9012290.cif', None ),
          ( 'COD 9011997 (Hom et al. 1975, 298K)', inp / 'cod_9011997.cif',
            None ),
          ( 'COD 2300702 (Houben et al. 2023, 293K)', inp / 'cod_2300702.cif',
            None ),
          ( f'mp-{mpid} (DFT)', inp / f'mp-{mpid}.cif', None ) ] )
    review.print_distances( s, [ ( 'C', 'C', 4 ) ] )
    review.plot_structures( s, 0, 'Diamond', wl = np.linspace( 0.3, 4.5,
                                                               841 ) )

def plot_vdos():
    E, g, a = compare.mp_phonon_dos( mpid )
    curves = [ ( files()[0][0], { 'C' : compare.full_vdos( files()[0][1] ) } ),
               ( compare.candidate( f'Materials Project mp-{mpid} (pheasy, '
                                    f'a={a:.4f}Aa)' ), { 'C' : ( E, g ) } ) ]
    review.plot_vdos( curves, { 'C' : 1.0 }, 0.18 )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        print( f'{lbl}: mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f}'
               f' meV, weight below 40.5 meV '
               f'{np.trapezoid( g[E <= 0.0405], E[E <= 0.0405] ):.4f}' )

def plot_msd():
    review.plot_msd( files(), [ 'C' ], [ ( compare.measured(
        'Houben et al. 2023 (COD 2300702)' ), houben[0],
        { 'C' : houben[1] } ) ], tmax = 1000 )
    for lbl, f in files():
        print( f'{lbl}: msd at 20, 293.15, 600K', ' '.join(
            f'{review.msd_at( f, t )["C"]:.6f}' for t in ( 20, 293.15, 600 ) ),
               'Aa^2' )

def plot_thermo():
    # Cv and entropy against DeSorbo 1953 at the rows with both (plot), and
    # Cv/Cp-1 at all rows (printed).
    cp = dict( zip( desorbo_T, desorbo_cp, strict = True ) )
    TS = np.asarray( desorbo_TS, dtype = float )
    dev = compare.plot_thermo( files(), TS, CAL * np.array( [ cp[t] for t in
                                                             desorbo_TS ] ),
                               CAL * np.asarray( desorbo_S ),
                               'DeSorbo 1953 (smoothed)', 320 )
    for lbl, ( _, ds ) in dev.items():
        print( f'{lbl}: phonon energies from entropy at',
               ', '.join( f'{t:g}K {100 * x:+.2f}%' for t, x in
                          zip( TS, ds, strict = True ) ) )
        S = compare.entropy_file( dict( files() )[lbl], [ 298.16 ] )[0]
        print( f'  S at 298.16K {S:.4f} against {CAL * 0.5684:.4f} J/(K mol)'
               f' ({S / ( CAL * 0.5684 ) - 1:+.4f})' )
    T = np.asarray( desorbo_T, dtype = float )
    for lbl, f in files():
        r = compare.cv_file( f, T ) / ( CAL * np.asarray( desorbo_cp ) ) - 1
        print( f'{lbl}: Cv/Cp-1 at', ', '.join(
            f'{t:g}K {x:+.3f}' for t, x in zip( T, r, strict = True ) ) )
    T = [ 20, 30, 50, 100, 200 ]
    c = { lbl : compare.cv_file( f, T ) for lbl, f in files() }
    a, b = c.values()
    print( 'Cv of the file over that of the Materials Project at',
           ', '.join( f'{t}K {x / y - 1:+.3f}' for t, x, y in zip(
               T, a, b, strict = True ) ) )

def plot_xs_exfor( plt ):
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    Em = np.geomspace( 0.05, 1000, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), lw = 1,
                 color = 'k', label = f'{fn}, 293.15K' )
    for i, ( s, lbl ) in enumerate( EXFOR ):
        E, xs, _ = compare.exfor( s )
        r = xs / compare.total_xs( m, NC.ekin2wl( E ) )
        axs[0].plot( E, xs, 'o', ms = 3, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        axs[1].plot( E, r, 'o', ms = 3, color = f'C{i}' )
        sel = ( E >= 1 ) & ( E <= 100 )
        if sel.any():
            print( f'EXFOR {s} ({lbl}): data/file from 1 to 100 eV mean '
                   f'{r[sel].mean():.4f}, std {r[sel].std():.4f} '
                   f'({sel.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, 8 )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.9, 1.1 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    print( f'{fn}: total cross section at 1, 10 eV', ' '.join(
        f'{x:.4f}' for x in compare.total_xs( m, NC.ekin2wl(
            np.array( [ 1.0, 10.0 ] ) ) ) ), 'b' )

validation = """
# Validation of C_sg227_Diamond.ncmat against measured total cross sections,
# displacements, heat capacity and entropy.

[[datafile]]
file = "C_sg227_Diamond_mp.ncmat"
label = "Materials Project mp-66"
reason = "The phonon spectrum of the Materials Project (mp-66, pheasy, DFT): \
the same mean squared displacement at 293 K as C_sg227_Diamond.ncmat \
(0.00181 Aa^2), but its heat capacity at 298 K is 1.6% above the measured \
one, which a harmonic heat capacity can not exceed, and its entropy 1.1% \
above."
extra = true

[[plot]]
kind = "total_xs"
title = "epithermal neutrons"
cfg = [""]
comment = "Bulk diamond has no measured total cross sections in EXFOR at \
thermal energies (those of nanodiamond powders are dominated by small \
angle scattering and hydrogen). Above 1 eV the phonons no longer matter, \
and the cross sections of other forms of carbon test the scattering \
length: the diamond dust of Rayburn and Wollan 1965 is 0.4% above \
C_sg227_Diamond.ncmat at 1.44 eV, Havens 1952 0.2% above and Simpson et al. \
1964 0.6% below on average from 1 to 100 eV. Neutron-electron scattering, \
which NCrystal leaves out, adds about 0.2% at these energies."
xmin = 0.5
xmax = 1000

[[plot.data]]
exfor = "11026005"
note = "diamond dust"

[[plot.data]]
exfor = "11361002"

[[plot.data]]
exfor = "11020003"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "The only measured value found: Houben et al. 2023 refined \
0.00171 Aa^2 at 293 K from neutron powder diffraction, 5% below \
C_sg227_Diamond.ncmat (0.00181 Aa^2). A second refinement of the same \
sample (other detector data, COD 2300703) gave 0.00050(3) Aa^2, so the \
uncertainty is far larger than the 0.000004 Aa^2 stated."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "houben2023_diamond"
element = "C"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "DeSorbo 1953, smoothed, from 40 K (the publication calls its \
data below about 30 K of heuristic value only, and states an inaccuracy of \
perhaps 5% at 70 K and about 30% at 40 K). The harmonic heat capacity of \
C_sg227_Diamond.ncmat is within 1.3% of it from 90 to 130 K and 1.2 to 2.4% \
below from 140 to 300 K (2.0% at 298 K). Cp - Cv of diamond is below 0.1% \
there, so the phonon spectrum is slightly too stiff at room temperature, as \
the entropy also shows. At 50 to 70 K it is 15 to 23% above, more than the \
stated inaccuracy: the heat capacity there comes from the modes below about \
40 meV, where the curve is extended as E^2 (1.1% of the modes). The \
Materials Project spectrum is 1.4 to 2.8% above from 110 to 300 K and 8 to \
10% above at 60 to 70 K, which a harmonic heat capacity can not be."
xmin = 5
xmax = 300

[[plot.data]]
literature = "desorbo1953_diamond"
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "DeSorbo 1953, from the measured heat capacity, 50 to 300 K: \
C_sg227_Diamond.ncmat is 2.3% below it at 298 K, which corresponds to \
phonon energies 0.2% too high on average. The Materials Project spectrum is \
1.1% above (energies 0.1% too low). Below 150 K the entropy is less than \
0.3 J/(K mol) and tests little."
xmin = 5
xmax = 300

[[plot.data]]
literature = "desorbo1953_diamond_entropy"
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of diamond in numbers was \
found: the phonon dispersion was measured by Warren et al. 1967, and the \
spectra derived from it are only in figures."
"""

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title, 'publication' :
             publication, 'year' : year, 'doi' : doi }

def datalib():
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    compare.export_datafile( fn_mp )
    dref = ref( [ 'W.DeSorbo' ], 'Specific heat of diamond at low '
                'temperatures', 'The Journal of Chemical Physics 21 (1953) '
                '876-880', 1953, '10.1063/1.1699050' )
    origin = ( ' of diamond (about 80 g of fragmented boart), from adiabatic'
               ' calorimetry from 20 to 300 K, as smoothed in Table II of the'
               ' publication, converted from cal/(g-atom K) with 1 cal ='
               ' 4.184 J. The rows at 25 and 30 K are left out: the'
               ' publication calls its data below about 30 K of heuristic'
               ' value only, and states an inaccuracy of perhaps 5% at 70 K'
               ' and about 30% at 40 K.' )
    j = lambda v: [ float( f'{CAL * x:.5g}' ) for x in v ] # noqa: E731
    compare.export_literature(
        'desorbo1953_diamond', dref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : desorbo_T,
                             'cp_J_per_K_mol' : j( desorbo_cp ) } ] )
    compare.export_literature(
        'desorbo1953_diamond_entropy', dref, 'Entropy' + origin + ' The'
        ' abstract gives 0.568(5) cal/(g-atom K) at 298.16 K.', 'entropy',
        [ { 'temperatures_K' : desorbo_TS, 's_J_per_K_mol' : j( desorbo_S ) }
          ] )
    compare.export_literature(
        'houben2023_diamond', ref( [ 'A.Houben', 'Y.Meinerzhagen',
                                     'N.Nachtigall', 'P.Jacobs',
                                     'R.Dronskowski' ], 'POWTEX visits '
                                   'POWGEN', 'Journal of Applied '
                                   'Crystallography 56 (2023) 633-642', 2023,
                                   '10.1107/S1600576723002819' ),
        'Isotropic displacement Uiso of C in diamond powder at 293 K, from a '
        'Rietveld refinement of neutron time-of-flight data (POWTEX detector '
        'at POWGEN), as in Crystallography Open Database entry 2300702. The '
        'refinement of other data of the same sample (entry 2300703, '
        'Uiso 0.00050(3) Aa^2, and a cell 0.14% larger than all other '
        'measurements) is left out.', 'msd',
        [ { 'temperatures_K' : [ houben[0] ], 'msd_AA2' : [ houben[1] ],
            'msd_err_AA2' : [ houben[2] ] } ], terms = 'CC0-1.0',
        stated_at = 'https://www.crystallography.net/cod/' )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos()
    plot_msd()
    plot_thermo()
    plot_xs_exfor( plt )
    datalib()

if __name__ == '__main__':
    main()
