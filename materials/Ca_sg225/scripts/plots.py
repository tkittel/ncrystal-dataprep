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
# VDOS curve against the Materials Project, heat capacity against NIST-JANAF,
# heat capacity and entropy against the tables of Alcock et al. 1993 (with
# the phonon energies they imply), msd against Peng et al. 1996, and total
# cross sections (old and new file, and against EXFOR). Also the validation
# data for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Ca_sg225.ncmat'
el = 'Ca'
janaf_table = 'Ca-002'
ttrans = 716.0
exfor_ak = '30467002'
exfor_rp = '23531002'

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1, Tables 4-9
# and 4-10 (adopted Cp and S of alpha-Ca, J/(K mol), to the transition at
# 716K) and section 4.7 (adopted electronic heat capacity coefficient).
alcock = { 'doi' : '10.1063/1.555935',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555935.pdf',
           'table' : 'Tables 4-9 and 4-10', 'gamma' : 1.99e-3 }
alcock_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
             120, 140, 160, 180, 200, 220, 240, 260, 280, 298.15, 300, 400,
             500, 600, 700, 716 ]
alcock_cp = [ 0.0256, 0.1948, 0.6483, 1.5920, 2.9408, 4.5790, 6.3840,
              8.2314, 9.946, 11.227, 13.560, 15.982, 18.017, 19.327, 20.319,
              21.746, 22.730, 23.448, 23.994, 24.420, 24.761, 25.045, 25.291,
              25.518, 25.719, 25.80, 27.11, 28.73, 30.51, 32.40, 32.71 ]
alcock_S = [ 0.0151, 0.0989, 0.2467, 0.5515, 1.0451, 1.7226, 2.5627,
             3.5360, 4.6099, 5.7262, 7.9786, 10.251, 12.527, 14.729, 16.819,
             20.659, 24.089, 27.174, 29.968, 32.519, 34.863, 37.030, 39.045,
             40.928, 42.536, 42.70, 50.29, 56.51, 61.90, 66.75, 67.48 ]

# L.-M. Peng et al., Acta Cryst. A52 (1996) 456, Table 1: Debye-Waller
# factors B (Aa^2) of fcc Ca, calculated from measured phonons.
peng_T = [ 85, 90, 110, 120, 130, 140, 160, 170, 180, 190, 210, 220, 230,
           240, 260, 270, 280 ]
peng_B = [ 0.5805, 0.6146, 0.7511, 0.8194, 0.8876, 0.9558, 1.0922, 1.1603,
           1.2285, 1.2966, 1.4328, 1.5008, 1.5688, 1.6368, 1.7728, 1.8407,
           1.9086 ]

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def entropy( E, g, T ):
    # Harmonic entropy per mol of atoms (J/(K mol)) of a VDOS.
    x = E[1:] / ( compare.KB * T )
    s = x / np.expm1( x ) - np.log( -np.expm1( -x ) )
    return 3 * compare.R * np.trapezoid( np.concatenate( ( [ 0.0 ], s ) )
                                         * g, E )

def softening( E, g ):
    # Mean change of ln(E) of the phonons at the temperatures of the tables
    # of Alcock et al., from the measured entropy (electronic part removed)
    # against the harmonic entropy of the curve: S changes by -3R dln(E).
    T = np.asarray( alcock_T, dtype = float )
    sm = np.asarray( alcock_S ) - alcock['gamma'] * T
    return T, np.array( [ ( entropy( E, g, t ) - s ) / ( 3 * compare.R )
                          for t, s in zip( T, sm, strict = True ) ] )

def scaled_file( f, s ):
    # The data file with the energies of its VDOS scaled by s.
    info = NC.createInfo( str( f ) )
    di = info.dyninfos[0]
    c = NC.NCMATComposer( str( f ) )
    e0, e1 = di.vdosOrigEgrid()
    c.set_dyninfo_vdos( el, ( s * e0, s * e1 ), di.vdosOrigDensity() )
    return c.create_ncmat()

def janaf_alpha():
    # Cp of NIST-JANAF up to the transition (the table goes on with the
    # metastable alpha phase).
    t, cp = compare.janaf( janaf_table )
    sel = t <= ttrans
    return t[sel], cp[sel]

def mp_vdos():
    d = json.loads( ( matutils.subdir( 'input' ) / 'mp-45_phonon_dos.json'
                     ).read_text() )
    E = np.asarray( d['frequencies_THz'] ) * 4.135667696e-3
    g = np.asarray( d['densities'] )
    sel = E >= 0
    E, g = E[sel], g[sel]
    return E, g / np.trapezoid( g, E ), d['conventional_a']

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file, COD 9011033 (Bernstein and Smith 1959, 26C, '
                 'a=5.5884)', new, '-' ),
               ( 'old file, COD 9008464 (Wyckoff 1963, a=5.576)',
                 cif( 'cod_9008464.cif' ), '-' ),
               ( 'COD 9012731 (Schottmiller et al. 1958, 25C, a=5.601)',
                 cif( 'cod_9012731.cif' ), ':' ),
               ( 'mp-45 (DFT, a=5.577)', cif( 'mp-45.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ca (fcc) at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def msd_of( E, g, T ):
    # msd (Aa^2) of a normalised VDOS of Ca at temperature T.
    c = NC.NCMATComposer( str( matutils.subdir( 'results' ) / fn ) )
    c.set_dyninfo_vdos( el, E, g )
    return NC.directMultiCreate( c.create_ncmat(),
                                 f'temp={T}K' ).info.atominfos[0].msd

def plot_vdos( plt ):
    f = matutils.subdir( 'results' ) / fn
    E, g = compare.full_vdos( f )
    Em, gm, am = mp_vdos()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    msd = NC.createInfo( f'{f};temp=293.15K' ).atominfos[0].msd
    ax.plot( 1e3 * E, g / 1e3, lw = 1, label = 'file (Stassis et al. 1983, '
             f'295K), msd(293K)={msd:.4f}Aa^2' )
    ax.plot( 1e3 * Em, gm / 1e3, lw = 1, label = 'Materials Project mp-45 '
             f'(DFT, a={am:.3f}), msd(293K)={msd_of( Em, gm, 293.15 ):.4f}'
             'Aa^2' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'vdos.svg' )
    for lbl, e, d in ( ( 'file', E, g ), ( 'mp-45', Em, gm ) ):
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( e * d, e ):.2f} meV' )

def plot_thermo( plt ):
    # Cv of the curve against Cp-gamma*T of Alcock et al., and the shift of
    # phonon energies from the entropy. Returns the shifts.
    E, g = compare.full_vdos( matutils.subdir( 'results' ) / fn )
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
    Ts, d = softening( E, g )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( T, cv, lw = 1, label = 'Cv of the VDOS curve' )
    axs[0].plot( T, cpl, 'ko', ms = 3, label = 'Cp - gamma T, Alcock et al.'
                 ' 1993' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].plot( T, cv / cpl - 1, 'o-', ms = 3, lw = 1 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1' )
    axs[2].plot( Ts, 100 * d, 'o-', ms = 3, lw = 1 )
    axs[2].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, ttrans )
    plots.save( fig, 'thermo.svg' )
    for t, a, b, c in zip( T, cv, cpl, d, strict = True ):
        if t in ( 10, 20, 50, 100, 200, 298.15, 400, 500, 600, 716 ):
            print( f'T={t:g}K: Cv/(Cp-gamma T)-1 {a / b - 1:+.3f}, '
                   f'energies from entropy {100 * c:+.1f}%' )
    return Ts, d

def plot_msd( plt, Ts, d ):
    # msd of the file, of the curve with energies scaled to match the
    # entropy at each temperature, and of Peng et al.
    f = matutils.subdir( 'results' ) / fn
    T = np.linspace( 5, ttrans, 143 )
    msd = [ NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd for t in T ]
    est = [ NC.directMultiCreate( scaled_file( f, np.exp( x ) ),
                                  f'temp={t}K' ).info.atominfos[0].msd
            for t, x in zip( Ts, d, strict = True ) ]
    pm = np.asarray( peng_B ) / ( 8 * np.pi**2 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.2 ), layout = 'constrained' )
    ax.plot( T, msd, lw = 1, label = 'file' )
    ax.plot( Ts, est, '--', lw = 1, label = 'VDOS scaled to the measured '
             'entropy at each temperature' )
    ax.plot( peng_T, pm, 'ko', ms = 3, label = 'Peng et al. 1996 (B/8pi^2)' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, ttrans )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'msd.svg' )
    for t, p in zip( peng_T, pm, strict = True ):
        if t in ( 85, 140, 210, 280 ):
            m = NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
            print( f'msd at {t}K: file {m:.5f}, Peng et al. {p:.5f} Aa^2 '
                   f'({m / p - 1:+.1%})' )
    for t, e in zip( Ts, est, strict = True ):
        if t in ( 298.15, 500, 716 ):
            m = NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
            print( f'msd at {t:g}K: file {m:.5f}, scaled to the entropy '
                   f'{e:.5f} Aa^2 ({e / m - 1:+.1%})' )

def plot_cv( plt ):
    # As compare.plot_cv, with the JANAF table cut at the transition.
    Tj, cpj = janaf_alpha()
    T = np.linspace( 5, ttrans, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    f = files()[1][1]
    axs[0].plot( T, compare.cv_file( f, T ), lw = 1, label = 'Cv, new file' )
    axs[0].plot( Tj, cpj, 'ko', ms = 3, label = 'Cp, NIST-JANAF' )
    dev = compare.cv_file( f, Tj ) / cpj - 1
    axs[1].plot( Tj, dev, 'o-', ms = 3, lw = 1 )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(JANAF) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    plots.save( fig, 'heatcapacity.svg' )
    print( 'Cv/Cp(JANAF)-1:', ' '.join( f'{t:g}K {x:+.3f}'
                                        for t, x in zip( Tj, dev,
                                                         strict = True ) ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 77, 293.15 and 600K.
    wl = np.linspace( 0.3, 10.0, 2000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K', '600K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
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
    # Abdel-Kawi et al. 1972 (Ca metal, temperature not given) and
    # Rodriguez Palomino et al. 2019 (Ca from CaCO3 with water).
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    xs = lambda e: m.scatter.xsect( ekin = e ) + m.absorption.xsect( # noqa: E731
        ekin = e )
    Em = np.geomspace( 1e-3, 100, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for i, ( s, lbl ) in enumerate( ( ( exfor_ak, 'Abdel-Kawi et al. 1972' ),
                                      ( exfor_rp, 'Rodriguez Palomino et al.'
                                        ' 2019, from CaCO3' ) ) ):
        en, x, _ = compare.exfor( s )
        axs[0].plot( en, x, 'o', ms = 2, color = f'C{i+1}',
                     label = f'{lbl} (EXFOR {s})' )
        r = x / xs( en )
        axs[1].plot( en, r, 'o', ms = 2, color = f'C{i+1}' )
        for lo, hi in ( ( 0, 0.0164 ), ( 0.0164, 0.1 ), ( 0.1, 1.0 ),
                        ( 1.0, 100 ) ):
            sel = ( en >= lo ) & ( en < hi )
            if sel.sum() > 2:
                print( f'{lbl}: data/model {lo:g}-{hi:g} eV: mean '
                       f'{r[sel].mean():.3f}, std {r[sel].std():.3f} '
                       f'({sel.sum()} points)' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = 'new file, '
                 '293.15K' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / new file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    prov = json.loads( ( matutils.subdir( 'input' ) / 'provenance.json'
                         ).read_text() )[ f'janaf_{janaf_table}.txt' ]
    T, cp = janaf_alpha()
    compare.export_cp( janaf_table, T, cp, **{
        **prov, 'note' : ( 'Cp of crystalline alpha-Ca (fcc), up to the '
                           f'transition at {ttrans:g}K' ) } )
    compare.export_cp( f'alcock1993_{el}', alcock_T, alcock_cp,
        origin = ( 'C. B. Alcock, M. W. Chase and V. P. Itkin, '
                   '"Thermodynamic properties of the group IIA elements", '
                   f'J. Phys. Chem. Ref. Data 22 (1993) 1, {alcock["table"]}'
                   ' (adopted values)' ),
        url = alcock['url'], doi = alcock['doi'],
        terms = 'publication-values',
        note = ( 'Cp of crystalline alpha-Ca (fcc), including the electronic'
                 f' part (gamma={1e3 * alcock["gamma"]:g} mJ/(K^2 mol) in '
                 'the same review)' ) )
    d = matutils.subdir( 'results' ) / 'datalib' / 'validation'
    d.mkdir( parents = True, exist_ok = True )
    ( d / fn.replace( '.ncmat', '.toml' ) ).write_text( validation )

comment = ( 'Abdel-Kawi et al. measured Ca metal of unknown purity. The data '
            'of Rodriguez Palomino et al. (derived from CaCO3) set the '
            'scattering length of Ca in NCrystal.' )

validation = f"""\
# Validation of {fn} against measured total cross sections.

[[plot]]
kind = "total_xs"
cfg = [""]
comment = "{comment}"

[[plot.data]]
exfor = "{exfor_ak}"

[[plot.data]]
exfor = "{exfor_rp}"
note = "derived from CaCO3"
"""

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K '
                   f'{a.msd:.5f} Aa^2, Debye temperature '
                   f'{a.debyeTemperature:.1f}K' )
    for lbl, f in files():
        hkl = next( NC.createInfo( str( f ) ).hklObjects() )
        print( f'{lbl}: first Bragg edge ({hkl.h[0]}{hkl.k[0]}{hkl.l[0]}) at '
               f'{2 * hkl.d:.4f} Aa' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    Ts, d = plot_thermo( plt )
    plot_msd( plt, Ts, d )
    plot_cv( plt )
    plot_xs( plt )
    plot_xs_exfor( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
