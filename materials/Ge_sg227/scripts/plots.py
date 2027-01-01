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
# VDOS curves of the file and of the Materials Project, msd against Butt et
# al. 1988, heat capacity and entropy against Flubacher et al. 1959, and
# total cross sections
# against EXFOR (single crystals without Bragg scattering, polycrystals, and
# the free atom scattering cross section above 1 eV). Also the files
# for ncrystal-datalib: validation plots, data from publications and the
# data file with the VDOS of the Materials Project.

import json

import NCrystal as NC
import numpy as np
from produce import fn, fn_mp, mpid

from ncdataprep import compare, matutils, plots, review

CAL = 4.184

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended B of Ge at 293K (Aa^2).
butt = ( 0.57, 0.01 )

# P. Flubacher, A. J. Leadbetter and J. A. Morrison, Phil. Mag. 4 (1959)
# 273, Table 5: entropy of Ge at 298.15K from the measured Cp,
# 7.432(15) cal/(g atom K).
flubacher_S = ( 298.15, 7.432 * CAL, 0.015 * CAL )

# The same, Table 2: smoothed Cp and Cp - Cv of Ge (cal/(g atom K), Cp - Cv
# not printed below 90 K), checked against the page.
flubacher_T = [ 2.5, 5, 10, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 90, 100,
                120, 140, 160, 180, 200, 220, 240, 260, 280, 300 ]
flubacher_cp = [ 0.0001413, 0.001199, 0.01394, 0.07672, 0.2174, 0.4140,
                 0.6316, 0.8531, 1.067, 1.479, 1.879, 2.269, 2.640, 2.989,
                 3.302, 3.838, 4.261, 4.587, 4.837, 5.033, 5.190, 5.318,
                 5.423, 5.511, 5.590 ]
flubacher_dcv = [ 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.001, 0.001, 0.003,
                  0.005, 0.007, 0.009, 0.011, 0.013, 0.015, 0.017, 0.020,
                  0.023 ]

# Single crystals (against bragg=0) and polycrystals: EXFOR subentry, label.
SINGLE = ( ( '22036002', 'Suetomi et al. 1985' ),
           ( '30528006', 'Grabcev et al. 1979' ),
           ( '30668003', 'Maayouf et al. 1983' ),
           ( '30231002', 'Fulfaro 1971' ),
           ( '41323006', 'Zhitarev et al. 1981' ) )
POLY = ( ( '22036004', 'Suetomi et al. 1985' ),
         ( '30668002', 'Maayouf et al. 1983' ),
         ( '30905002', 'Salama 1983, powder' ) )

def files():
    inp, out = matutils.subdir( 'input' ), matutils.subdir( 'output' )
    return ( ( compare.old( 'Nelin and Nilsson 1972, 80K (kept)' ),
               inp / fn ),
             ( compare.candidate( f'Materials Project mp-{mpid}' ),
               out / fn_mp ) )

def plot_structures():
    inp = matutils.subdir( 'input' )
    s = review.structures(
        matutils.subdir( 'results' ) / fn, inp / fn,
        'NCrystal 4.4.6 (COD 9008567, Wyckoff 1963)',
        [ ( 'COD 9011050 (Cooper 1962, 298K)', inp / 'cod_9011050.cif',
            None ),
          ( 'COD 9011629 (Smakula and Kalnajs 1955, 298K)',
            inp / 'cod_9011629.cif', None ),
          ( 'COD 9011999 (Hom et al. 1975, 298K)', inp / 'cod_9011999.cif',
            None ),
          ( f'mp-{mpid} (DFT)', inp / f'mp-{mpid}.cif', None ) ] )
    review.print_distances( s, [ ( 'Ge', 'Ge', 4 ) ] )
    review.plot_structures( s, 0, 'Ge', wl = np.linspace( 0.5, 6.6, 1221 ) )

def plot_vdos():
    E, g, a = compare.mp_phonon_dos( mpid )
    curves = [ ( files()[0][0], { 'Ge' : compare.full_vdos(
        files()[0][1] ) } ), ( compare.candidate(
            f'Materials Project mp-{mpid} (pheasy, a={a:.4f}Aa)' ),
                               { 'Ge' : ( E, g ) } ) ]
    review.plot_vdos( curves, { 'Ge' : 1.0 }, 0.040 )
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        print( f'{lbl}: mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f}'
               f' meV, modes below 10 meV '
               f'{np.trapezoid( g[E <= 0.010], E[E <= 0.010] ):.3f}' )

def plot_msd():
    b = 8 * np.pi**2
    review.plot_msd( files(), [ 'Ge' ], [ ( compare.measured(
        f'B={butt[0]}({butt[1] * 100:.0f})Aa^2, Butt et al. 1988' ), 293,
        { 'Ge' : butt[0] / b } ) ], tmax = 1200 )
    print( f'Butt et al.: msd {butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )
    for lbl, f in files():
        m = review.msd_at( f, 293.15 )['Ge']
        print( f'{lbl}: msd at 20, 293.15K {review.msd_at( f, 20 )["Ge"]:.5f}'
               f' {m:.5f} Aa^2 ({m / ( butt[0] / b ) - 1:+.3f} against Butt '
               'et al.)' )

def thermo():
    T, S, dS = flubacher_S
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        s = compare.entropy_file( f, [ T ] )[0]
        d = compare.softening( E, g, [ T ], [ S ] )[0]
        print( f'{lbl}: S(298.15K) {s:.3f} against {S:.3f}({dS:.3f}) J/(K '
               f'mol), phonon energies from entropy {100 * d:+.2f}%; Cv at '
               '20, 50, 100, 200, 298.15K', ' '.join(
                   f'{x:.3f}' for x in compare.cv_file(
                       f, [ 20, 50, 100, 200, 298.15 ] ) ) )

def plot_cp( plt ):
    # Cv of the files against the measured Cp, and against Cp - (Cp - Cv)
    # of Flubacher et al. (printed).
    T = np.asarray( flubacher_T, dtype = float )
    cp = CAL * np.asarray( flubacher_cp )
    cv = cp - CAL * np.asarray( flubacher_dcv )
    Tc = np.linspace( 2, 310, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    lbls = [ lb for lb, _ in files() ]
    for ( lbl, f ), st in zip( files(), compare.styles( lbls ),
                               strict = True ):
        c = compare.cv_file( f, T )
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, c / cv - 1, marker = 'o', ms = 3, label = lbl, **st )
        print( f'{lbl}: Cv/(Cp-(Cp-Cv))-1 at', ', '.join(
            f'{t:g}K {x:+.3f}' for t, x in zip( T, c / cv - 1,
                                                strict = True ) ) )
    axs[0].plot( T, cp, 'ko', ms = 3, label = compare.measured(
        'Cp, Flubacher et al. 1959' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / measured Cv - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( 2, 310 )
    plots.save( fig, 'heatcapacity.svg' )

def ratio( m, s, emin, emax ):
    E, xs, _ = compare.exfor( s )
    r = xs / compare.total_xs( m, NC.ekin2wl( E ) )
    sel = ( emin <= E ) & ( emax >= E )
    return E, xs, r, sel

def plot_xs_exfor( plt ):
    f = matutils.subdir( 'results' ) / fn
    Em = np.geomspace( 1.5e-4, 2.5, 600 )
    fig, axs = plt.subplots( 2, 2, figsize = ( 9.6, 6.0 ), sharex = True,
                             layout = 'constrained' )
    for k, ( sets, cfg, title ) in enumerate( (
            ( SINGLE, ';bragg=0', 'Single crystals, against bragg=0' ),
            ( POLY, '', 'Polycrystals' ) ) ):
        m = NC.load( f'{f};temp=293.15K{cfg}' )
        axs[0][k].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), lw = 1,
                        color = 'k', label = f'{fn}, 293.15K{cfg}' )
        for i, ( s, lbl ) in enumerate( sets ):
            E, xs, r, sel = ratio( m, s, 0.005, 1.0 )
            axs[0][k].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                            label = f'{lbl} (EXFOR {s})' )
            axs[1][k].plot( E, r, 'o', ms = 2, color = f'C{i}' )
            if sel.any():
                print( f'{title}: EXFOR {s} ({lbl}): data/file from 5 meV to '
                       f'1 eV: mean {r[sel].mean():.3f}, from '
                       f'{np.percentile( r[sel], 10 ):.3f} to '
                       f'{np.percentile( r[sel], 90 ):.3f} (10 to 90%, '
                       f'{sel.sum()} points)' )
            lo = E < 0.004
            if lo.any():
                print( f'   below 4 meV: mean {r[lo].mean():.3f} '
                       f'({lo.sum()} points)' )
        axs[0][k].set_title( title, loc = 'left' )
        axs[0][k].set_ylim( 0, 20 )
        axs[0][k].legend( frameon = False, fontsize = 6 )
        axs[1][k].axhline( 1, color = 'k', lw = 0.5 )
        axs[1][k].set_ylim( 0.6, 1.4 )
        axs[1][k].set_xlabel( 'Neutron energy [eV]' )
        axs[1][k].set_xscale( 'log' )
        axs[1][k].set_xlim( Em[0], Em[-1] )
    axs[0][0].set_ylabel( 'Total cross section [barn]' )
    axs[1][0].set_ylabel( f'Data / {fn}' )
    plots.save( fig, 'xs_exfor.svg' )

def koester():
    # Free atom scattering cross section at 1.26 and 5.19 eV (EXFOR
    # 22046018, one value for both) against the scattering of the file.
    d = json.loads( ( matutils.subdir( 'input' ) / 'exfor_22046018.json'
                      ).read_text() )['data']['data']
    m = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K' )
    for e in ( d[0][0], d[1][0] ):
        x = m.scatter.xsect( ekin = e )
        print( f'Koester et al. 1987: {d[2][0]}({d[3][0]}) b, {fn} at {e} eV'
               f' {x:.3f} b ({x / d[2][0] - 1:+.4f})' )
    ad = NC.atomDB( 'Ge' )
    print( f'NCrystal Ge: b_coh {ad.coherentScatLenFM():.4f} fm, sigma_inc '
           f'{ad.incoherentXS():.4f} b, free scattering '
           f'{ad.freeScatteringXS():.4f} b, absorption {ad.captureXS():.3f} b'
           f'; neutron-electron scattering at eV: 2 Z |b_ne| / b = '
           f'{2 * 32 * 1.32e-3 / ad.coherentScatLenFM():.4f}' )

validation = """
# Validation of Ge_sg227.ncmat against measured total cross sections,
# displacements, heat capacity and entropy.

[[datafile]]
file = "Ge_sg227_mp.ncmat"
label = "Materials Project mp-32"
reason = "The phonon spectrum of the Materials Project (mp-32, pheasy, DFT \
at a cell 0.3% larger than measured): softer than Ge_sg227.ncmat, with 22% \
of the modes below 10 meV (12%), a mean squared displacement at 293 K of \
0.00840 Aa^2, 16% above the measured 0.00722(13) Aa^2 (Ge_sg227.ncmat \
0.00692 Aa^2, 4% below), and an entropy at 298 K which implies phonon \
energies 6% too low (Ge_sg227.ncmat 1% too high). Its heat capacity is 38% \
above the measured one at 20 K and 10% at 50 K (Ge_sg227.ncmat 1.2% and \
0.2%)."
extra = true

[[plot]]
kind = "total_xs"
title = "single crystals"
cfg = ["bragg=0"]
extra_cfg = [""]
comment = "Single crystals at room temperature, against Ge_sg227.ncmat \
without Bragg scattering (as for a crystal off its Bragg reflections). From \
5 meV to 1 eV Suetomi et al. 1985 agree on average (mean ratio 1.004, 80% of \
the points within 0.93 to 1.06), Grabcev et al. 1979 and Maayouf et al. 1983 \
are 5 to 8% above. Zhitarev et al. 1981 (13 to 21 Aa, below the Bragg \
cut-off, where absorption dominates) are 0.7% above on average (-2.5 to \
+4.9%). Fulfaro 1971 (on request), measured along the (111) direction only, \
scatter by up to 33% where Bragg reflections of the crystal remove neutrons, \
and are 7% above on average, as Maayouf et al. 1983."
xmin = 1e-4
xmax = 2

[[plot.data]]
exfor = "22036002"
note = "single crystal"

[[plot.data]]
exfor = "30528006"
note = "single crystal"

[[plot.data]]
exfor = "30668003"
note = "single crystal"

[[plot.data]]
exfor = "41323006"
note = "single crystal"

[[plot.data]]
exfor = "30231002"
note = "single crystal, (111) direction"
extra = true

[[plot]]
kind = "total_xs"
title = "polycrystals"
cfg = [""]
extra_cfg = ["temp=77K"]
comment = "Polycrystals at room temperature. Suetomi et al. 1985 (EXFOR \
describes a rod and powders of three grain sizes up to 3 mm, with the best \
fit of their calculation for 74 micron grains) are 11% below Ge_sg227.ncmat \
on average from 5 meV to 1 eV (5 to 17%), with the Bragg edges at the right \
energies: large grains can show extinction. Maayouf et al. 1983 are 15% \
above, and twice the curve below 4 meV, near the Bragg cut-off (1.92 meV). \
On request: the powder of Salama 1983, from 0.25 to 0.95 of the curve below \
0.1 eV."
xmin = 1e-3
xmax = 2

[[plot.data]]
exfor = "22036004"

[[plot.data]]
exfor = "30668002"

[[plot.data]]
exfor = "30905002"
note = "powder"
extra = true

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.57(1) Aa^2 at 293 K from three \
X-ray studies, a mean squared displacement of 0.00722(13) Aa^2. \
Ge_sg227.ncmat, from the phonon spectrum measured at 80 K, gives 0.00692 \
Aa^2, 4% less, as expected of phonons that soften slightly on heating. The \
phonons of the Materials Project give 16% more."
xmin = 2
xmax = 1200

[[plot.data]]
literature = "butt1988_ge"
element = "Ge"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Flubacher et al. 1959, smoothed values of their calorimetry \
(stated accuracy 2% at the lowest temperatures, 0.2% above 20 K). Against Cv \
= Cp - (Cp - Cv), with Cp - Cv as given in the publication (0.3 to 0.4% of \
Cp from 240 to 300 K), the harmonic heat capacity of Ge_sg227.ncmat is \
within 1.3% from 15 to 240 K and 1.4 to 1.6% below from 260 to 300 K, \
consistent with its phonon energies 1.2% too high from the entropy. At 2.5, \
5 and 10 K it is 20, 14 and 4% above: there the heat capacity comes from the \
modes below about 2 meV, under the first point of the curve (3.8 meV), below \
which NCrystal extends it as E^2. The Materials Project spectrum is far too \
soft at low temperatures: 38% above at 20 K, 10% at 50 K and 4% at 100 K."
xmin = 2
xmax = 300

[[plot.data]]
literature = "flubacher1959_ge"
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at 298 K from the heat capacity measured by Flubacher \
et al. 1959 from 2 to 300 K: Ge_sg227.ncmat is 0.9% below it, which \
corresponds to phonon energies 1.2% too high on average at room \
temperature."
xmin = 5
xmax = 300

[[plot.data]]
literature = "flubacher1959_ge_entropy"
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The phonon spectrum of Ge_sg227.ncmat is the one Nelin and \
Nilsson 1972 measured at 80 K (digitised from a figure): no measured \
spectrum in numbers was found."
"""

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title, 'publication' :
             publication, 'year' : year, 'doi' : doi }

def datalib():
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    compare.export_datafile( fn_mp )
    compare.export_literature(
        'butt1988_ge', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature '
                            'factors of cubic elements', 'Acta '
                            'Crystallographica A44 (1988) 396-399', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of germanium at 293 K, the value recommended in'
        ' Table 1 of the publication from three X-ray diffraction studies'
        ' (Batterman and Chipman 1962, Ludewig 1973, Ghezzi, Merlini and'
        ' Pace 1967).', 'debye_waller_b', [ {
            'temperatures_K' : [ 293.0 ], 'b_AA2' : [ butt[0] ],
            'b_err_AA2' : [ butt[1] ] } ] )
    fref = ref( [ 'P.Flubacher', 'A.J.Leadbetter', 'J.A.Morrison' ], 'The'
                ' heat capacity of pure silicon and germanium and properties'
                ' of their vibrational frequency spectra', 'Philosophical'
                ' Magazine 4 (1959) 273-294', 1959,
                '10.1080/14786435908233340' )
    compare.export_literature(
        'flubacher1959_ge', fref, 'Heat capacity Cp of germanium (rods of 59'
        ' ohm cm, electronic part negligible), measured by adiabatic'
        ' calorimetry from 2.5 to 300 K, as smoothed in Table 2 of the'
        ' publication, converted from cal/(g atom K) with 1 cal = 4.184 J.'
        ' Stated accuracy 2% at the lowest temperatures, 0.5% from 10 to 20 K'
        ' and 0.2% above. Table 2 also gives Cp - Cv, from 0.001 cal/(g atom'
        ' K) at 90 K to 0.023 at 300 K (0.4% of Cp).',
        'heat_capacity', [ { 'temperatures_K' : flubacher_T,
                             'cp_J_per_K_mol' : [
                                 float( f'{CAL * x:.5g}' )
                                 for x in flubacher_cp ] } ] )
    T, S, dS = flubacher_S
    compare.export_literature(
        'flubacher1959_ge_entropy', ref( [ 'P.Flubacher', 'A.J.Leadbetter',
                                           'J.A.Morrison' ], 'The heat '
                                         'capacity of pure silicon and '
                                         'germanium and properties of their '
                                         'vibrational frequency spectra',
                                         'Philosophical Magazine 4 (1959) '
                                         '273-294', 1959,
                                         '10.1080/14786435908233340' ),
        'Entropy of germanium at 298.15 K, 7.432(15) cal/(g atom K) in Table'
        ' 5 of the publication, from the heat capacity measured by adiabatic'
        ' calorimetry from 2 to 300 K.', 'entropy', [ {
            'temperatures_K' : [ T ], 's_J_per_K_mol' : [ round( S, 3 ) ],
            's_err_J_per_K_mol' : [ round( dS, 3 ) ] } ] )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos()
    plot_msd()
    thermo()
    plot_cp( plt )
    plot_xs_exfor( plt )
    koester()
    datalib()

if __name__ == '__main__':
    main()
