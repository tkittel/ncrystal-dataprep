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
# VDOS curve, the msd against the measured Debye-Waller factor, heat capacity
# and entropy against the evaluation of Arblaster 2018, and total cross
# sections against EXFOR. Also the files for ncrystal-datalib: validation
# plots and data from publications.

import csv

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Pd_sg225.ncmat'
el = 'Pd'

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Pd at 293K and its
# uncertainty (Aa^2).
butt = ( 0.45, 0.06 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1: model
# of the Debye-Waller factor fitted to a measured phonon DOS (M, nu_m in THz,
# T_m in K, f_-2, f_2).
sears = ( 106.42, 6.88, 330, 4.526, 0.439 )

# Heat capacity: J. W. Arblaster, Johnson Matthey Technol. Rev. 62 (2018) 48,
# Table I (input/arblaster2018_table1.csv), selected Cp and S from 5 to
# 298.15 K, and the electronic heat capacity coefficient gamma (J/(K^2 mol))
# with its error and the Debye temperature at 0 K (K) with its error selected
# by G. T. Furukawa, M. L. Reilly and J. S. Gallagher, J. Phys. Chem. Ref.
# Data 3 (1974) 163, p. 180. Rows are compared in the ranges (K) below, the
# entropy at the temperatures (K) below.
furukawa_gamma = ( 9.40e-3, 0.09e-3 )
furukawa_theta0 = ( 274.5, 2.5 )
furukawa_doi = '10.1063/1.3253137'
arblaster_doi = '10.1595/205651318X696648'
hc_ranges = ( ( 5, 10 ), ( 10, 20 ), ( 20, 30 ), ( 30, 60 ), ( 60, 100 ),
              ( 100, 200 ), ( 200, 298.15 ) )
hc_s_at = ( 20, 50, 100, 200, 298.15 )

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
exfor_shown = [ '31092002', '11926003', '11926004', '21143002', '30828003' ]
exfor_extra = []

def data_file():
    return matutils.subdir( 'results' ) / fn

def label():
    return compare.old( 'Fig. 4 of Landolt-Boernstein (Miiller and '
                        'Brockhouse 1971, 296K), kept' )

def plot_structures():
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    structs = [ ( f'{fn}, COD 9008478 (Wyckoff 1963, a=3.8898)', m, '-' ),
                ( 'COD 9009820 (Ellner 1981)', cif( 'cod_9009820.cif' ),
                  ':' ),
                ( 'COD 9012962 (Owen and Yates 1933, 18C, a=3.8824 kX '
                  'read as Aa)', cif( 'cod_9012962.cif' ), ':' ),
                ( 'mp-2 (DFT, a=3.917)', cif( 'mp-2.cif' ), '--' ) ]
    from ncdataprep import review
    review.plot_structures( structs, 0, el )

def plot_vdos( plt ):
    curves = ( ( label(), compare.full_vdos( data_file() ) ), )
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
    T = np.linspace( 5, 1000, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    msd_f = [ NC.createInfo( f'{data_file()};temp={t}K' ).atominfos[0].msd
              for t in T ]
    ax.plot( T, msd_f, label = label(), **compare.styles( [ label() ] )[0] )
    ts = np.array( [ 100, 200, 293, 400, 600, 800, 1000 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (from a measured DOS)' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2, '
                                           'Butt et al. 1988' ) )
    m293 = NC.createInfo( f'{data_file()};temp=293.15K' ).atominfos[0].msd
    print( f'msd at 293.15K: file {m293:.6f}, Sears and '
           f'Shelley (293K) {sears_msd( 293 ):.6f}, Butt et al. '
           f'{butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, T[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def arblaster():
    # T (K), Cp and S (J/(K mol)) of Table I of Arblaster 2018.
    lines = ( matutils.subdir( 'input' ) / 'arblaster2018_table1.csv'
              ).read_text().splitlines()
    rows = list( csv.DictReader( r for r in lines if not r.startswith( '#' ) ) )
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def plot_heat( plt ):
    # Cv of the curve against Cp - gamma T of Arblaster 2018 (mean per range,
    # and smallest and largest), entropy against S - gamma T, Debye
    # temperatures at 0 K and from Cv. Printed as rows of tables in
    # markdown, and plotted.
    gamma = furukawa_gamma[0]
    th0, dth0 = furukawa_theta0
    T, cp, S = arblaster()
    E, g = compare.full_vdos( data_file() )
    cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
    sf = np.array( [ compare.entropy( E, g, t ) for t in T ] )
    lat = cp - gamma * T
    r = cv / lat - 1
    print( f'Debye temperature at 0K: curve {compare.theta0( E, g ):.1f}K, '
           f'Furukawa et al. {th0}({dth0})K' )
    print( '| | ' + ' | '.join( f'Cv {lo:g}-{hi:g}K' for lo, hi in hc_ranges )
           + ' | ' + ' | '.join( f'S {t:g}K' for t in hc_s_at ) + ' |' )
    ms = compare.in_ranges( T, hc_ranges, closed = True )
    rs = [ sf[t == T][0] / ( S[t == T][0] - gamma * t ) - 1 for t in hc_s_at ]
    print( '| mean | ' + ' | '.join(
        f'{100 * r[m].mean():+.1f}%' for m in ms ) + ' | ' + ' | '.join(
            f'{100 * x:+.1f}%' for x in rs ) + ' |' )
    print( '| range | ' + ' | '.join(
        f'{100 * r[m].min():+.1f} to {100 * r[m].max():+.1f}%' for m in ms )
           + ' |' )
    rg = [ cv[t == T][0] / ( cp[t == T][0] - gm * t ) - 1
           for t in ( 10, 20 ) for gm in ( gamma - furukawa_gamma[1],
                                           gamma + furukawa_gamma[1] ) ]
    print( 'Cv/(Cp - gamma T) - 1 with gamma -1 and +1 sd at 10, 20K: '
           + ', '.join( f'{100 * x:+.1f}%' for x in rg ) )
    de = [ ( sf[t == T][0] - S[t == T][0] + gamma * t ) / ( 3 * compare.R )
           for t in hc_s_at ]
    print( 'phonon energies from the entropy at ' + ', '.join(
        f'{t:g}K {100 * x:+.1f}%' for t, x in zip( hc_s_at, de,
                                                     strict = True ) ) )
    print( 'electronic part gamma T / Cp at ' + ', '.join(
        f'{t:g}K {gamma * t / c:.0%}' for t, c in zip( T, cp, strict = True )
        if t in ( 5, 10, 20, 50, 100, 298.15 ) ) )
    for t in ( 5, 10, 15, 20, 30, 50, 100 ):
        k = t == T
        th = compare.debye_from_cv( [ t, t ], [ cv[k][0], lat[k][0] ] )
        print( f'Debye temperature from Cv at {t}K: curve {th[0]:.0f}K, '
               f'Cp - gamma T {th[1]:.0f}K' )
    Tc = np.geomspace( 1, 300, 80 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Tc, compare.debye_from_cv(
        Tc, [ compare.cv( E, g, t ) for t in Tc ] ), label = label(),
                 **compare.style( label() ) )
    k = T <= 120
    axs[0].plot( T[k], compare.debye_from_cv( T[k], lat[k] ), 'o',
                 color = 'k', ms = 3, mfc = 'none', label = compare.measured(
                     'Arblaster 2018 (evaluation), Cp - gamma T' ) )
    axs[0].errorbar( [ 1.5 ], [ th0 ], [ dth0 ], fmt = 'D', color = 'k',
                     ms = 4, label = compare.measured(
                         'Furukawa et al. 1974 (evaluation), at 0 K' ) )
    axs[0].set_ylim( 240, 300 )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].plot( T, 100 * r, 'o', color = 'k', ms = 3, mfc = 'none' )
    axs[1].set_ylabel( 'Cv against\nCp - gamma T [%]' )
    axs[1].set_ylim( -10, 10 )
    axs[2].plot( T, 100 * ( sf / ( S - gamma * T ) - 1 ), 'o-', color = 'k',
                 ms = 3, mfc = 'none', lw = 0.5 )
    axs[2].set_ylabel( 'S against\nS - gamma T [%]' )
    axs[2].set_ylim( -10, 10 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 320 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_title( 'Arblaster 2018, Table I, less gamma T (gamma = '
                      f'{1e3 * gamma:.2f} mJ/(K^2 mol), Furukawa et al. 1974)',
                      loc = 'left', fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 1e-3, 10, 800 )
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
        sel = E < 10
        if sel.any():
            print( f'EXFOR {s}: data/file below 10 eV median '
                   f'{np.median( r[sel] ):.3f} ({sel.sum()} points)' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].legend( frameon = False, fontsize = 6, ncols = 2 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.7, 3 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Pd_sg225.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Duggal and Thaper 1962 and Teich et al. 1967 are within 3% of \
Pd_sg225.ncmat from 2 meV to 0.1 eV (7% below at 5 to 10 meV, near the Bragg \
cut-off at 4.1 meV, for Teich). From 0.3 to 2.5 eV the sets disagree: Teich \
et al. 1967 is 12 to 15% below, Richter and Bagge 1964 2 to 7% below, Meaze \
and Kim 2011 7 to 15% above. Scattering lengths are taken as constant and \
absorption as 1/v, so the resonance near 2.9 eV is missing, where the \
measurements reach 2.8 times the curve."
xmin = 1e-3
xmax = 10

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\n\n' for s in exfor_shown ) + \
    ''.join( f'[[plot.data]]\nexfor = "{s}"\nextra = true\n\n'
             for s in exfor_extra ) + """\
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Selected heat capacity of Arblaster 2018 (an evaluation, based \
mainly on Boerstoel et al., Clusius and Schachinger and Mitacek and Aston), \
less the electronic part gamma T, with gamma = 9.40(9) mJ/(K^2 mol) and the \
Debye temperature at 0 K 274.5(2.5) K selected by Furukawa et al. 1974. The \
Debye temperature at 0 K of Pd_sg225.ncmat is 272 K. Its Cv is 2 to 6% below \
Cp - gamma T from 5 to 20 K, where gamma T is 79 to 19% of Cp, within 2.3% \
from 20 to 60 K, and 1.5 to 3.4% above from 60 to 298 K. The electronic heat \
capacity of palladium is enhanced by spin fluctuations at low temperatures \
and need not stay gamma T higher up, and Cp - Cv (no data held) also adds to \
Cp near room temperature, so the excess above 60 K does not show phonons too \
soft."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2018_pd"
gamma = [{g0:.3e}, {g1:.3e}]
gamma_reference = "{doi}"
gamma_reason = "The electronic heat capacity coefficient selected by Furukawa \
et al. 1974 (p. 180), with its error."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Selected entropy of Arblaster 2018 (37.638 J/(K mol) at 298.15 K) \
less gamma T as for the heat capacity. Pd_sg225.ncmat is 4.6% below at 20 \
K, within 1.7% from 50 to 200 K and 1.9% above at 298 K."
xmin = 5
xmax = 300

[[plot.data]]
literature = "arblaster2018_pd_entropy"
gamma = [{g0:.3e}, {g1:.3e}]
gamma_reference = "{doi}"
gamma_reason = "The electronic heat capacity coefficient selected by Furukawa \
et al. 1974 (p. 180), with its error."

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.45(6) Aa^2 at 293 K, the mean of \
X-ray diffraction measurements, a mean squared displacement of 0.0057(8) \
Aa^2. Pd_sg225.ncmat gives 0.0055 Aa^2, 3% less."
xmin = 2
xmax = 1828

[[plot.data]]
literature = "butt1988_pd"
element = "Pd"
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
    g, dg = furukawa_gamma
    compare.export_validation( fn, validation.lstrip( '\n' ).format(
        g0 = g - dg, g1 = g + dg, doi = furukawa_doi ) )
    ARB = ref( [ 'J.W.Arblaster' ], 'A re-assessment of the thermodynamic '
               'properties of palladium: improved values for the enthalpy of '
               'fusion', 'Johnson Matthey Technology Review 62 (2018) 48-59',
               2018, arblaster_doi )
    T, cp, S = arblaster()
    compare.export_literature(
        'arblaster2018_pd', ARB, 'Selected heat capacity of palladium from 5 '
        'to 298.15 K, Table I of the publication: an evaluation based mainly '
        'on the measurements of Boerstoel et al., Clusius and Schachinger and '
        'Mitacek and Aston. The electronic part is included.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )
    compare.export_literature(
        'arblaster2018_pd_entropy', ARB, 'Selected entropy of palladium from '
        '5 to 298.15 K, Table I of the publication (an evaluation, from the '
        'selected heat capacity). The electronic part is included.',
        'entropy', [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ] )
    compare.export_literature(
        'butt1988_pd', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of palladium at 293 K, the value recommended in'
        ' Table 1 of the publication from diffraction measurements.',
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
    plot_heat( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
