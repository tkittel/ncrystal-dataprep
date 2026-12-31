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
# the VDOS curve, msd against measured Debye-Waller factors, heat capacity
# and entropy against the calorimetry of Jennings et al. 1960, total cross
# sections against EXFOR, and the effect of the anisotropic displacements
# measured. Also the files for ncrystal-datalib. NIST-JANAF has no Y, and
# the Materials Project no phonons of Y.

import csv

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, plots

el = 'Y'
tmax = 1751
# N. Gopi Krishna and D. B. Sirdeshmukh, Acta Cryst. A54 (1998) 513,
# Table 1 (recommended at 295(3) K, from Gopikrishna et al. 1986): B_a
# 0.83(2), B_c 0.80(3), mean 0.82(2) Aa^2.
krishna = { 'T' : 295, 'Ba' : 0.83, 'Bc' : 0.80, 'B' : 0.82, 'dB' : 0.02 }
# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1 (Y:
# M, nu_m THz, T_m K, f_-2, f_2), fitted to the phonon spectrum of Sinha
# et al. 1970.
sears = ( 88.906, 4.76, 228, 3.454, 0.503 )
# Heat capacity. Jennings et al. 1960 (input/jennings1960_table1.csv): the
# smoothed Cp and S of Table I from 15 K (the lowest measured temperature,
# below extrapolated). Tsang et al. 1985 (input/tsang1985_table7.csv): gamma
# (J/(K^2 mol)) and the Debye temperature at 0 K (K), fitted from 1 to 20
# K, and (p. 242) the total enhancement lambda_total = 0.74 of gamma (0.44
# from spin fluctuations, 0.30 from phonons). gamma0 = gamma/(1 +
# lambda_total): the electronic heat capacity lies between gamma0 T and
# gamma T where the enhancement fades (from 20 K, above the fit of gamma).
# Rows are compared in the ranges (K) below, the entropy at the
# temperatures (K) below.
jennings_tmin = 15
lambda_total = 0.74
hc_ranges = ( ( 15, 20 ), ( 20, 30 ), ( 30, 60 ), ( 60, 100 ), ( 100, 200 ),
              ( 200, 340 ) )
hc_s_at = ( 20, 50, 100, 298.15 )
jennings_doi = '10.1063/1.1731516'
tsang_doi = '10.1103/PhysRevB.31.235'
exfor_sets = ( ( '11886007', 'Rustad et al. 1954' ),
               ( '11634004', 'Schmunk et al. 1960' ),
               ( '11788005', 'Seth et al. 1958' ),
               ( '21842022', 'Koester et al. 1981' ) )

def data_file():
    return matutils.subdir( 'results' ) / fn

def table( name ):
    # Rows (dicts) of a CSV file in input/, comment lines left out.
    with ( matutils.subdir( 'input' ) / name ).open() as f:
        return list( csv.DictReader( r for r in f if not r.startswith( '#' ) ) )

def tsang():
    # gamma (J/(K^2 mol)) and the Debye temperature at 0 K (K) with its
    # error, of Table VII (this study).
    r = next( r for r in table( 'tsang1985_table7.csv' )
              if r['reference'] == 'this study' )
    th, dth = r['theta_D_K'].split( '+-' )
    return ( 1e-3 * float( r['gamma_mJ_per_K2_mol'].split( '+-' )[0] ),
             float( th ), float( dth ) )

def jennings():
    # T (K), Cp and S (J/(K mol)) of Table I from jennings_tmin.
    rows = [ r for r in table( 'jennings1960_table1.csv' )
             if float( r['T_K'] ) >= jennings_tmin ]
    return tuple( np.array( [ float( r[k] ) for r in rows ] )
                  for k in ( 'T_K', 'Cp', 'S' ) )

def kept():
    return compare.old( 'Landolt-Boernstein, kept' )

def sears_b( T ):
    # Model B (Aa^2) of Sears and Shelley (eqs. 14 and 15), above 0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu )

def msd_at( f, T ):
    return NC.createInfo( f'{f};temp={T}K' ).atominfos[0].msd

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'Y_sg194.ncmat, COD 9010984 (Spedding et al. 1956)', new,
                 '-' ),
               ( 'COD 9008521 (Wyckoff 1963)', cif( 'cod_9008521.cif' ),
                 ':' ),
               ( 'mp-112 (DFT)', cif( 'mp-112.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        xs = m.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| to the '
               f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} '
               '(0.5-7Aa)' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Y at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, g = compare.full_vdos( data_file() )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( 1e3 * E, g / 1e3, label = kept(), **compare.style( kept() ) )
    print( f'{kept()}: mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f}'
           ' meV, Cv at 20, 100, 200, 298.15K [J/(K mol)]: ' + ', '.join(
               f'{compare.cv( E, g, t ):.2f}' for t in ( 20, 100, 200,
                                                       298.15 ) )
           + f', S at 298.15K {compare.entropy( E, g, 298.15 ):.2f} '
           'J/(K mol)' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    T = np.linspace( 5, tmax, 80 )
    b = 8 * np.pi**2
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, [ msd_at( data_file(), t ) for t in T ], label = kept(),
             **compare.style( kept() ) )
    ts = np.linspace( 60, tmax, 30 )
    ax.plot( ts, sears_b( ts ) / b, ':', color = 'C0', lw = 1,
             label = 'model of Sears and Shelley 1991 (Sinha et al. 1970)' )
    ax.errorbar( [ krishna['T'] ], [ krishna['B'] / b ],
                 [ krishna['dB'] / b ], fmt = 'D', ms = 4, color = 'k',
                 mfc = 'none', capsize = 3, label = compare.measured(
                     'recommended by Gopi Krishna and Sirdeshmukh 1998' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, tmax )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    bf = b * msd_at( data_file(), krishna['T'] )
    print( f'B at {krishna["T"]}K: file {bf:.4f}, Gopi Krishna and '
           f'Sirdeshmukh {krishna["B"]}({krishna["dB"]}), file/measured-1 '
           f'{bf / krishna["B"] - 1:+.1%} '
           f'({( bf - krishna["B"] ) / krishna["dB"]:+.1f} sd), Sears and '
           f'Shelley {sears_b( krishna["T"] ):.4f} Aa^2; B_c/B_a '
           f'{krishna["Bc"] / krishna["Ba"]:.3f}' )

def plot_heat( plt ):
    # Cv of the curve against Cp - gamma T and Cp - gamma0 T of Jennings et
    # al. (mean per range), entropy against S - gamma T and S - gamma0 T,
    # Debye temperatures at 0 K and from Cv. Printed as rows of tables in
    # markdown, and plotted.
    gamma, th0, dth0 = tsang()
    gamma0 = gamma / ( 1 + lambda_total )
    T, cp, S = jennings()
    E, g = compare.full_vdos( data_file() )
    cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
    print( f'Debye temperature at 0K: curve {compare.theta0( E, g ):.1f}K, '
           f'Tsang et al. {th0}+-{dth0}K, gamma {1e3 * gamma:.3f}, gamma0 '
           f'{1e3 * gamma0:.3f} mJ/(K^2 mol)' )
    print( '| electronic part | ' + ' | '.join(
        f'Cv {lo}-{hi}K' for lo, hi in hc_ranges ) + ' | ' + ' | '.join(
            f'S {t:g}K' for t in hc_s_at ) + ' |' )
    res = {}
    for lbl, gm in ( ( 'gamma T', gamma ), ( 'gamma0 T', gamma0 ) ):
        r = cv / ( cp - gm * T ) - 1
        rr = [ r[m].mean() for m in compare.in_ranges( T, hc_ranges ) ]
        rs = [ compare.entropy( E, g, t ) / ( S[t == T][0] - gm * t ) - 1
               for t in hc_s_at ]
        print( f'| {lbl} | ' + ' | '.join( f'{100 * x:+.1f}%'
                                          for x in ( *rr, *rs ) ) + ' |' )
        print( f'{lbl}: Cv/(Cp - electronic)-1 at', ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True ) ) )
        res[lbl] = r
    for t in ( 15, 20, 30, 40, 60, 100 ):
        k = t == T
        print( f'Debye temperature from Cv at {t}K: curve '
               f'{compare.debye_from_cv( [ t ], cv[k] )[0]:.0f}K, Cp - gamma T '
               f'{compare.debye_from_cv( [ t ], cp[k] - gamma * t )[0]:.0f}K,'
               ' Cp - gamma0 T '
               f'{compare.debye_from_cv( [ t ], cp[k] - gamma0 * t )[0]:.0f}K' )
    # gamma0 T only from 20 K, above the range of the fit of gamma.
    kk = { 'gamma T' : T >= 0, 'gamma0 T' : T >= 20 }
    Tc = np.geomspace( 1, 340, 80 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Tc, compare.debye_from_cv(
        Tc, [ compare.cv( E, g, t ) for t in Tc ] ), label = kept(),
                 **compare.style( kept() ) )
    for ( lbl, gm ), mk, txt in zip( ( ( 'gamma T', gamma ),
                                       ( 'gamma0 T', gamma0 ) ), ( 'o', 's' ),
                                     ( 'gamma T', 'gamma T/(1 + lambda)' ),
                                     strict = True ):
        k = kk[lbl] & ( T <= 120 )
        axs[0].plot( T[k], compare.debye_from_cv( T[k], cp[k] - gm * T[k] ),
                     mk, color = 'k', ms = 3, mfc = 'none',
                     label = compare.measured(
                         f'Jennings et al. 1960, Cp - {txt}' ) )
    axs[0].errorbar( [ 1.5 ], [ th0 ], [ dth0 ], fmt = 'D', color = 'k',
                     ms = 4, label = compare.measured(
                         'Tsang et al. 1985, at 0 K (fit 1 to 20 K)' ) )
    axs[0].set_ylim( 180, 260 )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv [K]' )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    for ( lbl, r ), mk in zip( res.items(), ( 'o', 's' ), strict = True ):
        axs[1].plot( T[kk[lbl]], 100 * r[kk[lbl]], mk, color = 'k', ms = 3,
                     mfc = 'none', label = f'electronic part {lbl}' )
        axs[2].plot( T[kk[lbl]], 100 * ( np.array(
            [ compare.entropy( E, g, t ) for t in T[kk[lbl]] ] )
                                         / ( S[kk[lbl]] - ( gamma if lbl ==
                                             'gamma T' else gamma0 )
                                             * T[kk[lbl]] ) - 1 ),
                     mk + '-', color = 'k', ms = 3, mfc = 'none', lw = 0.5 )
    axs[1].set_ylabel( 'Cv against\nCp less electronic [%]' )
    axs[1].set_ylim( -10, 20 )
    axs[1].legend( frameon = False, fontsize = 6.5 )
    axs[2].set_ylabel( 'S against S\nless electronic [%]' )
    axs[2].set_ylim( -10, 20 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 1, 400 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'heatcapacity.svg' )

def uij_effect():
    # Bragg and total cross sections at 293.15K with the uij shape measured,
    # against the isotropic file (NCrystal scales the shape to the msd).
    wl = np.linspace( 0.5, 7.0, 2601 )
    base = NC.load( f'{data_file()};temp=293.15K' )
    ref_b = base.scatter.xsect( wl = wl ) - NC.load(
        f'{data_file()};temp=293.15K;bragg=0' ).scatter.xsect( wl = wl )
    ref_t = compare.total_xs( base, wl )
    u11, u33 = krishna['Ba'], krishna['Bc']
    c = NC.NCMATComposer( str( data_file() ) )
    c.set_atomsites( [ ( el, 1 / 3, 2 / 3, 1 / 4,
                         [ u11, u11, u33, u11 / 2, 0.0, 0.0 ] ) ] )
    txt = c.create_ncmat()
    m = NC.directMultiCreate( txt, 'temp=293.15K' )
    bragg = m.scatter.xsect( wl = wl ) - NC.directMultiCreate(
        txt, 'temp=293.15K;bragg=0' ).scatter.xsect( wl = wl )
    tot = compare.total_xs( m, wl )
    db = np.abs( bragg - ref_b ).mean() / ref_b.mean()
    print( 'uij of Gopi Krishna and Sirdeshmukh 1998: Bragg cross section '
           f'mean |difference| {db:.2%}, total max '
           f'{np.abs( tot / ref_t - 1 ).max():.2%} (0.5-7Aa, 293.15K)' )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    def model( E ):
        return m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E )
    Em = np.geomspace( 5e-4, 30, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, model( Em ), color = 'k', lw = 1,
                 label = 'Y_sg194.ncmat, 293.15K' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = compare.exfor( s )[:2]
        sel = E < 30
        E, xs = E[sel], xs[sel]
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        r = xs / model( E )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        for lo, hi in ( ( 0, 4e-3 ), ( 4e-3, 0.02 ), ( 0.02, 0.1 ),
                        ( 0.1, 1 ), ( 1, 30 ) ):
            k = ( lo <= E ) & ( hi > E )
            if k.any():
                print( f'{lbl}: data/file at {lo}-{hi} eV: median '
                       f'{np.median( r[k] ):.3f}, {r[k].min():.3f} to '
                       f'{r[k].max():.3f} ({k.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_xscale( 'log' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.7, 1.3 )
    axs[1].set_ylabel( 'Data / file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

validation = """
# Validation of Y_sg194.ncmat against measured total cross sections, heat
# capacities and Debye-Waller factors.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["bragg=0"]
comment = "Below the last Bragg edge (2.05 meV) only absorption and \
inelastic scattering remain: there Rustad et al. 1954 are 12 to 17% above \
Y_sg194.ncmat, and Schmunk et al. 1960 scatter from 25% below to 36% above. \
From 4 meV to 1 eV both agree within 1% (median). Seth et al. 1958 are 3% \
below from 0.5 to 10 eV, Koester et al. 1981 1% above at 1.26 and 5.19 eV."
xmin = 1e-3
xmax = 10

[[plot.data]]
exfor = "11634004"

[[plot.data]]
exfor = "11886007"

[[plot.data]]
exfor = "21842022"

[[plot.data]]
exfor = "11788005"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Smoothed heat capacity of Jennings et al. 1960 from 15 K (stated \
error at most 0.3% above 30 K, precision 0.3% at 20 K and 2% at 15 K), less \
the electronic part. Tsang et al. 1985 found gamma = 7.878(4) mJ/(K^2 mol) \
from 1 to 20 K, enhanced by a factor 1 + lambda = 1.74. The enhancement need \
not hold at higher temperatures, so gamma is taken from gamma/1.74 to gamma. \
Y_sg194.ncmat is above Cp less the electronic part by 9 to 14% from 15 to 30 \
K, 3.8% from 30 to 60 K and 2.6% from 60 to 100 K with gamma T, and by 5.3%, \
2.1% and 1.1% even with gamma T/1.74. A harmonic Cv can not exceed Cp, so \
the curve has too many low energy phonons. Its Debye temperature at 0 K is \
232 K, against 244.4(5) K of Tsang et al. 1985 (Cv 17% too high in the T^3 \
limit). Above 100 K the curve lies between the two limits."
xmin = 15
xmax = 340

[[plot.data]]
literature = "jennings1960_y"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy of Jennings et al. 1960 (44.48 J/(K mol) at 298.15 K, \
within 0.25 J/(K mol)), less the electronic part as for the heat capacity. \
Y_sg194.ncmat is 4.2% above S - gamma T at 50 K and 3.1% at 100 K. At 298 K \
it is 1.9% above S - gamma T and 0.5% below S - gamma T/1.74."
xmin = 15
xmax = 340

[[plot.data]]
literature = "jennings1960_y_entropy"
gamma = [{g0:.4e}, {g:.4e}]
gamma_reference = "{tsang}"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Gopi Krishna and Sirdeshmukh 1998 recommend B = 0.82(2) Aa^2 at \
295 K from X-ray diffraction (0.83(2) along a and 0.80(3) along c). \
Y_sg194.ncmat is 8% above."
xmin = 5
xmax = 1751

[[plot.data]]
literature = "gopikrishna1998_y"
element = "Y"
"""

JENNINGS = ref( [ 'L.D.Jennings', 'R.E.Miller', 'F.H.Spedding' ],
                'Lattice heat capacity of the rare earths. Heat capacities of'
                ' yttrium and lutetium from 15-350 K', 'Journal of Chemical'
                ' Physics 33 (1960) 1849-1852', 1960, jennings_doi )

def datalib():
    gamma = tsang()[0]
    compare.export_validation( fn, validation.format(
        g = gamma, g0 = gamma / ( 1 + lambda_total ), tsang = tsang_doi ) )
    T, cp, S = jennings()
    compare.export_literature(
        'jennings1960_y', JENNINGS,
        'Heat capacity of yttrium from 15 to 340 K, smoothed values of Table I'
        ' of the publication from adiabatic calorimetry (the measured points'
        ' are not printed), corrected for 0.44% Ta and 0.97% yttrium'
        ' oxyfluoride in the sample (net 0 to 0.6% of Cp). Stated error at'
        ' most about 0.3% above 30 K, precision 0.3% at 20 K and 2% at 15 K.',
        'heat_capacity', [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )
    compare.export_literature(
        'jennings1960_y_entropy', JENNINGS,
        'Entropy of yttrium from 15 to 340 K, Table I of the publication (from'
        ' the smoothed heat capacity, extrapolated below about 13 K), error at'
        ' room temperature at most 0.25 J/(K mol).',
        'entropy', [ { 'temperatures_K' : T, 's_J_per_K_mol' : S } ] )
    compare.export_literature(
        'gopikrishna1998_y', ref( [ 'N.Gopi Krishna', 'D.B.Sirdeshmukh' ],
                                  'Compilation of temperature factors of '
                                  'hexagonal close packed elements',
                                  'Acta Crystallographica A54 (1998) '
                                  '513-514', 1998,
                                  '10.1107/S0108767398004176' ),
        'Debye-Waller factor B of yttrium at room temperature (295(3) K), '
        'the mean value recommended in Table 1 of the publication (B_a '
        '0.83(2), B_c 0.80(3) Aa^2), from the X-ray diffraction study of '
        'Gopikrishna et al. 1986, corrected for thermal diffuse scattering.',
        'debye_waller_b',
        [ { 'temperatures_K' : [ krishna['T'] ], 'b_AA2' : [ krishna['B'] ],
            'b_err_AA2' : [ krishna['dB'] ] } ] )

def summary():
    f = data_file()
    info = NC.createInfo( f'{f};temp=293.15K' )
    print( f'Y_sg194.ncmat: density {info.density:.4f} g/cm3, msd at '
           f'293.15K {info.atominfos[0].msd:.5f} Aa^2' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_heat( plt )
    uij_effect()
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
