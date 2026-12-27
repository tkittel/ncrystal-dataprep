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
# VDOS curve (with the phonons of the Materials Project), the msd against the
# measured Debye-Waller factor, heat capacity and entropy against the
# assessment of Arblaster 2016, and total cross sections against EXFOR. Also
# the files for ncrystal-datalib: validation plots and data from
# publications.

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Au_sg225.ncmat'
el = 'Au'
mpid = 81

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Au at 293K and its
# uncertainty (Aa^2).
butt = ( 0.57, 0.04 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1: model
# of the Debye-Waller factor fitted to the phonon DOS of Lynn et al. 1973 (M,
# nu_m in THz, T_m in K, f_-2, f_2).
sears = ( 196.97, 4.69, 225, 5.439, 0.405 )

# J. W. Arblaster, J. Phase Equilib. Diffus. 37 (2016) 229: selected Cp and
# S (J/(K mol)) of Table 17, and the electronic heat capacity coefficient of
# Table 1 (selected 0.689(1) mJ/(K^2 mol), measured values 0.676 to 0.740).
arblaster = { 'doi' : '10.1007/s11669-016-0449-z', 'gamma' : 0.689e-3,
              'gamma_range' : [ 0.676e-3, 0.740e-3 ] }
arb_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110,
          120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240,
          250, 260, 270, 273.15, 280, 290, 298.15 ]
arb_cp = [ 0.057, 0.433, 1.468, 3.168, 5.212, 7.322, 9.331, 11.174, 12.820,
           14.252, 16.566, 18.307, 19.617, 20.616, 21.392, 22.003, 22.496,
           22.897, 23.229, 23.508, 23.746, 23.950, 24.126, 24.283, 24.421,
           24.544, 24.653, 24.751, 24.841, 24.926, 25.007, 25.081, 25.103,
           25.150, 25.217, 25.271 ]
arb_S = [ 0.0217, 0.148, 0.494, 1.138, 2.06, 3.197, 4.478, 5.847, 7.260,
          8.687, 11.499, 14.191, 16.725, 19.095, 21.309, 23.378, 25.314,
          27.131, 28.841, 30.453, 31.978, 33.424, 34.798, 36.107, 37.356,
          38.551, 39.695, 40.793, 41.848, 42.864, 43.843, 44.789, 45.08,
          45.702, 46.586, 47.285 ]

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
exfor_shown = [ '20823002', '11211004', '30166002', '21017014', '30165002' ]
exfor_extra = [ '21178004', '40109005', '11762005', '11198003', '20105007',
                '21323002', '30164002', '30232002', '12029005', '12241002' ]

def data_file():
    return matutils.subdir( 'results' ) / fn

def label():
    return compare.old( 'Table 4 of Landolt-Boernstein (Lynn et al. 1973), '
                        'kept' )

def mp_curve():
    # Phonon DOS of the Materials Project as a VDOS curve on a uniform grid
    # from 0.5 meV (E^2 below, as in NCrystal).
    E, g, a = compare.mp_phonon_dos( mpid )
    Eu = np.linspace( 5e-4, E[-1], 400 )
    return Eu, np.interp( Eu, E, g ), a

def mp_material( T ):
    E, g, _ = mp_curve()
    c = NC.NCMATComposer( str( data_file() ) )
    c.set_dyninfo_vdos( el, ( E[0], E[-1] ), g )
    return NC.directMultiCreate( c.create_ncmat(), f'temp={T}K' )

def plot_structures():
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    structs = [ ( f'{fn}, COD 9008463 (Wyckoff 1963, a=4.07825)', m, '-' ),
                ( 'COD 9012430 (Jette and Foote 1935, 25C, a=4.0704 kX '
                  'read as Aa)', cif( 'cod_9012430.cif' ), ':' ),
                ( 'COD 9013035 (Suh et al. 1988, 293K, a=4.072)',
                  cif( 'cod_9013035.cif' ), ':' ),
                ( f'mp-{mpid} (DFT, a=4.171)', cif( f'mp-{mpid}.cif' ),
                  '--' ) ]
    from ncdataprep import review
    review.plot_structures( structs, 0, el )

def plot_vdos( plt ):
    E, g = compare.full_vdos( data_file() )
    Em, gm, a = mp_curve()
    curves = ( ( label(), ( E, g ) ),
               ( compare.candidate( f'Materials Project mp-{mpid} (DFT, '
                                    f'a={a:.3f})' ), ( Em, gm ) ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( x, y ) ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        ax.plot( 1e3 * x, y / 1e3, label = lbl, **st )
        Em = 1e3 * np.trapezoid( x * y, x )
        print( f'{lbl}: mean phonon energy {Em:.2f} meV, cut-off '
               f'{1e3 * x[y > 0][-1]:.2f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15,
    # above T=0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu ) / ( 8 * np.pi**2 )

def plot_msd( plt ):
    T = np.linspace( 5, 600, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    msd_f = [ NC.createInfo( f'{data_file()};temp={t}K' ).atominfos[0].msd
              for t in T ]
    msd_m = [ mp_material( t ).info.atominfos[0].msd for t in T ]
    cl = compare.candidate( f'Materials Project mp-{mpid} (DFT)' )
    for lbl, v, st in zip( ( label(), cl ), ( msd_f, msd_m ),
                           compare.styles( [ label(), cl ] ), strict = True ):
        ax.plot( T, v, label = lbl, **st )
    ts = np.array( [ 50, 100, 200, 293, 400, 500, 600 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (from a measured DOS)' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2, '
                                           'Butt et al. 1988' ) )
    m293 = NC.createInfo( f'{data_file()};temp=293.15K' ).atominfos[0].msd
    print( f'msd at 293.15K: file {m293:.6f}, mp-{mpid} '
           f'{mp_material( 293.15 ).info.atominfos[0].msd:.6f}, Sears and '
           f'Shelley (293K) {sears_msd( 293 ):.6f}, Butt et al. '
           f'{butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, T[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    # Cv and entropy of the file against Cp and S of Arblaster 2016 less the
    # electronic part (gamma T).
    T = np.asarray( arb_T, dtype = float )
    g = arblaster['gamma'] * T
    dev = compare.plot_thermo( ( ( label(), data_file() ), ),
                               T, np.asarray( arb_cp ) - g,
                               np.asarray( arb_S ) - g,
                               'Arblaster 2016, less gamma T', 300 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/(Cp-gamma T)-1 and phonon energies from entropy:',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 10, 20, 30, 50, 100, 200, 298.15 ) ) )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 1e-6, 10, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = f'{fn}, 293.15K' )
    for i, s in enumerate( exfor_shown + exfor_extra ):
        E, y, _ = compare.exfor( s )
        r = y / xs( E )
        mk = 'o' if s in exfor_shown else 'x'
        axs[0].plot( E, y, mk, ms = 2, color = f'C{i % 10}',
                     label = f'EXFOR {s}' )
        axs[1].plot( E, r, mk, ms = 2, color = f'C{i % 10}' )
        sel = E < 0.1
        if sel.any():
            print( f'EXFOR {s}: data/file below 0.1 eV median '
                   f'{np.median( r[sel] ):.3f} ({sel.sum()} points)' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].legend( frameon = False, fontsize = 6, ncols = 2 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.5 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Au_sg225.ncmat against measured total cross sections and
# Debye-Waller factor, and assessed heat capacities and entropies.

[[plot]]
kind = "total_xs"
title = "thermal and cold neutrons"
cfg = [""]
extra_cfg = ["temp=77K"]
comment = "Absorption is 90 to 100% of the total cross section of gold below \
0.1 eV, so these data test mostly the absorption cross section (98.65 b at \
2200 m/s, as 1/v): the precise measurement of Dilg et al. 1973 is 0.9% below \
Au_sg225.ncmat (98.68(12) b at 2200 m/s derived there), the other sets 0 to \
2% below. From about 0.3 eV the measurements rise above the curve, by 6 to \
18% up to 1 eV and by factors 1.3 to 2 at 1 to 3 eV: NCrystal takes the \
absorption as 1/v and misses the resonance of Au-197 at 4.9 eV. Shown on \
request: further sets below 0.1 eV, 0 to 4% below the curve, and those of \
Landon and Sailor 1954 and Wood et al. 1955 in the resonance region."
xmin = 1e-6
xmax = 10

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\n\n' for s in exfor_shown ) + \
    ''.join( f'[[plot.data]]\nexfor = "{s}"\nextra = true\n\n'
             for s in exfor_extra ) + """\
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The values selected by Arblaster 2016 from the calorimetry of \
gold, less the electronic part. Au_sg225.ncmat is within 1.7% from 10 to 100 \
K. Above, Cp exceeds the harmonic Cv by thermal expansion and anharmonicity \
(by 2.4% at 298 K), so the entropy tests the phonons there."
xmin = 2
xmax = 300

[[plot.data]]
literature = "arblaster2016_au"
gamma = [6.76e-04, 7.40e-04]
gamma_reference = "10.1007/s11669-016-0449-z"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the mean phonon energies there: \
the values selected by Arblaster 2016, less the electronic part, imply phonon \
energies within 0.8% of those of Au_sg225.ncmat from 10 to 298 K."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2016_au_entropy"
gamma = [6.76e-04, 7.40e-04]
gamma_reference = "10.1007/s11669-016-0449-z"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.57(4) Aa^2 at 293 K, the mean of \
X-ray diffraction measurements, a mean squared displacement of 0.0072(5) \
Aa^2. Au_sg225.ncmat gives 0.0078 Aa^2, 8% more (1.2 standard deviations)."
xmin = 2
xmax = 1337

[[plot.data]]
literature = "butt1988_au"
element = "Au"
"""

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def datalib():
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    aref = ref( [ 'J.W.Arblaster' ], 'Thermodynamic Properties of Gold',
                'Journal of Phase Equilibria and Diffusion 37 (2016) 229-245',
                2016, arblaster['doi'] )
    origin = ( ' of gold from 5 to 298.15 K, the values selected in Table 17'
               ' of the publication from the calorimetry of samples of at'
               ' least 99.999% purity, including the electronic part (gamma'
               ' = 0.689(1) mJ/(K^2 mol), Table 1 there, where the measured'
               ' values range from 0.676 to 0.740). An assessment, so shown as'
               ' calculated.' )
    compare.export_literature(
        'arblaster2016_au', aref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : arb_T,
                             'cp_J_per_K_mol' : arb_cp } ],
        calculated = True )
    compare.export_literature(
        'arblaster2016_au_entropy', aref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : arb_T, 's_J_per_K_mol' : arb_S } ],
        calculated = True )
    compare.export_literature(
        'butt1988_au', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of gold at 293 K, the value recommended in Table'
        ' 1 of the publication from X-ray diffraction measurements.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )

def summary():
    for t in ( 293.15, 100, 20 ):
        info = NC.createInfo( f'{data_file()};temp={t}K' )
        a = info.atominfos[0]
        print( f'{fn}: density {info.density:.4f} g/cm3, msd at {t}K '
               f'{a.msd:.6f} Aa^2, Debye temperature '
               f'{a.debyeTemperature:.1f}K' )
    E, g = compare.full_vdos( data_file() )
    print( f'mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
