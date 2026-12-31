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

# Plots for the README: Bragg cross sections of the structures compared and
# with and without uij, VDOS curves (old file, Materials Project, also per
# principal axis of the displacements), msd against the measured entropy
# and a Debye temperature from X-ray diffraction, and total cross sections
# (old and new file, and against EXFOR). Also a check of the uij with
# independent structure factors, and the validation data for
# ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Sn_sg141.ncmat'
tmelt = 505.08
exfor_sets = { '30592002' : ( 'Mayer et al. 1981, 20C', '' ),
               '11355003' : ( 'Palevsky 1954, 298K', '' ),
               '11355004' : ( 'Palevsky 1954, 478K', 'temp=478K' ),
               '11795003' : ( 'Havens et al. 1948', '' ),
               '41323007' : ( 'Zhitarev et al. 1981, 22C', '' ),
               '22451016' : ( 'Knopf et al. 1997', '' ) }

# CODATA Key Values for Thermodynamics (J. D. Cox, D. D. Wagman and V. A.
# Medvedev, Hemisphere, 1989): S(298.15K) of white tin, J/(K mol), and the
# electronic heat capacity coefficient of tin, J/(K^2 mol), of C. A. Bryant
# and P. H. Keesom, Phys. Rev. 123 (1961) 491 (abstract).
S298 = 51.18
gamma = 1.80e-3

# Debye temperature of large-grained beta-Sn from X-ray diffraction at 77
# and 293K: L. B. Hong, C. C. Ahn and B. Fultz, J. Mater. Res. 10 (1995)
# 2408 (abstract).
debye_hong = 161.0

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of the old file', matutils.subdir( 'output' )
               / fn ) )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_mp.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def site():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['sites']['Sn']

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file, COD 9012005 (Straumanis 1949, 25C, a=5.83146, '
                 'c=3.18129)', new, '-' ),
               ( 'old file, COD 9008570 (Wyckoff 1963, a=5.8197, c=3.17488)',
                 cif( 'cod_9008570.cif' ), '-' ),
               ( 'COD 1534488 (Lee and Raynor 1954, a=5.8317, c=3.1813)',
                 cif( 'cod_1534488.cif' ), ':' ),
               ( 'COD 7040217 (Allison et al. 2016, neutron, 298K, a=5.8323, '
                 'c=3.1823)', cif( 'cod_7040217.cif' ), ':' ),
               ( 'COD 7222460 (Oehl et al. 2015, a=5.8393, c=3.1876)',
                 cif( 'cod_7222460.cif' ), '--' ),
               ( 'mp-84 (DFT, a=5.880, c=3.199)', cif( 'mp-84.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'beta-Sn at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.set_ylim( 0, 1.5 * ax.get_ylim()[1] )
    ax.legend( frameon = False, fontsize = 6.5, loc = 'upper left' )
    plots.save( fig, 'structures.svg' )
    for lbl, f in files()[:2]:
        h = next( NC.createInfo( str( f ) ).hklObjects() )
        print( f'{lbl}: first Bragg edge ({h.h[0]}{h.k[0]}{h.l[0]}) at '
               f'{2 * h.d:.4f} Aa' )

def plot_uij( plt ):
    # Bragg cross sections with the uij of the file, and isotropic.
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    # (the composer loses the setting of the space group: set it again)
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    si = new.info.structure_info
    c.set_cellsg( a = si['a'], b = si['b'], c = si['c'], alpha = 90,
                  beta = 90, gamma = 90, spacegroup = '141:1' )
    c.set_atomsites( [ ( 'Sn', 0, 0, 0 ) ] )
    iso = NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 3001 )
    ref = new.scatter.xsect( wl = wl )
    xs = iso.scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of the Materials '
                 'Project phonons)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7, loc = 'upper left' )
    axs[0].set_title( 'beta-Sn at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'No uij - new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'uij.svg' )

def check_uij():
    # Structure factors of the new file against an independent calculation
    # from the four atoms of the conventional cell (I4_1/amd, origin choice
    # 1) and the uij of the file (scaled to the msd as NCrystal does).
    info = NC.createInfo( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                          ';dcutoff=0.5' )
    si = info.structure_info
    abc = np.array( [ si['a'], si['b'], si['c'] ] )
    at = info.atominfos[0]
    line, = [ ln for ln in ( matutils.subdir( 'results' ) / fn )
              .read_text().splitlines() if ln.startswith( '  Sn ' ) ]
    U = np.diag( [ float( x ) for x in line.split( 'uij' )[1].split()[:3] ] )
    U *= at.msd / ( np.trace( U ) / 3 )
    b = at.atomData.coherentScatLenFM() / 10
    pos = ( ( 0, 0, 0 ), ( 0, 0.5, 0.25 ), ( 0.5, 0.5, 0.5 ),
            ( 0.5, 0, 0.75 ) )
    dev = 0.0
    for h in info.hklObjects():
        for hkl in zip( h.h, h.k, h.l, strict = True ):
            q = np.asarray( hkl ) / abc
            F = sum( b * np.exp( 2j * np.pi * np.dot( hkl, p )
                                 - 2 * np.pi**2 * q @ U @ q ) for p in pos )
            dev = max( dev, abs( abs( F )**2 / h.f2 - 1 ) )
    print( f'uij check: max deviation of F^2 from an independent calculation'
           f' {dev:.1e} (U33/U11 of the file {U[2,2] / U[0,0]:.3f})' )

def msd_of( E, g, T ):
    # msd (Aa^2) of a VDOS of Sn at temperature T (as E^2 below 1 meV).
    c = NC.NCMATComposer( str( matutils.subdir( 'results' ) / fn ) )
    c.set_dyninfo_vdos( 'Sn', E[E >= 1e-3], g[E >= 1e-3] )
    return NC.directMultiCreate( c.create_ncmat(),
                                 f'temp={T}K' ).info.atominfos[0].msd

def plot_vdos( plt ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, f ), src in zip( files()[:2], (
            'Brovman and Kagan 1966, digitised',
            'phonopy, Materials Project force constants' ), strict = True ):
        E, g = compare.full_vdos( f )
        msd = NC.createInfo( f'{f};temp=293.15K' ).atominfos[0].msd
        ax.plot( 1e3 * E, g / 1e3, lw = 1, label = f'{lbl} ({src}), '
                 f'msd(293K)={msd:.4f}Aa^2' )
    Em, gm, _ = compare.mp_phonon_dos( 84 )
    ax.plot( 1e3 * Em, gm / 1e3, ':', lw = 1, label = 'Materials Project '
             f'mp-84 (tabulated DOS), msd(293K)={msd_of( Em, gm, 293.15 ):.4f}'
             'Aa^2' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, 22 )
    ax.set_ylim( 0, 1.3 * ax.get_ylim()[1] )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'vdos.svg' )
    for lbl, e, d in ( ( 'old file', *compare.full_vdos( files()[0][1] ) ),
                       ( 'new file', *compare.full_vdos( files()[1][1] ) ),
                       ( 'mp-84 tabulated', Em, gm ) ):
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( e * d, e ):.2f} meV' )

def plot_vdos_axes( plt ):
    E, ph = read_curves()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    for a in sorted( site()['axes'], key = lambda a: -a['U'] )[:2]:
        g = ph[a['name']]
        em = 1e3 * np.trapezoid( E * g, E )
        # (U11=U22: any axis in the a-b plane is a principal axis)
        lbl = 'Sn, a-b plane' if abs( a['direction'][2] ) < 0.1 \
            else 'Sn, c axis'
        ax.plot( 1e3 * E, g / 1e3, lw = 1, label = (
            f"{lbl}: U={a['U']:.4f} Aa^2 at 293K, mean E {em:.1f} meV" ) )
    ax.plot( 1e3 * E, ph['Sn'] / 1e3, 'k:', lw = 1, label = 'average' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS per axis [1/meV]' )
    ax.set_title( 'Sn at (0,0,0), Materials Project force constants',
                  loc = 'left' )
    ax.set_xlim( 0, 22 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos_axes.svg' )

def entropy_check():
    # Phonon energies implied by the measured entropy at 298.15K, against
    # those of each curve. Returns the scale factors of the energies.
    out = {}
    for lbl, f in files()[:2]:
        E, g = compare.full_vdos( f )
        d = compare.softening( E, g, [ 298.15 ], [ S298 ], gamma )[0]
        out[lbl] = np.exp( d )
        s = compare.entropy( E, g, 298.15 )
        print( f'{lbl}: harmonic S(298.15K) {s:.2f} J/(K mol), measured'
               f' minus gamma T {S298 - gamma * 298.15:.2f}, phonon energies'
               f' from entropy {100 * d:+.1f}%' )
    th = compare.debye_from_entropy( [ 298.15 ], [ S298 ], gamma )[0]
    print( f'Debye temperature from the entropy at 298.15K: {th:.1f}K' )
    return out

def debye_msd( th, T ):
    c = NC.NCMATComposer( str( matutils.subdir( 'results' ) / fn ) )
    c.set_dyninfo_debyetemp( 'Sn', th )
    return [ NC.directMultiCreate( c.create_ncmat(), f'temp={t}K'
                                  ).info.atominfos[0].msd for t in T ]

def plot_msd( plt, scale ):
    # msd of the old and new file, the Debye model of Hong et al., and the
    # msd of the curves with energies scaled to the entropy at 298.15K.
    T = np.linspace( 5, tmelt, 100 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for i, ( lbl, f ) in enumerate( files()[:2] ):
        m = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd for t in T ]
        ax.plot( T, m, lw = 1, color = f'C{i}', label = lbl )
        s = compare.scaled_msd( f, [ 298.15 ], [ scale[lbl] ] )[0]
        ax.plot( [ 298.15 ], [ s ], 'o', ms = 4, color = f'C{i}',
                 label = f'{lbl}, VDOS scaled to the measured entropy' )
        m0 = NC.createInfo( f'{f};temp=298.15K' ).atominfos[0].msd
        print( f'{lbl}: msd at 298.15K {m0:.5f}, scaled to the entropy '
               f'{s:.5f} Aa^2 ({s / m0 - 1:+.1%})' )
    ax.plot( T, debye_msd( debye_hong, T ), 'k--', lw = 1, label = (
        f'Debye model, {debye_hong:g}K (Hong et al. 1995, X-ray)' ) )
    print( f'Debye model {debye_hong:g}K: msd at 293.15K '
           f'{debye_msd( debye_hong, [ 293.15 ] )[0]:.5f} Aa^2' )
    ax.axvspan( 0, 286, color = '0.92', lw = 0 )
    ax.text( 143, 0.001, 'alpha-Sn stable, beta-Sn metastable',
             fontsize = 7, ha = 'center' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, tmelt )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 77, 293.15 and 450K.
    wl = np.linspace( 0.3, 10.0, 2000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K', '450K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, 1.45 * ax.get_ylim()[1] )
        ax.legend( frameon = False, fontsize = 7, ncols = 3,
                   loc = 'upper left' )
    plots.save( fig, 'xs.svg' )

def plot_xs_exfor( plt ):
    # Against the measured total cross sections: old and new file at 293.15
    # and 478K, and the new file without Bragg scattering (large crystals).
    # The ratios use the temperature of the data.
    Em = np.geomspace( 2e-4, 20, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
        for t, col in ( ( '293.15K', 'k' ), ( '478K', '0.6' ) ):
            m = NC.load( f'{f};temp={t}' )
            axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), ls,
                         color = col, lw = 1, label = f'{lbl}, {t}' )
    m = NC.load( f'{files()[1][1]};temp=293.15K;bragg=0' )
    axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), ':', color = 'k',
                 lw = 1, label = 'new file, 293.15K, no Bragg scattering' )
    for i, ( s, ( lbl, cfg ) ) in enumerate( exfor_sets.items() ):
        en, x, _ = compare.exfor( s )
        axs[0].plot( en, x, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        for j, ( _, f ) in enumerate( files()[:2] ):
            m = NC.load( f'{f};{cfg or "temp=293.15K"}' )
            r = x / compare.total_xs( m, NC.ekin2wl( en ) )
            if j == 1:
                axs[1].plot( en, r, 'o', ms = 2, color = f'C{i}' )
            for lo, hi in ( ( 0, 0.0024 ), ( 0.0024, 0.1 ), ( 0.1, 1 ),
                            ( 1, 20 ) ):
                sel = ( en >= lo ) & ( en < hi )
                if sel.sum() > 2:
                    print( f'{lbl}, {files()[j][0]}: data/model {lo:g}-'
                           f'{hi:g} eV: mean {r[sel].mean():.3f}, std '
                           f'{r[sel].std():.3f} ({sel.sum()} points)' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, 13 )
    axs[0].legend( frameon = False, fontsize = 6.5, ncols = 2,
                   loc = 'upper right' )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].axvline( NC.wl2ekin( 5.8315 ), color = 'k', lw = 0.5, ls = ':' )
    axs[1].set_ylabel( 'Data / new file' )
    axs[1].set_ylim( 0.3, 1.4 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    for e in ( 0.5e-3, 1e-3, 2e-3 ):
        m = NC.load( f'{files()[1][1]};temp=293.15K' )
        print( f'new file at {1e3 * e:g} meV: total '
               f'{compare.total_xs( m, NC.ekin2wl( e ) ):.3f} b, absorption '
               f'{m.absorption.xsect( ekin = e ):.3f} b' )

comment = ( 'Below the Bragg cut-off (2.4 meV) the measurements of Palevsky, '
            'Zhitarev et al. and Knopf et al. are 12-18% below the model, '
            'those of Mayer et al. scatter about 10% above it. Above the '
            'cut-off Mayer et al. agree with the model within 2%, and the '
            'data of Palevsky and '
            'of Havens et al. lie between the curves with and without Bragg '
            'scattering, as for large crystals.' )

validation = f"""\
# Validation of {fn} against measured total cross sections.

[[plot]]
kind = "total_xs"
cfg = ["", "bragg=0"]
comment = "{comment}"

[[plot.data]]
exfor = "30592002"

[[plot.data]]
exfor = "11355003"

[[plot.data]]
exfor = "11355004"

[[plot.data]]
exfor = "41323007"

[[plot.data]]
exfor = "22451016"

[[plot.data]]
exfor = "11795003"
note = "read from a curve"
"""

def export():
    d = matutils.subdir( 'results' ) / 'datalib' / 'validation'
    d.mkdir( parents = True, exist_ok = True )
    ( d / fn.replace( '.ncmat', '.toml' ) ).write_text( validation )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K '
                   f'{a.msd:.5f} Aa^2' )
    s = site()
    print( 'phonopy (Materials Project force constants) at 293K: U11 '
           f"{s['uij'][0]:.5f}, U33 {s['uij'][2]:.5f} Aa^2" )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_vdos_axes( plt )
    plot_msd( plt, entropy_check() )
    plot_xs( plt )
    plot_xs_exfor( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
