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
# al. 1988, entropy against Flubacher et al. 1959, and total cross sections
# against EXFOR (single crystals without Bragg scattering, polycrystals,
# and the free atom scattering cross section above 1 eV). Also the files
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

# Single crystals (against bragg=0) and polycrystals: EXFOR subentry, label.
SINGLE = ( ( '22036002', 'Suetomi et al. 1985' ),
           ( '30528006', 'Grabcev et al. 1979' ),
           ( '30668003', 'Maayouf et al. 1983' ),
           ( '30231002', 'Fulfaro et al. 1971' ),
           ( '41323006', 'Zhitarev et al. 1981' ) )
POLY = ( ( '22036004', 'Suetomi et al. 1985, rod' ),
         ( '22036003', 'Suetomi et al. 1985, powders' ),
         ( '30668002', 'Maayouf et al. 1983' ),
         ( '30905002', 'Salama et al. 1983, powder' ) )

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
# displacements and entropy.

[[datafile]]
file = "Ge_sg227_mp.ncmat"
label = "Materials Project mp-32"
reason = "The phonon spectrum of the Materials Project (mp-32, pheasy, DFT \
at a cell 0.3% larger than measured): softer than Ge_sg227.ncmat, with 22% \
of the modes below 10 meV (12%), a mean squared displacement at 293 K of \
0.00840 Aa^2, 16% above the measured 0.00722(13) Aa^2 (Ge_sg227.ncmat \
0.00692 Aa^2, 4% below), and an entropy at 298 K which implies phonon \
energies 5% too low (Ge_sg227.ncmat 1% too high)."
extra = true

[[plot]]
kind = "total_xs"
title = "single crystals"
cfg = ["bragg=0"]
extra_cfg = [""]
comment = "Single crystals at room temperature, against Ge_sg227.ncmat \
without Bragg scattering (as for a crystal off its Bragg reflections). From \
5 meV to 1 eV Suetomi et al. 1985 agree on average (mean ratio 1.004, 80% of \
the points within 0.93 to 1.06), the other three sets are 5 to 8% above. At \
the longest wavelengths (Zhitarev et al. 1981, 13 to 21 Aa) absorption \
dominates."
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
exfor = "30231002"
note = "single crystal"

[[plot.data]]
exfor = "41323006"
note = "single crystal"
extra = true

[[plot]]
kind = "total_xs"
title = "polycrystals"
cfg = [""]
extra_cfg = ["temp=77K"]
comment = "Polycrystalline rods and powders at room temperature. The rod of \
Suetomi et al. 1985 is 11% below Ge_sg227.ncmat on average from 5 meV to \
1 eV (5 to 17%), with the Bragg edges at the right energies: a rod of large \
grains can show texture and extinction. Maayouf et al. 1983 are 15% above, \
and twice the curve below 4 meV, near the Bragg cut-off (1.92 meV). The \
powders of Suetomi et al. 1985 and of Salama et al. 1983 are erratic, from \
0.1 to 1.0 of the curve, and shown on request only."
xmin = 1e-3
xmax = 2

[[plot.data]]
exfor = "22036004"
note = "rod"

[[plot.data]]
exfor = "30668002"

[[plot.data]]
exfor = "22036003"
note = "powders"
extra = true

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
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at 298 K from the heat capacity measured by Flubacher \
et al. 1959 from 2 to 300 K: Ge_sg227.ncmat is 0.9% below it, which \
corresponds to phonon energies 1.1% too high on average at room \
temperature. The heat capacities themselves are not yet included."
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
    plot_xs_exfor( plt )
    koester()
    datalib()

if __name__ == '__main__':
    main()
