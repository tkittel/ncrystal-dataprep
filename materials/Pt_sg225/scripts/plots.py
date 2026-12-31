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
# VDOS curve (with the phonons of the Materials Project), heat capacity and
# entropy against the evaluation of Furukawa et al. 1974, the msd against the
# measured Debye-Waller factor, and total cross sections against EXFOR. Also
# the files for ncrystal-datalib: validation plots and data from
# publications.

import csv

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import bvk, compare, matutils, plots

THZ = 4.135667696 # meV per THz

fn = 'Pt_sg225.ncmat'
el = 'Pt'
mpid = 126

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Pt at 293K and its
# uncertainty (Aa^2).
butt = ( 0.32, 0.02 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1: model
# of the Debye-Waller factor fitted to a measured phonon DOS (M, nu_m in THz,
# T_m in K, f_-2, f_2).
sears = ( 195.08, 5.15, 247, 3.874, 0.490 )

# G. T. Furukawa, M. L. Reilly and J. S. Gallagher, J. Phys. Chem. Ref. Data
# 3 (1974) 163, Table 10 (selected values of Cp and S of Pt, J/(K mol), rows
# chosen here, checked against the page), and the selected electronic heat
# capacity coefficient (6.55(5) mJ/(K^2 mol), p. 185). Stated uncertainty of
# Cp: 1% at 1 K, 0.4% at 50 K, 0.3% at 300 K.
furukawa = { 'doi' : '10.1063/1.3253137', 'gamma' : 6.55e-3,
             'gamma_err' : 0.05e-3 }
furukawa_T = [ 2, 4, 6, 8, 10, 12, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70,
               80, 90, 100, 120, 140, 160, 180, 200, 225, 250, 275, 298.15 ]
furukawa_cp = [ 0.0143, 0.0358, 0.0720, 0.133, 0.228, 0.370, 0.687, 1.542,
                2.776, 4.287, 5.939, 7.609, 9.223, 10.73, 13.34, 15.43,
                17.10, 18.45, 19.55, 21.22, 22.40, 23.26, 23.89, 24.40,
                24.90, 25.31, 25.65, 25.92 ]
furukawa_S = [ 0.0135, 0.0294, 0.0501, 0.0784, 0.118, 0.171, 0.285, 0.590,
               1.060, 1.697, 2.481, 3.383, 4.373, 5.424, 7.620, 9.839, 12.01,
               14.11, 16.11, 19.83, 23.20, 26.25, 29.02, 31.57, 34.47, 37.12,
               39.55, 41.63 ]

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
exfor_shown = [ '31092003', '12184003' ]
exfor_extra = [ '11879002', '11897006' ]

def data_file():
    return matutils.subdir( 'results' ) / fn

def label():
    return compare.old( 'Fig. 3 of Landolt-Boernstein (Dutton et al. 1972, '
                        '90K), kept' )

def bvk_file():
    return matutils.subdir( 'output' ) / produce.fn_bvk

def bvk_label():
    return compare.candidate( 'Born-von Karman, 8 neighbours, Dutton et al.'
                              ' 1972 (90K)' )

def read_csv( name ):
    lines = [ ln for ln in ( matutils.subdir( 'input' ) / name ).read_text()
              .splitlines() if ln and not ln.startswith( '#' ) ]
    return list( csv.DictReader( lines ) )

# Wave vectors (units 2pi/a) of the directions of Dutton et al. 1972.
directions = { '[00z]' : lambda z : ( 0, 0, z ), '[zzz]' : lambda z :
               ( z, z, z ), '[0zz]' : lambda z : ( 0, z, z ),
               '[1z0]' : lambda z : ( 1, z, 0 ), '(00z)' : lambda z :
               ( 0, 0, z ), '(0zz)' : lambda z : ( 0, z, z ),
               '(0z1)' : lambda z : ( 0, z, 1 ) }

def dutton_points( table = 1 ):
    # (branch, q, nu, err) of Table 1 and the T1 branch of Table 2 at 90 K
    # (table 1), or Table 3 at 473 K (table 3).
    if table == 3:
        return [ ( r['branch'], directions[r['branch'][:5]](
            float( r['zeta'] ) ), float( r['nu_THz'] ),
                   float( r['nu_err_THz'] ) )
                 for r in read_csv( 'dutton1972_table3.csv' ) ]
    out = [ ( r['branch'], directions[r['branch'][:5]]( float( r['zeta'] ) ),
              float( r['nu_THz'] ), float( r['nu_err_THz'] ) )
            for r in read_csv( 'dutton1972_table1.csv' ) ]
    return out + [ ( '[0zz]T1', ( 0, float( r['zeta'] ), float( r['zeta'] ) ),
                     float( r['nu90_THz'] ), float( r['nu90_err_THz'] ) )
                   for r in read_csv( 'dutton1972_table2.csv' )
                   if r['nu90_THz'] ]

def model_rms( model, table = 1 ):
    # rms deviation (THz) of a model of Table 4 from the measured phonons
    # (nearest branch), by branch and in all.
    sh = produce.dutton_shells( model )
    d = {}
    for br, q, nu, _ in dutton_points( table ):
        E = bvk.energies( sh, produce.mass, [ q ] )[0] / THZ
        d.setdefault( br, [] ).append( float( np.min( np.abs( E - nu ) ) ) )
    rms = lambda v: float( np.sqrt( np.mean( np.square( v ) ) ) ) # noqa: E731
    every = [ x for v in d.values() for x in v ]
    return { k : rms( v ) for k, v in d.items() }, rms( every )

def bvk_numbers():
    # The models of Table 4 of Dutton et al. 1972 against their phonons, the
    # heat capacity of Furukawa et al. 1974 less gamma T and the msd of Butt
    # et al. 1988.
    T = np.asarray( furukawa_T, dtype = float )
    cp = np.asarray( furukawa_cp ) - furukawa['gamma'] * T
    at = [ 2, 4, 10, 20, 25, 50, 100, 200, 298.15 ]
    sel = [ furukawa_T.index( t ) for t in at ]
    print( 'Cv/(Cp-gamma T)-1 at ' + ', '.join( f'{t:g}' for t in at ) + ' K' )
    dev = compare.cv_file( data_file(), T ) / cp - 1
    th = compare.theta0( *compare.full_vdos( data_file() ) )
    print( f'  {fn}: ' + ' '.join( f'{x:+.3f}' for x in dev[sel] )
           + f', theta0 {th:.1f} K' )
    for model in ( 'n4', 'n6', 'n8', 'n8_anomaly_removed' ):
        Ew = produce.dutton_model( model )
        x, g = bvk.vdos( Ew, 0.05 )
        dev = np.array( [ compare.cv( x, g, t ) for t in T ] ) / cp - 1
        br, tot = model_rms( model )
        print( f'  model {model}: ' + ' '.join( f'{v:+.3f}' for v in dev[sel] )
               + f', theta0 {compare.theta0( x, g ):.1f} K, msd at 293.15 K'
               f' {bvk.msd( Ew, produce.mass, 293.15 ):.5f} Aa^2, phonons at'
               f' 90 K rms {tot:.3f} THz (' + ', '.join(
                   f'{k} {v:.3f}' for k, v in br.items() ) + '), at 473 K'
               f' {model_rms( model, 3 )[1]:.3f} THz' )

def plot_dispersion( plt ):
    # Measured phonons (90 K, and 473 K) and the branches of the models with
    # 6 and 8 neighbours of Dutton et al. 1972.
    segs = ( ( 'Gamma-X', ( 0, 0, 0 ), ( 0, 0, 1 ), '[00z]' ),
             ( 'X-W', ( 1, 0, 0 ), ( 1, 0.5, 0 ), '[1z0]' ),
             ( 'Gamma-K-X', ( 0, 0, 0 ), ( 0, 1, 1 ), '[0zz]' ),
             ( 'Gamma-L', ( 0, 0, 0 ), ( 0.5, 0.5, 0.5 ), '[zzz]' ) )
    fig, axs = plt.subplots( 1, 4, figsize = ( 6.4, 3.6 ), sharey = True,
                             layout = 'constrained',
                             width_ratios = [ 1, 0.5, 1.41, 0.87 ] )
    for ax, ( name, q0, q1, d ) in zip( axs, segs, strict = True ):
        s = np.linspace( 0, 1, 101 )
        q = np.array( q0 ) + s[:, None] * ( np.array( q1 ) - q0 )
        z = s * ( q1[1] if d == '[1z0]' else 1 ) * ( 0.5 if d == '[zzz]'
                                                    else 1 )
        for model, ls in ( ( 'n6', '--' ), ( 'n8', '-' ) ):
            ax.plot( z, bvk.energies( produce.dutton_shells( model ),
                                      produce.mass, q ) / THZ, ls,
                     color = 'C0' if model == 'n8' else 'C1', lw = 0.8 )
        for table, mk in ( ( 1, 'o' ), ( 3, 's' ) ):
            pts = [ p for p in dutton_points( table )
                    if p[0][1:4] == d[1:4] and p[0][0] in '[(' ]
            pts = [ p for p in pts if ( d == '[1z0]' ) == ( p[0][1:4] in
                                                          ( '1z0', '0z1' ) ) ]
            if pts:
                zz = [ next( v for v in p[1] if 0 < v < 1 ) if d == '[1z0]'
                       else max( p[1] ) for p in pts ]
                ax.errorbar( zz, [ p[2] for p in pts ], [ p[3] for p in pts ],
                             fmt = mk, ms = 3, color = 'k', mfc = 'none' )
        ax.set_title( name, fontsize = 8 )
        ax.set_xlabel( 'zeta' )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].plot( [], [], '-', color = 'C0', label = 'BvK 8 neighbours' )
    axs[0].plot( [], [], '--', color = 'C1', label = 'BvK 6 neighbours' )
    axs[0].plot( [], [], 'o', color = 'k', mfc = 'none',
                 label = compare.measured( 'Dutton et al. 1972, 90K' ) )
    axs[0].plot( [], [], 's', color = 'k', mfc = 'none',
                 label = compare.measured( '473K' ) )
    fig.legend( loc = 'outside lower center', ncols = 4, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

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
    structs = [ ( f'{fn}, COD 9008480 (Wyckoff 1963, a=3.9231)', m, '-' ),
                ( 'COD 9012957 (Owen and Yates 1933, 18C, a=3.9158 kX '
                  'read as Aa)', cif( 'cod_9012957.cif' ), ':' ),
                ( f'mp-{mpid} (DFT, a=3.943)', cif( f'mp-{mpid}.cif' ),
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

def thermo():
    # Cv and entropy of the file against the evaluation of Furukawa et al.
    # 1974, electronic part removed (printed).
    T = np.asarray( furukawa_T, dtype = float )
    g = furukawa['gamma']
    dev = compare.plot_thermo( [ ( label(), data_file() ),
                                 ( bvk_label(), bvk_file() ) ], T,
                               np.asarray( furukawa_cp ) - g * T,
                               np.asarray( furukawa_S ) - g * T,
                               'Furukawa et al. 1974, less gamma T', 300 )
    dc, ds = dev[label()]
    for t, c, x in zip( T, dc, ds, strict = True ):
        print( f'T={t:g}K: Cv/(Cp-gamma T)-1 {c:+.3f}, phonon energies from '
               f'entropy {100 * x:+.1f}%' )
    m = compare.scaled_msd( data_file(), [ 293.15 ], [ np.exp( ds[-1] ) ] )
    print( f'msd at 293.15K with the energies scaled by {np.exp( ds[-1] ):.4f}'
           f' (entropy at 298.15K): {m[0]:.6f} Aa^2' )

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
    msd_m = [ mp_material( t ).info.atominfos[0].msd for t in T ]
    msd_b = [ NC.createInfo( f'{bvk_file()};temp={t}K' ).atominfos[0].msd
              for t in T ]
    cl = compare.candidate( f'Materials Project mp-{mpid} (DFT)' )
    bl = bvk_label()
    for lbl, v, st in zip( ( label(), cl, bl ), ( msd_f, msd_m, msd_b ),
                           compare.styles( [ label(), cl, bl ] ),
                           strict = True ):
        ax.plot( T, v, label = lbl, **st )
    ts = np.array( [ 100, 200, 293, 400, 600, 800, 1000 ] )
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

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 1e-3, 20, 800 )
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
    axs[1].set_ylim( 0.8, 1.4 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

validation = """
# Validation of Pt_sg225.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = ["", "bragg=0"]
comment = "Duggal and Thaper 1962 (from 2 meV, below the Bragg cut-off at 4 \
meV, to 0.06 eV) are 1 to 4% below Pt_sg225.ncmat, and Havens et al. 1947 0 \
to 5% below at 3 to 4.6 eV. Above, the measurements dip 3 to 7% below the \
curve at 4.8 to 6.3 eV and rise above it from 8 eV: the scattering length is \
taken as constant, so the interference with the resonance of Pt-195 at 11.9 \
eV is missing. Shown on request: Seth et al. 1958 and Carter 1955 in the \
resonance region."
xmin = 1e-3
xmax = 10

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\n\n' for s in exfor_shown ) + \
    ''.join( f'[[plot.data]]\nexfor = "{s}"\nextra = true\n\n'
             for s in exfor_extra ) + """\
[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.32(2) Aa^2 at 293 K, the mean of \
X-ray diffraction measurements, a mean squared displacement of 0.0041(3) \
Aa^2. Pt_sg225.ncmat gives 0.0044 Aa^2, 8% more (1.4 standard deviations). \
Its phonons are from force constants fitted at 90 K, and soften by about 2% \
up to 473 K."
xmin = 2
xmax = 2041

[[plot.data]]
literature = "butt1988_pt"
element = "Pt"

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 2
xmax = 300

[[plot.data]]
literature = "furukawa1974_pt"
gamma = [6.50e-03, 6.60e-03]
gamma_reference = "10.1063/1.3253137"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "COMMENT_S"
xmin = 2
xmax = 300

[[plot.data]]
literature = "furukawa1974_pt_entropy"
gamma = [6.50e-03, 6.60e-03]
gamma_reference = "10.1063/1.3253137"
"""

comments = {
    'COMMENT_CP' : """The values selected by Furukawa et al. 1974 from the
    calorimetry of platinum, less the electronic part gamma T (gamma =
    6.55(5) mJ/(K^2 mol)). Their stated uncertainty of Cp is 1% at 1 K,
    0.4% at 50 K and 0.3% at 300 K. The harmonic heat capacity of
    Pt_sg225.ncmat is 2 to 4% above it from 2 to 35 K, 2% from 50 to 100
    K and 1% from 160 to 298 K. A harmonic heat capacity can not exceed the
    measured one, so the phonon spectrum is slightly too soft, most clearly
    at low temperatures, where gamma T is well known. Towards room
    temperature, gamma T (which includes the electron-phonon enhancement
    measured at low temperatures) may overstate the electronic part, so the
    excess of 1% there is less certain.""",
    'COMMENT_S' : """The entropy at a temperature tests the phonon
    energies there. Pt_sg225.ncmat is above the evaluated entropy, less
    gamma T, at all temperatures: its phonon energies are too low by 0.6%
    at 50 K, 1.4% at 100 K, 2.1% at 200 K and 2.4% at 298 K (with the same
    caveat on gamma T towards room temperature). With its energies scaled
    by 1.024, its mean squared displacement at 293 K would be 0.0042 Aa^2,
    4% above the 0.0041(3) Aa^2 of Butt et al. 1988 rather than 8%.""",
}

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
    text = validation.lstrip( '\n' )
    for k, v in comments.items():
        text = text.replace( k, ' '.join( v.split() ) )
    compare.export_validation( fn, text )
    compare.export_literature(
        'butt1988_pt', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of platinum at 293 K, the value recommended in'
        ' Table 1 of the publication from diffraction measurements.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )
    fref = ref( [ 'G.T.Furukawa', 'M.L.Reilly', 'J.S.Gallagher' ], 'Critical'
                ' analysis of heat-capacity data and evaluation of'
                ' thermodynamic properties of ruthenium, rhodium, palladium,'
                ' iridium, and platinum from 0 to 300 K. A survey of the'
                ' literature data on osmium', 'Journal of Physical and'
                ' Chemical Reference Data 3 (1974) 163-209', 1974,
                furukawa['doi'] )
    origin = ( ' of platinum from 2 to 298.15 K, selected values of Table 10'
               ' of the publication (a selection of its rows), from its'
               ' critical analysis of the calorimetry in the literature,'
               ' including the electronic part (gamma = 6.55(5) mJ/(K^2 mol),'
               ' p. 185 there). Stated uncertainty of Cp: 1% at 1 K, 0.4% at'
               ' 50 K, 0.3% at 300 K. An evaluation, so shown as'
               ' calculated.' )
    compare.export_literature(
        'furukawa1974_pt', fref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : furukawa_T,
                             'cp_J_per_K_mol' : furukawa_cp } ],
        calculated = True )
    compare.export_literature(
        'furukawa1974_pt_entropy', fref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : furukawa_T, 's_J_per_K_mol' : furukawa_S } ],
        calculated = True )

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
    thermo()
    bvk_numbers()
    plot_dispersion( plt )
    plot_msd( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
